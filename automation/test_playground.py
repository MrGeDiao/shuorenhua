"""运行演武场实际内联脚本，不依赖浏览器或 npm 包。"""
from pathlib import Path
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "docs/index.html").read_text(encoding="utf-8")
SCRIPT = HTML.split("<script>", 1)[1].split("</script>", 1)[0]

# 只模拟页面初始化和点击、输入事件用到的 DOM 接口。
DOM = r"""
const assert = require("node:assert/strict");
const element = () => ({
  value: "", style: {}, querySelectorAll: () => [],
  append() {}, appendChild() {}, addEventListener(event, fn) { this[event] = fn; }
});
const nodes = {};
const el = id => nodes[id] ||= element();
const document = {
  getElementById: el, createElement: element, createTextNode: String, querySelectorAll: () => []
};
el("mode-sel").value = "rewrite";
el("include-mini").checked = true;
const paste = (id, text) => { el(id).value = text; el(id).input(); };
"""


@unittest.skipUnless(shutil.which("node"), "网页测试需要 Node.js")
class PlaygroundTest(unittest.TestCase):
    def run_js(self, code):
        result = subprocess.run(["node"], input=DOM + SCRIPT + code, text=True,
                                capture_output=True, cwd=ROOT)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_prompt(self):
        self.run_js(r"""
const prompt = el("built-prompt");
assert.equal(DATA.mini.trim(), require("node:fs").readFileSync("dist/shuorenhua-mini.md", "utf8").trim());
paste("mode-sel", "revision");
assert.ok(!prompt.value.includes(DATA.mini));
for (const part of ["原文：", "改为：", "理由：", "## 改动清单", "## 修订稿", "只接受第"]) {
  assert.ok(prompt.value.includes(part), part);
}
paste("mode-sel", "rewrite");
assert.ok(prompt.value.includes(DATA.mini));
""")

    def test_selection_and_replay(self):
        self.run_js(r"""
const list = "## 改动清单\n### 需你拍板（猜的，共 1 处）\n" +
  "1. 【猜的】  \n   原文：甲  \n   改为：丙  \n   理由：存疑\n" +
  "### 已稳妥处理（等义 / 删除 / 校对，共 1 处）\n" +
  "2. 【删除】\n原文：乙\n改为：（删除）\n理由：重复";
const output = el("rev-preview-text"), cmd = el("rev-cmd-text");
paste("rev-orig-input", "甲乙。");
paste("rev-list-input", (list + "\n## 修订稿\n丙。").replaceAll("\n", "\r\n"));
assert.equal(output.value, "丙。");
el("rev-none").click();
assert.equal(output.value, "甲乙。");
assert.equal(cmd.textContent, "全部撤销");
el("rev-safe-only").click();
assert.equal(cmd.textContent, "只接受第 2 条");
assert.equal(output.value, "甲。");
el("rev-all").click();
assert.equal(cmd.textContent, "只接受第 1、2 条");
assert.equal(output.value, "丙。");
for (const bad of [list.replace("原文：甲", "原句：甲"), list.replace("2.", "1."),
  list.replace("2.", "3."), list.replace("共 1", "共 2"), list.replace("【猜的】", "【等义】"),
  list.replace("原文：乙", "原文：甲"), list.split("理由：重复")[0], list + "\n3. 【删除】"]) {
  paste("rev-list-input", bad);
  assert.equal(computeCommand(), "");
  assert.equal(output.value, "");
  assert.ok(el("copy-rev-cmd").disabled);
}
for (const bad of [list.replace("原文：甲", "原文：甲乙"), list.replace("原文：甲", "原文：丙")]) {
  paste("rev-list-input", bad);
  assert.ok(el("copy-rev-cmd").disabled && el("copy-rev-preview").disabled);
  assert.equal(output.value, "");
}
el("load-rev-demo").click();
assert.equal(revItems.length, 4);
assert.ok(!el("copy-rev-cmd").disabled);
paste("rev-orig-input", el("rev-orig-input").value.repeat(2));
assert.ok(el("copy-rev-cmd").disabled && el("copy-rev-preview").disabled);
""")
