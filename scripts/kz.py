#!/usr/bin/env python3
"""KYOUZAI の道具。標準ライブラリだけで動く（Python 3.9 以上）。

  kz.py validate course.json [--progress progress.json]   形式と前提関係を検査する
  kz.py next course.json [--progress progress.json]       今日の復習・学べる項目・つまずきを出す
  kz.py build course.json -o index.html [--progress p.json]  学習ページを作る
  kz.py book course.json -o book.md                         教科書の原稿を作る

誤りがあれば終了コード 1。警告だけなら 0（--strict で 1）。
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE.parent / "assets" / "template.html"

LEVELS = {"remember", "understand", "apply", "analyze", "evaluate", "create"}
KINDS = {"concept", "fact", "method", "argument", "debate", "skill", "case"}
EVIDENCE = {"empirical", "theory", "philosophy", "hypothesis"}
BLOCKS = {"text", "diagram", "example", "nonexample", "worked", "compare", "callout", "source"}
DIAGRAMS = {"flow", "tree", "cycle", "steps", "table", "matrix", "venn", "timeline", "bars"}
CARD_TYPES = {"qa", "cloze", "mcq", "discriminate", "explain"}
REL_KINDS = {"causes", "part_of", "example_of", "contrast", "supports", "challenges", "analogy", "related"}
ACCESS = {"read_full", "read_partial", "abstract_only", "secondary", "toc_only"}
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]*$")

# ---------- FSRS（FSRS-5 の公開式・既定の重み。学習ページと同じ式） ----------
W = [0.40255, 1.18385, 3.173, 15.69105, 7.1949, 0.5345, 1.4604, 0.0046, 1.54575, 0.1192, 1.01925, 1.9395, 0.11, 0.29605, 2.2698, 0.2315, 2.9898, 0.51655, 0.6621]
DECAY, FACTOR, RETAIN = -0.5, 19 / 81, 0.9


def retrievability(t_days: float, s: float) -> float:
    return (1 + FACTOR * t_days / s) ** DECAY


def interval(s: float) -> int:
    return max(1, round(s / FACTOR * (RETAIN ** (1 / DECAY) - 1)))


def _d0(g: int) -> float:
    return min(10.0, max(1.0, W[4] - math.exp(W[5] * (g - 1)) + 1))


def next_state(st: dict | None, g: int, t_days: float) -> dict:
    """学習ページの nextState と同じ計算。t_days は前回からの経過日数。"""
    if not st or not st.get("S"):
        return {"S": max(0.1, W[g - 1]), "D": _d0(g)}
    s, d = st["S"], st["D"]
    r = retrievability(max(0.0, t_days), s)
    nd = d + (-W[6] * (g - 3)) * (10 - d) / 9
    nd = min(10.0, max(1.0, W[7] * _d0(4) + (1 - W[7]) * nd))
    if t_days < 1:
        ns = s * math.exp(W[17] * (g - 3 + W[18]))
    elif g == 1:
        ns = min(s, W[11] * d ** -W[12] * ((s + 1) ** W[13] - 1) * math.exp(W[14] * (1 - r)))
    else:
        ns = s * (1 + math.exp(W[8]) * (11 - d) * s ** -W[9] * (math.exp(W[10] * (1 - r)) - 1) * (W[15] if g == 2 else 1) * (W[16] if g == 4 else 1))
    return {"S": max(0.1, ns), "D": nd}


# ---------- 読み込み ----------
def load(path: str) -> dict:
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        sys.exit(f"読めない: {path}: {e}")


def card_ids(course: dict) -> dict[str, str]:
    """カードID → 項目ID（ID が無いカードは 項目ID-番号）"""
    out = {}
    for it in course.get("items", []):
        for k, c in enumerate(it.get("cards", []) or []):
            out[c.get("id") or f"{it.get('id')}-{k + 1}"] = it.get("id")
    return out


# ---------- 検査 ----------
def validate(course: dict, progress: dict | None = None) -> tuple[list[str], list[str]]:
    err: list[str] = []
    warn: list[str] = []
    E, Wn = err.append, warn.append
    for k in ("id", "title", "version", "items"):
        if k not in course:
            E(f"最上位に {k} が無い")
    if course.get("id") and not ID_RE.match(str(course["id"])):
        E("id は英数字・ハイフン・下線だけにする")
    chapters = {c.get("id") for c in course.get("chapters", [])}
    sources = {s.get("id"): s for s in course.get("sources", [])}
    for s in course.get("sources", []):
        if not s.get("id") or not s.get("citation"):
            E(f"出典に id か citation が無い: {s}")
        if s.get("access") and s["access"] not in ACCESS:
            E(f"出典 {s.get('id')}: access が不明: {s['access']}")
        if not s.get("access"):
            Wn(f"出典 {s.get('id')}: access（実際に読んだ範囲）が無い")
    items = course.get("items", [])
    ids = [i.get("id") for i in items]
    seen = set()
    for i in ids:
        if not i or not ID_RE.match(str(i)):
            E(f"項目ID が不正: {i!r}")
        if i in seen:
            E(f"項目ID が重複: {i}")
        seen.add(i)
    cids: set[str] = set()
    for it in items:
        iid = it.get("id")
        planned = it.get("status") == "planned"
        if it.get("status") not in (None, "ready", "planned"):
            E(f"{iid}: status は ready か planned")
        for k in ("title", "chapter", "objective") + (() if planned else ("lesson", "cards")):
            if not it.get(k):
                E(f"{iid}: {k} が無い")
        if it.get("chapter") and chapters and it["chapter"] not in chapters:
            E(f"{iid}: 章 {it['chapter']} が chapters に無い")
        if it.get("level") and it["level"] not in LEVELS:
            E(f"{iid}: level が不明: {it['level']}")
        if it.get("kind") and it["kind"] not in KINDS:
            E(f"{iid}: kind が不明: {it['kind']}")
        if it.get("evidence") and it["evidence"] not in EVIDENCE:
            E(f"{iid}: evidence が不明: {it['evidence']}")
        if len(str(it.get("title", ""))) > 22:
            Wn(f"{iid}: title が長い（地図で読みにくい）")
        for r in it.get("requires", []) or []:
            if r not in seen:
                E(f"{iid}: 前提 {r} が無い")
            if r == iid:
                E(f"{iid}: 自分自身を前提にしている")
        for s in it.get("sources", []) or []:
            if s not in sources:
                E(f"{iid}: 出典 {s} が sources に無い")
        if planned and not it.get("lesson"):
            continue
        les = it.get("lesson") or {}
        blocks = les.get("blocks") or []
        if not blocks:
            E(f"{iid}: lesson.blocks が空")
        if not les.get("pretest"):
            Wn(f"{iid}: pretest（読む前の予想）が無い")
        if not les.get("explain"):
            Wn(f"{iid}: explain（自己説明の問い）が無い")
        if not any(b.get("type") == "diagram" for b in blocks):
            Wn(f"{iid}: 図解が無い（構造のある内容なら diagram を置く）")
        for b in blocks:
            t = b.get("type")
            if t not in BLOCKS:
                E(f"{iid}: 不明なブロック {t}")
            if t == "diagram":
                if b.get("kind") and b["kind"] not in DIAGRAMS:
                    E(f"{iid}: 不明な図 {b['kind']}")
                if not str(b.get("text", "")).strip():
                    E(f"{iid}: 図の text が空")
                if b.get("kind") == "bars" and not b.get("note"):
                    Wn(f"{iid}: 棒グラフに note（数値の出どころ）が無い")
            if t == "worked" and not b.get("steps"):
                E(f"{iid}: worked に steps が無い")
            if t == "source":
                for s in b.get("ids", []):
                    if s not in sources:
                        E(f"{iid}: source ブロックの出典 {s} が無い")
            if t == "compare":
                n = len(b.get("columns", []))
                for row in b.get("rows", []):
                    if len(row) != n:
                        E(f"{iid}: compare の行の列数が見出しと違う")
        m = les.get("map")
        if m:
            for l in m.get("links", []):
                for end in (l.get("from"), l.get("to")):
                    if end not in seen:
                        E(f"{iid}: map の線の端 {end} が無い")
                if not l.get("label"):
                    E(f"{iid}: map の線にラベルが無い")
        cards = it.get("cards") or []
        if cards and len(cards) < 2:
            Wn(f"{iid}: カードが1枚だけ（2〜6枚が目安）")
        for k, c in enumerate(cards):
            cid = c.get("id") or f"{iid}-{k + 1}"
            if cid in cids:
                E(f"カードID が重複: {cid}")
            cids.add(cid)
            t = c.get("type")
            if t not in CARD_TYPES:
                E(f"{cid}: 不明なカード {t}")
            if t in ("qa", "explain") and not (c.get("q") and c.get("a")):
                E(f"{cid}: q と a が要る")
            if t == "cloze" and "{{" not in str(c.get("text", "")):
                E(f"{cid}: cloze の text に {{…}} が無い")
            if t in ("mcq", "discriminate"):
                ch = c.get("choices") or []
                if len(ch) < 2 or not isinstance(c.get("answer"), int) or not 0 <= c["answer"] < len(ch):
                    E(f"{cid}: choices と answer（0始まり）が合わない")
                if len(set(ch)) != len(ch):
                    E(f"{cid}: 同じ選択肢がある")
    # 循環
    graph = {it.get("id"): [r for r in it.get("requires", []) or [] if r in seen] for it in items}
    color: dict[str, int] = {}

    def dfs(u: str, path: list[str]) -> None:
        color[u] = 1
        for v in graph.get(u, []):
            if color.get(v) == 1:
                E("前提が循環している: " + " → ".join(path[path.index(v):] + [v]) if v in path else f"前提が循環している: {u} → {v}")
            elif not color.get(v):
                dfs(v, path + [v])
        color[u] = 2

    for u in graph:
        if not color.get(u):
            dfs(u, [u])
    # 冗長な前提（A→B→C があるのに A→C）
    if not err:
        anc: dict[str, set[str]] = {}

        def ancestors(u: str) -> set[str]:
            if u not in anc:
                anc[u] = set()
                for v in graph[u]:
                    anc[u] |= {v} | ancestors(v)
            return anc[u]

        for u, reqs in graph.items():
            for r in reqs:
                if any(r in ancestors(o) for o in reqs if o != r):
                    Wn(f"{u}: 前提 {r} は他の前提を通して既に含まれる（地図が込むので外してよい）")
    for r in course.get("relations", []) or []:
        if r.get("from") not in seen or r.get("to") not in seen:
            E(f"relations の端が無い: {r}")
        if r.get("kind") and r["kind"] not in REL_KINDS:
            E(f"relations の kind が不明: {r['kind']}")
    if progress is not None:
        if progress.get("course") != course.get("id"):
            E(f"progress の講座 {progress.get('course')} が course の id と違う")
        for cid in (progress.get("cards") or {}):
            if cid not in cids:
                Wn(f"progress に、講座に無いカード {cid} がある（IDを変えた？）")
        for iid in (progress.get("items") or {}):
            if iid not in seen:
                Wn(f"progress に、講座に無い項目 {iid} がある")
    return err, warn


# ---------- 次の手 ----------
def parse_time(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def plan(course: dict, progress: dict | None, now: datetime | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    progress = progress or {}
    st_items = progress.get("items") or {}
    st_cards = progress.get("cards") or {}
    state = lambda i: (st_items.get(i) or {}).get("state", "new")  # noqa: E731
    items = course.get("items", [])
    owner = card_ids(course)
    due, retr = [], {}
    for cid, c in st_cards.items():
        if cid not in owner or state(owner[cid]) != "learned":
            continue
        if parse_time(c["due"]) <= now:
            due.append(cid)
        t = (now - parse_time(c["last"])).total_seconds() / 86400
        retr[cid] = retrievability(max(0, t), c["S"])
    frontier = [it["id"] for it in items if state(it["id"]) != "learned" and all(state(r) == "learned" for r in it.get("requires", []) or [])]
    to_write = [i for i in frontier if next(x for x in items if x["id"] == i).get("status") == "planned"]
    lapses = {}
    for cid, c in st_cards.items():
        if cid in owner and c.get("lapses"):
            lapses[owner[cid]] = lapses.get(owner[cid], 0) + c["lapses"]
    item_r = {}
    for cid, r in retr.items():
        item_r.setdefault(owner[cid], []).append(r)
    weak = sorted(((i, sum(v) / len(v)) for i, v in item_r.items()), key=lambda x: x[1])[:5]
    log = progress.get("log") or []
    fails = {}
    for l in log:
        if l.get("g") == 1:
            fails[l.get("item")] = fails.get(l.get("item"), 0) + 1
    struggling = sorted(set(lapses) | {i for i, n in fails.items() if n >= 2}, key=lambda i: -(lapses.get(i, 0) + fails.get(i, 0)))
    # つまずいた項目の前提で、保持の見込みが低いもの（KST：前提の不足を疑う）
    by_id = {it["id"]: it for it in items}
    suspects = sorted({r for i in struggling for r in by_id.get(i, {}).get("requires", []) or [] if dict(weak).get(r, 1) < 0.8 or r in struggling})
    return {
        "learned": sum(state(it["id"]) == "learned" for it in items),
        "total": len(items),
        "due_now": len(due),
        "frontier": frontier,
        "to_write": to_write,
        "in_progress": [i for i in st_items if state(i) == "learning"],
        "struggling": struggling,
        "check_prerequisites": suspects,
        "weakest": [{"item": i, "mean_R": round(r, 2)} for i, r in weak],
        "answers_total": len(log),
    }


# ---------- 学習ページ ----------
def build(course: dict, progress: dict | None) -> str:
    html = TEMPLATE.read_text(encoding="utf-8")
    safe = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")  # noqa: E731
    title = course.get("title", "講座").replace("&", "&amp;").replace("<", "&lt;")
    search = f"「{course.get('title', '')}」を学ぶための対話型の学習ページ。知識の地図、図解入りの授業、確認テスト、間隔反復の復習、進み具合を一つにまとめた独学用の教材。".replace('"', "&quot;").replace("<", "&lt;")
    return html.replace("__TITLE__", title, 1).replace("__SEARCH__", search, 1).replace("__COURSE__", safe(course), 1).replace("__PROGRESS__", safe(progress) if progress else "null", 1)


# ---------- 教科書 ----------
def book(course: dict) -> str:
    out = [f"# {course['title']}", ""]
    if course.get("goal"):
        out += [f"**この本の目標**：{course['goal']}", ""]
    if course.get("audience"):
        out += [f"**想定する読者**：{course['audience']}", ""]
    src = {s["id"]: s for s in course.get("sources", [])}
    by_ch: dict[str, list[dict]] = {}
    for it in course["items"]:
        by_ch.setdefault(it.get("chapter"), []).append(it)
    ev = {"empirical": "実証", "theory": "理論", "philosophy": "哲学", "hypothesis": "仮説"}
    tone = {"key": "要点", "warn": "よくある誤解", "note": "補足", "debate": "論争"}
    answers: list[str] = []
    out += ["## 全体の地図", "", "```diagram flow", *[f"{r} -> {it['id']} {it['title']}" for it in course["items"] for r in it.get("requires", []) or []], "```", ""]
    for n, ch in enumerate(course.get("chapters", []) or [{"id": None, "title": ""}], 1):
        out += [f"## 第{n}章 {ch.get('title', '')}", ""]
        if ch.get("summary"):
            out += [ch["summary"], ""]
        for it in by_ch.get(ch.get("id"), []):
            if it.get("status") == "planned":
                out += [f"### {it['id']} {it['title']}", "", f"*到達目標：{it['objective']}*（授業は未執筆）", ""]
                continue
            les = it.get("lesson", {})
            out += [f"### {it['id']} {it['title']}", "", f"*到達目標：{it['objective']}*" + (f"（{ev.get(it.get('evidence'), '')}）" if it.get("evidence") else ""), ""]
            if it.get("requires"):
                out += ["前提：" + "、".join(it["requires"]), ""]
            if les.get("pretest"):
                out += ["**読む前に考える**", ""] + [f"- {q['q']}" for q in les["pretest"]] + [""]
            if les.get("hook"):
                out += [les["hook"], ""]
            for b in les.get("blocks", []):
                t = b.get("type")
                if t == "text":
                    out += [b["md"], ""]
                elif t == "diagram":
                    out += [f"**図：{b.get('title', '')}**", "", f"```diagram {b.get('kind', '')}", b["text"], "```", ""] + ([f"*{b['note']}*", ""] if b.get("note") else [])
                elif t in ("example", "nonexample"):
                    out += [f"> **{'例' if t == 'example' else '当てはまらない例'}：{b.get('title', '')}**", ">", *[f"> {l}" for l in b["md"].split("\n")], ""]
                elif t == "callout":
                    out += [f"> **{tone.get(b.get('tone', 'note'))}**", ">", *[f"> {l}" for l in b["md"].split("\n")], ""]
                elif t == "worked":
                    out += [f"**手本：{b.get('title', '')}**", "", b.get("problem", ""), ""] + [f"{k}. {s}" for k, s in enumerate(b["steps"], 1)] + ([""] + [f"答え：{b['answer']}"] if b.get("answer") else []) + [""]
                elif t == "compare":
                    cols = b.get("columns", [])
                    out += [f"**{b.get('title', '比較')}**", "", "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)] + ["| " + " | ".join(r) + " |" for r in b.get("rows", [])] + [""]
                elif t == "source":
                    out += ["*出典：" + "；".join(src[s]["citation"] for s in b.get("ids", []) if s in src) + "*" + (f" {b['md']}" if b.get("md") else ""), ""]
            if les.get("summary"):
                out += ["**まとめ**", "", les["summary"], ""]
            qs = [*les.get("explain", [])]
            cards = it.get("cards", [])
            if qs or cards:
                out += ["**練習問題**", ""]
                k = 0
                for q in qs:
                    k += 1
                    out.append(f"{k}. {q}")
                for c in cards:
                    k += 1
                    if c["type"] in ("mcq", "discriminate"):
                        out.append(f"{k}. {c['q']}　" + "　".join(f"({chr(97 + i)}) {x}" for i, x in enumerate(c["choices"])))
                        answers.append(f"- {it['id']} 問{k}：({chr(97 + c['answer'])}) {c['choices'][c['answer']]}" + (f"。{c['explain']}" if c.get("explain") else ""))
                    elif c["type"] == "cloze":
                        out.append(f"{k}. " + re.sub(r"\{\{(.+?)\}\}", "＿＿＿＿", c["text"]))
                        answers.append(f"- {it['id']} 問{k}：" + "、".join(re.findall(r"\{\{(.+?)\}\}", c["text"])))
                    else:
                        out.append(f"{k}. {c['q']}")
                        answers.append(f"- {it['id']} 問{k}：{c['a']}")
                out.append("")
    if answers:
        out += ["## 練習問題の答え", "", *answers, ""]
    if src:
        out += ["## 文献", ""] + [f"- {s['citation']}" + (f" {s['url']}" if s.get("url") else "") + f"（{s.get('access', '')}）" for s in course.get("sources", [])] + [""]
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("validate", "next", "build", "book"):
        p = sub.add_parser(name)
        p.add_argument("course")
        if name in ("validate", "next", "build"):
            p.add_argument("--progress")
        if name in ("build", "book"):
            p.add_argument("-o", "--out", required=True)
        if name == "validate":
            p.add_argument("--strict", action="store_true")
    a = ap.parse_args(argv)
    course = load(a.course)
    progress = load(a.progress) if getattr(a, "progress", None) else None
    if a.cmd == "validate":
        err, warn = validate(course, progress)
        for w in warn:
            print("警告:", w)
        for e in err:
            print("誤り:", e)
        print(f"誤り {len(err)} 件、警告 {len(warn)} 件")
        return 1 if err or (a.strict and warn) else 0
    err, _ = validate(course, progress)
    if err:
        print("先に validate の誤りを直す:\n" + "\n".join(err[:20]))
        return 1
    if a.cmd == "next":
        print(json.dumps(plan(course, progress), ensure_ascii=False, indent=1))
    elif a.cmd == "build":
        Path(a.out).write_text(build(course, progress), encoding="utf-8")
        print(f"書いた: {a.out}")
    elif a.cmd == "book":
        Path(a.out).write_text(book(course), encoding="utf-8")
        print(f"書いた: {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
