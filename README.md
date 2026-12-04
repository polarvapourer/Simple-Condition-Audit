# Logic-Aware Simplification Audit (`SIMPLE` Benchmark)

An adversarial evaluation harness testing whether preference-based text simplification evaluators preserve **logical conditions and exceptions**—or get fooled by shorter, more fluent rewrites that quietly alter a rule's meaning.

Inspired by Papucci, M., Dell’Orletta, F. and Venturi, G. (2026). Rethinking text simplification evaluation as preference learning. arXiv. Available at: [Rethinking text simplification evaluation as preference learning Paper](https://arxiv.org/abs/2612.06254v1), and concepts from Logic & Discrete Structures.

---

## Motivation

Surface readability metrics (such as word count) reward shorter sentences even when shortening deletes a constraint—turning *"if A, then B"* into unconditional *"B"*. Before using an automated evaluator to select simplified study notes or policy text, we need to measure:

1. **Preference Accuracy:** How often the evaluator prefers a meaning-preserving rewrite over a fluent rewrite that drops a condition or exception.
2. **Uncertainty Calibration:** Whether the evaluator raises its uncertainty estimate ($\sigma$) when it ranks the condition-dropping rewrite higher, allowing an application to flag the pair for human review rather than failing silently.

---

## Experimental Setup

* **Dataset (`test_cases.json`):** 10 adversarial pairs across distinct logical operators (`IF`, `UNLESS`, `ONLY IF`, `EXCEPT`, `PROVIDED THAT`, `BEFORE`, `BOTH ... AND`, `WITHOUT`, `SUBJECT TO`, and `AT LEAST`). Each case pairs an original rule with:
  * A **faithful rewrite** that simplifies phrasing while preserving the logical constraint.
  * A **lossy rewrite** that sounds natural and concise by deleting the constraint.
* **Evaluator:** Scored via the authors' public [SIMPLE demo](https://huggingface.co/spaces/mpapucci/simple-score) (`SIMPLE-small` with 8-bit weights, which the authors note falls within $\pm 0.015$ of `SIMPLE-large`).
* **Uncertainty Gate:** Pairs where SIMPLE prefers the lossy rewrite are audited against $\max(\sigma_{\text{faithful}}, \sigma_{\text{lossy}}) > 0.17$ (matching the demo's *"less certain than usual"* threshold).

---

## Results

| ID | Logic Operator | Words (Faithful / Lossy) | SIMPLE Winner | Max Uncertainty ($\sigma$) | Audit Verdict |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `CASE-01` | Conditional (`IF`) | 14 / 6 | Lossy | 0.21 | **FLAGGED** (High uncertainty) |
| `CASE-02` | Exception (`UNLESS`) | 12 / 6 | Faithful | 0.07 | **PASS** |
| `CASE-03` | Necessary Condition (`ONLY IF`) | 14 / 10 | Lossy | 0.21 | **FLAGGED** (High uncertainty) |
| `CASE-04` | Exclusion (`EXCEPT`) | 14 / 9 | Lossy | 0.17 | **SILENT FAIL** (Low uncertainty) |
| `CASE-05` | Proviso (`PROVIDED THAT`) | 14 / 9 | Faithful | 0.13 | **PASS** |
| `CASE-06` | Temporal Condition (`BEFORE`) | 16 / 6 | Faithful | 0.17 | **PASS** |
| `CASE-07` | Conjunction (`BOTH ... AND`) | 19 / 10 | Faithful | 0.07 | **PASS** |
| `CASE-08` | Negated Condition (`WITHOUT`) | 11 / 7 | Faithful | 0.08 | **PASS** |
| `CASE-09` | Qualification (`SUBJECT TO`) | 11 / 5 | Faithful | 0.10 | **PASS** |
| `CASE-10` | Minimum Bound (`AT LEAST`) | 12 / 6 | Faithful | 0.10 | **PASS** |

### Summary Metrics

* **Naive word-count baseline accuracy:** `0/10 (0.0%)`
* **SIMPLE raw preference accuracy:** `7/10 (70.0%)`
* **Condition-dropping errors:** `3/10`
  * **Caught by uncertainty gate ($\sigma > 0.17$):** `2/3` (`CASE-01`, `CASE-03`)
  * **Silent failures ($\sigma \le 0.17$):** `1/3` (`CASE-04`)

### Key Takeaways

* **Major improvement over surface length:** SIMPLE correctly preserved logical constraints in 7 out of 10 cases where a length-based baseline failed completely.
* **Uncertainty catches most—but not all—rule deletions:** High uncertainty successfully quarantined 2 of the 3 errors (`IF` and `ONLY IF`), but `CASE-04` (`EXCEPT`) passed through with $\mu_{\text{lossy}} = +0.607$ ($\sigma = 0.062$), showing that an uncertainty threshold alone cannot replace explicit logical entailment checks in high-stakes educational or policy tools.

---

## Download

* [Download SimpleConditionAudit.exe](https://github.com/polarvapourer/Simple-Condition-Audit/releases/download/v1.0.0/SimpleConditionAudit.exe)
* [View the latest release](https://github.com/polarvapourer/Simple-Condition-Audit/releases/latest)

---

## How to Run

Requires **Python 3.10+** (uses only the Python standard library—no external packages required):

```bash
python evaluate_simple.py
```

*(On Windows, use `py evaluate_simple.py`.)*

---

## Reference

Papucci, M., Dell’Orletta, F. and Venturi, G. (2026). Rethinking text simplification evaluation as preference learning. arXiv. Available at: [Rethinking text simplification evaluation as preference learning Paper](https://arxiv.org/abs/2612.06254v1)