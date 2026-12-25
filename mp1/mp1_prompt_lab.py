"""MP1: Four prompting strategies, 40 extractions and 40 independent judge calls.

Run: python mp1_prompt_lab.py --run
Rebuild reports from existing real results: python mp1_prompt_lab.py --report
"""
import argparse
import asyncio
import json
import os
import re
import statistics
import time
from pathlib import Path


HERE = Path(__file__).resolve().parent
MODEL = 'gpt-4o-mini'
JUDGE_MODEL = 'gpt-4o'
RATES = {MODEL: (0.15 / 1_000_000, 0.60 / 1_000_000),
         JUDGE_MODEL: (2.50 / 1_000_000, 10.00 / 1_000_000)}
FIELDS = ('company', 'role', 'years_experience_required')
STRATEGIES = ('zero_shot', 'few_shot', 'structured', 'cot')


def load_jsonl(name):
    return [json.loads(line) for line in (HERE / name).read_text(encoding='utf-8').splitlines() if line.strip()]


def prompts(strategy, snippet):
    ask = ('Extract the hiring company, exact job role and minimum years of experience '
           'from the job posting. Return only a JSON object with keys company, role, '
           'years_experience_required. Use an integer for years, or null if not stated. '
           'Use 0 when no experience is required; for a range use its lower bound; '
           'for approximately N or N+ use N. Do not invent values.')
    if strategy == 'zero_shot':
        return [{'role': 'user', 'content': f'Extract company, role and minimum required experience in years as JSON (company, role, years_experience_required; use null if unstated):\n{snippet}'}]
    if strategy == 'few_shot':
        examples = ('Example: "Example Labs seeks a QA Engineer with 2+ years."\n'
                    'Answer: {"company":"Example Labs","role":"QA Engineer","years_experience_required":2}\n'
                    'Example: "Blue Sky hires a Designer. No experience necessary."\n'
                    'Answer: {"company":"Blue Sky","role":"Designer","years_experience_required":0}\n'
                    'Example: "Nova Ltd seeks a Scientist. Experience assessed by portfolio."\n'
                    'Answer: {"company":"Nova Ltd","role":"Scientist","years_experience_required":null}\n')
        return [{'role':'user','content':f'{ask}\n{examples}\nPosting: {snippet}\nAnswer:'}]
    if strategy == 'structured':
        system = ('You are an expert recruiter extracting facts, not inferring them. '
                  'Return one JSON object with exactly these keys: '
                  '{"company": string|null, "role": string|null, '
                  '"years_experience_required": integer|null}. '
                  'No other keys or text. Treat 5+ as 5, around 6 as 6, '
                  'three to five as 3, and no prior experience as 0. '
                  'If no years requirement is stated, use null. Do not guess.')
        return [{'role':'system','content':system},{'role':'user','content':snippet}]
    if strategy == 'cot':
        return [{'role':'user','content':f'{ask}\nFirst explain briefly which phrase identifies each field and how the minimum was chosen. Then give the final JSON object.\nPosting: {snippet}'}]
    raise ValueError(strategy)


def parse_response(raw):
    """Accept plain JSON, fenced JSON, or a JSON object following brief reasoning."""
    if not isinstance(raw,str): return None
    raw = re.sub(r'```(?:json)?\s*', '', raw, flags=re.I).replace('```','')
    decoder = json.JSONDecoder()
    for i, char in enumerate(raw):
        if char != '{': continue
        try:
            obj, _ = decoder.raw_decode(raw[i:])
        except json.JSONDecodeError:
            continue
        if isinstance(obj,dict) and all(k in obj for k in FIELDS):
            return {k: obj[k] for k in FIELDS}
    return None


def norm_text(v):
    return re.sub(r'\s+', ' ',v.strip()).casefold() if isinstance(v,str) else None


def norm_years(v):
    if v is None: return None
    if isinstance(v,bool): return 'INVALID'
    if isinstance(v,int) and v>=0: return v
    if isinstance(v,str):
        s=v.strip().lower()
        if s in ('null','none','not stated','n/a',''): return None
        words={'zero':0,'one':1,'two':2,'three':3,'four':4,'five':5,'six':6,'seven':7,'eight':8,'nine':9,'ten':10}
        if s in words: return words[s]
        m=re.fullmatch(r'(?:between\s+)?(\d+)(?:\s*(?:\+|\s*(?:to|-)\s*\d+))?(?:\s*years?)?',s)
        if m: return int(m.group(1))
    return 'INVALID'


def score_accuracy(parsed, gold):
    if parsed is None: return 0
    return sum((norm_years(parsed[k]) == norm_years(gold[k])) if k=='years_experience_required'
               else (norm_text(parsed[k]) == norm_text(gold[k]))
               for k in FIELDS)


def cost(model, usage):
    a,b=RATES[model]
    return usage.prompt_tokens*a + usage.completion_tokens*b

async def completion(client, model, messages):
    start=time.perf_counter()
    # SDK built-in bounded retries cover transient errors.
    response=await client.chat.completions.create(model=model,messages=messages,temperature=0)
    return response.choices[0].message.content or '', time.perf_counter()-start, cost(model,response.usage)

async def extract_one(client, semaphore, strategy, job):
    async with semaphore:
        try:
            raw, latency, usd=await completion(client,MODEL,prompts(strategy,job['snippet']))
            parsed=parse_response(raw)
            return dict(strategy=strategy,snippet_id=job['id'],raw_response=raw,parsed=parsed,
                        parse_success=parsed is not None,cost_usd=usd,latency_s=latency,error=None)
        except Exception as exc:
            return dict(strategy=strategy,snippet_id=job['id'],raw_response='',parsed=None,
                        parse_success=False,cost_usd=0,latency_s=None,error=f'{type(exc).__name__}: {exc}')

async def judge_one(client, semaphore, row, job, gold):
    rubric=('You are an impartial extraction evaluator. Return ONLY JSON '
            '{"score": integer}. Score 4 if all three fields correct; '
            '3 if two correct and no fabricated data; 2 if one correct or any '
            'fabricated field; 1 if none correct or unparsable. '
            'For an unstated years requirement, null is correct, not zero. '
            'For 3-5, the minimum is 3. Evaluate using the reference answer.')
    payload={'snippet':job['snippet'],'gold':{k:gold[k] for k in FIELDS},'extracted':row['parsed']}
    async with semaphore:
        try:
            raw,latency,usd=await completion(client,JUDGE_MODEL,[{'role':'system','content':rubric},
                                        {'role':'user','content':json.dumps(payload,ensure_ascii=False)}])
            obj=parse_any_json(raw)
            score=obj.get('score') if isinstance(obj,dict) else None
            if type(score) is not int or score not in (1,2,3,4): raise ValueError('Invalid judge score')
            return score,usd,latency,None
        except Exception as exc:
            return None,0,None,f'{type(exc).__name__}: {exc}'


def parse_any_json(raw):
    for i,c in enumerate(raw):
        if c=='{':
            try: return json.JSONDecoder().raw_decode(raw[i:])[0]
            except json.JSONDecodeError: pass
    return None


def save_json(name,data):
    (HERE/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

async def run_all():
    if not os.getenv('OPENAI_API_KEY'):
        raise SystemExit('Set OPENAI_API_KEY before --run. No API calls were made.')
    jobs=load_jsonl('job_snippets.jsonl')
    gold={r['id']:r for r in load_jsonl('golden_set.jsonl')}
    assert len(jobs)==len(gold)==10 and {j['id'] for j in jobs}==set(gold)
    from openai import AsyncOpenAI
    client=AsyncOpenAI(max_retries=2,timeout=45)
    semaphore=asyncio.Semaphore(8)
    rows=await asyncio.gather(*(extract_one(client,semaphore,s,j) for s in STRATEGIES for j in jobs))
    # Persist real extraction outputs before judging, for audit and recovery.
    save_json('mp1_extractions.json',rows)
    lookup={j['id']:j for j in jobs}
    judge_results=await asyncio.gather(*(judge_one(client,semaphore,r,lookup[r['snippet_id']],gold[r['snippet_id']]) for r in rows))
    for row,(judge_score,judge_cost,judge_latency,judge_error) in zip(rows,judge_results):
        row['accuracy']=score_accuracy(row['parsed'],gold[row['snippet_id']])
        row['llm_judge_score']=judge_score
        row['judge_cost_usd']=judge_cost
        row['judge_latency_s']=judge_latency
        row['judge_error']=judge_error
    save_json('mp1_results.json',rows)
    await client.close()
    write_report(rows)
    print('Saved 40 real results and comparison report. Review failures and personalise reflection.')


def write_report(rows):
    lines=['# MP1 Comparison: measured results','',
           'Accuracy is mean correct fields out of 3. Parse rate is the fraction with all required JSON keys. '
           'Cost is extraction-model cost only; judge cost is reported separately. '
           'Latency p50 is median extraction-call latency.','',
           '| Strategy | Accuracy (/3) | Parse rate | Judge (/4) | Extraction cost ($) | Latency p50 (s) | Judge cost ($) |',
           '|---|---:|---:|---:|---:|---:|---:|']
    for strategy in STRATEGIES:
        group=[r for r in rows if r['strategy']==strategy]
        if not group: continue
        valid=[r['latency_s'] for r in group if r['latency_s'] is not None]
        judge=[r['llm_judge_score'] for r in group if r.get('llm_judge_score') is not None]
        fmt=lambda v: f'{v:.3f}' if v is not None else 'N/A'
        lines.append(f"| {strategy} | {fmt(statistics.mean(r['accuracy'] for r in group))} | "
                     f"{statistics.mean(r['parse_success'] for r in group):.0%} | "
                     f"{fmt(statistics.mean(judge) if judge else None)} | "
                     f"{sum(r['cost_usd'] for r in group):.6f} | "
                     f"{fmt(statistics.median(valid) if valid else None)} | "
                     f"{sum(r.get('judge_cost_usd',0) for r in group):.6f} |")
    lines+=['',f"Completed extraction calls: {sum(r['error'] is None for r in rows)}/{len(rows)}.",
            f"Completed judge calls: {sum(r.get('llm_judge_score') is not None for r in rows)}/{len(rows)}.",
            '', '## Per-snippet errors','']
    for row in rows:
        if row['accuracy']<3 or row.get('error') or row.get('judge_error'):
            lines.append(f"- {row['strategy']} / {row['snippet_id']}: {row['accuracy']}/3 correct; "
                         f"parsed={row['parsed']}; error={row.get('error')}; judge_error={row.get('judge_error')}")
    lines+=['','## J10 check','']
    for row in rows:
        if row['snippet_id']=='j10':
            value=row['parsed'].get('years_experience_required') if row['parsed'] else 'UNPARSEABLE'
            lines.append(f"- {row['strategy']}: years={value!r}; correct=null; accuracy={row['accuracy']}/3")
    (HERE/'mp1_comparison.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')


def self_test():
    gold={r['id']:r for r in load_jsonl('golden_set.jsonl')}
    assert len(load_jsonl('job_snippets.jsonl'))==len(gold)==10
    assert parse_response('Explanation. ```json\n{"company":"X","role":"Y","years_experience_required":null}\n```')['years_experience_required'] is None
    assert score_accuracy({'company':'Cyberdyne Systems','role':'AI/ML Research Scientist','years_experience_required':None},gold['j10'])==3
    assert score_accuracy({'company':'Cyberdyne Systems','role':'AI/ML Research Scientist','years_experience_required':5},gold['j10'])==2
    assert norm_years('5+')==5 and norm_years('3-5')==3 and norm_years('three')==3
    assert all(prompts(s,'Example') for s in STRATEGIES)
    print('Self-tests passed (no API calls).')


def main():
    p=argparse.ArgumentParser()
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--run',action='store_true')
    mode.add_argument('--report',action='store_true')
    mode.add_argument('--self-test',action='store_true')
    args=p.parse_args()
    if args.self_test: self_test()
    elif args.run: asyncio.run(run_all())
    else:
        path=HERE/'mp1_results.json'
        if not path.exists(): raise SystemExit('No measured results yet. Run --run first.')
        write_report(json.loads(path.read_text(encoding='utf-8')))

if __name__=='__main__': main()
