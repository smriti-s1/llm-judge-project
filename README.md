# LLM-as-Judge Evaluation Pipeline

## 1. Project Overview

This project implements an LLM-as-Judge evaluation pipeline for comparing
two answers generated for the same question.

Instead of manually checking every answer, an LLM is used as an evaluator.
The judge receives the question, system instruction, Answer A and Answer B.
It evaluates both answers using a fixed rubric and produces a structured
verdict.

The evaluation includes:

- Correctness
- Faithfulness
- Completeness
- Instruction-following
- Tone / safety
- Overall winner
- Rationale
- Confidence

The project also contains additional checks for judge reliability and
common evaluation biases.

The main goal of the project is not only to decide which answer is better,
but also to check whether the judge itself behaves consistently.

---

# 2. Project Structure

```text
llm-judge-project/
│
├── app/
│   ├── analyze_results.py
│   ├── bias.py
│   ├── bias_probes.py
│   ├── judge.py
│   ├── prompts.py
│   ├── report.py
│   ├── test_api.py
│   ├── test_gemini.py
│   └── test_retest.py
│
├── data/
│   └── suite.json
│
├── logs/
│
├── results/
│   ├── judge_results.json
│   ├── position_bias.json
│   ├── suite_report.json
│   ├── test_retest.json
│   ├── bias_probes.json
│   └── bias_report.json
│
├── .env
├── .gitignore
├── README.md
└── requirements.txt