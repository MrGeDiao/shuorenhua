"""仅用构造数据核对提前止损和中断计费。"""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from runner import save_new
import v3_review as review
from v3_checks import limits


def score(quality, **changes):
    return dict({"fidelity": "pass", "task": "pass", "quality": quality}, **changes)


def sample(group, n, *, win=True, normal=False, positive=False, quality="same", **changes):
    ids = [f"{group}-{i:02}" for i in range(n)]
    plan = dict(cases={cid: dict(normal=normal, positive=positive) for cid in ids}, jobs=[])
    done = {}
    for cid in ids:
        plan["jobs"].append(dict(key=cid, cid=cid, line="codex", mode="judge"))
        done[cid] = dict(score=score(quality, **changes), win=win)
    return plan, done


class ReviewTests(unittest.TestCase):
    def test_thresholds(self):
        for group, allowed, options in [
            ("SKEL", 2, {}), ("SKEL", 3, dict(win=False, quality="better")),
            ("SKEL", 0, dict(quality="worse")), ("HUM", 1, dict(quality="worse", task="fail")),
            ("VOICE", 0, dict(normal=True, quality="worse")), ("VOICE", 1, {}),
            ("B", 5, dict(normal=True, quality="worse")), ("B", 2, dict(positive=True)),
            ("B", 0, dict(positive=True, quality="worse")),
        ]:
            with self.subTest(group=group, options=options):
                self.assertFalse(limits(*sample(group, allowed, **options), "codex"))
                data = sample(group, allowed + 1, **options)
                self.assertTrue(limits(*data, "codex"))
                self.assertFalse(limits(*data, "opus"))

    def test_batch_and_unscored(self):
        plan, done = sample("B", 6, normal=True, quality="worse")
        rows = [dict(id=key, **result["score"]) for key, result in done.items()]
        plan["jobs"] = [dict(key="a", mode="batch-judge", line="opus")]
        self.assertFalse(limits(plan, {}, "opus"))
        self.assertTrue(limits(plan, {"a": dict(rows=rows)}, "opus"))

    def test_interruption(self):
        job = dict(key="first", seat="carbon", stage="pilot", line="codex", mode="calibrate")
        plan = dict(jobs=[job], stages=["pilot"], max_calls=3)
        with tempfile.TemporaryDirectory() as tmp, patch.object(review, "load", return_value=plan):
            folder = Path(tmp) / "attempt-0001"
            folder.mkdir()
            save_new(folder / "job.json", job)
            status = review.report(Path(tmp))
            self.assertEqual(status["used_by_seat"], {"carbon": 1})
            self.assertEqual(status["extra_attempts_left"], 1)
            self.assertEqual(status["stage_end_total"], 2)
            self.assertEqual(status["completed"], 0)
            self.assertIn("显式重试", status["state"])
