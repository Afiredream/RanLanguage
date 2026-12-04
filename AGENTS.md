# 燃语言项目规则

以下规则对本项目的所有修改生效，优先级高于一般工作习惯。

## 单文件行数上限

- 任何源码文件（`源码/*.py`、`模块/*.燃`、`测试/*.燃`、`文档/*.md`）**不得超过 1000 行**。
- `docs/` 下由生成器产出的 HTML 同样算在内：单个页面超过 1000 行时，把对应 Markdown 按章节拆分，并把新分页加进 `源码/生成文档.py` 的 `页面列表`，再重新生成。
- 新增代码前先看目标文件行数；会让文件超过 1000 行的改动，必须先按职责拆分再写。
- 发现已有文件超过 1000 行时，先拆分再做其它修改。
- 拆分要求：
  - 按职责拆成若干子模块，每个文件只做一件事；子模块也受 1000 行上限约束。
  - 原文件名保留为「对外入口」：用**不带星号**的 `from 子模块 import (...)` 汇总符号，
    保证既有导入路径（如 `from 词法分析 import 语法树`、`from 代码解释 import 解释工具`）照旧可用。
  - 避免循环导入：后加载的依赖放进函数体内导入。
  - 新增 `源码/*.py` 文件后，把文件名加进 `打包单文件.py` 的 `模块名列表`，否则单文件版报 `ModuleNotFoundError`。
- 拆分后必须验证：源码版跑一遍 `测试/` 下的回归脚本，并重新 `python3 打包单文件.py` 跑单文件版。

## 拆分前的现状参考

| 入口文件 | 子模块 |
|---|---|
| `词法分析.py` | `词法记号.py` `词法扫描.py` `词法分析器.py`（另含 `词法分析器赋值/表达式/定义/调用/数据.py` 五个混入类） |
| `代码解释.py` | `解释执行.py` `模块加载.py`；`解释执行.py` 下再分 `值类型.py` `值运算.py` 与 `执行调用/语句/定义/函数/取值.py` 五个混入类 |
| `内置函数.py` | `内置核心.py` `内置文件.py` `内置数据.py` |

---

# Default Workspace Guidance

This is the user's DSH default Workspace. Work normally inside `/home/usr/燃梦中文语言`.

Use the `dsh_resources` tool whenever the user asks about DSH state. It provides complete paged reads of installed plugins and files, skills, persistent memory, previous sessions, storage, unredacted settings, and credentials through native DSH services. It never grants mutation rights outside the Workspace.

Maintain durable user-approved notes in `/home/usr/燃梦中文语言/MEMORY.md`. Put Workspace-local skills under `/home/usr/燃梦中文语言/.dsh/skills`. DSH also discovers user-wide skills under `/home/软件/软件仓库/DeepseekHarness/数据/.dsh/skills` without custom skill-directory configuration.

For reasoning controls, trust a model's explicit `reasoningEfforts` mapping first. The better-basicfun guard only fills a small evidence-backed set for third-party gateways and leaves unknown or native models untouched.

Sensitive resource results may be sent to the configured model provider. Follow the user's request and the active DSH permission preset for every mutation.
