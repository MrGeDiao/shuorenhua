"""离线构造会话与文件，只用临时目录，不读登录记录或调用模型。"""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from runner import digest, encoded, read_json, run_lock, save_new
from v3_checks import check, revision
from v3_plan import MODELS, ROOT
import v3_runner as runner
from v3_session import validate


SOURCE = "同步间隔 10 分钟。已已发布。沉淀心智。再再看看。\r\n"
REPORT = """判断：黑话较多
不动：同步间隔

## 改动清单

### 需你拍板（猜的，共 1 处）

1. 【猜的】
原文：沉淀心智
改为：让人记住
理由：取记住的意思
### 已稳妥处理（等义 / 删除 / 校对，共 2 处）
2. 【校对】
原文：已已
改为：已
理由：重字
3. 【校对】
原文：再再
改为：再
理由：重字"""


def jsonl(*events):
    return "\n".join(json.dumps(e) for e in events).encode()


class RevisionTests(unittest.TestCase):
    def test_selection(self):
        self.assertEqual(revision(SOURCE, REPORT, take=[1, 3])[0],
                         "同步间隔 10 分钟。已已发布。让人记住。再看看。\r\n")
        self.assertEqual(revision(SOURCE, REPORT, take=[])[0], SOURCE)
        self.assertEqual(revision(SOURCE, REPORT, take="safe")[0],
                         "同步间隔 10 分钟。已发布。沉淀心智。再看看。\r\n")
        for choice in ([0], [4], [2, 2], [True]):
            with self.assertRaises(ValueError):
                revision(SOURCE, REPORT, take=choice)

    def test_inconsistent_declarations(self):
        for invalid in (REPORT.replace("黑话较多", "黑话不多，主要校对"),
                        REPORT.replace("同步间隔", "沉淀心智"), REPORT.replace("同步间隔", "已已")):
            with self.assertRaises(ValueError):
                revision(SOURCE, invalid)
        with self.assertRaises(ValueError):
            revision(SOURCE, REPORT, safe_only=True)

    def test_news_and_read_only(self):
        empty = "判断：黑话不多，主要校对\n不动：无\n\n## 改动清单\n没有改动"
        check(dict(id="REV-03", file=SOURCE), empty, SOURCE)
        check(dict(id="REV-08", file=SOURCE), REPORT, SOURCE)
        with self.assertRaises(ValueError):
            check(dict(id="REV-08", file=SOURCE), REPORT, SOURCE.replace("已已", "已"))

    def test_absence_of_profile(self):
        with self.assertRaises(ValueError):
            check(dict(id="ZERO-01"), "请提供 .shuorenhua.md", None)


class SessionTests(unittest.TestCase):
    def test_codex(self):
        raw = jsonl(dict(type="thread.started", thread_id="s"),
                    dict(type="item.completed", item=dict(type="agent_message", text="答")),
                    dict(type="turn.completed"))
        transcript = jsonl(dict(type="session_meta", payload=dict(id="s", model_provider="openai")),
                           dict(type="turn_context", payload=dict(model=MODELS["codex"], effort="high")),
                           dict(type="response_item", payload=dict(type="message", role="user", content=[dict(text="问")])),
                           dict(type="response_item", payload=dict(type="message", role="assistant", content=[dict(text="答")])))
        self.assertEqual(validate("codex", raw, transcript, "问", judge=True)["answer"], "答")
        for data in (transcript.replace(b"high", b"low"), transcript.replace(b"gpt-6.2-sol", b"other"),
                     transcript.replace(b"openai", b"other"), transcript.replace(b'"s"', b'"x"')):
            with self.assertRaises(ValueError):
                validate("codex", raw, data, "问", judge=True)

    def test_antigravity(self):
        raw = encoded(dict(status="SUCCESS", response="答", conversation_id="s"))
        step = dict(type="PLANNER_RESPONSE", content="答", status="DONE", model=MODELS["opus"])
        user = dict(type="USER_INPUT", content="<USER_REQUEST>\n问\n</USER_REQUEST>")
        trace = jsonl(user, step)
        validate("opus", raw, trace, "问", judge=True, resume="s")
        for bad in (jsonl(user, dict(step, model="wrong"), step), jsonl(user, dict(step, model=None)),
                    jsonl(user, dict(step, content="别的")), jsonl(user, dict(step, tool_calls=[{"name": "read_file"}]))):
            with self.assertRaises(ValueError):
                validate("opus", raw, bad, "问", judge=True)
        with self.assertRaises(ValueError):
            validate("opus", raw, trace, "问", judge=True, resume="other")
        with self.assertRaises(ValueError):
            validate("opus", raw, trace, "其他请求", judge=True)


class RunnerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.run_dir = Path(tmp.name)
        self.job = dict(key="codex-A", seat="codex", line="codex", stage="pilot", cid="A", mode="rewrite")
        self.plan = dict(hashes={}, jobs=[self.job, dict(self.job, key="opus-A", seat="opus", line="opus"),
                                         dict(self.job, key="codex-B", stage="long", cid="B")],
                         cases={"A": dict(id="A", request="改写", source="原稿"), "B": dict(id="B", request="改写")},
                         template="{request}\n{source}", max_calls=5, retries=2, budget={"pilot": 2, "long": 1})
        save_new(self.run_dir / "FREEZE.json", self.plan)
        save_new(self.run_dir / "FREEZE.sha256", digest(encoded(self.plan)).encode())
        self.mock = patch("v3_runner.invoke", return_value=dict(answer="原稿", session="example"))
        self.invoke = self.mock.start()
        self.addCleanup(self.mock.stop)
        checks = patch("v3_runner.preflight")
        self.preflight = checks.start()
        self.addCleanup(checks.stop)

    def test_preflight_before_charge(self):
        self.preflight.side_effect = ValueError("会话目录不可写")
        with self.assertRaisesRegex(ValueError, "会话目录不可写"):
            runner.execute(self.run_dir, "pilot", 2)
        self.invoke.assert_not_called()
        self.assertEqual(runner.status(self.run_dir)["calls_used"], 0)

    def test_opus_cap_includes_faults(self):
        runner.execute(self.run_dir, "pilot", 4, limit=4, opus_cap=0)
        self.assertEqual(self.invoke.call_count, 1)
        self.invoke.side_effect = OSError("中断")
        with self.assertRaises(OSError):
            runner.execute(self.run_dir, "pilot", 4, opus_cap=1)
        runner.execute(self.run_dir, "pilot", 4, retry=True, opus_cap=1)
        self.assertEqual(self.invoke.call_count, 2)
        self.assertEqual(runner.status(self.run_dir)["next_job"], "opus-A")

    def test_limits_and_stages(self):
        runner.execute(self.run_dir, "pilot", 1, limit=10)
        runner.execute(self.run_dir, "pilot", 1, limit=10)
        self.assertEqual(self.invoke.call_count, 1)
        runner.execute(self.run_dir, "pilot", 3, limit=10)
        self.assertEqual(self.invoke.call_count, 2)
        self.assertEqual(runner.status(self.run_dir)["next_stage"], "long")
        with self.assertRaises(ValueError):
            runner.execute(self.run_dir, "long", 6)
        with run_lock(self.run_dir), self.assertRaises(ValueError):
            runner.execute(self.run_dir, "long", 3)
        self.assertEqual(self.invoke.call_count, 2)

    def test_failure_cost_and_retry(self):
        self.invoke.side_effect = OSError("429")
        with self.assertRaises(OSError):
            runner.execute(self.run_dir, "pilot", 2)
        self.invoke.side_effect = None
        with self.assertRaises(ValueError):
            runner.execute(self.run_dir, "pilot", 2)
        runner.execute(self.run_dir, "pilot", 2, limit=10, retry=True)
        status = runner.status(self.run_dir)
        self.assertEqual((status["calls_used"], status["completed"], status["faults"]), (2, 1, 1))
        self.assertEqual(self.invoke.call_count, 2)

    def test_interruption_and_integrity(self):
        (self.run_dir / "attempt-0001").mkdir()
        with self.assertRaises(ValueError):
            runner.execute(self.run_dir, "pilot", 3)
        runner.execute(self.run_dir, "pilot", 3, retry=True)
        (self.run_dir / "attempt-0002/result.json").write_text("{}")
        with self.assertRaises(ValueError):
            runner.execute(self.run_dir, "pilot", 3)
        self.assertEqual(self.invoke.call_count, 1)

    def test_manifest_change(self):
        (self.run_dir / "FREEZE.json").write_text("{}")
        with self.assertRaises(ValueError):
            runner.execute(self.run_dir, "pilot", 3)
        self.invoke.assert_not_called()

    def test_quality_stop(self):
        self.invoke.return_value = dict(answer="请先提供 .shuorenhua.md")
        for retry in (False, True):
            with self.assertRaises(ValueError):
                runner.execute(self.run_dir, "pilot", 3, limit=3, retry=retry)
        self.assertEqual(self.invoke.call_count, 1)

    def test_blind_preference_and_better_are_independent(self):
        x = dict(id="X", fidelity="pass", task="pass", quality="same", evidence="原样")
        y = dict(x, id="Y", quality="worse")
        job = dict(candidate="X", pair=True)
        score = runner.grade(job, json.dumps(dict(preference="X", cases=[x, y])))
        self.assertTrue(score["win"])
        self.assertEqual(score["score"]["quality"], "same")
        x["fidelity"] = "fail"
        with self.assertRaises(ValueError):
            runner.grade(job, json.dumps(dict(preference="X", cases=[x, y])))

    def test_batch_evidence_and_no_expected_labels(self):
        cases = read_json(ROOT / "evals/v2.5/suite.json")["cases"][:2]
        plan = dict(template="读取入口\n{request}\n{source}", criteria="判据", cases={c["id"]: c for c in cases})
        job = dict(mode="batch", key="codex-batch", ids=[c["id"] for c in cases])
        prompt = runner.question(plan, job, {})
        self.assertNotIn("legacy_id", prompt)
        self.assertNotIn('"normal"', prompt)
        rows = [dict(id=c["id"], text="交付" + c["id"]) for c in cases]
        judge = dict(job, mode="batch-judge", key="judge-codex-batch")
        prompt = runner.question(plan, judge, {"codex-batch": dict(rows=rows)})
        self.assertIn("交付B-02", prompt)
        self.assertNotIn("legacy_id", prompt)
