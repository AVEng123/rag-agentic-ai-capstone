# MP1 Comparison: measured results

Accuracy is mean correct fields out of 3. Parse rate is the fraction with all required JSON keys. Cost is extraction-model cost only; judge cost is reported separately. Latency p50 is median extraction-call latency.

| Strategy | Accuracy (/3) | Parse rate | Judge (/4) | Extraction cost ($) | Latency p50 (s) | Judge cost ($) |
|---|---:|---:|---:|---:|---:|---:|
| zero_shot | 2.800 | 100% | 4.000 | 0.000319 | 1.696 | 0.005570 |
| few_shot | 3.000 | 100% | 4.000 | 0.000467 | 1.353 | 0.005570 |
| structured | 2.900 | 100% | 4.000 | 0.000340 | 1.294 | 0.005570 |
| cot | 2.700 | 100% | 3.800 | 0.001015 | 2.844 | 0.005573 |

Completed extraction calls: 40/40.
Completed judge calls: 40/40.

## Per-snippet errors

- zero_shot / j02: 2/3 correct; parsed={'company': 'Northwind Ltd.', 'role': 'Data Analyst', 'years_experience_required': 2}; error=None; judge_error=None
- zero_shot / j08: 2/3 correct; parsed={'company': 'Wonka Confectionery Ltd.', 'role': 'Senior UX Researcher', 'years_experience_required': 5}; error=None; judge_error=None
- structured / j08: 2/3 correct; parsed={'company': 'Wonka Confectionery Ltd.', 'role': 'Senior UX Researcher', 'years_experience_required': 5}; error=None; judge_error=None
- cot / j02: 2/3 correct; parsed={'company': 'Northwind Ltd.', 'role': 'Data Analyst', 'years_experience_required': 2}; error=None; judge_error=None
- cot / j08: 2/3 correct; parsed={'company': 'Wonka Confectionery Ltd.', 'role': 'Senior UX Researcher', 'years_experience_required': 5}; error=None; judge_error=None
- cot / j10: 2/3 correct; parsed={'company': 'Cyberdyne Systems', 'role': 'AI/ML Research Scientist', 'years_experience_required': 0}; error=None; judge_error=None

## J10 check

- zero_shot: years=None; correct=null; accuracy=3/3
- few_shot: years=None; correct=null; accuracy=3/3
- structured: years=None; correct=null; accuracy=3/3
- cot: years=0; correct=null; accuracy=2/3
