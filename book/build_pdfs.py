#!/usr/bin/env python3
"""
Builds crisp, print-ready academic PDFs for NPTEL 106104182 using Python `markdown`
and headless Google Chrome (zero TeX Live / zero root privileges required).

Outputs inside book/:
  1. CCDS_106104182_Book.pdf              (Cover + TOC + Weeks 1-8 full notes + Matrices)
  2. CCDS_106104182_Cheatsheets.pdf       (All 8 cheatsheets + Complexity Matrix + Formula Sheet)
  3. CCDS_106104182_Mock_Exam_50Q.pdf     (Printable 50-question mock exam + Answer Key)
  4. CCDS_106104182_PYQ_Bank_120Q.pdf     (All 8 weekly 15Q PYQ drills with Answer Keys)
"""

import html
import re
import subprocess
import tempfile
from pathlib import Path
from typing import List, Tuple

import markdown

REPO_ROOT = Path(__file__).resolve().parent.parent
BOOK_DIR = REPO_ROOT / "book"
WEEKS_DIR = REPO_ROOT / "weeks"
PYQ_DIR = REPO_ROOT / "pyq_bank"

WEEKS: List[Tuple[str, str]] = [
    ("week01_clouds_virtualization", "Week 1: Clouds, Virtualization & Live VM Migration"),
    ("week02_network_sdn", "Week 2: Network Virtualization, SDN & Geo-Distributed Clouds"),
    ("week03_leader_election_zookeeper", "Week 3: Leader Election & Apache ZooKeeper"),
    ("week04_clocks_snapshots_mutex", "Week 4: Clocks, Global Snapshots & Mutual Exclusion"),
    ("week05_consensus_paxos_recovery", "Week 5: Consensus, Paxos, Byzantine Agreement & Recovery"),
    ("week06_nosql_cassandra_hbase", "Week 6: Cloud Storage — NoSQL (Cassandra & HBase)"),
    ("week07_p2p_dht", "Week 7: Peer-to-Peer Systems & DHTs"),
    ("week08_mapreduce_spark_kafka", "Week 8: MapReduce, Apache Spark & Apache Kafka"),
]

CSS = r"""
@page {
  size: A4;
  margin: 18mm 16mm 18mm 16mm;
  @top-left {
    content: "NPTEL 106104182 — Cloud Computing & Distributed Systems";
    font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
    font-size: 7.5pt;
    color: #64748b;
    border-bottom: 0.5pt solid #cbd5e1;
    padding-bottom: 3pt;
    width: 100%;
  }
  @top-right {
    content: "IIT Patna";
    font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
    font-size: 7.5pt;
    color: #64748b;
    border-bottom: 0.5pt solid #cbd5e1;
    padding-bottom: 3pt;
  }
  @bottom-center {
    content: "Page " counter(page) " of " counter(pages);
    font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
    font-size: 8pt;
    color: #475569;
  }
}

@page :first {
  margin: 0;
  @top-left { content: none; border: none; }
  @top-right { content: none; border: none; }
  @bottom-center { content: none; }
}

* { box-sizing: border-box; }

body {
  font-family: "Liberation Serif", "DejaVu Serif", Georgia, serif;
  font-size: 9.8pt;
  line-height: 1.48;
  color: #1e293b;
  margin: 0;
}

.cover {
  width: 210mm;
  height: 297mm;
  padding: 36mm 24mm 26mm 24mm;
  background: linear-gradient(155deg, #0f172a 0%, #1e3a5f 58%, #2b5876 100%);
  color: #f8fafc;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  page-break-after: always;
}

.cover-badge {
  font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
  font-size: 10pt;
  font-weight: 700;
  letter-spacing: 2px;
  text-transform: uppercase;
  color: #93c5fd;
  margin-bottom: 14px;
}

.cover-title {
  font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
  font-size: 30pt;
  font-weight: 800;
  line-height: 1.15;
  margin: 0 0 16px 0;
  color: #ffffff;
}

.cover-subtitle {
  font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
  font-size: 13.5pt;
  font-weight: 400;
  color: #dbeafe;
  margin: 0 0 28px 0;
}

.cover-rule {
  width: 80px;
  height: 4px;
  background: #60a5fa;
  border-radius: 2px;
  margin: 0 0 28px 0;
}

.cover-meta {
  font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
  font-size: 10pt;
  color: #cbd5e1;
  border-top: 1px solid rgba(255,255,255,0.2);
  padding-top: 18px;
  line-height: 1.7;
}

.cover-meta strong { color: #ffffff; }

.toc {
  page-break-after: always;
  padding-top: 6px;
}

.toc h1 {
  font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
  color: #1b365d;
  border-bottom: 2px solid #1b365d;
  padding-bottom: 6px;
  margin-top: 0;
}

.toc-list {
  list-style: none;
  padding: 0;
  margin: 18px 0;
}

.toc-list li {
  font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
  font-size: 10.5pt;
  padding: 7px 0;
  border-bottom: 1px dotted #cbd5e1;
  color: #1e293b;
}

.chapter-break {
  page-break-before: always;
}

h1 {
  font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
  font-size: 17pt;
  color: #1b365d;
  border-bottom: 2px solid #1b365d;
  padding-bottom: 4px;
  margin-top: 6px;
  margin-bottom: 10px;
  page-break-after: avoid;
}

h2 {
  font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
  font-size: 12.5pt;
  color: #1e3a5f;
  margin-top: 14px;
  margin-bottom: 6px;
  border-bottom: 0.75pt solid #e2e8f0;
  padding-bottom: 2px;
  page-break-after: avoid;
}

h3 {
  font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
  font-size: 10.5pt;
  color: #2b5876;
  margin-top: 11px;
  margin-bottom: 4px;
  page-break-after: avoid;
}

p { margin: 5px 0 7px 0; text-align: left; }

ul, ol { margin: 4px 0 8px 0; padding-left: 20px; }
li { margin-bottom: 2.5px; }

table {
  width: 100%;
  border-collapse: collapse;
  margin: 8px 0 11px 0;
  font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
  font-size: 8.4pt;
  line-height: 1.35;
  page-break-inside: avoid;
}

th {
  background: #1b365d;
  color: #ffffff;
  font-weight: 700;
  text-align: left;
  padding: 5px 7px;
  border: 0.6pt solid #1b365d;
}

td {
  padding: 4.5px 7px;
  border: 0.5pt solid #cbd5e1;
  vertical-align: top;
}

tr:nth-child(even) td { background: #f8fafc; }

pre {
  background: #f1f5f9;
  border: 0.75pt solid #cbd5e1;
  border-left: 3pt solid #3b6e8c;
  border-radius: 3px;
  padding: 7px 9px;
  font-family: "DejaVu Sans Mono", "Liberation Mono", monospace;
  font-size: 7.4pt;
  line-height: 1.32;
  overflow-x: hidden;
  white-space: pre-wrap;
  word-break: break-word;
  page-break-inside: avoid;
}

code {
  font-family: "DejaVu Sans Mono", "Liberation Mono", monospace;
  font-size: 8.5pt;
  background: #f1f5f9;
  padding: 0.5px 3px;
  border-radius: 2px;
  color: #0f172a;
}

pre code { background: none; padding: 0; font-size: 7.4pt; }

blockquote {
  margin: 10px 0;
  padding: 8px 12px;
  background: #fef2f2;
  border-left: 3.5pt solid #b91c1c;
  border-radius: 2px;
  color: #1f2937;
  page-break-inside: avoid;
}

blockquote h3 {
  color: #991b1b;
  margin-top: 0;
}

.math-display {
  display: block;
  margin: 8px auto;
  padding: 6px 12px;
  background: #eff6ff;
  border: 0.6pt solid #bfdbfe;
  border-left: 3pt solid #1d4ed8;
  border-radius: 3px;
  text-align: center;
  font-family: "Liberation Serif", "DejaVu Serif", Georgia, serif;
  font-style: italic;
  font-size: 10.2pt;
  color: #0f172a;
  page-break-inside: avoid;
}

.math-inline {
  font-family: "Liberation Serif", "DejaVu Serif", Georgia, serif;
  font-style: italic;
  color: #0f172a;
}

.frac {
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  vertical-align: middle;
  font-size: 0.88em;
  line-height: 1.1;
  margin: 0 2px;
}
.frac .num { border-bottom: 0.8pt solid #0f172a; padding: 0 3px; }
.frac .den { padding: 0 3px; }

.answer-key-box {
  margin-top: 12px;
  padding: 9px 12px;
  background: #f0fdf4;
  border: 0.8pt solid #86efac;
  border-left: 3.5pt solid #15803d;
  border-radius: 3px;
  font-size: 8.8pt;
  page-break-before: auto;
}
.answer-key-box h4 {
  font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
  color: #166534;
  margin: 0 0 6px 0;
  font-size: 10pt;
}

hr { border: none; border-top: 0.6pt solid #cbd5e1; margin: 10px 0; }
"""


TEX_SYMBOLS = [
    (r"\implies", "⟹"),
    (r"\iff", "⟺"),
    (r"\xrightarrow", "→"),
    (r"\rightarrow", "→"),
    (r"\leftarrow", "←"),
    (r"\leftrightarrow", "↔"),
    (r"\to", "→"),
    (r"\subseteq", "⊆"),
    (r"\subset", "⊂"),
    (r"\emptyset", "∅"),
    (r"\varnothing", "∅"),
    (r"\parallel", "∥"),
    (r"\forall", "∀"),
    (r"\exists", "∃"),
    (r"\in", "∈"),
    (r"\notin", "∉"),
    (r"\not\le", "≰"),
    (r"\ne", "≠"),
    (r"\neq", "≠"),
    (r"\le", "≤"),
    (r"\ge", "≥"),
    (r"\approx", "≈"),
    (r"\times", "×"),
    (r"\cdot", "·"),
    (r"\infty", "∞"),
    (r"\lceil", "⌈"),
    (r"\rceil", "⌉"),
    (r"\lfloor", "⌊"),
    (r"\rfloor", "⌋"),
    (r"\bmod", " mod "),
    (r"\sum", "∑"),
    (r"\dots", "…"),
    (r"\ldots", "…"),
    (r"\pm", "±"),
    (r"\propto", "∝"),
    (r"\Phi", "Φ"),
    (r"\Theta", "Θ"),
    (r"\Delta", "Δ"),
    (r"\rho", "ρ"),
    (r"\delta", "δ"),
    (r"\theta", "θ"),
    (r"\ell", "ℓ"),
    (r"\mu", "μ"),
    (r"\diamond", "◇"),
    (r"\ln", "ln"),
    (r"\log", "log"),
    (r"\max", "max"),
    (r"\min", "min"),
    (r"\qquad", "   "),
    (r"\quad", "  "),
    (r"\,", " "),
    (r"\;", " "),
    (r"\!", ""),
    (r"\{", "{"),
    (r"\}", "}"),
]


def _render_latex_expr(expr: str) -> str:
    """Convert common inline/display LaTeX math to clean HTML + Unicode."""
    s = expr.strip()

    # Unwrap \text{...}, \mathrm{...}, \mathbf{...}
    for _ in range(3):
        s = re.sub(r"\\(?:text|mathrm|mathbf|emph|texttt)\{([^{}]*)\}", r"\1", s)

    # \frac{a}{b} -> visual fraction (repeat for simple nesting)
    for _ in range(3):
        s = re.sub(
            r"\\frac\{([^{}]*)\}\{([^{}]*)\}",
            r'<span class="frac"><span class="num">\1</span><span class="den">\2</span></span>',
            s,
        )

    # \sqrt{x} -> √(x)
    s = re.sub(r"\\sqrt\{([^{}]*)\}", r"√(\1)", s)

    # Superscripts/subscripts with braces
    s = re.sub(r"\^\{([^{}]*)\}", r"<sup>\1</sup>", s)
    s = re.sub(r"_\{([^{}]*)\}", r"<sub>\1</sub>", s)
    s = re.sub(r"\^([A-Za-z0-9ℓ+\-])", r"<sup>\1</sup>", s)
    s = re.sub(r"_([A-Za-z0-9ℓ])", r"<sub>\1</sub>", s)

    # Handle \left / \right
    s = s.replace(r"\left", "").replace(r"\right", "")

    for k, v in TEX_SYMBOLS:
        s = s.replace(k, v)

    # Clean leftover backslashes before spaces
    s = s.replace(r"\ ", " ")
    return s


def convert_markdown_with_math(md_text: str) -> str:
    # Make collapsible <details> answer keys print cleanly as green boxes
    def _details_repl(m: re.Match) -> str:
        inner = m.group(1)
        inner = re.sub(r"<summary>.*?</summary>", "", inner, flags=re.DOTALL).strip()
        rendered_inner = convert_markdown_with_math(inner)
        return f'\n<div class="answer-key-box"><h4>Answer Key &amp; 1-Line Explanations</h4>{rendered_inner}</div>\n'

    md_text = re.sub(
        r"<details>(.*?)</details>",
        _details_repl,
        md_text,
        flags=re.DOTALL | re.IGNORECASE,
    )

    # Protect fenced code blocks from math regex
    code_blocks: List[str] = []

    def _save_code(m: re.Match) -> str:
        code_blocks.append(m.group(0))
        return f"@@CODEBLOCK_{len(code_blocks) - 1}@@"

    md_text = re.sub(r"```.*?```", _save_code, md_text, flags=re.DOTALL)

    # Protect inline code spans
    inline_codes: List[str] = []

    def _save_inline(m: re.Match) -> str:
        inline_codes.append(m.group(0))
        return f"@@INLINECODE_{len(inline_codes) - 1}@@"

    md_text = re.sub(r"`[^`\n]+`", _save_inline, md_text)

    # Convert display math $$...$$
    math_tokens: List[str] = []

    def _save_display(m: re.Match) -> str:
        rendered = _render_latex_expr(m.group(1))
        math_tokens.append(f'<div class="math-display">{rendered}</div>')
        return f"@@MATH_{len(math_tokens) - 1}@@"

    md_text = re.sub(r"\$\$(.*?)\$\$", _save_display, md_text, flags=re.DOTALL)

    # Convert inline math $...$ (avoid matching currency like $100)
    def _save_inline_math(m: re.Match) -> str:
        raw = m.group(1)
        if re.fullmatch(r"\s*\d+(?:\.\d+)?\s*", raw):
            return m.group(0)
        rendered = _render_latex_expr(raw)
        math_tokens.append(f'<span class="math-inline">{rendered}</span>')
        return f"@@MATH_{len(math_tokens) - 1}@@"

    md_text = re.sub(r"(?<!\\)\$([^$\n]+?)\$", _save_inline_math, md_text)

    # Restore code before markdown parsing
    for i, c in enumerate(inline_codes):
        md_text = md_text.replace(f"@@INLINECODE_{i}@@", c)
    for i, b in enumerate(code_blocks):
        md_text = md_text.replace(f"@@CODEBLOCK_{i}@@", b)

    # Escape literal dollar signs left as \$
    md_text = md_text.replace(r"\$", "$")

    out_html = markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "sane_lists", "nl2br"],
    )

    for i, tok in enumerate(math_tokens):
        out_html = out_html.replace(f"@@MATH_{i}@@", tok)

    return out_html


def cover_page(title: str, subtitle: str, badge: str, contents_note: str) -> str:
    return f"""
    <section class="cover">
      <div>
        <div class="cover-badge">{html.escape(badge)}</div>
        <h1 class="cover-title">{html.escape(title)}</h1>
        <p class="cover-subtitle">{html.escape(subtitle)}</p>
        <div class="cover-rule"></div>
        <p style="font-family: 'Liberation Sans', sans-serif; font-size: 10.5pt; color: #e2e8f0; max-width: 145mm; line-height: 1.6;">
          {html.escape(contents_note)}
        </p>
      </div>
      <div class="cover-meta">
        <strong>Course:</strong> NPTEL 106104182 — Cloud Computing and Distributed Systems<br/>
        <strong>Institution &amp; Instructor:</strong> IIT Patna &bull; Prof. Rajiv Misra<br/>
        <strong>Edition:</strong> Complete Printable Study Compendium (B.Tech CSE)
      </div>
    </section>
    """


def render_pdf(html_doc: str, output_pdf: Path) -> None:
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tmp:
        tmp.write(html_doc)
        tmp_path = Path(tmp.name)

    try:
        cmd = [
            "google-chrome",
            "--headless=new",
            "--no-sandbox",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={output_pdf}",
            f"file://{tmp_path}",
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        tmp_path.unlink(missing_ok=True)

    size_kb = output_pdf.stat().st_size / 1024
    print(f"Generated: {output_pdf.relative_to(REPO_ROOT)} ({size_kb:.1f} KB)")


def wrap_doc(title: str, body: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <title>{html.escape(title)}</title>
  <style>{CSS}</style>
</head>
<body>
{body}
</body>
</html>"""


def build_main_book() -> None:
    parts = [
        cover_page(
            title="Cloud Computing & Distributed Systems",
            subtitle="Complete 8-Week Textbook, Exam Traps, Formula Sheet & Complexity Matrix",
            badge="NPTEL Course 106104182",
            contents_note="Self-contained academic compendium covering Clouds & Virtualization, SDN & Geo-DCs, Leader Election & ZooKeeper, Clocks & Snapshots, Paxos & Byzantine Agreement, Cassandra & HBase, P2P DHTs, and MapReduce / Spark / Kafka.",
        )
    ]

    toc_items = [f"<li>{html.escape(label)}</li>" for _, label in WEEKS]
    toc_items.append("<li>Appendix A: Master Complexity Matrix</li>")
    toc_items.append("<li>Appendix B: Master Formula Sheet</li>")
    parts.append(f'<section class="toc"><h1>Table of Contents</h1><ul class="toc-list">{"".join(toc_items)}</ul></section>')

    for idx, (folder, _) in enumerate(WEEKS):
        notes_md = (WEEKS_DIR / folder / "notes.md").read_text(encoding="utf-8")
        cls = "chapter-break" if idx > 0 else ""
        parts.append(f'<section class="{cls}">{convert_markdown_with_math(notes_md)}</section>')

    comp_md = (PYQ_DIR / "master_complexity_matrix.md").read_text(encoding="utf-8")
    parts.append(f'<section class="chapter-break">{convert_markdown_with_math(comp_md)}</section>')

    form_md = (PYQ_DIR / "master_formula_sheet.md").read_text(encoding="utf-8")
    parts.append(f'<section class="chapter-break">{convert_markdown_with_math(form_md)}</section>')

    render_pdf(wrap_doc("CCDS 106104182 Book", "\n".join(parts)), BOOK_DIR / "CCDS_106104182_Book.pdf")


def build_cheatsheets() -> None:
    parts = [
        cover_page(
            title="Rapid Revision Cheatsheets",
            subtitle="All 8 Weekly 1-Page Summaries + Complexity Matrix + Formula Sheet",
            badge="NPTEL 106104182 — Exam Packet",
            contents_note="Designed for final-week active recall and night-before revision. Covers every exact complexity bound, quorum condition, protocol trace rule, and formula.",
        )
    ]

    for idx, (folder, _) in enumerate(WEEKS):
        cs_md = (WEEKS_DIR / folder / "cheatsheet.md").read_text(encoding="utf-8")
        cls = "chapter-break" if idx > 0 else ""
        parts.append(f'<section class="{cls}">{convert_markdown_with_math(cs_md)}</section>')

    for name in ("master_complexity_matrix.md", "master_formula_sheet.md"):
        md = (PYQ_DIR / name).read_text(encoding="utf-8")
        parts.append(f'<section class="chapter-break">{convert_markdown_with_math(md)}</section>')

    render_pdf(wrap_doc("CCDS 106104182 Cheatsheets", "\n".join(parts)), BOOK_DIR / "CCDS_106104182_Cheatsheets.pdf")


def build_mock_exam() -> None:
    parts = [
        cover_page(
            title="50-Question Mock Exam",
            subtitle="Timed 90-Minute NPTEL-Style Practice Paper (100 Marks)",
            badge="NPTEL 106104182 — Mock Exam",
            contents_note="Full-syllabus simulation mirroring Prof. Rajiv Misra's exam style: MCQs, Statement 1 / Statement 2 traps, complexity comparisons, quorum math, and algorithm hand-traces. Complete Answer Key included at the back.",
        )
    ]
    mock_md = (PYQ_DIR / "mock_exam_50q.md").read_text(encoding="utf-8")
    parts.append(f'<section>{convert_markdown_with_math(mock_md)}</section>')
    render_pdf(wrap_doc("CCDS 106104182 Mock Exam", "\n".join(parts)), BOOK_DIR / "CCDS_106104182_Mock_Exam_50Q.pdf")


def build_pyq_bank() -> None:
    parts = [
        cover_page(
            title="120-Question PYQ Drill Bank",
            subtitle="Weeks 1–8 Complete Question Sets with Printable Answer Keys",
            badge="NPTEL 106104182 — Practice Bank",
            contents_note="15 NPTEL-style questions per week (120 questions total) covering conceptual checks, Statement 1/2 traps, numericals, and algorithm traces with concise 1-line explanations.",
        )
    ]
    for idx, (folder, _) in enumerate(WEEKS):
        pyq_md = (WEEKS_DIR / folder / "pyq_drill.md").read_text(encoding="utf-8")
        cls = "chapter-break" if idx > 0 else ""
        parts.append(f'<section class="{cls}">{convert_markdown_with_math(pyq_md)}</section>')
    render_pdf(wrap_doc("CCDS 106104182 PYQ Bank", "\n".join(parts)), BOOK_DIR / "CCDS_106104182_PYQ_Bank_120Q.pdf")


def main() -> None:
    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    build_main_book()
    build_cheatsheets()
    build_mock_exam()
    build_pyq_bank()


if __name__ == "__main__":
    main()
