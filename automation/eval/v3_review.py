"""离线查看 3.0 剩余用量和已经无法达到的门槛。不改原判，不启动模型。"""
import argparse
from collections import Counter
import json
from pathlib import Path

from runner import read_json, require, run_lock
from v3_plan import load
from v3_runner import history, summary


def report(run):
    plan = load(run)
    done, used = history(run, plan)
    attempts = [run / f"attempt-{i:04d}" for i in range(1, used + 1)]
    spent = Counter(read_json(path)["seat"] if path.exists() else "unknown"
                    for path in (d / "job.json" for d in attempts))
    pending = plan["jobs"][len(done):]
    stages = {s: Counter(j["seat"] for j in pending if j["stage"] == s) for s in plan["stages"]}
    faults = used - len(done)
    next_job = pending[0] if pending else None
    results = summary(plan, done)
    issues = results["issues"]
    blocked = results["unreachable"]
    retry = bool(used and not (attempts[-1] / "result.json").exists())
    left = plan["max_calls"] - used - len(pending)
    if blocked or issues or left < 0:
        state = "暂停复核"
    elif retry:
        state = "上次中断或故障，需核实后显式重试"
    elif not pending:
        state = "排程结束，仍需语义复核"
    else:
        state = "待执行"
    return dict(state=state, attempts=used, completed=len(done), faults=faults,
                used_by_seat=spent, remaining_by_stage=stages, extra_attempts_left=max(0, left),
                next_job=next_job["key"] if next_job else None,
                stage_end_total=used + (sum(stages[next_job["stage"]].values()) if next_job else 0),
                issue_count=len(issues), unreachable=blocked,
                revision={key: result["audit"] for key, result in done.items() if result.get("audit")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    try:
        run = args.folder.resolve()
        require((run / "FREEZE.json").is_file(), "缺少冻结清单")
        with run_lock(run):
            data = report(run)
        print(json.dumps(data, ensure_ascii=False, indent=2))
        if data["state"] == "暂停复核":
            raise SystemExit(1)
    except (ValueError, KeyError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
