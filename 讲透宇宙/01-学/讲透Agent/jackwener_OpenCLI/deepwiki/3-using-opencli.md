<!-- source: DeepWiki mcp.deepwiki.com · repo jackwener/OpenCLI · page 3 Using OpenCLI · fetched 2026-11-13 -->

# Using OpenCLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [cli-manifest.json](cli-manifest.json)
- [docs/.vitepress/config.mts](docs/.vitepress/config.mts)
- [docs/adapters/index.md](docs/adapters/index.md)
- [skills/opencli-usage/SKILL.md](skills/opencli-usage/SKILL.md)
- [src/commanderAdapter.test.ts](src/commanderAdapter.test.ts)
- [src/commanderAdapter.ts](src/commanderAdapter.ts)
- [src/commands/auth.ts](src/commands/auth.ts)
- [src/errors.test.ts](src/errors.test.ts)
- [src/errors.ts](src/errors.ts)
- [src/output.test.ts](src/output.test.ts)
- [src/output.ts](src/output.ts)
- [tests/e2e/management.test.ts](tests/e2e/management.test.ts)

</details>



This page covers how to execute commands with OpenCLI once it is installed and configured. It provides a high-level overview of discovering and running built-in site adapters, configuring output formats for AI agents and humans, and utilizing management commands for system administration.

For installation instructions, see [Installation and Setup](#1.1). For creating custom adapters, see [Adapter Development Guide](#5).

---

## 3.1 Built-in Commands Reference

OpenCLI includes over 170 built-in site adapters located in the `clis/` directory [docs/adapters/index.md:7-27](), [cli-manifest.json:1-30]() that convert popular websites and web services into deterministic CLI commands. These adapters span social platforms, AI assistants, e-commerce, travel, and finance, supporting both anonymous public endpoints and authenticated browser sessions via the `cli({...})` registry [cli-manifest.json:8-37]().

Capabilities can be dynamically discovered using paginated listing commands (`opencli list`) which return compact summaries of matching commands without flooding context [README.md:36](), [skills/opencli-usage/SKILL.md:17-19](). For a comprehensive catalog of adapter families, command references, and documentation pointers, see [Built-in Commands Reference](#3.1).

Sources: `cli-manifest.json:1-30](), [docs/adapters/index.md:7-27](), [README.md:36](), [skills/opencli-usage/SKILL.md:17-19]()

---

## 3.2 Output Formats and Options

OpenCLI implements a JSON-by-default agent contract where commands return structured JSON envelopes (`{ "ok": true, "data": ... }` or `{ "ok": false, "error": ... }`) [README.md:21-27](). When invoked interactively by humans in a TTY environment, output automatically renders into formatted tables via `cli-table3` [src/output.ts:6-65](), YAML, Markdown, CSV, or plain text [src/output.ts:31-41](). If standard output is not connected to a TTY, OpenCLI automatically downgrades formatting to the JSON contract unless explicitly overridden [src/output.test.ts:30-36]().

Title: Output Rendering Flow
```mermaid
graph TB
    Data["CommandResult"] --> FormatCheck{"FormatSelector<br/>[src/output.ts]"}
    FormatCheck -->|"-f json / Non-TTY"| JSON["JsonEnvelope<br/>[src/command-output.ts]"]
    FormatCheck -->|"-f table"| Table["CliTable<br/>[src/output.ts:43]"]
    FormatCheck -->|"-f yaml"| Yaml["YamlDump<br/>[src/output.ts:139]"]
    FormatCheck -->|"-f md"| Md["MarkdownTable<br/>[src/output.ts:101]"]
    FormatCheck -->|"-f csv"| Csv["CsvExport<br/>[src/output.ts:125]"]
    FormatCheck -->|"-f plain"| Plain["PlainText<br/>[src/output.ts:74]"]
```

Common command-line options include `--limit N`, verbose debugging (`-v`), and browser-specific parameters such as `--window`, `--site-session`, `--keep-tab`, and `--profile` [src/commanderAdapter.ts:56-64](). For details on the rendering implementation, format options, and TTY handling, see [Output Formats and Options](#3.2).

Sources: `[README.md:21-27](), [src/output.ts:6-145](), [src/output.test.ts:30-36](), [src/commanderAdapter.ts:56-64]()

---

## 3.3 Management Commands

Management and meta-commands allow users and AI agents to inspect system state, manage background daemon processes, configure Chrome profiles, and verify adapter integrity [skills/opencli-usage/SKILL.md:44-63](). Key management utilities include `opencli list` for capability discovery, `opencli doctor` for diagnosing daemon and browser extension connectivity, and `opencli daemon` controls for managing the local background bridge [skills/opencli-usage/SKILL.md:44-63]().

Additionally, commands like `opencli profile`, `opencli auth`, and `opencli adapter check/test/eject/reset` handle profile switching, authentication status checks, and local adapter overriding [skills/opencli-usage/SKILL.md:44-63](). For complete reference on management operations, shell completion, and update checks, see [Management Commands](#3.3).

Sources: `[skills/opencli-usage/SKILL.md:44-63]()

---

