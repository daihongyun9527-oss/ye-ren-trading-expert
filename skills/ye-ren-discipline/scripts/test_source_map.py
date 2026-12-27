#!/usr/bin/env python3
"""Reverse-control tests for build_source_map.py citation guard (real subprocess)."""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "build_source_map.py"
T_REL = "corpus/source/野人蒸馏全部资料-整理版/02_逐字稿/逐字稿-1342份"


class TestSourceMapGuard(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        tdir = self.root / T_REL
        tdir.mkdir(parents=True)
        # Fixture contains ONLY IDs 885 and 52 (whitelist)
        (tdir / "885-transcript-whisper.md").write_text("# 885 fixture", encoding="utf-8")
        (tdir / "52-transcript-whisper.md").write_text("# 52 fixture", encoding="utf-8")
        (self.root / "references").mkdir()
        # Include dates like 2025-10-03「...」 to test that 03/10 are NOT mistaken for IDs/anchors
        (self.root / "references/01-seven-pillars-50-rules.md").write_text(
            "## 一、测试支柱\n1. **测试规则** 885「真实存在的引文锚点」（999，2025-10-03「日期后的标题不是编号」）\n",
            encoding="utf-8",
        )
        self.env = dict(os.environ, YE_REN_SKILL_ROOT=str(self.root))

    def tearDown(self):
        self.tmp.cleanup()

    def run_guard(self, check_only: bool = False) -> subprocess.CompletedProcess:
        cmd = [sys.executable, str(SCRIPT)]
        if check_only:
            cmd.append("--check-only")
        return subprocess.run(cmd, env=self.env, capture_output=True, text=True)

    def test_green_on_valid_whitelist_and_date_not_id(self):
        proc = self.run_guard()
        self.assertEqual(proc.returncode, 0, msg=f"stdout={proc.stdout}\nstderr={proc.stderr}")
        # Date digits 10 and 03 must not be treated as IDs
        self.assertIn("未定位 0 处", proc.stdout)
        out_md = self.root / "references/12-source-map.md"
        self.assertTrue(out_md.exists())
        text = out_md.read_text(encoding="utf-8")
        self.assertIn("885", text)

    def test_red_on_fake_anchor_and_does_not_overwrite_previous_map(self):
        first = self.run_guard()
        self.assertEqual(first.returncode, 0)
        out_md = self.root / "references/12-source-map.md"
        before = out_md.read_text(encoding="utf-8")

        f1 = self.root / "references/01-seven-pillars-50-rules.md"
        f1.write_text(f1.read_text(encoding="utf-8") + "\n2. **假规则** 999「本地根本没有这条逐字稿」\n", encoding="utf-8")
        red = self.run_guard()
        self.assertNotEqual(red.returncode, 0, "Guard must fail on non-existent anchor 999!")
        self.assertIn("999", red.stdout)
        # Must NOT overwrite a previously valid map with corrupt data
        self.assertEqual(out_md.read_text(encoding="utf-8"), before)

    def test_red_when_local_transcript_file_removed(self):
        self.assertEqual(self.run_guard().returncode, 0)
        (self.root / T_REL / "885-transcript-whisper.md").unlink()
        red = self.run_guard()
        self.assertNotEqual(red.returncode, 0, "Deleting the source transcript must turn guard red!")
        self.assertIn("885", red.stdout)

    def test_extract_citations_ignores_units_dates_times_ranges_and_ordinals(self):
        sys.path.insert(0, str(SCRIPT.parent))
        import build_source_map as bm
        valid = {"3", "8", "10", "11", "15", "20", "23", "25", "28", "32", "35", "38", "60",
                 "729", "732", "986", "1204", "1205", "1146", "640", "780", "998", "1103", "649",
                 "755", "28", "754", "655"}
        # Real patterns from lines that previously produced false positives
        l1 = "3. **只做每个题材的核心，龙二龙三龙四都是稀碎。** 729 只做每个题材的核心；732 只剩核心、龙二龙三龙四都是稀碎"
        # Simulate caller passing body after bold title for rule 3
        body1 = l1.split("**", 2)[2]
        ids1 = bm.extract_cited_ids(body1, valid)
        self.assertIn("729", ids1)
        self.assertIn("732", ids1)
        self.assertNotIn("3", ids1, "List number or 龙三 must not map to video 3")

        body8 = " **止盈止损的系统讲法（986，2025-10-03「止盈止损应该怎么做」）**：止损设在成本价上方一分（10 块买入设 10.01）"
        # Strip leading bold properly using regex
        import re
        b8 = re.sub(r"^.*?(\*\*)", "", body8, count=1)  # after closing bold
        # Use clean non-title segment as caller does:
        b8 = "**止盈止损的系统讲法（986，2025-10-03「止盈止损应该怎么做」）**：986 举例 10 块、10.01 元、15–20 换手，断点 8，第 5 节"
        ids8 = bm.extract_cited_ids(b8, valid)
        self.assertIn("986", ids8)
        self.assertNotIn("10", ids8)
        self.assertNotIn("15", ids8)
        self.assertNotIn("20", ids8)

        b7 = "**2025-07-03 全部清掉** 1204（2025-07-03 11:38）原话「全部都清掉了」，23:25 的 1205 原话「退潮」；与 649 对比，见断点 8"
        ids7 = bm.extract_cited_ids(b7, valid)
        for expected in ("1204", "1205", "649"):
            self.assertIn(expected, ids7)
        for junk in ("11", "38", "23", "25"):
            self.assertNotIn(junk, ids7, f"Time fragment {junk} must not be treated as video ID")

    def test_real_50_rules_citation_precision_integration(self):
        sys.path.insert(0, str(SCRIPT.parent))
        import build_source_map as bm
        root = Path("/Users/dai/.workbuddy-ai/skills/ye-ren-discipline")
        idx, _ = bm.collect_transcript_index(root)
        valid = set(idx.keys())
        txt = (root / "references/01-seven-pillars-50-rules.md").read_text(encoding="utf-8")
        import re
        rows = []
        cur_pillar = ""
        for line in txt.splitlines():
            s = line.strip()
            pm = bm.PILLAR_HEADING_RE.match(s)
            if pm:
                cur_pillar = pm.group(2)
                continue
            r = bm.RULE_RE.match(s)
            if r and cur_pillar and "50" not in cur_pillar:
                rows.append((int(r.group(1)), s, bm.extract_cited_ids(s, valid)))
        # Should be 50 numbered rules across 7 pillars
        self.assertEqual(len(rows), 50, f"Expected 50 rules, got {len(rows)}")
        # Every rule in the file cites at least one video ID
        for num, line, ids in rows:
            self.assertTrue(len(ids) >= 1, f"Rule with 0 extracted IDs: {line[:50]}")

        def find_ids(title_kw: str) -> list[str]:
            return next(ids for _, l, ids in rows if title_kw in l)

        self.assertIn("993", find_ids("被埋次日的预期管理"))
        self.assertIn("943", find_ids("冰点的系统定义"))
        b_stop = find_ids("止盈止损的系统讲法")
        self.assertIn("986", b_stop)
        self.assertIn("extra-7684622312137985856", b_stop)
        self.assertNotIn("10", b_stop)
        self.assertNotIn("5", b_stop)
        self.assertEqual(find_ids("只做每个题材的核心"), ["729", "732"])
        s7 = find_ids("吸筹与对倒的机制")
        self.assertIn("998", s7)
        self.assertIn("1103", s7)
        self.assertNotIn("15", s7)
        self.assertNotIn("20", s7)
        self.assertNotIn("60", s7)
        exit7 = find_ids("全部清掉（1204）")
        for x in ("1204", "1205", "649"):
            self.assertIn(x, exit7)
        for x in ("11", "38", "23", "25"):
            self.assertNotIn(x, exit7)
        s71 = find_ids("交易系统三步骤")
        self.assertIn("720", s71)
        self.assertNotIn("30", s71)
        self.assertNotIn("20", s71)
        s77 = find_ids("交易唯有自渡")
        for x in ("1177", "1232", "new-5", "new-23"):
            self.assertIn(x, s77)


if __name__ == "__main__":
    unittest.main()
