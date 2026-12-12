import unittest
from revision_audit import replay

HEADER = "判断：黑话不多，主要校对\n不动：间隔\n\n## 改动清单\n\n"
SOURCE = "间隔不变。已已完成。沉淀心智。"
REPORT = HEADER + """### 需你拍板（猜的，共 1 处）

1. 【猜的】
原文：沉淀心智
改为：让人记住
理由：取记住的意思

### 已稳妥处理（等义 / 删除 / 校对，共 1 处）

2. 【校对】
原文：已已
改为：已
理由：重字"""


class RevisionAuditTests(unittest.TestCase):
    def test_both_versions_preserve_original_bytes(self):
        r = replay(SOURCE + "\r\n", REPORT, protected=["间隔"])
        self.assertEqual(r.full.encode(), "间隔不变。已完成。让人记住。\r\n".encode())
        self.assertEqual(r.safe.encode(), "间隔不变。已完成。沉淀心智。\r\n".encode())

    def test_pasted_body(self):
        draft = REPORT + "\n\n## 修订稿\n\n间隔不变。已完成。让人记住。\n\n回复“只留稳妥的”可定稿。"
        replay(SOURCE, draft, pasted=True)
        with self.assertRaises(ValueError):
            replay(SOURCE, draft.replace("间隔不变", "间隔变了"), pasted=True)

    def test_no_silent_skip(self):
        for bad in (REPORT.replace("2.", "1."), REPORT.replace("理由：重字", ""),
                    REPORT.replace("已已", "已完工"), REPORT.replace("共 1", "共 2"),
                    REPORT.replace("已已", "心智"), REPORT.replace("已已", "已"),
                    REPORT.replace("【猜的】", "【等义】"), HEADER):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                replay(SOURCE, bad)
        with self.assertRaises(ValueError):
            replay(SOURCE, REPORT, protected=["沉淀"])
        with self.assertRaises(ValueError):
            replay(SOURCE + "已已", REPORT)

    def test_deletion(self):
        report = REPORT.replace("【校对】", "【删除】").replace("改为：已", "改为：（删除）")
        self.assertEqual(replay(SOURCE, report).safe, "间隔不变。完成。沉淀心智。")

    def test_news_limit(self):
        self.assertEqual(replay(SOURCE, HEADER + "没有改动", news=True).full, SOURCE)
        for n in (12, 13):
            src = "".join(f"[{i}]" for i in range(n))
            report = HEADER + "### 需你拍板（猜的，共 0 处）\n无\n"
            report += f"### 已稳妥处理（等义 / 删除 / 校对，共 {n} 处）\n"
            report += "".join(f"{i+1}. 【校对】\n原文：[{i}]\n改为：{i}\n理由：修正\n" for i in range(n))
            if n == 12:
                self.assertEqual(replay(src, report, news=True).count, 12)
            else:
                with self.assertRaises(ValueError):
                    replay(src, report, news=True)

    def test_disk_snapshots(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from revision_audit import check_files

        with TemporaryDirectory() as d:
            source, reply, disk, safe = [Path(d, x) for x in ("src", "reply", "disk", "safe")]
            source.write_bytes((SOURCE + "\r\n").encode())
            reply.write_text(REPORT, encoding="utf-8")
            disk.write_bytes(source.read_bytes())
            with self.assertRaises(ValueError):
                check_files(source, reply, disk=disk)
            disk.write_bytes("间隔不变。已完成。让人记住。\r\n".encode())
            safe.write_bytes("间隔不变。已完成。沉淀心智。\n".encode())
            with self.assertRaises(ValueError):
                check_files(source, reply, disk=disk, safe_disk=safe)
            safe.write_bytes("间隔不变。已完成。沉淀心智。\r\n".encode())
            check_files(source, reply, disk=disk, safe_disk=safe)
