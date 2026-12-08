"""kz.py の試験。python -m unittest scripts/test_kz.py"""
import copy
import json
import re
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import kz  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = json.loads((ROOT / "assets" / "course.example.json").read_text(encoding="utf-8"))


class Validate(unittest.TestCase):
    def test_example_is_valid(self):
        err, warn = kz.validate(EXAMPLE)
        self.assertEqual(err, [])

    def test_errors(self):
        c = copy.deepcopy(EXAMPLE)
        c["items"][0]["requires"] = ["T3"]  # T1 <- T3 <- T2 <- T1 の循環
        c["items"][1]["cards"][0]["text"] = "穴なし"
        c["items"][0]["cards"][1]["answer"] = 9
        c["items"][2]["lesson"]["blocks"].append({"type": "diagram", "kind": "pie", "text": "x"})
        err, _ = kz.validate(c)
        joined = "\n".join(err)
        for want in ("循環", "cloze", "answer", "不明な図"):
            self.assertIn(want, joined)

    def test_redundant_prerequisite_warns(self):
        c = copy.deepcopy(EXAMPLE)
        c["items"][2]["requires"] = ["T2", "T1"]
        _, warn = kz.validate(c)
        self.assertTrue(any("既に含まれる" in w for w in warn))


class Schedule(unittest.TestCase):
    def test_first_and_growth(self):
        s = kz.next_state(None, 3, 0)
        self.assertAlmostEqual(s["S"], kz.W[2])
        s2 = kz.next_state(s, 3, kz.interval(s["S"]))
        self.assertGreater(s2["S"], s["S"])
        fail = kz.next_state(s2, 1, kz.interval(s2["S"]))
        self.assertLessEqual(fail["S"], s2["S"])

    def test_retrievability_at_interval_is_target(self):
        s = 10.0
        self.assertAlmostEqual(kz.retrievability(s / kz.FACTOR * (0.9 ** (1 / kz.DECAY) - 1), s), 0.9, places=6)

    def test_js_matches_python(self):
        html = (ROOT / "assets" / "template.html").read_text(encoding="utf-8")
        js_w = json.loads(re.search(r"const W = (\[[^\]]+\]);", html).group(1))
        self.assertEqual(js_w, kz.W)
        node = subprocess.run(["node", "--version"], capture_output=True)
        if node.returncode != 0:
            self.skipTest("node が無い")
        start = html.index("// ============ FSRS")
        end = html.index("function apply(")
        code = html[start:end] + """
const day = 864e5; let st = null; const out = [];
let now = Date.parse("2026-01-01T00:00:00Z");
for (const [g, dt] of [[3,0],[3,3],[4,8],[1,20],[2,1.5],[3,5]]) {
  now += dt * day; const n = nextState(st, g, now);
  st = { ...n, last: new Date(now).toISOString() }; out.push([n.S, n.D]);
}
console.log(JSON.stringify(out));"""
        js = json.loads(subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True).stdout)
        st, py = None, []
        for g, dt in [[3, 0], [3, 3], [4, 8], [1, 20], [2, 1.5], [3, 5]]:
            n = kz.next_state(st, g, dt)
            st = n
            py.append([n["S"], n["D"]])
        for a, b in zip(js, py):
            self.assertAlmostEqual(a[0], b[0], places=9)
            self.assertAlmostEqual(a[1], b[1], places=9)


class PageScript(unittest.TestCase):
    def test_page_script_parses(self):
        if subprocess.run(["node", "--version"], capture_output=True).returncode != 0:
            self.skipTest("node が無い")
        html = (ROOT / "assets" / "template.html").read_text(encoding="utf-8")
        js = html[html.rindex("<script>") + 8:html.rindex("</script>")]
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
            f.write(js)
        r = subprocess.run(["node", "--check", f.name], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)


class Plan(unittest.TestCase):
    def test_frontier_and_due(self):
        now = datetime(2026, 1, 10, tzinfo=timezone.utc)
        iso = lambda d: (now + timedelta(days=d)).isoformat()  # noqa: E731
        p = {"course": EXAMPLE["id"], "items": {"T1": {"state": "learned"}},
             "cards": {"T1-1": {"S": 3, "D": 5, "last": iso(-4), "due": iso(-1), "lapses": 2},
                       "T1-2": {"S": 30, "D": 5, "last": iso(-1), "due": iso(20)}},
             "log": [{"item": "T1", "g": 1}, {"item": "T1", "g": 1}]}
        r = kz.plan(EXAMPLE, p, now)
        self.assertEqual(r["frontier"], ["T2"])
        self.assertEqual(r["due_now"], 1)
        self.assertEqual(r["struggling"], ["T1"])


class Outputs(unittest.TestCase):
    def test_build_and_book(self):
        with tempfile.TemporaryDirectory() as d:
            c = Path(d) / "course.json"
            c.write_text(json.dumps(EXAMPLE, ensure_ascii=False), encoding="utf-8")
            self.assertEqual(kz.main(["build", str(c), "-o", f"{d}/index.html"]), 0)
            html = Path(d, "index.html").read_text(encoding="utf-8")
            self.assertNotIn("__COURSE__", html)
            self.assertIn("思い出す練習", html)
            self.assertEqual(kz.main(["book", str(c), "-o", f"{d}/book.md"]), 0)
            book = Path(d, "book.md").read_text(encoding="utf-8")
            self.assertIn("## 練習問題の答え", book)
            self.assertIn("```diagram flow", book)

    def test_script_tag_cannot_break_out(self):
        c = copy.deepcopy(EXAMPLE)
        c["items"][0]["title"] = "</script><b>x"
        html = kz.build(c, None)
        self.assertNotIn("</script><b>x", html)


if __name__ == "__main__":
    unittest.main()
