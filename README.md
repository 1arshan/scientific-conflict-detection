# Assignment 1: Detecting Scientific Conflicts with Prompting

Engineering with Generative AI (RPTU). Author: Arshan Ahmad. Individual assignment.

## Task
Given the abstracts of two papers on the same question that reach different conclusions, an LLM
must return the conflicting claim, the conflict type and an explanation as JSON. Two prompting
strategies are compared on three hand-built paper pairs.

## Paper pairs (gold labels in `gold/`)
| Pair | Topic | Paper A | Paper B | Conflict type |
|---|---|---|---|---|
| `ahmad-pair1` | AI-generated text detection | Sadasivan et al. 2023 (arXiv:2303.11156v2) | Chakraborty et al. 2023 (arXiv:2304.04736v3) | definition_scope_mismatch |
| `ahmad-pair2` | Object-goal navigation, sim vs real | Ramrakhya et al. 2022, Habitat-Web (arXiv:2204.03514) | Gervet et al. 2022 (arXiv:2212.00922) | methodological_disagreement |
| `ahmad-pair3` | Adversarial robustness | Buckman et al. 2018, Thermometer Encoding (ICLR) | Athalye et al. 2018, Obfuscated Gradients (arXiv:1802.00420v4) | contradictory_results |

Each gold file contains the paper metadata, the conflicting claim, the conflict type, the evidence
locations (section, page, table or figure) and an explanation.

## Strategies (`src/prompts.py`)
1. `zero_shot`: direct question with the six conflict types defined; no reasoning scaffold.
2. `structured_evidence`: the model first states each paper's claim and the shared research question,
   then compares them and chooses the type, using only information in the abstracts.

## Setup and run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export GEMINI_API_KEY="your-key"        # never commit the key
export GEMINI_MODEL="gemini-3.6-flash"  # optional, any Gemini model name

python src/extract_abstracts.py   # reads papers/*.pdf, writes data/abstracts/*.txt (check them!)
python src/run_experiments.py     # 3 pairs x 2 strategies -> outputs/*.json
python src/evaluate.py            # type_correct automatic -> results/scores.csv
# fill claim_correct (yes/no) and explanation_score (1-5) in results/scores.csv, then:
python src/evaluate.py            # prints the markdown comparison table
```
`python src/run_experiments.py --dry-run` prints the prompts without calling the API.
`python src/evaluate.py --judge` adds an LLM-judge suggestion in the `judge_*` columns; the manual
columns are the ones that count.

## Where the files are
- **Paper PDFs:** `papers/` (six files: `1a_sadasivan.pdf`, `1b_chakraborty.pdf`, `2a_habitat-web.pdf`,
  `2b_gervet.pdf`, `3a_buckman.pdf`, `3b_athalye.pdf`). They are submitted together with the assignment
  and are git-ignored, so a fresh clone does not contain them. To re-create the folder, download the
  papers from the links in the table above (or in `gold/*.json`) into `papers/` with these names.
- **Gold-label JSON:** `gold/` (`ahmad-pair1.json`, `ahmad-pair2.json`, `ahmad-pair3.json`), committed in
  this repository.

## Layout
```
papers/            the six paper PDFs (git-ignored, see 'Where the files are'); abstracts are read from here
gold/              gold-label JSON, one per pair
data/abstracts/    extracted abstracts (inputs to the LLM)
src/               extract_abstracts.py, prompts.py, llm.py, run_experiments.py, evaluate.py
outputs/           model answers (JSON)
results/           scores.csv and the comparison table
```

## AI tools used
- Claude (Anthropic): helped plan the assignment, summarise paper sections, draft the gold labels and
  write the code in this repository. All gold labels were reviewed and approved by the author.
- Gemini API (model set via `GEMINI_MODEL`): the LLM under test; it only sees the abstracts.
