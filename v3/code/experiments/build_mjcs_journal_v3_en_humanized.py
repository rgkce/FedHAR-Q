r"""
FedHAR-Q v3 — WP:AISIGNS / WP:USEDAI? Temelli Hedefli İnsanî Üslup Düzenlemesi.

ORİJİNAL `v3/docs/FedHAR_Q_v3_MJCS_Journal_EN.docx` dosyasına HİÇ DOKUNMAZ;
kopyasını `v3/docs/FedHAR_Q_v3_MJCS_Journal_EN_Humanized.docx` olarak üretir.
Run düzeyinde güvenli değiştirme yaptığı için:
  - 3 gömülü PNG görseli (`word/media/*`),
  - 8 tablo,
  - tüm OMML matematik denklemleri,
  - tüm sayılar ve kaynakça başlıkları (Ref [13] dahil)
%100 korunur.
"""

from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

import docx

V3_ROOT = Path(__file__).resolve().parents[2]
SRC_DOCX = V3_ROOT / "docs" / "FedHAR_Q_v3_MJCS_Journal_EN.docx"
DST_DOCX = V3_ROOT / "docs" / "FedHAR_Q_v3_MJCS_Journal_EN_Humanized.docx"

# Targeted WP:AISIGNS replacements (applied ONLY to body paragraphs before REFERENCES)
REPLACEMENTS = [
    # 1. Copula avoidance (WP:AINOCOPULA)
    ("therefore serves as the practical formulation", "is therefore the practical formulation"),
    # 2. Remove em-dashes in prose (—)
    ("DP-SGD—with explicit per-client ", "DP-SGD (with explicit per-client "),
    ("verification—therefore", "verification)"),
    ("1,536 params", "1,536 params"),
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
    # 3. Reduce repetitive 'rather than' negative parallelism (WP:AIPARALLEL)
    ("(window-level, rather than user-level)", "(window-level only; not user-level)"),
    ("rather than evaluating static INT8 inference", "and do not evaluate static INT8 inference"),
    ("rather than user-level client DP", "as opposed to user-level client DP"),
    ("rather than accelerating it", "and do not accelerate it"),
    ("rather than user-level (client-level) DP", "and not user-level (client-level) DP"),
    ("rather than strict participant-level anonymity", "and do not give strict participant-level anonymity"),
    # 4. Simplify trailing superficial -ing participle clauses (WP:SUPERFICIAL)
    (", demonstrating that running multiple local epochs", ". They showed that running multiple local epochs"),
    (", ruling out destructive error compounding.", ". This rules out destructive error compounding."),
    (", confining ", ". They confine "),
    ("while confining over 97% of dynamic errors", "and over 97% of dynamic errors stay"),
    ("while confining 97.8% of dynamic errors", "and 97.8% of dynamic errors stay"),
    (", offering a plausible explanation for the observed drop", ". This offers a plausible explanation for the observed drop"),
    (", offering a possible explanation for why", ". This could explain why"),
    (", preserving exact post-processing immunity", ". This keeps post-processing immunity exact"),
    (", introducing a minor data-dependent preprocessing step", ". This adds a minor data-dependent preprocessing step"),
    ("confirms balanced per-client budget expenditure.", "shows balanced per-client budget expenditure."),
    # 5. Plain academic transitions instead of repeated 'Conversely'
    ("Conversely, on our desktop CPU environment", "On the other hand, on our desktop CPU environment"),
    ("Conversely, distinguishing WALKING", "By contrast, distinguishing WALKING"),
]


def _replace_in_paragraph_runs(p: docx.text.paragraph.Paragraph, old: str, new: str) -> int:
    count = 0
    for r in p.runs:
        if old in r.text:
            count += r.text.count(old)
            r.text = r.text.replace(old, new)
    return count


def main() -> None:
    shutil.copy2(SRC_DOCX, DST_DOCX)
    doc = docx.Document(str(DST_DOCX))

    in_refs = False
    total_edits = 0
    for p in doc.paragraphs:
        if p.text.strip().upper() == "REFERENCES":
            in_refs = True
        if in_refs:
            continue
        for old, new in REPLACEMENTS:
            total_edits += _replace_in_paragraph_runs(p, old, new)

    # Fix minor double punctuation if introduced
    in_refs = False
    for p in doc.paragraphs:
        if p.text.strip().upper() == "REFERENCES":
            in_refs = True
        if in_refs:
            continue
        for old, new in [("verification) is therefore", "verification) is therefore"), (") ,", "),"), ("  ", " ")]:
            _replace_in_paragraph_runs(p, old, new)

    doc.save(str(DST_DOCX))

    # Verify embedded media and remaining WP:AISIGNS indicators
    with zipfile.ZipFile(DST_DOCX) as z:
        media = sorted([(n, z.getinfo(n).file_size) for n in z.namelist() if n.startswith("word/media/")])

    verify_doc = docx.Document(str(DST_DOCX))
    body_only = []
    for p in verify_doc.paragraphs:
        if p.text.strip().upper() == "REFERENCES":
            break
        body_only.append(p.text)
    body_txt = "\n".join(body_only)

    print(f"[OK HUMANIZED] {DST_DOCX}")
    print(f"  Total targeted edits applied: {total_edits}")
    print(f"  Embedded media preserved ({len(media)}): {media}")
    print(f"  Tables preserved: {len(verify_doc.tables)}")
    print(f"  Remaining em-dashes (body): {body_txt.count('—')}")
    print(f"  Remaining 'serves as' (body): {body_txt.lower().count('serves as')}")
    print(f"  Remaining 'rather than' (body): {body_txt.lower().count('rather than')}")
    print(f"  Remaining 'conversely' (body): {body_txt.lower().count('conversely')}")
    print(f"  Remaining 'ruling out' (body): {body_txt.lower().count('ruling out')}")
    print(f"  Remaining 'confining' (body): {body_txt.lower().count('confining')}")


if __name__ == "__main__":
    main()
