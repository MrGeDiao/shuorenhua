"""修订清单离线回放。供评测调用，不读写用户文件。"""
from __future__ import annotations

from dataclasses import dataclass
import re

NEWS_LIMIT = 12
ITEM = re.compile(
    r"^(\d+)\. *【(猜的|等义|删除|校对)】 *\n"
    r"[ \t]*原文：(.+?) *\n[ \t]*改为：(.+?) *\n[ \t]*理由：(.+)$", re.M
)


@dataclass(frozen=True)
class Revision:
    full: str
    safe: str
    count: int
    guesses: int


def replay(source: str, reply: str, *, protected=(), news=False, pasted=False) -> Revision:
    """同时从原文生成全量、撤回猜测两版。磁盘内容另用 read_bytes 校验。"""
    head, sep, draft = reply.partition("\n## 修订稿\n")
    lines = head.splitlines()
    if (len(lines) < 3 or lines[0].rstrip() not in ("判断：黑话不多，主要校对", "判断：黑话较多")
            or not lines[1].startswith("不动：") or "## 改动清单" not in lines):
        raise ValueError("缺少判断、保护词或改动清单")
    if bool(sep) != pasted:
        raise ValueError("正文交付方式不匹配")
    items = list(ITEM.finditer(head))
    n = len(items)
    if news and (lines[0].rstrip() != "判断：黑话不多，主要校对" or n > NEWS_LIMIT):
        raise ValueError("新闻判断错误或超过 12 条")
    if any(len(re.findall(pattern, head, re.M)) != n for pattern in
           (r"^\s*\d+[.、]", r"^\s*原文：", r"^\s*改为：", r"^\s*理由：")):
        raise ValueError("条目解析不完整")
    if (not n) != ("没有改动" in lines):
        raise ValueError("空清单未明确标注或与条目矛盾")
    guesses = sum(m[2] == "猜的" for m in items)
    if n:
        a = f"### 需你拍板（猜的，共 {guesses} 处）"
        b = f"### 已稳妥处理（等义 / 删除 / 校对，共 {n-guesses} 处）"
        if not (lines.count(a) == lines.count(b) == 1 and head.index("## 改动清单") < head.index(a) < head.index(b)):
            raise ValueError("分组顺序或数量错误")
    edits = []
    for i, m in enumerate(items, 1):
        num, tag, old, new, reason = m.groups()
        if (int(num) != i or m.start() < head.index(a) or (tag == "猜的") != (m.start() < head.index(b))
                or not reason.strip()):
            raise ValueError(f"第 {i} 条编号、分组或理由错误")
        start = source.find(old)
        if start < 0 or source.find(old, start + 1) >= 0:
            raise ValueError(f"第 {i} 条无法唯一定位")
        if new == "（删除）" and tag == "删除":
            new = ""
        elif new == "（删除）" or old == new or not new.strip():
            raise ValueError(f"第 {i} 条替换无效")
        edits.append((start, start + len(old), new, tag))
    edits.sort()
    full = safe = source
    end = len(source)
    for left, right, new, tag in reversed(edits):
        if right > end:
            raise ValueError("清单存在重叠")
        full = full[:left] + new + full[right:]
        if tag != "猜的":
            safe = safe[:left] + new + safe[right:]
        end = left
    for word in protected:
        if not word or not source.count(word) or any(t.count(word) != source.count(word) for t in (full, safe)):
            raise ValueError(f"保护词缺失或次数变化：{word}")
    if pasted:
        body = draft.removeprefix("\n").partition("\n\n回复“只留稳妥的”")[0].removesuffix("\n")
        if body != full:
            raise ValueError("贴文与清单回放不一致")
    return Revision(full, safe, n, guesses)


def check_files(source, reply, *, disk=None, safe_disk=None, pasted=False, **options):
    """不经过 universal newlines，直接检查文件字节。"""
    result = replay(source.read_bytes().decode("utf-8"), reply.read_text(encoding="utf-8"),
                    pasted=pasted, **options)
    if pasted and (disk is not None or safe_disk is not None):
        raise ValueError("贴文模式不接受文件快照")
    if not pasted and disk is None:
        raise ValueError("缺少修订后文件")
    if disk is not None and result.full.encode("utf-8") != disk.read_bytes():
        raise ValueError("磁盘文件与清单不一致")
    if safe_disk is not None and result.safe.encode("utf-8") != safe_disk.read_bytes():
        raise ValueError("撤销猜测后文件与清单不一致")
    return result


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="修订前文件")
    parser.add_argument("reply", type=Path, help="含清单的完整答复")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--disk", type=Path, help="修订后文件")
    mode.add_argument("--pasted", action="store_true", help="核对答复内的修订稿")
    parser.add_argument("--safe-disk", type=Path, help="只留稳妥的之后的文件")
    parser.add_argument("--news", action="store_true", help="检查低黑话判断和 12 条上限")
    parser.add_argument("--protected", action="append", default=[], help="需保留的原文词，可重复")
    try:
        result = check_files(**vars(parser.parse_args()))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"回放一致，共 {result.count} 处，猜的 {result.guesses} 处。")
