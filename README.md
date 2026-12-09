<h1><img src="docs/logo.svg" width="28" height="28" alt=""> dbguide</h1>

**简体中文** · [English](README.en.md)

**把数据库结构做成一份新人能自己追查的导读。**

给 Codex 或 Claude Code 一份 DDL、迁移、ORM 定义或已有查询，dbguide 会把可核实的表关系和业务说明放进一个可离线打开的 HTML。读者可以从「一次借阅怎么找到对应的书和读者？」出发，找到起始表、顺着连线查字段，再核对每一步的依据。

<sub>Turn database schemas and project evidence into interactive, offline onboarding guides.</sub>

![图书馆示例的关系网与业务导读](docs/preview-network.png)

## 快速开始

### 在自己的项目里生成导读

在项目目录安装，按提示选择你的 Agent。运行技能需要 Python 3，生成的 HTML 用现代浏览器打开即可。

```sh
npx skills add yugonglian2333/dbguide --skill dbguide
```

在 Codex 对话中使用 `$dbguide`，在 Claude Code 中使用 `/dbguide`。可以直接给一个要查的问题。

> 用 dbguide 阅读本项目的迁移、ORM 定义和查询代码。我要交接订单模块，请从「一笔退款对应哪笔支付，在哪里确认是否已到账？」开始。列出每步要查的表、字段和出处。把结果生成到项目的 `.dbguide/orders/`。

默认把可编辑的 `schema.json` 和可分享的 `table-board.html` 放在 `.dbguide/<项目名>/`。有指定目录时使用指定位置。手动安装可以复制整个 [skills/dbguide](skills/dbguide) 目录到 Codex 的 `~/.agents/skills/` 或 Claude Code 的 `~/.claude/skills/`。 [Skills CLI 命令](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) · [Codex 技能](https://learn.chatgpt.com/docs/build-skills) · [Claude Code 技能](https://code.claude.com/docs/en/skills)

### 先试图书馆示例

[下载示例 HTML](https://raw.githubusercontent.com/yugonglian2333/dbguide/main/skills/dbguide/assets/table-board-template.html)，保存为 `table-board.html` 后用浏览器打开。如果已经克隆仓库，也可以用内置的[图书馆 JSON](skills/dbguide/examples/library.json) 重新生成。

```sh
git clone https://github.com/yugonglian2333/dbguide.git
cd dbguide
mkdir -p .dbguide/library
python3 skills/dbguide/scripts/render-board.py skills/dbguide/examples/library.json \
  --output .dbguide/library/table-board.html
```

打开 `.dbguide/library/table-board.html`，点击第一条业务导读。借阅单能直接找到读者。要查书名，先找馆藏副本，再顺着跨库引用进入馆藏档案库的书目。点击连线可以核对两端的字段。

## 看板里有什么

| 想知道什么 | 在哪里看 |
| --- | --- |
| 哪些表一起支撑一个业务？ | **关系网**按业务分组展示表。选中一张表后点「聚焦」，只看它和当前筛选范围内的直连表。 |
| 两张表具体用哪些列连接？ | **表结构图**把连线接到对应字段。关系网里，同一对表的多条关系合为一条线，点线能查看完整列表。 |
| 要回答一个业务问题，从哪条记录查起？ | **业务导读**按问题列出起始表、查找顺序、判断条件和出处。「带回原对话」可复制当前问题和阅读位置。 |

图例和业务分组可以保持展开。浏览器允许保存站点数据时，重新打开同一份看板会恢复展开状态。窄画布优先显示最近打开的面板。

![图书馆表结构图，展示表卡字段与连接列](docs/preview-erd.png)

## 数据从哪里来

- **只有 DDL 或迁移**也能生成结构图。业务含义和实库状态按材料所能证实的范围标注。
- **有查询、代码或文档**时，导读可以说明权限、状态、时间和统计口径。物理外键、跨库引用和文档约定分别标注依据。
- **已有结构 JSON**可以直接用渲染器生成看板。字段、关系、证据及导读的数据格式见[输入格式](skills/dbguide/references/input-format.md)。

渲染器使用 Python 标准库。生成的 HTML 内嵌结构和说明，可离线打开，浏览时无需数据库连接。分享前请按接收方的权限检查表名、字段、业务说明和证据。

## 项目结构

| 路径 | 用途 |
| --- | --- |
| [skills/dbguide/SKILL.md](skills/dbguide/SKILL.md) | Agent 如何取证、编写导读和验收 |
| [scripts/render-board.py](skills/dbguide/scripts/render-board.py) | 校验结构清单并生成 HTML |
| [assets/table-board-template.html](skills/dbguide/assets/table-board-template.html) | 可离线运行的看板模板，内置图书馆示例 |
| [examples/library.json](skills/dbguide/examples/library.json) | 可修改和复用的虚构数据 |

欢迎在 [GitHub Issues](https://github.com/yugonglian2333/dbguide/issues) 提交复现步骤和可公开分享的最小结构样例。

## 许可

dbguide 采用 [MIT 许可](LICENSE)。[Lucide 图标](https://lucide.dev/license)按 ISC 许可分发，源自 Feather 的图标按 MIT 许可分发。上游声明随 SVG 和 HTML 一起分发。
