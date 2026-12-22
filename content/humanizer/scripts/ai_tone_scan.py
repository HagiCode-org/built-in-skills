#!/usr/bin/env python3
"""Scan finished Simplified Chinese prose for AI-tone markers. Report only; never rewrites.

Usage:
    python3 ai_tone_scan.py <file.md | -> [--max-examples N] [--json] [--check] [--against ORIGINAL]

Pass "-" to read the text from standard input (a draft that is not in a file yet).

With --against, the text is treated as a rewrite of ORIGINAL. Every contrast frame in
ORIGINAL (不是A而是B, 并非A而是B, 与其说A不如说B, 看似A实则B, 表面上A实际上B,
你以为A其实B) denies a claim A; the scan reports each A whose wording no longer
appears in the rewrite, because removing the frame by deleting A drops a fact.

Each marker is counted per 1,000 Han characters of body text. Front matter, fenced
code, inline code, URLs, block quotes, table rows, HTML or JSX lines and MDX
import/export lines are skipped; headings are only counted. Reference densities come from a published corpus study (see
references/ai-tone.md, "Sources"); they describe corpora, not a single article, so a
hit is a place to look at, never proof that a machine wrote the text.

Standard library only. Exit code 0 on success, 2 on a usage or read error. With
--check, exit code 1 when any A-level marker still has hits, or, with --against, when
any denied claim is missing: each one must then be fixed or kept with a stated reason.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

HAN = re.compile(r"[\u4e00-\u9fff]")
CLAUSE_END = "。！？；"


@dataclass
class Marker:
    key: str
    name: str
    level: str  # A: fix by default, B: judge each hit, F: density only
    pattern: re.Pattern[str] | None
    human: float | None = None  # reference density per 1,000 Han chars
    ai: float | None = None
    hint: str = ""
    skip_list_items: bool = False


MARKERS = [
    Marker(
        "contrast-frame",
        "翻案对举（不是A而是B 一类）",
        "A",
        re.compile(
            r"不是[^。！？；\n]{1,30}?[，,]?\s*而是"
            r"|并非[^。！？；\n]{1,30}?[，,]?\s*而是"
            r"|与其说[^。！？；\n]{1,30}?不如说"
            r"|看似[^。！？；\n]{1,30}?实则"
            r"|表面上?[^。！？；\n]{1,30}?实际上"
            r"|你以为[^。！？；\n]{1,30}?其实"
            r"|不重要[，,][^。！？；\n]{0,10}?重要的是"
        ),
        human=0.22,
        ai=0.73,
        hint="直接说 B。A 若是文中的判断（B 对、A 不对），不能删，用原词单独成句：「壁垒不是模型能力，而是工作流设计」改成「壁垒是工作流设计，模型能力算不上壁垒」。只有读者确实持有 A 这个误解时才保留对举。",
    ),
    Marker(
        "announce-colon",
        "提示语冒号（一句话总结： 一类）",
        "A",
        re.compile(
            r"(?:一句话总结|一句话概括|总结一下|简单来说|简而言之|核心是|核心在于|关键是|关键在于"
            r"|本质上是|答案是|原因如下|原因很简单|结论是|结论很简单|重点是)[:：]"
        ),
        human=0.08,
        ai=0.29,
        hint="提示语不带信息就删掉，直接写内容；前半句承接上文时只把冒号换成句号或逗号。",
    ),
    Marker(
        "throat-clearing",
        "起手式（说白了 / 先说结论 一类）",
        "A",
        re.compile(r"说白了|说穿了|说到底|先说结论|先给结论|坦白讲|不得不说|毫不夸张地说"),
        hint="删掉起手语，直接给判断。",
    ),
    Marker(
        "topic-shell",
        "前置话题壳（对于……来说 / 就……而言）",
        "A",
        re.compile(
            r"对于[^。！？；，\n]{1,20}?(?:来说|而言)"
            r"|就[^。！？；，\n]{1,15}?而言"
            r"|在[^。！？；，\n]{1,15}?方面[，,]"
        ),
        hint="后句的主语就是这个对象时，把对象直接放到主语位置。",
    ),
    Marker(
        "signpost-opener",
        "句首路标连接词（然而， / 因此， / 此外，）",
        "B",
        re.compile(
            r"(?:^|(?<=[。！？；\n]))\s*(?:然而|因此|此外|与此同时|综上所述|归根结底|总而言之|值得注意的是|值得一提的是)[，,]"
        ),
        hint="移到主语后，或换成「不过」「其实」；论证确实需要路标时保留。相邻段都这样开头时优先处理。",
    ),
    Marker(
        "pause-list",
        "顿号并列三项及以上（同一分句）",
        "B",
        re.compile(r"[^、，。！？；：\n]{1,20}(?:、[^、，。！？；：\n]{1,20}){2,}"),
        human=1.78,
        ai=3.21,
        hint="能概括就概括；必须列全时，改变其中一项的句法。法规条款、配置项清单不改。",
        skip_list_items=True,
    ),
    Marker(
        "de-chain",
        "长前置定语（一个分句里「的」连用三次及以上）",
        "B",
        None,  # counted by count_de_chains
        hint="拆成两个分句，让中心名词早出现。术语和固定说法不拆。",
    ),
    Marker(
        "em-dash",
        "破折号",
        "F",
        re.compile(r"——|—"),
        human=0.80,
        hint="密度超过 2/千字时逐处检查：装饰性停顿改成直说，承担插入解释的保留。少于人类参考值时不补。",
    ),
    Marker(
        "semicolon",
        "分号",
        "F",
        re.compile(r"；"),
        hint="逐处看能否拆成句号；有真实并列层级时保留。",
    ),
]

# Features the corpus study tested and rejected: the scan counts nothing for them, and
# the rewrite must not touch them. Kept here so the report can say so.
REJECTED = [
    "序数词小标题（一、二、三 / 第一，第二）",
    "「这意味着」「这表明」式复述",
    "冒号引出列表（「常见的情况有三种：」+ 列表）",
    "首先 / 其次 / 最后 / 总之",
    "赋能、闭环、抓手 这类词的黑名单",
    "句长、段长不够参差",
    "设问、明喻、模糊量词、名词化",
]


@dataclass
class Line:
    number: int
    text: str
    is_list_item: bool


@dataclass
class Body:
    lines: list[Line] = field(default_factory=list)
    headings: int = 0


def extract_body(raw: str) -> Body:
    body = Body()
    lines = raw.splitlines()
    i = 0
    if lines and lines[0].strip() == "---":
        for j in range(1, len(lines)):
            if lines[j].strip() == "---":
                i = j + 1
                break
    in_fence = False
    fence = ""
    for idx in range(i, len(lines)):
        line = lines[idx]
        stripped = line.strip()
        if in_fence:
            if stripped.startswith(fence):
                in_fence = False
            continue
        m = re.match(r"(`{3,}|~{3,})", stripped)
        if m:
            in_fence, fence = True, m.group(1)
            continue
        if not stripped or stripped.startswith(">") or stripped.startswith("|"):
            continue
        if re.match(r"#{1,6}\s", stripped):
            body.headings += 1
            continue
        if stripped.startswith(("<", "import ", "export ")) or re.match(r"!\[", stripped):
            continue
        is_item = bool(re.match(r"([-*+]|\d+[.)])\s", stripped))
        text = re.sub(r"`[^`]*`", " ", line)
        text = re.sub(r"https?://\S+", " ", text)
        text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
        body.lines.append(Line(idx + 1, text, is_item))
    return body


def count_de_chains(line: Line) -> list[str]:
    hits = []
    for clause in re.split(r"[，。！？；：、,]", line.text):
        if clause.count("的") >= 3 and len(HAN.findall(clause)) >= 12:
            hits.append(clause.strip())
    return hits


def scan(raw: str, max_examples: int) -> dict:
    body = extract_body(raw)
    han = sum(len(HAN.findall(line.text)) for line in body.lines)
    per_k = (lambda n: round(n * 1000 / han, 2)) if han else (lambda n: 0.0)
    results = []
    for marker in MARKERS:
        examples: list[dict] = []
        count = 0
        for line in body.lines:
            if marker.skip_list_items and line.is_list_item:
                continue
            if marker.key == "de-chain":
                found = count_de_chains(line)
            else:
                found = [m.group(0).strip() for m in marker.pattern.finditer(line.text)]
            count += len(found)
            for text in found:
                if len(examples) < max_examples:
                    examples.append({"line": line.number, "text": text[:60]})
        results.append(
            {
                "key": marker.key,
                "name": marker.name,
                "level": marker.level,
                "count": count,
                "per_1000": per_k(count),
                "human_ref": marker.human,
                "ai_ref": marker.ai,
                "hint": marker.hint,
                "examples": examples,
            }
        )
    return {
        "han_chars": han,
        "body_lines": len(body.lines),
        "headings": body.headings,
        "headings_per_1000": per_k(body.headings),
        "too_short": han < 300,
        "markers": results,
        "rejected_features": REJECTED,
    }


DENIED_CLAIM = re.compile(
    r"(?:不是|并非)(?P<a1>[^。！？；\n]{1,30}?)[，,]?\s*而是"
    r"|与其说(?P<a2>[^。！？；\n]{1,30}?)[，,]?\s*不如说"
    r"|看似(?P<a3>[^。！？；\n]{1,30}?)[，,]?\s*实则"
    r"|表面上?(?P<a4>[^。！？；\n]{1,30}?)[，,]?\s*实际上"
    r"|你以为(?P<a5>[^。！？；\n]{1,30}?)[，,]?\s*其实"
)
WORD = re.compile(r"[\u4e00-\u9fffA-Za-z0-9]+")
CLAIM_WINDOW = 4  # this many consecutive characters of A must survive somewhere


def compact(text: str) -> str:
    return "".join(WORD.findall(text)).lower()


FILLER = set("的了地得是个一这那")


def claim_kept(claim: str, lines: list[str]) -> bool:
    """True when the claim is still in the text.

    Either a run of CLAIM_WINDOW characters of it (all of it when shorter) survives, or,
    for a claim of five or more content characters, one line holds every one of them
    (the claim reworded in place: 简单的功能叠加 -> 功能的简单叠加).
    """
    size = min(CLAIM_WINDOW, len(claim))
    windows = {claim[i : i + size] for i in range(len(claim) - size + 1)}
    if any(w in line for line in lines for w in windows):
        return True
    content = set(claim) - FILLER
    return len(content) >= 5 and any(content <= set(line) for line in lines)


def check_against(original_raw: str, new_raw: str) -> dict:
    new_lines = [compact(line.text) for line in extract_body(new_raw).lines]
    checked, missing = 0, []
    for line in extract_body(original_raw).lines:
        for m in DENIED_CLAIM.finditer(line.text):
            raw_claim = next(g for g in m.groups() if g is not None)
            claim = compact(raw_claim)
            if not claim:
                continue
            checked += 1
            if not claim_kept(claim, new_lines):
                missing.append({"line": line.number, "claim": raw_claim.strip(" ，,"), "frame": m.group(0).strip()[:60]})
    return {
        "checked": checked,
        "missing": missing,
        "hint": "原稿用对举否定了这个说法，改后稿里找不到它。它若是文中的判断，用原词写回一句平实陈述（「模型能力算不上壁垒」）；"
        "只有没人持有的稻草人才可以删，交付时列为含义改动。",
    }


def render(report: dict, path: str) -> str:
    out = [f"AI-tone scan: {path}", f"Body: {report['han_chars']} Han characters, {report['body_lines']} lines, {report['headings']} headings"]
    if report["too_short"]:
        out.append("Note: fewer than 300 Han characters; densities are not meaningful, read the hits one by one.")
    levels = {"A": "A  fix by default", "B": "B  judge each hit", "F": "F  density only, model fingerprint"}
    for level, title in levels.items():
        rows = [r for r in report["markers"] if r["level"] == level]
        out.append("")
        out.append(f"[{title}]")
        for r in rows:
            ref = []
            if r["human_ref"] is not None:
                ref.append(f"human ~{r['human_ref']}")
            if r["ai_ref"] is not None:
                ref.append(f"AI ~{r['ai_ref']}")
            ref_text = f" (ref per 1,000: {', '.join(ref)})" if ref else ""
            out.append(f"  {r['name']}: {r['count']} hits, {r['per_1000']}/1,000{ref_text}")
            if r["count"]:
                out.append(f"    -> {r['hint']}")
                for ex in r["examples"]:
                    out.append(f"       line {ex['line']}: {ex['text']}")
    against = report.get("against")
    if against:
        out.append("")
        out.append(f"[Against original: {against['path']}]")
        out.append(f"  否定过的说法 (denied claims): {against['checked']} in the original, {len(against['missing'])} missing from this text")
        if against["missing"]:
            out.append(f"    -> {against['hint']}")
            for item in against["missing"]:
                out.append(f"       original line {item['line']}: 「{item['claim']}」 in {item['frame']}")
    out.append("")
    out.append("[Not scanned: tested and rejected as AI markers, do not change]")
    for item in report["rejected_features"]:
        out.append(f"  - {item}")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("file", help='Markdown or plain text file, or "-" for standard input')
    parser.add_argument("--max-examples", type=int, default=3, help="examples per marker (default 3)")
    parser.add_argument("--json", action="store_true", help="print JSON instead of text")
    parser.add_argument("--check", action="store_true", help="exit 1 when any A-level marker still has hits, or any denied claim is missing")
    parser.add_argument("--against", metavar="ORIGINAL", help="the text before your rewrite; report claims its contrast frames denied that the rewrite dropped")
    args = parser.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf-8")
        original = Path(args.against).read_text(encoding="utf-8") if args.against else None
    except (OSError, UnicodeDecodeError) as exc:
        print(f"cannot read input: {exc}", file=sys.stderr)
        return 2
    report = scan(raw, max(args.max_examples, 0))
    if original is not None:
        report["against"] = {"path": args.against, **check_against(original, raw)}
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(render(report, "standard input" if args.file == "-" else args.file))
    if args.check:
        left = [f"{r['name']} {r['count']}" for r in report["markers"] if r["level"] == "A" and r["count"]]
        if original is not None and report["against"]["missing"]:
            left.append(f"否定过的说法丢失 {len(report['against']['missing'])}")
        if left:
            if not args.json:
                print("")
                print("Check failed: A-level hits remain (" + ", ".join(left) + "). Fix each one or state why it stays.")
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
