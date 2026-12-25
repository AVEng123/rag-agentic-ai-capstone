# Week 5 Graded Mini Project - Prompt Lab Reflection

**Name:** Shubham Pandey
**Project:** Comparing Different LLM Prompting Strategies
**Environment:** Vocareum
**Execution Date:** 25 December 2026

## 1. Introduction

This project was my first practical attempt at comparing different prompting strategies using actual LLM responses and performance measurements.

Before starting this experiment, my understanding was that giving more detailed instructions to an LLM would generally help it produce better answers. However, after working through this project, I realised that the length of a prompt is not necessarily related to the accuracy of its output.

The main objective was to compare four prompting strategies: zero-shot, few-shot, structured prompting and chain-of-thought prompting.

I used the 10 job descriptions provided in the assignment dataset. For each job description, the model had to extract three pieces of information:

1. Company name
2. Job role
3. Minimum years of experience required

I used GPT-4o-mini for extracting the information and GPT-4o for the LLM-as-a-Judge evaluation.

The experiment involved 40 extraction calls, with each prompting strategy tested against the same 10 job descriptions. I then compared the extracted information against the provided golden dataset.

All 40 extraction calls and all 40 judge evaluations completed successfully.

## 2. Understanding the Different Prompting Strategies

Before comparing the results, I tried to understand how the four prompting strategies were different from one another.

### Zero-shot Prompting

In zero-shot prompting, I provided the job description and directly asked the model to extract the required information.

There were no examples showing the model how to answer.

I understood this as the simplest approach because the model had to interpret the instructions and produce the output based only on the given job description.

### Few-shot Prompting

In few-shot prompting, I included a few examples before giving the actual job description.

These examples showed the model what information to extract and how the final JSON output should look.

I found this approach interesting because the examples were not part of the actual evaluation dataset. They were only used to demonstrate the expected format and extraction behaviour.

### Structured Prompting

For structured prompting, I provided more specific instructions about the expected output.

The prompt defined the required JSON fields and explained how to handle different experience requirements, such as numerical ranges, approximate values and missing information.

This approach was intended to reduce ambiguity and make the output more consistent.

### Chain-of-Thought Prompting

In chain-of-thought prompting, I asked the model to briefly explain how it identified the company name, job role and experience requirement before providing the final JSON.

Initially, I expected this strategy to perform better because the model was explaining its reasoning instead of directly returning an answer.

However, the actual results were different from what I expected.

## 3. Results of the Experiment

After executing the Python program in Vocareum, I obtained the following results.

The results I recorded for each strategy were:

Zero-shot --> Accuracy: 93.3%, Parsing: 100%, Judge score: 4.0/4, Median response time: 1.696 seconds.

Few-shot --> Accuracy: 100%, Parsing: 100%, Judge score: 4.0/4, Median response time: 1.353 seconds.

Structured prompting --> Accuracy: 96.7%, Parsing: 100%, Judge score: 4.0/4, Median response time: 1.294 seconds.

Chain-of-thought --> Accuracy: 90%, Parsing: 100%, Judge score: 3.8/4, Median response time: 2.844 seconds.

All four strategies successfully produced responses that could be parsed into the required JSON structure.

However, their accuracy was different.

Few-shot prompting achieved the highest accuracy, with all 30 extracted fields matching the golden dataset.

Structured prompting came second, followed by zero-shot prompting.

Chain-of-thought prompting had the lowest accuracy and also took the longest time.

## 4. Which Prompting Strategy Worked Best?

Based on the results, I found that few-shot prompting worked best for this particular information-extraction task.

It achieved 100% accuracy across all 10 job descriptions.

This means the model correctly extracted the company name, job role and experience requirement for every example in the dataset.

I think one possible reason is that the examples helped the model understand both the expected output format and how to interpret different experience requirements.

The few-shot prompt included examples showing how to handle a stated minimum, zero experience and an unspecified experience requirement.

These examples were useful because the evaluation dataset also contained similar situations.

Structured prompting also performed well, achieving 96.7% accuracy.

It was slightly faster than few-shot prompting, with a median latency of 1.294 seconds compared with 1.353 seconds.

However, if I had to select one strategy based mainly on correctness, I would choose few-shot prompting.

I would also consider structured prompting when response time and lower extraction cost are more important.

## 5. Cost and Response Time Comparison

Another part of this project was understanding that prompting strategies can have different costs and response times.

The measured extraction costs for the 10 calls in each strategy were:

The extraction costs recorded for the 10 calls under each strategy were:

Zero-shot --> $0.000319

Few-shot --> $0.000467

Structured prompting --> $0.000340

Chain-of-thought --> $0.001015

These are estimated costs calculated from token usage using the pricing assumptions in the project code.

Zero-shot prompting had the lowest extraction cost.

Few-shot prompting was slightly more expensive because the prompt contained additional examples.

Chain-of-thought prompting had the highest extraction cost because it generated longer responses containing explanations.

Its median latency was also 2.844 seconds, which was noticeably higher than the other strategies.

One important thing I learned here is that generating more text does not automatically mean the output will be more accurate.

For this task, chain-of-thought prompting required more tokens and more time but still produced the lowest accuracy.

The LLM judge was evaluated separately, and its cost was recorded separately from the extraction cost.

## 6. Important Errors and Observations

This was probably the most useful part of the experiment for me because it helped me understand why simply checking whether a model returns an answer is not enough.

### Observation 1: The J10 Null-Value Problem

The most important error occurred in job J10.

The job description was for an AI/ML Research Scientist at Cyberdyne Systems.

The advertisement did not specify a minimum number of years of experience.

According to the golden dataset, the correct value was:

    "years_experience_required": null

The zero-shot, few-shot and structured strategies returned the correct value.

However, chain-of-thought prompting returned:

    "years_experience_required": 0

Initially, these two values might appear similar, but they represent different information.

A value of 0 means that the job explicitly requires no previous experience.

A value of null means that the job advertisement does not provide this information.

For example, a job advertisement saying "Fresh graduates are welcome, no experience required" should return 0.

However, if the advertisement does not mention any experience requirement, the model should return null rather than assume that no experience is required.

This helped me understand why missing information must be handled carefully in information-extraction tasks.

### Observation 2: Company Name Formatting Differences

Another issue occurred with company names such as Northwind Ltd and Wonka Confectionery Ltd.

Some model responses included a full stop after "Ltd", while the golden dataset did not include it.

For example:

Golden dataset:

    Northwind Ltd

Model response:

    Northwind Ltd.

The company was essentially identified correctly, but the exact-match comparison counted the additional punctuation as an error.

I understood from this that evaluation results can depend on how strictly the output is compared against the reference data.

For some applications, this difference might not matter.

However, in systems where exact values are required, even small formatting differences can cause validation failures.

### Observation 3: LLM-as-a-Judge Versus Exact Matching

The project also used GPT-4o as an LLM judge to evaluate the extracted information.

I noticed that the judge sometimes gave a full score even when the exact-match evaluation reported a mismatch.

This happened mainly with punctuation differences in company names.

The judge appeared to accept the meaning of the answer, while the exact-match method compared the actual text.

This showed me that the two evaluation methods are useful for different purposes.

Exact matching is useful when the output must follow a specific reference value.

LLM-as-a-Judge can help evaluate whether an answer is meaningful and acceptable even when the wording is slightly different.

However, I would not depend entirely on the judge because it may accept answers that do not meet strict formatting requirements.

## 7. Which Strategy Would I Use in My Own Work?

I work in embedded software engineering, where technical documents and software requirements often contain specific fields, values and conditions.

While doing this assignment, I could relate the information-extraction task to reading technical specifications.

For example, a technical document may contain field names, bit lengths, identifiers, optional parameters and numerical ranges.

If an LLM is used to extract this information, it is important that it does not invent missing values.

Based on the results of this project, I would prefer few-shot prompting for similar tasks.

I could provide examples showing the correct way to extract fields and handle optional or missing information.

However, I would also use validation checks to compare the extracted information against the original source.

In embedded software, a small difference in a numerical value or field definition can affect the correctness of an implementation.

Therefore, I think a combination of clear prompting, reference data and deterministic validation would be more reliable than depending only on the LLM output.

## 8. What Would I Improve If I Had More Time?

If I had another day to work on this project, I would make a few improvements.

First, I would increase the number of job descriptions in the dataset.

The current dataset contains only 10 examples. Although it was enough to compare the four strategies, a larger dataset would provide a better understanding of how consistently each strategy performs.

Second, I would include more difficult examples.

For example, I would add job descriptions containing multiple job roles, unclear company names, optional experience requirements and conflicting experience information.

Third, I would repeat the experiment multiple times.

This would help me understand whether the results remain consistent or change between executions.

Fourth, I would improve the comparison logic for minor formatting differences.

For example, I would consider normalising punctuation and extra spaces before comparing company names.

However, I would still treat incorrect numerical values and missing information as genuine errors.

Finally, I would investigate whether shorter prompts could provide similar accuracy with lower cost and latency.

## 9. Final Learning and Conclusion

Overall, this project helped me understand prompting strategies in a more practical way.

Before running the experiment, I assumed that providing more explanation and detailed instructions would generally improve the model's performance.

After comparing the results, I realised that this is not always true.

Few-shot prompting performed best for the given dataset, while chain-of-thought prompting produced longer responses, took more time and made more mistakes.

I also learned that evaluating an LLM requires more than checking whether it returns a valid response.

The output must be compared against reference answers, and errors need to be analysed to understand why they occurred.

The J10 example was particularly useful because it showed the difference between missing information and an explicitly stated zero value.

My main takeaway is that prompting strategies should be selected based on measured performance rather than assumptions about which prompt looks more detailed or advanced.

For future projects, I would focus on clear examples, consistent output formats and proper validation of extracted information.

## 10. Answers to the Assignment Reflection Questions

### 1. Which strategy won, and on what dimension? (Accuracy? Parse rate? Cost?)

Based on my experiment, few-shot prompting was the overall winner because it achieved 100% accuracy, meaning all 30 extracted fields matched the golden dataset.

All four strategies achieved 100% parsing success, so parsing was not a deciding factor.

When I compared costs, zero-shot was the cheapest at $0.000319 for 10 extraction calls. Few-shot cost $0.000467, which was slightly higher because it included additional examples.

Structured prompting was the fastest, with a median response time of 1.294 seconds.

So, I understood that there was no single strategy that performed best in every measurement.

Accuracy --> Few-shot

Parsing success --> All four strategies performed equally well

Lowest extraction cost --> Zero-shot

Lowest median latency --> Structured prompting

Overall preference --> Few-shot, because accuracy was my main priority for this extraction task.

### 2. What surprised you? Either a strategy worked better than expected, or worse, or a specific snippet failed in a way you didn't predict.

The biggest surprise for me was the performance of chain-of-thought prompting.

Initially, I expected it to perform better because the model was asked to explain how it identified each field before returning the final answer.

However, it achieved only 90% accuracy and had the highest extraction cost and latency.

The J10 example helped me understand the problem more clearly.

The advertisement did not specify a minimum experience requirement. The correct answer was null, but chain-of-thought returned 0.

This was an important mistake because zero experience required and experience not specified are not the same thing.

I was also surprised that the LLM judge accepted some punctuation differences in company names, while exact matching treated them as errors.

### 3. For *your* capstone domain, which strategy would you reach for first? Justify in 2-3 sentences.

For my embedded software engineering domain, I would start with few-shot prompting because technical specifications often contain fields, numerical values and optional information that must be extracted accurately. Providing a few examples could help the model understand the expected format and avoid making assumptions about missing values. I would still validate the extracted information against the original specification before using it in an implementation.

### 4. If you had another day, what would you try next? (Different model? More snippets? Different prompts?)

If I had another day, I would first increase the dataset beyond the current 10 job descriptions.

I would add more examples involving missing experience requirements, numerical ranges, unclear company names and multiple roles.

I would also test a revised chain-of-thought prompt that explicitly explains the difference between null and 0, because this was one of the main errors observed in the experiment.

Another thing I would try is running the same experiment with a different extraction model to see whether the results change.

Finally, I would repeat the experiment several times to check whether few-shot prompting continues to perform best or whether the results vary between runs.
