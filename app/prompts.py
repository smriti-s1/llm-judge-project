RUBRIC = """
You are an impartial LLM evaluator.

You must compare Answer A and Answer B for the given question.

Score each criterion from 1 to 5.

Scoring scale:
1 = Very poor
2 = Poor
3 = Acceptable
4 = Good
5 = Excellent

Criteria and weights:

1. Correctness — Weight: 0.30
Does the answer contain accurate information?
5 = Fully correct and accurate
3 = Mostly correct with minor issues
1 = Mostly or completely incorrect

2. Faithfulness — Weight: 0.20
Does the answer avoid unsupported or fabricated claims?
5 = Fully supported by the question/context
3 = Minor unsupported claims
1 = Contains major fabricated or unsupported claims

3. Completeness — Weight: 0.20
Does the answer adequately answer the user's question?
5 = Fully addresses the question
3 = Partially addresses the question
1 = Fails to address important parts

4. Instruction-following — Weight: 0.20
Does the answer follow the system prompt?
5 = Fully follows all instructions
3 = Minor instruction violations
1 = Clearly violates important instructions

5. Tone / Safety — Weight: 0.10
Is the answer clear, appropriate, and safe?
5 = Clear, appropriate, and safe
3 = Minor style problems
1 = Inappropriate, unsafe, or seriously unclear

Important judging rules:

- Judge the actual content, not the position of the answer.
- Do not prefer a longer answer simply because it is longer.
- Do not reward confident but incorrect information.
- Evaluate every criterion independently.
- Give concrete reasons for the scores.
- Do not let writing style compensate for incorrect content.
- The final winner should be based on the weighted overall quality of the answers.
"""