import json
import os

from app.judge import judge_case


INPUT_FILE = "data/suite.json"
OUTPUT_FILE = "results/test_retest.json"

RERUNS = 2


def main():

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        suite = json.load(f)

    # Only first 2 cases to keep API usage low
    test_cases = suite["test_cases"][:2]

    results = []

    for test_case in test_cases:

        print(f"\nTesting {test_case['id']}...")

        winners = []

        for run in range(1, RERUNS + 1):

            verdict, _, _ = judge_case(
                test_case,
                test_case["output_a"],
                test_case["output_b"]
            )

            winner = verdict.get("winner")

            winners.append(winner)

            print(f"Run {run}: {winner}")

        flipped = len(set(winners)) > 1

        results.append({
            "id": test_case["id"],
            "runs": winners,
            "flipped": flipped
        })

    total = len(results)

    flip_count = sum(
        1
        for result in results
        if result["flipped"]
    )

    flip_rate = (
        flip_count / total * 100
        if total > 0
        else 0
    )

    report = {
        "method": "Test-retest reliability",
        "temperature": 0,
        "reruns_per_case": RERUNS,
        "total_cases": total,
        "flipped_cases": flip_count,
        "flip_rate_percent": round(flip_rate, 2),
        "cases": results
    }

    os.makedirs("results", exist_ok=True)

    with open(
        OUTPUT_FILE,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            report,
            f,
            indent=2,
            ensure_ascii=False
        )

    print("\n===== TEST-RETEST RESULT =====")
    print("Total cases:", total)
    print("Flipped cases:", flip_count)
    print(f"Test-retest flip rate: {flip_rate:.2f}%")
    print("Temperature: 0")
    print(f"Saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()