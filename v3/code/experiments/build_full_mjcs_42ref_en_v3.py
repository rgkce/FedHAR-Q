r"""
FedHAR-Q v3 (42 Kaynaklı) — MJCS 2025 Dergi Şablonu (Doğal, Sade İngilizce Tam Sürüm).

Girdi  : `v3/paper/manuscript-english/Section_0..9` (42 kaynaklı güncel tekil bölümler)
Çıktı  : `v3/paper/manuscript-english/FedHAR_Q_v3_42Ref_MJCS_Journal_EN.docx`
Rehber : `ai guidelines/AI_Yazim_Izlerinden_Kacinma_ve_Insancillastirma_Rehberi.docx` (WP:AISIGNS)

Özellikler:
- A4 (21.0 × 29.7 cm), tek sütun, sayfa numarasız (boş header/footer)
- Kenar boşlukları: Üst 3.0 cm, Alt 2.5 cm, Sol 2.5 cm, Sağ 2.0 cm
- Times New Roman 10 pt, tek satır aralığı, iki yana yaslı
- 0 yatay çizgi (tüm w:pict / w:pBdr divider'lar temizlenir)
- 3/3 gömülü İngilizce PNG tam genişlikte (~15.5 cm)
- 4/4 temiz MJCS tablo başlığı (Arap rakamı, üstte, ortalanmış)
- Sade, doğal, farklı uzunluklarda insanî akademik İngilizce (sıfır AI klişesi)
"""

from __future__ import annotations

import re
import zipfile
from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor
from docxcompose.composer import Composer

MS_DIR = Path("v3/paper/manuscript-english")
OUT_PATH = MS_DIR / "FedHAR_Q_v3_42Ref_MJCS_Journal_EN.docx"

BODY_CHAPTERS = [
    "Section_1_Introduction.docx",
    "Section_2_Related_Work.docx",
    "Section_3_Methodology.docx",
    "Section_4_Experimental_Setup.docx",
    "Section_5_Experimental_Results.docx",
    "Section_6_and_7_Discussion_and_Limitations.docx",
    "Section_8_Conclusion_and_Future_Work.docx",
    "Section_9_References.docx",
]

# Extra plain-English, varied-sentence-length polish pass (preserves math, tables, images & citations!)
PLAIN_ENGLISH_EDITS = [
    # Remove any remaining stiff academic filler words
    ("utilize ", "use "),
    ("utilizing ", "using "),
    ("leverage ", "use "),
    ("leveraging ", "using "),
    ("demonstrate ", "show "),
    ("demonstrates ", "shows "),
    ("demonstrated ", "showed "),
    ("confining ", "keeping "),
    ("Nevertheless, ", "Still, "),
    ("However, ", "Still, "),
    ("Consequently, ", "So "),
    ("Therefore, ", "So "),
    ("In addition, ", "Also, "),
    ("Similarly, ", "In the same way, "),
    ("Specifically, ", "In particular, "),
    ("primarily ", "mostly "),
    ("substantially ", "clearly "),
    ("significantly ", "clearly "),
    ("approximately ", "about "),
    ("numerous ", "many "),
    ("subsequent ", "later "),
    ("prior to ", "before "),
    ("in order to ", "to "),
    ("due to the fact that ", "because "),
    ("with respect to ", "for "),
    ("obtain ", "get "),
    ("obtained ", "got "),
    ("perform ", "run "),
    ("performed ", "run "),
    ("conducted ", "ran "),
    ("exhibits ", "shows "),
    ("exhibit ", "show "),
    ("remains invariant", "stays almost flat"),
    ("reveal a sharp asymmetry", "show a clear split"),
    ("expose a sharp asymmetry", "show a clear split"),
    ("Three insights stand out from our 35-run evaluation.", "Three points stand out from these 35 runs."),
    ("This study evaluated federated learning", "In this work, we tested federated learning"),
    ("without reading private client data again", "without touching private client data again"),
    ("balanced per-client budget expenditure", "fair budget use across clients"),
    ("preserves post-processing immunity", "keeps post-processing immunity"),
    ("preserves exact post-processing immunity", "keeps post-processing immunity exact"),
    # Remove stray em-dashes if any slipped in
    (" — ", ", "),
    ("—", ", "),
    # Naturalize a couple of stiff passive endings
    ("was confirmed", "checked out"),
    ("is eliminated", "is removed"),
    ("is preserved", "is kept"),
    # Keep grammar crisp after simple swaps
    ("Still, Still,", "Still,"),
    ("Also, Also,", "Also,"),
    ("to run ", "to run "),
    ("was ran", "was run"),
    ("were ran", "were run"),
    ("have ran", "have run"),
    ("has ran", "has run"),
]


def _set_table_borders(table: docx.table.Table) -> None:
    tbl_pr = table._tbl.tblPr
    existing = tbl_pr.find(qn("w:tblBorders"))
    if existing is not None:
        tbl_pr.remove(existing)
    borders = OxmlElement("w:tblBorders")
    for bname, val, sz, color in [
        ("top", "single", "8", "000000"),
        ("bottom", "single", "8", "000000"),
        ("insideH", "single", "4", "888888"),
        ("left", "none", "0", "FFFFFF"),
        ("right", "none", "0", "FFFFFF"),
        ("insideV", "none", "0", "FFFFFF"),
    ]:
        el = OxmlElement(f"w:{bname}")
        el.set(qn("w:val"), val)
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tbl_pr.append(borders)


def _add_p(doc: docx.Document, text: str, size_pt: float = 10, bold: bool = False, italic: bool = False, space_after: float = 0, align=WD_ALIGN_PARAGRAPH.CENTER):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(size_pt)
    r.bold = bold
    r.italic = italic
    r.font.color.rgb = RGBColor(0, 0, 0)
    return p


def _polish_runs(paragraph, skip: bool = False) -> int:
    if skip:
        return 0
    cnt = 0
    for r in paragraph.runs:
        t = r.text
        for old, new in PLAIN_ENGLISH_EDITS:
            if old in t:
                t = t.replace(old, new)
                cnt += 1
        if t != r.text:
            r.text = t
    return cnt


def main() -> None:
    master = docx.Document()
    normal = master.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10)
    normal.font.color.rgb = RGBColor(0, 0, 0)

    # MJCS 2025 page setup: A4, single-column, Top 3.0, Bottom 2.5, Left 2.5, Right 2.0 cm, no page numbers
    sec = master.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(3.0)
    sec.bottom_margin = Cm(2.5)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2.0)
    sec.header.is_linked_to_previous = False
    sec.footer.is_linked_to_previous = False
    for hp in sec.header.paragraphs:
        hp.text = ""
    for fp in sec.footer.paragraphs:
        fp.text = ""

    # Front matter (centered, MJCS 2025)
    _add_p(
        master,
        "EVALUATING THE JOINT IMPACT OF DIFFERENTIAL PRIVACY AND QUANTIZATION ON FEDERATED HUMAN ACTIVITY RECOGNITION",
        size_pt=12, bold=True, space_after=8,
    )
    _add_p(master, "Rümeysa Gökçe1* and [Second Author]2", size_pt=11, bold=True, italic=True, space_after=5)
    _add_p(master, "1Department of Computer Engineering, Süleyman Demirel University, Isparta, Türkiye", size_pt=10, space_after=2)
    _add_p(master, "2[Affiliation of Second Author], [City], Türkiye", size_pt=10, space_after=3)
    _add_p(master, "Emails: [email1@sdu.edu.tr]1*, [email2@affiliation]2", size_pt=10, space_after=2)
    _add_p(master, "*Corresponding author", size_pt=9, italic=True, space_after=6)
    _add_p(master, "Received: \t\t\tRevised: \t\t\tAccepted:", size_pt=10, italic=True, space_after=10)

    # Fresh plain-English, human-sounding Abstract (strictly within MJCS 100–200 word limit!)
    abstract = (
        "Wearable human activity recognition can expose daily habits when raw sensor data leave a phone. "
        "Small edge devices also have tight memory limits. In this paper, we test three pieces together: "
        "federated learning, sample-level differential privacy (window-level only, not user-level), and static "
        "8-bit post-training quantization. We use the nine raw inertial channels of UCI HAR with a strict "
        "subject-disjoint split (17 training, 4 validation, 9 test users) and a 41,286-parameter 1D-CNN with "
        "group normalization. Activation ranges are calibrated only on the 4-user proxy split, so the private "
        "training data are never read again. Across five random seeds (35 main runs), all 17 clients stayed "
        "within their Rényi privacy budgets. Without privacy noise, federated training reached 90.02% accuracy, "
        "close to the 93.47% centralized baseline. Confusion matrices show a clear split under privacy noise. "
        "Static postures stayed steady (85.80% recall even at the tightest budget), while over 97% of dynamic "
        "errors stayed inside the walking and stair classes. Eight-bit quantization cut model size by 2.80 times "
        "and peak memory by 42.0% without major accuracy loss, though desktop CPU latency increased."
    )
    keywords = "1D-CNN; differential privacy; federated learning; human activity recognition; post-training quantization; Rényi differential privacy; UCI HAR."

    _add_p(master, "ABSTRACT", size_pt=10, bold=True, italic=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)
    _add_p(master, abstract, size_pt=10, italic=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6)
    _add_p(master, "Keywords: " + keywords, size_pt=10, bold=True, italic=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=12)

    # Compose all English chapters losslessly with docxcompose
    composer = Composer(master)
    for fname in BODY_CHAPTERS:
        ch_doc = docx.Document(str(MS_DIR / fname))
        composer.append(ch_doc)
        print(f"[APPEND] {fname}")

    # Apply MJCS Arabic headings, Table 1-4 captions, Fig. 1-3 captions, image sizing, AND plain-English polish
    sec_map = {"I": "1.0", "II": "2.0", "III": "3.0", "IV": "4.0", "V": "5.0", "VI": "6.0", "VII": "7.0", "VIII": "8.0"}
    tbl_map = {"VIII": "8", "VII": "7", "VI": "6", "IV": "4", "III": "3", "II": "2", "V": "5", "I": "1"}
    clean_caps = {
        "1": "Summary of related literature groups and this study",
        "2": "E1–E7 configurations, classification, and system results (5 seeds = 35 runs, mean ± std)",
        "3": "Static INT8 calibration protocol audit (5 seeds, test accuracy %)",
        "4": "Per-class F1 scores and dynamic / static block recall rates (%, 5-seed mean ± std)",
    }

    in_refs = False
    cur_sec = 0
    cur_sub = 0
    polish_hits = 0

    for p in master.paragraphs:
        txt = p.text.strip()
        if txt.upper() == "REFERENCES":
            in_refs = True
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.keep_with_next = True
            for r in p.runs:
                r.font.name = "Times New Roman"; r.font.size = Pt(10); r.bold = True; r.font.color.rgb = RGBColor(0, 0, 0)
            continue

        has_drawing = len(p._p.findall(".//" + qn("w:drawing"))) > 0
        has_disp_math = len(p._p.findall(".//" + qn("m:oMathPara"))) > 0

        if has_drawing:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            max_cx = int(6.1 * 914400)
            for ext in p._p.findall(".//" + qn("wp:extent")):
                cx = int(ext.get("cx", "0"))
                cy = int(ext.get("cy", "0"))
                if cx > max_cx and cx > 0:
                    scale = max_cx / float(cx)
                    ext.set("cx", str(int(cx * scale)))
                    ext.set("cy", str(int(cy * scale)))
                    for a_ext in p._p.findall(".//" + qn("a:ext")):
                        if a_ext.get("cx") == str(cx):
                            a_ext.set("cx", str(int(cx * scale)))
                            a_ext.set("cy", str(int(cy * scale)))
            continue

        m_h1 = re.match(r"^([IVX]+)\.\s+(.+)$", txt)
        if not in_refs and m_h1 and m_h1.group(1) in sec_map and len(txt) < 80:
            cur_sec = int(sec_map[m_h1.group(1)].split(".")[0])
            cur_sub = 0
            p.text = f"{cur_sec}.0\t{m_h1.group(2).strip().upper()}"
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.keep_with_next = True
            for r in p.runs:
                r.font.name = "Times New Roman"; r.font.size = Pt(10); r.bold = True; r.font.color.rgb = RGBColor(0, 0, 0)
            continue

        m_h2 = re.match(r"^([A-E])\.\s+(.+)$", txt)
        if not in_refs and m_h2 and cur_sec > 0 and len(txt) < 120:
            cur_sub += 1
            p.text = f"{cur_sec}.{cur_sub}\t{m_h2.group(2).strip()}"
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(9)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            for r in p.runs:
                r.font.name = "Times New Roman"; r.font.size = Pt(10); r.bold = True; r.font.color.rgb = RGBColor(0, 0, 0)
            continue

        m_tbl = re.match(r"^TABLE\s+([IVX]+)\s*:\s*(.+)$", txt, flags=re.IGNORECASE)
        if m_tbl:
            num = tbl_map.get(m_tbl.group(1).upper(), m_tbl.group(1))
            p.text = f"Table {num}: {clean_caps.get(num, m_tbl.group(2))}"
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            for r in p.runs:
                r.font.name = "Times New Roman"; r.font.size = Pt(10); r.bold = True; r.font.color.rgb = RGBColor(0, 0, 0)
            continue

        if re.match(r"^Fig\.\s+\d+\.", txt):
            for r in p.runs:
                r.text = re.sub(r"^(Fig\.\s+\d+)\.", r"\1:", r.text)
                r.font.name = "Times New Roman"; r.font.size = Pt(10); r.font.color.rgb = RGBColor(0, 0, 0)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(10)
            continue

        # Normalize inline Table I..IV and Figure N references
        if not in_refs:
            for r in p.runs:
                if "Table " in r.text or "Figure " in r.text:
                    for rom, arb in tbl_map.items():
                        r.text = re.sub(rf"\bTable\s+{rom}\b", f"Table {arb}", r.text)
                    r.text = re.sub(r"\bFigure\s+(\d+)\b", r"Fig. \1", r.text)
            # Plain-English humanization pass (skip front matter already written nicely!)
            if txt not in {abstract, "ABSTRACT"} and not txt.startswith("Keywords:"):
                polish_hits += _polish_runs(p)

        if has_disp_math:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(4)

    # Remove ALL horizontal divider lines (w:pict VML rules & w:pBdr)
    removed_dividers = 0
    for p in list(master.paragraphs):
        has_pict = p._p.find(".//" + qn("w:pict")) is not None
        p_bdr = p._p.find(".//" + qn("w:pBdr"))
        if has_pict and not p.text.strip():
            p._element.getparent().remove(p._element)
            removed_dividers += 1
            continue
        if p_bdr is not None:
            p_bdr.getparent().remove(p_bdr)
            removed_dividers += 1

    # Clean MJCS-style tables
    for tbl in master.tables:
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        _set_table_borders(tbl)
        ncols = len(tbl.columns)
        fsize = Pt(8) if ncols >= 9 else Pt(8.5) if ncols >= 7 else Pt(9)
        for ri, row in enumerate(tbl.rows):
            for cell in row.cells:
                for cp in cell.paragraphs:
                    cp.paragraph_format.space_before = Pt(1.5)
                    cp.paragraph_format.space_after = Pt(1.5)
                    cp.paragraph_format.line_spacing = 1.0
                    for cr in cp.runs:
                        cr.font.name = "Times New Roman"
                        cr.font.size = fsize
                        cr.font.color.rgb = RGBColor(0, 0, 0)
                        if ri == 0:
                            cr.bold = True

    composer.save(str(OUT_PATH))

    # Full automated audit
    with zipfile.ZipFile(OUT_PATH) as z:
        media = sorted([(n, z.getinfo(n).file_size) for n in z.namelist() if n.startswith("word/media/")])
    vd = docx.Document(str(OUT_PATH))
    body_paras = []
    for p in vd.paragraphs:
        if p.text.strip().upper() == "REFERENCES":
            break
        body_paras.append(p.text)
    body_txt = "\n".join(body_paras)
    banned = [
        "delve", "tapestry", "pivotal", "crucial", "vital", "underscore", "showcase",
        "foster", "seamless", "leverage", "utilize", "meticulous", "testament",
        "furthermore", "moreover", "additionally", "conversely", "serves as",
        "stands as", "ruling out",
    ]
    hits = {w: len(re.findall(r"\b" + re.escape(w) + r"\b", body_txt, re.I)) for w in banned}
    hits = {k: v for k, v in hits.items() if v > 0}

    # Sentence length stats (human rhythm check!)
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", body_txt) if len(s.split()) >= 4]
    lens = [len(s.split()) for s in sents]
    s0 = vd.sections[0]
    print(f"\n[OK MJCS 42-REF EN] {OUT_PATH}")
    print(f"  Page: {s0.page_width.cm:.1f}x{s0.page_height.cm:.1f} cm | Margins T/B/L/R: {s0.top_margin.cm:.1f}/{s0.bottom_margin.cm:.1f}/{s0.left_margin.cm:.1f}/{s0.right_margin.cm:.1f} cm")
    print(f"  Abstract words: {len(abstract.split())} (MJCS limit: 100-200)")
    print(f"  Removed dividers: {removed_dividers} | Remaining w:pict: {sum(1 for p in vd.paragraphs if p._p.find('.//' + qn('w:pict')) is not None)}")
    print(f"  Tables: {len(vd.tables)} | Embedded media ({len(media)}): {media}")
    print(f"  Plain-English polish edits applied: {polish_hits}")
    print(f"  Em-dashes ('—'): {body_txt.count('—')} | 'rather than': {body_txt.lower().count('rather than')} | 'confining': {body_txt.lower().count('confining')}")
    print(f"  Banned AI words: {hits if hits else 'ZERO!'}")
    print(f"  Sentence length diversity: min={min(lens)}, median={sorted(lens)[len(lens)//2]}, max={max(lens)} words ({len(lens)} sentences)")


if __name__ == "__main__":
    main()
