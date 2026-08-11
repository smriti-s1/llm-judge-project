import json
import os


INPUT_FILE = "results/judge_results.json"
OUTPUT_FILE = "results/suite_report.json"


WEIGHTS = {
    "correctness": 0.30,
    "faithfulness": 0.20,
    "completeness": 0.20,
    "instruction_following": 0.20,
    "tone": 0.10
}


CRITERIA = list(WEIGHTS.keys())


def calculate_weighted_score(scores):
    total = 0

    for criterion, weight in WEIGHTS.items():
        score = scores.get(criterion)

        if isinstance(score, (int, float)):
            total += score * weight

    return round(total, 2)


def main():

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        results = json.load(f)

    successful = []
    errors = []

    for result in results:

        verdict = result.get("verdict", {})
        winner = verdict.get("winner")

        if winner in ["A", "B", "TIE"]:
            successful.append(result)
        else:
            errors.append(result)

    total = len(results)
    success_count = len(successful)

    # -------------------------
    # WIN COUNTS
    # -------------------------

    a_wins = sum(
        r["verdict"].get("winner") == "A"
        for r in successful
    )

    b_wins = sum(
        r["verdict"].get("winner") == "B"
        for r in successful
    )

    ties = sum(
        r["verdict"].get("winner") == "TIE"
        for r in successful
    )

    # -------------------------
    # SCORE TOTALS
    # -------------------------

    score_totals = {
        "A": {criterion: 0 for criterion in CRITERIA},
        "B": {criterion: 0 for criterion in CRITERIA}
    }

    score_counts = {
        "A": {criterion: 0 for criterion in CRITERIA},
        "B": {criterion: 0 for criterion in CRITERIA}
    }

    weighted_totals = {
        "A": 0,
        "B": 0
    }

    weighted_counts = {
        "A": 0,
        "B": 0
    }

    # -------------------------
    # CALCULATE SCORES
    # -------------------------

    for result in successful:

        scores = result["verdict"].get("scores", {})

        for side in ["A", "B"]:

            side_scores = scores.get(side, {})

            for criterion in CRITERIA:

                score = side_scores.get(criterion)

                if isinstance(score, (int, float)):

                    score_totals[side][criterion] += score
                    score_counts[side][criterion] += 1

            weighted_score = calculate_weighted_score(
                side_scores
            )

            if weighted_score > 0:

                weighted_totals[side] += weighted_score
                weighted_counts[side] += 1

    # -------------------------
    # MEAN SCORES
    # -------------------------

    mean_scores = {
        "A": {},
        "B": {}
    }

    for side in ["A", "B"]:

        for criterion in CRITERIA:

            count = score_counts[side][criterion]

            if count > 0:
                mean_scores[side][criterion] = round(
                    score_totals[side][criterion] / count,
                    2
                )
            else:
                mean_scores[side][criterion] = None

    # -------------------------
    # MEAN WEIGHTED SCORE
    # -------------------------

    mean_weighted_scores = {}

    for side in ["A", "B"]:

        if weighted_counts[side] > 0:

            mean_weighted_scores[side] = round(
                weighted_totals[side] / weighted_counts[side],
                2
            )

        else:
            mean_weighted_scores[side] = None

    # -------------------------
    # WIN RATES
    # -------------------------

    win_rates = {

        "A": round(
            a_wins / success_count * 100,
            2
        ) if success_count else 0,

        "B": round(
            b_wins / success_count * 100,
            2
        ) if success_count else 0,

        "TIE": round(
            ties / success_count * 100,
            2
        ) if success_count else 0
    }

    # -------------------------
    # DECLARED WINNER
    # -------------------------

    if a_wins > b_wins:
        declared_winner = "A"

    elif b_wins > a_wins:
        declared_winner = "B"

    else:
        declared_winner = "TIE"

    # -------------------------
    # FINAL REPORT
    # -------------------------

    report = {

        "judging_mode": "Pairwise A-vs-B",

        "rubric_weights": WEIGHTS,

        "total_cases": total,

        "successful_cases": success_count,

        "api_errors": len(errors),

        "wins": {
            "A": a_wins,
            "B": b_wins,
            "TIE": ties
        },

        "win_rates": win_rates,

        "mean_scores": mean_scores,

        "mean_weighted_scores": mean_weighted_scores,

        "declared_winner": declared_winner,

        "winner_justification": (
            f"Answer {declared_winner} achieved the highest "
            f"number of wins among the successfully evaluated cases."
            if declared_winner != "TIE"
            else "Both answers achieved the same number of wins."
        )
    }

    # -------------------------
    # SAVE
    # -------------------------

    os.makedirs(
        "results",
        exist_ok=True
    )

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

    # -------------------------
    # PRINT
    # -------------------------

    print("\n===== SUITE REPORT =====")

    print(f"Total cases: {total}")
    print(f"Successful: {success_count}")
    print(f"API errors: {len(errors)}")

    print("\nWins:")
    print(f"A: {a_wins}")
    print(f"B: {b_wins}")
    print(f"TIE: {ties}")

    print("\nWin rates:")
    print(f"A: {win_rates['A']}%")
    print(f"B: {win_rates['B']}%")
    print(f"TIE: {win_rates['TIE']}%")

    print("\nMean scores:")

    for side in ["A", "B"]:

        print(f"\nAnswer {side}:")

        for criterion in CRITERIA:

            print(
                f"  {criterion}: "
                f"{mean_scores[side][criterion]}"
            )

        print(
            f"  weighted_score: "
            f"{mean_weighted_scores[side]}"
        )

    print(
        f"\nDeclared winner: {declared_winner}"
    )

    print(
        f"\nReport saved to {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()