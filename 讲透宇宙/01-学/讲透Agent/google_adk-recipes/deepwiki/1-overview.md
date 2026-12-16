<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-recipes · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/review-rules.md](.github/review-rules.md)
- [.github/schemas/plugin-schema.json](.github/schemas/plugin-schema.json)
- [docs/recipe-checklist.md](docs/recipe-checklist.md)
- [docs/recipe-handbook/README.md](docs/recipe-handbook/README.md)
- [docs/recipe-handbook/anatomy.md](docs/recipe-handbook/anatomy.md)
- [docs/recipe-handbook/manifest.md](docs/recipe-handbook/manifest.md)
- [docs/recipe-handbook/plugins.md](docs/recipe-handbook/plugins.md)
- [docs/recipe-handbook/skills-catalog.md](docs/recipe-handbook/skills-catalog.md)
- [docs/recipe-handbook/troubleshooting.md](docs/recipe-handbook/troubleshooting.md)
- [tools/affected_recipes.py](tools/affected_recipes.py)
- [tools/tests/test_affected_recipes.py](tools/tests/test_affected_recipes.py)
- [tools/tests/test_validate.py](tools/tests/test_validate.py)

</details>



`adk-recipes` is a multi-language catalog of runnable agent examples built on top of the Agent Development Kit (ADK) [README.md:1-14](). It provides developers with ready-to-use patterns ranging from small, focused architectural building blocks to comprehensive industry workflows across Python, TypeScript, Go, Java, and Kotlin. 

This page serves as a high-level parent reference for the repository layout, architectural concepts, and navigation links. Note that legacy top-level language trees (such as standalone root `python/`, `java/`, `go/`, and `typescript/` trees) have been retired and removed in favor of namespaced structures under `core/`, `contrib/`, and `plugins/` [docs/recipe-handbook/anatomy.md:9-18]().

For installation, environment setup, and execution commands, see [Getting Started & Running a Recipe](#1.1). For details on repository layout rules, CODEOWNERS routing, and contribution workflows, see [Repository Organization & Recipe Lifecycle](#1.2). For language-specific standards, build configurations, and lint rules, see [Language Handbooks](#1.3).

Sources: [README.md:1-14](), [docs/recipe-handbook/anatomy.md:9-18]()

---

## Repository Layout and Architecture

The repository separates canonical patterns, community contributions, vertical plugins, assistant scaffolding skills, and validation tooling into distinct top-level directories.

Title: Repository Directory Layout to Code Entities
```mermaid
graph TD
    Root["Repository Root"] --> Core["core/"]
    Root --> Contrib["contrib/"]
    Root --> Plugins["plugins/"]
    Root --> Agents[".agents/skills/"]
    Root --> Github[".github/"]
    Root --> Tools["tools/"]

    Core --> CoreLang["core/<language>/<name>/"]
    Contrib --> ContribLang["contrib/<language>/<name>/"]
    Plugins --> PluginSpec["plugins/<plugin-name>/plugin.json"]
    Plugins --> PluginLegacy["plugins/<vertical>/<solution>/manifest.yaml"]
    
    Agents --> SkillPrep["prepare-python-recipe"]
    Agents --> SkillScaffold["scaffold-python-recipe"]
    
    Tools --> ToolValidate["tools/validate.py"]
    Tools --> ToolAffected["tools/affected_recipes.py"]
```
Sources: [docs/recipe-handbook/anatomy.md:9-18](), [docs/recipe-handbook/skills-catalog.md:68-175](), [tools/affected_recipes.py:10-20]()

The codebase contains the following core directories:
- `core/`: Curated canonical patterns (e.g., `core/python/`, `core/go/`) providing robust architectural reference implementations [docs/recipe-handbook/anatomy.md:13]().
- `contrib/`: Community-contributed recipes (`contrib/<lang>/<name>`) that must include a root `Dockerfile` and `deployable: true` in their manifests [docs/recipe-handbook/anatomy.md:14](), [docs/recipe-handbook/manifest.md:39]().
- `plugins/`: Agent Plugins v1.0.0 (`plugin.json` with nested `skills/`) and legacy vertical solutions (`plugins/<vertical>/<solution>/manifest.yaml`) [docs/recipe-handbook/anatomy.md:15-17](), [docs/recipe-handbook/plugins.md:13-47]().
- `.agents/skills/`: Assistant-driven repo skills (`SKILL.md`) used to scaffold, align, extract environment variables, and test recipes [docs/recipe-handbook/skills-catalog.md:3-8]().
- `.github/`: CI/CD workflows, schemas (`.github/schemas/`), and policy configurations (`.github/policy.yml`) [tools/affected_recipes.py:45](), [.github/schemas/plugin-schema.json:1-103]()
- `tools/`: Python validation engines (`tools/validate.py`), structure checkers, and affected-recipe calculators (`tools/affected_recipes.py`) [tools/affected_recipes.py:3-10](), [tools/tests/test_validate.py:1-12]()

Sources: [docs/recipe-handbook/anatomy.md:9-33](), [docs/recipe-handbook/skills-catalog.md:3-8](), [tools/affected_recipes.py:3-20](), [tools/tests/test_validate.py:1-12]()

---

## Key Concepts and Terminology

Understanding the core definitions used across `adk-recipes` ensures consistent navigation and adherence to repository policies:

Title: Natural Language Space to Code Entity Mapping
```mermaid
graph LR
    NL1["Recipe Concept"] --> CE1["manifest.yaml & agent.py"]
    NL2["Repo Skill"] --> CE2[".agents/skills/"]
    NL3["Validation Engine"] --> CE3["tools/validate.py"]
    NL4["Policy Enforcement"] --> CE4[".github/policy.yml"]
```
Sources: [docs/recipe-handbook/README.md:57-83](), [tools/tests/test_validate.py:1-12]()

- **Recipe**: A runnable agent example or importable agent module located under `core/`, `contrib/`, or `plugins/` [docs/recipe-handbook/README.md:59-61]().
- **Repo Skill**: Pre-loaded instruction sets (`.agents/skills/SKILL.md`) that assist coding assistants in preparing and validating recipes; repo skills build the repository and are never shipped to users [docs/recipe-handbook/README.md:62-66]().
- **Plugin**: Solutions packaged under `plugins/` conforming to Agent Plugins v1.0.0 or legacy vertical layouts, shipped directly to users [docs/recipe-handbook/README.md:67-70](), [docs/recipe-handbook/plugins.md:13-47]().
- **`manifest.yaml`**: Metadata declaration file required at the root of every recipe, specifying `type`, `language`, `status`, `description`, and `ownership` (`team` and `poc`) [docs/recipe-handbook/manifest.md:3-40]().
- **Runnability Test**: A smoke test located at `tests/test_runnability.py` that imports the agent module and asserts `root_agent is not None` [docs/recipe-handbook/README.md:73-75]().

Sources: [docs/recipe-handbook/README.md:57-83](), [docs/recipe-handbook/manifest.md:3-40](), [docs/recipe-handbook/plugins.md:13-47]()

---

## Child Pages

For detailed guidance, proceed to the child sections:
- [Getting Started & Running a Recipe](#1.1) — Prerequisites, SDK installation, `.env.example` configuration, execution commands (`adk run` / `adk web`), Makefiles, `uv` tooling, and troubleshooting errors.
- [Repository Organization & Recipe Lifecycle](#1.2) — Rules governing `core/`, `contrib/`, and `plugins/`, CODEOWNERS routing, frozen paths, recipe proposal intake, deprecation processes, and contribution flows.
- [Language Handbooks](#1.3) — Language-specific conventions from `docs/recipe-handbook/languages/`: Python, Java, Kotlin, Go, and TypeScript build files, lint configurations, and environment variable rules.

Sources: [README.md:30-48](), [docs/recipe-handbook/README.md:25-56]()

---

