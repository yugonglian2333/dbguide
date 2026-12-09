# 数据库导读 JSON 输入格式

输入文件是 UTF-8 JSON。可从[双库图书馆示例](../examples/library.json)复制，也可从只读结构快照、迁移、ORM 和业务资料提取。在 `skills/dbguide/` 下生成离线 HTML。

```sh
python3 scripts/render-board.py my-database.json -o my-database.html
```

目标文件已存在时，确认可以替换后加 `--force`。离线 HTML 会内嵌输入中的结构和证据摘录，分享前可按读者需要选取内容。

## 顶层与数据库信息

| 属性 | 填写方式 |
| --- | --- |
| `meta.name` | 项目或数据库导读的名称。未填写顶层 `title` 时，用作页眉和浏览器标签页标题。 |
| `meta.brandLogoSvg` | 可选。自包含的 SVG 源码字符串，建议使用正方形 `viewBox`。以 32 × 32 像素的图片显示。 |
| `meta.badgeText` | 可选。1–4 个字符。未提供可用 SVG 时显示文字徽标，两个选项都未填写时使用 Lucide 数据库徽标。 |
| `meta.engine` | 数据库引擎，例如 `PostgreSQL`。各库引擎不同时可在文字中补充。 |
| `meta.locations` | 数据库或范围的名称数组，和表的 `scopeLabel` 使用同一组名称。 |
| `meta.capturedAt` | 可选。盘点日期，建议使用 `YYYY-MM-DD`。 |
| `tables` | 表数组。每张表保留准确的物理表名和字段。 |
| `edges` | 关系数组。下标由 0 起算，导读可引用下标。 |
| `guides` | 可选。业务导读数组，每篇回答一个具体问题。没有足够的业务依据时可传空数组，页面仍提供表目录。 |
| `title`、`source`、`scope` | 可选。分别设置页眉和浏览器标签页标题、全图资料出处和本次覆盖范围。标题优先使用非空 `title`，其次使用 `meta.name`，默认显示「数据库关系网」。 |
| `glossary`、`evidence` | 可选。术语表使用 `fields`、`values` 两个对象。证据以项目相对路径为键，每个文件保存「行号 → 摘录」。在 `source` 里引用同一路径及行号，例如 `app/counter.py:7-11`。读者可在离线页面展开已收录的查询、测试或文档原文。 |
| `layout` | 可选。通常省略。见下方布局说明。 |

## 表和字段

| 表属性 | 填写方式 |
| --- | --- |
| `name` | 全图唯一的表 ID。跨库同名时给 ID 加限定前缀。 |
| `title` | 项目中有依据的业务别名，例如「借阅记录」。省略时展示 `name`；若有待核实的解释，写在 `tip`，并在 `narrativeSource` 标明线索出处。 |
| `group` | 业务分组，决定节点颜色。归属不明时可省略，显示为「未分组」。 |
| `scopeLabel` | 所属数据库或范围。决定节点几何形状，双库可用圆形和圆角方形区分。 |
| `qualifiedName` | 要展示的限定物理名，例如 `circulation.loans`。 |
| `purpose`、`grain`、`tip` | 分别回答这张表用来做什么、一行代表什么、查询时最容易漏掉什么。 |
| `planned` | 布尔值，`true` 表示文档已规划、尚未在库中落表。写明设计出处及盘点日期。已建表用 `false` 或省略。 |
| `fields` | 字段对象数组。每张表内字段名唯一。 |
| `rowCount` | 可选。已核实的非负整数。省略或用 `null` 表示暂无统计，`0` 表示盘点时确实没有记录。可附 `rowCountAsOf`、`rowCountSource`。 |
| `keys` | 可选。每个键可包含 `kind`、`name`、按顺序排列的 `cols` 和 `source`。例如 `kind: "pk"` 或 `"unique"`。表达式索引用 `expression`，局部索引保留 `where` 条件。 |
| `source` | 结构或表说明的出处，例如 `001_init.sql:8`。结构和业务说明分别取自不同资料时，可额外保留业务说明出处 `narrativeSource`。 |
| `about`、`question`、`dbComment`、`dbCommentSource` | 可选。原始说明、表能回答的问题、表级数据库备注及其出处。 |

字段对象包含 `name` 和原始 `type`。可附上 `pk` 和 `required` 布尔值，`required: false` 表示可空。数据库原始备注和出处写入 `dbComment`、`dbCommentSource`。从项目中查到的业务用法写入 `designNote`、`designSource`。枚举的存储值和定义依据分别写入 `enums[].value`、`source`，有依据的业务释义写入同一项的 `meaning`、`meaningSource`。例如 CHECK 列出了 0 和 1，但代码没有说明含义，可以只填值和约束出处。

## 关系

- `from` 指向引用方的表 ID，`to` 指向被引用方的表 ID。
- `cols` 和 `refs` 分别列出两端字段。两个数组等长，至少各有一列，联合键按下标逐列对应。自引用仍保留两端字段。
- `kind` 用 `fk`（数据库物理外键）、`logical`（跨库逻辑引用）、`documented`（同库设计引用）、`planned`（待建关系）。
- `label`、`note` 可补充业务角色或适用条件。`source` 给出约束、代码或文档的位置。可保留已有约束名称 `name`。

## 业务导读

| 属性 | 填写方式 |
| --- | --- |
| `id` | 全图唯一且非空。 |
| `title` | 用读者会问的话写问题。 |
| `summary` | 先用短句直接答问题。旧清单可用 `answer`。 |
| `analogy` | 可选。用一句通俗比喻帮助读者理解。 |
| `source` | 可选。给出支持答案的资料位置。 |
| `steps` | 至少一步，每步必填 `table`（表 ID）和 `text`（这步怎么查、结果怎么读）。 |
| `steps[].edge` | 从第二步起可填写。是 `edges` 的零基下标，两端必须对应前一步和当前步的表。无直接关系时可省略，并用短句说明为何回到另一张表。 |
| `steps[].tip` | 可选。写一个这一步容易查错的条件。 |
| `steps[].source` | 可选。给出这一步的具体出处。 |
| `steps[].focusCols` | 可选。当前表里要看的字段名数组。旧清单可用 `field` 保存以逗号分隔的字段名。 |

## 布局

通常省略 `layout`，渲染器会按业务分组运行模块化业务岛屿布局（Clustered Domain Island Layout）。需固定坐标时，提供正数 `width`、`height` 及 `pos`，其中每张表映射到一对有限数字 `[x, y]`。对含旧坐标的清单加 `--relayout` 可强制重算。
