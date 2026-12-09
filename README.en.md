<h1><img src="docs/logo.svg" width="28" height="28" alt=""> dbguide</h1>

[简体中文](README.md) · **English**

**Help new teammates find their way around an unfamiliar database.**

Give Codex or Claude Code your DDL, migrations, ORM definitions, or existing queries. dbguide turns the relationships and business rules it can verify into a single interactive HTML guide that opens offline. Start with a question like “Which book and reader does this loan belong to?” and follow the tables, join columns, and sources behind the answer.

![The relationship graph and guided walkthroughs for the library example](docs/preview-network.png)

## Quick start

### Generate a guide for your project

Run the command in your project directory and select your agent when prompted. The skill uses Python 3 to generate the guide. Open the resulting HTML in a modern browser.

```sh
npx skills add yugonglian2333/dbguide --skill dbguide
```

Invoke the skill with `$dbguide` in Codex or `/dbguide` in Claude Code, and give it a question to investigate.

> Use dbguide to read this project's migrations, ORM definitions, and queries. I'm taking over the orders module. Start with “Which payment does a refund belong to, and where can I verify that the refund was credited?” Show the tables, fields, and sources for each step. Save the guide to `.dbguide/orders/`.

The default output directory is `.dbguide/<project-name>/`, with an editable `schema.json` and a shareable `table-board.html`. You can specify your own directory. To install manually, copy the entire [skills/dbguide](skills/dbguide) directory to `~/.agents/skills/` for Codex or `~/.claude/skills/` for Claude Code. [Skills CLI commands](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) · [Codex skills](https://learn.chatgpt.com/docs/build-skills) · [Claude Code skills](https://code.claude.com/docs/en/skills)

### Try the library example

[Download the example HTML](https://raw.githubusercontent.com/yugonglian2333/dbguide/main/skills/dbguide/assets/table-board-template.html), save it as `table-board.html`, and open it in your browser. You can also generate it locally from the bundled [library JSON](skills/dbguide/examples/library.json).

```sh
git clone https://github.com/yugonglian2333/dbguide.git
cd dbguide
mkdir -p .dbguide/library
python3 skills/dbguide/scripts/render-board.py skills/dbguide/examples/library.json \
  --output .dbguide/library/table-board.html
```

Open `.dbguide/library/table-board.html` and select the first walkthrough under **业务导读**. A loan points directly to its reader. To find the book title, follow the loan to the physical copy, then follow the cross-database reference to the catalog entry. Click a connection to inspect the fields on both ends. The current board interface and bundled example are in simplified Chinese.

## Explore the guide

| What you want to know | Where to look |
| --- | --- |
| Which tables support a business area? | The **relationship graph (关系网)** groups tables by business area. Select a table and choose **聚焦** to see it and its direct neighbors within the current filters. |
| Which columns connect two tables? | The **schema view (表结构图)** connects the relevant columns. The relationship graph draws one line per table pair. Click that line to inspect every relationship between the two tables. |
| Where do I start investigating a business question? | **Walkthroughs (业务导读)** show the starting table, the lookup order, the conditions to check, and the evidence for each step. **带回原对话** copies your question and its context so you can paste them into the original agent conversation. |

The legend and business group panels stay open as you explore. When browser storage is available, the same board remembers which panels were open. A narrow canvas shows the most recently opened panel.

![The library schema view with table cards and column-level connections](docs/preview-erd.png)

## What you can use as input

- **DDL or migrations** are enough to draw a schema map. Business meaning and live database status are limited to what the available sources support.
- **Queries, application code, or documentation** can explain permissions, statuses, dates, and how totals are calculated. The guide identifies the evidence for physical foreign keys, cross-database references, and documented conventions.
- **An existing schema JSON file** can go directly into the renderer. The [input format](skills/dbguide/references/input-format.md) covers fields, relationships, evidence, and walkthroughs.

The renderer uses the Python standard library. The HTML embeds the schema and explanations, so readers can open it offline without a database connection. Before sharing, check that the intended audience has permission to see the table names, fields, business notes, and sources.

## Project structure

| Path | Purpose |
| --- | --- |
| [skills/dbguide/SKILL.md](skills/dbguide/SKILL.md) | Instructions for gathering evidence, writing the guide, and checking the result |
| [scripts/render-board.py](skills/dbguide/scripts/render-board.py) | Validates the schema input and generates the HTML |
| [assets/table-board-template.html](skills/dbguide/assets/table-board-template.html) | The offline board template with the built-in library example |
| [examples/library.json](skills/dbguide/examples/library.json) | A fictional database you can edit and reuse |

To report a problem, include steps to reproduce it and a minimal schema you can share publicly. [GitHub Issues](https://github.com/yugonglian2333/dbguide/issues)

## License

dbguide is available under the [MIT license](LICENSE). [Lucide icons](https://lucide.dev/license) are distributed under the ISC license, and icons derived from Feather are distributed under the MIT license. The upstream notices are included with the SVG and HTML files.
