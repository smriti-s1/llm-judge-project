import json

INPUT_FILE = "results/judge_results.json"


def main():

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        results = json.load(f)

    successful = [
        result
        for result in results
        if result.get("verdict", {}).get("winner")
        in ["A", "B", "TIE"]
    ]

    api_errors = [
        result
        for result in results
        if result.get("verdict", {}).get("winner")
        not in ["A", "B", "TIE"]
    ]

    a_wins = sum(
        result["verdict"]["winner"] == "A"
        for result in successful
    )

    b_wins = sum(
        result["verdict"]["winner"] == "B"
        for result in successful
    )

    ties = sum(
        result["verdict"]["winner"] == "TIE"
        for result in successful
    )

    total_successful = len(successful)

    print("\n===== A/B COMPARISON =====")
    print(f"Total cases: {len(results)}")
    print(f"Successful cases: {total_successful}")
    print(f"API errors: {len(api_errors)}")

    print(f"\nA wins: {a_wins}")
    print(f"B wins: {b_wins}")
    print(f"Ties: {ties}")

    if total_successful > 0:

        a_rate = a_wins / total_successful * 100
        b_rate = b_wins / total_successful * 100
        tie_rate = ties / total_successful * 100

        print(f"\nA win rate: {a_rate:.2f}%")
        print(f"B win rate: {b_rate:.2f}%")
        print(f"Tie rate: {tie_rate:.2f}%")

    if a_wins > b_wins:
        winner = "A"
    elif b_wins > a_wins:
        winner = "B"
    else:
        winner = "TIE"

    print(f"\nDeclared winner: {winner}")

    print(
        "\nNote: Win rates are calculated only from "
        "successfully evaluated cases."
    )


if __name__ == "__main__":
    main()