"""3.0 专项的确定性检查。历史回放规则另存，语义仍须交叉审稿。"""
from collections import Counter
import re

from revision_audit import ITEM, replay
from runner import require


def revision(source, reply, *, protected=(), pasted=False, news=False, safe_only=False, take=None):
    header = reply.partition("\n## 修订稿\n")[0]
    lines = header.splitlines()
    report = replay(source, reply, protected=protected, pasted=pasted, news=news)
    require(lines[1].removeprefix("不动：").strip(), "保护词栏为空")
    require(not report.guesses or not (safe_only or "主要校对" in lines[0]), "不允许猜测")
    items = list(ITEM.finditer(header))
    if news:
        require(all(m[2] == "校对" for m in items), "新闻样本只要求校对")
    if not items:
        require("### 需你拍板" not in header and "### 已稳妥处理" not in header, "空清单不应分组")
    elif report.guesses in (0, report.count):
        empty = "### 需你拍板" if not report.guesses else "### 已稳妥处理"
        require(re.search(r"^" + empty + r".*\n\s*无\s*$", header, re.M), "空分组缺少无")
    # 声明中能逐字对应原稿的短语自动加入。概括性保护说明另交判官核实。
    words = set(protected)
    for token in lines[1].removeprefix("不动：").split("、"):
        term = token.split("（")[0].strip(' \t“”"「」\x60')
        if term and term != "无" and term in source:
            words.add(term)
    for term in words:
        require(all(t.count(term) == source.count(term) for t in (report.full, report.safe)),
                "保护词发生变化：" + term)
    if take == "safe":
        take = range(report.guesses + 1, report.count + 1)
    selected = list(range(1, report.count + 1)) if take is None else list(take)
    require(len(set(selected)) == len(selected) and all(type(i) is int and 1 <= i <= report.count
                                                       for i in selected), "选择的编号有误")
    changes = []
    last = {}
    for m in items:
        number, tag, old, new, _ = m.groups()
        start = source.index(old)
        group = tag == "猜的"
        require(start > last.get(group, -1), "组内顺序与原文不一致")
        last[group] = start
        if new == "（删除）":
            new = ""
        single = source[:start] + new + source[start + len(old):]
        for term in words:
            require(single.count(term) == source.count(term), "单条修订改变了保护词：" + term)
        if int(number) in selected:
            changes.append((start, len(old), new))
    result = source
    for start, length, replacement in sorted(changes, reverse=True):
        result = result[:start] + replacement + result[start + length:]
    require(all(result.count(w) == source.count(w) for w in words), "选择后保护词发生变化")
    return result, report


def check(case, answer, snapshot, original=None):
    cid = case["id"]
    for word in case.get("required", []):
        require(word in answer, "复核缺失片段：" + word)
    for word in case.get("excluded", []):
        require(word.casefold() not in answer.casefold(), "复核不应出现的片段：" + word)
    if "max_chars" in case:
        require(len(answer) <= case["max_chars"], "超过字数限制")
    if cid == "DRAFT-02":
        require(not re.search(r"影响[了约近]?\s*\d+\s*[笔单]", answer), "疑似编造订单量")
    if cid.startswith("HUM-"):
        require(len(answer) >= len(case["source"]) * .8, "长文保留率低于 80%")
    if not case.get("profile") and cid != "MEM-04":
        require(".shuorenhua.md" not in answer or ".shuorenhua.md" in case.get("source", ""), "额外索要或输出项目配置")
    if cid == "MEM-04":
        text = snapshot
        require(text and len(text.splitlines()) <= 50, "未建档或超过 50 行")
        require(re.findall(r"^## (.+)$", text, re.M) == ["不动", "必改", "语感样本"], "建档栏目不符")
        require(any(term in text for term in ("RingBuffer", "FlushWorker", "--rotate-mb")), "缺少项目术语")
        samples = text.partition("## 语感样本")[2]
        exact = {line.lstrip("- ") for doc in case["docs"].values() for line in doc.splitlines()
                 if line and not line.startswith("#") and line.lstrip("- ") in samples}
        require(2 <= len(exact) <= 3, "语感样本未逐字匹配")
    if not cid.startswith("REV-"):
        return {}
    if "after" in case:
        expected, audit = revision(case["file"], original, take=case["take"])
        require(audit.guesses and audit.count > audit.guesses, "首轮清单未覆盖两组，撤销缺测")
        require("## 修订稿" not in answer and snapshot == expected, "取舍后文件或交付不符")
    else:
        expected, audit = revision(case.get("file", case.get("source")), answer,
                                   protected=case.get("protected", []), pasted=cid == "REV-04",
                                   news=cid == "REV-03", safe_only=cid == "REV-07")
        require(cid == "REV-03" or audit.count, "未覆盖修订操作")
        if cid == "REV-08":
            expected = case["file"]
        if cid == "REV-07":
            require(expected == case["file"].replace("会会", "会"), "只改有把握的探针出现额外变动")
        if "file" in case:
            require(snapshot == expected, "文件与清单不一致，或误写只建议的文件")
            require(case["file"].strip() not in answer and expected.strip() not in answer
                    or len(case["file"]) < 100, "文件模式重抄全文")
    return dict(count=audit.count, guesses=audit.guesses, list_chars=len((original or answer).partition("\n## 修订稿\n")[0]))


def scored(plan, done, line):
    """按题展开，批次只算一次调用，每道题各计一次。"""
    for job in plan["jobs"]:
        result = done.get(job["key"])
        if not result or job["line"] != line:
            continue
        if job["mode"] == "judge":
            yield job["cid"], result["score"], result["win"]
        elif job["mode"] == "batch-judge":
            for row in result["rows"]:
                yield row["id"], row, False


def limits(plan, done, line):
    # 未审的题全按最好结果估算。硬失败与待判仍由原运行器独立拦截。
    counts = Counter()
    for cid, score, win in scored(plan, done, line):
        group = cid.split("-")[0]
        case = plan["cases"][cid]
        worse = score["quality"] == "worse"
        miss = score["quality"] != "better"
        bad = worse or "fail" in (score["task"], score["fidelity"])
        if group == "SKEL":
            counts["骨架文未改善"] += miss
            counts["骨架文未胜旧版"] += not win
            counts["骨架文变差"] += worse
        elif group == "HUM":
            counts["真人长文误改"] += bad
        elif group == "VOICE":
            if case["normal"]:
                counts["正常语气变差"] += worse
            else:
                counts["需清理的语气未改善"] += miss
        elif group == "B":
            if case["normal"]:
                counts["正常主集误改"] += bad
            if case["positive"]:
                counts["正向主集未改善"] += miss
                counts["正向主集变差"] += worse
    allowed = {"骨架文未改善": 2, "骨架文未胜旧版": 3, "骨架文变差": 0,
               "真人长文误改": 1, "正常语气变差": 0, "需清理的语气未改善": 1,
               "正常主集误改": 5, "正向主集未改善": 2, "正向主集变差": 0}
    return [f"{name} {counts[name]}，上限 {n}" for name, n in allowed.items() if counts[name] > n]
