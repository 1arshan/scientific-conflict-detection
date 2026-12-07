"""Extract the abstract of each paper from the PDFs in papers/ and save it to data/abstracts/.
Run once:  python src/extract_abstracts.py
Always eyeball the .txt files afterwards (PDF text extraction is not perfect)."""
import json, re, sys, unicodedata
from pathlib import Path
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
PAPERS = ROOT / "papers"
OUT = ROOT / "data" / "abstracts"
MAX_CHARS = 3500

def first_pages_text(pdf: Path, pages: int = 2) -> str:
    reader = PdfReader(str(pdf))
    return "\n".join((reader.pages[i].extract_text() or "") for i in range(min(pages, len(reader.pages))))

def clean(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).replace("\u00ad", "")  # fixes ligatures such as fi
    text = re.sub(r"-\n(?=[a-z])", "", text)          # undo hyphenation at line ends
    text = re.sub(r"\s*\n\s*", " ", text)
    text = re.sub(r"\s{2,}", " ", text).strip()
    # drop page footers / preprint stamps that follow the abstract
    cut = re.search(r"(Preprint\.|\b\d?\s*arXiv:\d{4}\.\d{4,5}v\d)", text)
    return text[: cut.start()].strip() if cut else text

def extract(pdf: Path, start: str, end: str) -> str:
    text = first_pages_text(pdf)
    m = re.search(start, text)
    if not m:
        raise ValueError(f"start marker {start!r} not found in {pdf.name}")
    body = text[m.end():] if re.fullmatch(r"(?i)abstract|a\\s\?bstract", start) or start in ("Abstract", "A\\s?BSTRACT") else text[m.start():]
    e = re.search(end, body)
    body = body[: e.start()] if e else body[:MAX_CHARS]
    return clean(body)[:MAX_CHARS]

def main() -> None:
    pairs = json.loads((ROOT / "pairs.json").read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    for pair_id, cfg in pairs.items():
        for side in ("a", "b"):
            pdf = PAPERS / cfg[f"pdf_{side}"]
            target = OUT / f"{pair_id}_{side}.txt"
            try:
                abstract = extract(pdf, cfg[side]["start"], cfg[side]["end"])
            except Exception as exc:  # fall back to a manually pasted file
                print(f"[!] {pair_id} paper {side.upper()}: {exc}. Paste the abstract into {target} yourself.")
                continue
            target.write_text(abstract + "\n")
            print(f"[ok] {target.relative_to(ROOT)} ({len(abstract.split())} words)")

if __name__ == "__main__":
    main()
