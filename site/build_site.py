#!/usr/bin/env python3
"""
Compiles all NPTEL 106104182 Markdown study materials into `site/data.js`
so the study website runs instantaneously as a zero-backend static site.

Usage:
    python3 site/build_site.py
"""

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import markdown

REPO_ROOT = Path(__file__).resolve().parent.parent
SITE_DIR = REPO_ROOT / "site"
WEEKS_DIR = REPO_ROOT / "weeks"
PYQ_DIR = REPO_ROOT / "pyq_bank"

WEEKS_META: List[Dict[str, str]] = [
    {
        "id": "week01",
        "num": "01",
        "dir": "week01_clouds_virtualization",
        "short": "Clouds & Virtualization",
        "title": "Clouds, Virtualization & Live VM Migration",
        "lab": "sandpiper_hotspot_sim.py",
    },
    {
        "id": "week02",
        "num": "02",
        "dir": "week02_network_sdn",
        "short": "Network & SDN",
        "title": "Network Virtualization, SDN & Geo-Distributed Clouds",
        "lab": "mininet_topology.py, sdn_flow_sim.py",
    },
    {
        "id": "week03",
        "num": "03",
        "dir": "week03_leader_election_zookeeper",
        "short": "Leader Election & ZK",
        "title": "Leader Election & Apache ZooKeeper",
        "lab": "leader_election_sim.py",
    },
    {
        "id": "week04",
        "num": "04",
        "dir": "week04_clocks_snapshots_mutex",
        "short": "Clocks, Snapshots & Mutex",
        "title": "Clocks, Global Snapshots & Mutual Exclusion",
        "lab": "clocks_and_snapshots.py, mutex_sim.py",
    },
    {
        "id": "week05",
        "num": "05",
        "dir": "week05_consensus_paxos_recovery",
        "short": "Consensus & Paxos",
        "title": "Consensus, Paxos, Byzantine Agreement & Recovery",
        "lab": "paxos_sim.py, byzantine_check.py",
    },
    {
        "id": "week06",
        "num": "06",
        "dir": "week06_nosql_cassandra_hbase",
        "short": "NoSQL: Cassandra & HBase",
        "title": "Cloud Storage — NoSQL (Cassandra & HBase)",
        "lab": "cassandra_internals_sim.py",
    },
    {
        "id": "week07",
        "num": "07",
        "dir": "week07_p2p_dht",
        "short": "P2P & DHTs",
        "title": "Peer-to-Peer Systems & DHTs",
        "lab": "chord_dht_sim.py",
    },
    {
        "id": "week08",
        "num": "08",
        "dir": "week08_mapreduce_spark_kafka",
        "short": "MapReduce, Spark & Kafka",
        "title": "MapReduce, Apache Spark & Apache Kafka",
        "lab": "mapreduce_sim.py, spark_pagerank.py",
    },
]


def _protect_math_and_code(md_text: str) -> Tuple[str, Dict[str, str]]:
    """Temporarily replace code blocks and LaTeX math spans so Python-Markdown doesn't mangle them."""
    placeholders: Dict[str, str] = {}
    counter = 0

    def stash(match: re.Match, kind: str = "RAW") -> str:
        nonlocal counter
        key = f"@@{kind}_{counter}@@"
        counter += 1
        placeholders[key] = match.group(0)
        return key

    # Protect fenced code blocks first so `$` inside code stays literal
    text = re.sub(r"```[\s\S]*?```", lambda m: stash(m, "CODE"), md_text)
    # Protect inline code spans
    text = re.sub(r"`[^`\n]+`", lambda m: stash(m, "ICODE"), text)
    # Protect display math $$...$$
    text = re.sub(r"\$\$[\s\S]+?\$\$", lambda m: stash(m, "DMATH"), text)
    # Protect inline math $...$ (avoid matching currency like $5 followed by space/punctuation)
    text = re.sub(r"(?<!\\)\$(?!\s)(?:\\.|[^$\\\n])+?(?<!\s)\$", lambda m: stash(m, "IMATH"), text)

    return text, placeholders


def _restore_placeholders(html_text: str, placeholders: Dict[str, str]) -> str:
    """Restore math placeholders safely while leaving code blocks to markdown's own output."""
    for key, val in placeholders.items():
        if key.startswith("@@DMATH_") or key.startswith("@@IMATH_"):
            safe_val = val.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            html_text = html_text.replace(key, safe_val)
    return html_text


def render_md_to_html(md_text: str) -> Tuple[str, List[Dict[str, str]]]:
    """Render Markdown to clean HTML with heading IDs and return extracted TOC items."""
    # Protect only math spans while letting markdown handle code blocks natively
    math_map: Dict[str, str] = {}
    counter = 0

    def stash_math(text: str) -> str:
        nonlocal counter
        out = []
        # Split on fenced code blocks and inline code so we never touch `$` inside code
        token_re = re.compile(r"(```[\s\S]*?```|`[^`\n]+`)")
        parts = token_re.split(text)
        for i, part in enumerate(parts):
            if i % 2 == 1:
                out.append(part)
            else:
                def repl(m: re.Match, kind: str) -> str:
                    nonlocal counter
                    key = f"MATHPLACEHOLDER{kind}{counter}END"
                    counter += 1
                    math_map[key] = m.group(0)
                    return key

                p = re.sub(r"\$\$[\s\S]+?\$\$", lambda m: repl(m, "D"), part)
                p = re.sub(r"(?<!\\)\$(?!\s)(?:\\.|[^$\\\n])+?(?<!\s)\$", lambda m: repl(m, "I"), p)
                out.append(p)
        return "".join(out)

    protected = stash_math(md_text)

    md = markdown.Markdown(
        extensions=[
            "tables",
            "fenced_code",
            "toc",
            "sane_lists",
            "attr_list",
        ],
        extension_configs={
            "toc": {"permalink": False, "toc_depth": "2-3"},
        },
    )
    rendered = md.convert(protected)

    # Restore math
    for key, raw_math in math_map.items():
        safe = raw_math.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        rendered = rendered.replace(key, safe)

    # Flatten TOC (h2 and h3)
    toc_items: List[Dict[str, str]] = []

    def walk_toc(tokens):
        for t in tokens:
            level = t.get("level", 2)
            if level in (2, 3):
                toc_items.append({"id": t["id"], "text": t["name"], "level": str(level)})
            if t.get("children"):
                walk_toc(t["children"])

    walk_toc(getattr(md, "toc_tokens", []))

    # Wrap tables in a scrollable container for mobile responsiveness
    rendered = re.sub(
        r"(<table[\s\S]*?</table>)",
        r'<div class="table-wrap">\1</div>',
        rendered,
    )

    return rendered, toc_items


def render_inline_md(text: str) -> str:
    """Render a short snippet (like a question prompt, option, or explanation) without <p> wrappers."""
    html_out, _ = render_md_to_html(text.strip())
    html_out = html_out.strip()
    if html_out.startswith("<p>") and html_out.endswith("</p>") and html_out.count("<p>") == 1:
        html_out = html_out[3:-4]
    return html_out


def strip_md_to_plain(text: str, limit: int = 3500) -> str:
    """Extract plain searchable text from markdown."""
    t = re.sub(r"```[\s\S]*?```", " ", text)
    t = re.sub(r"`([^`]+)`", r"\1", t)
    t = re.sub(r"!\[.*?\]\(.*?\)", " ", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
    t = re.sub(r"[#*_>|~-]{2,}", " ", t)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t[:limit]


def parse_answer_key(details_text: str) -> Dict[int, Dict[str, str]]:
    """Parse numbered answer key lines like `1. **(C)** Explanation...`"""
    answers: Dict[int, Dict[str, str]] = {}
    pattern = re.compile(
        r"^\s*(\d+)\.\s*\*\*\(([A-D])\)\*\*\s*(.+?)(?=\n\s*\d+\.\s*\*\*\([A-D]\)\*\*|\n\s*</details>|\Z)",
        re.MULTILINE | re.DOTALL,
    )
    for m in pattern.finditer(details_text):
        qnum = int(m.group(1))
        choice = m.group(2).strip().upper()
        expl = " ".join(line.strip() for line in m.group(3).strip().splitlines())
        answers[qnum] = {"answer": choice, "explanation": expl}
    return answers


def parse_options_block(opt_text: str) -> List[Dict[str, str]]:
    """Parse options whether one per line (`- (A) ...`) or inline (`- (A) ... (B) ...`)."""
    # Normalize inline options into separate markers
    normalized = re.sub(r"\s{1,}\(([A-D])\)\s+", r"\n(\1) ", opt_text)
    normalized = re.sub(r"^\s*-\s*", "", normalized, flags=re.MULTILINE)
    opts: List[Dict[str, str]] = []
    for m in re.finditer(r"^\s*\(([A-D])\)\s*(.+)$", normalized, re.MULTILINE):
        opts.append({
            "key": m.group(1),
            "text": m.group(2).strip(),
            "html": render_inline_md(m.group(2).strip()),
        })
    return opts


def parse_questions(md_text: str, id_prefix: str, week_map: Optional[Dict[int, str]] = None) -> List[Dict]:
    """Parse NPTEL-style MCQs + answer key from a markdown file."""
    # Split off answer key <details> block
    details_match = re.search(r"<details[\s\S]*?</details>", md_text)
    if details_match:
        body = md_text[: details_match.start()]
        answers = parse_answer_key(details_match.group(0))
    else:
        body = md_text
        answers = {}

    # Detect week headings if present (used in mock exam)
    heading_positions: List[Tuple[int, str]] = []
    for hm in re.finditer(r"^###\s+Week\s+(\d+)\s*:\s*(.+)$", body, re.MULTILINE):
        heading_positions.append((hm.start(), f"week{int(hm.group(1)):02d}"))

    def week_for_pos(pos: int) -> Optional[str]:
        current = None
        for hpos, wid in heading_positions:
            if hpos <= pos:
                current = wid
        return current

    # Match each **Q<N>.** block
    q_starts = list(re.finditer(r"\*\*Q(\d+)\.\*\*\s*", body))
    questions: List[Dict] = []

    for idx, qm in enumerate(q_starts):
        qnum = int(qm.group(1))
        start = qm.end()
        end = q_starts[idx + 1].start() if idx + 1 < len(q_starts) else len(body)
        chunk = body[start:end]
        # Strip trailing horizontal rules or section headings
        chunk = re.split(r"\n---\s*|\n###\s+", chunk)[0].strip()

        # Find first option marker `- (A)`
        opt_start = re.search(r"^\s*-\s*\(A\)", chunk, re.MULTILINE)
        if opt_start:
            prompt_md = chunk[: opt_start.start()].strip()
            options_md = chunk[opt_start.start() :].strip()
        else:
            prompt_md = chunk
            options_md = ""

        # Detect question tag like *(Numerical)* or *(Trace)*
        tag = "MCQ"
        tag_m = re.match(r"^\*\(([^)]+)\)\*\s*", prompt_md)
        if tag_m:
            tag = tag_m.group(1).strip()
            prompt_md = prompt_md[tag_m.end() :].strip()
        elif "Statement 1" in prompt_md and "Statement 2" in prompt_md:
            tag = "Statement 1/2"

        options = parse_options_block(options_md)
        ans_info = answers.get(qnum, {"answer": "", "explanation": ""})
        wid = week_for_pos(qm.start()) if heading_positions else (week_map.get(qnum) if week_map else None)

        questions.append({
            "id": f"{id_prefix}-q{qnum:02d}",
            "num": qnum,
            "weekId": wid,
            "tag": tag,
            "promptHtml": render_inline_md(prompt_md),
            "promptText": strip_md_to_plain(prompt_md, 400),
            "options": options,
            "answer": ans_info["answer"],
            "explanationHtml": render_inline_md(ans_info["explanation"]),
            "explanationText": strip_md_to_plain(ans_info["explanation"], 300),
        })

    return questions


def build_data() -> Dict:
    docs: Dict[str, Dict] = {}
    search_index: List[Dict] = []
    weeks_out: List[Dict] = []

    # Reference documents
    ref_files = [
        ("start_here", "Study Roadmap", "Start Here — Plain-English Study Path", REPO_ROOT / "START_HERE.md"),
        ("complexity", "Complexity Matrix", "Master Complexity Matrix", PYQ_DIR / "master_complexity_matrix.md"),
        ("formulas", "Formula Sheet", "Master Formula Sheet", PYQ_DIR / "master_formula_sheet.md"),
    ]
    for doc_id, short, title, path in ref_files:
        if path.exists():
            raw = path.read_text(encoding="utf-8")
            html_out, toc = render_md_to_html(raw)
            docs[doc_id] = {
                "id": doc_id,
                "title": title,
                "short": short,
                "kind": "reference",
                "html": html_out,
                "toc": toc,
            }
            search_index.append({
                "id": f"ref:{doc_id}",
                "title": title,
                "kind": "Reference",
                "route": f"#/ref/{doc_id}",
                "snippet": strip_md_to_plain(raw, 280),
                "text": strip_md_to_plain(raw, 5000).lower(),
            })

    # Weekly modules
    total_pyqs = 0
    for meta in WEEKS_META:
        wdir = WEEKS_DIR / meta["dir"]
        notes_raw = (wdir / "notes.md").read_text(encoding="utf-8")
        cheat_raw = (wdir / "cheatsheet.md").read_text(encoding="utf-8")
        pyq_raw = (wdir / "pyq_drill.md").read_text(encoding="utf-8")
        lab_path = wdir / "labs" / "README.md"
        lab_raw = lab_path.read_text(encoding="utf-8") if lab_path.exists() else ""

        notes_html, notes_toc = render_md_to_html(notes_raw)
        cheat_html, cheat_toc = render_md_to_html(cheat_raw)
        lab_html, lab_toc = render_md_to_html(lab_raw) if lab_raw else ("", [])
        questions = parse_questions(pyq_raw, meta["id"])
        total_pyqs += len(questions)

        # Ensure every question knows its weekId
        for q in questions:
            q["weekId"] = meta["id"]

        # Verify answers parsed properly
        missing_ans = [q["num"] for q in questions if not q["answer"] or len(q["options"]) != 4]
        if missing_ans:
            print(f"  [WARN] {meta['id']} has incomplete questions: {missing_ans}")

        # Add search entries for week notes, cheatsheet, and questions
        search_index.append({
            "id": f"{meta['id']}:notes",
            "title": f"Week {meta['num']} Notes — {meta['short']}",
            "kind": "Notes",
            "route": f"#/week/{meta['id']}/notes",
            "snippet": strip_md_to_plain(notes_raw, 240),
            "text": strip_md_to_plain(notes_raw, 8000).lower(),
        })
        search_index.append({
            "id": f"{meta['id']}:cheat",
            "title": f"Week {meta['num']} Cheatsheet — {meta['short']}",
            "kind": "Cheatsheet",
            "route": f"#/week/{meta['id']}/cheatsheet",
            "snippet": strip_md_to_plain(cheat_raw, 240),
            "text": strip_md_to_plain(cheat_raw, 5000).lower(),
        })
        for q in questions:
            search_index.append({
                "id": q["id"],
                "title": f"W{meta['num']} Q{q['num']}: {q['promptText'][:72]}",
                "kind": "PYQ",
                "route": f"#/week/{meta['id']}/quiz?q={q['num']}",
                "snippet": q["promptText"][:180],
                "text": (q["promptText"] + " " + q["explanationText"]).lower(),
            })

        weeks_out.append({
            **meta,
            "notes": {"html": notes_html, "toc": notes_toc, "readMins": max(4, round(len(notes_raw.split()) / 200))},
            "cheatsheet": {"html": cheat_html, "toc": cheat_toc, "readMins": max(2, round(len(cheat_raw.split()) / 200))},
            "labDoc": {"html": lab_html, "toc": lab_toc},
            "questions": questions,
        })

    # Mock Exam (50Q)
    mock_raw = (PYQ_DIR / "mock_exam_50q.md").read_text(encoding="utf-8")
    mock_questions = parse_questions(mock_raw, "mock")
    missing_mock = [q["num"] for q in mock_questions if not q["answer"] or len(q["options"]) != 4]
    if missing_mock:
        print(f"  [WARN] mock_exam has incomplete questions: {missing_mock}")

    for q in mock_questions:
        search_index.append({
            "id": q["id"],
            "title": f"Mock Q{q['num']}: {q['promptText'][:72]}",
            "kind": "Mock Exam",
            "route": f"#/mock?q={q['num']}",
            "snippet": q["promptText"][:180],
            "text": (q["promptText"] + " " + q["explanationText"]).lower(),
        })

    return {
        "meta": {
            "courseCode": "NPTEL 106104182",
            "courseTitle": "Cloud Computing & Distributed Systems",
            "institution": "IIT Patna",
            "instructor": "Prof. Rajiv Misra",
            "generatedAt": datetime.now(timezone.utc).isoformat(),
            "totalWeeks": len(weeks_out),
            "totalPyqs": total_pyqs,
            "totalMock": len(mock_questions),
        },
        "refs": docs,
        "weeks": weeks_out,
        "mock": {
            "title": "50-Question Timed NPTEL Mock Exam",
            "durationMins": 90,
            "marksPerQuestion": 2,
            "questions": mock_questions,
        },
        "search": search_index,
    }


def main() -> None:
    SITE_DIR.mkdir(parents=True, exist_ok=True)
    data = build_data()
    out_file = SITE_DIR / "data.js"
    payload = "window.STUDY_DATA = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n"
    out_file.write_text(payload, encoding="utf-8")
    size_kb = out_file.stat().st_size / 1024
    print(f"Built {out_file.relative_to(REPO_ROOT)} ({size_kb:.1f} KB)")
    print(f"  Weeks: {data['meta']['totalWeeks']}")
    print(f"  Weekly PYQs: {data['meta']['totalPyqs']}")
    print(f"  Mock Exam Qs: {data['meta']['totalMock']}")
    print(f"  Search entries: {len(data['search'])}")


if __name__ == "__main__":
    main()
