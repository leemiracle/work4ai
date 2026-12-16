<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/SkillNet · page 1 SkillNet Overview · fetched 2026-11-19 -->

# SkillNet Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/science.gif](images/science.gif)
- [reports/SkillNet_report.pdf](reports/SkillNet_report.pdf)
- [skillnet-ai/README.md](skillnet-ai/README.md)

</details>



This page introduces SkillNet as a platform: what it is, what problem it solves, and which components make up the system. It is the entry point for all other documentation.

- For terminology definitions (Skill, Skill Package, evaluation dimensions, relationship types), see [Key Concepts](#1.1).
- For a detailed breakdown of the system topology and credential model, see [System Architecture](#1.2).
- For the Python SDK reference, see [Python SDK](#3).
- For CLI command reference, see [CLI Reference](#4).

---

## What SkillNet Is

SkillNet is an open-source platform that treats AI agent capabilities as versioned, shareable packages — analogous to npm for JavaScript or pip for Python, but for agent skills. It provides a complete toolchain to **search**, **download**, **create**, **evaluate**, and **organize** skills.

The platform has three distinct layers:

| Layer | What it provides |
|:------|:-----------------|
| **Registry** | A hosted index of 150,000+ community skills, searchable by keyword or semantic vector match |
| **Toolchain** | A Python SDK (`skillnet_ai`) and CLI (`skillnet`) for all skill lifecycle operations |
| **Agent integration** | A lazy-loaded built-in skill for [OpenClaw](https://github.com/openclaw/openclaw) that exposes all operations to an autonomous agent |

Sources: [README.md:1-46]()

---

## Five Core Operations

Every access path — SDK, CLI, web UI, or agent — exposes the same five operations:

| Operation | Method | Credentials Required |
|:----------|:-------|:---------------------|
| Find skills by keyword or semantic query | `client.search()` / `skillnet search` | None |
| Download a skill package from GitHub | `client.download()` / `skillnet download` | None (public repos) |
| Generate a skill package from a source | `client.create()` / `skillnet create` | `API_KEY` |
| Score a skill on 5 quality dimensions | `client.evaluate()` / `skillnet evaluate` | `API_KEY` |
| Discover relationships between skills | `client.analyze()` / `skillnet analyze` | `API_KEY` |

Search and download are free public operations. Create, evaluate, and analyze make calls to an OpenAI-compatible LLM using your `API_KEY`.

Sources: [README.md:36-46](), [skillnet-ai/README.md:44-52]()

---

## Access Paths

**Diagram: Four access paths and their code entry points**

```mermaid
graph TB
    subgraph "Access Points"
        WEB["skillnet.openkg.cn\n(Web UI)"]
        CLI["skillnet CLI\ncli.py (typer + rich)"]
        SDK["skillnet_ai.SkillNetClient\nclient.py"]
        AGENT["OpenClaw Agent\nskills/skillnet/"]
    end

    subgraph "SkillNet Backend"
        RESTAPI["GET /v1/search\napi-skillnet.openkg.cn"]
        REGISTRY["Skill Registry\n150,000+ skills"]
        VECIDX["Vector Index"]
    end

    subgraph "Client-Side External Services"
        LLM["OpenAI-compatible LLM\nAPI_KEY required"]
        GITHUB["GitHub API\nraw.githubusercontent.com"]
        LOCAL["Local Filesystem\nskill packages"]
    end

    WEB --> RESTAPI
    CLI -->|"delegates to"| SDK
    AGENT --> SDK
    SDK -->|"search / download"| RESTAPI
    RESTAPI --> REGISTRY
    RESTAPI --> VECIDX
    SDK -->|"create / evaluate / analyze"| LLM
    SDK -->|"download / create github_url"| GITHUB
    SDK -->|"reads / writes"| LOCAL
```

Sources: [README.md:62-96](), [skillnet-ai/README.md:19-37]()

---

## `skillnet_ai` Package Structure

The `skillnet_ai` package is organized as a facade (`SkillNetClient`) over five dedicated sub-components. Each method on the client delegates entirely to its corresponding component.

**Diagram: `SkillNetClient` facade and its sub-components**

```mermaid
graph TD
    subgraph "skillnet_ai (src/)"
        CLIENT["SkillNetClient\nclient.py"]

        SEARCHER["SkillNetSearcher\nsearcher.py\nHTTP to REST API"]
        DOWNLOADER["SkillDownloader\ndownloader.py\nGitHub subdirectory fetch"]
        CREATOR["SkillCreator\ncreator.py\nLLM-driven generation"]
        EVALUATOR["SkillEvaluator\nevaluator.py\nLLM-driven quality scoring"]
        ANALYZER["SkillRelationshipAnalyzer\nanalyzer.py\nLLM-driven graph discovery"]

        PROMPTS["prompts.py\n7 prompt templates"]
        MODELS["models.py\nSkillModel / MetaModel\nSearchResponse (Pydantic)"]
        ERROR["SkillNetError\ncustom exception"]
    end

    CLIENT -->|"search()"| SEARCHER
    CLIENT -->|"download()"| DOWNLOADER
    CLIENT -->|"create()"| CREATOR
    CLIENT -->|"evaluate()"| EVALUATOR
    CLIENT -->|"analyze()"| ANALYZER
    CLIENT -.->|"raises"| ERROR

    CREATOR --> PROMPTS
    EVALUATOR --> PROMPTS
    ANALYZER --> PROMPTS
    SEARCHER -->|"parses into"| MODELS
```

Sources: [skillnet-ai/README.md:55-162](), [README.md:150-225]()

---

## Skill Package Format

Every skill — whether downloaded from the registry or created by `client.create()` — lands on disk in a standardized directory layout:

```
skill-name/
├── SKILL.md          # [Required] YAML frontmatter metadata + Markdown instructions
├── scripts/          # [Optional] Executable Python or Bash scripts
├── references/       # [Optional] Static docs, API specs, schemas
└── assets/           # [Optional] Templates, icons, examples
```

`SKILL.md` is the authoritative source for a skill's identity: its name, description, category, and usage instructions. All other directories are optional. For the full specification, see [Skill Package Format](#6).

Sources: [skillnet-ai/README.md:261-272](), [README.md:24]()

---

## Skill Creation Pipeline

`client.create()` accepts four distinct input types and normalizes them all into the same skill package output. Input type is auto-detected based on which parameter is provided.

**Diagram: `SkillCreator` input-to-output pipeline**

```mermaid
flowchart LR
    subgraph "Input Sources"
        T["trajectory_content\nconversation logs"]
        G["github_url\nGitHub repository"]
        O["office_file\nPDF / PPT / Word"]
        P["prompt\nnatural language"]
    end

    subgraph "SkillCreator (creator.py)"
        AUTO["Auto-detect input_type\ngithub > trajectory > office > prompt"]
        GHF["_GitHubFetcher\nREADME + file tree + code"]
        PCA["_PythonCodeAnalyzer\nAST class/function extraction"]
        OR["_OfficeReader\nPyPDF2 / python-docx / python-pptx"]
        LLM_CALL["_get_llm_response()\nOpenAI-compatible API"]
        PARSER["_save_skill_files()\nparse FILE: blocks -> disk"]
    end

    subgraph "Output: Skill Package"
        SKILLMD["SKILL.md"]
        SCRIPTS["scripts/"]
        REFS["references/"]
        ASSETS["assets/"]
    end

    T --> AUTO
    G --> AUTO
    O --> AUTO
    P --> AUTO

    AUTO -->|"github mode"| GHF
    GHF --> PCA
    AUTO -->|"office mode"| OR

    GHF & PCA & OR & AUTO --> LLM_CALL
    LLM_CALL --> PARSER
    PARSER --> SKILLMD & SCRIPTS & REFS & ASSETS
```

Sources: [README.md:188-202](), [skillnet-ai/README.md:113-130]()

---

## Evaluation Dimensions

`client.evaluate()` scores a skill on five dimensions using an LLM. Each dimension returns a `level` and a `reason` string.

| Dimension | What it measures |
|:----------|:-----------------|
| `safety` | Absence of destructive or harmful operations |
| `completeness` | Coverage of the skill's stated purpose |
| `executability` | Whether scripts can actually be run |
| `maintainability` | Code clarity, documentation quality |
| `cost_awareness` | Awareness of API or compute costs |

A `"Poor"` safety rating is treated as a blocking signal — the skill should not be used.

Sources: [README.md:207-213](), [skillnet-ai/README.md:131-147]()

---

## Skill Graph (Relationship Analysis)

`client.analyze()` operates over a local directory of skill packages. It reads each `SKILL.md`, constructs a batch LLM prompt, and produces a typed edge list describing inter-skill relationships.

Four relationship types are detected:

| Type | Meaning |
|:-----|:--------|
| `similar_to` | Functionally interchangeable skills |
| `belong_to` | Hierarchical or categorical grouping |
| `compose_with` | Frequently used together in a pipeline |
| `depend_on` | One skill requires another to function |

Results are returned as a list of `{source, target, type, reason}` dicts and written to `relationships.json` in the skills directory (unless `save_to_file=False`).

Sources: [README.md:215-225](), [skillnet-ai/README.md:149-162]()

---

## OpenClaw Integration

SkillNet ships as a built-in, lazy-loaded skill for the OpenClaw agent framework. The skill source lives at `skills/skillnet/`. Once installed, the agent autonomously invokes search, create, evaluate, and analyze operations without user intervention.

The same three credential variables (`API_KEY`, `BASE_URL`, `GITHUB_TOKEN`) apply; they can be pre-configured in `openclaw.json` so the agent never prompts for them interactively.

Sources: [README.md:343-413]()

---

## Related Pages

| Topic | Page |
|:------|:-----|
| Terminology: Skill, Skill Package, evaluation dimensions, relationship types | [Key Concepts](#1.1) |
| System topology, credential model, backend services | [System Architecture](#1.2) |
| Installation and first search | [Getting Started](#2) |
| `SkillNetClient` full method reference | [Python SDK](#3) |
| CLI subcommand reference | [CLI Reference](#4) |
| REST API endpoint reference | [REST API Reference](#5) |
| Skill package on-disk specification | [Skill Package Format](#6) |
| Internal architecture of each sub-component | [SDK Internals](#8) |

---

