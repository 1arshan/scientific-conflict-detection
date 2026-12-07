"""Run both prompting strategies on all three paper pairs and save the model's JSON answers.
Usage:
  python src/run_experiments.py                  # all pairs, all strategies
  python src/run_experiments.py --dry-run        # print the prompts, no API call
  python src/run_experiments.py --pairs ahmad-pair2 --strategies zero_shot
"""
import argparse, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from prompts import STRATEGIES
from llm import ask_json, DEFAULT_MODEL

ROOT = Path(__file__).resolve().parent.parent


def load_abstracts(pair_id: str) -> tuple[str, str]:
    a = (ROOT / "data" / "abstracts" / f"{pair_id}_a.txt").read_text().strip()
    b = (ROOT / "data" / "abstracts" / f"{pair_id}_b.txt").read_text().strip()
    return a, b


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pairs", nargs="*", default=["ahmad-pair1", "ahmad-pair2", "ahmad-pair3"])
    ap.add_argument("--strategies", nargs="*", default=list(STRATEGIES))
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    (ROOT / "outputs").mkdir(exist_ok=True)
    for pair_id in args.pairs:
        abstract_a, abstract_b = load_abstracts(pair_id)
        for name in args.strategies:
            prompt = STRATEGIES[name](abstract_a, abstract_b)
            if args.dry_run:
                print(f"\n===== {pair_id} / {name} =====\n{prompt}\n")
                continue
            print(f"Running {pair_id} / {name} with {args.model} ...")
            parsed, raw = ask_json(prompt, model=args.model)
            record = {"pair_id": pair_id, "strategy": name, "model": args.model, "prediction": parsed, "raw": raw}
            (ROOT / "outputs" / f"{pair_id}_{name}.json").write_text(json.dumps(record, indent=2, ensure_ascii=False))
            print(f"  -> outputs/{pair_id}_{name}.json  (type: {parsed.get('conflict_type')})")


if __name__ == "__main__":
    main()
