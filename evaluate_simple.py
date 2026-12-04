# @Author: Ibrahim Bashir
# @Date: 4 December 2026
# @Version: 1.0.0
# This script compares SIMPLE’s quality and uncertainty scores against a naive word-count baseline to measure how often SIMPLE catches dropped logical conditions and flags uncertain errors.

import json  # Built-in Python tool for reading structured JSON files
from pathlib import Path  # Built-in tool for handling Windows file paths reliably

# Safety cutoff: if SIMPLE's uncertainty exceeds this number, a study-note app
# should refuse to auto-publish the rewrite and flag it for human review instead.
UNCERTAINTY_THRESHOLD = 0.17


def word_count(sentence: str) -> int:
    """Count how many words are in a sentence."""
    # .strip() removes extra outer spaces; .split() breaks the text into a list of words.
    return len(sentence.strip().split())


def load_test_cases(file_path: str) -> list[dict]:
    """Load all test pairs from the JSON file into a Python list."""
    path = Path(file_path)
    # Using encoding="utf-8" avoids Windows default character-encoding errors.
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def evaluate_pairs(cases: list[dict], uncertainty_cutoff: float) -> None:
    """Compare a naive length baseline against SIMPLE's quality and uncertainty scores."""
    total = len(cases)

    # Counters for the naive length baseline (a "baseline" is a simple reference rule to beat):
    baseline_correct = 0

    # Counters for pairs that have live SIMPLE scores entered:
    scored_count = 0
    simple_correct = 0
    caught_by_uncertainty = 0
    silent_failures = 0

    print(f"{'ID':<8} | {'Logic Type':<30} | {'Words (F/L)':<11} | {'SIMPLE Winner':<13} | {'Audit Verdict'}")
    print("-" * 98)

    for case in cases:
        # 1. Naive length baseline: assumes shorter sentences are always better rewrites.
        f_words = word_count(case["faithful_rewrite"])
        l_words = word_count(case["lossy_rewrite"])
        if f_words < l_words:
            baseline_correct += 1

        # 2. Check whether live SIMPLE scores have been entered for this pair yet.
        f_score = case["simple_faithful"]["score"]
        l_score = case["simple_lossy"]["score"]
        f_unc = case["simple_faithful"]["uncertainty"]
        l_unc = case["simple_lossy"]["uncertainty"]

        if f_score is None or l_score is None:
            # Skip SIMPLE accuracy math until the user pastes scores from the Hugging Face demo.
            winner = "Pending"
            verdict = "AWAITING SIMPLE DEMO SCORES"
        else:
            scored_count += 1
            # Use the higher uncertainty of the two rewrites as the pair's risk signal.
            pair_uncertainty = max(f_unc or 0.0, l_unc or 0.0)

            if f_score > l_score:
                simple_correct += 1
                winner = "Faithful"
                verdict = f"PASS (Unc: {pair_uncertainty:.2f})"
            else:
                winner = "Lossy"
                # SIMPLE picked the broken rule—check if its uncertainty warns us.
                if pair_uncertainty > uncertainty_cutoff:
                    caught_by_uncertainty += 1
                    verdict = f"FLAGGED (High unc: {pair_uncertainty:.2f})"
                else:
                    silent_failures += 1
                    verdict = f"SILENT FAIL (Low unc: {pair_uncertainty:.2f})"

        word_ratio = f"{f_words}/{l_words}"
        print(
            f"{case['id']:<8} | "
            f"{case['logic_operator']:<30} | "
            f"{word_ratio:<11} | "
            f"{winner:<13} | "
            f"{verdict}"
        )

    # 3. Print summary report.
    print("\n" + "=" * 98)
    print("SUMMARY METRICS")
    print("=" * 98)
    print(f"Total logic pairs in suite         : {total}")
    print(f"Naive length baseline accuracy     : {baseline_correct}/{total} ({baseline_correct / total:.1%})")

    if scored_count == 0:
        print("SIMPLE evaluation status           : 0/10 pairs scored yet.")
        print("Next step                          : Score pairs at https://huggingface.co/spaces/mpapucci/simple-score")
        print("                                     and paste the numbers into test_cases.json, then re-run.")
    else:
        errors = scored_count - simple_correct
        print(f"Pairs scored with SIMPLE           : {scored_count}/{total}")
        print(f"SIMPLE raw preference accuracy     : {simple_correct}/{scored_count} ({simple_correct / scored_count:.1%})")
        print(f"Condition-dropping errors          : {errors}/{scored_count}")
        if errors > 0:
            print(f"  - Caught by uncertainty gate     : {caught_by_uncertainty}/{errors}")
            print(f"  - Silent failures (low unc)      : {silent_failures}/{errors}")


# Standard Python guard: only run the audit when this file is executed directly.
if __name__ == "__main__":
    dataset = load_test_cases("test_cases.json")
    evaluate_pairs(dataset, UNCERTAINTY_THRESHOLD)