"""3.0 专用 CLI 适配。按本次会话核验实际模型、输入、交付和工具记录。"""
from pathlib import Path
import json
import os
import shutil
import re
import subprocess

from protocol import strict_json
from runner import child_env, digest, require, save_new

MODELS = {"codex": "gpt-6.2-sol", "opus": "claude-opus-5-5-medium", "carbon": "gemini-4-carbon-medium"}
HOSTS = (".codex/skills/shuorenhua", ".agents/skills/shuorenhua", ".claude/skills/shuorenhua")


def preflight():
    """两条线都需要持久证据，先检查本机条件，无法落盘时不消耗调用。"""
    errors = ["缺少 " + cli for cli in ("agy", "codex") if not shutil.which(cli)]
    for name in (".gemini/antigravity-cli/brain", ".codex/sessions"):
        folder = Path.home() / name
        if not folder.is_dir() or not os.access(folder, os.W_OK | os.X_OK):
            errors.append("会话目录不可写 ~/" + name)
    require(not errors, "，".join(errors) + "。本次未启动 CLI。")


def json_lines(data):
    events = [strict_json(line) for line in data.decode().splitlines() if line.strip()]
    require(events and all(isinstance(e, dict) for e in events), "会话记录为空或格式错误")
    return events


def decode_output(seat, data):
    if seat == "codex":
        rows = json_lines(data)
        ids = [row["thread_id"] for row in rows if row["type"] == "thread.started"]
        messages = [row["item"]["text"] for row in rows if row["type"] == "item.completed"
                    and row["item"]["type"] == "agent_message"]
        require(len(ids) == 1 and messages and rows[-1]["type"] == "turn.completed"
                and not any(r["type"] in ("turn.failed", "error") for r in rows), "Codex 未正常结束")
        session, answer = ids[0], messages[-1]
    else:
        raw = strict_json(data)
        require(raw.get("status") == "SUCCESS", "Antigravity 未正常结束")
        session, answer = raw.get("conversation_id"), raw.get("response")
    require(isinstance(session, str) and re.fullmatch(r"[a-zA-Z0-9_-]+", session), "会话 ID 缺失或异常")
    require(isinstance(answer, str) and answer.strip(), "无有效输出")
    return session, answer.strip()


def transcript_path(seat, session):
    if seat == "codex":
        found = list((Path.home() / ".codex/sessions").rglob(f"rollout-*-{session}.jsonl"))
        require(len(found) == 1, "找不到唯一的 Codex 持久会话")
        return found[0]
    return Path.home() / ".gemini/antigravity-cli/brain" / session / ".system_generated/logs/transcript_full.jsonl"


def codex_turn(events, session, expected):
    meta = [e["payload"] for e in events if e["type"] == "session_meta"]
    require(len(meta) == 1 and meta[0]["id"] == session and meta[0]["model_provider"] == "openai",
            "Codex 会话或供应商不符")
    contexts = [e["payload"] for e in events if e["type"] == "turn_context"]
    require(contexts and all(c.get("model") == expected and c.get("effort") == "high" for c in contexts),
            "Codex 实际模型或推理档位不符")
    items = [e["payload"] for e in events if e["type"] == "response_item"]
    users, answers, calls = [], [], []
    for item in items:
        if item["type"] == "message":
            text = "".join(part.get("text", "") for part in item["content"])
            if item.get("role") == "user":
                users.append(text)
            if item.get("role") == "assistant":
                answers.append(text)
            if item.get("role") == "developer":
                require(not any(path in text for path in HOSTS), "Codex 加载了已安装的同名规则")
        elif item["type"].endswith("_call"):
            calls.append(item)
    require(users and answers, "缺少 Codex 实际输入或输出")
    return users[-1], answers[-1], calls


def agy_turn(events, expected):
    steps = [e for e in events if e.get("type") == "PLANNER_RESPONSE"]
    require(steps and all(e.get("model") == expected for e in steps)
            and all(not e.get("model") or e["model"] == expected for e in events), "Antigravity 模型缺失或回退")
    users = [e["content"] for e in events if e["type"] == "USER_INPUT"]
    require(users and steps[-1].get("status") == "DONE", "Antigravity 会话未完成")
    question = users[-1].partition("\n</USER_REQUEST>")[0].removeprefix("<USER_REQUEST>\n")
    return question, steps[-1].get("content", ""), [call for step in steps for call in step.get("tool_calls", [])]


def validate(seat, raw, transcript, prompt, *, judge=False, resume=None, skill=True, revision=False):
    session, answer = decode_output(seat, raw)
    require(not resume or session == resume, "续接了错误会话")
    events = json_lines(transcript)
    model = MODELS[seat]
    if seat == "codex":
        question, persisted, calls = codex_turn(events, session, model)
    else:
        question, persisted, calls = agy_turn(events, model)
    require(question.rstrip("\n") == prompt.rstrip("\n") and persisted.strip() == answer, "持久会话输入或输出不匹配")
    trace = json.dumps(calls, ensure_ascii=False)
    require(not any(path in trace for path in HOSTS), "调用了宿主同名技能")
    if judge or not skill:
        require(not calls, "盲审或简单提示出现工具调用")
    else:
        require("SKILL.md" in trace, "没有读取候选入口的证据")
        if revision:
            require("revision.md" in trace, "没有读取修订规则的证据")
    return dict(session=session, model=model, answer=answer, transcript_sha256=digest(transcript),
                prompt_sha256=digest(prompt.encode()), tools=len(calls))


def invoke(seat, prompt, work, attempt, *, writable=False, resume=None, **checks):
    env = child_env()
    for key in ("OPENAI_API_KEY", "OPENAI_BASE_URL", "GEMINI_API_KEY", "GOOGLE_API_KEY", "CODEX_THREAD_ID"):
        env.pop(key, None)
    if seat == "codex":
        sandbox = "workspace-write" if writable else "read-only"
        disabled = ",".join('{path="' + str(Path.home() / p / "SKILL.md") + '",enabled=false}' for p in HOSTS[:2])
        cmd = ["codex", "exec", *(["resume"] if resume else ["-C", str(work)]),
               "-m", MODELS[seat], "-c", 'model_provider="openai"', "-c", 'model_reasoning_effort="high"',
               "-c", f'sandbox_mode="{sandbox}"', "-c", f"skills.config=[{disabled}]",
               "--skip-git-repo-check", "--json", *([resume] if resume else []), "-"]
        stdin = prompt.encode()
    else:
        cmd = ["agy", "-p", prompt, "--model", MODELS[seat], "--disable-slash-commands", "--output-format", "json"]
        if resume:
            cmd.extend(["--conversation", resume])
        stdin = b""
    save_new(attempt / "prompt.txt", prompt.encode())
    try:
        proc = subprocess.run(cmd, input=stdin, cwd=work, env=env, capture_output=True, timeout=1800)
    except subprocess.TimeoutExpired as exc:
        save_new(attempt / "stdout", exc.stdout or b"")
        save_new(attempt / "stderr", exc.stderr or b"")
        raise
    save_new(attempt / "stdout", proc.stdout)
    save_new(attempt / "stderr", proc.stderr)
    save_new(attempt / "exit.json", dict(code=proc.returncode))
    require(proc.returncode == 0, f"{seat} 退出码 {proc.returncode}，检查该次 stderr")
    session, _ = decode_output(seat, proc.stdout)
    transcript = transcript_path(seat, session).read_bytes()
    return validate(seat, proc.stdout, transcript, prompt, resume=resume, **checks)
