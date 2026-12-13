"""冻结 3.0 候选、历史对照、请求和判据，只读本地证据。"""
from pathlib import Path
import random

from runner import digest, read_json, require, save_new
from v3_session import MODELS, transcript_path, validate

ROOT = Path(__file__).resolve().parents[2]
CURRENT = ROOT / "tasks/current"
SEATS = {"codex": "carbon", "opus": "codex"}
PILOT = ["SKEL-01", "SKEL-05", "HUM-04", "HUM-05", "B-76", "B-86", "REV-03"]
CORE = ["B-33", "B-89", "B-104", "B-121", "B-02", "B-70", "B-82", "B-95", "B-100", "B-123"]
SEED = 20261212
RETRY_CAP = 2
STAGES = ("pilot", "long", "core", "special", "main")
SOURCES = ["runtime-files.json", ".shuorenhua.md", "evals/v2.5/suite.json", "evals/v2.5/simple-prompt.md",
           "evals/v3.0/criteria.md", "evals/v3.0/special.json", "evals/v3.0/gates.md"]
SOURCES += ["automation/eval/" + name + ".py" for name in
            ("runner", "protocol", "revision_audit", "v3_session", "v3_checks", "v3_plan", "v3_runner")]


def baseline(folder, case, seat, template):
    name = case["id"] + ".A"
    ref = folder / "out" / seat
    meta = read_json(ref / (name + ".meta.json"))
    require(meta["identity_ok"] and not meta["problems"] and meta["arm"] == "A" and meta["line"] == seat
            and meta["case_id"] == case["id"] and not meta["touched_host_skill"], "旧对照证据异常：" + name)
    raw = (ref / (name + (".jsonl" if seat == "codex" else ".raw.json"))).read_bytes()
    transcript = transcript_path(seat, meta["session_id"])
    require(transcript.resolve() == Path(meta["transcript_path"]).resolve(), "对照会话来源不匹配")
    evidence = validate(seat, raw, transcript.read_bytes(), template.format(**case))
    require(evidence["session"] == meta["session_id"] and
            evidence["answer"] == (ref / (name + ".txt")).read_text().strip(), "旧对照结果不一致")
    return dict(**evidence, raw_sha256=digest(raw))


def read_cases():
    folder = CURRENT / "v3.0-step1-skeleton"
    old = read_json(folder / "FREEZE.json")
    for name, expected in old["snap_a"].items():
        require(digest((folder / "snap-a" / name).read_bytes()) == expected, "旧基线已变：" + name)
    cases = {}
    for row in old["cases"]:
        cid = row["id"]
        source = (folder / "samples" / (cid + ".md")).read_bytes()
        require(digest(source) == row["source_sha256"] and source.decode().strip() == row["source"], "长文样本漂移")
        comparisons = {seat: baseline(folder, row, seat, old["prompt_template"]) for seat in SEATS}
        cases[cid] = dict(row, baseline=comparisons)
    require(len(cases) == 15, "旧长文题数不符")
    for name in ("v2.5/suite.json", "v3.0/special.json"):
        for row in read_json(ROOT / "evals" / name)["cases"]:
            cid = row["id"]
            require(cid not in cases and row["request"].strip(), "重复题号或空请求：" + cid)
            if "sample" in row:
                row["file"] = (CURRENT / "v2.7-r3-20261108/samples" / row["sample"]).read_bytes().decode()
            if "after" in row:
                row["file"] = cases[row["after"]]["file"]
            cases[cid] = row
    require(len(cases) == 175, "主集或专项题数不符")
    return cases, old


def schedule(cases):
    rng = random.Random(SEED)
    jobs = [dict(key="calibrate-" + judge, stage="pilot", seat=judge, cid="CAL", mode="calibrate",
                 line=line) for line, judge in SEATS.items()]
    groups = dict(pilot=PILOT, long=[i for i in cases if "baseline" in cases[i] and i not in PILOT],
                  core=CORE, special=[i for i in cases if not i.startswith("B-") and "baseline" not in cases[i]
                                     and i not in PILOT], main=[i for i in cases if i.startswith("B-")
                                                              and i not in PILOT + CORE])
    for stage, ids in groups.items():
        if stage == "main":
            # 正向对照和长文各自独立；普通短题按十题一批，避免同批混入对照稿。
            short = [cid for cid in ids if not cases[cid]["positive"] and len(cases[cid]["source"]) < 800]
            ids = [cid for cid in ids if cid not in short]
            for start in range(0, len(short), 10):
                batch = short[start:start + 10]
                for seat, judge in SEATS.items():
                    key = f"{seat}-batch-{start // 10 + 1:02d}"
                    jobs.append(dict(key=key, stage=stage, seat=seat, ids=batch, mode="batch", line=seat))
                    jobs.append(dict(key="judge-" + key, stage=stage, seat=judge, ids=batch,
                                     mode="batch-judge", line=seat))
        for cid in ids:
            case = cases[cid]
            for seat, judge in SEATS.items():
                key = f"{seat}-{cid}"
                jobs.append(dict(key=key, stage=stage, seat=seat, cid=cid, mode="rewrite", line=seat))
                compare = "baseline" in case or case.get("positive", False)
                if case.get("positive"):
                    jobs.append(dict(key="simple-" + key, stage=stage, seat=seat, cid=cid, mode="simple", line=seat))
                jobs.append(dict(key="judge-" + key, stage=stage, seat=judge, cid=cid, mode="judge",
                                 line=seat, candidate=rng.choice(["X", "Y"]) if compare else "X", pair=compare))
    require(len({j["key"] for j in jobs}) == len(jobs), "重复任务")
    for seat in SEATS:
        for modes in (("rewrite", "batch"), ("judge", "batch-judge")):
            scheduled = [cid for j in jobs if j["line"] == seat and j["mode"] in modes
                         for cid in (j["ids"] if "ids" in j else [j["cid"]])]
            require(sorted(scheduled) == sorted(cases), "排程漏题或重复")
    return jobs


def prepare(run):
    require(not run.exists(), "请另建运行目录，禁止覆盖")
    cases, old = read_cases()
    files = read_json(ROOT / "runtime-files.json")["files"]
    hashes = {name: digest((ROOT / name).read_bytes()) for name in SOURCES + files}
    jobs = schedule(cases)
    plan = dict(cases=cases, jobs=jobs, models=MODELS, seed=SEED, hashes=hashes,
                template=old["prompt_template"], baseline_hashes=old["snap_a"],
                stages=STAGES, gate=(ROOT / "evals/v3.0/gates.md").read_text(),
                criteria=(ROOT / "evals/v3.0/criteria.md").read_text(),
                profile=(ROOT / ".shuorenhua.md").read_text(),
                simple=(ROOT / "evals/v2.5/simple-prompt.md").read_text(),
                approved_calls=0, max_calls=len(jobs) + RETRY_CAP, retries=RETRY_CAP,
                budget={stage: sum(j["stage"] == stage for j in jobs) for stage in STAGES})
    run.mkdir(parents=True)
    for name in files + [".shuorenhua.md"]:
        path = run / "snapshot" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        save_new(path, (ROOT / name).read_bytes())
    save_new(run / "FREEZE.json", plan)
    save_new(run / "FREEZE.sha256", digest((run / "FREEZE.json").read_bytes()).encode())


def load(run):
    path = run / "FREEZE.json"
    require(digest(path.read_bytes()) == (run / "FREEZE.sha256").read_text().strip(), "冻结清单已变")
    plan = read_json(path)
    for name, expected in plan["hashes"].items():
        require(digest((ROOT / name).read_bytes()) == expected, "候选或评测源码变化：" + name)
        if name.startswith("skills/") or name == ".shuorenhua.md":
            require(digest((run / "snapshot" / name).read_bytes()) == expected, "候选快照已变：" + name)
    return plan
