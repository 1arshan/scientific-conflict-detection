"""Compare the model outputs with the gold labels and build the results table.
Step 1:  python src/evaluate.py            -> fills type_correct automatically, creates results/scores.csv
Step 2:  open results/scores.csv and fill claim_correct (yes/no) and explanation_score (1-5) BY HAND
Step 3:  python src/evaluate.py            -> prints the markdown comparison table for the report
Optional: python src/evaluate.py --judge   -> adds an LLM-judge SUGGESTION in judge_* columns (verify before use)
"""
import argparse, csv, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT = Path(__file__).resolve().parent.parent
SCORES = ROOT / "results" / "scores.csv"
FIELDS = ["pair_id", "strategy", "gold_type", "pred_type", "type_correct",
          "claim_correct", "explanation_score", "notes", "judge_claim", "judge_expl", "judge_reason"]


def load_existing() -> dict:
    if not SCORES.exists():
        return {}
    with SCORES.open() as f:
        return {(r["pair_id"], r["strategy"]): r for r in csv.DictReader(f)}


def judge(gold: dict, pred: dict) -> dict:
    from llm import ask_json
    prompt = (
        "You are grading a model's answer about a conflict between two papers against a gold label.\n"
        f"GOLD claim: {gold['conflicting_claim']}\nGOLD explanation: {gold['explanation']}\n\n"
        f"MODEL claim: {pred.get('conflicting_claim')}\nMODEL explanation: {pred.get('explanation')}\n\n"
        'Return ONLY JSON: {"claim_correct": "yes" or "no" (does the model identify the same core disagreement?), '
        '"explanation_score": integer 1-5 (5 = matches the gold reasoning, 1 = wrong or generic), "reason": "<one sentence>"}')
    out, _ = ask_json(prompt)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--judge", action="store_true")
    args = ap.parse_args()

    existing = load_existing()
    rows = []
    for path in sorted((ROOT / "outputs").glob("ahmad-pair*_*.json")):
        rec = json.loads(path.read_text())
        gold = json.loads((ROOT / "gold" / f"{rec['pair_id']}.json").read_text())
        pred = rec["prediction"]
        key = (rec["pair_id"], rec["strategy"])
        row = existing.get(key, {k: "" for k in FIELDS})
        row.update(pair_id=rec["pair_id"], strategy=rec["strategy"], gold_type=gold["conflict_type"],
                   pred_type=pred.get("conflict_type", ""),
                   type_correct="yes" if pred.get("conflict_type") == gold["conflict_type"] else "no")
        if args.judge and not row.get("judge_claim"):
            j = judge(gold, pred)
            row.update(judge_claim=j.get("claim_correct", ""), judge_expl=j.get("explanation_score", ""),
                       judge_reason=j.get("reason", ""))
        rows.append(row)

    SCORES.parent.mkdir(exist_ok=True)
    with SCORES.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows({k: r.get(k, "") for k in FIELDS} for r in rows)

    print("\n| Pair | Strategy | Gold type | Predicted type | Type OK | Claim OK | Expl. (1-5) |")
    print("|---|---|---|---|---|---|---|")
    for r in rows:
        print(f"| {r['pair_id']} | {r['strategy']} | {r['gold_type']} | {r['pred_type']} | {r['type_correct']} "
              f"| {r.get('claim_correct') or '?'} | {r.get('explanation_score') or '?'} |")
    print(f"\nSaved {SCORES.relative_to(ROOT)}. Fill claim_correct and explanation_score by hand (or use --judge for suggestions).")


if __name__ == "__main__":
    main()
