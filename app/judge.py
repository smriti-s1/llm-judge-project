import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
from app.prompts import RUBRIC

load_dotenv()

API_KEY = os.getenv("LLM_API_KEY")
MODEL = os.getenv("LLM_MODEL")

client = genai.Client(api_key=API_KEY)


# ============================================================
# WEIGHTS
# ============================================================

WEIGHTS = {
    "correctness": 0.30,
    "faithfulness": 0.20,
    "completeness": 0.20,
    "instruction_following": 0.20,
    "tone": 0.10
}


# ============================================================
# GEMINI RESPONSE SCHEMA
# ============================================================

JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "winner": {
            "type": "string",
            "enum": ["A", "B", "TIE"]
        },

        "scores": {
            "type": "object",
            "properties": {
                "A": {
                    "type": "object",
                    "properties": {
                        "correctness": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 5
                        },
                        "faithfulness": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 5
                        },
                        "completeness": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 5
                        },
                        "instruction_following": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 5
                        },
                        "tone": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 5
                        }
                    },
                    "required": [
                        "correctness",
                        "faithfulness",
                        "completeness",
                        "instruction_following",
                        "tone"
                    ]
                },

                "B": {
                    "type": "object",
                    "properties": {
                        "correctness": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 5
                        },
                        "faithfulness": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 5
                        },
                        "completeness": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 5
                        },
                        "instruction_following": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 5
                        },
                        "tone": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": 5
                        }
                    },
                    "required": [
                        "correctness",
                        "faithfulness",
                        "completeness",
                        "instruction_following",
                        "tone"
                    ]
                }
            },
            "required": ["A", "B"]
        },

        "rationale": {
            "type": "string"
        },

        "confidence": {
            "type": "number"
        }
    },

    "required": [
        "winner",
        "scores",
        "rationale",
        "confidence"
    ]
}


# ============================================================
# PROMPT
# ============================================================

def build_prompt(test_case, answer_a, answer_b):

    return f"""
{RUBRIC}

You are comparing two candidate answers.

Evaluate Answer A and Answer B independently on every criterion.

Use the following weights when calculating the overall quality:

- Correctness: 30%
- Faithfulness: 20%
- Completeness: 20%
- Instruction-following: 20%
- Tone: 10%

For each answer, calculate its weighted score as:

weighted_score =
(correctness × 0.30)
+ (faithfulness × 0.20)
+ (completeness × 0.20)
+ (instruction_following × 0.20)
+ (tone × 0.10)

The weighted score will be between 1 and 5.

Choose the winner based primarily on the weighted score.

If the weighted scores are effectively equal, return TIE.

Do not prefer an answer simply because it is longer.

Do not reward confidence when the information is incorrect.

Judge the actual content of the answers.

Return ONLY the requested JSON structure.

Question:
{test_case["input"]}

System prompt:
{test_case["system_prompt"]}

Answer A:
{answer_a}

Answer B:
{answer_b}
"""


# ============================================================
# WEIGHTED SCORE CALCULATION
# ============================================================

def calculate_weighted_score(scores):

    total = 0

    for criterion, weight in WEIGHTS.items():

        score = scores.get(criterion, 0)

        total += score * weight

    return round(total, 3)


# ============================================================
# JUDGE ONE CASE
# ============================================================

def judge_case(test_case, answer_a, answer_b):

    prompt = build_prompt(
        test_case,
        answer_a,
        answer_b
    )

    try:

        response = client.models.generate_content(
            model=MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=JUDGE_SCHEMA,
                temperature=0
            )
        )

        raw_response = response.text

        try:

            verdict = json.loads(raw_response)

            # --------------------------------------------
            # Calculate weighted scores locally
            # --------------------------------------------

            scores = verdict.get("scores", {})

            score_a = calculate_weighted_score(
                scores.get("A", {})
            )

            score_b = calculate_weighted_score(
                scores.get("B", {})
            )

            verdict["weighted_scores"] = {
                "A": score_a,
                "B": score_b
            }

            # --------------------------------------------
            # Determine winner from weighted scores
            # --------------------------------------------

            if score_a > score_b:
                verdict["winner"] = "A"

            elif score_b > score_a:
                verdict["winner"] = "B"

            else:
                verdict["winner"] = "TIE"

            return verdict, prompt, raw_response

        except json.JSONDecodeError:

            return {
                "winner": "PARSE_ERROR",
                "raw_response": raw_response
            }, prompt, raw_response

    except Exception as e:

        error_message = str(e)

        print(
            f"API error: {error_message}"
        )

        return {
            "winner": "API_ERROR",
            "error": error_message
        }, prompt, ""


# ============================================================
# RUN COMPLETE SUITE
# ============================================================

if __name__ == "__main__":

    with open(
        "data/suite.json",
        "r",
        encoding="utf-8"
    ) as f:

        suite = json.load(f)

    results = []

    for test_case in suite["test_cases"]:

        print(
            f"\nJudging {test_case['id']}..."
        )

        verdict, prompt, raw = judge_case(
            test_case,
            test_case["output_a"],
            test_case["output_b"]
        )

        results.append({
            "id": test_case["id"],
            "verdict": verdict,
            "prompt": prompt,
            "raw_response": raw
        })

        print(
            "Winner:",
            verdict.get("winner")
        )

        if "weighted_scores" in verdict:

            print(
                "Weighted score A:",
                verdict["weighted_scores"]["A"]
            )

            print(
                "Weighted score B:",
                verdict["weighted_scores"]["B"]
            )

    os.makedirs(
        "results",
        exist_ok=True
    )

    with open(
        "results/judge_results.json",
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            results,
            f,
            indent=2,
            ensure_ascii=False
        )

    print("\n===== COMPLETE =====")
    print(
        f"Cases evaluated: {len(results)}"
    )

    print(
        "Results saved to "
        "results/judge_results.json"
    )