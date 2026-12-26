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

.week-banner {
  background: linear-gradient(120deg, #1b365d 0%, #2b5876 100%);
  color: #ffffff;
  padding: 12px 16px;
  border-radius: 5px;
  margin: 0 0 12px 0;
  page-break-after: avoid;
}
.week-banner .wk-tag {
  font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
  font-size: 7.5pt;
  font-weight: 700;
  letter-spacing: 1.5px;
  text-transform: uppercase;
  color: #93c5fd;
}
.week-banner .wk-title {
  font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
  font-size: 15.5pt;
  font-weight: 800;
  margin: 3px 0 0 0;
  color: #ffffff;
}

.cheatsheet-card {
  margin: 12px 0;
  padding: 10px 14px;
  background: #f8fafc;
  border: 1pt solid #94a3b8;
  border-top: 3.5pt solid #1d4ed8;
  border-radius: 4px;
  page-break-inside: avoid;
}
.cheatsheet-card .card-label {
  font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
  font-size: 8pt;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 1px;
  color: #1d4ed8;
  margin-bottom: 6px;
}

.lab-card {
  margin: 12px 0;
  padding: 10px 14px;
  background: #fffbeb;
  border: 0.9pt solid #fcd34d;
  border-left: 4pt solid #d97706;
  border-radius: 4px;
  page-break-inside: avoid;
}
.lab-card .card-label {
  font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
  font-size: 8pt;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 1px;
  color: #b45309;
  margin-bottom: 6px;
}

.companion-guide {
  margin: 8px 0 12px 0;
  padding: 10px 14px;
  background: #eff6ff;
  border: 0.8pt solid #93c5fd;
  border-radius: 4px;
  font-size: 9.2pt;
  page-break-inside: avoid;
}

.toc-grid {
  width: 100%;
  border-collapse: collapse;
  margin-top: 10px;
  font-family: "Liberation Sans", "DejaVu Sans", Arial, sans-serif;
  font-size: 8.6pt;
}
.toc-grid th {
  background: #1e3a5f;
  color: #ffffff;
  padding: 6px 8px;
}
.toc-grid td {
  padding: 5.5px 8px;
  border: 0.5pt solid #cbd5e1;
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
    (r"\cap", "∩"),
    (r"\cup", "∪"),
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


def _extract_braced(s: str, start: int) -> Tuple[str, int]:
    """Read a balanced {...} group starting at s[start] == '{'."""
    depth = 0
    for idx in range(start, len(s)):
        if s[idx] == "{":
            depth += 1
        elif s[idx] == "}":
            depth -= 1
            if depth == 0:
                return s[start + 1 : idx], idx + 1
    return s[start + 1 :], len(s)


def _replace_cmd_1arg(s: str, cmd: str, fmt) -> str:
    """Replace balanced \\cmd{arg} recursively."""
    out = []
    i = 0
    token = "\\" + cmd + "{"
    while i < len(s):
        pos = s.find(token, i)
        if pos == -1:
            out.append(s[i:])
            break
        out.append(s[i:pos])
        arg, end = _extract_braced(s, pos + len(token) - 1)
        out.append(fmt(_replace_cmd_1arg(arg, cmd, fmt)))
        i = end
    return "".join(out)


def _replace_frac(s: str) -> str:
    """Replace balanced \\frac{num}{den} recursively."""
    out = []
    i = 0
    token = r"\frac{"
    while i < len(s):
        pos = s.find(token, i)
        if pos == -1:
            out.append(s[i:])
            break
        out.append(s[i:pos])
        num, after_num = _extract_braced(s, pos + len(token) - 1)
        while after_num < len(s) and s[after_num] == " ":
            after_num += 1
        if after_num < len(s) and s[after_num] == "{":
            den, end = _extract_braced(s, after_num)
            num_h = _replace_frac(num)
            den_h = _replace_frac(den)
            out.append(f'<span class="frac"><span class="num">{num_h}</span><span class="den">{den_h}</span></span>')
            i = end
        else:
            out.append(num)
            i = after_num
    return "".join(out)


def _render_latex_expr(expr: str) -> str:
    """Convert common inline/display LaTeX math to clean HTML + Unicode (zero leaked commands)."""
    s = expr.strip()

    # Replace LaTeX thousands-separator braces {,} -> ,
    s = s.replace("{,}", ",")

    # Replace \left / \right first
    s = s.replace(r"\left", "").replace(r"\right", "")

    # Unwrap \mathbf{...} as bold HTML, and \text/\mathrm/\emph/\texttt as plain text (brace-aware!)
    for _ in range(3):
        s = _replace_cmd_1arg(s, "mathbf", lambda a: f"<strong>{a}</strong>")
        s = _replace_cmd_1arg(s, "text", lambda a: a)
        s = _replace_cmd_1arg(s, "mathrm", lambda a: a)
        s = _replace_cmd_1arg(s, "emph", lambda a: f"<em>{a}</em>")
        s = _replace_cmd_1arg(s, "texttt", lambda a: f"<code>{a}</code>")

    # Convert \frac{num}{den} (brace-aware so nested 2^{\ell-1}+1 works!)
    s = _replace_frac(s)

    # Convert \sqrt{x} (brace-aware)
    s = _replace_cmd_1arg(s, "sqrt", lambda a: f"√({a})")

    # Superscripts/subscripts with braces
    s = re.sub(r"\^\{([^{}]*)\}", r"<sup>\1</sup>", s)
    s = re.sub(r"_\{([^{}]*)\}", r"<sub>\1</sub>", s)
    s = re.sub(r"\^([A-Za-z0-9ℓ+\-])", r"<sup>\1</sup>", s)
    s = re.sub(r"_([A-Za-z0-9ℓ])", r"<sub>\1</sub>", s)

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

        # Normalize with Ghostscript to strip Skia's tagged structure tree and flatten /Pages
        # so strict viewers (including GitHub's inline PDF viewer) render every page cleanly.
        clean_pdf = output_pdf.with_suffix(".clean.pdf")
        subprocess.run(
            [
                "gs",
                "-q",
                "-dNOPAUSE",
                "-dBATCH",
                "-dSAFER",
                "-sDEVICE=pdfwrite",
                "-dCompatibilityLevel=1.4",
                "-dPDFSETTINGS=/prepress",
                "-dEmbedAllFonts=true",
                "-dSubsetFonts=true",
                f"-sOutputFile={clean_pdf}",
                str(output_pdf),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        clean_pdf.replace(output_pdf)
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


def build_master_companion() -> None:
    """Single all-in-one handbook to keep open while watching lectures, doing assignments & labs."""
    parts = [
        cover_page(
            title="Master Study & Lab Companion",
            subtitle="The Single Go-To Reference for Lectures, Weekly Assignments, Labs & Final Exam",
            badge="NPTEL 106104182 — All-in-One Handbook",
            contents_note="Combines complete lecture notes, 1-page rapid cheatsheets, runnable Python lab guides, 120 weekly PYQ drills with explanations, Master Complexity Matrix, Master Formula Sheet, and the 50-question timed Mock Exam — all in one structured PDF.",
        )
    ]

    # Study Roadmap & How to Use While Watching Lectures
    roadmap_rows = []
    for i, (folder, label) in enumerate(WEEKS, 1):
        lab_dir = WEEKS_DIR / folder / "labs"
        py_files = ", ".join(f"<code>{p.name}</code>" for p in sorted(lab_dir.glob("*.py")))
        roadmap_rows.append(
            f"<tr><td><strong>Week {i}</strong></td><td>{html.escape(label.split(': ', 1)[1])}</td>"
            f"<td>{py_files}</td><td>Notes &bull; Cheatsheet &bull; Lab &bull; 15 PYQs</td></tr>"
        )

    parts.append(f"""
    <section class="toc">
      <h1>How to Use This Companion &amp; Full Contents</h1>
      <div class="companion-guide">
        <strong>3-Step Lecture → Assignment → Lab Workflow</strong>
        <ol style="margin:6px 0 2px 0;">
          <li><strong>While watching a lecture:</strong> Keep that week's <em>Lecture Notes</em> open to follow architectures, diagrams, and worked numericals without pausing to copy formulas.</li>
          <li><strong>Before/during the weekly assignment:</strong> Scan the blue <em>Rapid Cheatsheet Card</em> + red <em>High-Yield Exam Traps</em> box, then double-check every bound in <em>Appendix A (Complexity Matrix)</em> and <em>Appendix B (Formula Sheet)</em>.</li>
          <li><strong>For hands-on intuition:</strong> Run the amber-boxed <em>Python Lab Guide</em> in your terminal to watch live traces (Sandpiper Volume, OpenFlow, LCR/HS, Chandy–Lamport, Paxos, Byzantine 3f+1, Bloom filter, Chord, MapReduce/PageRank).</li>
        </ol>
      </div>
      <table class="toc-grid">
        <thead>
          <tr><th>Section</th><th>Module / Contents</th><th>Runnable Lab(s)</th><th>Included Inside</th></tr>
        </thead>
        <tbody>
          {"".join(roadmap_rows)}
          <tr><td><strong>Appendix A</strong></td><td>Master Complexity Matrix</td><td>—</td><td>All Msg / Time / State / Fault bounds</td></tr>
          <tr><td><strong>Appendix B</strong></td><td>Master Formula Sheet</td><td>—</td><td>Every exam formula (Weeks 1–8)</td></tr>
          <tr><td><strong>Appendix C</strong></td><td>50-Question Timed Mock Exam</td><td>—</td><td>90-min full paper + Answer Key</td></tr>
        </tbody>
      </table>
      <div class="companion-guide" style="margin-top:14px; background:#fef2f2; border-color:#fca5a5;">
        <strong style="color:#991b1b;">Top 6 Exam-Day Rules (Prof. Rajiv Misra Style)</strong>
        <ul style="margin:6px 0 0 0;">
          <li><strong>Statement 1 / Statement 2 traps:</strong> Watch subtle swaps (<em>full vs. para</em>, <em>namespaces vs. cgroups</em>, <em>Chubby/Paxos vs. ZooKeeper/ZAB</em>, <em>Lamport vs. Vector</em>, <em>orphan vs. in-transit</em>, <em>narrow vs. wide</em>).</li>
          <li><strong>Strict vs. loose inequalities:</strong> Strong quorum = <code>R + W &gt; N</code> (strictly greater). Popek &amp; Goldberg = <code>Sensitive ⊆ Privileged</code>.</li>
          <li><strong>Fault bounds:</strong> Crash sync = <code>f+1</code> | Paxos/Raft/ZAB = <code>2f+1</code> | Byzantine oral LSP = <code>3f+1</code> (<code>f+1</code> rounds) | Signed LSP = <code>f+2</code>.</li>
          <li><strong>Exact mutex messages:</strong> Central = <code>3</code> | Lamport = <code>3(N-1)</code> | Ricart–Agrawala = <code>2(N-1)</code> | Maekawa = <code>3√N–5√N</code>.</li>
          <li><strong>Normalized units:</strong> Always convert Sandpiper percentages to fractions in <code>[0, 1)</code> before plugging into <code>V</code>.</li>
          <li><strong>Chord finger formula:</strong> <code>start = (n + 2^(i-1)) mod 2^m</code>, then take <strong>successor(start)</strong>!</li>
        </ul>
      </div>
    </section>
    """)

    # All 8 Weeks — unified: Banner + Notes + Cheatsheet Card + Lab Guide Card + 15Q PYQ Drill
    for i, (folder, label) in enumerate(WEEKS, 1):
        wk_path = WEEKS_DIR / folder
        notes_md = (wk_path / "notes.md").read_text(encoding="utf-8")
        cs_md = (wk_path / "cheatsheet.md").read_text(encoding="utf-8")
        lab_md = (wk_path / "labs" / "README.md").read_text(encoding="utf-8")
        pyq_md = (wk_path / "pyq_drill.md").read_text(encoding="utf-8")

        short_title = label.split(": ", 1)[1]
        parts.append(f"""
        <section class="chapter-break">
          <div class="week-banner">
            <div class="wk-tag">Part {i} of 8 &bull; Complete Week {i} Study Module</div>
            <div class="wk-title">{html.escape(label)}</div>
          </div>
          {convert_markdown_with_math(notes_md)}
          <div class="cheatsheet-card">
            <div class="card-label">Quick Assignment Lookup &bull; Week {i} Cheatsheet ({html.escape(short_title)})</div>
            {convert_markdown_with_math(cs_md)}
          </div>
          <div class="lab-card">
            <div class="card-label">Hands-On Lab Walkthrough &bull; Week {i} Simulator</div>
            {convert_markdown_with_math(lab_md)}
          </div>
        </section>
        <section class="chapter-break">
          <div class="week-banner" style="background: linear-gradient(120deg, #166534 0%, #15803d 100%);">
            <div class="wk-tag" style="color:#bbf7d0;">Week {i} Practice &bull; Assignment &amp; PYQ Drill</div>
            <div class="wk-title">{html.escape(short_title)} — 15 Questions</div>
          </div>
          {convert_markdown_with_math(pyq_md)}
        </section>
        """)

    # Appendix A: Master Complexity Matrix
    comp_md = (PYQ_DIR / "master_complexity_matrix.md").read_text(encoding="utf-8")
    parts.append(f"""
    <section class="chapter-break">
      <div class="week-banner">
        <div class="wk-tag">Appendix A &bull; Assignment &amp; Exam Lookup</div>
        <div class="wk-title">Master Complexity Matrix</div>
      </div>
      {convert_markdown_with_math(comp_md)}
    </section>
    """)

    # Appendix B: Master Formula Sheet
    form_md = (PYQ_DIR / "master_formula_sheet.md").read_text(encoding="utf-8")
    parts.append(f"""
    <section class="chapter-break">
      <div class="week-banner">
        <div class="wk-tag">Appendix B &bull; Numerical Quick-Reference</div>
        <div class="wk-title">Master Formula Sheet</div>
      </div>
      {convert_markdown_with_math(form_md)}
    </section>
    """)

    # Appendix C: 50-Question Mock Exam
    mock_md = (PYQ_DIR / "mock_exam_50q.md").read_text(encoding="utf-8")
    parts.append(f"""
    <section class="chapter-break">
      <div class="week-banner" style="background: linear-gradient(120deg, #7c2d12 0%, #b45309 100%);">
        <div class="wk-tag" style="color:#fde68a;">Appendix C &bull; Full Syllabus Simulation</div>
        <div class="wk-title">50-Question Timed NPTEL Mock Exam</div>
      </div>
      {convert_markdown_with_math(mock_md)}
    </section>
    """)

    render_pdf(
        wrap_doc("CCDS 106104182 Master Study & Lab Companion", "\n".join(parts)),
        BOOK_DIR / "CCDS_106104182_Master_Companion.pdf",
    )


def main() -> None:
    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    build_main_book()
    build_cheatsheets()
    build_mock_exam()
    build_pyq_bank()
    build_master_companion()


if __name__ == "__main__":
    main()
