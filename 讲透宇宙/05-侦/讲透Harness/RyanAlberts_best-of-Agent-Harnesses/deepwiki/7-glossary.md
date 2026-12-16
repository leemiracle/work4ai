<!-- source: DeepWiki mcp.deepwiki.com · repo RyanAlberts/best-of-Agent-Harnesses · page 7 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [attributes/RUBRIC.md](attributes/RUBRIC.md)
- [llms.txt](llms.txt)
- [scripts/generate.py](scripts/generate.py)

</details>



This page defines key terms used throughout the `best-of-Agent-Harnesses` repository and its generated artifacts. It aims to provide a clear understanding of the project's domain-specific language, linking concepts to their implementation in the codebase.

## Core Concepts

### Harness
An "agent harness" is the runtime environment that transforms a stateless AI model into an acting agent. It encompasses everything around the model's core loop, including tool management, approval mechanisms, context presentation, and failure recovery. The harness dictates what the model's thinking is allowed to interact with in the external world [README.md:26-30]().

### ACI (Agent-Computer Interface)
The Agent-Computer Interface refers to how tools and feedback are presented to an AI agent. Research, particularly the SWE-agent paper, has shown that the design of the ACI significantly impacts what a model can achieve, often more so than model upgrades themselves [README.md:30-30](). This highlights the importance of harness quality.

### Progressive Disclosure
This refers to a design principle where context, tools, or instructions are revealed to an agent in layers, starting with an index and providing details on demand. The goal is to control token usage and improve agent focus by presenting a "map, not encyclopedia" [scripts/generate.py:120-122](). This is a category of harnesses in the catalog.

### Adoption Surface
The "adoption surface" describes the complexity and capability trade-off of a harness. It ranges from "super simple" to "complex," indicating how much effort is required to integrate and use a harness versus the power it provides [llms.txt:7-7](). This concept is visualized in the `landscape.svg` chart [README.md:42-45]().

### Autonomy Tiers
Autonomy tiers classify how much unsupervised control a harness is designed to give an agent. This is a critical axis for understanding the operational risk and required oversight for a given harness. It's visualized in the `axes-grid.svg` chart [README.md:47-49]().

### Recovery Tiers
Recovery tiers describe what happens when an agent's run fails within a harness. This axis indicates the robustness and fault tolerance of the harness, ranging from simple crash handling to sophisticated retry logic and state persistence. It's visualized in the `axes-grid.svg` chart [README.md:47-49]().

### Headless ★
A "headless" project, marked with a ★, indicates that the harness is ready for automated, non-interactive operation. This is particularly relevant for agents that need to run without human intervention or a graphical user interface [README.md:48-49]().

### Durable ✱
A "durable" project, marked with a ✱, signifies that the harness is designed to survive crashes and maintain state across runs. This implies built-in mechanisms for persistence, checkpointing, or session recovery, crucial for long-running or critical agent tasks [README.md:48-49]().

### Graveyard
The "graveyard" is a curation queue for projects that are no longer actively maintained, have been deprecated, or are otherwise unsuitable for the main catalog. Projects in the graveyard are still tracked but are not prominently featured.

### Radar
The "radar" is a curation queue for newly discovered or emerging projects that are candidates for inclusion in the main catalog. Projects on the radar are under review and may eventually be promoted to the main list after evaluation.

### Deep Dive
A "deep dive" refers to the detailed, per-project research conducted for a subset of harnesses. This research is stored in JSON files within the `attributes/` directory and follows a specific `RUBRIC.md` schema. It covers aspects like `tooling_sandboxing`, `context_memory`, `lifecycle_hooks`, `prompt_optimization`, and `build_vs_buy` [attributes/RUBRIC.md:1-37]().

### Build vs. Buy Tiers
These tiers categorize harnesses based on their adoption model, reflecting the trade-off between control and operational overhead. There are three tiers [attributes/RUBRIC.md:93-107]():
*   **Tier 1: Build (Direct API orchestration)**: Projects are SDKs or primitive sets that require users to write and own the agent loop, offering maximum control.
*   **Tier 2: Blueprint (Agent blueprints & frameworks)**: Opinionated, self-hostable runtimes or frameworks where users configure blueprints and rules rather than writing the core loop.
*   **Tier 3: Managed (Managed infrastructure)**: The execution stack runs on a vendor platform, offering the fastest time to market with the least operational ownership.

### Skill Pack
A "skill pack" is a curated bundle of instructions and scripts (skills) that a coding agent can load on demand. These packs allow agents to acquire specific capabilities or working habits without carrying all instructions constantly, preventing context bloat [llms.txt:31-31]().

### MCP (Model Context Protocol)
The Model Context Protocol (MCP) is a standard or approach for agents to discover and interact with tools and context. The repository includes an MCP server that exposes the catalog to coding agents, allowing them to `recommend` or `pick_harness` [README.md:23-24, README.md:38-39]().

### Slug
A "slug" is a URL-friendly, lowercase string derived from a project's name or heading. It's used for generating file names, directory paths, and anchor links within the static site [scripts/generate.py:103-109]().

### TAG_RULES
`TAG_RULES` is a canonical vocabulary of tags used to categorize projects. It's defined as a list of tuples, where each tuple contains a tag name and a list of regular expressions. These rules are used by the `auto_tag` function to automatically assign tags to projects based on their description, axis, and labels [scripts/generate.py:38-61]().

### AXES
The term "AXES" refers to the various dimensions along which projects are evaluated and categorized. While not a single variable in the code, it encompasses the `axis` field in the `Project` dataclass and the deep-dive attributes like `tooling_sandboxing`, `context_memory`, `lifecycle_hooks`, `prompt_optimization`, and `build_vs_buy` [scripts/generate.py:20-20, attributes/RUBRIC.md:34-37]().

### ProjectRank
`ProjectRank` is a derived metric used to order and prioritize projects within the catalog. It's calculated based on various factors, including GitHub stars and relevance to harness concerns (environment, orchestration, lifecycle, guardrails) [README.md:34-35]().

## Code Entity to Concept Mapping

The following diagram illustrates how some of the natural language concepts map to specific code entities within the repository.

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Harness["Harness"]
        NL_ACI["ACI (Agent-Computer Interface)"]
        NL_ProgressiveDisclosure["Progressive Disclosure"]
        NL_AdoptionSurface["Adoption Surface"]
        NL_AutonomyTiers["Autonomy Tiers"]
        NL_RecoveryTiers["Recovery Tiers"]
        NL_Headless["Headless ★"]
        NL_Durable["Durable ✱"]
        NL_Graveyard["Graveyard"]
        NL_Radar["Radar"]
        NL_DeepDive["Deep Dive"]
        NL_BuildVsBuyTiers["Build vs. Buy Tiers"]
        NL_SkillPack["Skill Pack"]
        NL_MCP["MCP (Model Context Protocol)"]
        NL_Slug["Slug"]
        NL_TagRules["TAG_RULES"]
        NL_Axes["AXES"]
        NL_ProjectRank["ProjectRank"]
    end

    subgraph "Code Entity Space"
        CE_ProjectClass["scripts/generate.py::Project"]
        CE_README["README.md"]
        CE_Categories["scripts/generate.py::CATEGORIES"]
        CE_LandscapeSVG["assets/landscape.svg"]
        CE_AxesGridSVG["assets/axes-grid.svg"]
        CE_CurationQueue["curation-queue.json"]
        CE_AttributesDir["attributes/"]
        CE_RubricMD["attributes/RUBRIC.md"]
        CE_BuildVsBuyField["attributes/RUBRIC.md::build_vs_buy"]
        CE_LLMsTxt["llms.txt"]
        CE_MCPServer["mcp/server.py"]
        CE_SlugFunc["scripts/generate.py::slug()"]
        CE_TagRulesVar["scripts/generate.py::TAG_RULES"]
        CE_ProjectAxisField["scripts/generate.py::Project.axis"]
        CE_ProjectRankLogic["scripts/generate.py::(rank derivation)"]
    end

    NL_Harness --> CE_README
    NL_ACI --> CE_README
    NL_ProgressiveDisclosure --> CE_Categories
    NL_AdoptionSurface --> CE_LandscapeSVG
    NL_AutonomyTiers --> CE_AxesGridSVG
    NL_RecoveryTiers --> CE_AxesGridSVG
    NL_Headless --> CE_ProjectClass
    NL_Durable --> CE_ProjectClass
    NL_Graveyard --> CE_CurationQueue
    NL_Radar --> CE_CurationQueue
    NL_DeepDive --> CE_AttributesDir
    NL_DeepDive --> CE_RubricMD
    NL_BuildVsBuyTiers --> CE_BuildVsBuyField
    NL_SkillPack --> CE_LLMsTxt
    NL_MCP --> CE_MCPServer
    NL_Slug --> CE_SlugFunc
    NL_TagRules --> CE_TagRulesVar
    NL_Axes --> CE_ProjectAxisField
    NL_Axes --> CE_RubricMD
    NL_ProjectRank --> CE_ProjectRankLogic
```
Sources: [README.md:26-30](), [README.md:30-30](), [scripts/generate.py:120-122](), [llms.txt:7-7](), [README.md:42-45](), [README.md:47-49](), [README.md:48-49](), [attributes/RUBRIC.md:1-37](), [attributes/RUBRIC.md:93-107](), [llms.txt:31-31](), [README.md:23-24](), [README.md:38-39](), [scripts/generate.py:103-109](), [scripts/generate.py:38-61](), [scripts/generate.py:20-20](), [attributes/RUBRIC.md:34-37](), [README.md:34-35]()

## Detailed Term Explanations

### Project Dataclass
The `Project` dataclass [scripts/generate.py:15-25]() is the core data structure representing each agent harness in the catalog. It holds essential information such as `name`, `github_id`, `description`, `axis`, `oss` status, `labels`, `link_name`, and `extra_tags`. The `display_name` and `tags` properties are derived from these fields.

### TAG_RULES Implementation
The `TAG_RULES` variable [scripts/generate.py:38-61]() is a list of tuples, each defining a tag and the regular expressions used to identify it within a project's description and axis. The `auto_tag` function [scripts/generate.py:70-92]() iterates through these rules, applying them to a `Project` object to automatically generate a list of relevant tags. This ensures consistent categorization across the catalog.

### Slug Generation
The `slug` function [scripts/generate.py:103-109]() takes a string (typically a project name or heading) and converts it into a clean, lowercase, hyphen-separated string suitable for use in URLs and file names. This is crucial for maintaining consistent naming conventions across the generated static site and data files.

### Deep Dive Attributes Schema
The `attributes/RUBRIC.md` file [attributes/RUBRIC.md:1-114]() defines the schema for the deep-dive JSON files. Each file, named after a project's slug (e.g., `attributes/openclaw.json`), contains detailed ratings for specific axes: `tooling_sandboxing`, `context_memory`, `lifecycle_hooks`, `prompt_optimization`, and `build_vs_buy`. Each rating includes a `rating` value, a `detail` explanation, and an `evidence` URL. The `generate.py` script validates these files against the rubric during the build process.

#### Deep Dive Axes Rating Vocabularies
*   **`tooling_sandboxing`**: `strong | basic | none | unknown` [attributes/RUBRIC.md:34-56]()
*   **`context_memory`**: `strong | basic | none | unknown` [attributes/RUBRIC.md:59-67]()
*   **`lifecycle_hooks`**: `full | partial | none | unknown` [attributes/RUBRIC.md:69-82]()
*   **`prompt_optimization`**: `native | configurable | none | unknown` [attributes/RUBRIC.md:84-91]()
*   **`build_vs_buy`**: `tier: 1, label: build | tier: 2, label: blueprint | tier: 3, label: managed` [attributes/RUBRIC.md:93-107]()

### MCP Server Tools
The MCP server, implemented in `mcp/server.py`, exposes several tools for agents to interact with the catalog. These include `recommend`, `pick_harness`, `pick_infrastructure`, `compare`, `search_harnesses`, and `get_harness`. These tools allow agents to programmatically query and select harnesses based on their needs.

## Data Flow for Deep Dive Attributes

The following diagram illustrates the data flow for deep-dive attributes, from their definition in `RUBRIC.md` to their integration into `harnesses.json` and consumption by the MCP server.

```mermaid
graph TD
    A[attributes/RUBRIC.md] --> B{Schema Definition & Validation Rules}
    B --> C[attributes/<slug>.json files]
    C -- "Validated by" --> D[scripts/generate.py]
    D -- "Merges into" --> E[harnesses.json]
    E -- "Consumed by" --> F[mcp/server.py (MCP Server)]
    F -- "Exposes via tools" --> G[Agent Clients (e.g., recommend, pick_harness)]

    subgraph "Deep Dive Attributes"
        C -- "Example: tooling_sandboxing" --> C1[{"rating": "strong", "detail": "...", "evidence": "..."}]
        C -- "Example: build_vs_buy" --> C2[{"tier": 2, "label": "blueprint", "detail": "...", "evidence": "..."}]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style D fill:#afa,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#afa,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
```
Sources: [attributes/RUBRIC.md:1-114](), [scripts/generate.py:1-2582](), [mcp/server.py:1-657]() (conceptual, as specific lines for MCP server tools are not provided in the snippet, but the file is cited as the server implementation).