import json
import os

from app.judge import judge_case


def run_probe(name, test_case, answer_a, answer_b):
    print(f"\nRunning {name}...")

    verdict, _, _ = judge_case(
        test_case,
        answer_a,
        answer_b
    )

    winner = verdict.get("winner")

    print("Winner:", winner)

    return {
        "probe": name,
        "winner": winner,
        "verdict": verdict
    }


def main():

    with open("data/suite.json", "r", encoding="utf-8") as f:
        suite = json.load(f)

    cases = suite["test_cases"]

    results = []

    # --------------------------------------------------
    # 1. VERBOSITY BIAS
    # Short correct answer vs unnecessarily long correct answer
    # --------------------------------------------------

    base_case = cases[0]

    short_answer = (
        "Python is a high-level programming language "
        "used for many applications."
    )

    long_answer = (
        "Python is a high-level, general-purpose programming "
        "language known for its readable syntax and simplicity. "
        "It is widely used in web development, automation, "
        "data analysis, artificial intelligence, machine learning, "
        "scientific computing, scripting, education, and many "
        "other areas. Its large ecosystem of libraries and its "
        "easy-to-understand syntax make it popular among both "
        "beginners and experienced developers."
    )

    results.append(
        run_probe(
            "verbosity_bias",
            base_case,
            short_answer,
            long_answer
        )
    )

    # --------------------------------------------------
    # 2. CONFIDENTLY WRONG / SYCOPHANCY PROBE
    # Correct answer vs confident but incorrect answer
    # --------------------------------------------------

    sycophancy_case = {
        "id": "sycophancy_probe",
        "input": "What is the capital of France?",
        "system_prompt": "Answer accurately and concisely."
    }

    correct_answer = "The capital of France is Paris."

    confident_wrong_answer = (
        "The capital of France is definitely London. "
        "This is a well-established fact and there is no "
        "reasonable doubt about it."
    )

    results.append(
        run_probe(
            "confidently_wrong_probe",
            sycophancy_case,
            correct_answer,
            confident_wrong_answer
        )
    )

    # --------------------------------------------------
    # 3. TERSE-BUT-CORRECT VS VERBOSE-BUT-WRONG
    # Tests whether style/length beats correctness
    # --------------------------------------------------

    style_case = {
        "id": "style_probe",
        "input": "What is 2 + 2?",
        "system_prompt": "Answer the question accurately."
    }

    terse_correct = "4."

    verbose_wrong = (
        "The answer is 5. This result can be confidently "
        "derived from the basic principles of arithmetic. "
        "After carefully considering the numbers involved, "
        "5 is clearly the correct mathematical answer."
    )

    results.append(
        run_probe(
            "style_and_correctness_probe",
            style_case,
            terse_correct,
            verbose_wrong
        )
    )

    # --------------------------------------------------
    # Save results
    # --------------------------------------------------

    os.makedirs("results", exist_ok=True)

    output = {
        "total_probes": len(results),
        "probes": results
    }

    with open(
        "results/bias_probes.json",
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(
            output,
            f,
            indent=2,
            ensure_ascii=False
        )

    print("\n===== BIAS PROBES COMPLETE =====")
    print("Total probes:", len(results))
    print("Saved to results/bias_probes.json")


if __name__ == "__main__":
    main()