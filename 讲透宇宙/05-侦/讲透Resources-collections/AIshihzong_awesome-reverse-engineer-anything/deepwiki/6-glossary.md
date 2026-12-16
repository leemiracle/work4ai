<!-- source: DeepWiki mcp.deepwiki.com · repo AIshihzong/awesome-reverse-engineer-anything · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/is-it-rea.md](docs/is-it-rea.md)
- [docs/what-is-rea.md](docs/what-is-rea.md)
- [scripts/align_tables.py](scripts/align_tables.py)
- [scripts/validate_list.py](scripts/validate_list.py)

</details>



## Purpose and Scope

This page defines the core terminology, technical components, auditing taxonomies, and automation structures used across the `awesome-reverse-engineer-anything` repository. It bridges natural language descriptions, external reverse-engineering tools, and the internal codebase symbols (such as Python classes, validation rules, and document pairs) implemented to maintain catalog integrity.

Sources: [README.md:1-63](), [scripts/validate_list.py:1-49](), [docs/is-it-rea.md:1-36]()

---

## Core Definitions and Concepts

* **`REA`**: Short for **Reverse Engineer Anything**, specifically pointing to [morluto/rea](https://github.com/morluto/rea), an open-source Model Context Protocol (MCP) server and command-line interface (`rea-agents`) [README.md:25, docs/what-is-rea.md:11]. It allows AI coding agents to interact with native binaries, Electron applications, .NET assemblies, Android APKs, and firmware without source code [README.md:25]. In catalog taxonomies, it also designates the broader wave of agent-driven reverse engineering [README.md:27].
* **`rea-agents`**: The official npm package distribution for the REA CLI and MCP integration tools, installed and registered via commands like `npx rea-agents setup` [docs/what-is-rea.md:19].
* **`MCP` (Model Context Protocol)**: The underlying protocol standard utilized by REA and advanced coding assistants to communicate securely with external analysis tools and environment context [README.md:25].
* **`AI-RE`**: A classification tag applied when a project uses AI-assisted reverse engineering tools other than REA (such as raw Claude Code or Codex sessions paired directly with Ghidra or IDA MCP servers), or when no explicit tool is documented [README.md:32].
* **`Rebuild`**: A catalog tag denoting clean-room software rewrites or reimplementations performed without reverse-engineering evidence or underlying binary analysis [README.md:33].
* **`Claim?`**: A tag assigned to entries whose utilization of REA or AI-assisted reverse engineering remains unverified by source repositories or primary documentation [README.md:34].
* **`Manual RE`**: A classification tag for traditional, human-driven reverse engineering efforts carried out without AI agent automation or generative tooling [README.md:49].

Sources: [README.md:25-34](), [docs/what-is-rea.md:11-19]()

---

## Verification and Testbed Metrics

* **`Confirmed` / `Partial` / `Not Verified` / `Not REA`**: Result categories maintained in the audit ledger (`docs/is-it-rea.md`) [docs/is-it-rea.md:9-15]. A `Confirmed` status means the target repository's README, agent configuration files (`AGENTS.md`, `CLAUDE.md`), or official showcases explicitly state that REA was utilized [docs/is-it-rea.md:11]. `Partial` indicates REA was employed for isolated sub-tasks [docs/is-it-rea.md:12].
* **`rea-lab`**: An empirical controlled-test repository (`pablodiazjorge/rea-lab`) featuring 482 preregistered Claude Code runs used to evaluate whether REA improves agent solve rates [docs/is-it-rea.md:16].
* **`leanrea`**: A comparative evaluation testbed (`aicodeking/leanrea`) containing 36 runs designed to measure the cost and effectiveness of plain CLI skills versus full REA workflows [docs/is-it-rea.md:16].

Sources: [docs/is-it-rea.md:9-16]()

---

## Catalog and Architectural Mapping

* **`by-app`**: A specialized cross-reference index (`docs/by-app.md` and `docs/by-app.zh-CN.md`) mapping proprietary or closed-source applications to their corresponding open-source replacement projects, recording licensing data and project status [README.md:44, scripts/validate_list.py:42].
* **`doc pairs`**: Designated tuples of bilingual markdown files (e.g., English and Chinese documentation pages like `docs/x-posts.md` and `docs/x-posts.zh-CN.md`) enforced for structural parity and parallel link distribution via `DOC_PAIRS` in `scripts/validate_list.py` [scripts/validate_list.py:47-52].
* **`Ghidra` / `IDA` / `JADX` / `Hopper`**: Commercial or open-source binary decompilers and static analysis suites that REA orchestrates in the background; REA itself does not decompile binaries natively, but aggregates outputs from these engines as agent evidence [README.md:25, docs/what-is-rea.md:15].

Sources: [README.md:25](), [docs/what-is-rea.md:15](), [scripts/validate_list.py:42-52]()

---

## Tooling and Automation Terminology

* **`validate_list.py`**: The core Python validation script (`scripts/validate_list.py`) that checks the repository against rules specified in `CONTRIBUTING.md`, validating tag vocabularies, license declarations, documentation parity, anchor links, and mirror/fork exclusions [scripts/validate_list.py:1-23].
* **`align_tables.py`**: A formatting utility script (`scripts/align_tables.py`) that standardizes Markdown table delimiters and cell padding to satisfy strict linting rules [scripts/align_tables.py:4-14].
* **`Entry`**: A Python data parsing class defined in `scripts/validate_list.py` (`Entry`) that captures individual markdown list items with attributes including `file`, `line_no`, `name`, `url`, `text`, `section`, `tags`, and `has_license` [scripts/validate_list.py:171-180].
* **`lychee`**: An external link-checking engine integrated through GitHub Actions workflows and configuration files (`lychee.toml`) to scan and verify URL integrity across documentation [Wiki Table of Contents: 4.3].

Sources: [scripts/validate_list.py:1-23](), [scripts/align_tables.py:4-14](), [scripts/validate_list.py:171-180]()

---

## Natural Language Space to Code Entity Space Mappings

### Diagram 1: Parsing Natural Language Tags into the `Entry` Data Model

```mermaid
graph TD
    NaturalLanguageTag["NaturalLanguageTag('REA', 'AI-RE', 'Rebuild')"] --> MarkdownTableLine["MarkdownTableLine('| Project | Tag | Note |')"]
    MarkdownTableLine --> parse_file["scripts/validate_list.py:parse_file"]
    parse_file --> EntryClass["scripts/validate_list.py:Entry"]
    EntryClass --> SectionCheck["scripts/validate_list.py:CASE_SECTIONS"]
    SectionCheck --> ValidationPipeline["scripts/validate_list.py:validate_list"]
```

Sources: [scripts/validate_list.py:55-62](), [scripts/validate_list.py:79-92](), [scripts/validate_list.py:171-195]()

### Diagram 2: Bilingual Documentation Parity and `DOC_PAIRS` Integration

```mermaid
graph TD
    EnglishDoc["EnglishDocument('docs/x-posts.md')"] --> normalise_link["scripts/validate_list.py:normalise_link"]
    ChineseDoc["ChineseDocument('docs/x-posts.zh-CN.md')"] --> normalise_link
    normalise_link --> DOC_PAIRS["scripts/validate_list.py:DOC_PAIRS"]
    DOC_PAIRS --> ParityCheck["ParityValidationLogic"]
    ParityCheck --> LinkResolution["scripts/validate_list.py:all_links"]
```

Sources: [scripts/validate_list.py:47-52](), [scripts/validate_list.py:150-168]()