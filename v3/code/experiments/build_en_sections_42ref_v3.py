r"""
FedHAR-Q v3 — `v3/paper/manuscript-english/` içine 42 kaynaklı, WP:AISIGNS uyumlu,
doğal/insanı İngilizce TEKİL bölüm `.docx` dosyalarını (`Section_0..9`) üretir.
"""

from __future__ import annotations

import re
import shutil
import sys
import zipfile
from pathlib import Path

import docx

sys.path.insert(0, "v3/code/experiments")
from md_to_ieee_docx_v2 import convert_md_to_word_v2

SRC_DIR = Path("v3/paper/manuscript-english-20 kaynak")
DST_DIR = Path("v3/paper/manuscript-english")
REF42_DOCX = Path("v3/paper/literature/Kaynakca_42_IEEE_MJCS.docx")

OLD_TO_NEW = {
    1: 1, 2: 2, 3: 3, 4: 6, 5: 7, 6: 8, 7: 9, 8: 10,
    9: 18, 10: 19, 11: 20, 12: 21, 13: 22,
    14: 27, 15: 28, 16: 29, 17: 35, 18: 36, 19: 37, 20: 38,
}

# WP:AISIGNS human-prose edits (applied run-by-run to preserve OMML math & embedded PNGs!)
HUMAN_EDITS = [
    ("therefore serves as the practical formulation", "is therefore the practical formulation"),
    ("serves as ", "is "),
    ("stands as ", "is "),
    ("DP-SGD—with explicit per-client ", "DP-SGD (with explicit per-client "),
    ("verification—therefore", "verification)"),
    (" — 1,536 params", ", 1,536 params"),
    ("—1,536 params", ", 1,536 params"),
    (" — 10,432 params", ", 10,432 params"),
    ("—10,432 params", ", 10,432 params"),
    (" — 12,480 params", ", 12,480 params"),
    ("—12,480 params", ", 12,480 params"),
    (" — 16,838 params", ", 16,838 params"),
    ("—16,838 params", ", 16,838 params"),
    ("everywhere—and drops to", "everywhere and drops to"),
    ("dynamic)—meaning", "dynamic). In other words,"),
    (" — ", ", "),
    ("—", ", "),
    ("(window-level, rather than user-level)", "(window-level only; not user-level)"),
    ("rather than evaluating static INT8 inference", "and do not evaluate static INT8 inference"),
    ("rather than user-level client DP", "as opposed to user-level client DP"),
    ("rather than accelerating it", "and do not accelerate it"),
    ("rather than user-level (client-level) DP", "and not user-level (client-level) DP"),
    ("rather than strict participant-level anonymity", "and do not provide strict participant-level anonymity"),
    ("rather than user-level", "not user-level"),
    (", demonstrating that running multiple local epochs", ". They showed that running multiple local epochs"),
    (", ruling out destructive error compounding.", ". This rules out destructive error compounding."),
    ("while confining over 97% of dynamic errors", "and over 97% of dynamic errors stay"),
    ("while confining 97.8% of dynamic errors", "and 97.8% of dynamic errors stay"),
    (", confining ", ". They confine "),
    (", offering a plausible explanation for the observed drop", ". This offers a plausible explanation for the observed drop"),
    (", offering a possible explanation for why", ". This could explain why"),
    (", preserving exact post-processing immunity", ". This keeps post-processing immunity exact"),
    (", introducing a minor data-dependent preprocessing step", ". This adds a minor data-dependent preprocessing step"),
    ("without revisiting private client data", "without reading private client data again"),
    ("confirms balanced per-client budget expenditure.", "shows balanced per-client budget expenditure."),
    ("avoided destructive compounding", "did not cause destructive compounding"),
    ("eliminated private data reuse", "removed private data reuse"),
    ("Conversely, on our desktop CPU environment", "On the other hand, on our desktop CPU environment"),
    ("Conversely, distinguishing WALKING", "By contrast, distinguishing WALKING"),
    ("Furthermore, ", "Also, "),
    ("Moreover, ", "In addition, "),
    ("Additionally, ", "Also, "),
    (") ,", "),"),
]

SECTIONS = [
    "Section_0_Title_and_Abstract.docx",
    "Section_1_Introduction.docx",
    "Section_3_Methodology.docx",
    "Section_4_Experimental_Setup.docx",
    "Section_5_Experimental_Results.docx",
    "Section_6_and_7_Discussion_and_Limitations.docx",
    "Section_8_Conclusion_and_Future_Work.docx",
]


def _remap_single_pass(text: str) -> str:
    return re.sub(
        r"\[(\d+)\]",
        lambda m: f"[{OLD_TO_NEW[int(m.group(1))]}]" if int(m.group(1)) in OLD_TO_NEW else m.group(0),
        text,
    )


def _process_run(r) -> int:
    edits = 0
    t = r.text
    if "[" in t and "]" in t:
        nt = _remap_single_pass(t)
        if nt != t:
            t = nt
            edits += 1
    for old, new in HUMAN_EDITS:
        if old in t:
            t = t.replace(old, new)
            edits += 1
    if t != r.text:
        r.text = t
    return edits


def main() -> None:
    DST_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Build Section_2_Related_Work.docx from brand-new human-style Section_2_Related_Work.md
    s2_md = DST_DIR / "Section_2_Related_Work.md"
    s2_dx = DST_DIR / "Section_2_Related_Work.docx"
    s2_body = s2_md.read_text(encoding="utf-8").split("### TABLE I:")[0]
    seen = []
    for m in re.finditer(r"\[(\d+)\]", s2_body):
        n = int(m.group(1))
        if n not in seen:
            seen.append(n)
    assert seen == list(range(1, 43)), f"Section 2 citation order mismatch: {seen}"
    convert_md_to_word_v2(s2_md, s2_dx)
    print(f"[OK] Section_2_Related_Work.docx | 42/42 exact sequential order [1..42]")

    # 2. Remap + humanize remaining chapters (run-safe, preserves PNGs & OMML equations!)
    for fname in SECTIONS:
        src = SRC_DIR / fname
        dst = DST_DIR / fname
        shutil.copy2(src, dst)
        d = docx.Document(str(dst))
        n_edits = 0
        for p in d.paragraphs:
            for r in p.runs:
                n_edits += _process_run(r)
        for tbl in d.tables:
            for row in tbl.rows:
                for cell in row.cells:
                    for p in cell.paragraphs:
                        for r in p.runs:
                            n_edits += _process_run(r)
        d.save(str(dst))
        with zipfile.ZipFile(dst) as z:
            media = sum(1 for n in z.namelist() if n.startswith("word/media/"))
        print(f"[OK] {fname:48s} | edits={n_edits:2d} | media={media}")

    # 3. Copy 42-entry IEEE/MJCS References as Section_9_References.docx
    shutil.copy2(REF42_DOCX, DST_DIR / "Section_9_References.docx")
    print("[OK] Section_9_References.docx (42 IEEE/MJCS references)")

    # 4. WP:AISIGNS audit across ALL 9 body sections (excluding Section_9 References!)
    banned = [
        "delve", "tapestry", "pivotal", "crucial", "vital", "underscore", "showcase",
        "foster", "seamless", "leverage", "utilize", "meticulous", "testament",
        "furthermore", "moreover", "additionally", "conversely", "serves as",
        "stands as", "ruling out",
    ]
    all_body = []
    for f in sorted(DST_DIR.glob("Section_*.docx")):
        if f.name.startswith("Section_9"):
            continue
        dd = docx.Document(str(f))
        all_body.append("\n".join(p.text for p in dd.paragraphs))
    txt = "\n".join(all_body)
    print("\n=== WP:AISIGNS AUDIT (Sections 0..8) ===")
    print("  Em-dashes ('—'):", txt.count("—"))
    print("  'rather than'  :", txt.lower().count("rather than"))
    print("  'confining'    :", txt.lower().count("confining"))
    hits = {w: len(re.findall(r"\b" + re.escape(w) + r"\b", txt, re.I)) for w in banned}
    hits = {k: v for k, v in hits.items() if v > 0}
    print("  Banned AI words:", hits if hits else "ZERO!")


if __name__ == "__main__":
    main()
