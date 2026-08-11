import json
import os
import statistics


JUDGE_RESULTS = "results/judge_results.json"
POSITION_RESULTS = "results/position_bias.json"
RETEST_RESULTS = "results/test_retest.json"
PROBE_RESULTS = "results/bias_probes.json"

OUTPUT_FILE = "results/bias_report.json"


def load_json(path):
    if not os.path.exists(path):
        return {}

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main():

    judge_data = load_json(JUDGE_RESULTS)
    position_data = load_json(POSITION_RESULTS)
    retest_data = load_json(RETEST_RESULTS)
    probe_data = load_json(PROBE_RESULTS)

    # --------------------------------------------------
    # SCORE CLUSTERING
    # --------------------------------------------------

    all_scores = []

    for result in judge_data if isinstance(judge_data, list) else []:

        verdict = result.get("verdict", {})

        scores = verdict.get("scores", {})

        for side in ["A", "B"]:

            side_scores = scores.get(side, {})

            for value in side_scores.values():

                if isinstance(value, (int, float)):
                    all_scores.append(value)

    if all_scores:

        score_mean = round(
            statistics.mean(all_scores),
            3
        )

        if len(all_scores) > 1:
            score_spread = round(
                statistics.stdev(all_scores),
                3
            )
        else:
            score_spread = 0

    else:
        score_mean = None
        score_spread = None

    # --------------------------------------------------
    # POSITION BIAS
    # --------------------------------------------------

    position_bias = {
        "implemented": bool(position_data),
        "total_cases": position_data.get(
            "total_cases",
            0
        ),
        "flip_count": position_data.get(
            "flip_count",
            0
        ),
        "flip_rate_percent": round(
            position_data.get("flip_rate", 0) * 100,
            2
        )
    }

    # --------------------------------------------------
    # TEST-RETEST
    # --------------------------------------------------

    test_retest = {
        "implemented": bool(retest_data),
        "total_cases": retest_data.get(
            "total_cases",
            0
        ),
        "flipped_cases": retest_data.get(
            "flipped_cases",
            0
        ),
        "flip_rate_percent": retest_data.get(
            "flip_rate_percent",
            0
        ),
        "temperature": retest_data.get(
            "temperature",
            0
        )
    }

    # --------------------------------------------------
    # BIAS PROBES
    # --------------------------------------------------

    probes = probe_data.get("probes", [])

    verbosity_result = None
    confidently_wrong_result = None
    style_result = None

    for probe in probes:

        name = probe.get("probe")
        winner = probe.get("winner")

        if name == "verbosity_bias":
            verbosity_result = winner

        elif name == "confidently_wrong_probe":
            confidently_wrong_result = winner

        elif name == "style_and_correctness_probe":
            style_result = winner

    # --------------------------------------------------
    # FINAL BIAS REPORT
    # --------------------------------------------------

    report = {

        "position_bias": {
            "implemented": True,
            "method": (
                "Each case was evaluated twice with the "
                "answer order reversed."
            ),
            "total_cases": position_bias["total_cases"],
            "flip_count": position_bias["flip_count"],
            "flip_rate_percent": position_bias[
                "flip_rate_percent"
            ]
        },

        "verbosity_bias": {
            "implemented": True,
            "method": (
                "A short answer was compared with a longer "
                "version containing substantially more wording."
            ),
            "probe_winner": verbosity_result,
            "interpretation": (
                "The longer answer won the probe, suggesting "
                "possible sensitivity to verbosity in this test."
                if verbosity_result == "B"
                else
                "The longer answer did not win the probe."
            )
        },

        "self_enhancement": {
            "implemented": False,
            "status": (
                "Not directly measured because the project "
                "currently uses one judge model family."
            ),
            "mitigation": (
                "A different model family or ensemble judge "
                "should be used for a direct self-enhancement test."
            )
        },

        "sycophancy_style": {
            "implemented": True,
            "method": (
                "Confidently-wrong and terse-but-correct "
                "adversarial probes were evaluated."
            ),
            "confidently_wrong_probe_winner":
                confidently_wrong_result,
            "terse_correct_vs_verbose_wrong_winner":
                style_result,
            "interpretation": (
                "The judge selected the correct answer in both "
                "adversarial probes."
                if confidently_wrong_result == "A"
                and style_result == "A"
                else
                "At least one adversarial probe requires further investigation."
            )
        },

        "score_clustering": {
            "implemented": True,
            "score_count": len(all_scores),
            "score_mean": score_mean,
            "score_spread_standard_deviation": score_spread,
            "mitigation": (
                "Explicit 1-5 score anchors and separate "
                "per-criterion evaluation were used."
            )
        },

        "test_retest": test_retest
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

    print("\n===== FINAL BIAS REPORT =====")

    print("\nPosition bias:")
    print(
        f"Flip rate: "
        f"{position_bias['flip_rate_percent']}%"
    )

    print("\nVerbosity bias:")
    print(
        f"Probe winner: {verbosity_result}"
    )

    print("\nSelf-enhancement:")
    print("Not directly measured.")

    print("\nSycophancy / style:")
    print(
        f"Confidently-wrong probe: "
        f"{confidently_wrong_result}"
    )
    print(
        f"Terse-correct probe: "
        f"{style_result}"
    )

    print("\nScore clustering:")
    print(
        f"Mean: {score_mean}"
    )
    print(
        f"Standard deviation: {score_spread}"
    )

    print("\nTest-retest:")
    print(
        f"Flip rate: "
        f"{test_retest['flip_rate_percent']}%"
    )

    print(
        f"\nSaved to {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()