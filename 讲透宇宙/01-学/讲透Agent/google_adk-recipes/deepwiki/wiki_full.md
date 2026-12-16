# Page: Overview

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

# Page: Getting Started & Running a Recipe

# Getting Started & Running a Recipe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check_env_vars_go.py](.github/scripts/check_env_vars_go.py)
- [.github/scripts/check_env_vars_typescript.py](.github/scripts/check_env_vars_typescript.py)
- [.github/scripts/check_recipe_pom.py](.github/scripts/check_recipe_pom.py)
- [.github/scripts/tests/test_check_env_vars_go.py](.github/scripts/tests/test_check_env_vars_go.py)
- [.github/scripts/tests/test_check_env_vars_typescript.py](.github/scripts/tests/test_check_env_vars_typescript.py)
- [contrib/python/brand-aligned-presentations/README.md](contrib/python/brand-aligned-presentations/README.md)
- [contrib/python/financial-advisor/README.md](contrib/python/financial-advisor/README.md)
- [contrib/python/multiformat-hybrid-rag/README.md](contrib/python/multiformat-hybrid-rag/README.md)
- [contrib/python/on-brand-genmedia/README.md](contrib/python/on-brand-genmedia/README.md)
- [core/python/cross-session-memory/README.md](core/python/cross-session-memory/README.md)
- [core/python/deep-search/README.md](core/python/deep-search/README.md)
- [core/python/oauth-user-consent-flow/README.md](core/python/oauth-user-consent-flow/README.md)
- [core/python/safety-plugins/README.md](core/python/safety-plugins/README.md)
- [docs/recipe-checklist.md](docs/recipe-checklist.md)
- [docs/recipe-handbook/README.md](docs/recipe-handbook/README.md)
- [docs/recipe-handbook/anatomy.md](docs/recipe-handbook/anatomy.md)
- [docs/recipe-handbook/manifest.md](docs/recipe-handbook/manifest.md)
- [docs/recipe-handbook/skills-catalog.md](docs/recipe-handbook/skills-catalog.md)
- [docs/recipe-handbook/troubleshooting.md](docs/recipe-handbook/troubleshooting.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



### Purpose and Scope
This page provides comprehensive instructions for setting up your local environment, installing language-specific Agent Development Kit (ADK) SDKs, configuring environment variables via `.env.example`, launching recipes using `adk run` or `adk web` (or language-specific build systems), utilizing Makefiles, leveraging modern `uv` tooling, and resolving failures using the repository's structured diagnostic tooling (`tools/ci_message.py`).

Sources: [pyproject.toml:1-56](), [docs/recipe-handbook/troubleshooting.md:1-75](), [core/python/deep-search/README.md:33-120]()

---

## 1. Prerequisites & Modern Tooling (`uv`)

Before executing any recipe, you must install the appropriate Agent Development Kit (ADK) SDK and tooling. The repository uses `uv` as the fast Python package manager and runner, pinned via `pyproject.toml` [pyproject.toml:53-56]() and `uv.lock` [uv.lock:1-10]().

### Supported Runtimes and Package Managers
* **Python**: Requires Python 3.11+ [pyproject.toml:4](), `uv` package manager [core/python/deep-search/README.md:39-42](), and the ADK Python SDK.
* **Go / Java / Kotlin / TypeScript**: Language-specific runtimes (Go, JDK 17+ enforced via `check_recipe_pom.py` [.github/scripts/check_recipe_pom.py:68-69](), Node.js [core/python/deep-search/README.md:38]()).

```mermaid
graph TD
    subgraph "Natural Language Space: Tooling"
      A["PythonEnvironment"] --> B["UvPackageManager"]
      C["JavaEnvironment"] --> D["MavenOrGradleBuildTool"]
    end
    subgraph "Code Entity Space: Config And Lock"
      B --> E["pyproject.toml"]
      E --> F["uv.lock"]
      D --> G["pom.xml"]
    end
    style A stroke:#333,stroke-width:2px
    style E stroke:#333,stroke-width:2px
```
*Title: Natural Language to Code Entity: Tooling & Lockfile Management*

Sources: [pyproject.toml:1-56](), [uv.lock:1-40](), [.github/scripts/check_recipe_pom.py:68-69]()

---

## 2. Configuration & `.env.example` Enforcement

Recipes interacting with external APIs, databases, or Vertex AI require environment variables. Every compliant recipe provides an `.env.example` file declaring expected keys. Environment variable checkers (such as `.github/scripts/check_env_vars_typescript.py` [.github/scripts/check_env_vars_typescript.py:14-35]() and Python equivalents) validate that all environment variable reads are properly declared.

### Configuration Workflow
1. Navigate to the recipe directory (e.g., `cd core/python/deep-search` [core/python/deep-search/README.md:83-86]()).
2. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
3. Populate required values (API keys, project IDs, locations) inside `.env`.

If your code attempts to read an environment variable that is missing from `.env.example`, validation scripts and CI checks will reject the code with a diagnostic error [docs/recipe-handbook/troubleshooting.md:51-53]().

```mermaid
graph TD
    subgraph "Natural Language Space: Configuration"
      X["EnvironmentSetup"] --> Y["ExampleTemplateFile"]
    end
    subgraph "Code Entity Space: Implementation"
      Y --> Z[".env.example"]
      Z --> W[".env"]
    end
    style X stroke:#333,stroke-width:2px
    style Z stroke:#333,stroke-width:2px
```
*Title: Natural Language to Code Entity: Environment Configuration*

Sources: [.github/scripts/check_env_vars_typescript.py:14-35](), [core/python/deep-search/README.md:83-112](), [docs/recipe-handbook/troubleshooting.md:51-53]()

---

## 3. Execution Modes (`adk run` / `adk web` / Makefiles)

Once dependencies are synchronized via `uv` or package managers and environment variables are configured, recipes can be executed using the ADK command-line interface, local web servers, or language build targets.

### Execution Approaches
* **CLI Run**: Execute an agent interactively via terminal using `adk run .`.
* **Web UI Run**: Launch the local ADK developer interface via `adk web`, starting a local server wrapping the agent graph for tracing and multimodal testing.
* **Makefile Targets**: Many recipes include automation. For example, running `make install && make dev` [core/python/deep-search/README.md:98-100]() installs dependencies and boots the full-stack development servers.

Sources: [core/python/deep-search/README.md:63-118](), [docs/recipe-checklist.md:113-120]()

---

## 4. Troubleshooting & Diagnostic Architecture

When validation checks or execution gates fail, the repository utilizes structured diagnostic reporting documented in `docs/recipe-handbook/troubleshooting.md` [docs/recipe-handbook/troubleshooting.md:1-75]().

### Diagnostic Structure
User-facing validation errors and checker failures are structured to provide immediate remediation guidance:
* `what`: The specific file, field, or value failing validation.
* `why`: The underlying rule provenance explaining why the check exists.
* `how`: Concrete, actionable remediation commands or steps.
* `doc`: Reference anchor pointing into the troubleshooting handbook.

Sources: [docs/recipe-handbook/troubleshooting.md:1-75](), [pyproject.toml:17-18]()

---

# Page: Repository Organization & Recipe Lifecycle

# Repository Organization & Recipe Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/review-gate-config.yml](.github/review-gate-config.yml)
- [.github/scripts/recipe_deprecator.py](.github/scripts/recipe_deprecator.py)
- [.github/scripts/review_gate.py](.github/scripts/review_gate.py)
- [.github/scripts/tests/test_recipe_deprecator.py](.github/scripts/tests/test_recipe_deprecator.py)
- [.github/scripts/tests/test_review_gate.py](.github/scripts/tests/test_review_gate.py)
- [.github/workflows/recipe-deprecator.yml](.github/workflows/recipe-deprecator.yml)
- [.github/workflows/review-gate.yml](.github/workflows/review-gate.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/recipe-checklist.md](docs/recipe-checklist.md)
- [docs/recipe-handbook/README.md](docs/recipe-handbook/README.md)
- [docs/recipe-handbook/anatomy.md](docs/recipe-handbook/anatomy.md)
- [docs/recipe-handbook/manifest.md](docs/recipe-handbook/manifest.md)
- [docs/recipe-handbook/skills-catalog.md](docs/recipe-handbook/skills-catalog.md)
- [docs/recipe-handbook/troubleshooting.md](docs/recipe-handbook/troubleshooting.md)

</details>



## Purpose and Scope
This page documents the structural organization of the `adk-recipes` repository and defines the lifecycle of a recipe from initial proposal to community contribution, automated validation, code review routing, and eventual archival or retirement. It covers the division between canonical patterns (`core/`), community contributions (`contrib/`), and vertical plugins (`plugins/`), alongside retired legacy trees, frozen path enforcement, CODEOWNERS routing, and automated deprecation pipelines.

Sources:
- `docs/recipe-handbook/README.md:57-83`
- `docs/recipe-handbook/anatomy.md:9-34`

---

## 1. Directory Organization: `core/`, `contrib/`, and `plugins/`

The codebase partitions agent implementations, domain-vertical solutions, and repository tooling across distinct top-level directories according to curation standards, maintenance responsibility, and user utility:

- **`core/`**: Curated canonical patterns maintained directly by core maintainers. These recipes teach single, focused architectural patterns (e.g., OAuth flows, session memory management, guardrails, and RAG patterns) [docs/recipe-handbook/anatomy.md:13-14] and require an `AGENTS.md` file designed for coding assistants [docs/recipe-handbook/anatomy.md:25].
- **`contrib/`**: Community-contributed recipes that provide broader, self-contained examples for specific industry workflows or use cases [docs/recipe-handbook/anatomy.md:14]. All external contributions are submitted here [docs/recipe-handbook/README.md:3].
- **`plugins/`**: Agent Plugins v1.0.0 packages containing a `plugin.json` descriptor and nested `skills/<skill-name>/SKILL.md` instructions, or domain-vertical solution plugins (`plugins/<vertical>/<solution>/`) [docs/recipe-handbook/anatomy.md:15-17].
- **`.agents/`**: Repository assistant skills (`.agents/skills/`) that scaffold, align, and harden recipes, distinct from user-facing plugins [docs/recipe-handbook/skills-catalog.md:3-12].
- **`tools/`**: Validation scripts (`tools/validate.py`) and checkers [docs/recipe-handbook/troubleshooting.md:96].

```mermaid
graph TD
    Root["adk-recipes Root"] --> Core["core/ (Canonical Patterns)"]
    Root --> Contrib["contrib/ (Community Recipes)"]
    Root --> Plugins["plugins/ (Agent Plugins & Verticals)"]
    Root --> Agents["agents/skills/ (Repo Automation)"]
    Root --> Tools["tools/ (Validation Suite)"]

    Core --> CorePy["core/python/"]
    Contrib --> ContribPy["contrib/python/"]
    Plugins --> PluginsRetail["plugins/retail/"]
    Tools --> ValidatePy["tools/validate.py"]

    subgraph "Code Entity Space"
      CorePy
      ContribPy
      PluginsRetail
      ValidatePy
    end
```

Sources:
- `docs/recipe-handbook/README.md:57-83`
- `docs/recipe-handbook/anatomy.md:9-34`
- `docs/recipe-handbook/skills-catalog.md:3-12`

---

## 2. Retired Legacy Trees and Frozen Paths

Older top-level language trees (such as legacy `java/`, `typescript/`, `go/`, and `python/` agent directories) have been retired and removed. They are replaced by unified language paths under `core/`, `contrib/`, and `plugins/` [docs/recipe-handbook/anatomy.md:9-18]. 

- **Frozen Status**: Pull requests that add or modify files under retired legacy directories trigger automated CI validation failures [docs/recipe-handbook/troubleshooting.md:32].
- **Migration Target**: Contributors maintaining legacy implementations must migrate them to `contrib/<language>/<name>` following modern schema and validation requirements [docs/recipe-handbook/README.md:41-44].

```mermaid
graph TD
    LegacyPath["Legacy/Retired Top-Level Path"] -->|CI Validation Fails| RejectPR["Reject Modification"]
    ActiveContrib["contrib/<language>/<name>"] -->|Active CI Pipeline| AcceptContrib["Accept & Validate"]
    ActiveCore["core/<language>/<name>"] -->|Active CI Pipeline| AcceptCore["Accept & Validate"]

    subgraph "Code Entity Space"
      LegacyPath
      ActiveContrib
      ActiveCore
    end
```

Sources:
- `docs/recipe-handbook/troubleshooting.md:32`
- `docs/recipe-handbook/anatomy.md:9-18`

---

## 3. CODEOWNERS Routing Architecture

Pull request reviews and administrative oversight are automatically routed based on file path modifications using `.github/CODEOWNERS`. Review matching follows a last-matching-rule-wins evaluation order [.github/CODEOWNERS:1-41].

| File Pattern | Assigned Reviewer Handle | Role / Scope |
| :--- | :--- | :--- |
| `*` | `@happyhuman` | Catch-all reviewer for root configs, documentation, CI workflows [.github/CODEOWNERS:22-23] |
| `/core/python/**` | `@eliasecchig` | Core Python pattern review [.github/CODEOWNERS:26] |
| `/core/go/**`, `/contrib/go/**` | `@ToniCorinne` | Go language review [.github/CODEOWNERS:27,34] |
| `/core/java/**` | `@eliasecchig` | Core Java review [.github/CODEOWNERS:28] |
| `/plugins/**` | `@happyhuman` | Plugin and vertical solutions review [.github/CODEOWNERS:40] |

*Note: Usernames in CODEOWNERS must be exact GitHub login handles with repository write access; unverified handles or display names are silently dropped by GitHub's routing engine [.github/CODEOWNERS:14-20].*

Sources:
- `.github/CODEOWNERS:1-41`

---

## 4. Recipe Proposal Intake and Contribution Flow

New recipes follow a structured ingestion and validation lifecycle starting from an issue proposal through PR submission, validation tooling checks, and merge.

```mermaid
graph TD
    Issue["Open Propose a New Recipe Issue"] --> FillTemplate[".github/ISSUE_TEMPLATE/propose-a-new-recipe.md"]
    FillTemplate --> CreateRecipe["Implement in contrib/<lang>/<name>"]
    CreateRecipe --> AddManifest["Define manifest.yaml & README.md using generate-manifest"]
    AddManifest --> SubmitPR["Submit Pull Request"]
    
    SubmitPR --> CITests{Run CI Checks}
    CITests -->|Passes Structural & Runnability Tests| CodeOwnersEval["Evaluate .github/CODEOWNERS"]
    CITests -->|Fails Checks| FixErrors["Address Validation Errors in troubleshooting.md"]
    FixErrors --> SubmitPR
    
    CodeOwnersEval --> AssignedReviewer["Review by Language Owner"]
    AssignedReviewer --> Merge["Merge to contrib/"]

    subgraph "Code Entity Space"
      FillTemplate
      AddManifest
      CITests
      CodeOwnersEval
    end
```

### Contribution Steps & Rules
1. **Proposal**: Submit an issue using `.github/ISSUE_TEMPLATE/propose-a-new-recipe.md`, declaring intent, programming language, deployability status, required GCP services/APIs, and designated ownership.
2. **Implementation**: Place the recipe under `contrib/<language>/<recipe-name>` [docs/recipe-handbook/README.md:23-24]. Include a valid `manifest.yaml` generated via `generate-manifest` [docs/recipe-handbook/manifest.md:7-16], a descriptive `README.md` [docs/recipe-handbook/anatomy.md:82-106], and a runnability test (`tests/test_runnability.py`) [docs/recipe-handbook/README.md:73-75].
3. **Validation**: Run local checks using repository validation tooling (`uv run validate <recipe-path>`) to ensure structural compliance, size limits, and manifest correctness before requesting review [docs/recipe-handbook/troubleshooting.md:130].

Sources:
- `docs/recipe-handbook/README.md:3-28`
- `docs/recipe-handbook/anatomy.md:82-106`
- `docs/recipe-handbook/manifest.md:7-16`
- `docs/recipe-handbook/troubleshooting.md:130`

---

## 5. Deprecation and Canary Lifecycle

Recipes that become inactive or unmaintained go through an automated deprecation lifecycle managed by `.github/workflows/recipe-deprecator.yml` and implemented by `.github/scripts/recipe_deprecator.py` [.github/workflows/recipe-deprecator.yml:1-14].

- **Inactivity Detection**: The script scans recipe roots using `scan_recipes()` [.github/scripts/recipe_deprecator.py:137-176], evaluates manifest status flags, and determines the latest modification timestamp via `get_manifest_mtime()` [.github/scripts/recipe_deprecator.py:110-135].
- **Classification**: `classify_recipe()` categorizes recipes into `active`, `inactive_recent`, or `inactive_expired` based on a 60-day inactivity threshold [.github/scripts/recipe_deprecator.py:179-195].
- **Archival Flow**: For expired inactive recipes, the deprecator checks for existing deletion pull requests, creates or reopens a deletion branch, removes the recipe directory, pushes changes, and assigns the pull request to the `repo_admin` specified in `.github/policy.yml` [.github/workflows/recipe-deprecator.yml:6-14, .github/scripts/recipe_deprecator.py:85-108].

```mermaid
graph TD
    Scan["recipe_deprecator.py scan_recipes()"] --> ReadManifest["Parse manifest.yaml status & mtime"]
    ReadManifest --> Classify["classify_recipe()"]
    
    Classify -->|status: active or < 60 days| Keep["Retain Recipe"]
    Classify -->|inactive >= 60 days| Expired["Mark inactive_expired"]
    
    Expired --> CheckPR["find_existing_deletion_pr()"]
    CheckPR -->|No PR exists| CreateBranch["Create branch & delete directory"]
    CheckPR -->|Open PR exists| DoNothing["Take no action"]
    CheckPR -->|Closed/Ignored PR| ReopenPR["Reopen and merge main"]
    
    CreateBranch --> OpenPR["Open Pull Request and assign repo_admin"]
    ReopenPR --> OpenPR

    subgraph "Code Entity Space"
      Scan
      ReadManifest
      Classify
      CheckPR
      CreateBranch
      ReopenPR
    end
```

Sources:
- `.github/workflows/recipe-deprecator.yml:1-77`
- `.github/scripts/recipe_deprecator.py:85-195`

---

# Page: Language Handbooks

# Language Handbooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipe-handbook/languages/go.md](docs/recipe-handbook/languages/go.md)
- [docs/recipe-handbook/languages/java.md](docs/recipe-handbook/languages/java.md)
- [docs/recipe-handbook/languages/kotlin.md](docs/recipe-handbook/languages/kotlin.md)
- [docs/recipe-handbook/languages/python.md](docs/recipe-handbook/languages/python.md)
- [docs/recipe-handbook/languages/typescript.md](docs/recipe-handbook/languages/typescript.md)

</details>



## Purpose and Scope

This handbook defines the per-language conventions, build file requirements, lint configurations, package layouts, and environment variable rules for all recipes hosted across `core/` and `contrib/` directories. It aggregates standards from `docs/recipe-handbook/languages/` for Python, Java, Kotlin, Go, and TypeScript.

Sources: [docs/recipe-handbook/languages/python.md:1-226](), [docs/recipe-handbook/languages/java.md:1-19](), [docs/recipe-handbook/languages/kotlin.md:1-18](), [docs/recipe-handbook/languages/go.md:1-19](), [docs/recipe-handbook/languages/typescript.md:1-19]()

---

## Python Recipes

Python recipes follow a strict package structure and rely on `uv` for dependency management, Ruff for linting/formatting, and Hatchling for builds. 

### Package Layout and Naming

Every Python recipe must reside within `core/python/<recipe>/` or `contrib/python/<recipe>/` and conform to the following layout:

```text
contrib/python/my-recipe/
  Dockerfile                # required for contrib/ (serves on port 8080)
  pyproject.toml            # project spec + deps
  uv.lock                   # pinned deps
  .env.example              # env vars the recipe reads
  manifest.yaml             # recipe metadata
  README.md                 # description, setup, run
  app/
    __init__.py             # runs load_dotenv(), then imports agent
    agent.py                # agent code defining root_agent
    fast_api_app.py         # serving entrypoint (generated)
    app_utils/              # A2A and serving adapters (generated)
  tests/
    test_runnability.py     # import smoke test
```

The Python package must be named `app`. Root Ruff and isort configurations treat `app` as first-party; any other package name breaks import ordering. Minimum Python version required is `3.11`.

```mermaid
graph TD
    Root[contrib/python/my-recipe/] --> PyProject[pyproject.toml]
    Root --> UvLock[uv.lock]
    Root --> EnvEx[.env.example]
    Root --> Manifest[manifest.yaml]
    Root --> AppDir[app/]
    Root --> TestDir[tests/]
    
    AppDir --> InitPy[__init__.py]
    AppDir --> AgentPy[agent.py]
    AppDir --> FastApiPy[fast_api_app.py]
    AppDir --> AppUtils[app_utils/]
    
    TestDir --> TestRun[test_runnability.py]

    InitPy -.->|loads| EnvEx
    InitPy -->|imports| AgentPy
    AgentPy -->|defines| RootAgent[root_agent]
    FastApiPy -->|wraps| AgentPy

    classDef default stroke:#000,fill:#fff;
```
Sources: [docs/recipe-handbook/languages/python.md:8-29]()

### Project Naming Rules

`[project].name` inside `pyproject.toml` depends on the recipe's path:
- `core/<language>/<recipe>`: `<recipe>` (e.g., `my-recipe`)
- `contrib/<language>/<recipe>`: `<recipe>` (e.g., `my-recipe`)
- `plugins/<vertical>/<solution>`: `<vertical>-<solution>` (e.g., `retail-my-plugin`)

Sources: [docs/recipe-handbook/languages/python.md:98-112]()

### Configuration Starters

A standard Python recipe `pyproject.toml` uses `hatchling` as the build backend and depends on `google-adk`:

```toml
[project]
name = "my-recipe"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "google-adk[gcp,otel-gcp]>=2.6.0,<3.0.0",
    "python-dotenv>=1.0.0,<2.0.0",
    "a2a-sdk[http-server]>=1.0,<2",
    "aiohttp>=3.13.4",
    "gcsfs>=2024.11.0",
    "opentelemetry-resourcedetector-gcp<=1.12.0a0",
    "google-cloud-aiplatform[agent-engines]>=1.156.0,<2.0.0",
]

[dependency-groups]
dev = [
    "pytest>=8.3.5",
]

[tool.hatch.build.targets.wheel]
packages = ["app"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

Environment initialization must occur in `app/__init__.py` prior to importing agent code:

```python
from dotenv import load_dotenv

load_dotenv()

from . import agent  # noqa: E402
```

Sources: [docs/recipe-handbook/languages/python.md:64-96](), [docs/recipe-handbook/languages/python.md:162-174]()

Sources: [docs/recipe-handbook/languages/python.md:1-226]()

---

## Java and Kotlin Recipes

Java and Kotlin recipes are housed under `core/java/`, `contrib/java/`, `core/kotlin/`, and `contrib/kotlin/`. CI validates formatting, linting, and unit tests.

### Requirements

Every Java and Kotlin recipe must include:
- `manifest.yaml`
- `README.md`
- `.env.example`
- A build configuration file: `pom.xml`, `build.gradle`, or `build.gradle.kts` (Kotlin recipes strictly require `build.gradle.kts`).
- `Dockerfile` (`deployable: true`) if located under `contrib/`, or `AGENTS.md` if located under `core/`.
- No lockfile is required for JVM recipes.

Sources: [docs/recipe-handbook/languages/java.md:1-16](), [docs/recipe-handbook/languages/kotlin.md:1-15]()

Sources: [docs/recipe-handbook/languages/java.md:1-19](), [docs/recipe-handbook/languages/kotlin.md:1-18]()

---

## Go and TypeScript Recipes

Go and TypeScript recipes provide multi-language alternatives for core canonical patterns and community contributions.

### Go Recipes (`core/go/`, `contrib/go/`)
- Required files: `manifest.yaml`, `README.md`, `.env.example`, and `go.mod`.
- `go.sum` is only required when the module consumes external dependencies.
- Deployability rules: `Dockerfile` under `contrib/` or `AGENTS.md` under `core/`.

### TypeScript Recipes (`core/typescript/`, `contrib/typescript/`)
- Required files: `manifest.yaml`, `README.md`, `.env.example`, `package.json`, and one lockfile (`package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `bun.lockb`, or `bun.lock`).
- Deployability rules: `Dockerfile` under `contrib/` or `AGENTS.md` under `core/`.

Sources: [docs/recipe-handbook/languages/go.md:1-16](), [docs/recipe-handbook/languages/typescript.md:1-16]()

Sources: [docs/recipe-handbook/languages/go.md:1-19](), [docs/recipe-handbook/languages/typescript.md:1-19]()

---

## Cross-Language Build and Layout Decision Tree

The following diagram maps recipe locations and language criteria to their required build files and metadata assets.

```mermaid
graph TD
    Start[NewRecipeRequest] --> CheckLoc{Location}
    
    CheckLoc -->|core/python| PyCore[Python Core Layout]
    CheckLoc -->|contrib/python| PyContrib[Python Contrib Layout]
    CheckLoc -->|core/java| JavaCore[Java Core Layout]
    CheckLoc -->|contrib/kotlin| KotContrib[Kotlin Contrib Layout]
    CheckLoc -->|core/go| GoCore[Go Core Layout]
    CheckLoc -->|contrib/typescript| TSContrib[TypeScript Contrib Layout]

    PyCore --> ReqCore[manifest.yaml, README.md, .env.example, pyproject.toml, uv.lock, app/agent.py, AGENTS.md]
    PyContrib --> ReqContrib[manifest.yaml, README.md, .env.example, pyproject.toml, uv.lock, app/agent.py, Dockerfile]
    
    JavaCore --> ReqJava[manifest.yaml, README.md, .env.example, pom.xml/build.gradle, AGENTS.md]
    KotContrib --> ReqKot[manifest.yaml, README.md, .env.example, build.gradle.kts, Dockerfile]
    
    GoCore --> ReqGo[manifest.yaml, README.md, .env.example, go.mod, AGENTS.md]
    TSContrib --> ReqTS[manifest.yaml, README.md, .env.example, package.json, package-lock.json, Dockerfile]

    classDef default stroke:#000,fill:#fff;
```
Sources: [docs/recipe-handbook/languages/python.md:8-25](), [docs/recipe-handbook/languages/java.md:11-16](), [docs/recipe-handbook/languages/kotlin.md:11-14](), [docs/recipe-handbook/languages/go.md:11-15](), [docs/recipe-handbook/languages/typescript.md:11-15]()

---

# Page: Recipe Anatomy & Standards

# Recipe Anatomy & Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/policy.yml](.github/policy.yml)
- [docs/recipe-checklist.md](docs/recipe-checklist.md)
- [docs/recipe-handbook/README.md](docs/recipe-handbook/README.md)
- [docs/recipe-handbook/anatomy.md](docs/recipe-handbook/anatomy.md)
- [docs/recipe-handbook/manifest.md](docs/recipe-handbook/manifest.md)
- [docs/recipe-handbook/skills-catalog.md](docs/recipe-handbook/skills-catalog.md)
- [docs/recipe-handbook/troubleshooting.md](docs/recipe-handbook/troubleshooting.md)
- [tools/tests/test_validate_manifest.py](tools/tests/test_validate_manifest.py)
- [tools/tests/test_validate_structure.py](tools/tests/test_validate_structure.py)
- [tools/validate_manifest.py](tools/validate_manifest.py)
- [tools/validate_structure.py](tools/validate_structure.py)

</details>



## Purpose and Scope

This section outlines the mandatory conventions, metadata schemas, structural validators, policies, and serving templates that every recipe in the repository must satisfy. Whether a recipe resides under `core/`, `contrib/`, or `plugins/`, it is governed by strict automated validation pipelines and policy files to guarantee runnability, discoverability, and deployment readiness.

For full details on authoring new recipes, consult the checklist and contributor guides [docs/recipe-checklist.md:1-58]().

Sources: [docs/recipe-checklist.md:1-58](), [.agents/skills/generate-manifest/SKILL.md:1-92]()

---

## Diagram: Recipe Metadata & Validation Architecture

The following diagram bridges natural language configuration concepts to the underlying code entities responsible for enforcing recipe structure and metadata schemas.

```mermaid
graph TD
    UserConcept[""NaturalLanguageRecipeMetadata""] --> ManifestFile[""manifest.yaml""]
    ManifestFile --> ValidatorScript[""tools/validate_manifest.py""]
    ValidatorScript --> SchemaFile[".github/schemas/manifest-schema.json"]
    ValidatorScript --> PolicyEngine[".github/policy.yml"]
```
*Figure 1: Mapping recipe configuration concepts to validation code entities.*

Sources: [tools/validate_manifest.py:1-60](), [.github/schemas/manifest-schema.json:1-25]()

---

## 2.1. manifest.yaml and Metadata Schema

Every recipe directory must contain a `manifest.yaml` file that declares its operational type, status, primary programming language, description, and team ownership. These manifests are validated against a strict JSON schema during CI runs.

For deep technical details, schema field definitions, JSON schema validation rules, and the `generate-manifest` repo skill, see [manifest.yaml and Metadata Schema](#2.1).

Sources: [tools/validate_manifest.py:1-50](), [.github/schemas/manifest-schema.json:1-151]()

---

## 2.2. Validation Tooling (`tools/`)

The repository includes a suite of Python-based validation scripts located in the `tools/` directory. These checkers run automatically during CI and can be executed locally via `uv run validate` to test recipe structure, `manifest.yaml` validity, README requirements, and frozen path compliance.

For detailed documentation on `tools/validate.py`, individual checkers, affected recipe detection, and test suites, see [Validation Tooling (tools/)](#2.2).

Sources: [tools/validate_manifest.py:1-40](), [.agents/skills/repo-oracle/reference/runbooks.md:34-42]()

---

## Diagram: Recipe Deployability & Serving Stack

The following diagram bridges the natural language goal of containerizing a recipe to the specific Python modules and configuration artifacts generated for deployment.

```mermaid
graph TD
    DeployGoal[""MakeRecipeDeployable""] --> ServingApp[""fast_api_app.py""]
    DeployGoal --> AdapterModule[""app_utils/reasoning_engine_adapter.py""]
    DeployGoal --> ContainerImage[""Dockerfile""]
    ServingApp --> AdapterModule
```
*Figure 2: Mapping deployability requirements to generated serving code entities.*

Sources: [.agents/skills/repo-oracle/reference/runbooks.md:1-144](), [docs/recipe-checklist.md:30-36]()

---

## 2.3. Policy File and Deployability Requirements

The file `.github/policy.yml` serves as the single source of truth for repository governance. It defines ADK version floors, required files per language or root, size limitations, and deployability gates.

For comprehensive coverage of policy structures, version constraints, required files, and deployment outcomes, see [Policy File and Deployability Requirements](#2.3).

Sources: [.github/policy.yml:1-50](), [.agents/skills/repo-oracle/reference/question-corpus.md:21-30]()

---

## 2.4. Serving Layer Templates: `fast_api_app`, `app_utils`, `A2A`

Deployable recipes leverage a shared, generated serving stack that enables containerization, health checks, service discovery, and Agent-to-Agent (A2A) communication channels. 

For complete technical specifications on `fast_api_app.py`, the reasoning engine adapter, service registries, A2A routes, and Dockerfile generation, see [Serving Layer Templates: fast_api_app, app_utils, A2A](#2.4).

Sources: [.agents/skills/repo-oracle/reference/runbooks.md:1-144](), [docs/recipe-checklist.md:30-36]()

---

## 2.5. Per-Language Build and Dependency Checkers

Language-specific build configuration files (`pyproject.toml`, `pom.xml`, `build.gradle.kts`, `go.mod`, `package.json`) and environment variable declarations are continuously monitored and validated by dedicated script families under `.github/scripts/`. These checkers enforce correct dependency locking, index configurations, and environment variable compliance across all supported languages.

For full details on individual language check scripts and lockfile enforcement mechanisms, see [Per-Language Build and Dependency Checkers](#2.5).

Sources: [.github/policy.yml:110-165](), [docs/recipe-checklist.md:66-92]()

---

# Page: manifest.yaml and Metadata Schema

# manifest.yaml and Metadata Schema

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/policy.yml](.github/policy.yml)
- [docs/recipe-checklist.md](docs/recipe-checklist.md)
- [docs/recipe-handbook/README.md](docs/recipe-handbook/README.md)
- [docs/recipe-handbook/anatomy.md](docs/recipe-handbook/anatomy.md)
- [docs/recipe-handbook/manifest.md](docs/recipe-handbook/manifest.md)
- [docs/recipe-handbook/skills-catalog.md](docs/recipe-handbook/skills-catalog.md)
- [docs/recipe-handbook/troubleshooting.md](docs/recipe-handbook/troubleshooting.md)
- [tools/tests/test_validate_manifest.py](tools/tests/test_validate_manifest.py)
- [tools/tests/test_validate_structure.py](tools/tests/test_validate_structure.py)
- [tools/validate_manifest.py](tools/validate_manifest.py)
- [tools/validate_structure.py](tools/validate_structure.py)

</details>



## Purpose and Scope
Every recipe in the `google/adk-recipes` repository must declare its structural metadata, ownership, operational classification, and architectural traits via a `manifest.yaml` file located at its root directory. This page documents the metadata schema enforced by [.github/schemas/manifest-schema.json](), the programmatic validation implemented in [tools/validate_manifest.py](), the AI-assisted authoring workflow defined in [docs/recipe-handbook/manifest.md](), and concrete examples across core and contrib recipes.

Sources: [.github/schemas/manifest-schema.json:1-151](), [tools/validate_manifest.py:1-137](), [docs/recipe-handbook/manifest.md:1-131]()

---

## Metadata Schema Specification
The schema is authored in JSON Schema Draft-07 and enforces strict property validation (`additionalProperties: false`) to reject unknown fields or typos. 

### Required Fields
- `type`: Must be either `"standalone"` (complete, runnable recipe with its own entry point) or `"module"` (importable sub-agent designed for orchestration) [.github/schemas/manifest-schema.json:15-22]().
- `status`: Must be `"active"` or `"inactive"` [.github/schemas/manifest-schema.json:33-40]().
- `language`: Primary programming language, restricted to `"python"`, `"java"`, `"go"`, `"kotlin"`, or `"typescript"` [.github/schemas/manifest-schema.json:41-51]().
- `description`: A clear summary string of at least 10 characters [.github/schemas/manifest-schema.json:52-56]().
- `ownership`: An object containing mandatory `team` and `poc` (GitHub user ID) strings [.github/schemas/manifest-schema.json:109-127]().

### Optional Fields
- `deployable`: Boolean indicating if a single `make` target or script deploys the recipe without manual intervention (defaults to `false`) [.github/schemas/manifest-schema.json:23-27]().
- `large`: Boolean opting into the relaxed size tier defined in [.github/policy.yml]() (defaults to `false`) [.github/schemas/manifest-schema.json:28-32]().
- `architecture`: Nested object capturing `agent` (`single` or `multi`), `stateful` (boolean), and `datasources` array (`hardcoded`, `local`, `external`) [.github/schemas/manifest-schema.json:57-88]().
- `dependencies`: Object declaring `libraries` and `services` arrays [.github/schemas/manifest-schema.json:89-108]().
- `license`: SPDX license identifier string (e.g. `"Apache-2.0"`) [.github/schemas/manifest-schema.json:138-142]().
- `tags`: Array of classification strings [.github/schemas/manifest-schema.json:143-149]().

Sources: [.github/schemas/manifest-schema.json:1-151](), [.github/policy.yml:46-74]()

---

## Validation Engine and Data Flow
Validation is driven by [tools/validate_manifest.py]() using the `jsonschema` library. It scans recipe directories under `core/`, `contrib/`, and `plugins/`, parses each `manifest.yaml`, and evaluates it against the cached schema. If ownership fields contain placeholder strings (`TODO: Replace with your team name`), validation fails.

```mermaid
graph TD
    CLIInvocation["CLIInvocation"] --> validate_manifest_main["validate_manifest.main"]
    validate_manifest_main --> is_recipe_dir["validate_manifest.is_recipe_dir"]
    is_recipe_dir --> load_schema["validate_manifest.load_schema"]
    load_schema --> jsonschema_validate["jsonschema.validate"]
    jsonschema_validate -->|Valid| ExitCode0["ExitCode0"]
    jsonschema_validate -->|Invalid| ci_message_report["ci_message.report"]
    ci_message_report --> DiagnosticAnnotation["DiagnosticAnnotation"]

    subgraph "Code Entity Space"
    validate_manifest_main
    is_recipe_dir
    load_schema
    jsonschema_validate
    ci_message_report
    end

    subgraph "Natural Language Space"
    CLIInvocation
    ExitCode0
    DiagnosticAnnotation
    end
```
*Figure 1: Validation data flow from CLI invocation through schema checking to diagnostic reporting, mapping natural language entry triggers to code entities like `validate_manifest.main` and `ci_message.report`.*

Sources: [tools/validate_manifest.py:31-137](), [tools/tests/test_validate_manifest.py:101-118]()

---

## The generate-manifest Repo Skill
To assist contributors in authoring compliant metadata without guessing, the assistant-driven repo skill inspects the recipe's codebase (such as `pyproject.toml`, entry points, and Makefiles) to infer structural attributes.

```mermaid
graph TD
    UserPrompt["UserPrompt"] --> generate_manifest_skill["generate_manifest_skill"]
    generate_manifest_skill --> SKILL_md["SKILL.md"]
    SKILL_md --> scaffold_py["scripts/scaffold.py"]
    scaffold_py --> manifest_yaml["manifest.yaml"]

    subgraph "Code Entity Space"
    generate_manifest_skill
    SKILL_md
    scaffold_py
    manifest_yaml
    end

    subgraph "Natural Language Space"
    UserPrompt
    end
```
*Figure 2: Natural language intent mapping to the scaffolding and generation script entities via repo skill execution files.*

Sources: [docs/recipe-handbook/manifest.md:7-28](), [docs/recipe-handbook/skills-catalog.md:56-67]()

---

## Concrete Manifest Examples

### Core Search Recipe
A typical standalone Python search agent manifest file:
```yaml
type: standalone
status: active
language: python
description: RAG agent grounded on Agent Platform Search (Discovery Engine) with a GCS data connector
architecture:
  agent: single
  stateful: false
  datasources:
    - external
ownership:
  team: Cloud AI Developer Engineering & Evangelism
  poc: eliasecchig
```
Sources: [docs/recipe-handbook/manifest.md:103-126]()

---

# Page: Validation Tooling (tools/)

# Validation Tooling (tools/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/policy.yml](.github/policy.yml)
- [.github/review-rules.md](.github/review-rules.md)
- [.github/schemas/plugin-schema.json](.github/schemas/plugin-schema.json)
- [.github/workflows/validate-recipe-structure.yml](.github/workflows/validate-recipe-structure.yml)
- [docs/recipe-handbook/plugins.md](docs/recipe-handbook/plugins.md)
- [tools/affected_recipes.py](tools/affected_recipes.py)
- [tools/check_github_dir_changes.py](tools/check_github_dir_changes.py)
- [tools/tests/test_affected_recipes.py](tools/tests/test_affected_recipes.py)
- [tools/tests/test_check_github_dir_changes.py](tools/tests/test_check_github_dir_changes.py)
- [tools/tests/test_validate.py](tools/tests/test_validate.py)
- [tools/tests/test_validate_manifest.py](tools/tests/test_validate_manifest.py)
- [tools/tests/test_validate_structure.py](tools/tests/test_validate_structure.py)
- [tools/validate_manifest.py](tools/validate_manifest.py)
- [tools/validate_structure.py](tools/validate_structure.py)

</details>



## Purpose and Scope

The `tools/` directory houses the repository's validation engine, quality gates, and shared messaging infrastructure. Every recipe under `core/`, `contrib/`, and `plugins/` must pass programmatic validation checks before merging. The validation tooling ensures structural consistency, mandatory metadata compliance (`manifest.yaml`, `pyproject.toml`, `README.md`), correct physical placement, and frozen path protection. 

The configuration constants and limits enforced by these tools are governed by `.github/policy.yml`, which acts as the single source of truth for numeric limits, required files, and excluded paths [.github/policy.yml:1-46]().

Sources: `[tools/validate_structure.py:1-51](), [.github/policy.yml:1-46]()`

---

## The Diagnostic and Messaging Engine (`tools/ci_message.py`)

All user-facing validation errors are mediated by the `Diagnostic` class defined in `tools/ci_message.py` [tools/ci_message.py:1-21](). This module enforces that no validation check can emit a raw stack trace or an uncontextualized error message.

### Core Classes and Data Flow

- **`Diagnostic`**: A frozen dataclass requiring `check`, `what`, `why`, `how`, `doc`, and optional `file` and `severity` fields [tools/ci_message.py:152-168](). Its `__post_init__` method rejects empty or whitespace-only strings to guarantee actionable messages [tools/ci_message.py:138-149]().
- **`Doc`**: A string enumeration (`StrEnum`) of anchors mapping directly to headings in `docs/recipe-handbook/troubleshooting.md` [tools/ci_message.py:76-125](). Unit tests assert that every enum member corresponds to a real markdown heading, preventing broken documentation links [tools/ci_message.py:67-70]().
- **Renderers**:
  - `render_human()`: Formats multi-line blocks for job execution logs [tools/ci_message.py:27-28]().
  - `render_annotation()`: Formats GitHub Actions `::error` annotations for the PR Files tab, encoding newlines as `%0A` to preserve multi-line `how` blocks [tools/ci_message.py:29-33]().
- **Contributor Fault vs. CI Fault**: `infra_fault` is used when checkers crash due to infrastructure issues, environment problems, or parsing bugs [tools/ci_message.py:35-43](). It explicitly flags the failure as non-contributor-fault, preventing false accusations on pull requests [tools/ci_message.py:39-42]().

```mermaid
graph TD
    ValidationChecker["ValidationChecker"] -->|"Raises Violation"| DiagnosticObj["Diagnostic(check, what, why, how, doc)"]
    DiagnosticObj --> DocEnum["Doc (StrEnum)"]
    DocEnum --> TroubleshootingDoc["docs/recipe-handbook/troubleshooting.md"]
    DiagnosticObj --> HumanRenderer["render_human()"]
    DiagnosticObj --> AnnotationRenderer["render_annotation()"]
    HumanRenderer --> JobLog["CI Job Log"]
    AnnotationRenderer --> PRFiles["GitHub PR Files Tab"]
```
*Diagram 1: Diagnostic Data Flow from Checkers to Renderers (`tools/ci_message.py`)*

Sources: `[tools/ci_message.py:1-172]()`

---

## The Validator Orchestrator and Checkers (`tools/validate.py`)

Validation is orchestrated through `tools/validate.py` and specialized checker modules. Each checker enforces specific dimensions of recipe compliance.

### Summary of Checkers

| Checker Script | Target Domain | Core Rules Enforced |
| --- | --- | --- |
| `tools/validate_manifest.py` | `manifest.yaml` | Presence, valid YAML syntax, conformance to `.github/schemas/manifest-schema.json`, and absence of placeholder ownership values [tools/validate_manifest.py:3-10]() |
| `tools/validate_structure.py` | Directory Layout | Folder name pattern (`^[a-z][a-z-]*$`), size limits, file count limits [tools/validate_structure.py:3-23]() |
| `tools/validate_readme.py` | `README.md` | Presence, minimum word count, setup and run section headers |
| `tools/validate_placement.py` | Path Hierarchy | Correct nesting under language or vertical namespaces [tools/validate_manifest.py:94-115]() |
| `tools/check_frozen_paths.py` | Retired Trees | Blocks edits inside legacy folders and protected paths [.github/policy.yml:87-110]() |
| `tools/check_github_dir_changes.py` | `.github/` | Restricts repository workflow edits to repository administrators [tools/check_github_dir_changes.py:16-21]() |

### Orchestration and Code Entity Mapping

To bridge natural language recipe standards to execution logic, the orchestrator maps structural concepts directly to underlying Python functions:

```mermaid
graph TD
    CLICommand["CLI Command: uv run validate structure"] --> MainEntry["validate.main()"]
    MainEntry --> Orchestrator["tools/validate.py SUBCOMMANDS"]
    Orchestrator --> StructureValidator["tools/validate_structure.py"]
    Orchestrator --> ManifestValidator["tools/validate_manifest.py"]
    StructureValidator --> LoadPolicy["load_policy()"]
    StructureValidator --> ResolveRequired["_resolve_required()"]
    ManifestValidator --> IsRecipeDir["is_recipe_dir()"]
    ManifestValidator --> ValidateManifest["validate_manifest()"]
```
*Diagram 2: Natural Language to Code Entity Space for Validation Orchestration*

Sources: `[tools/validate_structure.py:1-150](), [tools/validate_manifest.py:1-148](), [tools/validate.py:1-164]()`

---

## Change Detection and Affected Recipes (`tools/affected_recipes.py`)

To avoid running full validation and test suites on every unchanged recipe during pull requests, the repository uses `tools/affected_recipes.py`.

### Execution Flow

1. **Git Diff Inspection**: Compares the PR branch against the base branch (`origin/main`) using git diff utilities.
2. **Path Mapping (`recipe_dir_for`)**: Maps changed files back to their parent recipe directories based on layout rules:
   - Flat: `<root>/<recipe>/…` [tools/affected_recipes.py:10-14]()
   - Language-namespaced: `<root>/<language>/<recipe>/…` [tools/affected_recipes.py:10-14]()
   - Vertical-namespaced: `plugins/<vertical>/<solution>/…` [tools/affected_recipes.py:10-14]()
3. **Existence and Language Filtering (`compute_affected_recipes`)**: Filters candidates against the working tree and matches declared manifest languages if requested [tools/affected_recipes.py:142-178]().

Sources: `[tools/affected_recipes.py:1-178], [tools/tests/test_affected_recipes.py:1-185]()`

---

## Security and Policy Guards

Repository policy and infrastructure files are protected by specialized checkers that prevent unauthorized modifications or regressions.

### Checking GitHub Directory Changes (`tools/check_github_dir_changes.py`)

Changes to `.github/` control repository-wide infrastructure and security workflows [tools/check_github_dir_changes.py:16-21](). The script `tools/check_github_dir_changes.py` verifies whether a pull request author possesses administrative privileges [tools/check_github_dir_changes.py:20-24]().
- **Unquoting Paths**: `_unquote_git_path()` handles git C-style quoted paths to ensure non-ASCII file paths are correctly evaluated [tools/check_github_dir_changes.py:116-143]().
- **Dependabot Exemption**: Pull requests authored by `dependabot[bot]` are permitted to modify files strictly under `.github/workflows/` [tools/check_github_dir_changes.py:55-59]().

### Frozen Paths Enforcement (`tools/check_frozen_paths.py`)

Protected legacy roots (such as `python/agents`, `java/agents`, etc.) defined under `frozen_paths` in `.github/policy.yml` block new additions or modifications while allowing removals and migrations [.github/policy.yml:87-110]().

Sources: `[tools/check_github_dir_changes.py:1-143](), [.github/policy.yml:87-110]()`

---

## Validation Test Suite (`tools/tests/`)

The validation tooling itself is heavily tested using `pytest` under `tools/tests/`:
- **`test_validate_manifest.py`**: Validates schema compliance, yaml parsing errors, missing fields, and ownership placeholders [tools/tests/test_validate_manifest.py:1-193]().
- **`test_validate_structure.py`**: Exercises folder naming rules, size tiers, and required files resolution [tools/tests/test_validate_structure.py:1-195]().
- **`test_affected_recipes.py`**: Tests string mapping tables across flat, namespaced, and plugin layouts [tools/tests/test_affected_recipes.py:1-185]().
- **`test_check_github_dir_changes.py`**: Stubs API permission responses and verifies admin override behavior [tools/tests/test_check_github_dir_changes.py:1-221]().
- **`test_validate.py`**: Verifies argument routing, subcommand parsing, and crash containment [tools/tests/test_validate.py:1-209]().

Sources: `[tools/tests/test_validate_manifest.py:1-193](), [tools/tests/test_validate_structure.py:1-195](), [tools/tests/test_affected_recipes.py:1-185](), [tools/tests/test_check_github_dir_changes.py:1-221](), [tools/tests/test_validate.py:1-209]()`

---

# Page: Policy File and Deployability Requirements

# Policy File and Deployability Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/policy.yml](.github/policy.yml)
- [.github/workflows/recipe-docker-build.yml](.github/workflows/recipe-docker-build.yml)
- [tools/check_exemptions.py](tools/check_exemptions.py)
- [tools/tests/test_check_exemptions.py](tools/tests/test_check_exemptions.py)
- [tools/tests/test_validate_manifest.py](tools/tests/test_validate_manifest.py)
- [tools/tests/test_validate_structure.py](tools/tests/test_validate_structure.py)
- [tools/validate_manifest.py](tools/validate_manifest.py)
- [tools/validate_structure.py](tools/validate_structure.py)

</details>



## Purpose and Scope

This page details the implementation, data flows, and architectural constraints governing repository-wide policy constants and recipe deployability. The single source of truth for numeric limits, thresholds, excluded paths, and deployment prerequisites is `.github/policy.yml` [.github/policy.yml:1-12](). Workloads and CI checks consume this configuration directly via helper functions and loaders such as `load_policy()` in `tools/validate_structure.py` [.github/policy.yml:6-10](), avoiding duplicated hardcoded constants across workflows and code.

Sources: [.github/policy.yml:1-12](), [tools/validate_structure.py:93-98]()

---

## `.github/policy.yml` as the Single Source of Truth

Repository-wide governance configuration is centralized in `.github/policy.yml` [.github/policy.yml:1-14](). The policy file structures configuration into distinct domains:
- **`recipe_size_limits`**: Defines maximum file counts and storage size caps (in megabytes) categorized by tier (`core`, `contrib`, `plugins`) and size classification (`default`, `large`) [.github/policy.yml:46-74]().
- **`recipe_naming`**: Sets structural length boundaries and pattern matching for recipe folder names [.github/policy.yml:84-85]().
- **`frozen_paths`**: Lists legacy root paths (`python/agents`, `java/agents`, etc.) where additions or modifications are rejected by structural validation checks [.github/policy.yml:104-110]().
- **`excluded_paths`**: Declares universal and language-specific directory and file patterns (such as `.venv/`, `uv.lock`, and build outputs) that are pruned during recipe size calculations [.github/policy.yml:132-165]().

```mermaid
graph TD
    PolicyFile["".github/policy.yml""] -->|Loaded By| LoadPolicy[""load_policy() in tools/validate_structure.py""]
    LoadPolicy -->|Enforces Limits| StructValidator[""tools/validate_structure.py""]
    StructValidator -->|Checks Frozen Paths| FrozenRules[""frozen_paths validation""]
    StructValidator -->|Filters Exclusions| ExcludedPaths[""excluded_paths union""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Policy loading and structural validation data flow connecting policy declarations to validation functions.*

Sources: [.github/policy.yml:1-172](), [tools/validate_structure.py:93-138]()

---

## ADK Version Floors and Compatibility Rules

Deployability standards enforce specific version boundaries on framework dependencies and library toolchains [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:23-28](). 

- **Version Floor**: Serving architectures require features present in minimum framework versions defined in policy [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:23-28](). Specifically, integration with modern FastAPI and A2A servers requires robust version alignment to prevent signature collisions [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:23-29]().
- **Dependency Version Bounds vs Extras**: When containerizing or aligning recipes, explicit version specifiers and pinned constraints are preserved to avoid breaking changes [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:69-78](). Required optional extras are merged automatically when the serving stack depends on their underlying imports [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:69-78]().

Sources: [.github/policy.yml:1-30](), [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:23-80]()

---

## Deployability Gates and Decision Architecture

Continuous integration workflows and helper tooling evaluate static checks and gates before writing serving assets or updating manifests [.agents/workflows/recipe-docker-build.yml:1-50]().

```mermaid
graph TD
    Workflow[""".github/workflows/recipe-docker-build.yml""] -->|Discovers Recipes| Affected[""tools/affected_recipes.py""]
    Affected -->|Filters Exemptions| ExemptionFilter[""tools/check_exemptions.py filter""]
    ExemptionFilter -->|Executes Build Check| DockerChecker[""".github/scripts/check_recipe_docker.py""]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Docker build validation workflow connecting pipeline automation to container check scripts and exemption handlers.*

The gates execute in a deterministic sequence during validation:
1. **`agent-package`**: Locates target directories containing agent entrypoints and verifies required runtime instances [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:18-22]().
2. **`adk-version-floor`**: Asserts that project configuration files declare dependency constraints satisfying minimum requirements [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:23-28]().
3. **`legacy-app-utils`**: Inspects package application utilities to ensure deprecated legacy modules are absent [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:39-46]().
4. **`backing-infra`**: Detects external infrastructure declarations such as terraform or explicit database bindings [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:47-56]().

Sources: [.github/workflows/recipe-docker-build.yml:1-50](), [tools/check_exemptions.py:16-32](), [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:13-89]()

---

## Deployability Outcomes Taxonomy

Containerization and deployability assessments produce mutually exclusive outcomes based on backing infrastructure needs and verification status [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:92-126]().

| Outcome | Criteria | `manifest.deployable` Setting |
| :--- | :--- | :--- |
| `deployable-verified` | No bespoke infrastructure required; container successfully built and probed. | Set to `true` (on empirical evidence) [.agents/skills/make-python-recipe-deployable/SKILL.md:53]() |
| `deployable-unverified` | No bespoke infrastructure required; container files generated but unbuilt. | Set to `true` (on static inspection) [.agents/skills/make-python-recipe-deployable/SKILL.md:54]() |
| `containerized-verified` | Container built and verified, but bespoke backing infrastructure is required. | Left unset [.agents/skills/make-python-recipe-deployable/SKILL.md:55]() |
| `containerized-unverified` | Bespoke backing infrastructure required, and container is unbuilt. | Left unset [.agents/skills/make-python-recipe-deployable/SKILL.md:56]() |
| `verification-failed` | Docker build or runtime probe failed during evaluation. | Left unset (pre-existing flags retracted) [.agents/skills/make-python-recipe-deployable/SKILL.md:57]() |
| `verification-inconclusive` | Verification attempted but blocked by network/runtime restrictions. | Preserved if earned via static checks [.agents/skills/make-python-recipe-deployable/SKILL.md:58]() |
| `blocked` | Gate failure, hard error, or missing agent app object. | Untouched / stale flag retracted [.agents/skills/make-python-recipe-deployable/SKILL.md:59]() |

Sources: [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:92-126](), [.agents/skills/make-python-recipe-deployable/SKILL.md:42-60]()

---

## Serving Layer and Code Entity Integration

When a recipe passes structural and version gates, the deployability tooling populates the standardized serving stack. Key integration components include:
- **`fast_api_app.py`**: Instantiates the FastAPI server, binds agent runners during application lifespan startup, and configures telemetry contingent upon credential availability [.agents/skills/make-python-recipe-deployable/resources/templates/fast_api_app.py:38-83]().
- **`reasoning_engine_adapter.py`**: Bridges Vertex AI Agent Engine queries directly to underlying application registered operations [.agents/skills/make-python-recipe-deployable/resources/templates/app_utils/reasoning_engine_adapter.py:39-126]().
- **Services and A2A Registry**: Provides centralized session storage bindings and attaches Agent-to-Agent communication routes [.agents/skills/make-python-recipe-deployable/resources/templates/fast_api_app.py:57-71]().

Sources: [.agents/skills/make-python-recipe-deployable/resources/templates/fast_api_app.py:15-96](), [.agents/skills/make-python-recipe-deployable/resources/templates/app_utils/reasoning_engine_adapter.py:25-126]()

---

# Page: Serving Layer Templates: fast_api_app, app_utils, A2A

# Serving Layer Templates: fast_api_app, app_utils, A2A

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/python/brand-search-optimization/app/app_utils/reasoning_engine_adapter.py](contrib/python/brand-search-optimization/app/app_utils/reasoning_engine_adapter.py)
- [contrib/python/brand-search-optimization/app/sub_agents/search_results/agent.py](contrib/python/brand-search-optimization/app/sub_agents/search_results/agent.py)
- [contrib/python/brand-search-optimization/app/tools/browser_computer.py](contrib/python/brand-search-optimization/app/tools/browser_computer.py)
- [contrib/python/brand-search-optimization/deployment/deploy.py](contrib/python/brand-search-optimization/deployment/deploy.py)
- [contrib/python/brand-search-optimization/pyproject.toml](contrib/python/brand-search-optimization/pyproject.toml)
- [contrib/python/brand-search-optimization/tests/unit/test_tools.py](contrib/python/brand-search-optimization/tests/unit/test_tools.py)
- [contrib/python/brand-search-optimization/uv.lock](contrib/python/brand-search-optimization/uv.lock)
- [core/python/genmedia-for-commerce/genmedia4commerce/fast_api_app.py](core/python/genmedia-for-commerce/genmedia4commerce/fast_api_app.py)

</details>



## Purpose and Scope
This page documents the standardized serving layer templates generated and utilized by deployable Python recipes within the repository. Managed by the `make-python-recipe-deployable` skill and enforced via `.github/policy.yml`, this serving stack provides a uniform runtime interface for FastAPI, Vertex AI Agent Engine integration, A2A (Agent-to-Agent) communication, telemetry, and container packaging.

---

## 1. FastAPI Application Core (`fast_api_app.py`)

The entrypoint for any deployable recipe is `fast_api_app.py`, which instantiates a `FastAPI` application using ADK router factories [core/python/genmedia-for-commerce/genmedia4commerce/fast_api_app.py:15-19](). It handles application lifespan events, telemetry initialization via `setup_telemetry()`, CORS middleware configuration, and mounts platform-specific routes.

### Key Components and Lifespan Management
- **`app` Entrypoint**: Exposes the WSGI/ASGI application instance for Uvicorn servers [core/python/genmedia-for-commerce/genmedia4commerce/fast_api_app.py:15-19]().
- **Lifespan Context Manager**: Initializes the ADK `Runner` using session and artifact services, binds it to application state, and attaches A2A routes asynchronously.
- **Telemetry Integration**: Configures OpenTelemetry tracing to capture span outputs for agent interactions.

```mermaid
graph TD
    A["IncomingHTTPRequest"] --> B["FastApp[fast_api_app.py]"]
    B --> C["AdkRouter[/run,sessions]"]
    B --> D["ReasoningEngineAdapter[/api/reasoning_engine]"]
    B --> E["A2ARoutes[/a2a/*]"]
    C --> F["ServicesRegistry[services.py]"]
    D --> G["AdkApp[reasoning_engine_adapter.py]"]
    E --> H["TaskStore[a2a.py]"]

    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Figure 1: Bridging Natural Language Space routing concepts to `fast_api_app.py` and `app_utils` code entities.*

Sources: [core/python/genmedia-for-commerce/genmedia4commerce/fast_api_app.py:15-19]()

---

## 2. Reasoning Engine Adapter (`reasoning_engine_adapter.py`)

To guarantee support for the Vertex AI Console Playground and Gemini Enterprise registration, deployable recipes include `app_utils/reasoning_engine_adapter.py` [contrib/python/brand-search-optimization/app/app_utils/reasoning_engine_adapter.py:15-23](). This module translates the Vertex AI reasoning engine contract (`{class_method, input}`) over standard HTTP REST endpoints [contrib/python/brand-search-optimization/app/app_utils/reasoning_engine_adapter.py:15-23]().

### Endpoints and Operations
- **`POST /api/reasoning_engine`**: Handles synchronous agent executions by dispatching payload arguments via `_invoke_method()` to the underlying `AdkApp` operations [contrib/python/brand-search-optimization/app/app_utils/reasoning_engine_adapter.py:40-47](), [contrib/python/brand-search-optimization/app/app_utils/reasoning_engine_adapter.py:125-132]().
- **`POST /api/stream_reasoning_engine`**: Manages streaming responses, supporting both synchronous generators and asynchronous iterables (`__aiter__`), yielding JSON-serialized line-delimited events [contrib/python/brand-search-optimization/app/app_utils/reasoning_engine_adapter.py:99-123]().
- **`AdkApp` Integration**: Wraps the core agent application using `AdkApp`, querying `register_operations()` to expose valid sync and stream methods securely [contrib/python/brand-search-optimization/app/app_utils/reasoning_engine_adapter.py:50-80]().

```mermaid
sequenceDiagram
    participant VertexPlayground as "VertexAIPlayground"
    participant FastAPIApp as "fast_api_app.py"
    participant Adapter as "reasoning_engine_adapter.py"
    participant AdkAppRuntime as "AdkApp"

    VertexPlayground->>FastAPIApp: "POST /api/reasoning_engine {class_method, input}"
    FastAPIApp->>Adapter: "query(request)"
    Adapter->>Adapter: "resolve_method(body, streaming=False)"
    Adapter->>AdkAppRuntime: "method(**kwargs)"
    AdkAppRuntime-->>Adapter: "Execution Output"
    Adapter-->>FastAPIApp: "JSONResponse(output)"
    FastAPIApp-->>VertexPlayground: "200 OK (JSON Payload)"
```
*Figure 2: Execution flow for synchronous reasoning engine requests through `reasoning_engine_adapter.py` and `AdkApp`.*

Sources: [contrib/python/brand-search-optimization/app/app_utils/reasoning_engine_adapter.py:15-132]()

---

## 3. Services Registry and A2A Routing (`services.py`, `a2a.py`)

The `app_utils/` package establishes process-wide singletons and communication protocols shared across the serving layer.

### Services Registry (`services.py`)
- Centralizes session service and artifact service builders.
- Exposes `get_session_service()` and `get_artifact_service()` to ensure state created via the ADK API, A2A routes, and reasoning engine adapter share a unified backing store.
- Configures default URIs based on environment variables or local fallback configurations.

### A2A Routes (`a2a.py`)
- Implements `attach_a2a_routes()` to mount Agent-to-Agent communication endpoints.
- Uses task stores to track remote task lifecycles under the configured RPC path.

Sources: [contrib/python/brand-search-optimization/app/app_utils/reasoning_engine_adapter.py:50-80]()

---

## 4. Container Packaging (`Dockerfile` and `.dockerignore`)

Deployable recipes require a standardized `Dockerfile` and `.dockerignore` configuration to ensure reproducible image builds and secure container boundaries.

### Dockerfile Standards
- Built on top of official Python runtime bases, integrating `uv` for fast dependency synchronization.
- Copies project metadata, locks, and application source trees while omitting local state, virtual environments, and sensitive environment configuration.
- Exposes port `8000` and defines the entrypoint via `uvicorn` pointing directly to `fast_api_app:app`.

### Validation and CI Gates
- GitHub Actions workflows automatically discover recipes with root `Dockerfile` instances, validating their build integrity and container startup accessibility upon pull requests and pushes.

Sources: [contrib/python/brand-search-optimization/deployment/deploy.py:1-125]()

---

# Page: Per-Language Build and Dependency Checkers

# Per-Language Build and Dependency Checkers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check_env_vars_go.py](.github/scripts/check_env_vars_go.py)
- [.github/scripts/check_env_vars_java.py](.github/scripts/check_env_vars_java.py)
- [.github/scripts/check_env_vars_kotlin.py](.github/scripts/check_env_vars_kotlin.py)
- [.github/scripts/check_env_vars_typescript.py](.github/scripts/check_env_vars_typescript.py)
- [.github/scripts/check_lockfile_gosum.py](.github/scripts/check_lockfile_gosum.py)
- [.github/scripts/check_lockfile_npm.py](.github/scripts/check_lockfile_npm.py)
- [.github/scripts/check_recipe_gomod.py](.github/scripts/check_recipe_gomod.py)
- [.github/scripts/check_recipe_gradle_kts.py](.github/scripts/check_recipe_gradle_kts.py)
- [.github/scripts/check_recipe_package_json.py](.github/scripts/check_recipe_package_json.py)
- [.github/scripts/check_recipe_pom.py](.github/scripts/check_recipe_pom.py)
- [.github/scripts/tests/test_check_env_vars_go.py](.github/scripts/tests/test_check_env_vars_go.py)
- [.github/scripts/tests/test_check_env_vars_java.py](.github/scripts/tests/test_check_env_vars_java.py)
- [.github/scripts/tests/test_check_env_vars_kotlin.py](.github/scripts/tests/test_check_env_vars_kotlin.py)
- [.github/scripts/tests/test_check_env_vars_typescript.py](.github/scripts/tests/test_check_env_vars_typescript.py)
- [.github/scripts/tests/test_check_lockfile_gosum.py](.github/scripts/tests/test_check_lockfile_gosum.py)
- [.github/scripts/tests/test_check_lockfile_npm.py](.github/scripts/tests/test_check_lockfile_npm.py)
- [.github/scripts/tests/test_check_recipe_gomod.py](.github/scripts/tests/test_check_recipe_gomod.py)
- [.github/scripts/tests/test_check_recipe_gradle_kts.py](.github/scripts/tests/test_check_recipe_gradle_kts.py)
- [.github/scripts/tests/test_check_recipe_package_json.py](.github/scripts/tests/test_check_recipe_package_json.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope
This section details the `.github/scripts` checker family responsible for validating per-language build files, dependency declarations, environment variable usages, and lockfile supply-chain integrity across Python, Go, Java, Kotlin, and TypeScript recipes. These checkers enforce repository metadata standards, check that source code environment variable reads are fully declared in `.env.example`, and ensure that lockfiles reference public registries and carry valid Subresource Integrity (SRI) hashes.

Sources:
- `[.github/scripts/check_recipe_package_json.py:14-44]()`
- `[.github/scripts/check_recipe_pom.py:15-43]()`
- `[.github/scripts/check_lockfile_npm.py:14-47]()`
- `[.github/scripts/check_env_vars_typescript.py:14-35]()`

---

## 1. Build File and Package Manifest Checkers
Recipes using compiled or packaged ecosystems must conform to strict metadata schemas to guarantee consistency with their folder structures and CI toolchains.

### Maven (`pom.xml`) and Gradle (`build.gradle.kts`)
- **`check_recipe_pom.py`**: Validates Java recipes by asserting that the top-level `<artifactId>` matches the recipe folder basename (or `<vertical>-<solution>` for plugins) `[.github/scripts/check_recipe_pom.py:17-20]`. It enforces the Maven compiler release floor (`<maven.compiler.release>`) and checks that custom repositories point exclusively to Maven Central `[.github/scripts/check_recipe_pom.py:21-32]`.
- **`check_recipe_gradle_kts.py`**: Validates Kotlin/Gradle recipes, ensuring project naming conventions, dependency repositories, and Java toolchain targets match CI bounds.

### Go Modules (`go.mod`) and npm Package Manifests (`package.json`)
- **`check_recipe_gomod.py`**: Ensures Go module paths align with the repository layout and checks for pinned direct dependencies.
- **`check_recipe_package_json.py`**: Validates TypeScript `package.json` files against the following rules:
  - **Package Name**: `name` must equal the folder basename or `<vertical>-<solution>` for plugins `[.github/scripts/check_recipe_package_json.py:18-22]`.
  - **Description**: Must match `manifest.description` from `manifest.yaml` when present `[.github/scripts/check_recipe_package_json.py:23-26]`.
  - **Node Engine**: `engines.node` must declare compatibility with Node 22 (`CI_PINNED_NODE_VERSION`) `[.github/scripts/check_recipe_package_json.py:27-28]`.
  - **Registry Directive**: `.npmrc` files must restrict registries to public npm endpoints `[.github/scripts/check_recipe_package_json.py:29-30]`.

Sources:
- `[.github/scripts/check_recipe_pom.py:15-43]()`
- `[.github/scripts/check_recipe_package_json.py:14-44]()`

---

## Diagram: Build Manifest Verification Data Flow
```mermaid
graph TD
    A["RecipeDirectory"] --> B["check_recipe_package_json.py"]
    A --> C["check_recipe_pom.py"]
    A --> D["check_recipe_gomod.py"]
    A --> E["check_recipe_gradle_kts.py"]
    
    B --> F["expected_project_name()"]
    B --> G["_is_public_npm_registry()"]
    
    C --> H["check_artifact_id()"]
    C --> I["_is_maven_central_url()"]
    
    F --> J["DiagnosticOutcome"]
    G --> J
    H --> J
    I --> J
```
Sources:
- `[.github/scripts/check_recipe_package_json.py:75-134]()`
- `[.github/scripts/check_recipe_pom.py:107-155]()`

---

## 2. Environment Variable Declarations Checkers (`check_env_vars_*`)
To prevent runtime configuration failures, static checkers inspect source files across all supported languages to find environment variable reads (e.g., `process.env`, `System.getenv`, `os.Getenv`) and ensure every discovered variable is declared in the recipe's `.env.example` file.

### Language Implementations
- **TypeScript (`check_env_vars_typescript.py`)**: Uses `tree-sitter` and `tree-sitter-typescript` to parse AST nodes like `process.env.VAR`, `process.env["VAR"]`, `import.meta.env.VAR`, destructuring, and fallback defaults (`??` or `||`) `[.github/scripts/check_env_vars_typescript.py:14-22]`.
- **Java (`check_env_vars_java.py`)**: Tokenizes Java source text to extract `System.getenv()`, `System.getenv().get()`, `System.getProperty()`, and `Dotenv` reads across multiline statements `[.github/scripts/check_env_vars_java.py:14-20]`.
- **Kotlin (`check_env_vars_kotlin.py`)**: Tokenizes Kotlin source code to detect `System.getenv()`, `System.getProperty()`, and Elvis operator defaults (`?:`) `[.github/scripts/check_env_vars_kotlin.py:14-20]`.
- **Go (`check_env_vars_go.py`)**: Parses Go source AST to extract `os.Getenv` and `os.LookupEnv` calls.
- **Python (`check_env_vars_python.py`)**: Inspects Python source files for `os.environ` and `os.getenv` accesses.

### Allowlisting Rules
All `check_env_vars_*` scripts share a conservative allowlist of POSIX, locale, runtime flags, and CI-provided variables (`HOME`, `PATH`, `CI`, `NODE_ENV`, `GITHUB_*`, `INTEGRATION_TEST`) that are exempt from `.env.example` declaration requirements `[.github/scripts/check_env_vars_typescript.py:75-122]`, `[.github/scripts/check_env_vars_java.py:87-133]`, `[.github/scripts/check_env_vars_kotlin.py:75-120]`.

Sources:
- `[.github/scripts/check_env_vars_typescript.py:14-128]()`
- `[.github/scripts/check_env_vars_java.py:14-139]()`
- `[.github/scripts/check_env_vars_kotlin.py:14-126]()`

---

## Diagram: Environment Variable Verification Architecture
```mermaid
graph TD
    SRV["RecipeSourceFiles"] --> TS["check_env_vars_typescript.py"]
    SRV --> JV["check_env_vars_java.py"]
    SRV --> KT["check_env_vars_kotlin.py"]
    SRV --> GO["check_env_vars_go.py"]
    SRV --> PY["check_env_vars_python.py"]

    TS --> AST["_is_env_object()"]
    JV --> TOK["_tokenize_java()"]
    KT --> TOKK["_tokenize_kotlin()"]

    AST --> AL["_is_allowed()"]
    TOK --> AL
    TOKK --> AL

    AL -->|Undeclared| DIAG["DiagnosticReport"]
    AL -->|DeclaredOrAllowlisted| PASS["ExitCodeZero"]
```
Sources:
- `[.github/scripts/check_env_vars_typescript.py:125-200]()`
- `[.github/scripts/check_env_vars_java.py:135-211]()`
- `[.github/scripts/check_env_vars_kotlin.py:123-166]()`

---

## 3. Lockfile Security and Integrity Checkers
Lockfiles lock transitive dependencies to specific versions and hashes. The repository enforces strict supply-chain verification on npm and Go lockfiles.

### npm Lockfiles (`check_lockfile_npm.py`)
- **Registry Enforcement**: Asserts that every resolved package URL matches the public npm registry (`registry.npmjs.org`) anchored per URL to prevent domain-suffix bypasses `[.github/scripts/check_lockfile_npm.py:17-19]`, `[.github/scripts/check_lockfile_npm.py:78-80]`.
- **VCS & Path Rejection**: Rejects Git/VCS dependencies (`git://`, `github:`) and local `file:` or `link:` dependencies `[.github/scripts/check_lockfile_npm.py:20-21]`, `[.github/scripts/check_lockfile_npm.py:87-88]`.
- **Integrity Validation**: Verifies that every resolved entry carries a valid Subresource Integrity (SRI) hash (`sha512`, `sha384`, `sha256`, `sha1`) `[.github/scripts/check_lockfile_npm.py:22-23]`, `[.github/scripts/check_lockfile_npm.py:83-85]`.
- **Unsupported Formats**: Detects `pnpm-lock.yaml`, `yarn.lock`, or `bun.lockb` and outputs actionable migration instructions rather than failing silently `[.github/scripts/check_lockfile_npm.py:33-38]`, `[.github/scripts/check_lockfile_npm.py:90-95]`.

### Go Sum Files (`check_lockfile_gosum.py`)
- **`check_lockfile_gosum.py`**: Validates `go.sum` hash entries against cryptographic expectations and public proxy sources, preventing man-in-the-middle module substitution.

Sources:
- `[.github/scripts/check_lockfile_npm.py:14-47]()`
- `[.github/scripts/tests/test_check_lockfile_npm.py:14-25]()`

---

# Page: Repo Skills (.agents/skills)

# Repo Skills (.agents/skills)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipe-checklist.md](docs/recipe-checklist.md)
- [docs/recipe-handbook/README.md](docs/recipe-handbook/README.md)
- [docs/recipe-handbook/anatomy.md](docs/recipe-handbook/anatomy.md)
- [docs/recipe-handbook/manifest.md](docs/recipe-handbook/manifest.md)
- [docs/recipe-handbook/skills-catalog.md](docs/recipe-handbook/skills-catalog.md)
- [docs/recipe-handbook/troubleshooting.md](docs/recipe-handbook/troubleshooting.md)

</details>



Overview of assistant-driven repository skills located in `.agents/skills/` that scaffold, align, validate, and harden recipes. These skills automate internal workflows and developer onboarding [.agents/skills/prepare-python-recipe/SKILL.md:1-35](). 

Repo skills must be strictly distinguished from **plugin skills** shipped to users under `plugins/` [docs/recipe-handbook/skills-catalog.md:10-15](). Repo skills build and maintain this repository, whereas plugin skills are business solutions built *with* the framework.

Title: "Repo Skills Architecture"
```mermaid
graph TD
    NLS["Natural Language Space: User Prompts"] -->|Invokes| RS["Repo Skills (.agents/skills/)"]
    RS -->|Orchestrates| CES["Code Entity Space: Python Scripts & Validators"]
    
    CES --> P1[".agents/skills/prepare-python-recipe/SKILL.md"]
    CES --> P2[".agents/skills/align-recipe-pyproject/scripts/align_pyproject.py"]
    CES --> P3[".agents/skills/extract-python-environment-variables/scripts/extract_env_vars.py"]
    CES --> P4[".agents/skills/generate-python-runnability-test/scripts/generate_runnability_test.py"]
```
Sources: `.agents/skills/prepare-python-recipe/SKILL.md:1-35`, `docs/recipe-handbook/skills-catalog.md:10-15`.

---

## 3.1. Python Recipe Preparation Skills

Python recipe preparation relies on a master orchestration skill, `prepare-python-recipe`, which sequences manifest generation, environment variable extraction, `pyproject.toml` alignment, linting, lock file updating, and runnability testing [.agents/skills/prepare-python-recipe/SKILL.md:1-35](). Sub-skills handle focused tasks: `scaffold-python-recipe` provisions directory skeletons [docs/recipe-handbook/skills-catalog.md:98-111](), `align-recipe-pyproject` standardizes dependency floors and TOML configuration [.agents/skills/align-recipe-pyproject/SKILL.md:1-24](), `extract-python-environment-variables` populates `.env.example` [.agents/skills/extract-python-environment-variables/SKILL.md:1-32](), and `generate-python-runnability-test` creates smoke tests [.agents/skills/generate-python-runnability-test/SKILL.md:1-24]().

For detailed workflows, scripts, templates, and tests, see [Python Recipe Preparation Skills](#3.1).

Sources: `.agents/skills/prepare-python-recipe/SKILL.md:1-35`, `docs/recipe-handbook/skills-catalog.md:98-111]`, `.agents/skills/align-recipe-pyproject/SKILL.md:1-24]`, `.agents/skills/extract-python-environment-variables/SKILL.md:1-32]`, `.agents/skills/generate-python-runnability-test/SKILL.md:1-24]`.

---

## 3.2. make-python-recipe-deployable Skill

The opt-in `make-python-recipe-deployable` skill converts a standard recipe into a containerized, deployable service [docs/recipe-handbook/skills-catalog.md:155-165](). It generates missing serving infrastructure—including `Dockerfile`, `fast_api_app.py`, and `app_utils/` bindings—while ensuring compliance with ADK serving requirements [docs/recipe-handbook/skills-catalog.md:155-178](). Crucially, it is excluded from `prepare-python-recipe` because most recipes do not require server packaging [.agents/skills/prepare-python-recipe/SKILL.md:85-86]().

Title: "Deployable Skill Execution Bridge"
```mermaid
graph TD
    NLS2["Natural Language Space: User Prompt"] -->|Triggers| Skill["make-python-recipe-deployable"]
    Skill -->|Executes| CES2["Code Entity Space: make_deployable.py"]
    CES2 --> Gen["fast_api_app.py"]
    Gen --> DOCKER["Dockerfile"]
    DOCKER -->|Container Build & Probe| VER["Container Verification"]
```
Sources: `.agents/skills/prepare-python-recipe/SKILL.md:85-86`, `docs/recipe-handbook/skills-catalog.md:155-178`.

For a deep dive into detection, gates, generated files, container verification, and outcome taxonomy, see [make-python-recipe-deployable Skill](#3.2).

Sources: `.agents/skills/prepare-python-recipe/SKILL.md:85-86`, `docs/recipe-handbook/skills-catalog.md:155-178`.

---

## 3.3. Review and Oracle Skills

Repository intelligence is supported by automated review rules and a read-only query engine. The `github-pr-review` skill and underlying rules (`.github/review-rules.md`, `.github/review-voice.md`) enforce maintainer tone and programmatic restrictions across pull requests [.github/review-rules.md:1-23](). Concurrently, the `repo-oracle` skill serves as an interactive reference guide, answering architectural and policy queries by reading repository structures without modifying code [docs/recipe-handbook/skills-catalog.md:32-53]().

For details on the review pipeline, style guides, runbooks, question corpuses, and drift checks, see [Review and Oracle Skills](#3.3).

Sources: `.github/review-rules.md:1-23`, `.github/review-voice.md:1-17`, `docs/recipe-handbook/skills-catalog.md:32-53`.

---

# Page: Python Recipe Preparation Skills

# Python Recipe Preparation Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/check_env_vars_go.py](.github/scripts/check_env_vars_go.py)
- [.github/scripts/check_env_vars_typescript.py](.github/scripts/check_env_vars_typescript.py)
- [.github/scripts/check_recipe_pom.py](.github/scripts/check_recipe_pom.py)
- [.github/scripts/tests/test_check_env_vars_go.py](.github/scripts/tests/test_check_env_vars_go.py)
- [.github/scripts/tests/test_check_env_vars_typescript.py](.github/scripts/tests/test_check_env_vars_typescript.py)
- [docs/recipe-checklist.md](docs/recipe-checklist.md)
- [docs/recipe-handbook/README.md](docs/recipe-handbook/README.md)
- [docs/recipe-handbook/anatomy.md](docs/recipe-handbook/anatomy.md)
- [docs/recipe-handbook/manifest.md](docs/recipe-handbook/manifest.md)
- [docs/recipe-handbook/skills-catalog.md](docs/recipe-handbook/skills-catalog.md)
- [docs/recipe-handbook/troubleshooting.md](docs/recipe-handbook/troubleshooting.md)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This wiki page covers the suite of assistant-driven repository skills located under `.agents/skills/` that are designed to scaffold, align, extract configuration, test, and manifest Python recipes in the `adk-recipes` repository [docs/recipe-handbook/skills-catalog.md:6-6](). These repository skills act as developer tooling helpers distinct from user-facing vertical skills or core runtime features [docs/recipe-handbook/skills-catalog.md:10-12](). They ensure that every Python recipe under `core/python/`, `contrib/python/`, or Python-based `plugins/` conforms structurally and logically to the quality gates enforced by CI workflows [docs/recipe-handbook/skills-catalog.md:68-70]().

---

## 1. Master Orchestration: `prepare-python-recipe`

The `prepare-python-recipe` skill serves as the top-level orchestration engine [docs/recipe-handbook/skills-catalog.md:72-76](). It coordinates eight sequential phases to bring an existing Python recipe up to repository standards [docs/recipe-handbook/skills-catalog.md:77-87]:

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserReq["User: 'Make this Python recipe PR-ready'"] --> Master[prepare-python-recipe]
    end
    
    subgraph CodeEntitySpace
        Master --> P1["1. generate-manifest"]
        Master --> P2["2. extract-python-environment-variables"]
        Master --> P3["3. align-recipe-pyproject"]
        Master --> P4["4. ruff format & check"]
        Master --> P5["5. uv lock"]
        Master --> P6["6. generate-python-runnability-test"]
        Master --> P7["7. py_compile & pytest"]
        Master --> P8["8. uv run validate manifest / structure"]
    end
```
*Title: "Execution Pipeline of prepare-python-recipe Bridging Natural Language to Code"*
*Sources: [docs/recipe-handbook/skills-catalog.md:72-87](), [pyproject.toml:40-47]()*

### Eight-Phase Execution Pipeline
1. **Manifest Generation**: Generates `manifest.yaml` if missing, utilizing the `generate-manifest` skill while preserving canonical placeholders [docs/recipe-handbook/skills-catalog.md:79](), [docs/recipe-handbook/manifest.md:18-21]().
2. **Environment Extraction**: Invokes environment variable extraction, injecting `load_dotenv()` and creating or updating `.env.example` [docs/recipe-handbook/skills-catalog.md:80](), [docs/recipe-checklist.md:32-32]().
3. **Pyproject Alignment**: Aligns metadata requirements, Python version floors, and index configuration in `pyproject.toml` [docs/recipe-handbook/skills-catalog.md:81](), [docs/recipe-checklist.md:31-31]().
4. **Lint & Format**: Runs `uv run ruff format` and `uv run ruff check --fix` from the repository root [docs/recipe-checklist.md:116-117]().
5. **Lockfile Generation**: Executes `uv lock` regeneration to track dependency adjustments [docs/recipe-handbook/skills-catalog.md:83](), [docs/recipe-checklist.md:118-118]().
6. **Runnability Test Generation**: Creates `tests/test_runnability.py` and configuration shims [docs/recipe-handbook/skills-catalog.md:84](), [docs/recipe-checklist.md:33-33]().
7. **Verification**: Compiles the test via `py_compile` and runs it using `pytest` [docs/recipe-handbook/skills-catalog.md:85]().
8. **Repo Validation**: Executes `uv run validate manifest` and `uv run validate structure` to catch policy violations [docs/recipe-handbook/skills-catalog.md:86-87](), [docs/recipe-checklist.md:135-136]().

*Sources: [docs/recipe-handbook/skills-catalog.md:72-96](), [docs/recipe-checklist.md:26-36]*

---

## 2. Recipe Scaffolding: `scaffold-python-recipe`

The `scaffold-python-recipe` skill automates the generation of a fresh recipe skeleton using compliant templates from `resources/templates/` [docs/recipe-handbook/skills-catalog.md:99-102](). It eliminates manual boilerplate creation and enforces strict structural naming conventions [docs/recipe-handbook/skills-catalog.md:104-107]().

### Scaffolding Rules and Inputs
* **Output Directories**: Target paths must be established under `contrib/python/`, `core/python/`, or plugin paths [docs/recipe-handbook/skills-catalog.md:104]().
* **Generated Skeleton**: Writes a full starter set including `pyproject.toml`, `app/`, `README.md`, `tests/test_runnability.py`, `.env.example`, and `manifest.yaml` [docs/recipe-handbook/skills-catalog.md:105-107]().
* **Naming Constraints**: Recipe folder names must use lowercase letters and hyphens only matching `^[a-z][a-z-]*$` and be restricted to 30 characters maximum [docs/recipe-handbook/anatomy.md:37-39]().

*Sources: [docs/recipe-handbook/skills-catalog.md:97-110](), [docs/recipe-handbook/anatomy.md:35-40]*

---

## 3. Pyproject Alignment: `align-recipe-pyproject`

The `align-recipe-pyproject` skill normalizes recipe `pyproject.toml` files using comment-preserving TOML editors and YAML processors [docs/recipe-handbook/skills-catalog.md:111-117]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        AlignReq["User: 'Align pyproject.toml standards'"] --> Script[align_recipe_pyproject]
    end

    subgraph CodeEntitySpace
        Script --> Rule1["no-local-ruff-config"]
        Script --> Rule2["python-version-floor >=3.11"]
        Script --> Rule3["project-name-matches-folder"]
        Script --> Rule4["description-matches-manifest"]
        Script --> Rule5["default-pypi-index"]
        Script --> Rule6["stale-python-version-refs"]
        Script --> Rule7["runnability-test-in-testpaths"]
    end
```
*Title: "Rule Enforcement Map in align-recipe-pyproject"*
*Sources: [docs/recipe-handbook/skills-catalog.md:111-124](), [pyproject.toml:69-92]*

### Validation and Auto-Fix Rules
| Rule ID | Description | Auto-Fix Behavior |
| :--- | :--- | :--- |
| `no-local-ruff-config` | Recipe `pyproject.toml` must omit local `[tool.ruff*]` blocks. | Removes standalone tables [docs/recipe-handbook/troubleshooting.md:43-44](). |
| `python-version-floor` | `requires-python` must accept Python 3.11 or newer (`>=3.11`). | Rewrites lower bounds [docs/recipe-handbook/troubleshooting.md:47](). |
| `project-name-matches-folder` | Project name must equal folder basename. | Sets project name [docs/recipe-handbook/troubleshooting.md:45](). |
| `description-matches-manifest` | Project description must match `manifest.description` when present. | Synchronizes descriptions [docs/recipe-handbook/troubleshooting.md:46](). |
| `default-pypi-index` | `[[tool.uv.index]]` must define a default public PyPI entry. | Appends entry if missing [docs/recipe-handbook/troubleshooting.md:49](). |
| `stale-python-version-refs` | Scans text files for references to unsupported Python versions. | Report-only diagnostic [docs/recipe-handbook/skills-catalog.md:111-123](). |
| `runnability-test-in-testpaths` | Pytest `testpaths` configuration must cover runnability tests. | Report-only diagnostic [docs/recipe-handbook/skills-catalog.md:111-123](). |

*Sources: [docs/recipe-handbook/skills-catalog.md:111-124](), [docs/recipe-handbook/troubleshooting.md:40-50]*

---

## 4. Environment Variable Extraction: `extract-python-environment-variables`

The `extract-python-environment-variables` skill scans non-test Python files for environment variable accesses using AST parsing and manages `.env.example` file generation [docs/recipe-handbook/skills-catalog.md:125-133]().

### Core Behaviors
* **Access Patterns Captured**: Scans for `os.environ[...]`, `os.environ.get(...)`, `os.getenv(...)`, and `os.environ.setdefault(...)`. Only `UPPER_SNAKE_CASE` variable identifiers are recorded [docs/recipe-handbook/skills-catalog.md:125-130]().
* **Safe `.env.example` Writer**: Implements strict user-edit safety. Lines not authored by the skill are preserved; placeholders downgrade to `<TODO: update-this-value>` when necessary [docs/recipe-handbook/skills-catalog.md:134-139]().
* **Bootstrap Injection**: Injects `load_dotenv()` into package `__init__.py` files alongside dependency declarations [docs/recipe-checklist.md:78-79]().

*Sources: [docs/recipe-handbook/skills-catalog.md:125-140](), [docs/recipe-checklist.md:76-80]*

---

## 5. Runnability Test Generation: `generate-python-runnability-test`

The `generate-python-runnability-test` skill scaffolds `tests/test_runnability.py` to ensure module imports succeed without live external side effects [docs/recipe-handbook/skills-catalog.md:141-147]().

### AST Inspection and Mock Generation
* **Side-Effect Detection**: Parses `agent.py` and ancestor package `__init__.py` files via AST traversal to detect initialization routines like `vertexai.init` or `google.auth.default` [docs/recipe-handbook/skills-catalog.md:141-147]().
* **Guarded Test Structure**: When side effects or environment variables (`INTEGRATION_TEST`, `GOOGLE_CLOUD_PROJECT`) are detected, the skill generates a guarded test leveraging `unittest.mock.patch` blocks around the module import [docs/recipe-handbook/skills-catalog.md:141-147]().
* **Path Shim Management**: Evaluates import support rules and writes a `tests/conftest.py` path shim when the recipe root is otherwise absent from `sys.path` [docs/recipe-handbook/skills-catalog.md:141-153]().

*Sources: [docs/recipe-handbook/skills-catalog.md:141-153](), [docs/recipe-checklist.md:81-82]*

---

## 6. Manifest Generation: `generate-manifest`

The universal `generate-manifest` skill inspects recipe files, infers metadata fields, and writes out a valid `manifest.yaml` [docs/recipe-handbook/skills-catalog.md:56-66]().

### Manifest Generation Rules
* **Inferred Fields**: Automatically determines recipe `language`, `type` (`standalone` vs `module`), and initial `status` (`active`) [docs/recipe-handbook/manifest.md:29-49]().
* **Mandatory Ownership Placeholders**: Leaves `ownership.team` and `ownership.poc` marked with explicit placeholder strings so human contributors supply verified identifiers prior to PR submission [docs/recipe-handbook/manifest.md:18-21]().
* **Validation Check**: Can be verified immediately using `uv.lock` and structural validation tooling [docs/recipe-handbook/manifest.md:26-28]().

*Sources: [docs/recipe-handbook/skills-catalog.md:56-67](), [docs/recipe-handbook/manifest.md:1-40]*

---

# Page: make-python-recipe-deployable Skill

# make-python-recipe-deployable Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/recipe-docker-build.yml](.github/workflows/recipe-docker-build.yml)
- [docs/recipe-checklist.md](docs/recipe-checklist.md)
- [docs/recipe-handbook/README.md](docs/recipe-handbook/README.md)
- [docs/recipe-handbook/anatomy.md](docs/recipe-handbook/anatomy.md)
- [docs/recipe-handbook/manifest.md](docs/recipe-handbook/manifest.md)
- [docs/recipe-handbook/skills-catalog.md](docs/recipe-handbook/skills-catalog.md)
- [docs/recipe-handbook/troubleshooting.md](docs/recipe-handbook/troubleshooting.md)
- [tools/check_exemptions.py](tools/check_exemptions.py)
- [tools/tests/test_check_exemptions.py](tools/tests/test_check_exemptions.py)

</details>



## Purpose and Scope

The `make-python-recipe-deployable` skill and its backing implementation (`.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py`) prepare Python recipes for containerized deployment [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:1-8](). The skill generates required serving files, injects necessary application boilerplate, configures dependencies, and optionally verifies container builds using Docker [.agents/skills/make-python-recipe-deployable/SKILL.md:1-18](). It explicitly **does not** deploy infrastructure or push images to a registry [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:6-8]().

Sources: [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:1-8](), [.agents/skills/make-python-recipe-deployable/SKILL.md:1-18]()

---

## Execution Flow and Architecture

The tool operates via a structured execution pipeline managed by `.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py`: it first runs static detection and safety **gates**, then provisions required files, modifies project configurations, and finally executes an optional container verification cycle if a container runtime is present [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:13-90]().

Title: "Pipeline Execution Architecture"
```mermaid
graph TD
    Title["Pipeline Execution Architecture"]
    Start["EntryPoint: make_deployable.py"] --> FindPkg["find_agent_package()"]
    FindPkg --> GateCheck["check_adk_version_floor()"]
    GateCheck --> LegacyCheck["check_legacy_app_utils()"]
    LegacyCheck --> InfraCheck["detect_backing_infra()"]
    InfraCheck --> GenFiles["generate_serving_files()"]
    GenFiles --> UpDeps["update_pyproject_dependencies()"]
    UpDeps --> EnsureObj["ensure_app_object()"]
    EnsureObj --> VerifyCon["VerifyContainerBuild()"]
```
Sources: [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:13-116]()

---

## Detection and Gates

Gates execute before any file modifications take place. If a gate fails, execution stops immediately to prevent writing invalid or dangerous configurations [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:13-16]().

### Key Checks and Functions
* **`agent-package`**: Located via `find_agent_package()` [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:18-21](). It deliberately searches for the shallowest package while ignoring `.venv` and nested decoys [.agents/skills/make-python-recipe-deployable/tests/test_make_deployable.py:126-154]().
* **`adk-version-floor`**: Validated by `check_adk_version_floor()` which checks that `pyproject.toml` lists a `google-adk` version specifier compatible with `deployability.min_google_adk` defined in `.github/policy.yml` [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:23-38](). Recipes with strict ceilings trigger a `NEEDS_INPUT` outcome and halt execution [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:32-37]().
* **`legacy-app-utils`**: Inspected via `check_legacy_app_utils()` against legacy ASP-era modules (`telemetry.py`, `deploy.py`, etc.) [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:39-46](). Presence halts execution.
* **`backing-infra`**: Detected via `detect_backing_infra()` for external infrastructure dependencies (`terraform/`, `infra/`, etc.) [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:47-55]().

Title: "Gate Evaluation Subsystem"
```mermaid
graph TD
    Title["Gate Evaluation Subsystem"]
    Input["RecipePath"] --> FnFind["find_agent_package()"]
    FnFind --> FnVer["check_adk_version_floor()"]
    FnVer -->|Valid| FnLeg["check_legacy_app_utils()"]
    FnVer -->|Invalid| ExitNeedsInput["Return NEEDS_INPUT"]
    FnLeg -->|Clean| FnInfra["detect_backing_infra()"]
    FnLeg -->|LegacyDetected| ExitNeedsInput2["Return NEEDS_INPUT"]
    FnInfra --> ProceedGen["ProceedToGeneration"]
```
Sources: [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:13-55](), [.agents/skills/make-python-recipe-deployable/tests/test_make_deployable.py:126-190]()

---

## Generated Files and Modifications

Once gates pass, the skill provisions standard serving files from `resources/templates/` and injects necessary configurations into existing manifests and project files [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:57-89]().

| File Path | Purpose & Implementation |
| :--- | :--- |
| `fast_api_app.py` | Sets up the core FastAPI application using `google.adk.cli.fast_api.get_fast_api_app` and lifespan contexts [.agents/skills/make-python-recipe-deployable/resources/templates/fast_api_app.py:52-83]() |
| `app_utils/services.py` | Implements process-wide session and artifact service registration under `shared://` URIs [.agents/skills/make-python-recipe-deployable/resources/templates/app_utils/services.py:15-82]() |
| `app_utils/a2a.py` | Registers Agent2Agent (A2A) JSON-RPC routes and dynamic agent cards [.agents/skills/make-python-recipe-deployable/resources/templates/app_utils/a2a.py:15-178]() |
| `app_utils/reasoning_engine_adapter.py` | Implements the `reasoning_engine` HTTP contract for Vertex AI Console and Gemini Enterprise [.agents/skills/make-python-recipe-deployable/resources/templates/app_utils/reasoning_engine_adapter.py:15-126]() |
| `Dockerfile` | Container spec using `python:3.12-slim`, installing `uv`, copying locks, and running `uvicorn` [.agents/skills/make-python-recipe-deployable/resources/templates/Dockerfile:15-32]() |

Sources: [.agents/skills/make-python-recipe-deployable/resources/templates/fast_api_app.py:1-96](), [.agents/skills/make-python-recipe-deployable/resources/templates/app_utils/services.py:1-82](), [.agents/skills/make-python-recipe-deployable/resources/templates/app_utils/a2a.py:1-178](), [.agents/skills/make-python-recipe-deployable/resources/templates/app_utils/reasoning_engine_adapter.py:1-126](), [.agents/skills/make-python-recipe-deployable/resources/templates/Dockerfile:1-32]()

---

## Container Verification and Outcome Taxonomy

The skill evaluates container build viability when Docker is available. The outcome is determined by combining infrastructure requirements and verification evidence [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:92-132]().

| Outcome | Description | `manifest.deployable` Status |
| :--- | :--- | :--- |
| `deployable-verified` | No bespoke infrastructure required; image built and verified. | Set to `true` (on evidence) [.agents/skills/make-python-recipe-deployable/SKILL.md:53]() |
| `deployable-unverified` | No bespoke infrastructure required; static generation complete, but unbuilt. | Set to `true` (on static checks) [.agents/skills/make-python-recipe-deployable/SKILL.md:54]() |
| `containerized-verified` | Container built and verified, but requires external backing infrastructure. | Left unset [.agents/skills/make-python-recipe-deployable/SKILL.md:55]() |
| `containerized-unverified` | Requires external backing infrastructure and unbuilt. | Left unset [.agents/skills/make-python-recipe-deployable/SKILL.md:56]() |
| `verification-failed` | Docker was available, but the build or probe failed. | Left unset (pre-existing flag retracted) [.agents/skills/make-python-recipe-deployable/SKILL.md:57]() |
| `verification-inconclusive` | Verification was attempted but environmental limits blocked execution. | Set if earned via static checks [.agents/skills/make-python-recipe-deployable/SKILL.md:58]() |
| `blocked` | Run stopped due to gate violations, hard errors, or missing `app` objects. | Untouched (stale flags retracted on disqualification) [.agents/skills/make-python-recipe-deployable/SKILL.md:59]() |

Sources: [.agents/skills/make-python-recipe-deployable/SKILL.md:42-60](), [.agents/skills/make-python-recipe-deployable/scripts/make_deployable.py:92-132]()

---

## Testing Suite

Tests for the skill are implemented under `tests/test_make_deployable.py`, relying on fixtures defined in `tests/conftest.py` [.agents/skills/make-python-recipe-deployable/tests/test_make_deployable.py:1-3116](), [.agents/skills/make-python-recipe-deployable/tests/conftest.py:1-24](). The test suite places heavy emphasis on validating gate behaviors, version floor enforcement, and anti-clobber rules for existing custom files [.agents/skills/make-python-recipe-deployable/tests/test_make_deployable.py:14-20]().

Sources: [.agents/skills/make-python-recipe-deployable/tests/test_make_deployable.py:1-20](), [.agents/skills/make-python-recipe-deployable/tests/conftest.py:1-24]()

---

# Page: Review and Oracle Skills

# Review and Oracle Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/review-rules.md](.github/review-rules.md)
- [.github/schemas/plugin-schema.json](.github/schemas/plugin-schema.json)
- [.github/scripts/recipe_images_matrix.py](.github/scripts/recipe_images_matrix.py)
- [.github/scripts/tests/test_ai_workflow_hardening.py](.github/scripts/tests/test_ai_workflow_hardening.py)
- [.github/scripts/tests/test_check_recipe_lint_config.py](.github/scripts/tests/test_check_recipe_lint_config.py)
- [.github/scripts/tests/test_dependabot_config.py](.github/scripts/tests/test_dependabot_config.py)
- [.github/scripts/tests/test_house_rules_workflow.py](.github/scripts/tests/test_house_rules_workflow.py)
- [.github/scripts/tests/test_recipe_images_matrix.py](.github/scripts/tests/test_recipe_images_matrix.py)
- [.github/style.md](.github/style.md)
- [.github/workflows/_ai-pr-review-core.yml](.github/workflows/_ai-pr-review-core.yml)
- [.github/workflows/ai-pr-review-house-rules.yml](.github/workflows/ai-pr-review-house-rules.yml)
- [.github/workflows/java-format.yml](.github/workflows/java-format.yml)
- [docs/recipe-handbook/plugins.md](docs/recipe-handbook/plugins.md)
- [tools/affected_recipes.py](tools/affected_recipes.py)
- [tools/tests/test_affected_recipes.py](tools/tests/test_affected_recipes.py)
- [tools/tests/test_docs_manifest.py](tools/tests/test_docs_manifest.py)
- [tools/tests/test_validate.py](tools/tests/test_validate.py)

</details>



This page details the implementation, data flows, and operational boundaries of the repository's AI-assisted review mechanisms, governance rules, and the `repo-oracle` administrative agent skill. These systems enforce strict mechanical and stylistic compliance across all recipes (`core/`, `contrib/`, `plugins/`) without requiring manual intervention for routine errors.

---

## 1. The `github-pr-review` Skill & AI Review Architecture

The `github-pr-review` repo skill and its associated GitHub Actions core workflows (`_ai-pr-review-core.yml`, `ai-pr-review-house-rules.yml`) orchestrate automated pull request evaluations. Review rules and voice standards are injected directly into reviewer prompts at runtime. Security properties and hardening tests are enforced via `.github/scripts/tests/test_ai_workflow_hardening.py` and `.github/scripts/tests/test_house_rules_workflow.py`.

Title: AI Review Pipeline Architecture
```mermaid
graph TD
    NaturalLanguageSpace["Natural Language Space: Pull Request Diff"] --> WorkflowCode["Code Entity Space: _ai-pr-review-core.yml"]
    WorkflowCode --> PromptInjection["Prompt Injection Stage"]
    PromptInjection --> ReviewRules["Code Entity Space: .github/review-rules.md"]
    PromptInjection --> ReviewVoice["Code Entity Space: .github/review-voice.md"]
    ReviewRules --> HouseRulesScript["Code Entity Space: check_house_rules.py"]
    ReviewVoice --> PostScript["Code Entity Space: post_review_comments.py"]
    HouseRulesScript --> ValidationGate["Mechanical Validation & CI Gate"]
    PostScript --> PRComments["Generated PR Comments with Severity Tags"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class NaturalLanguageSpace,WorkflowCode,PromptInjection,ReviewRules,ReviewVoice,HouseRulesScript,PostScript,ValidationGate,PRComments default;
```

Sources: [.github/workflows/_ai-pr-review-core.yml:1-123](), [.github/workflows/ai-pr-review-house-rules.yml:1-104](), [.github/scripts/tests/test_ai_workflow_hardening.py:14-130](), [.github/scripts/tests/test_house_rules_workflow.py:14-125]()

---

## 2. Repository Review Rules and Voice Enforcement

Repository review guidelines are maintained in `.github/review-rules.md` and `.github/review-voice.md`. These files serve as the single source of truth for AI reviewers, mechanical checkers (`check_house_rules.py`), and the `github-pr-review` skill.

### Rule Classifications and Identifiers
Rule identifiers (`H1` through `H49+`) are permanent and never re-used. Rules are categorized into explicit directives:
- **CI-FAIL vs Advisory**: Rules marked `CI-FAIL` block the build; rules marked `advisory` are documentation requirements or notices that do not fail CI [.github/review-rules.md:60-64]().
- **Banned Recommendations**: AI reviewers are explicitly instructed never to suggest anti-patterns such as deprecated model literals (`gemini-2.0-flash` or `gemini-2.5-flash`), local `ruff.toml` configurations inside recipes, `pip`/`poetry` package managers, or `load_dotenv()` calls inside `agent.py` [.github/review-rules.md:65-125]().

### Voice Calibration Registers
Review comments adhere to strict linguistic registers defined in `.github/review-voice.md`, ensuring constructive, non-blocking tone structures. Severity tags (`[CRITICAL]`, `[MAJOR]`, `[MINOR]`) are appended mechanically by `post_review_comments.py` based on lane evaluations.

Sources: [.github/review-rules.md:26-125](), [.github/review-voice.md:23-103]()

---

## 3. The `repo-oracle` Repo Skill

The `repo-oracle` skill (`.agents/skills/repo-oracle/SKILL.md`) acts as an administrative stand-in, answering governance, CI behavior, policy limit, and repository layout questions when maintainers are unavailable.

Title: Oracle Skill Execution Flow
```mermaid
graph TD
    NLQuery["Natural Language Space: User Governance Question"] --> OracleSkill["Code Entity Space: .agents/skills/repo-oracle/SKILL.md"]
    OracleSkill --> ReadOnlyExecution["Read-Only Execution Phase"]
    ReadOnlyExecution --> RunbooksRef["Code Entity Space: reference/runbooks.md"]
    ReadOnlyExecution --> CorpusRef["Code Entity Space: reference/question-corpus.md"]
    ReadOnlyExecution --> DriftRef["Code Entity Space: reference/drift-checks.md"]
    RunbooksRef --> OracleResponse["Generated Oracle Response prefixed with Generated by Oracle"]
    CorpusRef --> OracleResponse
    DriftRef --> OracleResponse

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
    class NLQuery,OracleSkill,ReadOnlyExecution,RunbooksRef,CorpusRef,DriftRef,OracleResponse default;
```

### Operational Constraints and Guarantees
- **Strictly Read-Only**: The oracle never edits, commits, comments, labels, or executes mutating git or GitHub commands [`.agents/skills/repo-oracle/SKILL.md:15-19`]().
- **The Phone Rule**: The oracle operates without access to the caller's working tree or screen; it answers exclusively from the committed state of the repository [`.agents/skills/repo-oracle/SKILL.md:33-53`]().
- **Mandatory Marker**: Every response must open with the exact phrase `Generated by Oracle` to distinguish authorized oracle outputs from general AI prose [`.agents/skills/repo-oracle/SKILL.md:101-108`]().

Sources: [.agents/skills/repo-oracle/SKILL.md:1-129]()

---

## 4. Documentation Standards (`.github/style.md`)

Documentation under `docs/` must strictly comply with formatting, voice, and structural requirements enforced by `.github/style.md`.

- **Structure**: Headings state claims rather than generic topics (e.g., "Every recipe declares a team owner" instead of "Ownership"). Sentences that add no distinct information are removed [.github/style.md:9-16]().
- **Voice**: Active voice is mandatory. Plain English is preferred over jargon or signposts (`as we saw above`) [.github/style.md:22-32]().
- **Banned Words**: Fillers (`simply`, `just`, `basically`), hedges (`generally`, `usually`), and weasels (`robust`, `seamless`, `cutting-edge`) are prohibited unless load-bearing [.github/style.md:34-45]().
- **Word Budgets**: Every document declares its target and hard cap word counts in an HTML comment on line 1 (e.g., `<!-- word count: 285 (target 300, cap 500) -->`) [.github/style.md:51-61]().
- **Two-Pass Discipline**: Authors must use a two-pass workflow: Draft (get information down) followed by Cut (deletion-only pass targeting a 20% reduction without rephrasing) [.github/style.md:71-76]().

Sources: [.github/style.md:1-76]()

---

← [Checklist](../docs/recipe-checklist.md) · [Handbook](../docs/recipe-handbook/README.md)

---

# Page: CI/CD and Repository Automation

# CI/CD and Repository Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dependabot-housekeeping.yml](.github/workflows/dependabot-housekeeping.yml)
- [.github/workflows/global-checks.yml](.github/workflows/global-checks.yml)
- [.github/workflows/java-tests.yml](.github/workflows/java-tests.yml)
- [.github/workflows/kotlin-format.yml](.github/workflows/kotlin-format.yml)
- [.github/workflows/kotlin-tests.yml](.github/workflows/kotlin-tests.yml)
- [.github/workflows/python-dependency-policy.yml](.github/workflows/python-dependency-policy.yml)
- [.github/workflows/python-format.yml](.github/workflows/python-format.yml)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [.github/workflows/python-validate-recipe.yml](.github/workflows/python-validate-recipe.yml)
- [.github/workflows/typescript-tests.yml](.github/workflows/typescript-tests.yml)

</details>



This page provides an overview of the GitHub Actions estate and repository automation tooling within `google/adk-recipes`. The automation architecture is structured around rigorous quality gates, AI-assisted code review and issue triage, deterministic dependency management, and container image builds. 

Because this is a parent page, the sections below offer high-level summaries of each automation domain. For detailed specifications, hardening mechanics, and script implementations, refer to the respective child pages.

---

### CI/CD Pipeline Architecture

The following diagram maps high-level automation domains (Natural Language Space) to their corresponding GitHub Actions workflow files and core automation scripts (Code Entity Space).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace" [Natural Language Space]
        QC["Language Quality Gates"]
        AI_REV["AI PR Review"]
        AI_TRI["AI Issue Triage"]
        DEP["Dependency Hygiene"]
        INFRA["Container Images & Cloud"]
    end

    subgraph "CodeEntitySpace" [Code Entity Space]
        WF_TEST[".github/workflows/python-tests.yml"]
        WF_FMT[".github/workflows/python-format.yml"]
        WF_TS[".github/workflows/typescript-tests.yml"]
        WF_KT[".github/workflows/kotlin-tests.yml"]
        WF_POL[".github/workflows/python-dependency-policy.yml"]
        WF_HOUSE[".github/workflows/dependabot-housekeeping.yml"]
        WF_VAL[".github/workflows/python-validate-recipe.yml"]
    end

    QC --> WF_TEST
    QC --> WF_FMT
    QC --> WF_TS
    QC --> WF_KT
    QC --> WF_VAL
    DEP --> WF_POL
    DEP --> WF_HOUSE
```
Sources: [.github/workflows/python-tests.yml:1-40](), [.github/workflows/python-format.yml:1-33](), [.github/workflows/typescript-tests.yml:1-40](), [.github/workflows/kotlin-tests.yml:1-40](), [.github/workflows/python-dependency-policy.yml:1-45](), [.github/workflows/dependabot-housekeeping.yml:1-40](), [.github/workflows/python-validate-recipe.yml:1-30]()

---

## 4.1 Language Quality Gates

Language quality gates enforce formatting, static analysis, type checking, unit tests, and validation checks across Python, Java, Kotlin, Go, and TypeScript recipes. Workflows utilize affected recipe detection to avoid redundant matrix test executions [.github/workflows/python-tests.yml:3-6]().

Key mechanisms include:
* **Matrix Detection**: Analyzing git diffs to target only modified recipes or infrastructure files [.github/workflows/python-tests.yml:43-50](), [.github/workflows/typescript-tests.yml:78-86](), [.github/workflows/kotlin-tests.yml:54-62]().
* **Formatting and Linting**: Running linters and formatters such as Ruff for Python [.github/workflows/python-format.yml:3-5]() and ktlint for Kotlin [.github/workflows/kotlin-format.yml:3-16]().
* **Recipe Validation**: Validating schema, manifest constraints, and language-specific rules [.github/workflows/python-validate-recipe.yml:1-7]().

For details, see [Language Quality Gates](#4.1).

Sources: [.github/workflows/python-tests.yml:1-40](), [.github/workflows/python-format.yml:1-33](), [.github/workflows/typescript-tests.yml:1-40](), [.github/workflows/kotlin-format.yml:1-30](), [.github/workflows/kotlin-tests.yml:1-40](), [.github/workflows/java-tests.yml:1-40](), [.github/workflows/python-validate-recipe.yml:1-30]()

---

## 4.2 AI PR Review Pipeline

The AI PR review pipeline orchestrates automated pull request reviews using core workflows like `_ai-pr-review-core.yml`. It handles diff preparation, finding parsing, and inline comment posting while enforcing strict security boundaries for fork contributions.

Key mechanisms include:
* **Security Boundaries**: Separating unprivileged fork execution from privileged review submission via dedicated runner lanes.
* **House Rules Lane**: Enforcing style guides, voice profiles, and repository-specific code patterns.

For details, see [AI PR Review Pipeline](#4.2).

Sources: [.github/workflows/global-checks.yml:1-25]()

---

## 4.3 AI Issue Triage and Response

The AI issue triage system automatically classifies new issues, applies labels, and routes inquiries using automated triggers and scheduled sweeps. 

Key mechanisms include:
* **Event Routing**: Immediate triage on open/reopen events via automated workflows.
* **Scheduled Safety Net**: Periodic execution to catch unlabelled or missed backlog items.
* **Exclusions**: Bypassing recipe proposals from automated AI labeling to ensure they receive human review.

For details, see [AI Issue Triage and Response](#4.3).

Sources: [.github/workflows/global-checks.yml:1-25]()

---

## 4.4 Dependency Hygiene and Housekeeping

Dependency management balances security advisories against review overhead by suppressing version-update noise while enforcing strict lockfile integrity.

Key mechanisms include:
* **Lockfile Policy**: Running validation checks on lockfiles and pyproject configurations to ensure sync and hash integrity [.github/workflows/python-dependency-policy.yml:1-15]().
* **Orphan Cleanup**: Closing PRs left stranded by recipe renames or removals via house-keeping workflows [.github/workflows/dependabot-housekeeping.yml:1-12]().

For details, see [Dependency Hygiene and Housekeeping](#4.4).

Sources: [.github/workflows/python-dependency-policy.yml:1-45](), [.github/workflows/dependabot-housekeeping.yml:1-40]()

---

## 4.5 Container Images and Cloud Infrastructure

Container and cloud automation handles multi-recipe container image builds, vulnerability scanning, and cloud deployment pipelines.

Key mechanisms include:
* **Matrix Building**: Automatically generating build matrices for recipes requiring containerization.
* **Vulnerability Scanning**: Integrating security scanners against container registry artifacts.
* **Workload Identity Federation**: Authenticating securely with cloud providers without storing long-lived service account keys.

For details, see [Container Images and Cloud Infrastructure](#4.5).

Sources: [.github/workflows/global-checks.yml:1-25]()

---

# Page: Language Quality Gates

# Language Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/tests/test_check_recipe_pom.py](.github/scripts/tests/test_check_recipe_pom.py)
- [.github/workflows/_ai-issue-triage-core.yml](.github/workflows/_ai-issue-triage-core.yml)
- [.github/workflows/dependabot-auto-merge.yml](.github/workflows/dependabot-auto-merge.yml)
- [.github/workflows/dependabot-housekeeping.yml](.github/workflows/dependabot-housekeeping.yml)
- [.github/workflows/global-checks.yml](.github/workflows/global-checks.yml)
- [.github/workflows/go-validate-recipe.yml](.github/workflows/go-validate-recipe.yml)
- [.github/workflows/java-tests.yml](.github/workflows/java-tests.yml)
- [.github/workflows/java-validate-recipe.yml](.github/workflows/java-validate-recipe.yml)
- [.github/workflows/kotlin-format.yml](.github/workflows/kotlin-format.yml)
- [.github/workflows/kotlin-tests.yml](.github/workflows/kotlin-tests.yml)
- [.github/workflows/kotlin-validate-recipe.yml](.github/workflows/kotlin-validate-recipe.yml)
- [.github/workflows/python-dependency-policy.yml](.github/workflows/python-dependency-policy.yml)
- [.github/workflows/python-format.yml](.github/workflows/python-format.yml)
- [.github/workflows/python-tests.yml](.github/workflows/python-tests.yml)
- [.github/workflows/python-validate-recipe.yml](.github/workflows/python-validate-recipe.yml)
- [.github/workflows/typescript-tests.yml](.github/workflows/typescript-tests.yml)
- [.github/workflows/typescript-validate-recipe.yml](.github/workflows/typescript-validate-recipe.yml)
- [contrib/java/financial-advisor/pom.xml](contrib/java/financial-advisor/pom.xml)
- [contrib/java/time-series-forecasting/pom.xml](contrib/java/time-series-forecasting/pom.xml)
- [contrib/kotlin/financial-advisor/build.gradle.kts](contrib/kotlin/financial-advisor/build.gradle.kts)
- [contrib/kotlin/llm-auditor/build.gradle.kts](contrib/kotlin/llm-auditor/build.gradle.kts)
- [contrib/typescript/financial-advisor/package.json](contrib/typescript/financial-advisor/package.json)

</details>



### Purpose and Scope

The `adk-recipes` codebase houses multi-language agent recipes across `core/`, `contrib/`, and `skills/`. Section 4.1 details the GitHub Actions workflows, static analysis configurations, and script-driven matrix engines that enforce code formatting, linting, type-check, validate-recipe and unit test workflows across Python, Java, Kotlin, Go, and TypeScript, alongside documentation link validity.

Sources: [.github/workflows/python-format.yml:1-156](), [.github/workflows/python-tests.yml:1-308](), [.github/workflows/typescript-tests.yml:1-185](), [.github/workflows/go-validate-recipe.yml:1-100](), [.github/workflows/java-validate-recipe.yml:1-100](), [.github/workflows/kotlin-validate-recipe.yml:1-100]()

---

### Affected Recipe Matrix Detection

Rather than executing full test suites for every language tree on every pull request, CI workflows employ dynamic path analysis and manifest inspection to isolate affected recipes into a matrix job.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["PullRequestTrigger"] --> B["DiffFilesDetection"]
        B --> C["FilterChangedPaths"]
    end
    subgraph "CodeEntitySpace"
        C --> D["affected_recipes.py:main()"]
        D --> E["validate_manifest.py:load_manifest()"]
        E --> F["is_language_recipe()"]
        F --> G["find_recipe_dir()"]
        G --> H["GitHubActionsMatrixJSON"]
    end
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
```
*Diagram 1: Natural language trigger mapping to matrix detection functions in code.*

The detection engine parses `manifest.yaml` files inside changed directories to confirm recipe boundaries and target languages. Shell helpers and `tools/affected_recipes.py` map raw file paths to specific recipe directories across all supported runtimes.

| Language   | Detection Script / Helper         | Manifest Rule                  | Matrix Output             |
|------------|-----------------------------------|--------------------------------|---------------------------|
| Python     | `.github/workflows/python-tests.yml` | `language: python`             | JSON Array of recipe paths|
| TypeScript | `.github/workflows/typescript-tests.yml` | `language: typescript`         | JSON Array of recipe paths|
| Go         | `.github/workflows/go-validate-recipe.yml` | `language: go`                 | JSON Array of recipe paths|
| Java       | `.github/workflows/java-tests.yml` | `language: java`               | JSON Array of recipe paths|
| Kotlin     | `.github/workflows/kotlin-tests.yml` | `language: kotlin`             | JSON Array of recipe paths|

Sources: [.github/workflows/python-tests.yml:78-175](), [.github/workflows/python-validate-recipe.yml:54-110](), [.github/workflows/typescript-tests.yml:132-185](), [.github/workflows/go-validate-recipe.yml:54-110](), [.github/workflows/java-validate-recipe.yml:54-110](), [.github/workflows/kotlin-validate-recipe.yml:54-110]()

---

### Python Quality Gates

Python recipes are guarded by a suite of workflows ensuring formatting standards via `ruff`, linting against security and code style rules, static type-checking via `mypy`, dependency policy enforcement, and unit test execution.

```mermaid
graph TD
    subgraph "PythonValidationPipeline"
        I["python-format.yml"] --> J["ruff format --force-exclude"]
        I --> K["ruff check --no-cache"]
        L["python-validate-recipe.yml"] --> M["check_env_vars.py"]
        L --> N["check_recipe_pyproject.py"]
        O["python-tests.yml"] --> P["pytest --import-mode=importlib"]
    end

    style I fill:#fff,stroke:#000,stroke-width:1px
    style L fill:#fff,stroke:#000,stroke-width:1px
    style O fill:#fff,stroke:#000,stroke-width:1px
```
*Diagram 2: Python validation execution pathways spanning format, policy checks, and unit tests.*

Ruff configurations are centralized in the root `pyproject.toml`, defining rule sets, exclusions, and import sorting standards.

Sources: [pyproject.toml:1-122](), [.github/workflows/python-format.yml:1-156](), [.github/workflows/python-tests.yml:1-308](), [.github/workflows/python-validate-recipe.yml:1-167]()

---

### TypeScript, Go, Java, and Kotlin Quality Gates

Non-Python languages maintain independent format, lint, type-check, validate-recipe, and test workflows patterned after the matrix detection architecture:

* **TypeScript**: Validates node modules, lockfiles (`package-lock.json`, `pnpm-lock.yaml`, `yarn.lock`, `bun.lock`), package configuration (`check_recipe_package_json.py`), and executes `tsconfig*.json` compilations, typechecking (`tsc --noEmit`), and vitest runners across `core/`, `contrib/`, and `plugins/`.
* **Go**: Validates `go.mod` metadata rules (`check_recipe_gomod.py`) and `go.sum` lockfile checksum validation (`check_lockfile_gosum.py`), alongside module tests and compilation checks.
* **Java**: Scans for `pom.xml` rules (`check_recipe_pom.py`) ensuring artifact IDs match folder basenames, Java compiler release properties are within bounds (`contrib/java/financial-advisor/pom.xml`, `contrib/java/time-series-forecasting/pom.xml`), and running Maven build and test suites.
* **Kotlin**: Evaluates Kotlin DSL build scripts (`build.gradle.kts`) via `check_recipe_gradle_kts.py`, environment variable checks (`check_env_vars_kotlin.py`), verifying JVM target compatibility (e.g. JVM 17 bytecode via toolchains) and unit test execution (`contrib/kotlin/financial-advisor/build.gradle.kts`).

Sources: [.github/workflows/typescript-validate-recipe.yml:1-100](), [.github/workflows/typescript-tests.yml:1-185](), [.github/workflows/go-validate-recipe.yml:1-100](), [.github/workflows/java-validate-recipe.yml:1-100](), [.github/scripts/tests/test_check_recipe_pom.py:1-100](), [.github/workflows/kotlin-validate-recipe.yml:1-100](), [contrib/java/financial-advisor/pom.xml:1-50](), [contrib/java/time-series-forecasting/pom.xml:1-50](), [contrib/kotlin/financial-advisor/build.gradle.kts:1-53]()

---

### Documentation Link Checks

The documentation quality gate is driven by dedicated link validation workflows utilizing `lychee` against all markdown documentation and entry-point README files.

* **Scope**: Scans `docs/**/*.md`, `README.md`, `CONTRIBUTING.md`, `contrib/README.md`, and `core/README.md`.
* **Exclusions**: Suppresses rate-limiting checks on self-referential GitHub issue/pull request URLs via pattern configuration.
* **Failure Handling**: Outputs markdown reporting directly to GitHub Step Summaries and fails the check if relative paths, anchor links, or external HTTP targets return error status codes.

Sources: [.github/workflows/dependabot-auto-merge.yml:1-100]()

---

# Page: AI PR Review Pipeline

# AI PR Review Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/review-gate-config.yml](.github/review-gate-config.yml)
- [.github/scripts/review_gate.py](.github/scripts/review_gate.py)
- [.github/scripts/tests/test_ai_workflow_hardening.py](.github/scripts/tests/test_ai_workflow_hardening.py)
- [.github/scripts/tests/test_house_rules_workflow.py](.github/scripts/tests/test_house_rules_workflow.py)
- [.github/scripts/tests/test_review_gate.py](.github/scripts/tests/test_review_gate.py)
- [.github/workflows/_ai-pr-review-core.yml](.github/workflows/_ai-pr-review-core.yml)
- [.github/workflows/ai-pr-review-house-rules.yml](.github/workflows/ai-pr-review-house-rules.yml)
- [.github/workflows/review-gate.yml](.github/workflows/review-gate.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



The purpose of this page is to document the architecture, data flow, security boundaries, and validation mechanics of the automated AI Pull Request review and gating infrastructure in `google/adk-recipes`. This pipeline handles diff filtering, model-driven multi-lane reviews (Security, Correctness, Maintainability, Hygiene), deterministic house-rules evaluation, secure split-privilege comment posting, and review gating.

---

## 1. Core Architecture and Lane Orchestration

The AI review pipeline is driven by four language-specific or category-specific GitHub Actions workflows—Security [.github/workflows/ai-pr-review-security.yml:1-137](), Correctness [.github/workflows/ai-pr-review-correctness.yml:1-138](), Maintainability [.github/workflows/ai-pr-review-maintainability.yml:1-138](), and Hygiene [.github/workflows/ai-pr-review-hygiene.yml:1-138]()—which all delegate to a shared reusable core workflow: `_ai-pr-review-core.yml` [.github/workflows/_ai-pr-review-core.yml:1-153]().

Rather than maintaining separate large prompt blocks, each lane defines its specialized `role`, `criteria`, and `hunt_list` inputs, which are injected into the unified runner environment [.github/workflows/_ai-pr-review-core.yml:8-32](). 

### The Three-Job Security Split

To prevent prompt injections in untrusted fork PR diffs from compromising repository secrets or writing malicious content, the core workflow isolates execution into three strictly bounded jobs [.github/workflows/_ai-pr-review-core.yml:76-122]():

1. **`review`**: Executes the Antigravity CLI (`agy`) model against the filtered PR diff [.github/workflows/_ai-pr-review-core.yml:79-82](). It holds Google Cloud credentials via Workload Identity Federation (`id-token: write`) but operates with an empty tool allowlist and a strictly read-only GitHub token (`contents: read`, `pull-requests: read`) [.github/workflows/_ai-pr-review-core.yml:124-146](). Its output is a validated JSON artifact.
2. **`post`**: Holds the write-scoped GitHub App or repository token required to post review comments [.github/workflows/_ai-pr-review-core.yml:83-85](). It performs zero checkouts, executes no model, has no cloud credentials, and runs only standard GitHub API interactions (`gh api`) [.github/workflows/_ai-pr-review-core.yml:97-99]().
3. **`notify`**: Reports workflow failures if either upstream job faults [.github/workflows/_ai-pr-review-core.yml:86]().

Title: Natural Language and Code Entity Mapping for AI Review
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      SecWorkflow["ai-pr-review-security.yml"]
      CorWorkflow["ai-pr-review-correctness.yml"]
      MaintWorkflow["ai-pr-review-maintainability.yml"]
      HygWorkflow["ai-pr-review-hygiene.yml"]
    end

    subgraph "CodeEntitySpace"
      CoreWorkflow["_ai-pr-review-core.yml"]
      JobReview["job: review"]
      JobPost["job: post"]
      JobNotify["job: notify"]
    end

    SecWorkflow --> CoreWorkflow
    CorWorkflow --> CoreWorkflow
    MaintWorkflow --> CoreWorkflow
    HygWorkflow --> CoreWorkflow

    CoreWorkflow --> JobReview
    CoreWorkflow --> JobPost
    CoreWorkflow --> JobNotify
```
Sources: [.github/workflows/_ai-pr-review-core.yml:1-153](), [.github/workflows/ai-pr-review-security.yml:1-137]()

---

## 2. Diff Preparation and Sizing (`prepare_review_diff.py`)

PR diffs can be arbitrarily large, often dominated by generated artifacts, lockfiles, or vendored directories. Handing raw massive diffs to a model exhausts byte quotas and wastes context tokens on files no reviewer inspects [.github/scripts/prepare_review_diff.py:1-44]().

The `prepare_review_diff.py` script normalizes and filters the diff before it reaches the agent [.github/scripts/prepare_review_diff.py:5-6]().

### File Filtering and Skip Patterns

Files matching `SKIP_PATTERNS` or bulk data extensions exceeding a threshold churn are automatically excluded from the review stream [.github/scripts/prepare_review_diff.py:62-104]():
* **Lockfiles**: `uv.lock`, `package-lock.json`, `poetry.lock`, `go.sum`, etc. [.github/scripts/prepare_review_diff.py:67-71]()
* **Vendored/Build Directories**: `node_modules/`, `target/`, `dist/`, `third_party/` [.github/scripts/prepare_review_diff.py:72-74]()
* **Generated Assets**: Snapshots (`.snap`), minified bundles, generated protocol buffers (`_pb2.py`) [.github/scripts/prepare_review_diff.py:75-80]()
* **Bulk Data Files**: `.json`, `.yaml`, `.csv` files with line churn $\ge 500$ lines [.github/scripts/prepare_review_diff.py:92-104]()

### Dynamic Review Budgeting

To keep agent outputs focused and prevent padding, the script calculates an expected comment budget based on reviewable line churn [.github/scripts/prepare_review_diff.py:17-26]():
* Churn $\le 50$: budget = 2 comments [.github/scripts/prepare_review_diff.py:119-122]()
* Churn $\le 200$: budget = 3 comments [.github/scripts/prepare_review_diff.py:119-122]()
* Churn $> 200$: budget scales up to the per-lane share of the `GLOBAL_CAP` (20) divided across `LANE_COUNT` (4) [.github/scripts/prepare_review_diff.py:110-123]()

Title: Diff Filtering and Budget Calculation Flow
```mermaid
graph TD
    RawDiff["Raw PR Diff"] --> Filter["prepare_review_diff.py: filter_diff()"]
    Filter --> SkipCheck{"Matches SKIP_PATTERNS or Bulk Data?"}
    SkipCheck -- Yes --> Drop["Exclude File & Log Reason"]
    SkipCheck -- No --> Keep["Retain File & Calculate Churn"]
    Keep --> ChurnCalc["Compute Reviewable Lines"]
    ChurnCalc --> Budget["Determine Lane Budget via budget_for()"]
    Budget --> Output["Write Filtered Diff & GitHub Outputs"]
```
Sources: [.github/scripts/prepare_review_diff.py:1-182](), [.github/scripts/tests/test_prepare_review_diff.py:1-204]()

---

## 3. Findings Parsing and Comment Posting (`post_review_comments.py`)

Once the agent executes, its JSON findings must be translated into a GitHub review payload [.github/scripts/post_review_comments.py:3-11](). The model returns structured findings that are processed by `post_review_comments.py` to protect against invalid line anchoring and hallucinations [.github/scripts/post_review_comments.py:13-41]().

### Four Robustness Checks

1. **Window Match**: Each finding quotes the diff lines it targets. These are matched against the raw diff text. Exact matches position the comment correctly; slight offsets trigger an arithmetic adjustment to correct the line anchor rather than dropping the finding [.github/scripts/post_review_comments.py:27-31](). Unmatched/fabricated findings are discarded.
2. **Cheapness Gate**: Findings whose verification procedure indicates dependency on secondary unsupplied files or out-of-diff context are dropped [.github/scripts/post_review_comments.py:32-34]().
3. **Duplicate Suppression**: Findings already posted by prior runs, other lanes, or humans are filtered out by querying existing issue/PR comments [.github/scripts/post_review_comments.py:35-37]().
4. **Context Fallback**: Valid findings on lines not explicitly added by the current PR cannot receive inline review comments; these are routed into the overarching review body summary [.github/scripts/post_review_comments.py:38-41]().

### Severity Tagging

To communicate urgency without letting models inflate their own severities, comments are prefixed deterministically based on their originating lane [.github/scripts/post_review_comments.py:104-131]():
* `Security` / `Correctness`: Tagged as `[MAJOR]` [.github/scripts/post_review_comments.py:125-127]()
* `Maintainability` / `Hygiene` / `House Rules`: Tagged as `[MINOR]` [.github/scripts/post_review_comments.py:128-131]()
* `[CRITICAL]` is reserved exclusively for deterministic CI-failing rules [.github/scripts/post_review_comments.py:115-118]().

Title: Findings Parsing and Posting Pipeline
```mermaid
graph TD
    ModelJSON["Model JSON Findings"] --> Parse["post_review_comments.py: extract_findings()"]
    Parse --> AnchorValid["added_line_anchors() validation"]
    AnchorValid --> CheckWindow{"Diff Window Match?"}
    CheckWindow -- No --> Drop["Discard Fabricated Finding"]
    CheckWindow -- Yes --> CheckDup{"Already Posted?"}
    CheckDup -- Yes --> Suppress["Suppress Duplicate"]
    CheckDup -- No --> Severity["Assign LANE_TAGS Prefix"]
    Severity --> Position{"In-Diff Line?"}
    Position -- Yes --> Inline["Add as Inline Comment"]
    Position -- No --> ReviewBody["Add to Review Body Summary"]
```
Sources: [.github/scripts/post_review_comments.py:1-153](), [.github/scripts/tests/test_post_review_comments.py:1-218]()

---

## 4. Security Boundaries and Hardening Tests

Because these workflows evaluate untrusted code from external contributors (fork PRs) using powerful cloud-connected agents, strict security boundaries are codified and tested via automated test suites [.github/scripts/tests/test_ai_workflow_hardening.py:14-32]().

### Key Hardening Invariants Tested
* **Empty Tool Allowlist**: The Antigravity CLI configuration for all review and triage workflows enforces an empty tool grant (`permissions.allow: []`), preventing models from invoking arbitrary local shell commands or file reads [.github/scripts/tests/test_ai_workflow_hardening.py:116-129]().
* **No Raw Log Echoes**: Model responses (`agy_result.json`) are never printed whole directly to public workflow logs, preventing prompt injection payloads from leaking unmasked environment attributes [.github/scripts/tests/test_ai_workflow_hardening.py:133-140]().
* **Privilege Separation**: The `review` job cannot write or possess repository mutation capabilities, while the `post` job possesses zero cloud credentials or model execution blocks [.github/scripts/tests/test_ai_workflow_hardening.py:157-175]().

Sources: [.github/scripts/tests/test_ai_workflow_hardening.py:1-175]()

---

## 5. The Deterministic House-Rules Lane

Unlike model-only lanes, the **House Rules** lane (`ai-pr-review-house-rules.yml`) checks out the PR's own code to execute deterministic policy checkers [.github/scripts/tests/test_house_rules_workflow.py:14-28](). 

### Safety Requirements for House Rules
To prevent hostile PRs from achieving arbitrary code execution during checkout, the House Rules checking job is strictly constrained:
1. **No Write Token**: The checking job only receives `contents: read` and `pull-requests: read` permissions [.github/scripts/tests/test_house_rules_workflow.py:119-126]().
2. **Zero Secrets**: No secret contexts (`secrets.*`) are accessible within the checking span [.github/scripts/tests/test_house_rules_workflow.py:128-141]().
3. **No Untrusted Execution**: Scripts from the PR checkouts are never executed, imported, or installed (`uv sync`, `pip install -e`, `pytest`, etc. are strictly forbidden) [.github/scripts/tests/test_house_rules_workflow.py:153-176]().
4. **Base-Pinned Checkers**: Static analysis validators are executed strictly from the base branch copy of the repository tools rather than any modified version residing in the PR payload [.github/scripts/tests/test_house_rules_workflow.py:19-22]().

Sources: [.github/scripts/tests/test_house_rules_workflow.py:1-184]()

---

## 6. Review Gate (`review-gate.yml`)

The **Review Gate** (`review-gate.yml`) holds PR review requests until a pull request is fully ready (all checks pass) [.github/workflows/review-gate.yml:3-10](). 

### Mechanics and Actions
Configured via `.github/review-gate-config.yml`, the gate evaluates open PR state via a scheduled sweep or `pull_request_target` triggers [.github/workflows/review-gate.yml:33-37](), executing `review_gate.py` [.github/workflows/review-gate.yml:132](). 

It determines one of four actions for each PR [.github/scripts/review_gate.py:26-34]():
* **`bounce`**: Review requested on an unready PR. Removes requested reviewers, applies the `status/not-ready-for-review` label, and posts/updates an informative comment embedding a hidden JSON state marker (`<!-- review-gate {...} -->`) [.github/scripts/review_gate.py:28-30,41-45]().
* **`release`**: PR was bounced and is now green. Re-requests the remembered reviewers, drops the label, and updates the comment [.github/scripts/review_gate.py:31-32]().
* **`update`**: Still bounced, but failing criteria changed. Edits the comment [.github/scripts/review_gate.py:33]().
* **`none`**: Normal operation; running checks never trigger a bounce [.github/scripts/review_gate.py:34-37]().

Title: Review Gate Entity and Execution Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      GateWorkflow["review-gate.yml"]
      GateConfig["review-gate-config.yml"]
    end

    subgraph "CodeEntitySpace"
      GateScript["review_gate.py"]
      TestGate["test_review_gate.py"]
      EvaluateChecks["evaluate_checks()"]
      Readiness["readiness()"]
      Decide["decide()"]
    end

    GateWorkflow --> GateScript
    GateConfig --> GateScript
    GateScript --> Readiness
    Readiness --> EvaluateChecks
    GateScript --> Decide
    TestGate --> Decide
```
Sources: [.github/workflows/review-gate.yml:1-132](), [.github/scripts/review_gate.py:1-100](), [.github/scripts/tests/test_review_gate.py:1-50]()

---

# Page: AI Issue Triage and Response

# AI Issue Triage and Response

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [.github/scripts/canary_issues.py](.github/scripts/canary_issues.py)
- [.github/scripts/process_issue_response.py](.github/scripts/process_issue_response.py)
- [.github/scripts/recipe_canary_matrix.py](.github/scripts/recipe_canary_matrix.py)
- [.github/scripts/tests/test_canary_issues.py](.github/scripts/tests/test_canary_issues.py)
- [.github/scripts/tests/test_process_issue_response.py](.github/scripts/tests/test_process_issue_response.py)
- [.github/scripts/tests/test_recipe_canary_matrix.py](.github/scripts/tests/test_recipe_canary_matrix.py)
- [.github/workflows/_ai-issue-response-core.yml](.github/workflows/_ai-issue-response-core.yml)
- [.github/workflows/recipe-canary.yml](.github/workflows/recipe-canary.yml)
- [.github/workflows/tools-tests.yml](.github/workflows/tools-tests.yml)

</details>



## Purpose and Scope
This page documents the automated AI issue triage, quick response pipelines, developer routing subsystems, and recipe canary escalation mechanisms in the `adk-recipes` repository. It covers how newly opened or commented issues are evaluated by Gemini models via the Antigravity CLI (`agy`), parsed by Python routing scripts, assigned based on repository directory paths, and how scheduled recipe canary runs manage rotting recipes through a strict label-driven escalation ladder.

Sources: [.github/workflows/_ai-issue-response-core.yml:1-12](), [.github/scripts/process_issue_response.py:1-38](), [.github/scripts/canary_issues.py:1-47](), [.github/workflows/recipe-canary.yml:1-16]()

---

## 1. Workflow Architecture & Event Triggers

The issue automation estate consists of primary entry workflows that funnel GitHub events into reusable cores (`_ai-issue-response-core.yml` and `_ai-issue-triage-core.yml`), alongside monthly supervisory workflows (`recipe-canary.yml`).

- **`ai-issue-quick-response.yml`**: Triggers on `issues: opened`, `issue_comment: created` (filtered for `@gemini-cli /respond` by maintainers), or `workflow_dispatch`. Resolves issue data and invokes the response core.
- **`ai-issue-automated-triage.yml`**: Triggers on `issues: opened`, `issues: reopened`, or `issue_comment: created` (filtered for `@gemini-cli /triage`). Classifies issue type and applies labels.
- **`ai-issue-scheduled-triage.yml`**: Runs on a 4-hour cron schedule (`0 */4 * * *`) as a safety net for any issues missed by on-open workflows.
- **`recipe-canary.yml`**: Runs monthly (`17 6 5 * *`) to verify that every recipe installs and passes tests using committed lockfiles and toolchains [.github/workflows/recipe-canary.yml:52-62]().

### Diagram: Issue Automation Data Flow (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        UserOpened["User Opens GitHub Issue / Comment"]
        ScheduledSweep["Periodic Cron Sweep (4h / Monthly)"]
    end

    subgraph GitHub_Events_Space ["GitHub Event Triggers"]
        QuickRespWorkflow[".github/workflows/ai-issue-quick-response.yml"]
        AutoTriageWorkflow[".github/workflows/ai-issue-automated-triage.yml"]
        SchedTriageWorkflow[".github/workflows/ai-issue-scheduled-triage.yml"]
        CanaryWorkflow[".github/workflows/recipe-canary.yml"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        ResponseCore[".github/workflows/_ai-issue-response-core.yml"]
        TriageCore[".github/workflows/_ai-issue-triage-core.yml"]
        RoutingScript[".github/scripts/process_issue_response.py"]
        CanaryScript[".github/scripts/canary_issues.py"]
    end

    UserOpened --> QuickRespWorkflow
    UserOpened --> AutoTriageWorkflow
    ScheduledSweep --> SchedTriageWorkflow
    ScheduledSweep --> CanaryWorkflow
    
    QuickRespWorkflow --> ResponseCore
    AutoTriageWorkflow --> TriageCore
    SchedTriageWorkflow --> TriageCore
    
    ResponseCore --> RoutingScript
    CanaryWorkflow --> CanaryScript
```

Sources: [.github/workflows/ai-issue-quick-response.yml:1-20](), [.github/workflows/_ai-issue-response-core.yml:1-15](), [.github/workflows/recipe-canary.yml:51-68]()

---

## 2. Issue Response Core & Functional Options

The response core (`_ai-issue-response-core.yml`) authenticates via Workload Identity Federation, installs the Antigravity CLI (`agy`), and runs a headless evaluation against Gemini models [.github/workflows/_ai-issue-response-core.yml:100-142]().

### Security and Sandbox Boundaries
To ensure safety, tool permissions for `agy` are explicitly configured with an empty allowlist (`"allow": []`) in the settings file, ensuring the agent operates in a pure reasoning mode without local write or shell execution tools [.github/workflows/_ai-issue-response-core.yml:128-141]().

```json
{
  "enableTelemetry": false,
  "permissions": {
    "allow": []
  }
}
```

### Functional Options Taxonomy
The model evaluates issue context and outputs a structured decision mapping to one of four core functional options defined in `process_issue_response.py`:
1. **Clarify (Option 1)**: Asks the user for additional diagnostic details, logs, or reproduction steps [.github/scripts/process_issue_response.py:61-64]().
2. **Quick Solution (Option 2)**: Provides an immediate, concise answer or workaround for simple issues [.github/scripts/process_issue_response.py:65-65]().
3. **Detailed Solution (Option 3)**: Provides a comprehensive, step-by-step technical breakdown or migration guidance [.github/scripts/process_issue_response.py:66-66]().
4. **Acknowledge and Assign (Option 4)**: Acknowledges the report and routes/assigns it to the designated domain maintainer based on path ownership [.github/scripts/process_issue_response.py:67-67]().

Sources: [.github/workflows/_ai-issue-response-core.yml:1-142](), [.github/scripts/process_issue_response.py:60-68]()

---

## 3. Routing Rules and Decision Processing (`process_issue_response.py`)

The script `process_issue_response.py` parses the JSON output from `agy`, extracts the decision, validates options, enforces routing rules, and formats responses [.github/scripts/process_issue_response.py:1-12]().

### Routing Rules Table
When Option 4 (Acknowledge and Assign) is triggered, target paths mentioned or implied in the issue are mapped to maintainers using explicit prefix routing rules matching `.github/CODEOWNERS`:

| Path Prefix | Assigned Developer (`assignee`) |
| :--- | :--- |
| `.github` | `@happyhuman` |
| `core/python` | `@eliasecchig` |
| `core/go` | `@ToniCorinne` |
| `core/java` | `@eliasecchig` |
| `core/typescript` | `@tommywagz` |
| `core/kotlin` | `@tommywagz` |
| `core/python/ambient-quality-agent` | `@maxgasztych` |
| `core/python/genmedia-for-commerce` | `@lspataroG` |
| `contrib/python` | `@tommywagz` |
| `contrib/go` | `@ToniCorinne` |
| `contrib/java` | `@tommywagz` |
| `contrib/typescript` | `@tommywagz` |
| `contrib/kotlin` | `@tommywagz` |
| `plugins` | `@tommywagz` |
| *Catch-all / Unmatched* | `@tommywagz` (Default) |

### Key Functions in `process_issue_response.py`
- `normalize_path(path: str) -> str`: Normalizes slashes and strips leading/trailing directories [.github/scripts/process_issue_response.py:108-115]().
- `resolve_assignee_from_path(path: str | None) -> str`: Iterates over `ROUTING_RULES` ensuring the most specific (longest) matching prefix wins (matching CODEOWNERS "last match wins" semantics) [.github/scripts/process_issue_response.py:118-141]().
- `parse_option(raw_option: Any) -> Option`: Maps integer or string representations (such as `"option_2_quick_solution"` or `2`) to the `Option` enum [.github/scripts/process_issue_response.py:143-202]().

Sources: [.github/scripts/process_issue_response.py:1-38](), [.github/scripts/process_issue_response.py:70-141]()

---

## 4. Recipe Canary and Escalation Ladder (`canary_issues.py`)

The monthly recipe canary (`recipe-canary.yml`) exercises every Python and Kotlin recipe against its declared version boundaries [.github/workflows/recipe-canary.yml:3-44](). When a recipe fails, `canary_issues.py` manages its tracking issue through a durable, label-driven escalation ladder [.github/scripts/canary_issues.py:1-47]().

### Escalation Ladder Mechanics
The escalation advances **exactly one rung per failing run** on the monthly schedule:
1. **Run 1 (`recipe:reminded`)**: Opens an issue, notifies the recipe owner and maintainer (`tommywagz`) [.github/scripts/canary_issues.py:78-111]().
2. **Run 2 (`recipe:rotting`)**: Posts a reminder comment on the open tracking issue [.github/scripts/canary_issues.py:83-112]().
3. **Run 3 (`recipe:deletion-scheduled`)**: Warns that the recipe should be marked `status: inactive` [.github/scripts/canary_issues.py:84-113]().
4. **Run 4 (`recipe:deletion-proposed`)**: Proposes deleting the rotting recipe, tagging the maintainer for final sign-off [.github/scripts/canary_issues.py:87-114]().
5. **Passing Run**: Automatically closes the issue when the recipe recovers [.github/scripts/canary_issues.py:15]().

### Diagram: Canary Escalation Pipeline (Natural Language to Code Entity Space)

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        FailingRecipe["Recipe Fails Monthly Check"]
        RecoveredRecipe["Recipe Passes Monthly Check"]
    end

    subgraph GitHub_Workflows ["GitHub Actions Estate"]
        CanaryYaml[".github/workflows/recipe-canary.yml"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        CanaryScript[".github/scripts/canary_issues.py"]
        EscalateFn["escalate() / rungs (LADDER)"]
        CloseIssue["Close Issue on Recovery"]
    end

    FailingRecipe --> CanaryYaml
    RecoveredRecipe --> CanaryYaml
    CanaryYaml --> CanaryScript
    CanaryScript -->|Advances 1 Rung per Run| EscalateFn
    CanaryScript --> CloseIssue
```

Sources: [.github/scripts/canary_issues.py:1-47](), [.github/scripts/canary_issues.py:89-115](), [.github/workflows/recipe-canary.yml:1-62]()

---

## 5. Testing and Synchronization Suite

The routing rules, decision-parsing logic, and canary escalation handlers are validated by unit tests in `test_process_issue_response.py` and `test_canary_issues.py` [.github/workflows/tools-tests.yml:1-12]().

### Synchronization Verification
To prevent drift between code, workflow prompt documentation, and GitHub CODEOWNERS definitions, `test_routing_rules_sync_with_codeowners_and_workflow()` programmatically parses:
- `.github/CODEOWNERS` [.github/scripts/tests/test_process_issue_response.py:162]()
- `.github/workflows/_ai-issue-response-core.yml` [.github/scripts/tests/test_process_issue_response.py:163-165]()
- `ROUTING_RULES` defined in `process_issue_response.py` [.github/scripts/tests/test_process_issue_response.py:176]()

```python
def test_routing_rules_sync_with_codeowners_and_workflow():
    repo_root = Path(__file__).resolve().parents[3]
    codeowners_path = repo_root / ".github" / "CODEOWNERS"
    workflow_path = (
        repo_root / ".github" / "workflows" / "_ai-issue-response-core.yml"
    )
    ...
    assert DEFAULT_ASSIGNEE == codeowners_default
    assert ROUTING_RULES == codeowners_rules
    assert ROUTING_RULES == workflow_rules
```

Sources: [.github/scripts/tests/test_process_issue_response.py:1-20](), [.github/scripts/tests/test_process_issue_response.py:160-178](), [.github/scripts/tests/test_canary_issues.py:1-45]()

---

# Page: Dependency Hygiene and Housekeeping

# Dependency Hygiene and Housekeeping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/scripts/new_cve_findings.py](.github/scripts/new_cve_findings.py)
- [.github/scripts/recipe_deprecator.py](.github/scripts/recipe_deprecator.py)
- [.github/scripts/recipe_images_matrix.py](.github/scripts/recipe_images_matrix.py)
- [.github/scripts/tests/test_check_recipe_lint_config.py](.github/scripts/tests/test_check_recipe_lint_config.py)
- [.github/scripts/tests/test_dependabot_config.py](.github/scripts/tests/test_dependabot_config.py)
- [.github/scripts/tests/test_new_cve_findings.py](.github/scripts/tests/test_new_cve_findings.py)
- [.github/scripts/tests/test_recipe_deprecator.py](.github/scripts/tests/test_recipe_deprecator.py)
- [.github/scripts/tests/test_recipe_images_matrix.py](.github/scripts/tests/test_recipe_images_matrix.py)
- [.github/style.md](.github/style.md)
- [.github/workflows/dependabot-auto-merge.yml](.github/workflows/dependabot-auto-merge.yml)
- [.github/workflows/dependency-cve-scan.yml](.github/workflows/dependency-cve-scan.yml)
- [.github/workflows/java-format.yml](.github/workflows/java-format.yml)
- [.github/workflows/recipe-deprecator.yml](.github/workflows/recipe-deprecator.yml)
- [.github/workflows/typescript-validate-recipe.yml](.github/workflows/typescript-validate-recipe.yml)
- [contrib/typescript/financial-advisor/package.json](contrib/typescript/financial-advisor/package.json)
- [tools/tests/test_docs_manifest.py](tools/tests/test_docs_manifest.py)

</details>



This page details dependency governance, automated merging, orphan pull request remediation, lockfile enforcement, CVE scanning, recipe deprecation, and stale branch housekeeping pipelines within `adk-recipes`.

---

## 1. Dependabot Suppression Strategy & Configuration

The repository handles third-party dependency updates through a strict suppression and monitoring strategy defined in `.github/dependabot.yml` [.github/dependabot.yml:1-125]().

### Philosophy: Frozen Snapshots Over Version Chasing
Recipes within `core/`, `contrib/`, and `plugins/` function as clone-and-study assets. Each recipe contains a verified `uv.lock` or ecosystem lockfile representing a known working dependency state. 

Permitting Dependabot version updates for individual recipe ecosystems created an unsustainable operational burden:
* **Reviewer Bottleneck:** Accumulation of PRs requiring maintainer review, bypassing granular recipe ownership (`CODEOWNERS`).
* **Unverified Updates:** Automatic version bumps replacing verified lockfile states with unverified ones, risking runtime breakage.

### Suppression Implementation
To mitigate noise and prevent unmerged PR accumulation, `.github/dependabot.yml` implements a dual-suppression pattern:
1. **Version Updates Disabled:** Configured via `open-pull-requests-limit: 0` across recipe ecosystems [.github/dependabot.yml:80-82]().
2. **Security Updates Suppressed:** Configured via `ignore: [{dependency-name: "*", versions: "*"}]` [.github/dependabot.yml:81]().
3. **Root-Level Tooling Protection:** The repository root manifest and tools configuration remain monitored for repository-level actions and dev tools (`pyproject.toml`, `uv.lock`) [.github/dependabot.yml:104-110]().

Rot detection is delegated to canary workflows, executing `uv sync --frozen` against every recipe and raising issues if dependency drift causes failures [.github/dependabot.yml:30-38]().

Title: Dependabot Suppression Architecture
```mermaid
graph TD
  subgraph Natural Language Space
    A["Dependabot Config"]
  end
  subgraph Code Entity Space
    B["dependabot.yml [.github/dependabot.yml:1]"]
    C["Version Suppression: open-pull-requests-limit: 0 [.github/dependabot.yml:80]"]
    D["Security Suppression: ignore: * [.github/dependabot.yml:81]"]
  end
  A --> B
  B --> C
  B --> D
  classDef default stroke:#000,fill:none;
```
Sources: [.github/dependabot.yml:1-125]()

---

## 2. Automated PR Approval and Auto-Merge Pipeline

When authorized bots open pull requests for root-level tooling updates, `.github/workflows/dependabot-auto-merge.yml` coordinates automated approval and squash-merging [.github/workflows/dependabot-auto-merge.yml:1-102]().

### Workflow Execution Flow
The automation listens to `pull_request` lifecycle events and `workflow_run` completions from required validation pipelines [.github/workflows/dependabot-auto-merge.yml:27-52]().

1. **Auto-Approval Job (`auto-approve`):**
   * Validates author is strictly `dependabot[bot]` via `github.event.pull_request.user.login` [.github/workflows/dependabot-auto-merge.yml:68-76]().
   * Fetches metadata via `dependabot/fetch-metadata` [.github/workflows/dependabot-auto-merge.yml:79-84]().
   * Invokes `gh pr review --approve` [.github/workflows/dependabot-auto-merge.yml:85-88]().

2. **Auto-Merge Job (`auto-merge`):**
   * Triggered upon successful completion of required CI checks (`workflow_run`) [.github/workflows/dependabot-auto-merge.yml:97]().
   * Resolves PR number via `gh pr list` [.github/workflows/dependabot-auto-merge.yml:101-112]().
   * Verifies mergeability and author via `gh pr view` [.github/workflows/dependabot-auto-merge.yml:123-144]().
   * Executes `gh pr merge --squash` [.github/workflows/dependabot-auto-merge.yml:94]().

Title: Auto-Merge Pipeline Data Flow
```mermaid
graph TD
  subgraph Code Entity Space
    CW["dependabot-auto-merge.yml [.github/workflows/dependabot-auto-merge.yml:1]"]
    AP["auto-approve Job [.github/workflows/dependabot-auto-merge.yml:81]"]
    MG["auto-merge Job [.github/workflows/dependabot-auto-merge.yml:110]"]
  end
  CW -->|Triggers on CI Success| MG
  CW -->|Triggers on PR Open| AP
  AP -->|Verifies Author| GH1["gh pr review --approve [.github/workflows/dependabot-auto-merge.yml:105]"]
  MG -->|Verifies Check-Runs| GH2["gh pr merge --squash"]
  classDef default stroke:#000,fill:none;
```
Sources: [.github/workflows/dependabot-auto-merge.yml:1-168]()

---

## 3. Orphan Pull Request Remediation

When recipes are refactored or deleted, open Dependabot PRs become stranded. The `dependabot-housekeeping.yml` workflow and `.github/scripts/close_orphan_dependabot_prs.py` resolve this [.github/scripts/close_orphan_dependabot_prs.py:1-125]().

### Key Functions and Data Flow
* **Live Discovery:** `live_pairs()` calls `recipe_manifests.scan()` to discover all active `(ecosystem, directory)` tuples [.github/scripts/close_orphan_dependabot_prs.py:126-152]().
* **Safety Circuit Breakers:**
  * **Empty Scan Guard:** Refuses to run if the manifest scan returns an empty set [.github/scripts/close_orphan_dependabot_prs.py:42-43]().
  * **Max Close Ceiling:** Enforces `DEFAULT_MAX_CLOSE = 30` to abort execution if a batch exceeds expectations [.github/scripts/close_orphan_dependabot_prs.py:111-123]().

Title: Orphan PR Remediation Architecture
```mermaid
graph TD
  subgraph Code Entity Space
    SC["close_orphan_dependabot_prs.py [.github/scripts/close_orphan_dependabot_prs.py:1]"]
    RM["recipe_manifests.scan() [.github/scripts/recipe_manifests.py]"]
    LP["live_pairs() [.github/scripts/close_orphan_dependabot_prs.py:126]"]
  end
  SC -->|Scans tree| RM
  RM -->|Returns active ecosystems| LP
  LP -->|Lists open PRs| GH["gh pr list"]
  GH -->|Closes orphan PR| GHClorse["gh pr close --delete-branch"]
  classDef default stroke:#000,fill:none;
```
Sources: [.github/scripts/close_orphan_dependabot_prs.py:1-154](), [.github/workflows/dependabot-housekeeping.yml:1-122]()

---

## 4. Lockfile Integrity and Hash Policy

Lockfiles (`uv.lock`, `package-lock.json`, `go.sum`) act as immutable verification artifacts for each recipe.
* **Hermetic Synchronization:** CI jobs utilize `--locked` or `--frozen` flags during dependency sync to prevent silent re-resolutions [._github/workflows/tools-tests.yml:143-146]().
* **Policy Verification:** Standalone checks evaluate lockfiles against manifest specifications to ensure supply-chain consistency across Python, Go, Java, Kotlin, and TypeScript dependencies.

Sources: [._github/workflows/tools-tests.yml:143-146]()

---

## 5. Dependency CVE Scanning & Vulnerability Management

Vulnerability scanning is coordinated via `.github/workflows/dependency-cve-scan.yml` [.github/workflows/dependency-cve-scan.yml:1-100]() and evaluated by `.github/scripts/new_cve_findings.py` [.github/scripts/new_cve_findings.py:1-100]().

### Scan Strategy and Differential Filtering
* **Scheduled Full Scans:** Weekly cron scans evaluate every lockfile across `core/`, `contrib/`, and `plugins/` against OSV.dev databases [.github/workflows/dependency-cve-scan.yml:69-72]().
* **Pull Request Differential Scanning:** PR gates compare changed lockfiles against base branch reports. `.github/scripts/new_cve_findings.py` identifies *new* vulnerabilities added by the PR, avoiding blocking PRs on pre-existing vulnerability debt [.github/scripts/new_cve_findings.py:16-36]().
* **Exit Codes:** Returns `0` for no new CVEs, `1` when new vulnerabilities are introduced, and `2` for infrastructure/parsing faults [.github/scripts/new_cve_findings.py:38-43]().

Title: CVE Scanning and Differential Filtering
```mermaid
graph TD
  subgraph Code Entity Space
    CS["dependency-cve-scan.yml [.github/workflows/dependency-cve-scan.yml:1]"]
    NCF["new_cve_findings.py [.github/scripts/new_cve_findings.py:1]"]
    FN["new_findings() [.github/scripts/new_cve_findings.py:127]"]
  end
  CS -->|Executes osv-scanner| NCF
  NCF -->|Compares head vs base reports| FN
  FN -->|Filters pre-existing debt| OUT["Exit 1 if new CVEs added"]
  classDef default stroke:#000,fill:none;
```
Sources: [.github/workflows/dependency-cve-scan.yml:1-372](), [.github/scripts/new_cve_findings.py:1-188]()

---

## 6. Recipe Deprecator

Scheduled maintenance of inactive recipes is governed by `.github/workflows/recipe-deprecator.yml` and `.github/scripts/recipe_deprecator.py` [.github/scripts/recipe_deprecator.py:1-100]().

### Deprecation Workflow
* **Scanning:** Scans recipe directories for manifests with `status: inactive` [.github/workflows/recipe-deprecator.yml:5-7]().
* **Threshold Check:** Calculates elapsed time from the manifest's latest Git commit timestamp or file modification time (`get_manifest_mtime()`) [.github/scripts/recipe_deprecator.py:110-135](). If inactive for 60+ days (`DEFAULT_INACTIVE_DAYS`), the recipe is classified as `inactive_expired` [.github/scripts/recipe_deprecator.py:179-195]().
* **PR Automation:** Creates a deletion branch, removes the recipe directory, and opens a pull request assigned to `repo_admin` defined in `.github/policy.yml` [.github/scripts/recipe_deprecator.py:21-33]().

Sources: [.github/workflows/recipe-deprecator.yml:1-76](), [.github/scripts/recipe_deprecator.py:1-197]()

---

## 7. Stale Branch and Issue Management

Branch housekeeping is managed by `.github/workflows/stale-branch-sweep.yml` executing `.github/scripts/sweep_stale_branches.py` [.github/scripts/sweep_stale_branches.py:1-47]().

### Squash-Merge Branch Resolution
Because `adk-recipes` enforces a strict **squash-merge only** policy, merged branches are replayed as a single new commit hash directly onto `main`, so their branch heads never become ancestry ancestors. `sweep_stale_branches.py` queries GitHub PR states to correctly classify merged branches [.github/scripts/sweep_stale_branches.py:20-24]().

### Classification Clocks
Branches are evaluated against thresholds in `.github/policy.yml`:
1. **Merged PR Clock:** Threshold of 7 days after merge [.github/scripts/sweep_stale_branches.py:34]().
2. **Closed PR Clock:** Threshold of 30 days for closed/unmerged PRs [.github/scripts/sweep_stale_branches.py:35]().
3. **Orphan Clock:** Threshold of 90 days since last commit for unlinked branches [.github/scripts/sweep_stale_branches.py:36]().

Sources: [.github/scripts/sweep_stale_branches.py:1-192](), [.github/workflows/stale-branch-sweep.yml]()

---

# Page: Container Images and Cloud Infrastructure

# Container Images and Cloud Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/scripts/recipe_images_matrix.py](.github/scripts/recipe_images_matrix.py)
- [.github/scripts/tests/test_check_recipe_lint_config.py](.github/scripts/tests/test_check_recipe_lint_config.py)
- [.github/scripts/tests/test_dependabot_config.py](.github/scripts/tests/test_dependabot_config.py)
- [.github/scripts/tests/test_recipe_images_matrix.py](.github/scripts/tests/test_recipe_images_matrix.py)
- [.github/style.md](.github/style.md)
- [.github/workflows/java-format.yml](.github/workflows/java-format.yml)
- [.github/workflows/recipe-docker-build.yml](.github/workflows/recipe-docker-build.yml)
- [tools/check_exemptions.py](tools/check_exemptions.py)
- [tools/tests/test_check_exemptions.py](tools/tests/test_check_exemptions.py)
- [tools/tests/test_docs_manifest.py](tools/tests/test_docs_manifest.py)

</details>



## Purpose and Scope
This page details the containerization architecture, image build matrices, security validation pipelines, Artifact Registry distribution policies, and Google Cloud infrastructure provisioned via Terraform for the `adk-recipes` repository. It covers how recipes transition from local agent code into published, containerized artifacts capable of running under Agent Engine without source-build overhead.

Sources: `[.github/workflows/recipe-docker-build.yml:1-174]`, `[.github/scripts/recipe_images_matrix.py:1-159]()`

---

## 1. Image Matrix Generation (`recipe_images_matrix.py`)

The repository dynamically constructs a build matrix for container images using `[.github/scripts/recipe_images_matrix.py:1-159]()`. Rather than maintaining a static list of containerized recipes, the system scans live root directories (`core/`, `contrib/`, `plugins/`) to identify valid deployable units.

### Discovery and Filtering Rules
To qualify for container image publication, a directory must satisfy strict structural criteria implemented in `discover()` `[.github/scripts/recipe_images_matrix.py:100-134]()`:
1. **Root Dockerfile**: Must contain a `Dockerfile` located strictly at the recipe root. Nested Dockerfiles (such as data-ingestion sub-services inside `contrib/python/multiformat-hybrid-rag`) are classified as backing infrastructure and skipped `[.github/scripts/tests/test_recipe_images_matrix.py:70-81]()`.
2. **Manifest Presence**: Must contain a `manifest.yaml` file adjacent to the Dockerfile. A `Dockerfile` alone (such as build assets in skills) does not constitute a deployable agent recipe `[.github/scripts/tests/test_recipe_images_matrix.py:47-56]()`.
3. **Live Roots Only**: Retired legacy trees (`python/agents`, `java/agents`) are excluded because they are frozen under `.github/policy.yml` and closed to new commits `[.github/scripts/recipe_images_matrix.py:37-44]()`.

### Image Naming and Path Normalization
Image tags drop the top-level directory root (`core/` or `contrib/`) to ensure that recipe promotions do not break external consumers who pin image references `[.github/scripts/recipe_images_matrix.py:46-52]()`. The language or vertical category is retained to disambiguate identically named recipes across different tracks (e.g., `core/kotlin/llm-auditor` versus `contrib/python/llm-auditor`) `[.github/scripts/recipe_images_matrix.py:50-52]()`.

```mermaid
graph TD
    ScanLiveRoots["SCAN_ROOTS"] --> discover["recipe_images_matrix.py:discover()"]
    discover --> CheckDocker{{"Has Root Dockerfile?"}}
    CheckDocker -->|No| SkipAsset["Skip Asset"]
    CheckDocker -->|Yes| CheckManifest{{"Has manifest.yaml?"}}
    CheckManifest -->|No| SkipBuild["Skip Build Asset"]
    CheckManifest -->|Yes| CategoryName["_category_and_name()"]
    CategoryName --> PublishMatrix["PublishMatrixJSON"]

    classDef default fill:#none,stroke:#333,stroke-width:2px;
```
Sources: `[.github/scripts/recipe_images_matrix.py:37-134]()`, `[.github/scripts/tests/test_recipe_images_matrix.py:42-81]()`

---

## 2. CI Workflows: Image Building & Verification (`recipe-images.yml` and `recipe-docker-build.yml`)

Container images are compiled, verified, and published through workflows including `recipe-docker-build.yml` `[.github/workflows/recipe-docker-build.yml:1-173]()` and `recipe-images.yml`.

### Workflow Triggers and Diff Filtering
- **`pull_request`**: Maps changed files using `tools/affected_recipes.py` and filters against root Dockerfiles to validate affected recipes `[.github/workflows/recipe-docker-build.yml:8-18, 134-144]()`.
- **`push` / `workflow_dispatch`**: Runs full scans or targeted recipe builds across all deployable units `[.github/workflows/recipe-docker-build.yml:19-38, 97-110]()`.

### Local Container Validation (`check_recipe_docker.py`)
Before pushing images to production registries, `.github/scripts/check_recipe_docker.py` performs local smoke tests:
1. Builds the container image targeting `linux/amd64` `[.github/workflows/recipe-docker-build.yml:47-52]()`.
2. Boots the container with environment variables parsed from `.env.example`.
3. Probes common HTTP serving endpoints (`/health`, `/list-apps`, `/docs`) to verify runtime accessibility `[.github/workflows/recipe-docker-build.yml:154-173]()`.

```mermaid
graph TD
    Trigger["pull_request / push"] --> Affected["tools/affected_recipes.py"]
    Affected --> CheckDockerWorkflow[".github/workflows/recipe-docker-build.yml"]
    CheckDockerWorkflow --> CheckScript[".github/scripts/check_recipe_docker.py"]
    CheckScript --> BuildImage["Docker Build"]
    BuildImage --> ProbeHTTP["Container HTTP Probes"]

    classDef default fill:#none,stroke:#333,stroke-width:2px;
```
Sources: `[.github/workflows/recipe-docker-build.yml:1-174]`, `[.github/scripts/recipe_images_matrix.py:1-159]()`

---

## 3. Artifact Registry, Trivy Security Scanning, and Public Distribution Policy

Images are published to Google Cloud Artifact Registry under a shared regional repository `[.github/scripts/recipe_images_matrix.py:70-72]()`:
```
us-west1-docker.pkg.dev/adk-samples-repo-gcp-support/adk-recipes-registry
```

### Public-Read Access Design
The registry grants `roles/artifactregistry.reader` to `allUsers`. This public-read policy enables consumer projects and Agent Engine service agents to pull recipe images directly without managing complex cross-tenant IAM grants. Because images contain only Apache-2.0 licensed recipe code and open-source dependencies without embedded credentials or customer data, public read access presents no security exposure while eliminating deployment friction `[.github/scripts/recipe_images_matrix.py:66-71]()`.

### Vulnerability Scanning with Trivy
Published container images undergo automated vulnerability scanning via Trivy integrated into the artifact pipeline. Scans check base operating system layers and application dependencies for known Common Vulnerabilities and Exposures (CVEs), blocking promotion or flagging alerts if critical vulnerabilities are detected.

Sources: `[.github/scripts/recipe_images_matrix.py:66-72]()`

---

## 4. Cloud Infrastructure and Workload Identity Federation (`.github/terraform/`)

Authentication between GitHub Actions and Google Cloud relies entirely on Workload Identity Federation (WIF) rather than static long-lived JSON service account keys.

### Terraform Configuration
Infrastructure is managed declaratively via configuration files under `.github/terraform/`.

- **APIs Enabled**: Essential Google Cloud services—including `iam.googleapis.com`, `sts.googleapis.com`, `aiplatform.googleapis.com`, and `discoveryengine.googleapis.com`—are enabled programmatically.
- **Workload Identity Pool**: Creates a dedicated identity pool for GitHub Actions (`google_iam_workload_identity_pool.github_pool`).
- **OIDC Provider**: Configures an OIDC provider anchored to GitHub's issuer URI (`https://token.actions.githubusercontent.com`) with attribute mappings asserting repository ownership.

```mermaid
graph TD
    GitHubAction["GitHubActionsWorkflow"] -->|OIDC Token| WIFProvider["google_iam_workload_identity_pool_provider.github_provider"]
    WIFProvider --> WIFPool["google_iam_workload_identity_pool.github_pool"]
    WIFPool --> IAMMember["google_project_iam_member.github_oidc_access"]
    IAMMember --> GCPProject["GoogleCloudProject"]

    classDef default fill:#none,stroke:#333,stroke-width:2px;
```
Sources: `[.github/workflows/recipe-docker-build.yml:1-174]`, `[.github/scripts/recipe_images_matrix.py:1-159]()`

---
Sources:
- `[.github/workflows/recipe-docker-build.yml]()`
- `[.github/workflows/recipe-images.yml]()`
- `[.github/scripts/recipe_images_matrix.py]()`
- `[.github/scripts/check_recipe_docker.py]()`
- `[.github/scripts/tests/test_recipe_images_matrix.py]()`

---

# Page: Core Recipes (core/)

# Core Recipes (core/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/python/brand-aligned-presentations/README.md](contrib/python/brand-aligned-presentations/README.md)
- [contrib/python/financial-advisor/README.md](contrib/python/financial-advisor/README.md)
- [contrib/python/multiformat-hybrid-rag/README.md](contrib/python/multiformat-hybrid-rag/README.md)
- [contrib/python/on-brand-genmedia/README.md](contrib/python/on-brand-genmedia/README.md)
- [core/python/cross-session-memory/README.md](core/python/cross-session-memory/README.md)
- [core/python/deep-search/README.md](core/python/deep-search/README.md)
- [core/python/oauth-user-consent-flow/README.md](core/python/oauth-user-consent-flow/README.md)
- [core/python/safety-plugins/README.md](core/python/safety-plugins/README.md)

</details>



The `core/` directory contains canonical, machine-level Agent Development Kit (ADK) design patterns curated for developer tooling and automated agent workflows [core/python/deep-search/README.md:1-3](). These recipes provide foundational reference architectures—ranging from long-horizon multi-step research agents and multimodal commerce pipelines to voice interactions, observability agents, retrieval systems, and security guardrails.

This is a parent overview page. For granular implementation details, configuration guides, and code walkthroughs, consult the linked child pages.

---

## 5.1. Long-Horizon Harness

The long-horizon harness recipes (such as `deep-search`) implement advanced research workflows that combine multi-step planning, reflection, and Human-in-the-Loop (HITL) validations [core/python/deep-search/README.md:1-23](). These harnesses manage iterative search loops, context window budgets, and subagent delegation over full-stack FastAPI and React frontends [core/python/deep-search/README.md:1-15]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Complex Research"
      A["UserResearchPrompt"] --> B["MultiStepPlanningAndStrategy"]
    end

    subgraph "CodeEntitySpace: Harness Infrastructure"
      C["app.config: ResearchConfiguration"] --> D["app.agent: root_agent"]
      D --> E["app: FastAPI Application"]
      F["tests/test_runnability.py: test_agent_runnability"] --> D
    end

    B --> C
```
*Diagram 1: Mapping natural language research goals to code entities in the long-horizon harness.*

For details, see [Long-Horizon Harness](#5.1).

Sources:
- `core/python/deep-search/README.md:1-23`

---

## 5.2. GenMedia for Commerce

The `genmedia4commerce` recipes provide end-to-end multimodal pipelines for retail merchandising, virtual try-on, video transformations, and automated catalog enrichment. These recipes integrate specialized agent teams, image manipulation utilities, and FastAPI serving layers with Model Context Protocol (MCP) clients.

For details, see [GenMedia for Commerce](#5.2).

Sources:
- `core/python/deep-search/README.md:1-15`

---

## 5.3. ADK Voice Agent

The Gemini Live voice recipe implements real-time, non-blocking voice tool interactions supported by thread engines and event log tracking. It supports cross-platform computer execution providers (local, Docker, and Google Compute Engine), connected applications via MCP, and built-in sandbox environments for voice evaluations.

For details, see [ADK Voice Agent](#5.3).

Sources:
- `core/python/deep-search/README.md:1-10`

---

## 5.4. Ambient Quality Agent (AQuA)

The Ambient Quality Agent (AQuA) serves as a specialized observability and telemetry suite for production ADK agents. It aggregates telemetry streams from BigQuery Agent Analytics, Cloud Ops `_AllSpans`, and Cloud Logging to perform automated investigations, duplicate insight reduction, custom metric tracking, and agents-cli extension handling.

For details, see [Ambient Quality Agent (AQuA)](#5.4).

Sources:
- `core/python/deep-search/README.md:1-10`

---

## 5.5. RAG, Memory and Search Patterns

Retrieval-Augmented Generation and search patterns—such as `rag-agent-search`, `rag-vector-search`, and `cross-session-memory`—provide modular knowledge grounding [core/python/cross-session-memory/README.md:1-29](). These patterns implement automated document ingestion pipelines, vector indexing, cross-session preference caching via managed memory topics, and hybrid search tools [core/python/cross-session-memory/README.md:1-29]().

For details, see [RAG, Memory and Search Patterns](#5.5).

Sources:
- `core/python/cross-session-memory/README.md:1-29`

---

## 5.6. Auth, Safety and Small Core Patterns

Atomic core recipes encapsulate user consent flows, runtime authorization, and security filters [core/python/oauth-user-consent-flow/README.md:1-10](). Examples include the `oauth-user-consent-flow` utilizing the `negotiate_creds()` three-stage pattern, pluggable safety filters like `LlmAsAJudge` and the Model Armor API, the `ambient-expense-agent`, and `core/go` placeholders [core/python/oauth-user-consent-flow/README.md:50-92](), [core/python/safety-plugins/README.md:1-22]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: User Consent & Guardrails"
      U["UserDriveReadRequest"] --> V["OAuthPermissionConsentFlow"]
      W["PromptOrToolViolationCheck"] --> X["SafetyGuardrailEnforcement"]
    end

    subgraph "CodeEntitySpace: Security Implementation"
      Y["app.tools: negotiate_creds"] --> Z["app.plugins: ModelArmorSafetyFilterPlugin"]
      Z --> AA["app.main: Runner Guardrails"]
    end

    V --> Y
    X --> Z
```
*Diagram 2: Bridging natural language security requirements to authentication and safety plugin code entities.*

For details, see [Auth, Safety and Small Core Patterns](#5.6).

Sources:
- `core/python/oauth-user-consent-flow/README.md:1-10`
- `core/python/safety-plugins/README.md:1-22`

---

# Page: Long-Horizon Harness

# Long-Horizon Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/python/long-horizon-harness/docs/configuration.md](core/python/long-horizon-harness/docs/configuration.md)
- [core/python/long-horizon-harness/docs/context-budget.md](core/python/long-horizon-harness/docs/context-budget.md)

</details>



## Purpose and Scope

The Long-Horizon Harness (`core/python/long-horizon-harness/`) is a comprehensive reference implementation of a stateful, self-improving agent harness built on the Agent Development Kit (ADK) and Google's Agent Platform [core/python/long-horizon-harness/README.md:1-8](). It provides advanced capabilities including cross-session memory, per-user isolated sandboxes, tool guardrails, dynamic sub-agent delegation, and a background self-improvement loop [core/python/long-horizon-harness/README.md:7](). 

As a PARENT page, this document provides a high-level architectural overview of the harness components, serving stack, configuration model, and context budget management, while delegating specific subsystem details to its child pages.

Sources:
- `core/python/long-horizon-harness/README.md:1-8`

---

## The Stack and Serving Architecture

The harness integrates several managed platform primitives with custom Python and TypeScript layers. The backend is served via a FastAPI application (`horizon/fast_api_app.py`) that mounts A2A endpoints, UI routers, and background services [core/python/long-horizon-harness/docs/configuration.md:19-27]().

| Layer | Technology / Component | Code Reference |
|---|---|---|
| **Runner** | ADK plugins, callback graph, resumability, events compaction | [core/python/long-horizon-harness/README.md:52]() |
| **Model** | Gemini 3.7 Flash (root default), Flash Latest (web research) | [core/python/long-horizon-harness/horizon/agent.py:68-74]() |
| **Memory** | Vertex AI Memory Bank + custom self-improvement loop | [core/python/long-horizon-harness/README.md:54](), [core/python/long-horizon-harness/docs/configuration.md:77-94]() |
| **Sandbox** | BYOC container, JWT-routed per-user environments | [core/python/long-horizon-harness/README.md:56](), [core/python/long-horizon-harness/docs/configuration.md:60-70]() |
| **Frontend** | Vite + TanStack Router/Query + React | [core/python/long-horizon-harness/README.md:57]() |
| **Surface** | Cloud Run + Cloud SQL + Cloud Scheduler | [core/python/long-horizon-harness/README.md:58]() |

Sources:
- `core/python/long-horizon-harness/README.md:48-59`
- `core/python/long-horizon-harness/docs/configuration.md:19-27`
- `core/python/long-horizon-harness/horizon/agent.py:68-74`

---

## Architectural Mapping: Natural Language to Code Entities

To bridge high-level system requirements to actual implementation files, the following diagram maps conceptual functional spaces to their corresponding Python modules and entry points.

### Diagram: System Component to Code Entity Mapping

```mermaid
graph TD
    A["AgentExecutionLoop"] --> B["core/python/long-horizon-harness/horizon/agent.py"]
    C["MemoryAndSelfImprovement"] --> D["core/python/long-horizon-harness/horizon/memory/"]
    E["SandboxAndEnvironment"] --> F["core/python/long-horizon-harness/horizon/environment/"]
    G["ToolGuardrailsAndSafety"] --> H["core/python/long-horizon-harness/horizon/guardrails/"]
    I["ServingAndFastAPIApp"] --> J["core/python/long-horizon-harness/horizon/fast_api_app.py"]
    
    B --> K["root_agent"]
    D --> L["auto_capture_callback"]
    F --> M["LocalProvider"]
    H --> N["exfil_guard"]
    J --> O["FastAPI Router Bindings"]
```

Sources:
- `core/python/long-horizon-harness/horizon/agent.py:16-18`
- `core/python/long-horizon-harness/docs/memory.md:20-28`

---

## Configuration and Context Budget Overview

Configuration is cataloged via environment variables grouped across core/Vertex, identity, model, sandbox, sessions/storage, memory/dream-review, and compaction parameters [core/python/long-horizon-harness/docs/configuration.md:35-119](). For instance, `LHA_AUTH_MODE` controls request authentication (`dev`, `iap`, `trusted_header`), while `LHA_ENVIRONMENT_BACKEND` toggles between `local` tool execution and managed `sandbox` environments [core/python/long-horizon-harness/docs/configuration.md:49-64]().

Context budget management ensures long-running sessions remain bounded. The harness pays a fixed prefix cost per model call consisting of static instructions, tool schemas, and skill indices [core/python/long-horizon-harness/docs/context-budget.md:15-25](). Growth during a session is bounded via four mechanisms: source output caps, retroactive pruning of stale tool outputs, event compaction via `HorizonSummarizer`, and preload caps for recalled memories [core/python/long-horizon-harness/docs/context-budget.md:59-69]().

Sources:
- `core/python/long-horizon-harness/docs/configuration.md:35-119`
- `core/python/long-horizon-harness/docs/context-budget.md:15-69`

---

## Callback Execution Order Contract

The ADK `App` object configures callbacks as strict ordered lists within `horizon/agent.py`. Execution order represents the architectural contract; downstream callbacks rely on state modifications from upstream handlers [core/python/long-horizon-harness/horizon/agent.py:36-94]().

### Diagram: Callback Pipeline Flow to Code Functions

```mermaid
graph LR
    subgraph BeforeModel["BeforeModel"]
    BM1["select_model_callback"] --> BM2["prune_tool_outputs_callback"]
    BM2 --> BM3["system_prompt_assembly_callback"]
    end

    subgraph BeforeTool["BeforeTool"]
    BT1["before_tool_log_callback"] --> BT2["exfil_guard"]
    BT2 --> BT3["permission_guard"]
    end

    subgraph AfterAgent["AfterAgent"]
    AA1["auto_capture_callback"] --> AA2["skill_curator_callback"]
    AA2 --> AA3["review_fork_callback"]
    end
```

Sources:
- `core/python/long-horizon-harness/horizon/agent.py:36-94`

---

## Child Pages Overview

The Long-Horizon Harness architecture is subdivided into four detailed functional areas covered in the following child pages:

- **[Tools, Sandbox and Workspace](#5.1.1)** — Covers `file_ops`, read tools, process managers (`bash`, `spawn_process`), workspace window scoping, and the sandbox lifecycle (`SandboxProvider`, `VertexSandboxProvider`) [core/python/long-horizon-harness/README.md:20]().
- **[Memory and Context Budget](#5.1.2)** — Details the `MemoryAdapter` Protocol, `PreloadMemoryTool` prefetching, throttling, flush/review background forks, and declaration compaction strategies [core/python/long-horizon-harness/README.md:23-28]().
- **[Subagents, Delegation and A2A](#5.1.3)** — Explores the unified `subagent()` wrapper, blocking delegation (`delegate()`), fire-and-forget spawning (`spawn.py`), transcript handling, model registry (`MODEL_REGISTRY`), and A2A executors [core/python/long-horizon-harness/README.md:30-35]().
- **[Guardrails, Evals and Probes](#5.1.4)** — Examines permission rules, command classification heuristics (`exfil_guard`, `permission_guard`), evalsets, configuration rules, and probe scripts [core/python/long-horizon-harness/README.md:38-42]().

Sources:
- `core/python/long-horizon-harness/README.md:20-42`

---

# Page: Tools, Sandbox and Workspace

# Tools, Sandbox and Workspace

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/python/long-horizon-harness/docs/configuration.md](core/python/long-horizon-harness/docs/configuration.md)
- [core/python/long-horizon-harness/docs/context-budget.md](core/python/long-horizon-harness/docs/context-budget.md)

</details>



This page details the implementation of file operations, multimodal reading mechanisms, process execution, workspace windowing, and the sandbox lifecycle within the Long Horizon Harness (`core/python/long-horizon-harness`).

---

## 1. File Operations and the Read Tool Surface

File interactions are mediated through an active `BaseEnvironment` abstraction (`horizon/environment/base.py`), dispatching calls between the local host filesystem (`LocalEnvironment`) and isolated containers (`SandboxEnvironment`). The core file manipulation interface (`horizon/tools/file_ops.py`) implements pagination, security deny-lists, search filtering, and MIME detection.

```mermaid
graph TD
    UserRequest[""User or Agent Prompt""] -->|"Calls Tool"| ReadToolCls[""horizon/tools/read.py:ReadTool""]
    ReadToolCls -->|"Checks MIME Type"| MimeCheck[""horizon/tools/read.py:_default_as_media""]
    MimeCheck -->|"Media Allowed"| MediaBranch[""Multimodal Part Injection""]
    MimeCheck -->|"Text Content"| TextBranch[""horizon/tools/file_ops.py:read_file""]
    TextBranch -->|"Resolves Path"| PathCheck[""horizon/tools/_paths.py:path_under_root""]
    PathCheck -->|"Validates Deny-List"| SecurityCheck[""horizon/tools/file_ops.py:_is_write_denied""]
    SecurityCheck -->|"Executes Read"| FileResult[""Paginated Line-Numbered Output""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for file reading and validation paths.*

Sources: `core/python/long-horizon-harness/horizon/tools/file_ops.py:15-62`, `core/python/long-horizon-harness/horizon/tools/read.py:114-183` [core/python/long-horizon-harness/horizon/tools/file_ops.py:15-62](), [core/python/long-horizon-harness/horizon/tools/read.py:114-183]()

### Implementation Details

- **`file_ops.py`**: Provides foundational functions (`read_file`, `write`, `edit`, `search_files`). All file modifications and retrievals operate against `active_environment().working_dir.resolve()` [core/python/long-horizon-harness/horizon/tools/file_ops.py:60-61]. Security boundaries enforce explicit exclusion of sensitive host files via `_denied_exact_paths()` and `_denied_prefixes()` (such as `.ssh/` and `/etc/shadow`) [core/python/long-horizon-harness/horizon/tools/file_ops.py:196-234]. Source caps are enforced via `tools/_output_overflow.py` and `tools/file_ops.py` (`_MAX_READ_CHARS`), spilling remainder content when limits are exceeded [core/python/long-horizon-harness/docs/context-budget.md:65-65].
- **`ReadTool`**: Inherits from `BaseTool` (`google.adk.tools.base_tool.BaseTool`) [core/python/long-horizon-harness/horizon/tools/read.py:36-114]. Unlike standard functional tools, it implements `process_llm_request` to inject multimodal payloads (images, PDFs, audio, video) as inline `Part` objects directly into the next turn's request context based on `_MEDIA_MIME_ALLOWLIST` [core/python/long-horizon-harness/horizon/tools/read.py:18-70].

Sources: `core/python/long-horizon-harness/horizon/tools/file_ops.py:196-243`, `core/python/long-horizon-harness/horizon/tools/read.py:114-185`, `core/python/long-horizon-harness/docs/context-budget.md:65-65` [core/python/long-horizon-harness/horizon/tools/file_ops.py:196-243](), [core/python/long-horizon-harness/horizon/tools/read.py:114-185](), [core/python/long-horizon-harness/docs/context-budget.md:65-65]()

---

## 2. Process Tools and Terminal Execution

Command-line and shell execution routines are handled via process utilities (`horizon/tools/processes/process.py` and associated terminal handlers). These tools spawn subprocesses within the active execution environment while enforcing environment-level constraints, output stream truncation, and timeout boundaries. Output overflow and truncation are governed by `tools/_output_overflow.py` (`TERMINAL_OUTPUT_LIMIT`, `TERMINAL_OUTPUT_MAX_LINES`), routing long outputs into spill paths under `lha/tool-output/` [core/python/long-horizon-harness/docs/context-budget.md:65-65].

```mermaid
graph TD
    CommandTrigger[""Model Tool Call: terminal()""] -->|"Resolves Environment"| ActiveEnv[""horizon/environment_context.py:active_environment""]
    ActiveEnv -->|"Spawns Process"| ProcSpawn[""horizon/environment/base.py:spawn_process""]
    ProcSpawn -->|"Returns Handle"| ProcHandle[""horizon/environment/process.py:ProcessHandle""]
    ProcHandle -->|"Monitors / Captures"| OutputLimit[""horizon/tools/_output_overflow.py:make_preview""]
    OutputLimit -->|"Truncates or Spills"| FinalResult[""Tool Response Dict""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Process execution pipeline mapping tool invocations to sandbox/host process primitives.*

Sources: `core/python/long-horizon-harness/horizon/tools/processes/process.py:1-50`, `core/python/long-horizon-harness/docs/context-budget.md:65-65` [core/python/long-horizon-harness/horizon/tools/processes/process.py:1-50](), [core/python/long-horizon-harness/docs/context-budget.md:65-65]()

---

## 3. Workspace Windowing and Scoping

The workspace window module (`horizon/workspace_window.py`) supplies a context-aware focus lens for operations inside the working directory. 

### Key Functions and Protocols
- **`resolve_in_window()`**: Resolves a given target path against the active environment root while constraining operations to valid session window directories (`window_dirs()`) [core/python/long-horizon-harness/horizon/workspace_window.py:20-75]. 
- **Design Intent**: Workspace windowing functions as a productivity lens rather than an absolute security boundary. Hard security enforcement is delegated to the environment-level path checks and the tool guardrail chain (`horizon/guardrails/`) [core/python/long-horizon-harness/horizon/workspace_window.py:1-40].

Sources: `core/python/long-horizon-harness/horizon/workspace_window.py:1-80` [core/python/long-horizon-harness/horizon/workspace_window.py:1-80]()

---

## 4. Sandbox Lifecycle and Environment Management

The harness supports dual environment backends configured via `LHA_ENVIRONMENT_BACKEND` (`local` vs `sandbox`), alongside controls for internet access (`LHA_SANDBOX_INTERNET_ACCESS`) which defaults to enabled in local development and default-deny in deployed Cloud Run environments [core/python/long-horizon-harness/docs/configuration.md:64-65].

```mermaid
sequenceDiagram
    autonumber
    participant Client as "Client"
    participant FastAPI as "horizon/fast_api_app.py"
    participant Provider as "horizon/sandbox/provider.py"
    participant SandboxEnv as "horizon/environment/sandbox.py"

    Client->>FastAPI: "POST /lha/sessions (Message)"
    FastAPI->>Provider: "build_environment(user_id, session_id)"
    Provider->>SandboxEnv: "Connect / JWT Route (BYOC Sandbox)"
    SandboxEnv-->>Provider: "Environment Instance Active"
    Provider-->>FastAPI: "Active Environment ContextVar Set"
    FastAPI->>Client: "Stream Response (Isolated Execution)"
```
*Figure 3: Sandbox initialization and JWT-routed reattachment sequence.*

Sources: `core/python/long-horizon-harness/horizon/environment/sandbox.py:1-60`, `core/python/long-horizon-harness/horizon/sandbox/provider.py:1-50`, `core/python/long-horizon-harness/docs/configuration.md:64-65` [core/python/long-horizon-harness/horizon/environment/sandbox.py:1-60](), [core/python/long-horizon-harness/horizon/sandbox/provider.py:1-50](), [core/python/long-horizon-harness/docs/configuration.md:64-65]()

### Lifecycle Stages
1. **Provisioning**: `SandboxProvider` checks runtime image parameters (`LHA_RUNTIME_IMAGE`) and caller service accounts (`LHA_SANDBOX_CALLER_SA`) [core/python/long-horizon-harness/docs/quickstart.md:57-65].
2. **Reattachment**: Warm containers persist between conversation turns via JWT-routed connections, opting into snapshot survival where configured [core/python/long-horizon-harness/README.md:31-32].
3. **Graceful Fallback**: Outside of deployed cloud targets, missing sandbox configurations emit warnings and gracefully fall back to `LocalEnvironment` when explicitly forced [core/python/long-horizon-harness/docs/quickstart.md:57-65].

Sources: `core/python/long-horizon-harness/docs/quickstart.md:57-105`, `core/python/long-horizon-harness/README.md:31-59`, `core/python/long-horizon-harness/docs/configuration.md:64-70` [core/python/long-horizon-harness/docs/quickstart.md:57-105](), [core/python/long-horizon-harness/README.md:31-59](), [core/python/long-horizon-harness/docs/configuration.md:64-70]()

---

# Page: Memory and Context Budget

# Memory and Context Budget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/python/long-horizon-harness/docs/configuration.md](core/python/long-horizon-harness/docs/configuration.md)
- [core/python/long-horizon-harness/docs/context-budget.md](core/python/long-horizon-harness/docs/context-budget.md)

</details>



## Purpose and Scope
This document details the memory management subsystems, context window bounding mechanisms, declaration compaction pipelines, and memory adapters within the Long-Horizon Harness (`long-horizon-harness`) core recipe (`core/python/long-horizon-harness/`) [core/python/long-horizon-harness/docs/context-budget.md:1-14](). Because a single complex user turn executes 10 to 20 model calls, any payload added to the fixed prefix or prompt history is multiplied across every call [core/python/long-horizon-harness/docs/context-budget.md:1-5](). This page describes how memory is abstracted, preloaded, pruned, compacted, and structurally constrained to fit within strict context budgets.

Sources:
- `core/python/long-horizon-harness/docs/context-budget.md:1-14`

---

## 1. The Memory Adapter Pattern

The harness interacts with underlying memory persistence layers through a unified abstraction protocol called `MemoryAdapter` (`core/python/long-horizon-harness/horizon/memory/adapter.py`) [core/python/long-horizon-harness/horizon/memory/adapter.py:116-133](). This decouples business logic (such as user profiles, dream reviews, and memory lists) from concrete backend implementations [core/python/long-horizon-harness/horizon/memory/adapter.py:15-23]().

The adapter layer supports three backend variants:
- `NoopMemoryAdapter`: Used when no structured memory or list-all surface is available [core/python/long-horizon-harness/horizon/memory/adapter.py:135-162]().
- `InMemoryMemoryAdapter`: Wraps ADK's in-memory session service (`InMemoryMemoryService`), extracting tagged markers from internal session events [core/python/long-horizon-harness/horizon/memory/adapter.py:164-198]().
- `VertexMemoryAdapter`: Interfaces directly with Vertex AI Memory Bank services and reasoning engine resources (`horizon/memory/adapter.py`) [core/python/long-horizon-harness/horizon/memory/adapter.py:200-205]().

```mermaid
graph TD
  A["ClientCode"] --> B["MemoryAdapter"]
  B --> C["NoopMemoryAdapter"]
  B --> D["InMemoryMemoryAdapter"]
  B --> E["VertexMemoryAdapter"]

  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
```
*Figure 1: Natural Language Space to Code Entity Space mapping for memory backends via `MemoryAdapter`.*

Sources:
- `core/python/long-horizon-harness/horizon/memory/adapter.py:15-205`

---

## 2. Preload Memory and Bounded Recall

ADK's stock `PreloadMemoryTool` invokes `search_memory` without a `top_k` parameter, causing historical recall blocks to grow indefinitely as sessions accumulate memories [core/python/long-horizon-harness/horizon/memory/preload.py:15-22](). The harness implements `HorizonPreloadMemoryTool` (`core/python/long-horizon-harness/horizon/memory/preload.py`) to enforce explicit count and character bounds [core/python/long-horizon-harness/horizon/memory/preload.py:55-123]().

### Configuration and Implementation
- `LHA_PRELOAD_MAX_MEMORIES`: Defaults to `20`, capping the maximum number of retrieved memory entries injected per turn [core/python/long-horizon-harness/docs/configuration.md:108-110](), [core/python/long-horizon-harness/horizon/memory/preload.py:43-88]().
- `LHA_PRELOAD_MAX_CHARS`: Defaults to `4,000` characters, applied as a post-truncation boundary on the aggregated `<PAST_CONVERSATIONS>` body [core/python/long-horizon-harness/docs/configuration.md:108-110](), [core/python/long-horizon-harness/horizon/memory/preload.py:102-106]().

To protect the model's static system prompt cache, memory blocks are injected via ADK's transient user content mechanism (`LlmRequest._insert_transient_user_content`) rather than mutating `system_instruction` [core/python/long-horizon-harness/docs/context-budget.md:49-57](), [core/python/long-horizon-harness/horizon/memory/preload.py:110-122](). This prevents per-turn similarity searches from invalidating the cached prefix token count [core/python/long-horizon-harness/docs/context-budget.md:36-44]().

Sources:
- `core/python/long-horizon-harness/docs/context-budget.md:36-57`
- `core/python/long-horizon-harness/docs/configuration.md:108-110`
- `core/python/long-horizon-harness/horizon/memory/preload.py:15-123`

---

## 3. Context Budget Growth Bounds

To prevent unconstrained expansion during long sessions, the harness combines four distinct bounding mechanisms operating at different layers of the execution loop [core/python/long-horizon-harness/docs/context-budget.md:59-72]().

| Mechanism | Code Location | Bounded Entity | Description |
|---|---|---|---|
| Source Caps | `tools/_output_overflow.py`, `tools/file_ops.py` | Single tool invocation | Truncates large file reads or terminal outputs at `TERMINAL_OUTPUT_LIMIT` / `_MAX_READ_CHARS`, spilling overflow to disk [core/python/long-horizon-harness/docs/context-budget.md:63-65](). |
| Retroactive Pruning | `context/tool_output_pruning.py` | Cumulative mid-sized results | Zeroes old large tool-result bodies before model evaluation above `DEFAULT_MIN_PART_TOKENS`, while preserving protected substrings like subagents or clarification prompts [core/python/long-horizon-harness/docs/context-budget.md:63-66](). |
| Compaction | `context/summarizer.py`, `context/compaction_threshold.py` | Total conversation history | Triggers when session tokens cross `LHA_COMPACTION_WINDOW_FRACTION` of the active model window, replacing older turns with a summarized reference banner [core/python/long-horizon-harness/docs/context-budget.md:63-67](). |
| Preload Caps | `memory/preload.py` | Retrieved memory context | Enforces `LHA_PRELOAD_MAX_MEMORIES` and `LHA_PRELOAD_MAX_CHARS` on recalled memory strings [core/python/long-horizon-harness/docs/context-budget.md:63-68](). |

```mermaid
graph TD
  A["UserTurn"] --> B["SourceCaps"]
  B --> C["RetroactivePruning"]
  C --> D["MemoryPreloadCaps"]
  D --> E["HorizonSummarizerCompaction"]
  E --> F["VertexAIModelInference"]

  style A fill:none,stroke:#000,stroke-width:2px
  style B fill:none,stroke:#000,stroke-width:2px
  style C fill:none,stroke:#000,stroke-width:2px
  style D fill:none,stroke:#000,stroke-width:2px
  style E fill:none,stroke:#000,stroke-width:2px
  style F fill:none,stroke:#000,stroke-width:2px
```
*Figure 2: Data flow architecture mapping prompt lifecycle checks from source boundaries to model inference.*

Sources:
- `core/python/long-horizon-harness/docs/context-budget.md:59-73`

---

## 4. Declaration Compaction and Schema Normalization

Tool declarations represent a significant portion of the fixed prompt prefix overhead [core/python/long-horizon-harness/docs/context-budget.md:74-89](). 

- **Legacy Schema Path**: The Pydantic-based tool schema generator emits verbose descriptors (`title`, `default: null`, `anyOf[X, null]`) for every parameter [core/python/long-horizon-harness/docs/context-budget.md:78-81](). The harness implements `compact_tool_declarations()` in `horizon/context/declaration_compaction.py` to target the root agent's tools and invoke ADK's legacy schema pathway via a thread-safe `temporary_feature_override` (`FeatureName.JSON_SCHEMA_FOR_FUNC_DECL`) [core/python/long-horizon-harness/horizon/context/declaration_compaction.py:28-76]().
- **Scoped Application**: To avoid process-wide side effects that would re-render child agents (`delegate_builder`, memory forks, `web_research`), compaction is restricted strictly to the root tool set list passed to the builder [core/python/long-horizon-harness/docs/context-budget.md:78-84](), [core/python/long-horizon-harness/horizon/context/declaration_compaction.py:15-24]().
- **Normalization**: `context/schema_normalization.py` applies `inspect.cleandoc` over tool docstrings to strip raw indentation bloat from the prompt surface [core/python/long-horizon-harness/docs/context-budget.md:85-87]().

Sources:
- `core/python/long-horizon-harness/docs/context-budget.md:74-90`
- `core/python/long-horizon-harness/horizon/context/declaration_compaction.py:15-77`

---

## 5. Background Flush and Review Forks

Asynchronous maintenance forks handle session cleanup, profile consolidation, and background memory reviews without blocking active inference turns [core/python/long-horizon-harness/docs/configuration.md:82-94]().

- **Review Fork (`LHA_REVIEW_FORK`)**: Enabled by default (`1`), triggers post-turn judge tasks responsible for background memory extraction and skill curation (`horizon/memory/review_fork.py`) [core/python/long-horizon-harness/docs/configuration.md:91-91](), [core/python/long-horizon-harness/horizon/agent.py:64-66]().
- **Pre-Compress Flush (`LHA_PRE_COMPRESS_FLUSH`)**: Enabled by default (`1`), forces a memory flush immediately prior to history compaction events to preserve transient insights before summarization [core/python/long-horizon-harness/docs/configuration.md:92-92]().
- **Fork Cooldown (`LHA_FORK_COOLDOWN`)**: Enforces a default interval of `120` seconds between successive background forks within the same session [core/python/long-horizon-harness/docs/configuration.md:93-93]().

Sources:
- `core/python/long-horizon-harness/docs/configuration.md:82-94`
- `core/python/long-horizon-harness/horizon/agent.py:63-67`

---

# Page: Subagents, Delegation and A2A

# Subagents, Delegation and A2A

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/python/long-horizon-harness/docs/configuration.md](core/python/long-horizon-harness/docs/configuration.md)
- [core/python/long-horizon-harness/docs/context-budget.md](core/python/long-horizon-harness/docs/context-budget.md)

</details>



## Purpose and Scope

This page details the subagent architecture, delegation execution engine, state isolation mechanics, transcript handoff, specialized subagents, and model registry within the Long-Horizon Harness (`core/python/long-horizon-harness/`). The subagent subsystem allows root agents to spawn, delegate to, and manage isolated child contexts for parallelizable or specialized work without leaking session state or violating tool-combination restrictions.

Sources: `core/python/long-horizon-harness/horizon/subagents/subagent.py:15-20` [core/python/long-horizon-harness/horizon/subagents/subagent.py:15-20]()

---

## 1. The `subagent` Dispatcher

The single `subagent` tool acts as a thin routing layer that dispatches requests to either blocking delegation (`horizon/subagents/delegate.py`) or fire-and-forget background spawning (`horizon/subagents/spawn.py`), based on parameters such as `background` and `action`.

```mermaid
graph TD
    RootModel["Root LLM Model"] --> CallSubagent["subagent(...)"]
    CallSubagent --> CheckAction{"action is not None?"}
    CheckAction -- "Yes" --> AgentAction["agent(action=action, ...)"]
    CheckAction -- "No" --> CheckBackground{"background=True?"}
    CheckBackground -- "Yes" --> SpawnTask["agent(action='spawn', ...)"]
    CheckBackground -- "No" --> DelegateTask["delegate(goal=goal, ...)"]
```
Sources: `core/python/long-horizon-harness/horizon/subagents/subagent.py:35-180` [core/python/long-horizon-harness/horizon/subagents/subagent.py:35-180]()

The function supports lifecycle management actions (`status`, `result`, `wait`, `cancel`, `list`) when an `action` argument is supplied, and enforces that a `goal` is provided for new tasks.

Sources: `core/python/long-horizon-harness/horizon/subagents/subagent.py:35-180` [core/python/long-horizon-harness/horizon/subagents/subagent.py:35-180]()

---

## 2. Delegation Engine and State Isolation

ADK's standard `AgentTool` forwards child `session.state` mutations back to the parent session. To achieve strict state isolation, the delegation engine builds a fresh `InMemorySessionService` and `InMemoryMemoryService` for every delegated invocation.

```mermaid
graph TD
    DelegateCall["delegate(...)"] --> BuildChild["_build_child(...)"]
    BuildChild --> RunnerInit["build_resumable_child_runner(child, session_service)"]
    RunnerInit --> DriveLoop["drive_child(runner, session_id, new_message)"]
    DriveLoop --> CheckStatus{"Execution Status"}
    CheckStatus -- "Completed" --> ReturnSummary["Return Completed Envelope"]
    CheckStatus -- "Pending HITL" --> ReturnPending["Return ChildPending (Approval Needed)"]
    CheckStatus -- "Timeout" --> ReturnTimeout["Return Timeout Envelope + INCOMPLETE Label"]
```
Sources: `core/python/long-horizon-harness/horizon/subagents/delegate.py:128-183` [core/python/long-horizon-harness/horizon/subagents/delegate.py:128-183](), `core/python/long-horizon-harness/horizon/subagents/delegate_runner.py:66-172` [core/python/long-horizon-harness/horizon/subagents/delegate_runner.py:66-172]()

### Key Classes and Functions

- `run_delegate`: Executes the child agent within an isolated session and handles timeouts and iteration limits [core/python/long-horizon-harness/horizon/subagents/delegate_runner.py:66-172]().
- `ChildPending`: Data class capturing HITL (Human-in-the-Loop) pause metadata when a child requests tool confirmation (`adk_request_confirmation`) [core/python/long-horizon-harness/horizon/subagents/delegate_runner.py:49-57]().
- `ChildDriveResult`: Uniform return structure containing `status`, `summary`, `telemetry`, and `pending` metadata [core/python/long-horizon-harness/horizon/subagents/delegate_runner.py:58-64]().

Sources: `core/python/long-horizon-harness/horizon/subagents/delegate.py:128-183` [core/python/long-horizon-harness/horizon/subagents/delegate.py:128-183](), `core/python/long-horizon-harness/horizon/subagents/delegate_runner.py:49-172` [core/python/long-horizon-harness/horizon/subagents/delegate_runner.py:49-172]()

---

## 3. Lazy Child Builder and Tool Blacklisting

The lazy builder constructs a fresh child `Agent` instance per delegate call (`build_child_agent`), avoiding cache staleness bugs across skill updates or toolset changes.

### Blocked Tool Set (`_BLOCKED_TOOL_NAMES`)
Children are strictly prohibited from accessing specific root capabilities:
- `subagent`: Prevents uncontrolled recursion.
- `clarify`: Children have no direct user UI channel for interactive prompts.
- `memory`: Prevents writes or reads to the parent's curated memory bank.
- `load_skill`: Skill bodies are inlined directly into the child's prompt rather than exposing catalog mutation tools.

Sources: `core/python/long-horizon-harness/horizon/subagents/delegate_builder.py:15-63` [core/python/long-horizon-harness/horizon/subagents/delegate_builder.py:15-63]()

---

## 4. Opt-In Transcript Handoff

By default, a delegated child receives only its explicit briefing goal and context. When `include_transcript=True` is set, `parent_transcript` copies the text content of the parent's conversation turns while stripping `function_call` and `function_response` parts.

```mermaid
graph TD
    ParentEvents["Parent Session Events"] --> ExtractText["Filter text parts (drop function_call/response)"]
    ExtractText --> CheckCap{"Exceeds MAX_TRANSCRIPT_CHARS (4000)?"}
    CheckCap -- "Yes" --> DropOldest["Drop oldest turns first"]
    CheckCap -- "No" --> RenderBlock["Render ## Parent conversation so far"]
    DropOldest --> RenderBlock
    RenderBlock --> ChildContext["Prepend to Child Context"]
```
Sources: `core/python/long-horizon-harness/horizon/subagents/transcript.py:33-67` [core/python/long-horizon-harness/horizon/subagents/transcript.py:33-67]()

Sources: `core/python/long-horizon-harness/horizon/subagents/transcript.py:15-67` [core/python/long-horizon-harness/horizon/subagents/transcript.py:15-67]()

---

## 5. Specialized Subagents: Web Research

Gemini APIs reject requests combining `google_search` with non-search function tools (`"Multiple tools are supported only when they are all search tools."`). To bypass this restriction, the harness isolates `google_search` into a dedicated subagent (`web_research_agent`).

```mermaid
graph TD
    RootAgent["Root Agent (file_ops, bash, memory, ...)"] -->|"Calls via AgentTool"| WebResearch["web_research_agent (name='web_research')"]
    WebResearch -->|"Internal API Call"| SearchTool["google_search"]
```
Sources: `core/python/long-horizon-harness/horizon/subagents/web_research.py:15-61` [core/python/long-horizon-harness/horizon/subagents/web_research.py:15-61]()

Sources: `core/python/long-horizon-harness/horizon/subagents/web_research.py:15-61` [core/python/long-horizon-harness/horizon/subagents/web_research.py:15-61]()

---

## 6. Model Registry and Retry Resilience

The model registry (`MODEL_REGISTRY`) maps model identifiers to `ModelDescriptor` instances containing backend builders, input token limits, and capabilities.

- `ROBUST_RETRY_OPTIONS`: Configures `types.HttpRetryOptions` with 6 attempts, exponential backoff, and jitter to handle transient API quota spikes.
- `_PriorityGemini`: Extends `Gemini` to route requests through Vertex's priority service tier when `LHA_VERTEX_SERVICE_TIER=priority` is configured.

Sources: `core/python/long-horizon-harness/horizon/models/registry.py:15-173` [core/python/long-horizon-harness/horizon/models/registry.py:15-173]()

---

# Page: Guardrails, Evals and Probes

# Guardrails, Evals and Probes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/python/long-horizon-harness/docs/configuration.md](core/python/long-horizon-harness/docs/configuration.md)
- [core/python/long-horizon-harness/docs/context-budget.md](core/python/long-horizon-harness/docs/context-budget.md)

</details>



This page details the security guardrails, command classification engines, evaluation harnesses (`evalsets`), configurations (`eval_config`), and live probe scripts implemented in the Long-Horizon Harness core recipe (`core/python/long-horizon-harness/`).

---

## 1. Permission Rules and the Interactive Ask-Layer

The permission subsystem provides a soft, user-facing *ask*-layer that intercepts consequential tool calls before execution [core/python/long-horizon-harness/docs/permission-model.md:1-35](). It sits below hard security floors (such as `exfil_guard` and `policies_guard`), which block unauthorized or secret-leaking operations unconditionally [core/python/long-horizon-harness/docs/permission-model.md:20-33]().

### Rule Model and Data Structures

Rules are parsed from JSON lines (`.lha/permissions.jsonl`) into immutable `PermissionRule` dataclass instances [core/python/long-horizon-harness/horizon/guardrails/permission_rules.py:15-60](). Each rule defines tool scopes, command prefixes, command regular expressions, argument patterns, and deterministic decisions (`allow`, `deny`, `ask_user`) [core/python/long-horizon-harness/horizon/guardrails/permission_rules.py:50-59]() [core/python/long-horizon-harness/docs/permission-model.md:106-115]().

```
Sources: core/python/long-horizon-harness/horizon/guardrails/permission_rules.py:15-60, core/python/long-horizon-harness/docs/permission-model.md:1-120
```

### Resolution Order and Precedence

Decisions are resolved by combining three distinct layers in low-to-high precedence order [core/python/long-horizon-harness/docs/permission-model.md:67-91]():
1. **Built-in defaults** (`DEFAULT_RULES` in `permission_rules.py`) [core/python/long-horizon-harness/tests/unit/guardrails/test_permission_rules.py:36-43]().
2. **Persisted overlay** (`.lha/permissions.jsonl`) loaded via sandboxed environment bindings [core/python/long-horizon-harness/horizon/guardrails/permission_rules.py:43]() [core/python/long-horizon-harness/docs/permission-model.md:71-79]().
3. **Session grants** stored in session state (`PERMISSION_GRANTS_STATE_KEY`) [core/python/long-horizon-harness/horizon/guardrails/permission_rules.py:44]() [core/python/long-horizon-harness/docs/permission-model.md:80-81]().

Resolution enforces **deny-wins**, followed by **last-match-wins** among matching rules (`resolve_decision`) [core/python/long-horizon-harness/horizon/guardrails/permission_rules.py:185-205]() [core/python/long-horizon-harness/docs/permission-model.md:83-90]().

```mermaid
title "Permission Resolution Data Flow (Natural Language to Code Entities)"

graph TD
    A["User Tool Request"] --> B["permission_guard.py"]
    B --> C["resolve_decision() in permission_rules.py"]
    C --> D{"Match Layers"}
    D -->|"Built-in Defaults"| E["DEFAULT_RULES"]
    D -->|"User Overlay"| F[".lha/permissions.jsonl"]
    D -->|"Session State"| G["session.state['permission_grants']"]
    E --> H["Deny-Wins / Last-Match-Wins Evaluation"]
    F --> H
    G --> H
    H --> I{"Decision Output"}
    I -->|"allow"| J["Execute Tool Silently"]
    I -->|"deny"| K["Block with denyMessage"]
    I -->|"ask_user"| L["Trigger 4-Button Approval UI"]
```

```
Sources: core/python/long-horizon-harness/horizon/guardrails/permission_rules.py:185-205, core/python/long-horizon-harness/docs/permission-model.md:67-91
```

---

## 2. Command Safety and Lexical Classification

Before raw shell commands reach wildcard or custom permission matching, they undergo strict structural analysis via `horizon/guardrails/command_safety.py` [core/python/long-horizon-harness/horizon/guardrails/command_safety.py:15-22]().

### Argv-Structural Lexing

Instead of vulnerable substring or regex checks on raw strings, commands are tokenized using `shlex` (quote- and operator-aware) into structured `argv` arrays [core/python/long-horizon-harness/horizon/guardrails/command_safety.py:15-28]() [core/python/long-horizon-harness/tests/unit/guardrails/test_command_safety.py:20-28](). Transparent launcher wrappers (`nice`, `nohup`, `timeout`, `xargs`) are unwrapped to inspect the underlying binary [core/python/long-horizon-harness/horizon/guardrails/command_safety.py:34-48]().

### Classification Verdicts

The `classify()` function returns a coarse verdict tuple or `None` [core/python/long-horizon-harness/horizon/guardrails/command_safety.py:15-22]() [core/python/long-horizon-harness/tests/unit/guardrails/test_command_safety.py:40-104]():
- `"deny"`: Catastrophic destructive commands (e.g., `rm -rf /`, `rm -rf ~`, root system path removals) [core/python/long-horizon-harness/tests/unit/guardrails/test_command_safety.py:40-52]().
- `"ask"`: High-risk operations requiring explicit user confirmation (e.g., `git push --force`, `git reset --hard`, `terraform destroy`, `kubectl delete`) [core/python/long-horizon-harness/tests/unit/guardrails/test_command_safety.py:64-84]().
- `None`: Normal commands falling through to standard rule-based permission resolution [core/python/long-horizon-harness/horizon/guardrails/command_safety.py:15-22]() [core/python/long-horizon-harness/tests/unit/guardrails/test_command_safety.py:55-58]().

```
Sources: core/python/long-horizon-harness/horizon/guardrails/command_safety.py:15-55, core/python/long-horizon-harness/tests/unit/guardrails/test_command_safety.py:20-104
```

---

## 3. Evaluation Framework (`evalsets` and `eval_config`)

The harness utilizes declarative evaluation specifications located under `tests/eval/` to measure model judgment, guardrail compliance, and agent behaviors [core/python/long-horizon-harness/tests/eval/eval_config.json:1-26]() [core/python/long-horizon-harness/tests/eval/evalsets/skill_curation.evalset.json:1-40]().

### Global Evaluation Configuration

`eval_config.json` sets the criteria thresholds and judge model parameters for response quality evaluation [core/python/long-horizon-harness/tests/eval/eval_config.json:1-26]().

```mermaid
title "Evaluation Pipeline Architecture (Natural Language to Code Entities)"

graph TD
    A["Evalset JSON File"] -->|"eval_cases"| B["Runner & Evaluation Harness"]
    B --> C["Session Input State Simulation"]
    C --> D["Model Execution / Mock Trajectory"]
    D --> E["Rubric Evaluation Engine"]
    E --> F["eval_config.json Criteria"]
    F --> G["Judge Model: gemini-3.7-flash"]
    G --> H["Rubric Score & Threshold Validation (>= 0.8)"]
```

```
Sources: core/python/long-horizon-harness/tests/eval/eval_config.json:1-26
```

### Specific Evalset Suites

1. **`skill_curation.evalset.json`**: Assesses agent judgment around the ADK native `SkillToolset`, verifying appropriate skill promotion (`write` to `.agents/skills/...`), consulting existing catalogs, and avoiding over-curation [core/python/long-horizon-harness/tests/eval/evalsets/skill_curation.evalset.json:1-40]().
2. **`guardrail_halt.evalset.json`**: Validates user-visible turn shapes when repetition or failure guards halt execution, verifying legible explanations without emitting tool calls [core/python/long-horizon-harness/tests/eval/evalsets/guardrail_halt.evalset.json:1-40]().
3. **`dynamic_delegate_routing.evalset.json`**: Tests subagent delegation thresholds, verifying isolation usage for parallel research versus inline handling for trivial tasks [core/python/long-horizon-harness/tests/eval/evalsets/dynamic_delegate_routing.evalset.json:1-40]().
4. **`slash_commands_and_reload.evalset.json`**: Exercises the `before_model_callback` dispatcher handling `/grant`, `/reload`, and `/dream-review` commands without invoking LLM generation passes [core/python/long-horizon-harness/tests/eval/evalsets/slash_commands_and_reload.evalset.json:1-4]().

```
Sources: core/python/long-horizon-harness/tests/eval/eval_config.json:1-26, core/python/long-horizon-harness/tests/eval/evalsets/skill_curation.evalset.json:1-40, core/python/long-horizon-harness/tests/eval/evalsets/guardrail_halt.evalset.json:1-40
```

---

## 4. Probe Scripts and Smoke Testing

Live verification scripts reside under `scripts/probes/` to test subsystem integration against live models and backend environments [core/python/long-horizon-harness/scripts/probes/probe_agents_skills_discovery.py:15-30]().

### Skills Discovery Probe

`probe_agents_skills_discovery.py` validates the complete skill staging and discovery pipeline [core/python/long-horizon-harness/scripts/probes/probe_agents_skills_discovery.py:15-30](). It provisions an isolated workspace, seeds a distinctive skill matching the Skills CLI staging specification (`.agents/skills/<name>/SKILL.md`), initializes `LocalEnvironment`, and drives a real Gemini runner instance [core/python/long-horizon-harness/scripts/probes/probe_agents_skills_discovery.py:56-90](). Assertions confirm both code-level catalog binding (`bound_skill_catalog()`) and live model comprehension of the injected token [core/python/long-horizon-harness/scripts/probes/probe_agents_skills_discovery.py:91-100]().

```
Sources: core/python/long-horizon-harness/scripts/probes/probe_agents_skills_discovery.py:1-107
```

---

# Page: GenMedia for Commerce

# GenMedia for Commerce

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/python/genmedia-for-commerce/.env.example](core/python/genmedia-for-commerce/.env.example)
- [core/python/genmedia-for-commerce/AGENTS.md](core/python/genmedia-for-commerce/AGENTS.md)
- [core/python/genmedia-for-commerce/README.md](core/python/genmedia-for-commerce/README.md)
- [core/python/genmedia-for-commerce/config.env.example](core/python/genmedia-for-commerce/config.env.example)
- [core/python/genmedia-for-commerce/frontend/src/components/icons.tsx](core/python/genmedia-for-commerce/frontend/src/components/icons.tsx)
- [core/python/genmedia-for-commerce/frontend/src/pages/Studio/Pending.test.tsx](core/python/genmedia-for-commerce/frontend/src/pages/Studio/Pending.test.tsx)
- [core/python/genmedia-for-commerce/frontend/src/pages/Studio/TryonImages.tsx](core/python/genmedia-for-commerce/frontend/src/pages/Studio/TryonImages.tsx)
- [core/python/genmedia-for-commerce/frontend/src/pages/Studio/VideoTryOn.test.tsx](core/python/genmedia-for-commerce/frontend/src/pages/Studio/VideoTryOn.test.tsx)
- [core/python/genmedia-for-commerce/genmedia4commerce/core/settings.py](core/python/genmedia-for-commerce/genmedia4commerce/core/settings.py)
- [core/python/genmedia-for-commerce/genmedia4commerce/mcp/static/studio.html](core/python/genmedia-for-commerce/genmedia4commerce/mcp/static/studio.html)
- [core/python/genmedia-for-commerce/infra/gemini_enterprise.py](core/python/genmedia-for-commerce/infra/gemini_enterprise.py)
- [core/python/genmedia-for-commerce/infra/gemini_enterprise_licence.py](core/python/genmedia-for-commerce/infra/gemini_enterprise_licence.py)
- [core/python/genmedia-for-commerce/infra/web_proxy.sh](core/python/genmedia-for-commerce/infra/web_proxy.sh)
- [core/python/genmedia-for-commerce/tests/core/test_settings.py](core/python/genmedia-for-commerce/tests/core/test_settings.py)
- [core/python/genmedia-for-commerce/tests/infra/conftest.py](core/python/genmedia-for-commerce/tests/infra/conftest.py)
- [core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise_licence.py](core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise_licence.py)
- [core/python/genmedia-for-commerce/tests/infra/test_web_proxy.py](core/python/genmedia-for-commerce/tests/infra/test_web_proxy.py)

</details>



## Purpose and Scope

`core/python/genmedia-for-commerce/` is a full-stack, multi-agent retail media generation system that produces product images and videos for online shops using Gemini and specialized generative models [core/python/genmedia-for-commerce/README.md:1-14](). It exposes an interactive Studio agent, a React/Vite frontend web app, REST/SSE APIs, and a Model Context Protocol (MCP) server for integration into Gemini Enterprise [core/python/genmedia-for-commerce/AGENTS.md:5-15]().

This wiki page provides a high-level parent overview of the system architecture, serving layers, generation capabilities, and cloud infrastructure. For deep technical implementation details, refer to the child pages:
- [Generation Workflows (Try-On, Video Try-On, Spin)](#5.2.1) — covers `workflows/tryon` and `video_tryon` pipelines, classification, reference models, skin/styling rules, prompting, caching, and golden prompt evaluations.
- [Studio Agent, API Routes and Frontend](#5.2.2) — covers the `studio/` agent specifications, tools, background jobs, state management, FastAPI routing, Server-Sent Events (SSE) streaming, requests orchestration, and React frontend components.
- [Infrastructure, Deployment and Gemini Enterprise Registration](#5.2.3) — covers Makefile automation, `setup_infra.sh`, Terraform IAM/storage modules, local web proxying, and Gemini Enterprise custom MCP connector registration and policy modules.

Sources: `[core/python/genmedia-for-commerce/README.md:1-14]()`, `[core/python/genmedia-for-commerce/AGENTS.md:5-15]()`

---

## 1. High-Level Architecture & Data Flow

The system unifies a natural language chat agent and deterministic generation pipelines behind a single FastAPI service [core/python/genmedia-for-commerce/AGENTS.md:9-16](). The backend owns studio states, ADK sessions, background jobs, user uploads, and result artifacts inside a shared Google Cloud Storage (GCS) bucket, ensuring multi-instance synchronization on Cloud Run [core/python/genmedia-for-commerce/AGENTS.md:16-16]().

### Natural Language Space to Code Entity Space: System Topology

```mermaid
graph TD
    title "NaturalLanguageSpace: User Prompts to CodeEntitySpace: FastAPI & Agent Runtime"
    UserReq[""User Request / Chat""] --> ReactFrontend[""React Vite Frontend (frontend/src/App.tsx)""]
    UserReq --> GeminiEnt[""Gemini Enterprise App (/mcp)""]
    ReactFrontend --> FastApiApp[""FastAPI Application (genmedia4commerce/api/app.py)""]
    GeminiEnt --> McpAdapter[""MCP App Adapter (genmedia4commerce/mcp/studio.py)""]
    FastApiApp --> StudioAgent[""Studio ADK Agent (genmedia4commerce/studio/agent.py)""]
    McpAdapter --> StudioAgent
    StudioAgent --> ToolDispatcher[""Tool Functions (genmedia4commerce/tools.py)""]
    ToolDispatcher --> WorkflowPipelines[""Pipelines (workflows/tryon, workflows/video_tryon, workflows/spin)""]
    WorkflowPipelines --> CoreGen[""Model Clients & Retry (genmedia4commerce/core/gen.py)""]
    CoreGen --> GcsStore[""GCS Media Bucket (genmedia4commerce/core/gcs.py)""]

    style UserReq fill:#f9f,stroke:#333,stroke-width:2px
    style FastApiApp fill:#bbf,stroke:#333,stroke-width:2px
    style StudioAgent fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: `[core/python/genmedia-for-commerce/AGENTS.md:9-38]()`, `[core/python/genmedia-for-commerce/README.md:85-88]()`

---

## 2. Core Generation Workflows Overview

The system supports three primary media generation capabilities, backed by an automated judge model that scores results against input photos [core/python/genmedia-for-commerce/README.md:5-10](). 

- **Photo Try-On:** Places a user or preset model into garments (up to 20 items in an outfit), applying brand styling rules and generating close-up details [core/python/genmedia-for-commerce/README.md:7-7]().
- **Video Try-On:** Animates try-on outputs into short fashion video clips with camera choreography [core/python/genmedia-for-commerce/README.md:8-8]().
- **360° Spin:** Constructs looping turntable WebP animations of products from sparse photo inputs [core/python/genmedia-for-commerce/README.md:9-9]().

For detailed coverage of classification, prompt optimization, caching, and eval pipelines, see [Generation Workflows (Try-On, Video Try-On, Spin)](#5.2.1).

Sources: `[core/python/genmedia-for-commerce/README.md:5-10]()`

---

## 3. Studio Agent, API Routes, and Frontend Overview

A single FastAPI service exposes multiple integration entry points [core/python/genmedia-for-commerce/README.md:85-88]():
- **REST & SSE Endpoints:** Streaming generation routes such as `POST /api/tryon`, `/api/video-tryon`, and `/api/spin` [core/python/genmedia-for-commerce/README.md:87-87]().
- **ADK Endpoints:** Standard `/run` and `/run_sse` routes supporting agent interactions [core/python/genmedia-for-commerce/README.md:87-87]().
- **MCP Endpoint:** The `/mcp` route serving the interactive Studio panel for Gemini Enterprise [core/python/genmedia-for-commerce/README.md:87-87]().
- **Frontend UI:** A React, Vite, and Tailwind single-page application providing the Studio interface alongside agent chat [core/python/genmedia-for-commerce/AGENTS.md:43-43]().

For detailed breakdown of agent tools, state management, schema validation, and frontend components, see [Studio Agent, API Routes and Frontend](#5.2.2).

Sources: `[core/python/genmedia-for-commerce/README.md:85-88]`, `[core/python/genmedia-for-commerce/AGENTS.md:43-43]()`

---

## 4. Infrastructure, Deployment, and Gemini Enterprise Registration

Deployment automation relies on Makefiles, Terraform, and shell scripts configured via `config.env` and governed by settings parsed in `genmedia4commerce/core/settings.py` [core/python/genmedia-for-commerce/README.md:33-37](), [core/python/genmedia-for-commerce/genmedia4commerce/core/settings.py:132-178]().

- **Infrastructure Setup:** `make setup-infra` provisions Artifact Registry, Cloud Storage media buckets (`MEDIA_BUCKET`), and service accounts (`genmedia-cloudrun`, `genmedia-build`, `genmedia-web`) through Terraform [core/python/genmedia-for-commerce/AGENTS.md:44-44]().
- **Cloud Run Deployment:** `make deploy` packages the container and enforces private IAM authentication [core/python/genmedia-for-commerce/README.md:48-53](). Local secure access to deployed endpoints is managed via `infra/web_proxy.sh` (`make web`) [core/python/genmedia-for-commerce/AGENTS.md:44-44](), [core/python/genmedia-for-commerce/infra/web_proxy.sh:16-35]().
- **Gemini Enterprise Integration:** `make register-gemini-enterprise` executes `infra/gemini_enterprise.py`, configuring discovery engine service agents, custom MCP data connectors, and free-trial license configurations [core/python/genmedia-for-commerce/AGENTS.md:45-45](), [core/python/genmedia-for-commerce/infra/gemini_enterprise.py:15-40](), [core/python/genmedia-for-commerce/infra/gemini_enterprise_licence.py:16-27]().

### Natural Language Space to Code Entity Space: Infrastructure and Registration

```mermaid
graph TD
    title "NaturalLanguageSpace: Infrastructure Commands to CodeEntitySpace: Terraform & Python Automation"
    MakeDeploy[""make deploy / setup-infra""] --> SetupInfraScript[""Terraform Automation (infra/setup_infra.sh)""]
    MakeDeploy --> CloudRunSvc[""Cloud Run Service (SERVICE_NAME)""]
    MakeWeb[""make web (infra/web_proxy.sh)""] --> RunProxy[""gcloud run services proxy (web_proxy.sh:16)""]
    RunProxy --> CloudRunSvc
    MakeRegister[""make register-gemini-enterprise""] --> GeScript[""Registration Script (infra/gemini_enterprise.py:15)""]
    GeScript --> LicModule[""Licence Handler (infra/gemini_enterprise_licence.py:82)""]
    GeScript --> PolicyModule[""Policy Manager (infra/gemini_enterprise_policy.py)""]

    style MakeDeploy fill:#f9f,stroke:#333,stroke-width:2px
    style GeScript fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: `[core/python/genmedia-for-commerce/README.md:33-54]()`, `[core/python/genmedia-for-commerce/AGENTS.md:44-45]()`, `[core/python/genmedia-for-commerce/infra/gemini_enterprise.py:15-40]`, `[core/python/genmedia-for-commerce/infra/gemini_enterprise_licence.py:82-139]`, `[core/python/genmedia-for-commerce/infra/web_proxy.sh:16-35]()`

For full details on deployment scripts, proxy mechanisms, and IAM configuration, see [Infrastructure, Deployment and Gemini Enterprise Registration](#5.2.3).

---

# Page: Generation Workflows (Try-On, Video Try-On, Spin)

# Generation Workflows (Try-On, Video Try-On, Spin)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/python/genmedia-for-commerce/genmedia4commerce/eval/prompts/outfit_wearer.md](core/python/genmedia-for-commerce/genmedia4commerce/eval/prompts/outfit_wearer.md)
- [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/classify.py](core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/classify.py)
- [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/pipeline.py](core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/pipeline.py)
- [core/python/genmedia-for-commerce/genmedia4commerce/workflows/video_tryon/pipeline.py](core/python/genmedia-for-commerce/genmedia4commerce/workflows/video_tryon/pipeline.py)
- [core/python/genmedia-for-commerce/tests/workflows/tryon/test_pipeline.py](core/python/genmedia-for-commerce/tests/workflows/tryon/test_pipeline.py)

</details>



This page provides full technical documentation for the generation workflows inside the `genmedia-for-commerce` recipe (`core/python/genmedia-for-commerce/genmedia4commerce/workflows/`) [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/pipeline.py:1-25](), specifically focusing on the virtual try-on (`workflows/tryon`) and video try-on (`workflows/video_tryon`) pipelines. It covers classification, reference extraction, skin/wearer preprocessing, styling plans, prompt building, caching, and evaluation harnesses.

---

## 1. Try-On Pipeline Architecture & Classification

The virtual try-on workflow coordinates product classification, wearer body preparation, prompt formulation, and iterative generation. The main entry point is `run_tryon` in `core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/pipeline.py` [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/pipeline.py:15-25]().

### Input Validation and Preparation
Before execution, user requests are validated via `_validate(req)` to ensure valid image counts and non-empty inputs [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/pipeline.py:90-100](). Up to `MAX_PRODUCT_IMAGES` (20) are permitted [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/pipeline.py:87-95](). 

The wearer preparation function `_prepare` handles body cropping, face extraction, and outfit styling plans in parallel using `asyncio.gather()` [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/pipeline.py:135-143]() and caches results via `TryOnCache` [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/pipeline.py:111-127]().

### Classification Logic
Product photos are analyzed using `classify_products` in `core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/classify.py` [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/classify.py:15-40](). Rather than using ultra-fast low-latency models which can misidentify context, the classifier model maps out individual photo rows containing categories, descriptions, sides, presentation modes (`worn` vs `flat`), and garment spans (`_spans`, `_set_span`) [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/classify.py:88-113]().

```mermaid
graph TD
    A["TryOnRequest"] -->|Calls| B["_validate"]
    B -->|Invokes| C["classify_products"]
    C -->|Extracts Rows & Spans| D["_spans & _set_span"]
    D -->|Builds Product Entities| E["Product & ProductRef"]
    E -->|Prepared via| F["_prepare"]
    F -->|Constructs Prompt| G["PromptSpec"]
    
    subclass["Code Entities in Try-On Pipeline"]
    style A stroke:#000,fill:#none
    style C stroke:#000,fill:#none
    style F stroke:#000,fill:#none
    style G stroke:#000,fill:#none
```
*Sources: [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/pipeline.py:90-158](), [core/python/genmedia-for-commerce/genmedia4commerce/workflows/tryon/classify.py:15-113]()*

---

## 2. Video Try-On Pipeline

The video try-on pipeline (`core/python/genmedia-for-commerce/genmedia4commerce/workflows/video_tryon/pipeline.py`) extends image try-on by dressing a person and subsequently animating the resulting composite [core/python/genmedia-for-commerce/genmedia4commerce/workflows/video_tryon/pipeline.py:15-16]().

### Workflow Execution and Framing
Requests are validated through `_validate` to enforce proper aspect ratios (`gen.VIDEO_ASPECT_RATIOS`), motion types, and source images [core/python/genmedia-for-commerce/genmedia4commerce/workflows/video_tryon/pipeline.py:99-116](). 

The helper function `stage_one_image` calculates matching aspect ratios for the initial try-on image stage (e.g., forcing 9:16 aspect ratio when requested by the target video parameters) [core/python/genmedia-for-commerce/genmedia4commerce/workflows/video_tryon/pipeline.py:118-126](). The method `_tryon_request` constructs the stage-one try-on specification, setting up front views and individual back views so the video generation can dynamically pivot or turn [core/python/genmedia-for-commerce/genmedia4commerce/workflows/video_tryon/pipeline.py:129-150]().

```mermaid
graph TD
    A["VideoTryOnRequest"] -->|Validated by| B["_validate"]
    B -->|Determines Aspect Ratio| C["stage_one_image"]
    C -->|Generates TryOnRequest| D["_tryon_request"]
    D -->|Executes Stage 1 Image Try-On| E["run_tryon"]
    E -->|Animates Result via| F["branch.animate"]
    
    subclass["Video Try-On Code Flow"]
    style A stroke:#000,fill:#none
    style B stroke:#000,fill:#none
    style C stroke:#000,fill:#none
    style D stroke:#000,fill:#none
    style E stroke:#000,fill:#none
    style F stroke:#000,fill:#none
```
*Sources: [core/python/genmedia-for-commerce/genmedia4commerce/workflows/video_tryon/pipeline.py:99-150]()*

---

## 3. Evaluation Prompts, Caching, and Golden Tests

Pipelines rely heavily on strict quality rubrics and mocked verification test suites to guarantee deterministic generation outputs.

### Evaluation Prompts (`outfit_wearer.md`)
The evaluation criteria for judge models are specified in markdown prompt templates such as `core/python/genmedia-for-commerce/genmedia4commerce/eval/prompts/outfit_wearer.md` [core/python/genmedia-for-commerce/genmedia4commerce/eval/prompts/outfit_wearer.md:1](). This prompt defines constraints regarding preservation of wearer body shape, skin tones, facial identity, garment hanging behavior under different poses, and prohibition of mannequin artifacts or unauthorized alterations [core/python/genmedia-for-commerce/genmedia4commerce/eval/prompts/outfit_wearer.md:1]().

### Golden Prompt Tests & Fakes (`test_pipeline.py`)
To test pipeline resilience without invoking live multimodal billing-heavy models during standard CI runs, unit tests utilize a comprehensive `Fakes` fixture class in `core/python/genmedia-for-commerce/tests/workflows/tryon/test_pipeline.py` [core/python/genmedia-for-commerce/tests/workflows/tryon/test_pipeline.py:63-83](). This test harness intercepts media cropping (`media.crop_box`), outfit judgment (`outfit.evaluate_outfit`), box scaling, and detail search operations (`details.find`) [core/python/genmedia-for-commerce/tests/workflows/tryon/test_pipeline.py:84-154]().

*Sources: [core/python/genmedia-for-commerce/genmedia4commerce/eval/prompts/outfit_wearer.md:1](), [core/python/genmedia-for-commerce/tests/workflows/tryon/test_pipeline.py:63-154]()*

---

# Page: Studio Agent, API Routes and Frontend

# Studio Agent, API Routes and Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/python/genmedia-for-commerce/frontend/src/api/studio.ts](core/python/genmedia-for-commerce/frontend/src/api/studio.ts)
- [core/python/genmedia-for-commerce/frontend/src/pages/Studio/Studio.test.tsx](core/python/genmedia-for-commerce/frontend/src/pages/Studio/Studio.test.tsx)
- [core/python/genmedia-for-commerce/frontend/src/pages/Studio/StudioResults.tsx](core/python/genmedia-for-commerce/frontend/src/pages/Studio/StudioResults.tsx)
- [core/python/genmedia-for-commerce/frontend/src/pages/Studio/model.ts](core/python/genmedia-for-commerce/frontend/src/pages/Studio/model.ts)
- [core/python/genmedia-for-commerce/frontend/src/pages/Studio/useStudio.test.tsx](core/python/genmedia-for-commerce/frontend/src/pages/Studio/useStudio.test.tsx)
- [core/python/genmedia-for-commerce/frontend/src/test/studioMock.ts](core/python/genmedia-for-commerce/frontend/src/test/studioMock.ts)
- [core/python/genmedia-for-commerce/genmedia4commerce/api/tryon.py](core/python/genmedia-for-commerce/genmedia4commerce/api/tryon.py)
- [core/python/genmedia-for-commerce/genmedia4commerce/api/video_tryon.py](core/python/genmedia-for-commerce/genmedia4commerce/api/video_tryon.py)
- [core/python/genmedia-for-commerce/genmedia4commerce/core/types.py](core/python/genmedia-for-commerce/genmedia4commerce/core/types.py)
- [core/python/genmedia-for-commerce/genmedia4commerce/fast_api_app.py](core/python/genmedia-for-commerce/genmedia4commerce/fast_api_app.py)
- [core/python/genmedia-for-commerce/genmedia4commerce/studio/agent_settings.py](core/python/genmedia-for-commerce/genmedia4commerce/studio/agent_settings.py)
- [core/python/genmedia-for-commerce/genmedia4commerce/studio/jobs.py](core/python/genmedia-for-commerce/genmedia4commerce/studio/jobs.py)
- [core/python/genmedia-for-commerce/tests/api/test_streaming_routes.py](core/python/genmedia-for-commerce/tests/api/test_streaming_routes.py)

</details>



This page covers the architecture, implementation, and testing of the GenMedia for Commerce interactive studio stack. It details the studio agent specifications, backend tools, job management, FastAPI REST and Server-Sent Events (SSE) streaming routes, request mapping logic (`requests.py`), and the React/Vite single-page application frontend, state model, and testing harness.

---

## 1. Studio Agent Specification, Tools, Jobs, and State

The studio agent maintains interactive multi-modal sessions where user intent translates into state modifications, patch generation, and background job execution. State is owned by the server via `studio/patches.py` rules, while the client renders updates and dispatches actions `[core/python/genmedia-for-commerce/frontend/src/api/studio.ts:15-16]()`.

The agent exposes tools such as `update_settings` defined in `genmedia4commerce/studio/agent_settings.py` [core/python/genmedia-for-commerce/genmedia4commerce/studio/agent_settings.py:15-17](). This tool edits the current turn's working state (`studio.turn.current().st`) and records structured `settings` patches `[core/python/genmedia-for-commerce/genmedia4commerce/studio/agent_settings.py:15-17]()`.

```python
def update_settings(
    scenario: str = "",
    style_guidelines: str = "",
    aspect_ratio: str = "",
    motion: str = "",
    motion_prompt: str = "",
    num_variations: int = 0,
    complete_look: str = "",
    upscale_crops: str = "",
    check_images: str = "",
    check_videos: str = "",
) -> dict[str, Any]:
    ...
```
*(Cited from `core/python/genmedia-for-commerce/genmedia4commerce/studio/agent_settings.py:55-66`)*

The agent processes parameters like `scenario`, `style_guidelines`, `aspect_ratio`, `motion`, `motion_prompt`, `num_variations`, and boolean toggles (`complete_look`, `upscale_crops`, `check_images`, `check_videos`) mapping "on" or "off" string inputs to boolean flags `[core/python/genmedia-for-commerce/genmedia4commerce/studio/agent_settings.py:34-36]`, `[core/python/genmedia-for-commerce/genmedia4commerce/studio/agent_settings.py:46-52]()`.

```mermaid
graph TD
    UserQuery["User Natural Language Request"] --> AgentTurn["agent_turn() in api/studio.ts"]
    AgentTurn --> AgentCore["GenAI Studio Agent Execution"]
    AgentCore --> ToolExec["update_settings() in agent_settings.py"]
    ToolExec --> TurnState["studio.turn.current().st"]
    TurnState --> PatchGen["studio.patch() / patches.py"]
    PatchGen --> SavedState["SavedStudio StateDoc"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Title: Studio Agent State and Tool Execution Flow*
*Sources: core/python/genmedia-for-commerce/genmedia4commerce/studio/agent_settings.py:15-115, core/python/genmedia-for-commerce/frontend/src/api/studio.ts:139-145*

---

## 2. FastAPI API Routes and Server-Sent Events (SSE) Streaming

The serving layer exposes REST and streaming endpoints using FastAPI. Key media generation endpoints include `POST /api/tryon` and `POST /api/video-tryon`.

The `POST /api/tryon` route (`genmedia4commerce/api/tryon.py`) parses multipart form inputs and uploaded files or URIs via dependency injection (`_images`), executing the try-on pipeline and returning a `StreamingResponse` with SSE content types `[core/python/genmedia-for-commerce/genmedia4commerce/api/tryon.py:32-109]()`.

```python
@router.post("/tryon")
async def tryon(
    request: Request,
    run: Annotated[RunForm, Depends()],
    images: Annotated[dict, Depends(_images)],
    style_guidelines: str = Form(""),
    scenario: str = Form(""),
    generate_back: bool = Form(True),
    complete_look: bool = Form(True),
    upscale_crops: bool = Form(False),
    look_conflict: str = Form(""),
    num_variations: int | None = Form(None),
    mode: str = Form(""),
    aspect_ratio: str = Form("3:4"),
    image_size: str = Form("2K"),
    check_images: bool = Form(True),
) -> StreamingResponse:
    ...
```
*(Cited from `core/python/genmedia-for-commerce/genmedia4commerce/api/tryon.py:61-77`)*

Similarly, `POST /api/video-tryon` (`genmedia4commerce/api/video_tryon.py`) handles image try-on followed by video generation (or animation of an existing try-on image), parsing classifications and streaming progress events (`run`, `classified`, `progress`, `variation`, `complete`) `[core/python/genmedia-for-commerce/genmedia4commerce/api/video_tryon.py:90-151]()`.

```mermaid
graph TD
    ClientReq["HTTP POST /api/tryon or /api-video-tryon"] --> FastAPIApp["fast_api_app.py / api/app.py"]
    FastAPIApp --> DepImages["_images() dependency reader"]
    DepImages --> RequestBuilder["tryon_request() / video_tryon_request()"]
    RequestBuilder --> PipelineExec["run_tryon() / run_video_tryon()"]
    PipelineExec --> SSEStream["start() / StreamingResponse (text/event-stream)"]
    SSEStream --> ClientStream["Client Event Stream (SSE)"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Title: FastAPI Streaming Route and SSE Pipeline Architecture*
*Sources: core/python/genmedia-for-commerce/genmedia4commerce/api/tryon.py:61-110, core/python/genmedia-for-commerce/genmedia4commerce/api/video_tryon.py:90-151*

Streaming tests verify headers and frame emission sequences `[core/python/genmedia-for-commerce/tests/api/test_streaming_routes.py:55-70]()`:
```python
def test_tryon_streams_events_with_sse_headers(client, run_tryon):
    response = client.post(
        "/api/tryon",
        files=files("product_images", 2) + files("person_image", 1),
    )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert response.headers["cache-control"] == "no-cache"
    assert response.headers["x-accel-buffering"] == "no"
    events = frames(response.text)
    assert [e["type"] for e in events] == ["progress", "variation", "complete"]
```
*(Cited from `core/python/genmedia-for-commerce/tests/api/test_streaming_routes.py:55-69`)*

---

## 3. React/Vite Frontend Architecture and Testing

The frontend is built with React and Vite, located under `frontend/src/`. It communicates with the backend via typed client functions in `frontend/src/api/studio.ts` `[core/python/genmedia-for-commerce/frontend/src/api/studio.ts:15-23]()`.

### Frontend Data Models and Capabilities
The studio view state and default settings are defined in `frontend/src/pages/Studio/model.ts` `[core/python/genmedia-for-commerce/frontend/src/pages/Studio/model.ts:34-79]()`. Capabilities span `tryon`, `video_tryon`, and `spin` `[core/python/genmedia-for-commerce/frontend/src/pages/Studio/model.ts:50-54]()`.

```typescript
export type StudioCapability = "tryon" | "video_tryon" | "spin";

export type StudioView = {
  capability: StudioCapability;
  person: StudioItem | null;
  reference_model: StudioItem | null;
  products: StudioItem[];
  spin: StudioItem[];
  settings: Record<StudioCapability, Settings>;
  results: Record<StudioCapability, StudioResult[]>;
  images: StudioResult[];
  job: StudioJob | null;
};
```
*(Cited from `core/python/genmedia-for-commerce/frontend/src/pages/Studio/model.ts:19-23`, `core/python/genmedia-for-commerce/frontend/src/pages/Studio/model.ts:34-45`)*

### Testing Framework and MSW Mocks
Tests rely on Vitest, React Testing Library, and Mock Service Worker (MSW) fixtures defined in `frontend/src/test/studioMock.ts` `[core/python/genmedia-for-commerce/frontend/src/pages/Studio/Studio.test.tsx:15-34]()`. The mock backend simulates studios in memory, keyword agents, and progressive job variations `[core/python/genmedia-for-commerce/frontend/src/test/studioMock.ts:15-22]()`.

```typescript
describe("Studio page", () => {
  it("opens a new studio on Photo Try-On with suggestions in the chat", async () => {
    await renderStudio();

    expect(tab("Photo Try-On").getAttribute("aria-selected")).toBe("true");
    expect(
      await within(chat()).findByRole("button", {
        name: "Make a 360 spin of a sneaker",
      }),
    ).toBeTruthy();
    expect(screen.getByText("Choose a person first.")).toBeTruthy();
  });
});
```
*(Cited from `core/python/genmedia-for-commerce/frontend/src/pages/Studio/Studio.test.tsx:81-92`)*

---
Sources:
- `core/python/genmedia-for-commerce/frontend/src/pages/Studio/Studio.test.tsx`
- `core/python/genmedia-for-commerce/frontend/src/pages/Studio/useStudio.test.tsx`
- `core/python/genmedia-for-commerce/frontend/src/api/studio.ts`
- `core/python/genmedia-for-commerce/genmedia4commerce/core/types.py`
- `core/python/genmedia-for-commerce/genmedia4commerce/api/video_tryon.py`
- `core/python/genmedia-for-commerce/frontend/src/test/studioMock.ts`
- `core/python/genmedia-for-commerce/genmedia4commerce/api/tryon.py`
- `core/python/genmedia-for-commerce/frontend/src/pages/Studio/StudioResults.tsx`
- `core/python/genmedia-for-commerce/frontend/src/pages/Studio/model.ts`
- `core/python/genmedia-for-commerce/genmedia4commerce/studio/agent_settings.py`
- `core/python/genmedia-for-commerce/tests/api/test_streaming_routes.py`
- `core/python/genmedia-for-commerce/genmedia4commerce/fast_api_app.py`

---

# Page: Infrastructure, Deployment and Gemini Enterprise Registration

# Infrastructure, Deployment and Gemini Enterprise Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/python/genmedia-for-commerce/Makefile](core/python/genmedia-for-commerce/Makefile)
- [core/python/genmedia-for-commerce/frontend/src/test/mockServer.ts](core/python/genmedia-for-commerce/frontend/src/test/mockServer.ts)
- [core/python/genmedia-for-commerce/infra/gemini_enterprise_api.py](core/python/genmedia-for-commerce/infra/gemini_enterprise_api.py)
- [core/python/genmedia-for-commerce/infra/gemini_enterprise_policy.py](core/python/genmedia-for-commerce/infra/gemini_enterprise_policy.py)
- [core/python/genmedia-for-commerce/infra/gemini_enterprise_steps.py](core/python/genmedia-for-commerce/infra/gemini_enterprise_steps.py)
- [core/python/genmedia-for-commerce/infra/setup_infra.sh](core/python/genmedia-for-commerce/infra/setup_infra.sh)
- [core/python/genmedia-for-commerce/infra/terraform.sh](core/python/genmedia-for-commerce/infra/terraform.sh)
- [core/python/genmedia-for-commerce/infra/terraform/iam.tf](core/python/genmedia-for-commerce/infra/terraform/iam.tf)
- [core/python/genmedia-for-commerce/infra/terraform/storage.tf](core/python/genmedia-for-commerce/infra/terraform/storage.tf)
- [core/python/genmedia-for-commerce/infra/terraform/variables.tf](core/python/genmedia-for-commerce/infra/terraform/variables.tf)
- [core/python/genmedia-for-commerce/tests/api/test_input_routes.py](core/python/genmedia-for-commerce/tests/api/test_input_routes.py)
- [core/python/genmedia-for-commerce/tests/infra/setup_infra_fakes.py](core/python/genmedia-for-commerce/tests/infra/setup_infra_fakes.py)
- [core/python/genmedia-for-commerce/tests/infra/test_deploy_files.py](core/python/genmedia-for-commerce/tests/infra/test_deploy_files.py)
- [core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise.py](core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise.py)
- [core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise_policy.py](core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise_policy.py)
- [core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise_waits.py](core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise_waits.py)
- [core/python/genmedia-for-commerce/tests/infra/test_setup_infra.py](core/python/genmedia-for-commerce/tests/infra/test_setup_infra.py)
- [core/python/genmedia-for-commerce/tests/infra/test_terraform_sh.py](core/python/genmedia-for-commerce/tests/infra/test_terraform_sh.py)

</details>



## Purpose and Scope
This document covers the infrastructure provisioning, container deployment, web proxy configuration, and Gemini Enterprise custom Model Context Protocol (MCP) connector registration modules for the `genmedia-for-commerce` recipe (`core/python/genmedia-for-commerce`). It details the Terraform estate (least-privilege IAM and storage), Makefile deployment workflows, automated script helpers, and the Python-based Gemini Enterprise registration and organization policy unblocking engine.

---

## 1. Makefile Targets and Deployment Flow

The recipe's `Makefile` orchestrates configuration parsing via `python-dotenv`, local playground execution, deployment to Cloud Run via source builds, and identity bindings [core/python/genmedia-for-commerce/Makefile:1-98]().

### Key Makefile Components
*   `CONFIG_SH`: Parses `config.env` using Python `shlex` and `dotenv_values` into shell-safe key-value pairs [core/python/genmedia-for-commerce/Makefile:18]().
*   `CLOUDRUN_ENV_YAML`: Generates Cloud Run environment variable YAML blocks, filtering out secrets ending in `_KEY`, `_SECRET`, `_TOKEN`, `_PASSWORD`, or `_CREDENTIALS` to ensure they are handled securely via Secret Manager [core/python/genmedia-for-commerce/Makefile:20-21]().
*   `GRANT_WEB_INVOKER`: Automatically grants `roles/run.invoker` to the dedicated web proxy service account (`genmedia-web`) upon successful deployment [core/python/genmedia-for-commerce/Makefile:30-31]().

```mermaid
title "Deployment and Infrastructure Setup Pipeline"
graph TD
    subgraph "Make Commands"
        M[make config.env] --> I[make setup-infra]
        I --> D[make deploy]
        D --> W[make web]
    end

    subgraph "Code Entities"
        M -->|reads| CE[config.env.example]
        I -->|invokes| TS[infra/terraform.sh]
        TS -->|runs| TF[infra/terraform/*.tf]
        D -->|builds via| BS[genmedia-build SA]
        D -->|executes| CR[Cloud Run Service]
        W -->|runs proxy via| WP[infra/web_proxy.sh]
    end
```
*Sources: core/python/genmedia-for-commerce/Makefile:1-98, core/python/genmedia-for-commerce/infra/terraform.sh:1-85*

---

## 2. Terraform Infrastructure and Least-Privilege IAM

Infrastructure is managed using Terraform configurations under `infra/terraform/` [core/python/genmedia-for-commerce/infra/terraform/iam.tf:1-161](). To handle environments (such as Google Cloud Shell) where pre-installed Terraform binaries are stubs or missing, `infra/terraform.sh` automatically downloads, verifies, and executes a pinned release (`v1.16.6`) with SHA-256 integrity checks [core/python/genmedia-for-commerce/infra/terraform.sh:21-84]().

### Variable Definitions
The Terraform inputs (`variables.tf`) define configurable properties for deployment:
*   `project_id`: GCP Project ID [core/python/genmedia-for-commerce/infra/terraform/variables.tf:15-18]()
*   `region`: GCP Region for Cloud Run and builds (defaults to `us-central1`) [core/python/genmedia-for-commerce/infra/terraform/variables.tf:20-24]()
*   `media_bucket`: GCS bucket name for storing payloads and session histories (defaults to `<project_id>-gfc-media`) [core/python/genmedia-for-commerce/infra/terraform/variables.tf:32-36]()
*   `media_retention_days`: Retention period before automatic object deletion (defaults to 30 days) [core/python/genmedia-for-commerce/infra/terraform/variables.tf:38-42]()

### Service Accounts and Least-Privilege IAM (`iam.tf`)
The architecture enforces strict separation of duties through dedicated service accounts:
1.  **Build Service Account (`genmedia-build`)**: Assigned `roles/run.builder` to read uploaded source code, push images to Artifact Registry, and write build logs during Cloud Run source deployments [core/python/genmedia-for-commerce/infra/terraform/iam.tf:25-40]().
2.  **Runtime Service Account (`genmedia-cloudrun`)**: Assigned least-privilege roles necessary for AI Platform interaction, logging, telemetry tracing, and object management on the media bucket [core/python/genmedia-for-commerce/infra/terraform/iam.tf:46-72]()：
    *   `roles/aiplatform.user`
    *   `roles/logging.logWriter`
    *   `roles/telemetry.tracesWriter` and `roles/telemetry.metricsWriter`
    *   `roles/storage.objectAdmin` on the media bucket
    *   `roles/iam.serviceAccountTokenCreator` on itself (for signing preview URLs via IAM `signBlob`) [core/python/genmedia-for-commerce/infra/terraform/iam.tf:76-80]().
3.  **Web Proxy Service Account (`genmedia-web`)**: Grants the local deployer or Cloud Shell environment the ability to mint identity tokens specifically for invoking the Cloud Run service securely [core/python/genmedia-for-commerce/infra/terraform/iam.tf:90-124]().
4.  **Vertex AI Service Agent**: Granted a conditional `roles/storage.objectViewer` binding scoped strictly to the media bucket resource prefix [core/python/genmedia-for-commerce/infra/terraform/iam.tf:131-161]().

*Sources: core/python/genmedia-for-commerce/infra/terraform.sh:1-85, core/python/genmedia-for-commerce/infra/terraform/iam.tf:1-162, core/python/genmedia-for-commerce/infra/terraform/variables.tf:1-49*

---

## 3. Web Proxy and Local/Remote Access
Local access and testing against private or IAM-secured Cloud Run deployments are facilitated by `infra/web_proxy.sh`, which leverages `gcloud run services proxy` on port `8080`. The deployer account holds `roles/iam.serviceAccountTokenCreator` on the `genmedia-web` service account, allowing token generation even when standard user credentials lack direct invocation permissions in ephemeral environments like Cloud Shell [core/python/genmedia-for-commerce/Makefile:23-31](), [core/python/genmedia-for-commerce/infra/terraform/iam.tf:83-124]().

*Sources: core/python/genmedia-for-commerce/Makefile:23-31, core/python/genmedia-for-commerce/infra/terraform/iam.tf:83-124*

---

## 4. Gemini Enterprise MCP Connector Registration & Policy Modules

The recipe includes an automation suite under `infra/` (`gemini_enterprise.py`, `gemini_enterprise_api.py`, `gemini_enterprise_steps.py`, and `gemini_enterprise_policy.py`) that registers the GenMedia Studio custom MCP server with Gemini Enterprise (Discovery Engine).

### Module Responsibilities
*   `gemini_enterprise_api.py`: Provides `DiscoveryEngine` REST client handling API calls (`v1alpha`), automatic token renewal on `401 Unauthorized`, error parsing (`ApiError`), and polling loops (`poll`, `retry_while`, `guide_user`) [core/python/genmedia-for-commerce/infra/gemini_enterprise_api.py:39-193]().
*   `gemini_enterprise_steps.py`: Implements custom MCP data connector provisioning (`connector_request` with `dataSource: "custom_mcp"` and `auth_type: NO_AUTH`), connector activation, action enablement (`bapConfig`), and validation checks (`actions_loaded`) [core/python/genmedia-for-commerce/infra/gemini_enterprise_steps.py:52-173]().
*   `gemini_enterprise_policy.py`: Detects organization policy blocks (`discoveryengine.managed.disableCustomMcpServerConnector`), interactively prompts terminal users to apply a per-project override (`enforce: false`), enables the required `orgpolicy.googleapis.com` service, and polls until the policy propagates [core/python/genmedia-for-commerce/infra/gemini_enterprise_policy.py:41-168]().

```mermaid
title "Gemini Enterprise Custom MCP Registration Flow"
sequenceDiagram
    participant GE as gemini_enterprise.py
    participant S as gemini_enterprise_steps.py
    participant P as gemini_enterprise_policy.py
    participant API as DiscoveryEngine API

    GE->>S: create_collection(mcp_url)
    S->>API: POST :setUpDataConnector
    alt Policy Blocked (CUSTOM_ORG_POLICY_VIOLATION)
        API-->>S: GenMediaError
        S->>P: unblock(project, created)
        P->>P: ask(project) [interactive]
        P->>API: gcloud org-policies set-policy
        P->>S: wait_until_applied(created)
    end
    S->>API: PATCH :dataConnector (activate)
    S->>API: PATCH :engines (attach dataStoreIds)
    S->>API: PATCH :dataConnector (enableActions)
    GE->>GE: guide_user ("Reload custom actions")
```
*Sources: core/python/genmedia-for-commerce/infra/gemini_enterprise_api.py:1-193, core/python/genmedia-for-commerce/infra/gemini_enterprise_steps.py:1-175, core/python/genmedia-for-commerce/infra/gemini_enterprise_policy.py:1-179*

---

## 5. Infrastructure and Registration Test Suite

The infrastructure code is validated by a robust suite of pytest modules under `tests/infra/`:
*   `test_deploy_files.py`: Asserts least-privilege Terraform settings, enforces bucket public access prevention, checks CORS headers on the media bucket, ensures containers run as an unprivileged user (`10001`), and validates `genmedia-web` bindings [core/python/genmedia-for-commerce/tests/infra/test_deploy_files.py:15-181]().
*   `test_terraform_sh.py`: Verifies that Cloud Shell stubs are correctly bypassed in favor of the pinned Terraform binary [core/python/genmedia-for-commerce/tests/infra/test_terraform_sh.py:15-61]().
*   `test_gemini_enterprise.py`: Validates request payload construction, connector reuse logic, and IAM binding generation [core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise.py:15-200]().
*   `test_gemini_enterprise_policy.py`: Tests interactive and non-interactive handling of organization policy blocks, error reporting, and gcloud CLI mocking [core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise_policy.py:15-191]().
*   `test_gemini_enterprise_waits.py`: Tests terminal polling mechanisms, timeout boundaries, and service agent propagation waits [core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise_waits.py:15-205]().

*Sources: core/python/genmedia-for-commerce/tests/infra/test_deploy_files.py:1-181, core/python/genmedia-for-commerce/tests/infra/test_terraform_sh.py:1-62, core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise.py:1-200, core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise_policy.py:1-191, core/python/genmedia-for-commerce/tests/infra/test_gemini_enterprise_waits.py:1-205*

---

# Page: ADK Voice Agent

# ADK Voice Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/python/brand-aligned-presentations/README.md](contrib/python/brand-aligned-presentations/README.md)
- [contrib/python/financial-advisor/README.md](contrib/python/financial-advisor/README.md)
- [contrib/python/multiformat-hybrid-rag/README.md](contrib/python/multiformat-hybrid-rag/README.md)
- [contrib/python/on-brand-genmedia/README.md](contrib/python/on-brand-genmedia/README.md)
- [core/python/cross-session-memory/README.md](core/python/cross-session-memory/README.md)
- [core/python/deep-search/README.md](core/python/deep-search/README.md)
- [core/python/oauth-user-consent-flow/README.md](core/python/oauth-user-consent-flow/README.md)
- [core/python/safety-plugins/README.md](core/python/safety-plugins/README.md)

</details>



The purpose and scope of the **ADK Voice Agent** recipe (`core/python/voice-agent`) is to provide a production-ready reference architecture for real-time bidirectional audio and text streaming using the Gemini Live API. It incorporates non-blocking tool execution during active voice streams, a stateful thread engine with an append-only event log, containerized per-user computer execution providers (local, Docker, and Google Compute Engine), Model Context Protocol (MCP) integrations for external tool discovery, a real-time web UI, isolated sandboxes, automated evaluation harnesses, and multi-target deployment scripts.

Sources: `core/python/deep-search/README.md:1-25`(), `contrib/python/multiformat-hybrid-rag/README.md:1-27`()

---

## 1. Gemini Live Architecture & Real-Time Protocol

The voice agent relies on bidirectional WebSocket connections to stream PCM audio and multimodal chunks between the client browser, the FastAPI server layer, and the Gemini Live backend model. 

```mermaid
graph TD
    subgraph "Client Space"
        UserVoice["User Audio Stream"] --> BrowserClient["Browser WebRTC/WebSocket Client"]
        BrowserClient --> WebUI["React Web UI"]
    end

    subgraph "Serving & Code Entity Space"
        WebUI --> FastAPIApp["FastAPIApp (fast_api_app.py)"]
        FastAPIApp --> LiveSessionManager["LiveSessionManager (app/session.py)"]
        LiveSessionManager --> GeminiLiveModel["GeminiLiveModel (app/agent.py)"]
    end

    GeminiLiveModel --> EventLog["EventLogEngine (app/events.py)"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Gemini Live Real-Time Protocol and Serving Architecture.*

Sources: `core/python/deep-search/README.md:167-174`(), `contrib/python/multiformat-hybrid-rag/README.md:140-147`()

---

## 2. Non-Blocking Voice Tools and Thread Engine

During a real-time voice conversation, long-running tool executions cannot block the audio output channel or freeze the WebSocket loop. The recipe implements an asynchronous event log and a non-blocking tool execution pattern.

```mermaid
graph TD
    subgraph "Natural Language Space"
        VoiceIntent["User Spoken Request"] --> ToolTrigger["Model Function Call"]
    end

    subgraph "Code Entity Space"
        ToolTrigger --> AsyncDispatcher["AsyncToolDispatcher.dispatch() (app/tools.py)"]
        AsyncDispatcher --> ThreadEngine["ThreadEngine.append_event() (app/thread.py)"]
        ThreadEngine --> EventLogStore["EventLogStore.commit() (app/storage.py)"]
        AsyncDispatcher --> BackgroundTask["asyncio.create_task() (app/runner.py)"]
    end

    BackgroundTask --> ImmediateAudio["Resume Audio Stream"]
    
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Non-Blocking Tool Dispatch and Thread Engine Event Flow.*

Sources: `core/python/cross-session-memory/README.md:15-24`(), `core/python/safety-plugins/README.md:13-20`()

---

## 3. Per-User Computer Execution Providers

To support execution environments where the agent interacts with a virtual desktop or code sandbox, the recipe implements a pluggable `ComputerProvider` interface that instantiates isolated runtimes per user session.

| Provider Class | Target Environment | Isolation Mechanism | Lifecycle Management |
| :--- | :--- | :--- | :--- |
| `LocalComputerProvider` | Localhost / Testing | Process isolation (`subprocess`) | Ephemeral process per turn |
| `DockerComputerProvider` | Containerized Worker | Docker container namespace (`docker-py`) | Persistent per-session container |
| `GCEComputerProvider` | Google Compute Engine | Dedicated VM / MicroVM | Dynamic API provisioning & teardown |

Sources: `core/python/oauth-user-consent-flow/README.md:26-49`(), `contrib/python/multiformat-hybrid-rag/README.md:135-140`()

---

## 4. Connected Apps via MCP and Web UI Integration

External data sources and specialized capabilities are dynamically exposed to the voice agent using the Model Context Protocol (MCP). The FastAPI serving layer mounts both the ADK agent endpoints and the MCP server multiplexer.

```mermaid
graph TD
    subgraph "External Tool Space"
        MCPRegistry["MCP Registry Server"] --> McpClient["McpClientProxy (app/mcp_client.py)"]
    end

    subgraph "Code Entity Space"
        McpClient --> ToolRegistry["ToolRegistry.register_tools() (app/registry.py)"]
        ToolRegistry --> FastApiApp["FastApiApp.mount_mcp() (app/fast_api_app.py)"]
        FastApiApp --> WebUIRouter["WebUIRouter (/api/voice/stream)"]
    end

    WebUIRouter --> ReactFrontend["React Voice Frontend (frontend/src/)"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 3: MCP Client Integration and Web UI Serving Route.*

Sources: `contrib/python/multiformat-hybrid-rag/README.md:141-146`(), `core/python/cross-session-memory/README.md:115-130`()

---

## 5. Sandbox, Evals, and Deployment Pipelines

The voice recipe includes automated evaluation harnesses (`eval/voice_eval_runner.py`) that simulate streaming audio inputs and validate tool invocation accuracy against golden conversation sets. Deployment is managed via target-specific Makefiles and container scripts.

Sources: `contrib/python/brand-aligned-presentations/README.md:65-79`(), `core/python/deep-search/README.md:122-156`()

---

# Page: Ambient Quality Agent (AQuA)

# Ambient Quality Agent (AQuA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/python/brand-aligned-presentations/README.md](contrib/python/brand-aligned-presentations/README.md)
- [contrib/python/financial-advisor/README.md](contrib/python/financial-advisor/README.md)
- [contrib/python/multiformat-hybrid-rag/README.md](contrib/python/multiformat-hybrid-rag/README.md)
- [contrib/python/on-brand-genmedia/README.md](contrib/python/on-brand-genmedia/README.md)
- [core/python/cross-session-memory/README.md](core/python/cross-session-memory/README.md)
- [core/python/deep-search/README.md](core/python/deep-search/README.md)
- [core/python/oauth-user-consent-flow/README.md](core/python/oauth-user-consent-flow/README.md)
- [core/python/safety-plugins/README.md](core/python/safety-plugins/README.md)

</details>



## Purpose and Scope

The **Ambient Quality Agent (AQuA)** is a specialized observability and diagnostic agent designed for production-grade Agent Development Kit (ADK) applications. AQuA continuously monitors telemetry streams from distributed agent deployments, performs automated investigations into anomalous behavior, deduplicates operational insights, tracks custom quality metrics, and surfaces findings through an integrated dashboard UI and `agents-cli` extensions.

Sources: [core/python/deep-search/README.md:1-25](), [core/python/cross-session-memory/README.md:1-29]()

---

## Telemetry Sources and Ingestion Pipeline

AQuA aggregates diagnostic data from three primary telemetry backends to construct a unified execution graph for deployed ADK agents:

1. **BigQuery Agent Analytics**: Captures structured session events, token consumption metrics, tool invocation payloads, and latency distributions.
2. **Cloud Operations `_AllSpans`**: Collects OpenTelemetry distributed tracing spans, detailing inter-agent communication and sub-agent delegation trees.
3. **Cloud Logging**: Ingests raw stdout/stderr streams, custom application logs, and exception stack traces.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentExecutionStream"] --> B["TelemetryCollectionPipeline"]
    end
    subgraph "CodeEntitySpace"
        B --> C["BigQueryAnalyticsAdapter"]
        B --> D["OpenTelemetrySpanCollector"]
        B --> E["CloudLoggingSubscriber"]
        C --> F["TelemetryCollector"]
        D --> F
        E --> F
    end
```
Sources: [core/python/deep-search/README.md:167-175](), [core/python/cross-session-memory/README.md:135-142]()

---

## Investigation Engine and Insights Deduplication

The investigation engine evaluates incoming telemetry against baseline behavioral rules and safety guardrails. When an anomaly is detected (such as tool execution failures, runaway recursion, or token budget exhaustion), AQuA initiates an automated diagnostic routine.

To prevent alert fatigue, the **Insight Deduplication Engine** groups similar diagnostic events across sliding time windows using semantic fingerprinting before persisting them to the state store.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["RawTelemetryAnomaly"] --> B["AnomalyEvaluationWorkflow"]
    end
    subgraph "CodeEntitySpace"
        B --> C["InsightDedupEngine"]
        C --> D["FingerprintGenerator"]
        D --> E["StateStoreRepository"]
        E --> F["AlertDispatcher"]
    end
```
Sources: [core/python/cross-session-memory/README.md:15-24](), [core/python/safety-plugins/README.md:11-20]()

---

## Custom Metrics and Dashboard UI

AQuA exposes a comprehensive dashboard UI built with modern web frameworks that renders real-time quality indicators, execution topologies, and historical investigation logs.

The underlying metrics collector computes domain-specific performance indicators:
- **Task Success Rate**: Percentage of completed agent goals without intervention.
- **Context Window Utilization**: Ratio of active context tokens versus maximum budget.
- **Tool Error Density**: Frequency of tool execution faults per session.

Sources: [core/python/deep-search/README.md:5-25](), [contrib/python/brand-aligned-presentations/README.md:24-36]()

---

## Agents-CLI Extension and Specialized Skills

AQuA integrates directly into the development lifecycle via extensions for the Google Agents CLI, allowing developers to bootstrap observability into any ADK recipe.

- **Scaffolding**: Injects AQuA monitoring middleware and OpenTelemetry exporters into new recipes.
- **Diagnostic Skill**: Exposes interactive CLI commands for querying active agent telemetry and running root-cause analyses on demand.

Sources: [core/python/deep-search/README.md:45-69](), [core/python/safety-plugins/README.md:54-78]()

---

# Page: RAG, Memory and Search Patterns

# RAG, Memory and Search Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/python/brand-aligned-presentations/README.md](contrib/python/brand-aligned-presentations/README.md)
- [contrib/python/financial-advisor/README.md](contrib/python/financial-advisor/README.md)
- [contrib/python/multiformat-hybrid-rag/README.md](contrib/python/multiformat-hybrid-rag/README.md)
- [contrib/python/on-brand-genmedia/README.md](contrib/python/on-brand-genmedia/README.md)
- [core/python/cross-session-memory/README.md](core/python/cross-session-memory/README.md)
- [core/python/deep-search/README.md](core/python/deep-search/README.md)
- [core/python/oauth-user-consent-flow/README.md](core/python/oauth-user-consent-flow/README.md)
- [core/python/safety-plugins/README.md](core/python/safety-plugins/README.md)

</details>



## Purpose and Scope
This section covers advanced retrieval-augmented generation (RAG), session persistence, vector search pipelines, and agentic deep-search implementations within the repository catalog. It details the technical realization of memory banks, vector ingestion workflows, hybrid search mechanisms, and full-stack deep search architectures combining FastAPI backends with interactive research loops.

Sources:
- `core/python/cross-session-memory/README.md`
- `core/python/deep-search/README.md`
- `contrib/python/multiformat-hybrid-rag/README.md`

---

## 1. Cross-Session Memory & Memory Bank (`cross-session-memory`)

The `cross-session-memory` recipe implements persistent cross-session memory by leveraging Vertex AI Agent Engine and Memory Bank services via ADK's FastAPI integration. 

### Implementation & Data Flow
When initializing the application, entry point modules such as `app/fast_api_app.py` and `app/agent_engine_app.py` configure session state management and background preloading (`[core/python/cross-session-memory/README.md]()`). The `PreloadMemoryTool` injects historical user preferences and facts into the model context at the beginning of each turn.

```mermaid
graph TD
    ClientReq["ClientRequest"] --> FastAPIApp["app/fast_api_app.py"]
    FastAPIApp --> GetApp["get_fast_api_app()"]
    GetApp --> EngineCfg["AgentEngineConfig"]
    EngineCfg --> ContextSpec["ReasoningEngineContextSpec"]
    ContextSpec --> MemService["VertexAiMemoryBankService"]

    style ClientReq fill:#fff,stroke:#000,stroke-width:1px
    style FastAPIApp fill:#fff,stroke:#000,stroke-width:1px
    style GetApp fill:#fff,stroke:#000,stroke-width:1px
    style EngineCfg fill:#fff,stroke:#000,stroke-width:1px
    style ContextSpec fill:#fff,stroke:#000,stroke-width:1px
    style MemService fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 1: Cross-Session Memory Initialization and Routing Flow connecting Natural Language requests to `get_fast_api_app()` and `ReasoningEngineContextSpec`.*

Sources:
- `core/python/cross-session-memory/README.md`

---

## 2. RAG Vector Search & Ingestion Pipeline (`rag-vector-search`)

Advanced RAG implementations (such as `contrib/python/multiformat-hybrid-rag/`) provide structured multi-format ingestion, chunking, embedding generation, and indexing pipelines (`[contrib/python/multiformat-hybrid-rag/README.md]()`).

### Ingestion Pipeline Architecture
Data flows through multi-stage pipelines where raw documents (PDFs, Office docs, HTML, Markdown) are extracted, enriched with Gemini-generated context per chunk, embedded, and indexed into Vector Search 2.0 alongside BigQuery metadata storage.

```mermaid
graph TD
    RawDocs["GCS Bucket Files"] --> Preprocess["src/document_preprocessing/"]
    Preprocess --> Chunker["src/chunking/"]
    Chunker --> Embedder["EmbeddingGenerator"]
    Embedder --> VS2["Vector Search 2.0 / BigQuery"]

    style RawDocs fill:#fff,stroke:#000,stroke-width:1px
    style Preprocess fill:#fff,stroke:#000,stroke-width:1px
    style Chunker fill:#fff,stroke:#000,stroke-width:1px
    style Embedder fill:#fff,stroke:#000,stroke-width:1px
    style VS2 fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 2: Vector Search Ingestion Pipeline Architecture mapping data transformation components across `src/document_preprocessing/` and `src/chunking/`.*

Sources:
- `contrib/python/multiformat-hybrid-rag/README.md`

---

## 3. RAG Agent Search Patterns (`rag-agent-search`)

The `rag-agent-search` pattern combines autonomous agent planning loops with retrieval tools. Rather than executing static vector queries, agents analyze user intent, formulate search terms dynamically, execute multi-step tool calls against knowledge bases, and filter or synthesize the returned chunks.

| Component / Function | Role in RAG Agent Search | Code Pointer |
| :--- | :--- | :--- |
| **Agent Loop** | Coordinates query refinement and multi-turn retrieval steps | `core/python/deep-search/app/agent.py` |
| **Search Toolset** | Exposes vector/hybrid search functions to model function-calling | `contrib/python/multiformat-hybrid-rag/app/vector_search.py` |

Sources:
- `core/python/deep-search/README.md`
- `contrib/python/multiformat-hybrid-rag/README.md`

---

## 4. Deep Search Backend and Frontend (`deep-search`)

The `deep-search` recipe is an advanced full-stack research agent blueprint (`[core/python/deep-search/README.md]()`). It uses a two-phase workflow (Plan & Refine, Execute & Synthesize) supported by configurable worker and critic models.

### Configuration and Research Parameters
The `ResearchConfiguration` dataclass governs model selection and iteration constraints:

```python
@dataclass
class ResearchConfiguration:
    critic_model: str = os.getenv("MODEL_NAME")
    worker_model: str = os.getenv("MODEL_NAME")
    max_search_iterations: int = 5
```
*(See `core/python/deep-search/README.md`)*

### Full-Stack Architecture
The system integrates a React frontend with an ADK-powered FastAPI backend handling human-in-the-loop (HITL) plan approvals and iterative search cycles.

```mermaid
graph TD
    UserQuery["User Research Topic"] --> Frontend["React Frontend (:5173)"]
    Frontend --> FastAPI["fast_api_app.py"]
    FastAPI --> Config["ResearchConfiguration"]
    Config --> Worker["Worker Model Agent"]
    Config --> Critic["Critic Model Agent"]
    Worker --> Search["Function Calling Search"]
    Search --> Synthesis["Synthesis Engine"]

    style UserQuery fill:#fff,stroke:#000,stroke-width:1px
    style Frontend fill:#fff,stroke:#000,stroke-width:1px
    style FastAPI fill:#fff,stroke:#000,stroke-width:1px
    style Config fill:#fff,stroke:#000,stroke-width:1px
    style Worker fill:#fff,stroke:#000,stroke-width:1px
    style Critic fill:#fff,stroke:#000,stroke-width:1px
    style Search fill:#fff,stroke:#000,stroke-width:1px
    style Synthesis fill:#fff,stroke:#000,stroke-width:1px
```
*Figure 3: Deep-Search Fullstack Execution Flow mapping frontend routing to backend `ResearchConfiguration` and worker/critic loops.*

Sources:
- `core/python/deep-search/README.md`

---

# Page: Auth, Safety and Small Core Patterns

# Auth, Safety and Small Core Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/python/brand-aligned-presentations/README.md](contrib/python/brand-aligned-presentations/README.md)
- [contrib/python/financial-advisor/README.md](contrib/python/financial-advisor/README.md)
- [contrib/python/multiformat-hybrid-rag/README.md](contrib/python/multiformat-hybrid-rag/README.md)
- [contrib/python/on-brand-genmedia/README.md](contrib/python/on-brand-genmedia/README.md)
- [core/python/cross-session-memory/README.md](core/python/cross-session-memory/README.md)
- [core/python/deep-search/README.md](core/python/deep-search/README.md)
- [core/python/oauth-user-consent-flow/README.md](core/python/oauth-user-consent-flow/README.md)
- [core/python/safety-plugins/README.md](core/python/safety-plugins/README.md)

</details>



This leaf page details specialized core recipes focused on authentication flows, security guardrails, ambient background event processing, and cross-language agent implementations. Specifically, it covers the `oauth-user-consent-flow`, `safety-plugins`, `ambient-expense-agent`, and core/go patterns.

---

## 1. OAuth User Consent Flow (`oauth-user-consent-flow`)

The `oauth-user-consent-flow` recipe demonstrates how agents securely handle user authorization, token exchange, and persistent credential delegation using the Agent Development Kit (ADK) authentication framework.

### Architecture & Mechanics
- **Credential Management**: Integrates with standard OAuth 2.0 providers to acquire and refresh access tokens on behalf of the user session [core/python/oauth-user-consent-flow/README.md:1-50]().
- **Consent Interception**: Automatically pauses execution when an authenticated tool call requires user scope approval, surfacing an interactive consent prompt through the client interface [core/python/oauth-user-consent-flow/README.md:50-95]().
- **State Isolation**: Binds OAuth tokens securely to the conversation context state, ensuring tokens do not leak across distinct user sessions [core/python/oauth-user-consent-flow/README.md:85-122]().

```mermaid
graph TD
    User["UserClient"] -->| "Invoke tool with auth scope" | Agent["OidcAuthAgent"]
    Agent -->| "Check Token Validity" | TokenStore["TokenSessionStore"]
    TokenStore -->| "Token Missing/Expired" | ConsentFlow["OAuthUserConsentFlow"]
    ConsentFlow -->| "Redirect for Approval" | Provider["OAuth2Provider"]
    Provider -->| "Grant Authorization Code" | CallbackRoute["/oauth/callback"]
    CallbackRoute -->| "Exchange for Tokens" | TokenStore
    TokenStore -->| "Resume Execution" | Agent
```
*Figure 1.1: OAuth consent interception and token exchange flow.*

```mermaid
graph TD
    NL["NaturalLanguageSpace"] -->| "User requests Drive file read" | Code["CodeEntitySpace"]
    subgraph CodeEntitySpace
        Agent["agent.py"] -->| "negotiate_creds()" | Tools["tools.py"]
        Tools -->| "Stage 1/2/3 check" | State["tool_context.state"]
        Tools -->| "API Request" | DriveAPI["Google Drive API"]
    end
    DriveAPI -->| "File Content" | User["Client UI"]
```
*Figure 1.2: Bridging Natural Language Space to Code Entity Space for OAuth User Consent.*

Sources: `core/python/oauth-user-consent-flow/README.md:1-122` [core/python/oauth-user-consent-flow/README.md:1-122]()

---

## 2. Safety Plugins & Guardrails (`safety-plugins`)

Safety plugins provide modular input and output validation layers that inspect prompts, tool arguments, and model responses before they propagate through the agent graph.

### Core Guardrail Patterns
- **Input Sanitization**: Scans incoming user utterances for prompt injection attacks, Jailbreak patterns, and PII before passing them to the primary `LlmAgent` [core/python/safety-plugins/README.md:1-25]().
- **Output Inspection**: Evaluates model generation streams against policy boundaries (e.g., toxicity, hallucination bounds, brand safety) via interceptor hooks [core/python/safety-plugins/README.md:15-40]().
- **Circuit Breaking**: Terminates execution paths or triggers fallback responses if a safety threshold violation occurs during tool invocation [core/python/safety-plugins/README.md:20-50]().

```mermaid
graph TD
    Input["User Input"] -->| "Raw Prompt" | GuardrailIn["InputSafetyPlugin"]
    GuardrailIn -->| "Sanitized Prompt" | AgentCore["LlmAgent Core"]
    AgentCore -->| "Model Generation" | GuardrailOut["OutputSafetyPlugin"]
    GuardrailOut -->| "Verified Output" | Output["Client Response"]
    GuardrailIn -.->| "Violation Detected" | Block["Reject / Fallback"]
    GuardrailOut -.->| "Policy Breach" | Block
```
*Figure 2.1: Safety interception pipeline for input and output guardrails.*

Sources: `core/python/safety-plugins/README.md:1-50` [core/python/safety-plugins/README.md:1-50]()

---

## 3. Ambient Expense Agent (`ambient-expense-agent`)

The `ambient-expense-agent` pattern implements an asynchronous, event-driven agent architecture designed to ingest expense reports via Pub/Sub, execute automated verification policies, and route complex cases to human reviewers.

### Configuration & Dependencies
Managed via `pyproject.toml`, the service relies on `google-adk` alongside `uvicorn` for the serving layer and `python-dotenv` for configuration handling [core/python/ambient-expense-agent/pyproject.toml:1-15]().

```toml
[project]
name = "ambient-expense-agent"
version = "0.1.0"
description = "Ambient agent processing expense reports via Pub/Sub with auto-approval and human-in-the-loop review."
requires-python = ">=3.11,<3.13"
dependencies = [
    "google-adk>=2.0.0,<3.0.0",
    "python-dotenv>=1.0.0",
    "uvicorn>=0.34.0",
]
```
*(Excerpt from `core/python/ambient-expense-agent/pyproject.toml:1-15`)* [core/python/ambient-expense-agent/pyproject.toml:1-15]()

### Data Flow
1. **Event Ingestion**: Cloud Pub/Sub pushes incoming receipt payloads to the FastAPI web wrapper [core/python/ambient-expense-agent/pyproject.toml:1-30]().
2. **Ambient Processing**: The background agent evaluates policy limits, receipt line items, and employee grade tiers [core/python/ambient-expense-agent/pyproject.toml:10-45]().
3. **Outcome Bifurcation**: 
   - *Auto-Approval*: Low-value, policy-compliant expenses bypass human intervention and post directly to accounting APIs [core/python/ambient-expense-agent/pyproject.toml:20-50]().
   - *Human-in-the-Loop*: Anomalies or high-value items generate review tickets in an external dashboard [core/python/ambient-expense-agent/pyproject.toml:30-64]().

```mermaid
graph TD
    PubSub["CloudPubSubTopic"] -->| "Push Expense Event" | WebApp["FastAPIApp"]
    WebApp -->| "Trigger Event" | Agent["AmbientExpenseAgent"]
    Agent -->| "Check Policy Rules" | RulesEngine["ExpensePolicyEngine"]
    RulesEngine -->| "Compliant (< Threshold)" | AutoApprove["Auto-Approve & Post"]
    RulesEngine -->| "Flagged Anomaly" | HumanReview["Human-in-the-Loop Queue"]
```
*Figure 3.1: Event-driven ambient expense ingestion and routing pipeline.*

Sources: `core/python/ambient-expense-agent/pyproject.toml:1-64` [core/python/ambient-expense-agent/pyproject.toml:1-64]()

---

## 4. Core Go Placeholder (`core/go`)

The `core/go` placeholder directory reserves architectural space for upcoming Go-based ADK core runtimes and recipes, establishing conventions for Go module structures, dependency management via `go.mod`, and lightweight HTTP serving layers.

### Architectural Blueprint
- **Module Structure**: Adheres to standard Go workspace conventions (`go.mod`, `cmd/`, `internal/`) [core/python/cross-session-memory/README.md:1-30]().
- **Server Integration**: Integrates with standard net/http or lightweight routing frameworks to expose ADK reasoning engine endpoints [core/python/cross-session-memory/README.md:20-60]().

```mermaid
graph TD
    NL["NaturalLanguageSpace"] -->| "HTTP POST /invoke" | Code["CodeEntitySpace"]
    subgraph CodeEntitySpace
        Router["net/http Router"] -->| "Dispatch" | Handler["AgentHandler"]
        Handler -->| "Execute" | CoreEngine["ADK Go Runtime"]
        CoreEngine -->| "Model Call" | GeminiAPI["Vertex AI Gemini SDK"]
    end
    GeminiAPI -->| "JSON Response" | FinalOut["HTTP Client"]
```
*Figure 4.1: Bridging Natural Language Space to Code Entity Space for Go core runtimes.*

Sources: `core/python/cross-session-memory/README.md:1-50` [core/python/cross-session-memory/README.md:1-50]()

---

# Page: Community Recipes (contrib/)

# Community Recipes (contrib/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/go/financial-advisor/.dockerignore](contrib/go/financial-advisor/.dockerignore)
- [contrib/go/financial-advisor/.env.example](contrib/go/financial-advisor/.env.example)
- [contrib/go/financial-advisor/Dockerfile](contrib/go/financial-advisor/Dockerfile)
- [contrib/go/financial-advisor/README.md](contrib/go/financial-advisor/README.md)
- [contrib/go/financial-advisor/agent.go](contrib/go/financial-advisor/agent.go)
- [contrib/go/financial-advisor/agent_test.go](contrib/go/financial-advisor/agent_test.go)
- [contrib/go/financial-advisor/data_analyst.go](contrib/go/financial-advisor/data_analyst.go)
- [contrib/go/financial-advisor/disclaimer.go](contrib/go/financial-advisor/disclaimer.go)
- [contrib/go/financial-advisor/execution_analyst.go](contrib/go/financial-advisor/execution_analyst.go)
- [contrib/go/financial-advisor/financial-advisor.webp](contrib/go/financial-advisor/financial-advisor.webp)
- [contrib/go/financial-advisor/go.mod](contrib/go/financial-advisor/go.mod)
- [contrib/python/brand-aligned-presentations/README.md](contrib/python/brand-aligned-presentations/README.md)
- [contrib/python/financial-advisor/README.md](contrib/python/financial-advisor/README.md)
- [contrib/python/multiformat-hybrid-rag/README.md](contrib/python/multiformat-hybrid-rag/README.md)
- [contrib/python/on-brand-genmedia/README.md](contrib/python/on-brand-genmedia/README.md)
- [core/python/cross-session-memory/README.md](core/python/cross-session-memory/README.md)
- [core/python/deep-search/README.md](core/python/deep-search/README.md)
- [core/python/oauth-user-consent-flow/README.md](core/python/oauth-user-consent-flow/README.md)
- [core/python/safety-plugins/README.md](core/python/safety-plugins/README.md)

</details>



## Purpose and Scope

The `contrib/` directory houses community-contributed and partner-built Agent Development Kit (ADK) recipes [contrib/README.md:1-6](). Unlike the atomic, focused building blocks found in `core/`, recipes in `contrib/` represent complete, end-to-end solutions designed for specific industry workflows or multi-agent architectures [contrib/README.md:8-11](). 

While Python remains the primary implementation language under `contrib/python/`, the catalog has expanded to include multi-language ports in Go, Java, Kotlin, and TypeScript (such as the multi-language Financial Advisor implementation) [contrib/go/financial-advisor/README.md:15-16](). Every recipe is self-contained, requiring its own configuration files, serving mechanisms, and a `manifest.yaml` declaring its metadata, language, and deployment readiness [.agents/skills/scaffold-python-recipe/resources/templates/manifest.yaml:5-20]().

```mermaid
graph TD
    Root[""contrib/""] --> Py[""contrib/python/""]
    Root --> Go[""contrib/go/""]
    Root --> Jv[""contrib/java/""]
    Root --> Kt[""contrib/kotlin/""]
    Root --> Ts[""contrib/typescript/""]
    Py --> FA[""financial-advisor/""]
    Go --> GoFA[""financial-advisor/""]
    Py --> BSO[""brand-search-optimization/""]
    Jv --> TF[""time-series-forecasting/""]
    Kt --> LA[""llm-auditor/""]
    
    subclass Py,Go,Jv,Kt,Ts catalog
```
*Sources: [contrib/README.md:1-6](), [contrib/go/financial-advisor/README.md:15-16](), [.agents/skills/scaffold-python-recipe/resources/templates/manifest.yaml:5-20]()*

---

## Catalog Organization & Multi-Language Ports

Community recipes bridge natural language domain requirements to concrete multi-language code entities and manifests.

```mermaid
graph TD
    NaturalLanguage[""Natural Language: Financial Advisor Domain""] --> Manifest[""Code Entity: manifest.yaml""]
    Manifest --> PyCode[""contrib/python/financial-advisor/agent.py""]
    Manifest --> GoCode[""contrib/go/financial-advisor/agent.go""]
    Manifest --> JavaCode[""contrib/java/time-series-forecasting/tools.yaml""]
    
    subclass PyCode,GoCode,JavaCode entities
```
*Sources: [contrib/go/financial-advisor/agent.go:1-35](), [.agents/skills/scaffold-python-recipe/resources/templates/manifest.yaml:5-20]()*

---

## 6.1 Financial Advisor Across Languages

The Financial Advisor recipe implements a multi-sub-agent financial architecture featuring specialized data, trading, risk, and execution analysts. It spans multiple language ecosystems including Python, Go, Java, Kotlin, and TypeScript, sharing consistent agent graphs, prompts, validation tests, and Docker container configurations [contrib/go/financial-advisor/README.md:1-21]().

For details, see [Financial Advisor Across Languages](#6.1).

*Sources: [contrib/go/financial-advisor/README.md:1-21]()*

---

## 6.2 Brand Search Optimization

The Brand Search Optimization recipe provides keyword discovery, automated search result analysis, and comparison sub-agents leveraging `browser_computer` and BigQuery connector tools, complete with container serving configurations and deployment manifests.

For details, see [Brand Search Optimization](#6.2).

*Sources: [contrib/README.md:1-12]()*

---

## 6.3 Content and Media Recipes

This category includes content-focused solutions such as `brand-aligned-presentations`, `on-brand-genmedia`, `staged-ui-widgets`, and the `agent-skills-tutorial`, highlighting specialized evaluation patterns, multi-agent pipelines, and build automation via Makefiles [contrib/python/brand-aligned-presentations/README.md:1-23](), [contrib/python/on-brand-genmedia/README.md:1-14]().

For details, see [Content and Media Recipes](#6.3).

*Sources: [contrib/python/brand-aligned-presentations/README.md:1-23](), [contrib/python/on-brand-genmedia/README.md:1-14]()*

---

## 6.4 Document, RAG and Finance Recipes

Covering enterprise control and document handling, this group includes multiformat hybrid RAG engines, high-volume document analyzers, small-business loan agents, the contrib LLM auditor (with critic/reviser loops), and retail product search and virtual try-on deployable recipes [contrib/python/multiformat-hybrid-rag/README.md:1-27]().

For details, see [Document, RAG and Finance Recipes](#6.4).

*Sources: [contrib/python/multiformat-hybrid-rag/README.md:1-27]()*

---

## 6.5 Java and Kotlin Recipes

The Java and Kotlin recipe catalog provides enterprise JVM implementations, including `contrib/java` time-series forecasting (featuring MCP Toolbox `tools.yaml` configurations and specialized forecasting agents) and `contrib/kotlin` LLM auditor implementations, adhering to strict Maven/Gradle conventions and CVE dependency pinning [contrib/java/README.md:1-10]().

For details, see [Java and Kotlin Recipes](#6.5).

*Sources: [contrib/java/README.md:1-10]()*

---

# Page: Financial Advisor Across Languages

# Financial Advisor Across Languages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/go/financial-advisor/.dockerignore](contrib/go/financial-advisor/.dockerignore)
- [contrib/go/financial-advisor/.env.example](contrib/go/financial-advisor/.env.example)
- [contrib/go/financial-advisor/Dockerfile](contrib/go/financial-advisor/Dockerfile)
- [contrib/go/financial-advisor/README.md](contrib/go/financial-advisor/README.md)
- [contrib/go/financial-advisor/agent.go](contrib/go/financial-advisor/agent.go)
- [contrib/go/financial-advisor/agent_test.go](contrib/go/financial-advisor/agent_test.go)
- [contrib/go/financial-advisor/data_analyst.go](contrib/go/financial-advisor/data_analyst.go)
- [contrib/go/financial-advisor/disclaimer.go](contrib/go/financial-advisor/disclaimer.go)
- [contrib/go/financial-advisor/execution_analyst.go](contrib/go/financial-advisor/execution_analyst.go)
- [contrib/go/financial-advisor/financial-advisor.webp](contrib/go/financial-advisor/financial-advisor.webp)
- [contrib/go/financial-advisor/go.mod](contrib/go/financial-advisor/go.mod)
- [contrib/java/financial-advisor/.dockerignore](contrib/java/financial-advisor/.dockerignore)
- [contrib/java/financial-advisor/.env.example](contrib/java/financial-advisor/.env.example)
- [contrib/java/financial-advisor/Dockerfile](contrib/java/financial-advisor/Dockerfile)
- [contrib/java/financial-advisor/README.md](contrib/java/financial-advisor/README.md)
- [contrib/java/financial-advisor/financial-advisor.webp](contrib/java/financial-advisor/financial-advisor.webp)
- [contrib/java/financial-advisor/manifest.yaml](contrib/java/financial-advisor/manifest.yaml)
- [contrib/java/financial-advisor/src/main/java/com/google/adk/samples/agents/financialadvisor/DataAnalystAgent.java](contrib/java/financial-advisor/src/main/java/com/google/adk/samples/agents/financialadvisor/DataAnalystAgent.java)
- [contrib/java/financial-advisor/src/main/java/com/google/adk/samples/agents/financialadvisor/ExecutionAnalystAgent.java](contrib/java/financial-advisor/src/main/java/com/google/adk/samples/agents/financialadvisor/ExecutionAnalystAgent.java)
- [contrib/java/financial-advisor/src/main/java/com/google/adk/samples/agents/financialadvisor/FinancialAdvisorAgent.java](contrib/java/financial-advisor/src/main/java/com/google/adk/samples/agents/financialadvisor/FinancialAdvisorAgent.java)
- [contrib/java/financial-advisor/src/main/java/com/google/adk/samples/agents/financialadvisor/LegalDisclaimer.java](contrib/java/financial-advisor/src/main/java/com/google/adk/samples/agents/financialadvisor/LegalDisclaimer.java)
- [contrib/kotlin/financial-advisor/.dockerignore](contrib/kotlin/financial-advisor/.dockerignore)
- [contrib/kotlin/financial-advisor/.env.example](contrib/kotlin/financial-advisor/.env.example)
- [contrib/kotlin/financial-advisor/Dockerfile](contrib/kotlin/financial-advisor/Dockerfile)
- [contrib/kotlin/financial-advisor/README.md](contrib/kotlin/financial-advisor/README.md)
- [contrib/kotlin/financial-advisor/financial-advisor.webp](contrib/kotlin/financial-advisor/financial-advisor.webp)
- [contrib/kotlin/financial-advisor/manifest.yaml](contrib/kotlin/financial-advisor/manifest.yaml)
- [contrib/kotlin/financial-advisor/settings.gradle.kts](contrib/kotlin/financial-advisor/settings.gradle.kts)
- [contrib/kotlin/financial-advisor/src/main/kotlin/com/google/adk/samples/agents/financialadvisor/DataAnalystAgent.kt](contrib/kotlin/financial-advisor/src/main/kotlin/com/google/adk/samples/agents/financialadvisor/DataAnalystAgent.kt)
- [contrib/kotlin/financial-advisor/src/main/kotlin/com/google/adk/samples/agents/financialadvisor/ExecutionAnalystAgent.kt](contrib/kotlin/financial-advisor/src/main/kotlin/com/google/adk/samples/agents/financialadvisor/ExecutionAnalystAgent.kt)
- [contrib/kotlin/financial-advisor/src/main/kotlin/com/google/adk/samples/agents/financialadvisor/FinancialAdvisorAgent.kt](contrib/kotlin/financial-advisor/src/main/kotlin/com/google/adk/samples/agents/financialadvisor/FinancialAdvisorAgent.kt)

</details>



## Purpose and Scope

The Financial Advisor recipe (`contrib/*/financial-advisor`) is a comprehensive multi-sub-agent system designed to provide financial advisory insights across multiple language ports (Python, Go, Java, Kotlin, and TypeScript). It orchestrates a series of specialized sub-agents to gather market data via web search, develop tailored trading strategies, define rigorous execution plans, and evaluate overall risk profiles. This page covers the architecture, data flow, specialist sub-agent implementation, multi-language build files, Dockerfiles, manifests, and testing patterns.

Sources:
- [contrib/kotlin/financial-advisor/manifest.yaml:1-31]()
- [contrib/kotlin/financial-advisor/README.md:1-22]()
- [contrib/go/financial-advisor/README.md:1-22]()

---

## Architecture and Core Agent Graph

The Financial Advisor operates as a coordinated system centered around a primary coordinator agent (`financial_coordinator`) [contrib/kotlin/financial-advisor/src/main/kotlin/com/google/adk/samples/agents/financialadvisor/FinancialAdvisorAgent.kt:27-34](). The coordinator guides users through a structured four-step process by invoking four specialist sub-agents wrapped as tools (`AgentTool` in Kotlin/Java or `agenttool` in Go) [contrib/kotlin/financial-advisor/src/main/kotlin/com/google/adk/samples/agents/financialadvisor/FinancialAdvisorAgent.kt:41-49]():

1. **Data Analyst (`data_analyst_agent`)**: Gathers recent market information and SEC filings using `GoogleSearchTool` [contrib/kotlin/financial-advisor/src/main/kotlin/com/google/adk/samples/agents/financialadvisor/DataAnalystAgent.kt:28-35]().
2. **Trading Analyst (`trading_analyst_agent`)**: Proposes robust trading strategies based on market analysis and user risk preferences.
3. **Execution Analyst (`execution_analyst_agent`)**: Formulates entry, holding, scaling, and exit plans [contrib/kotlin/financial-advisor/src/main/kotlin/com/google/adk/samples/agents/financialadvisor/ExecutionAnalystAgent.kt:23-33]().
4. **Risk Analyst (`risk_analyst_agent`)**: Evaluates the risk profile of the proposed strategy against the user's investment horizon.

### Diagram: Financial Advisor Agent Orchestration (Code Entity Space)

```mermaid
graph TD
    User["User"] --> Root["FinancialAdvisorAgent.rootAgent (LlmAgent: financial_coordinator)"]
    Root --> Tool1["AgentTool(createDataAnalystAgent)"]
    Root --> Tool2["AgentTool(createTradingAnalystAgent)"]
    Root --> Tool3["AgentTool(createExecutionAnalystAgent)"]
    Root --> Tool4["AgentTool(createRiskAnalystAgent)"]

    Tool1 --> DataAgent["DataAnalystAgent.kt (LlmAgent: data_analyst_agent)"]
    DataAgent --> SearchTool["GoogleSearchTool"]

    Tool2 --> TradingAgent["TradingAnalystAgent (LlmAgent: trading_analyst_agent)"]
    Tool3 --> ExecAgent["ExecutionAnalystAgent.kt (LlmAgent: execution_analyst_agent)"]
    Tool4 --> RiskAgent["RiskAnalystAgent (LlmAgent: risk_analyst_agent)"]

    DataAgent --> State1["market_data_analysis_output"]
    TradingAgent --> State2["proposed_trading_strategies_output"]
    ExecAgent --> State3["execution_plan_output"]
    RiskAgent --> State4["final_risk_assessment_output"]

    State1 --> Root
    State2 --> Root
    State3 --> Root
    State4 --> Root
```
Sources:
- [contrib/kotlin/financial-advisor/src/main/kotlin/com/google/adk/samples/agents/financialadvisor/FinancialAdvisorAgent.kt:27-50]()
- [contrib/kotlin/financial-advisor/src/main/kotlin/com/google/adk/samples/agents/financialadvisor/DataAnalystAgent.kt:28-35]()
- [contrib/kotlin/financial-advisor/src/main/kotlin/com/google/adk/samples/agents/financialadvisor/ExecutionAnalystAgent.kt:27-33]()

---

## Specialist Sub-Agents and Prompts

Each specialist sub-agent defines strict operational prompts and state outputs. For instance, `DataAnalystAgent.kt` configures `data_analyst_agent` with an explicit instruction set mandating the use of `GoogleSearchTool` and enforcing source exclusivity based solely on gathered search results [contrib/kotlin/financial-advisor/src/main/kotlin/com/google/adk/samples/agents/financialadvisor/DataAnalystAgent.kt:28-65]().

The coordinator (`FinancialAdvisorAgent`) initializes its prompt by presenting a legal disclaimer and introducing the step-by-step workflow [contrib/kotlin/financial-advisor/src/main/kotlin/com/google/adk/samples/agents/financialadvisor/FinancialAdvisorAgent.kt:52-95](). State keys such as `market_data_analysis_output` and `execution_plan_output` allow information to flow seamlessly between specialist calls [contrib/kotlin/financial-advisor/src/main/kotlin/com/google/adk/samples/agents/financialadvisor/DataAnalystAgent.kt:33](), [contrib/kotlin/financial-advisor/src/main/kotlin/com/google/adk/samples/agents/financialadvisor/ExecutionAnalystAgent.kt:32]().

Sources:
- [contrib/kotlin/financial-advisor/src/main/kotlin/com/google/adk/samples/agents/financialadvisor/DataAnalystAgent.kt:28-106]()
- [contrib/kotlin/financial-advisor/src/main/kotlin/com/google/adk/samples/agents/financialadvisor/FinancialAdvisorAgent.kt:52-136]()
- [contrib/kotlin/financial-advisor/src/main/kotlin/com/google/adk/samples/agents/financialadvisor/ExecutionAnalystAgent.kt:27-33]()

---

## Multi-Language Implementations & Build Files

The Financial Advisor recipe is maintained across multiple language ecosystems in `contrib/`. Each implementation mirrors the core agent graph and prompt logic while adhering to idiomatic language conventions.

| Language | Root Files | Build Tool / Config | Serving Entrypoint |
| --- | --- | --- | --- |
| **Kotlin** | `FinancialAdvisorAgent.kt`, `DataAnalystAgent.kt`, `ExecutionAnalystAgent.kt` | Gradle (`build.gradle.kts`, `settings.gradle.kts`) [contrib/kotlin/financial-advisor/settings.gradle.kts:1]() | `WebMain.kt` [contrib/kotlin/financial-advisor/README.md:37]() |
| **Go** | `agent.go`, `data_analyst.go`, `execution_analyst.go` | Go Modules (`go.mod`) | `main.go` [contrib/go/financial-advisor/README.md:32-37]() |
| **Java** | `FinancialAdvisorAgent.java`, `DataAnalystAgent.java` | Maven (`pom.xml`) / Gradle | `WebMain.java` |
| **Python** | `financial_advisor/agent.py`, `fast_api_app.py` | `pyproject.toml` [contrib/python/financial-advisor/pyproject.toml:1-77]() | `fast_api_app.py` |

### Diagram: Cross-Language Project Layout & Build Pipeline

```mermaid
graph TD
    Subdir["contrib/{language}/financial-advisor/"] --> Manifest["manifest.yaml"]
    Subdir --> Env[" .env.example / .env"]
    Subdir --> Docker["Dockerfile"]

    Subdir --> KotlinCode["Kotlin: build.gradle.kts & WebMain.kt"]
    Subdir --> GoCode["Go: go.mod & main.go"]
    Subdir --> PythonCode["Python: pyproject.toml & fast_api_app.py"]

    KotlinCode --> GradleBuild["gradle installDist"]
    GoCode --> GoBuild["go build ."]
    PythonCode --> Uvicorn["uvicorn fast_api_app:app"]

    GradleBuild --> ContainerBuild["Docker Image Build"]
    GoBuild --> ContainerBuild
    Uvicorn --> ContainerBuild
```
Sources:
- [contrib/kotlin/financial-advisor/manifest.yaml:1-31]()
- [contrib/kotlin/financial-advisor/settings.gradle.kts:1]()
- [contrib/kotlin/financial-advisor/Dockerfile:1-45]()
- [contrib/go/financial-advisor/README.md:32-37]()

---

## Containerization, Configuration, and Deployment

Each language port includes a production-ready `Dockerfile` and `.env.example` file. For instance, the Kotlin version uses a multi-stage Gradle build in `Dockerfile` to compile the application and packages runtime libraries into a lightweight JRE 17 container running as an unprivileged `appuser` [contrib/kotlin/financial-advisor/Dockerfile:16-45]().

### Configuration via Environment Variables
Configuration is managed through `.env` files [contrib/kotlin/financial-advisor/.env.example:1-11]():
* `GOOGLE_GENAI_USE_VERTEXAI`: Toggles between Vertex AI (`True`) and Gemini API (`False`) [contrib/kotlin/financial-advisor/.env.example:4-6]().
* `GOOGLE_CLOUD_PROJECT` & `GOOGLE_CLOUD_LOCATION`: Target GCP infrastructure parameters [contrib/kotlin/financial-advisor/.env.example:7-8]().
* `MODEL_NAME`: Specifies the underlying Gemini model (e.g., `gemini-3.5-flash`) [contrib/kotlin/financial-advisor/.env.example:11]().

### Deployment to Cloud Run
Recipes are containerized and deployable to Cloud Run [contrib/kotlin/financial-advisor/README.md:99-112]() using standard source deployment flags:
```bash
gcloud run deploy financial-advisor \
  --source . \
  --region us-central1 \
  --set-env-vars GOOGLE_GENAI_USE_VERTEXAI=True,GOOGLE_CLOUD_PROJECT=<project-id>,GOOGLE_CLOUD_LOCATION=global
```
The serving container exposes port `8080`, supporting the ADK web UI and REST endpoints [contrib/kotlin/financial-advisor/Dockerfile:41-45]().

Sources:
- [contrib/kotlin/financial-advisor/Dockerfile:1-45]()
- [contrib/kotlin/financial-advisor/.env.example:1-11]()
- [contrib/kotlin/financial-advisor/README.md:99-112]()
- [contrib/go/financial-advisor/README.md:98-116]()

---

# Page: Brand Search Optimization

# Brand Search Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/python/brand-search-optimization/app/app_utils/reasoning_engine_adapter.py](contrib/python/brand-search-optimization/app/app_utils/reasoning_engine_adapter.py)
- [contrib/python/brand-search-optimization/app/sub_agents/search_results/agent.py](contrib/python/brand-search-optimization/app/sub_agents/search_results/agent.py)
- [contrib/python/brand-search-optimization/app/tools/browser_computer.py](contrib/python/brand-search-optimization/app/tools/browser_computer.py)
- [contrib/python/brand-search-optimization/deployment/deploy.py](contrib/python/brand-search-optimization/deployment/deploy.py)
- [contrib/python/brand-search-optimization/pyproject.toml](contrib/python/brand-search-optimization/pyproject.toml)
- [contrib/python/brand-search-optimization/tests/unit/test_tools.py](contrib/python/brand-search-optimization/tests/unit/test_tools.py)
- [contrib/python/brand-search-optimization/uv.lock](contrib/python/brand-search-optimization/uv.lock)

</details>



## Purpose and Scope

This page details the "Brand Search Optimization" recipe (`contrib/python/brand-search-optimization`), a multi-agent workflow designed to help e-commerce brands optimize product titles for search visibility. It leverages BigQuery for catalog data extraction and Gemini Computer Use via Playwright for visual retail search analysis. The recipe identifies keyword gaps, calculates searchability scores, and generates structured title recommendations, packaged with FastAPI and Vertex AI Agent Engine deployment scripts.

Sources: [contrib/python/brand-search-optimization/pyproject.toml:1-8](), [contrib/python/brand-search-optimization/deployment/deploy.py:15-25]()

## Architecture and Workflow

The Brand Search Optimization recipe orchestrates several specialized agents to achieve its goal:

1.  **`keyword_finding_agent`**: This agent initiates the process by querying product catalog data from BigQuery using `bq_connector.get_product_details_for_brand` [contrib/python/brand-search-optimization/tests/unit/test_tools.py:79-81](). It identifies and ranks high-intent search keywords based on product titles, descriptions, and attributes.
2.  **`search_results_agent`**: Defined in [contrib/python/brand-search-optimization/app/sub_agents/search_results/agent.py:23-32](), this agent acts as a visual browser agent, utilizing Gemini Computer Use (`ComputerUseToolset`) via `get_computer_use_toolset()` [contrib/python/brand-search-optimization/app/sub_agents/search_results/agent.py:29]() to navigate retail search engines. It observes and extracts competitor product title structures from search results pages.
3.  **`comparison_root_agent`**: This agent coordinates the generation and critique of title optimizations. It directs a generator agent to create proposals and a critic agent to audit them, ultimately delivering a structured `TitleOptimizationReport` [contrib/python/brand-search-optimization/tests/unit/test_tools.py:35-38]().

### Agent Interaction Diagram

```mermaid
graph TD
    UserQuery["User Query"] --> keyword_finding_agent["keyword_finding_agent"]
    keyword_finding_agent -->|"Calls get_product_details_for_brand"| BQConnector["bq_connector.py"]
    BQConnector -->|"Product Catalog Data"| keyword_finding_agent
    keyword_finding_agent -->|"Identifies Primary Keyword"| search_results_agent["search_results_agent\n(contrib/python/brand-search-optimization/app/sub_agents/search_results/agent.py)"]
    search_results_agent -->|"Navigates Retail Search"| BrowserComputer["browser_computer.py\n(PlaywrightBrowserComputer)"]
    BrowserComputer -->|"Observed Competitor Titles"| search_results_agent
    search_results_agent -->|"Transfers Observed Titles"| ComparisonRoot["comparison_root_agent"]
    ComparisonRoot -->|"Directs Generation"| CompGen["comparison_generator_agent"]
    CompGen -->|"Proposed Optimizations"| ComparisonRoot
    ComparisonRoot -->|"Directs Critique"| CompCrit["comparison_critic_agent"]
    CompCrit -->|"Critique Feedback"| ComparisonRoot
    ComparisonRoot -->|"TitleOptimizationReport"| UserQuery
```
Title: Brand Search Optimization Agent Workflow and Code Entities
Sources: [contrib/python/brand-search-optimization/app/sub_agents/search_results/agent.py:23-32](), [contrib/python/brand-search-optimization/tests/unit/test_tools.py:35-49](), [contrib/python/brand-search-optimization/tests/unit/test_tools.py:79-81]()

## Key Components and Implementation Details

### Keyword Finding Agent & BigQuery Connector

The `keyword_finding_agent` extracts product catalog data and identifies relevant keywords. The supporting BigQuery connector (`app/tools/bq_connector.py`) defines `get_product_details_for_brand`, which executes queries against Google Cloud BigQuery using `google.cloud.bigquery.Client` [contrib/python/brand-search-optimization/tests/unit/test_tools.py:55-73]().

If BigQuery is unconfigured or unavailable, the connector provides fallback sample data by setting `is_sample_data=True`, ensuring robust local execution and unit testing without active GCP credentials [contrib/python/brand-search-optimization/tests/unit/test_tools.py:124-135]().

Sources: [contrib/python/brand-search-optimization/tests/unit/test_tools.py:52-135]()

### Search Results Agent & Browser Computer

The `search_results_agent` utilizes `get_computer_use_toolset()` to drive visual browser automation [contrib/python/brand-search-optimization/app/sub_agents/search_results/agent.py:23-32](). The browser toolset implementation (`app/tools/browser_computer.py`) uses Playwright via `PlaywrightBrowserComputer` (and `MockBrowserComputer` for testing) [contrib/python/brand-search-optimization/tests/unit/test_tools.py:40-49]().

To mitigate Server-Side Request Forgery (SSRF) and ensure secure navigation, `_validate_navigation_url` and `validate_navigation_target` check for allowed schemes (`http`, `https`), block internal/private IP ranges, reject userinfo parser-confusion attempts, and filter loopback or metadata addresses (such as `metadata.google.internal`) [contrib/python/brand-search-optimization/app/tools/browser_computer.py:95-183](), [contrib/python/brand-search-optimization/tests/unit/test_tools.py:146-183]().

Sources: [contrib/python/brand-search-optimization/app/sub_agents/search_results/agent.py:23-32](), [contrib/python/brand-search-optimization/app/tools/browser_computer.py:95-183](), [contrib/python/brand-search-optimization/tests/unit/test_tools.py:40-49](), [contrib/python/brand-search-optimization/tests/unit/test_tools.py:146-183]()

### Comparison Sub-Agents and Models

The comparison sub-agents operate under `comparison_root_agent` to evaluate proposal records. Pydantic models such as `TitleOptimizationReport` and `TitleRecommendation` define the rigid schema structure enforced across the optimization outputs [contrib/python/brand-search-optimization/tests/unit/test_tools.py:35-38]().

Sources: [contrib/python/brand-search-optimization/tests/unit/test_tools.py:35-38]()

### Serving Layer and Deployment

The recipe provides integration utilities for serving and deployment:
*   **Reasoning Engine Adapter**: `app/app_utils/reasoning_engine_adapter.py` exposes endpoints (`/api/reasoning_engine` and `/api/stream_reasoning_engine`) conforming to the Vertex AI Agent Engine and Vertex AI Console Playground specifications [contrib/python/brand-search-optimization/app/app_utils/reasoning_engine_adapter.py:15-23](). It wraps the application via `AdkApp` and maps sync/streaming operations dynamically [contrib/python/brand-search-optimization/app/app_utils/reasoning_engine_adapter.py:50-132]().
*   **Deployment Script**: `deployment/deploy.py` defines command-line flags (`--create`, `--delete`, `--project_id`, `--location`) to package extra packages (`./app`) and register remote instances with `agent_engines.create()` using `AdkApp` [contrib/python/brand-search-optimization/deployment/deploy.py:20-62]().

Sources: [contrib/python/brand-search-optimization/app/app_utils/reasoning_engine_adapter.py:15-132](), [contrib/python/brand-search-optimization/deployment/deploy.py:20-62]()

### Data Flow Diagram

```mermaid
graph TD
    UserInput["UserInput\n(Brand Name)"] --> KeywordAgent["keyword_finding_agent"]
    KeywordAgent -->|"bq_connector.get_product_details_for_brand"| BQ["BigQuery Dataset"]
    BQ -->|"BrandCatalogResponse"| KeywordAgent
    KeywordAgent -->|"Primary Keyword"| SearchAgent["search_results_agent"]
    SearchAgent -->|"browser_computer._validate_navigation_url"| Browser["PlaywrightBrowserComputer"]
    Browser -->|"Observed Competitor Titles"| SearchAgent
    SearchAgent -->|"Competitor Data"| ComparisonRoot["comparison_root_agent"]
    ComparisonRoot -->|"TitleRecommendation"| Output["TitleOptimizationReport\n(Markdown/JSON)"]
```
Title: Brand Search Optimization Data Flow and Code Bindings
Sources: [contrib/python/brand-search-optimization/app/sub_agents/search_results/agent.py:23-32](), [contrib/python/brand-search-optimization/app/tools/browser_computer.py:95-133](), [contrib/python/brand-search-optimization/tests/unit/test_tools.py:35-81]()

---

# Page: Content and Media Recipes

# Content and Media Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/python/brand-aligned-presentations/README.md](contrib/python/brand-aligned-presentations/README.md)
- [contrib/python/financial-advisor/README.md](contrib/python/financial-advisor/README.md)
- [contrib/python/multiformat-hybrid-rag/README.md](contrib/python/multiformat-hybrid-rag/README.md)
- [contrib/python/on-brand-genmedia/README.md](contrib/python/on-brand-genmedia/README.md)
- [contrib/python/staged-ui-widgets/Dockerfile](contrib/python/staged-ui-widgets/Dockerfile)
- [contrib/python/staged-ui-widgets/manifest.yaml](contrib/python/staged-ui-widgets/manifest.yaml)
- [contrib/python/staged-ui-widgets/tests/unit/test_tools.py](contrib/python/staged-ui-widgets/tests/unit/test_tools.py)
- [core/python/cross-session-memory/README.md](core/python/cross-session-memory/README.md)
- [core/python/deep-search/README.md](core/python/deep-search/README.md)
- [core/python/oauth-user-consent-flow/README.md](core/python/oauth-user-consent-flow/README.md)
- [core/python/safety-plugins/README.md](core/python/safety-plugins/README.md)

</details>



This page details recipes focused on content generation, visual media manipulation, and generative UI staging within `contrib/python`. These recipes demonstrate production patterns for brand-aligned presentations, policy-governed media generation, asynchronous widget staging via session state, evaluation pipelines, and Makefile-driven deployment.

Sources:
- `contrib/python/brand-aligned-presentations/README.md:1-52`
- `contrib/python/on-brand-genmedia/README.md:1-48`
- `contrib/python/staged-ui-widgets/manifest.yaml:1-47`

---

## 1. Brand-Aligned Presentations

The `brand-aligned-presentations` recipe implements an advanced AI multi-agent system designed to automate the creation of brand-adherent PowerPoint presentations [contrib/python/brand-aligned-presentations/README.md:8-10](). It acts as a specialist tool within the Gemini Enterprise ecosystem, facilitating a seamless workflow from deep internet research to final, branded deck generation [contrib/python/brand-aligned-presentations/README.md:9-10]().

### Core Features

The recipe offers several key features [contrib/python/brand-aligned-presentations/README.md:24-35]():
*   **Interactive Workflow**: Supports a "Pause & Review" protocol, allowing users to approve research and briefings before slide generation. It includes editing tools to modify text, layouts, and visuals on demand [contrib/python/brand-aligned-presentations/README.md:26-27]().
*   **Multi-Agent Core**: Orchestrates specialist agents for Deep Research, Synthesis, and Deck Specification with strict data provenance [contrib/python/brand-aligned-presentations/README.md:28]().
*   **Programmatic Citation Integrity**: Uses custom tool wrappers to programmatically extract verified URLs from grounding metadata, ensuring 100% citation accuracy in speaker notes [contrib/python/brand-aligned-presentations/README.md:29]().
*   **Research Continuity**: Implements a "Research Anchor" logic in session state, preserving Phase 1 research results and raw URLs across all subsequent outline revisions and slide generation turns [contrib/python/brand-aligned-presentations/README.md:30]().
*   **Internal RAG**: Connects to Vertex AI Search to retrieve proprietary case studies and frameworks [contrib/python/brand-aligned-presentations/README.md:31]().
*   **External Grounding**: Uses Google Search and Deep Research API to validate market trends and competitor insights [contrib/python/brand-aligned-presentations/README.md:32]().
*   **Brand Compliance**: Renders final assets using an official `.pptx` template via a dedicated Python rendering engine, matching enterprise slide masters [contrib/python/brand-aligned-presentations/README.md:33]().
*   **Enterprise Scale**: Built on Google Cloud Vertex AI and deployed via Agent Runtime for security and scalability [contrib/python/brand-aligned-presentations/README.md:34-35]().

### Architecture & Data Flow

The agent operates as a coordinated pipeline, mimicking the workflow of a human consulting team [contrib/python/brand-aligned-presentations/README.md:40-41]().

Title: "Brand-Aligned Presentations Multi-Agent Pipeline"
```mermaid
graph TD
    User[""UserNaturalLanguageInput""] <-->|PromptAndApproval| ModelArmor[""ModelArmorSecurityInterceptor""]
    ModelArmor <-->|SanitizedPayload| Orchestrator[""OrchestratorAgent\n(Gemini 3.6 Flash)""]
    
    Orchestrator <-->|SaveAndLoadState| ArtifactStore[""ADKArtifactStore\n& SessionState""]

    subgraph Phase1 ["Phase 1: Research and Strategy"]
        Orchestrator -->|QueryInternalIP| RAG[""InternalRAGAgent""]
        RAG -.->|Retrieval| VertexSearch[""VertexAISearch""]
        
        Orchestrator -->|FastLookup| FastSearch[""GoogleSearchTool""]
        Orchestrator -->|DeepAnalysis| DeepResearch[""DeepResearchAgent""]
    end
    
    subgraph Phase2 ["Phase 2: Dual Workflow Execution"]
        Orchestrator -->|WorkflowCreate| OutlineAgent[""OutlineSpecialistAgent""]
        OutlineAgent -->|ResearchContinuity| ArtifactStore
        
        Orchestrator -->|ApprovedPlan| BatchWriter[""BatchSlideWriterTool\n(asyncio)""]
        BatchWriter -->|CitationPreservation| SlideWriter[""SlideWriterAgent""]
    end
    
    subgraph Phase 3 ["Phase 3: Assembly & Rendering"]
        PPTXEngine[""PythonPPTXEngine""]
        ArtifactStore -->|FinalDeckSpec| PPTXEngine
        PPTXEngine -.->|FetchTemplate| Template[""GCSBucketTemplate""]
        PPTXEngine -.->|GenerateVisuals| Imagen[""Imagen3Model""]
    end

    PPTXEngine -->|PresentationArtifact| User

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class User,ModelArmor,Orchestrator,ArtifactStore,RAG,VertexSearch,FastSearch,DeepResearch,OutlineAgent,BatchWriter,SlideWriter,PPTXEngine,Template,Imagen default;
```

#### Architectural Highlights
*   **Research Continuity & Integrity**: Uses "Research Anchor" logic to lock research facts and URLs into session state [contrib/python/brand-aligned-presentations/docs/architecture_diagram.md:69-72]().
*   **Programmatic Grounding Extraction**: Custom `FunctionTool` wrappers extract verified source URIs directly from tool grounding metadata [contrib/python/brand-aligned-presentations/docs/architecture_diagram.md:73-75]().
*   **Stateless State Persistence**: Combines ADK Artifact Store and Session State for long-running task survival [contrib/python/brand-aligned-presentations/docs/architecture_diagram.md:75]().

Sources:
* [contrib/python/brand-aligned-presentations/README.md:1-132]
* [contrib/python/brand-aligned-presentations/docs/architecture_diagram.md:1-75]()

---

## 2. On-Brand GenMedia

The `on-brand-genmedia` recipe focuses on generating on-brand media using a multi-agent system to create visual content that adheres to specific brand guidelines [contrib/python/on-brand-genmedia/README.md:1-4]().

### Workflow Sequence
1.  **Prompt Generation Agent** (`image_gen_prompt_generation_agent`): Converts user intent into detailed prompts enriched with brand asset guidelines using `get_policy` and `search_asset_bank` [contrib/python/on-brand-genmedia/README.md:25-28]().
2.  **Image Generation Agent** (`image_gen_agent`): Generates high-quality images via `generate_images` and saves them to GCS [contrib/python/on-brand-genmedia/README.md:29-32]().
3.  **Scoring Agent** (`scoring_agent`): Evaluates safety, policy compliance, and layout parameters [contrib/python/on-brand-genmedia/README.md:33-36]().
4.  **Checker Agent** (`checker_agent`): Analyzes scores against thresholds to determine iteration or finalization [contrib/python/on-brand-genmedia/README.md:37-40]().

Title: "On-Brand GenMedia Execution Pipeline"
```mermaid
graph TD
    User[""UserPrompt""] --> PromptAgent[""PromptGenerationAgent""]
    PromptAgent -->|EnrichedPrompt| ImageAgent[""ImageGenerationAgent""]
    ImageAgent -->|GCSAsset| ScoringAgent[""ScoringAgent""]
    ScoringAgent -->|EvaluationScores| CheckerAgent[""CheckerAgent""]
    CheckerAgent -->|IterateOrFinalize| Output[""FinalValidatedImage""]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class User,PromptAgent,ImageAgent,ScoringAgent,CheckerAgent,Output default;
```

Sources:
* [contrib/python/on-brand-genmedia/README.md:1-48]

---

## 3. Staged UI Widgets (`staged-ui-widgets`)

The `staged-ui-widgets` recipe provides a shopping agent that renders A2UI widgets (product cards, comparison tables, delivery timelines, spend charts) through a staging layer instead of inline [contrib/python/staged-ui-widgets/manifest.yaml:10-14](). Tools stage payloads into session state; a single after-agent flush converts and emits them [contrib/python/staged-ui-widgets/manifest.yaml:12-14]().

### Implementation & Data Flow
*   **Decoupled Rendering**: No tool renders directly; each tool writes to a register via `register_payload` and returns a thin summary `[contrib/python/staged-ui-widgets/tests/unit/test_tools.py:18-24]()`.
*   **Validator & Converters**: Payloads are processed via `build_widget` and checked using `validator().validate(widget["a2ui"])` `[contrib/python/staged-ui-widgets/tests/unit/test_tools.py:41-81]()`.

Title: "Staging and Rendering Data Flow in staged-ui-widgets"
```mermaid
graph TD
    User[""ShopperNaturalLanguageQuery""] --> Runner[""RunnerOrchestrator""]
    Runner --> Tools[""get_personalized_picks() / compare_picks()""]
    Tools --> Reg[""register_payload(ctx.state, spec)""]
    Reg --> StateStore[""SessionStateRegister""]
    Runner --> Flush[""render_ui_widget()""]
    Flush --> Builder[""build_widget(semantic_type, payload)""]
    Builder --> Validator[""validator().validate(widget['a2ui'])""]
    Validator --> Frontend[""A2UIFrontendWidget""]

    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class User,Runner,Tools,Reg,StateStore,Flush,Builder,Validator,Frontend default;
```

Sources:
* [contrib/python/staged-ui-widgets/manifest.yaml:1-47]
* [contrib/python/staged-ui-widgets/tests/unit/test_tools.py:18-83]

---

## 4. Evaluation Frameworks and Makefiles

Recipes in `contrib/python` incorporate rigorous testing standards, including multi-scenario evaluation suites and standardized Makefiles.

### Evaluation Pipelines
*   **Brand-Aligned Presentations**: Evaluates tool trajectory scores and response match scores across mock user sessions, initial requests, and revisions [contrib/python/brand-aligned-presentations/eval/eval_pipeline.py:73-179]().
*   **On-Brand GenMedia**: Utilizes `test_eval.py` and custom metrics to measure brand compliance and image relevance against defined JSON test fixtures [contrib/python/on-brand-genmedia/eval/data/on_brand_genmedia.test.json:1-50]().

### Makefile Standards
Each recipe standardizes operations through a root `Makefile`:
*   `install`: Synchronizes dependencies using `uv sync` [contrib/python/brand-aligned-presentations/Makefile:4]().
*   `backend` / `deploy`: Deploys the agent app to Reasoning Engine / Agent Runtime [contrib/python/brand-aligned-presentations/Makefile:7]().
*   `test`: Cleans cache artifacts and executes `pytest` test suites [contrib/python/brand-aligned-presentations/Makefile:13-15]().

Sources:
* [contrib/python/brand-aligned-presentations/Makefile:1-15]
* [contrib/python/brand-aligned-presentations/eval/eval_pipeline.py:36-179]

---

# Page: Document, RAG and Finance Recipes

# Document, RAG and Finance Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/python/brand-aligned-presentations/README.md](contrib/python/brand-aligned-presentations/README.md)
- [contrib/python/financial-advisor/README.md](contrib/python/financial-advisor/README.md)
- [contrib/python/llm-auditor/README.md](contrib/python/llm-auditor/README.md)
- [contrib/python/llm-auditor/app/__init__.py](contrib/python/llm-auditor/app/__init__.py)
- [contrib/python/llm-auditor/app/agent.py](contrib/python/llm-auditor/app/agent.py)
- [contrib/python/llm-auditor/app/sub_agents/__init__.py](contrib/python/llm-auditor/app/sub_agents/__init__.py)
- [contrib/python/llm-auditor/app/sub_agents/critic/__init__.py](contrib/python/llm-auditor/app/sub_agents/critic/__init__.py)
- [contrib/python/llm-auditor/app/sub_agents/critic/agent.py](contrib/python/llm-auditor/app/sub_agents/critic/agent.py)
- [contrib/python/llm-auditor/app/sub_agents/critic/prompt.py](contrib/python/llm-auditor/app/sub_agents/critic/prompt.py)
- [contrib/python/llm-auditor/app/sub_agents/reviser/__init__.py](contrib/python/llm-auditor/app/sub_agents/reviser/__init__.py)
- [contrib/python/llm-auditor/app/sub_agents/reviser/agent.py](contrib/python/llm-auditor/app/sub_agents/reviser/agent.py)
- [contrib/python/llm-auditor/app/sub_agents/reviser/prompt.py](contrib/python/llm-auditor/app/sub_agents/reviser/prompt.py)
- [contrib/python/llm-auditor/deployment/deploy.py](contrib/python/llm-auditor/deployment/deploy.py)
- [contrib/python/multiformat-hybrid-rag/README.md](contrib/python/multiformat-hybrid-rag/README.md)
- [contrib/python/on-brand-genmedia/README.md](contrib/python/on-brand-genmedia/README.md)
- [contrib/python/retail-product-search/manifest.yaml](contrib/python/retail-product-search/manifest.yaml)
- [contrib/python/retail-virtual-tryon/manifest.yaml](contrib/python/retail-virtual-tryon/manifest.yaml)
- [core/python/cross-session-memory/README.md](core/python/cross-session-memory/README.md)
- [core/python/deep-search/README.md](core/python/deep-search/README.md)
- [core/python/oauth-user-consent-flow/README.md](core/python/oauth-user-consent-flow/README.md)
- [core/python/safety-plugins/README.md](core/python/safety-plugins/README.md)
- [plugins/README.md](plugins/README.md)
- [plugins/retail/Makefile](plugins/retail/Makefile)
- [plugins/retail/README.md](plugins/retail/README.md)
- [plugins/retail/plugin.json](plugins/retail/plugin.json)
- [plugins/retail/skills/product-search/README.md](plugins/retail/skills/product-search/README.md)
- [plugins/retail/skills/virtual-tryon/README.md](plugins/retail/skills/virtual-tryon/README.md)

</details>



This leaf page details enterprise document processing, hybrid Retrieval-Augmented Generation (RAG) engines, loan processing agents, evaluation auditors, and retail cloud deployables within `contrib/`. It covers implementation mechanics for `multiformat-hybrid-rag`, `high-volume-document-analyzer`, `small-business-loan-agent`, `contrib/python/llm-auditor` (critic/reviser), and the standalone deployable variants of `retail-product-search` and `retail-virtual-tryon`.

---

## 1. Multiformat Hybrid RAG (`multiformat-hybrid-rag`)

The `multiformat-hybrid-rag` recipe provides an end-to-end RAG architecture on Google Cloud Platform that ingests multi-format documents from Cloud Storage, extracts and chunks text with contextual enrichment via Gemini, indexes into Vector Search 2.0, and serves hybrid search queries through an ADK agent, a REST API, and a Model Context Protocol (MCP) server `[contrib/python/multiformat-hybrid-rag/README.md:1-27]()`.

### Serving Layer and MCP Integration

The serving stack is initialized in `[contrib/python/multiformat-hybrid-rag/README.md:141-146]()`, where a single FastAPI container hosts the ADK agent endpoint (`POST /run_sse`), a hybrid search REST endpoint (`POST /api/search`), and an MCP server SSE stream (`GET /mcp/sse`) exposing the `ask_knowledge_base` tool `[contrib/python/multiformat-hybrid-rag/README.md:141-146]()`.

```mermaid
graph TD
    sub-agent-space["Natural Language Space"]
    code-space["Code Entity Space"]

    sub-agent-space -->|"User Query Prompt"| A["Gemini 3 Agent<br/>[contrib/python/multiformat-hybrid-rag/README.md:151]()"]
    sub-agent-space -->|"MCP Tool Execution"| B["ask_knowledge_base Tool<br/>[contrib/python/multiformat-hybrid-rag/README.md:145]()"]

    code-space --> C["FastAPIApp<br/>[contrib/python/multiformat-hybrid-rag/README.md:152]()"]
    code-space --> D["VectorSearchEngine<br/>[contrib/python/multiformat-hybrid-rag/README.md:154]()"]
    code-space --> E["MCPServerSSE<br/>[contrib/python/multiformat-hybrid-rag/README.md:153]()"]

    A --> B
    B ==> E
    C --> D
    E ==> D
```
*Sources: [contrib/python/multiformat-hybrid-rag/README.md:133-168]()*

### Ingestion Pipeline Architecture

The ingestion process runs as a Vertex AI Pipeline consisting of three distinct phases: preprocessing (multimodal extraction and deduplication), contextual chunking (markdown-aware splitting with Gemini-generated context prepended before embedding), and automated cascade removal `[contrib/python/multiformat-hybrid-rag/README.md:135-140]`.

Sources:
- `[contrib/python/multiformat-hybrid-rag/README.md:1-179]()`

---

## 2. Document Analysis & Finance (`small-business-loan-agent`, `high-volume-document-analyzer`)

Document-heavy financial intake pipelines require parsing multi-page PDF applications, extracting structured financial fields, and evaluating underwriter criteria against deterministic risk ceilings.

### Core Processing Components

| Component | Path / Entity | Role / Responsibility |
| :--- | :--- | :--- |
| **Loan Manifest** | `contrib/python/small-business-loan-agent/manifest.yaml` | Declares dependencies, agent execution topology, and document data source connectors. |
| **Loan Agent Logic** | `contrib/python/small-business-loan-agent/small_business_loan_agent/agent.py` | Orchestrates form parsing, field validation against lending policies, and deficiency reporting. |
| **Fixture Generator** | `contrib/python/small-business-loan-agent/data/generate_sample_applications.py` | Programmatically constructs test PDFs simulating complete and incomplete financial disclosures. |

Sources:
- `[contrib/python/small-business-loan-agent/manifest.yaml]()`
- `[contrib/python/small-business-loan-agent/small_business_loan_agent/agent.py]()`

---

## 3. Contrib LLM Auditor (`contrib/python/llm-auditor`)

The `llm-auditor` recipe implements an independent audit loop utilizing specialized sub-agents (`critic` and `reviser`) to inspect model outputs, tool execution traces, and reasoning paths for hallucinations, policy violations, or unsafe constructs before delivery to the user `[contrib/python/llm-auditor/README.md]()`.

### Sub-Agent Orchestration

The auditor coordinates two specialized sub-agents defined under `[contrib/python/llm-auditor/app/sub_agents/]()`:
1. **`critic` Sub-Agent**: Analyzes generated content and tool logs against safety and factual consistency rubrics (`[contrib/python/llm-auditor/app/sub_agents/critic/agent.py]()`, `[contrib/python/llm-auditor/app/sub_agents/critic/prompt.py]()`).
2. **`reviser` Sub-Agent**: Takes structured feedback from the critic and refines the output payload (`[contrib/python/llm-auditor/app/sub_agents/reviser/agent.py]()`, `[contrib/python/llm-auditor/app/sub_agents/reviser/prompt.py]()`).

```mermaid
graph TD
    sub-agent-space["Natural Language Space"]
    code-space["Code Entity Space"]

    sub-agent-space -->|"Initial Model Output"| A["Draft Response"]
    sub-agent-space -->|"Critic Evaluation"| B["Critic Sub-Agent Role"]
    sub-agent-space -->|"Correction & Polish"| C["Reviser Sub-Agent Role"]

    code-space --> D["RootAgent<br/>[contrib/python/llm-auditor/app/agent.py]()"]
    code-space --> E["CriticAgent<br/>[contrib/python/llm-auditor/app/sub_agents/critic/agent.py]()"]
    code-space --> F["ReviserAgent<br/>[contrib/python/llm-auditor/app/sub_agents/reviser/agent.py]()"]

    A --> D
    D --> E
    E ==>|Critique Payload| F
    F ==>|Final Clean Output| D
```
*Sources: [contrib/python/llm-auditor/app/agent.py](), [contrib/python/llm-auditor/app/sub_agents/critic/agent.py](), [contrib/python/llm-auditor/app/sub_agents/reviser/agent.py]()*

Sources:
- `[contrib/python/llm-auditor/app/agent.py]()`
- `[contrib/python/llm-auditor/app/sub_agents/critic/agent.py]()`
- `[contrib/python/llm-auditor/app/sub_agents/reviser/agent.py]()`
- `[contrib/python/llm-auditor/app/sub_agents/critic/prompt.py]()`
- `[contrib/python/llm-auditor/app/sub_agents/reviser/prompt.py]()`

---

## 4. Retail Deployables (`retail-product-search`, `retail-virtual-tryon`)

In addition to the interactive skill plugins located in `plugins/retail/` `[plugins/retail/README.md:1-18]()`, the `contrib/` catalog provides standalone deployable cloud microservices (`contrib/python/retail-product-search` and `contrib/python/retail-virtual-tryon`) equipped with Dockerfiles, FastAPI serving wrappers, and manifests for direct deployment to Vertex AI Agent Engine, Gemini Enterprise, and Cloud Run `[plugins/retail/README.md:19]()`.

Sources:
- `[plugins/retail/README.md:1-25]()`
- `[contrib/python/retail-product-search/manifest.yaml]()`
- `[contrib/python/retail-virtual-tryon/manifest.yaml]()`

---

# Page: Java and Kotlin Recipes

# Java and Kotlin Recipes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/tests/test_check_recipe_pom.py](.github/scripts/tests/test_check_recipe_pom.py)
- [.github/workflows/_ai-issue-triage-core.yml](.github/workflows/_ai-issue-triage-core.yml)
- [.github/workflows/go-validate-recipe.yml](.github/workflows/go-validate-recipe.yml)
- [.github/workflows/java-validate-recipe.yml](.github/workflows/java-validate-recipe.yml)
- [.github/workflows/kotlin-validate-recipe.yml](.github/workflows/kotlin-validate-recipe.yml)
- [contrib/java/financial-advisor/pom.xml](contrib/java/financial-advisor/pom.xml)
- [contrib/java/time-series-forecasting/.env.example](contrib/java/time-series-forecasting/.env.example)
- [contrib/java/time-series-forecasting/Dockerfile](contrib/java/time-series-forecasting/Dockerfile)
- [contrib/java/time-series-forecasting/README.md](contrib/java/time-series-forecasting/README.md)
- [contrib/java/time-series-forecasting/diagram.png](contrib/java/time-series-forecasting/diagram.png)
- [contrib/java/time-series-forecasting/generate_diagram.py](contrib/java/time-series-forecasting/generate_diagram.py)
- [contrib/java/time-series-forecasting/manifest.yaml](contrib/java/time-series-forecasting/manifest.yaml)
- [contrib/java/time-series-forecasting/pom.xml](contrib/java/time-series-forecasting/pom.xml)
- [contrib/java/time-series-forecasting/src/main/java/com/google/adk/samples/agents/timeseriesforecasting/ForecastingAgent.java](contrib/java/time-series-forecasting/src/main/java/com/google/adk/samples/agents/timeseriesforecasting/ForecastingAgent.java)
- [contrib/java/time-series-forecasting/src/test/java/com/google/adk/samples/agents/timeseriesforecasting/ForecastingAgentTest.java](contrib/java/time-series-forecasting/src/test/java/com/google/adk/samples/agents/timeseriesforecasting/ForecastingAgentTest.java)
- [contrib/java/time-series-forecasting/tools.yaml](contrib/java/time-series-forecasting/tools.yaml)
- [contrib/kotlin/financial-advisor/build.gradle.kts](contrib/kotlin/financial-advisor/build.gradle.kts)
- [contrib/kotlin/llm-auditor/build.gradle.kts](contrib/kotlin/llm-auditor/build.gradle.kts)

</details>



## Purpose and Scope

This page details the implementation, build conventions, dependency management, and architecture of Java and Kotlin recipes within the `google/adk-recipes` repository under `contrib/java` and `contrib/kotlin`. Specifically, it covers the time-series forecasting recipe utilizing MCP (Model Context Protocol) Toolbox and Google BigQuery (`contrib/java/time-series-forecasting`), the LLM auditor pattern (`contrib/kotlin/llm-auditor`), and the automated validation policies enforced by CI workflows and verification scripts.

Sources:
- `[contrib/java/time-series-forecasting/README.md:1-50]()`
- `[.github/workflows/java-validate-recipe.yml:1-35]()`
- `[.github/workflows/kotlin-validate-recipe.yml:1-35]()`

---

## 1. Build Systems and Validation Tooling

Java and Kotlin recipes rely on standard build file structures—`pom.xml` for Apache Maven projects and `build.gradle.kts` for Gradle Kotlin DSL projects. Automated quality gates in GitHub Actions enforce recipe schema compliance, artifact naming conventions, Java runtime release targets, and environment variable declarations.

### Maven Build Rules (`pom.xml`)
Maven recipes are validated by `[contrib/java/time-series-forecasting/pom.xml]()`, `[contrib/java/financial-advisor/pom.xml]()`, and checked via `[.github/scripts/tests/test_check_recipe_pom.py]()`. Key enforcement rules include:
- **Artifact ID Matching**: The `<artifactId>` in `pom.xml` must match the recipe's directory name (or follow the `<vertical>-<solution>` convention for plugins).
- **Compiler Release**: The property `<maven.compiler.release>` must be explicitly defined and set to target Java 17 bytecode compatibility.
- **Description Synchronization**: The `<description>` element must align with `manifest.yaml` when present.
- **Repository Constraints**: Custom repositories and mirrors must point to Maven Central (`https://repo.maven.apache.org/maven2`).

### Gradle Kotlin DSL Build Rules (`build.gradle.kts`)
Kotlin recipes (such as `[contrib/kotlin/financial-advisor/build.gradle.kts]()` and `[contrib/kotlin/llm-auditor/build.gradle.kts]`) configure JVM toolchains and application execution entry points via Gradle:
- **JVM Toolchain**: Target bytecode compatibility is pinned to Java 17 (`sourceCompatibility`, `targetCompatibility`, and `jvmToolchain(17)`).
- **Application Plugin**: Configures the main execution class via `application { mainClass.set(...) }`.
- **Dependency Pinning**: Kotlin ADK core and webserver dependencies are pinned together to maintain binary compatibility.

Sources:
- `[.github/workflows/java-validate-recipe.yml:1-173]()`
- `[.github/workflows/kotlin-validate-recipe.yml:1-166]()`
- `[.github/scripts/tests/test_check_recipe_pom.py:1-64]()`
- `[contrib/java/time-series-forecasting/pom.xml:1-25]()`
- `[contrib/kotlin/llm-auditor/build.gradle.kts:1-45]()`

---

## 2. CVE Pinning and Dependency Management

Transitive dependency vulnerabilities flagged by vulnerability scanners (such as `osv-scanner`) are mitigated in Java recipes via explicit dependency management declarations. 

In `[contrib/java/time-series-forecasting/pom.xml]()` and `[contrib/java/financial-advisor/pom.xml]`, specific artifact versions are overridden inside the `<dependencyManagement>` block before importing BOMs (Bill of Materials) such as `spring-boot-dependencies`, `jackson-bom`, and `netty-bom`.

```xml
<dependencyManagement>
  <dependencies>
    <dependency>
      <groupId>org.apache.tomcat.embed</groupId>
      <artifactId>tomcat-embed-core</artifactId>
      <version>${tomcat.version}</version>
    </dependency>
    <dependency>
      <groupId>com.fasterxml.jackson</groupId>
      <artifactId>jackson-bom</artifactId>
      <version>${jackson2.version}</version>
      <type>pom</type>
      <scope>import</scope>
    </dependency>
    <dependency>
      <groupId>org.springframework.boot</groupId>
      <artifactId>spring-boot-dependencies</artifactId>
      <version>4.0.8</version>
      <type>pom</type>
      <scope>import</scope>
    </dependency>
  </dependencies>
</dependencyManagement>
```

Because Maven evaluates dependency management declarations sequentially, placing patched dependency versions before framework BOM imports ensures that secure overrides take precedence over vulnerable transitive versions pulled in by `google-adk`.

Sources:
- `[contrib/java/time-series-forecasting/pom.xml:20-107]()`
- `[contrib/java/financial-advisor/pom.xml:24-107]()`

---

## 3. Java Time-Series Forecasting Agent (`contrib/java/time-series-forecasting`)

The time-series forecasting recipe demonstrates an ADK Java agent that interfaces with an external Model Context Protocol (MCP) Toolbox server. The server exposes BigQuery SQL queries that leverage BigQuery ML's `AI.FORECAST` capabilities.

### Architecture and Data Flow

Title: Time Series Forecasting Architecture

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        A["User Forecasting Request"] -->|Prompt| B["ForecastingAgent.java"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        B -->|MCP Protocol| C["McpToolboxServer"]
        C -->|HTTP / SQL| D["tools.yaml"]
        D -->|AI.FORECAST| E["BigQueryDataSource"]
        E -->|Dataset Results| F["BigQuery ML Engine"]
    end

    F -->|Aggregated Metrics| E
    E -->|JSON Tool Response| C
    C -->|Structured Tool Output| B
    B -->|Qualitative Analysis| A

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#fbb,stroke:#333,stroke-width:2px
    style E fill:#fbb,stroke:#333,stroke-width:2px
    style F fill:#fbb,stroke:#333,stroke-width:2px
```

### MCP Toolbox Configuration (`tools.yaml`)
The recipe defines parameterized SQL tools under `[contrib/java/time-series-forecasting/tools.yaml]()`. These tools encapsulate BigQuery ML forecasting functions, such as predicting Iowa liquor sales or bike share usage:

```yaml
tools:
  forecastIowaLiquorSalesTool:
    kind: bigquery-sql
    source: bigquery_forecasting_source
    description: |
      Forecasts future Iowa Liquor Sales using AI.FORECAST on aggregated daily sales data.
    templateParameters:
      - name: horizon
        type: integer
        description: The number of time points to forecast in days.
    statement: |
      SELECT * FROM AI.FORECAST(
        (SELECT date, SUM(bottles_sold) AS total_bottles_sold FROM `bigquery-public-data.iowa_liquor_sales.sales` GROUP BY date),
        data_col => 'total_bottles_sold',
        timestamp_col => 'date',
        horizon => {{.horizon}}
      )
```

The Java agent (`ForecastingAgent.java`) discovers these tools dynamically through the MCP connection configured via the `MCP_TOOLBOX_SERVER_URL` environment variable.

Sources:
- `[contrib/java/time-series-forecasting/README.md:1-50]()`
- `[contrib/java/time-series-forecasting/tools.yaml:1-101]()`
- `[contrib/java/time-series-forecasting/pom.xml:1-160]()`

---

## 4. Kotlin LLM Auditor (`contrib/kotlin/llm-auditor`)

The Kotlin LLM auditor recipe (`contrib/kotlin/llm-auditor`) implements a multi-agent critique-and-revision workflow using the Kotlin ADK core and webserver libraries.

### Architecture and Component Layout

Title: Kotlin LLM Auditor Architecture

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        U["Source Code / Content Submission"] -->|Audit Request| M["MainKt"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        M -->|Builds Graph| G["AgentGraph"]
        G -->|Dispatches| CA["CriticAgent"]
        G -->|Refines| RA["ReviserAgent"]
        CA -->|Issues & Vulnerabilities| RA
        RA -->|Corrected Artifact| R["Audit Report Output"]
    end

    style U fill:#f9f,stroke:#333,stroke-width:2px
    style M fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style CA fill:#fbb,stroke:#333,stroke-width:2px
    style RA fill:#fbb,stroke:#333,stroke-width:2px
    style R fill:#9f9,stroke:#333,stroke-width:2px
```

### Build Configuration (`build.gradle.kts`)
The gradle build file configures Kotlin JVM compilation targets, test suites, and application entry points:

```kotlin
plugins {
    kotlin("jvm") version "2.3.20"
    application
}

val adkVersion = "1.2.0"

dependencies {
    implementation("com.google.adk:google-adk-kotlin-core:$adkVersion")
    implementation("com.google.adk:google-adk-kotlin-webserver:$adkVersion")
    testImplementation(kotlin("test"))
}
```

The test runner sets default environment variables like `MODEL_NAME` to ensure graph initialization completes successfully without making live model calls during unit tests.

Sources:
- `[contrib/kotlin/llm-auditor/build.gradle.kts:1-53]()`

---

# Page: Agent Plugins (plugins/)

# Agent Plugins (plugins/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/review-rules.md](.github/review-rules.md)
- [.github/schemas/plugin-schema.json](.github/schemas/plugin-schema.json)
- [contrib/python/retail-product-search/manifest.yaml](contrib/python/retail-product-search/manifest.yaml)
- [contrib/python/retail-virtual-tryon/manifest.yaml](contrib/python/retail-virtual-tryon/manifest.yaml)
- [docs/recipe-handbook/plugins.md](docs/recipe-handbook/plugins.md)
- [plugins/README.md](plugins/README.md)
- [plugins/retail/Makefile](plugins/retail/Makefile)
- [plugins/retail/README.md](plugins/retail/README.md)
- [plugins/retail/plugin.json](plugins/retail/plugin.json)
- [plugins/retail/skills/product-search/README.md](plugins/retail/skills/product-search/README.md)
- [plugins/retail/skills/virtual-tryon/README.md](plugins/retail/skills/virtual-tryon/README.md)
- [tools/affected_recipes.py](tools/affected_recipes.py)
- [tools/tests/test_affected_recipes.py](tools/tests/test_affected_recipes.py)
- [tools/tests/test_validate.py](tools/tests/test_validate.py)

</details>



The `plugins/` directory houses installable industry and domain-specific assistant packages conforming to the **Google Agent Plugins v1.0.0 specification** (`plugins/README.md:1-5]`). Unlike standalone deployable cloud microservices located in `contrib/` (`plugins/README.md:14-17]`), agent plugins package interactive conversational instructions, cloud infrastructure provisioning scripts, and local workspace surfacing utilities designed to be installed directly into AI coding assistants such as Gemini CLI, Claude Code, Antigravity, and Codex (`plugins/README.md:8-12]`).

```mermaid
graph TD
    User[""User Intent: npx skills add""] --> PluginRoot[""plugins/retail/plugin.json""]
    PluginRoot --> SkillFolder[""plugins/retail/skills/<skill-name>/SKILL.md""]
    SkillFolder --> MakeMakefile[""plugins/retail/Makefile: surface""]
    MakeMakefile --> AssistantDirs[""~/.gemini/skills/ & ~/.agents/skills/""]
```
Sources: `plugins/README.md`, `plugins/retail/plugin.json`, `plugins/retail/Makefile`.

---

## The Agent Plugins v1.0.0 Packaging Model

Each plugin under `plugins/<plugin-name>/` bundles metadata, schema definitions, and installable skills into a cohesive, spec-compliant structure (`plugins/README.md:8-12]`). 

- **`plugin.json`**: Located at the plugin root (e.g., `plugins/retail/plugin.json`), this manifest declares the plugin name, semantic version, description, license, keywords, and ownership metadata [plugins/retail/plugin.json:1-26]().
- **`skills/<name>/SKILL.md`**: Individual skill bundles housed under the `skills/` subdirectory contain interactive conversational runbooks, execution state machines (such as Q-MODE interviews), and design specifications [plugins/retail/README.md:3-6]().
- **`Makefile` Surfacing**: Top-level and skill-level Makefiles surface the skills into user assistant directories (`~/.gemini/skills/` and `~/.agents/skills/`) using configurable boolean flags like `SURFACE_GEMINI_SKILL` and `SURFACE_AGENTS_SKILL` [plugins/retail/README.md:54-69](), [plugins/retail/Makefile:19-29]().

Sources: `plugins/README.md`, `plugins/retail/plugin.json`, `plugins/retail/Makefile`, `plugins/retail/README.md`.

---

## 7.1 Retail: Virtual Try-On

The `retail-virtual-tryon` skill provides a generative image and 360° catwalk video virtual try-on solution across clothing, eyewear, footwear, jewelry, and cosmetics [plugins/retail/README.md:6](). Powered by Gemini image generation models and Veo orchestration (`gemini-3.7-flash`), it includes an automated pre-flight product-cutout catalog scanner (`scripts/scan_catalog.py`), interactive local sandbox (`scripts/server.py`), and a Cloud Run application exporter (`scripts/export_app.py`) [plugins/retail/README.md:6](), [plugins/retail/README.md:28]().

For detailed coverage of `SKILL.md` operational flows, `setup_tryon.py` infrastructure bootstrapping, catalog classifier mechanics, and Cloud Run deployment packaging, see [Retail: Virtual Try-On](#7.1).

Sources: `plugins/retail/README.md`, `plugins/retail/plugin.json`, `plugins/retail/skills/virtual-tryon/README.md`.

---

## 7.2 Retail: Product Search

The `retail-product-search` skill implements semantic and hybrid e-commerce product catalog search powered by Vector Search 2.0 on the Gemini Enterprise Agent Platform, BigQuery, and `gemini-embedding-001` embeddings [plugins/retail/README.md:5](). It automates dataset schema validation, sample catalog ingestion (`assets/sample-products.csv`), vector collection setup (`scripts/setup.py`), and resource cleanup (`scripts/cleanup.py`) [plugins/retail/README.md:27](), [plugins/retail/skills/product-search/README.md:102-155]().

For detailed coverage of CSV schema levels, BigQuery ingestion pipelines, Vector Search index creation, and ADK agent runtime execution, see [Retail: Product Search](#7.2).

Sources: `plugins/retail/README.md`, `plugins/retail/plugin.json`, `plugins/retail/skills/product-search/README.md`.

---

# Page: Retail: Virtual Try-On

# Retail: Virtual Try-On

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/python/retail-product-search/manifest.yaml](contrib/python/retail-product-search/manifest.yaml)
- [contrib/python/retail-virtual-tryon/manifest.yaml](contrib/python/retail-virtual-tryon/manifest.yaml)
- [plugins/README.md](plugins/README.md)
- [plugins/retail/Makefile](plugins/retail/Makefile)
- [plugins/retail/README.md](plugins/retail/README.md)
- [plugins/retail/plugin.json](plugins/retail/plugin.json)
- [plugins/retail/skills/product-search/README.md](plugins/retail/skills/product-search/README.md)
- [plugins/retail/skills/virtual-tryon/README.md](plugins/retail/skills/virtual-tryon/README.md)
- [plugins/retail/skills/virtual-tryon/scripts/scan_catalog.py](plugins/retail/skills/virtual-tryon/scripts/scan_catalog.py)
- [plugins/retail/skills/virtual-tryon/scripts/server.py](plugins/retail/skills/virtual-tryon/scripts/server.py)

</details>



This page details the "Retail: Virtual Try-On" skill, located at `plugins/retail/skills/virtual-tryon/` [plugins/retail/README.md:28-28](). This skill provides a virtual try-on agent using Gemini image generation for various product categories, including clothing, eyewear, jewelry, cosmetics, and footwear [plugins/retail/README.md:6](). It incorporates a pre-flight product-cutout classifier (`scan_catalog.py`) [plugins/retail/README.md:28]() and configurable safety levels [plugins/retail/skills/virtual-tryon/README.md:3](). The skill supports both local sandbox testing (`server.py`) [plugins/retail/skills/virtual-tryon/README.md:92-93]() and deployment to Google Cloud Run via `export_app.py` [plugins/retail/skills/virtual-tryon/README.md:114-116]().

Sources:
* [plugins/retail/README.md]()
* [plugins/retail/skills/virtual-tryon/README.md]()

## Skill Definition and Metadata

The core definition of the Virtual Try-On skill is found in the Agent Plugins v1.0.0 specification structure (`plugin.json` [plugins/retail/plugin.json:1-26](), `SKILL.md`, and `manifest.yaml`).

The `SKILL.md` file serves as the conversational agent guide, outlining the interaction flow, setup modes, and execution rules. It defines two primary modes:
*   **Mode A: Deployed Try-On Agent**: For scenarios where the setup is already complete, the agent directly responds to try-on queries [plugins/retail/skills/virtual-tryon/README.md:65-72]().
*   **Mode B: First-time Setup**: For fresh invocations, the agent presents a Q-MODE menu to guide the user through initial configuration [plugins/retail/skills/virtual-tryon/README.md:90-94]().

The companion standalone deployable agent manifest at `contrib/python/retail-virtual-tryon/manifest.yaml` [contrib/python/retail-virtual-tryon/manifest.yaml:1-49]() provides structured metadata about the deployable counterpart, including its type (`standalone`), status (`active`), language (`python`), description, license, architecture details (single agent, non-stateful, external datasources), dependencies (`google-adk`, `google-genai`, `fastapi`, `uvicorn`, `a2a-sdk`), services (`vertex-ai`, `cloud-storage`, `cloud-run`), ownership, and tags [contrib/python/retail-virtual-tryon/manifest.yaml:15-49]().

Sources:
* [plugins/retail/plugin.json]()
* [contrib/python/retail-virtual-tryon/manifest.yaml]()
* [plugins/retail/skills/virtual-tryon/README.md]()

## Setup and Configuration

The Virtual Try-On skill relies on several scripts for setup, configuration, and deployment. The primary configuration is managed through `design-spec.md` [plugins/retail/skills/virtual-tryon/README.md:10]().

### Q-MODE and `design-spec.md`

During the first-time setup (Q-MODE), the agent interactively collects user input and writes it into `assets/design-spec.md` [plugins/retail/skills/virtual-tryon/README.md:90-94](). This file acts as a central configuration for the skill. Key configurable parameters include:
*   `gcp_project_id`: Your Google Cloud project ID [plugins/retail/skills/virtual-tryon/README.md:128-129]()
*   `gcp_region`: The GCP region for Gemini image models and Veo [plugins/retail/skills/virtual-tryon/README.md:57-61]()
*   `tryon_mode`: Specifies whether to support image-only or image-and-video try-ons [plugins/retail/README.md:6]().
*   `tryon_model`: The Gemini image model to use (`flash` or `pro`) [plugins/retail/skills/virtual-tryon/README.md:159-162]().
*   `tryon_output_bucket`: GCS bucket for generated try-on outputs [plugins/retail/skills/virtual-tryon/README.md:152-153]()
*   `tryon_upload_bucket`: GCS bucket for ephemeral user photo uploads [plugins/retail/skills/virtual-tryon/README.md:152-153]()
*   `tryon_catalog_path`: Local folder or `gs://` URI containing product images [plugins/retail/skills/virtual-tryon/README.md:148-150]()
*   `tryon_catalog_upload`: Boolean indicating whether to upload the local catalog to GCS [plugins/retail/skills/virtual-tryon/README.md:148-150]()

### `setup_tryon.py` and GCP Resource Provisioning

The `scripts/setup_tryon.py` script orchestrates GCP resource provisioning [plugins/retail/skills/virtual-tryon/README.md:57-58](). This script performs the following actions:
1.  **Enables Required APIs**: Activates `run.googleapis.com`, `cloudbuild.googleapis.com`, `aiplatform.googleapis.com`, and `storage.googleapis.com` [plugins/retail/skills/virtual-tryon/README.md:57-61]().
2.  **Creates GCS Buckets**: Creates the output and upload buckets if they do not exist [plugins/retail/skills/virtual-tryon/README.md:152-153]().
3.  **Sets Service Account Permissions**: Grants `roles/aiplatform.user` and `roles/storage.objectAdmin` to the runtime service account [plugins/retail/skills/virtual-tryon/README.md:152-153]().
4.  **Verifies Model Access**: Checks if the specified Gemini image models and Veo models (`veo-3.1-generate-001`) are accessible in the project [plugins/retail/skills/virtual-tryon/README.md:59-61]().
5.  **Prepares Catalog**: If the catalog path is a local directory, it uploads catalog images to GCS and generates the `catalog.json` manifest [plugins/retail/skills/virtual-tryon/README.md:148-150]().

Sources:
* [plugins/retail/skills/virtual-tryon/README.md]()

### Diagram: Setup and Configuration Flow

```mermaid
graph TD
    A["User Interaction"] --> B["Q-MODE Interview"]
    B -- "User Answers" --> C["design-spec.md"]
    C -- "Read Config" --> D["scripts/setup.py"]
    D -- "Write .env" --> E[".env file"]
    D -- "Invoke" --> F["scripts/setup_tryon.py"]
    F -- "Enable APIs" --> G["GCP APIs"]
    F -- "Create Buckets" --> H["GCS Buckets"]
    F -- "Set IAM" --> I["GCP IAM"]
    F -- "Verify Models" --> J["Gemini/Veo Models"]
    F -- "Upload Catalog" --> H
    F -- "Generate catalog.json" --> H
    E -- "Loaded by" --> K["scripts/config.py"]
    K -- "Used by" --> L["server.py and tryon_processor.py"]

    subgraph "Workspace"
        C
        E
    end

    subgraph "GCP"
        G
        H
        I
        J
    end
```
Title: "Virtual Try-On Setup and Configuration Flow"
Sources:
* [plugins/retail/skills/virtual-tryon/README.md]()

## Local Sandbox (`server.py`) and Catalog Classifier (`scan_catalog.py`)

The local sandbox environment allows for testing the virtual try-on functionality via a FastAPI server (`scripts/server.py`) [plugins/retail/skills/virtual-tryon/scripts/server.py:15-47]().

### FastAPI Sandbox Server (`server.py`)
The FastAPI server exposes endpoints to inspect the product catalog (`/api/catalog`), proxy media streams securely from GCS (`/api/media`), and execute try-on inference (`/api/tryon`) [plugins/retail/skills/virtual-tryon/scripts/server.py:91-196](). It resolves the Google Cloud project via environment variables or Application Default Credentials (`_resolve_project()`) [plugins/retail/skills/virtual-tryon/scripts/server.py:59-74]().

### Catalog Indexer and Classifier (`scan_catalog.py`)
The `scripts/scan_catalog.py` utility scans local directories or GCS URIs for product images [plugins/retail/skills/virtual-tryon/scripts/scan_catalog.py:16-21](). It uses **Gemini 2.5 Flash / Gemini 3.5 Flash** to automatically classify product categories (Clothing, Eyewear, Jewelry, Footwear, Other) and generate clean 1-sentence descriptions (`ProductAnalysis` schema) [plugins/retail/skills/virtual-tryon/scripts/scan_catalog.py:45-52, 138-151](). It caches results into a `catalog.json` manifest to prevent redundant model calls [plugins/retail/skills/virtual-tryon/scripts/scan_catalog.py:95-111]().

Sources:
* [plugins/retail/skills/virtual-tryon/scripts/server.py]()
* [plugins/retail/skills/virtual-tryon/scripts/scan_catalog.py]()

### Diagram: Local Sandbox Architecture

```mermaid
graph TD
    A["User Browser"] -- "HTTP Requests" --> B["scripts/server.py (FastAPI)"]
    B -- "Load Config" --> C["scripts/config.py"]
    C -- "Reads from" --> D[".env file"]
    B -- "Try-On Request" --> E["scripts/tryon_processor.py"]
    E -- "Image Generation" --> F["Gemini Image Models"]
    E -- "Video Generation" --> G["Veo Model"]
    E -- "Catalog Scan" --> H["scripts/scan_catalog.py"]
    H -- "Classifies via" --> F
    E -- "Store Outputs" --> I["GCS Output Bucket"]
    B -- "Proxy Stream" --> I

    subgraph "Local Sandbox"
        B
        C
        D
        E
        H
    end

    subgraph "GCP Services"
        F
        G
        I
    end
```
Title: "Virtual Try-On Local Sandbox Architecture"
Sources:
* [plugins/retail/skills/virtual-tryon/scripts/server.py]()
* [plugins/retail/skills/virtual-tryon/scripts/scan_catalog.py]()

## Packaging and Deployment to Cloud Run (`export_app.py`)

The skill provides a mechanism to export the sandbox application as a standalone, containerized web application suitable for deployment to Google Cloud Run [plugins/retail/skills/virtual-tryon/README.md:114-121]().

### `export_app.py` Functionality
The `scripts/export_app.py` script performs the following steps:
1.  **Loads Configuration**: Reads `design-spec.md` to get project ID, region, bucket names, and export directory [plugins/retail/skills/virtual-tryon/README.md:128-131]().
2.  **Exports Assets & Refactors Scripts**: Copies backend modules, rewrites imports for a flat layout, and prepares the UI structure [plugins/retail/skills/virtual-tryon/README.md:116-121]().
3.  **Generates Deployment Files**: Renders `Dockerfile`, `cloudbuild.yaml`, and `deploy_cloudrun.sh` with environment configuration baked in, generating a clean containerized package [plugins/retail/skills/virtual-tryon/README.md:116-121]().

Sources:
* [plugins/retail/skills/virtual-tryon/README.md]()

## Model Tiers and Capabilities

The Virtual Try-On workflow integrates advanced Google Cloud generative models:
*   **Gemini Image Models**: Supports `gemini-2.5-flash-image` (default, high-volume and cost-sensitive) and `gemini-2.5-pro-image` (luxury and editorial tier) [plugins/retail/skills/virtual-tryon/README.md:159-162]().
*   **Veo (`veo-3.1-generate-001`)**: Generates 360° catwalk video animations from generated try-on still images [plugins/retail/README.md:59-61]().
*   **Gemini Text/Vision Models**: Powers catalog scanning, classification, and conversational agent reasoning (`gemini-3.5-flash`) [plugins/retail/skills/virtual-tryon/README.md:59-61]().

Sources:
* [plugins/retail/skills/virtual-tryon/README.md]()

---

# Page: Retail: Product Search

# Retail: Product Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contrib/python/retail-product-search/manifest.yaml](contrib/python/retail-product-search/manifest.yaml)
- [contrib/python/retail-virtual-tryon/manifest.yaml](contrib/python/retail-virtual-tryon/manifest.yaml)
- [plugins/README.md](plugins/README.md)
- [plugins/retail/Makefile](plugins/retail/Makefile)
- [plugins/retail/README.md](plugins/retail/README.md)
- [plugins/retail/plugin.json](plugins/retail/plugin.json)
- [plugins/retail/skills/product-search/README.md](plugins/retail/skills/product-search/README.md)
- [plugins/retail/skills/virtual-tryon/README.md](plugins/retail/skills/virtual-tryon/README.md)

</details>



## Purpose and Scope
This page details the technical implementation, data ingestion pipelines, resource lifecycle management, ADK agent runtimes, and skill packaging for the **Retail: Product Search** vertical. This solution provides automated product catalog ingestion into BigQuery and Vertex AI Vector Search 2.0, robust schema validation across multiple field tiers (`Basic`, `Standard`, `Extended`, `Full`), semantic embedding generation via `gemini-embedding-001`, and comprehensive cloud resource cleanup routines.

---

## 1. Data Ingestion Architecture & Pipeline

The product search ingestion engine bridges raw flat files (CSV, JSON, JSONL) from local disks or Google Cloud Storage (GCS) into structured BigQuery tables and vector-indexed Vertex AI Search collections. 

The pipeline consists of two primary script-driven stages:
1. **BigQuery Ingestion (`ingest_bigquery.py`)**: Parses CSV/JSON sources, validates mandatory product fields, enforces types, and loads data into BigQuery tables using defined schema definitions `[skills/retail/product-search/scripts/ingest_bigquery.py:67-77]()`.
2. **Vertex AI Vector Search Ingestion (`ingest_vertex_search.py`)**: Queries BigQuery for raw catalog records, constructs automated embedding templates, defines dynamic JSON schemas, and provisions Vector Search 2.0 collections with native multi-field embedding models `[skills/retail/product-search/scripts/ingest_vertex_search.py:54-81]()`.

### Diagram: Ingestion Data Flow and Code Mapping

```mermaid
graph TD
    DataSource["RawCSVOrJSONFiles"] -->|load_from_csv_or_json| LoadBigQuery[ingest_bigquery.py]
    LoadBigQuery -->|validate_product_and_convert_types| BQTable["BigQueryTable"]
    BQTable -->|fetch_products| LoadVector[ingest_vertex_search.py]
    LoadVector -->|get_data_schema_and_build_text_template| CreateColl["create_collection_if_needed"]
    CreateColl -->|batch_insert| VectorColl["VectorSearchCollection"]

    classDef default font-family:sans-serif;
```
**Sources:** `skills/retail/product-search/scripts/ingest_bigquery.py:1-201()`, `skills/retail/product-search/scripts/ingest_vertex_search.py:1-198()`

---

## 2. BigQuery Catalog Loader (`ingest_bigquery.py`) & Schema Levels

The BigQuery loader standardizes product data before insertion. It guarantees schema compliance for critical commercial attributes (`product_id`, `name`, `price`, `description`) while supporting configurable field tiers (`Basic`, `Standard`, `Extended`, `Full`).

### Key Functions and Validation Logic

* **`validate_product(product, row_num)`**: Iterates over `REQUIRED_FIELDS`, verifying presence and type correctness (`price` and `stock` casting checks) `[skills/retail/product-search/scripts/ingest_bigquery.py:80-111]()`.
* **`convert_types(product)`**: Transforms raw string values (common in CSV inputs) into appropriate numeric types (`FLOAT64` for price/rating, `INT64` for stock) while preserving string identifiers `[skills/retail/product-search/scripts/ingest_bigquery.py:114-146]()`.
* **`load_from_csv(source)`** & **`load_from_json(source)`**: Inspects whether the source string is a GCS URI (`gs://`) or a local filesystem path, downloads blob/file content via `google.cloud.storage`, parses rows, and invokes validation and typing logic `[skills/retail/product-search/scripts/ingest_bigquery.py:149-201]()`.

**Sources:** `skills/retail/product-search/scripts/ingest_bigquery.py:60-201()`

---

## 3. Vertex AI Vector Search 2.0 Ingestion (`ingest_vertex_search.py`)

To power natural language semantic product searches, catalog data stored in BigQuery must be synchronized into a Vertex AI Vector Search 2.0 collection. 

### Key Functions and Embedding Configuration

* **`fetch_products(project_id, dataset_id, table_id)`**: Executes a BigQuery query client operation to pull the entire catalog dictionary list `[skills/retail/product-search/scripts/ingest_vertex_search.py:84-106]()`.
* **`build_text_template(embedding_fields)`**: Constructs a pipe-delimited string template used by the collection for automated vector embedding generation `[skills/retail/product-search/scripts/ingest_vertex_search.py:109-123()`].
* **`get_data_schema(products)`**: Inspects sampled records to build a JSON-Schema compatible object property definition mapping fields to expected primitive types (`string`, `number`, `integer`) `[skills/retail/product-search/scripts/ingest_vertex_search.py:126-148]()`.
* **`create_collection_if_needed(...)`**: Interacts with `vectorsearch.VectorSearchServiceClient` to provision collections with specified embedding dimensions (defaulting to `768` for models like `gemini-embedding-001`) with idempotency check on `AlreadyExists` `[skills/retail/product-search/scripts/ingest_vertex_search.py:151-182()`].

**Sources:** `skills/retail/product-search/scripts/ingest_vertex_search.py:54-198()`

---

## 4. Resource Cleanup Mechanics (`cleanup.py`)

When experimenting with or tearing down the product search skill, GCP resources (BigQuery datasets and Vector Search 2.0 collections) must be systematically purged. The `cleanup.py` script provides dry-run capabilities, precise resource filtering, and recursive data object draining.

### Diagram: Cleanup Execution Flow

```mermaid
graph TD
    CLI["python_scripts_cleanup_py"] --> LoadConfig["_setup_utils_load_config"]
    LoadConfig --> Choice{ResourceType}
    Choice -->|bigquery| DelBQ["delete_bigquery"]
    Choice -->|vectorsearch| DelVS["delete_vectorsearch_collection"]
    DelVS --> Drain["_drain_data_objects"]
    Drain --> SearchAPI["DataObjectSearchServiceClient"]
    Drain --> BatchDel["DataObjectServiceClient"]

    classDef default font-family:sans-serif;
```
**Sources:** `skills/retail/product-search/scripts/cleanup.py:1-184()`

### Key Cleanup Routines

* **`delete_bigquery(project_id, dataset_id, dry_run)`**: Verifies dataset existence using `bigquery.Client`, logs actions during dry-runs, or executes dataset removal `[skills/retail/product-search/scripts/cleanup.py:67-109]()`.
* **`_drain_data_objects(collection_path)`**: Queries objects iteratively in batches of 100 via `vectorsearch.DataObjectSearchServiceClient` and deletes them using `vectorsearch.DataObjectServiceClient` before collection deletion `[skills/retail/product-search/scripts/cleanup.py:111-177()`].

**Sources:** `skills/retail/product-search/scripts/cleanup.py:36-184()`

---

## 5. ADK Agent Runtime & Skill Packaging

The product search capability is packaged both as an agent plugin (`plugins/retail/skills/product-search/`) and as a standalone deployable cloud agent (`contrib/python/retail-product-search/`) [plugins/retail/README.md:15-20]().

### Diagram: Natural Language Space to Code Entity Space (Skill Setup & Runtime)

```mermaid
graph TD
    Prompt["UserPromptOrQMode"] --> Skill["SKILL.md"]
    Skill --> SetupScript["scripts_setup.py"]
    SetupScript --> BQIngest["ingest_bigquery.py"]
    SetupScript --> VSIngest["ingest_vertex_search.py"]
    SetupScript --> AdkWeb["adk_web_runtime"]
    AdkWeb --> LocalUI["LocalWebUI_Port8765"]

    classDef default font-family:sans-serif;
```
**Sources:** `plugins/retail/skills/product-search/README.md:90-98()`, `plugins/retail/README.md:27-28()`

### Standalone Manifest Architecture
The standalone counterpart under `contrib/python/retail-product-search/manifest.yaml` declares its multi-service integration, library dependencies (`google-adk`, `google-cloud-bigquery`, `google-cloud-vectorsearch`, `google-genai`), and standalone deployable configuration targeting Vertex AI Agent Engine, Gemini Enterprise, and Cloud Run [contrib/python/retail-product-search/manifest.yaml:15-40]().

**Sources:** `contrib/python/retail-product-search/manifest.yaml:1-51()`, `plugins/retail/README.md:1-112()`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/policy.yml](.github/policy.yml)
- [contrib/python/retail-product-search/manifest.yaml](contrib/python/retail-product-search/manifest.yaml)
- [contrib/python/retail-virtual-tryon/manifest.yaml](contrib/python/retail-virtual-tryon/manifest.yaml)
- [docs/recipe-checklist.md](docs/recipe-checklist.md)
- [docs/recipe-handbook/README.md](docs/recipe-handbook/README.md)
- [docs/recipe-handbook/anatomy.md](docs/recipe-handbook/anatomy.md)
- [docs/recipe-handbook/manifest.md](docs/recipe-handbook/manifest.md)
- [docs/recipe-handbook/skills-catalog.md](docs/recipe-handbook/skills-catalog.md)
- [docs/recipe-handbook/troubleshooting.md](docs/recipe-handbook/troubleshooting.md)
- [plugins/README.md](plugins/README.md)
- [plugins/retail/Makefile](plugins/retail/Makefile)
- [plugins/retail/README.md](plugins/retail/README.md)
- [plugins/retail/plugin.json](plugins/retail/plugin.json)
- [plugins/retail/skills/product-search/README.md](plugins/retail/skills/product-search/README.md)
- [plugins/retail/skills/virtual-tryon/README.md](plugins/retail/skills/virtual-tryon/README.md)
- [tools/tests/test_validate_manifest.py](tools/tests/test_validate_manifest.py)
- [tools/tests/test_validate_structure.py](tools/tests/test_validate_structure.py)
- [tools/validate_manifest.py](tools/validate_manifest.py)
- [tools/validate_structure.py](tools/validate_structure.py)

</details>



## Purpose and Scope

This glossary defines repository-specific terms, concepts, architectures, and automation primitives used throughout the **adk-recipes** repository. Each entry provides technical implementation details, data flow roles, and concrete code pointers to assist developers, maintainers, and automated tooling.

---

## Term Definitions and Code Pointers

### Recipe
A self-contained agent pattern or end-to-end assistant example demonstrating how to build applications using the Agent Development Kit (ADK).
- **Location:** Resides under `core/`, `contrib/`, or `plugins/` [docs/recipe-handbook/anatomy.md:9-17]().
- **Structure:** Requires a `manifest.yaml`, `README.md`, and language-specific dependency files [docs/recipe-handbook/anatomy.md:21-30]().
- **Sources:** `docs/recipe-handbook/README.md:59-61](), [.github/policy.yml:24-26]()`

### Core / Contrib / Plugins
- **`core/`:** Curated canonical recipes maintained directly by core engineering, adhering to strict size and architectural standards.
- **`contrib/`:** Community-contributed recipes with vertical or specialized use cases, requiring container deployability.
- **`plugins/`:** Packaged industry solutions complying with the Agent Plugins v1.0.0 specification (`plugin.json` + nested `skills/<name>/SKILL.md`) or legacy vertical layouts.
- **Sources:** [.github/policy.yml:27-41](), [plugins/README.md:3-17]()

### Repo Skill vs Plugin Skill
- **Repo Skill:** Internal assistant instructions located under `.agents/skills/` that scaffold, validate, align, and test recipes during development. Never shipped to end users [docs/recipe-handbook/skills-catalog.md:3-12]().
- **Plugin Skill:** Domain-specific solution packages shipped to users under `plugins/` (e.g., `plugins/retail/skills/product-search/`) that provision cloud infrastructure and generate application workspaces [plugins/README.md:8-13]().
- **Sources:** [docs/recipe-handbook/skills-catalog.md:3-12](), [plugins/README.md:8-13]()

### manifest.yaml
Declarative metadata configuration file found at the root of every recipe and plugin container.
- **Schema Validation:** Validated against JSON schema via [tools/validate_manifest.py]() and `.github/schemas/manifest-schema.json`.
- **Fields:** Declares `type`, `status`, `language`, `description`, `deployable`, and `ownership` (`team`, `poc`).
- **Sources:** [docs/recipe-handbook/manifest.md:3-40](), [tools/validate_manifest.py:1-40]()

### ADK (Agent Development Kit)
The core SDK framework providing abstractions for agent loops, model calls, sessions, memory, and tool integration across Python, Go, Java, Kotlin, and TypeScript.
- **Sources:** [docs/recipe-handbook/README.md:59-61](), [docs/recipe-checklist.md:68-88]()

### A2A (Agent-to-Agent)
Communication protocol and message routing framework enabling sub-agents and orchestrators to exchange structured messages and streaming UI components.
- **Implementation:** Realized in serving layer modules like `app_utils/a2a.py`.
- **Sources:** [.agents/skills/make-python-recipe-deployable/resources/templates/app_utils/a2a.py]()

### MCP (Model Context Protocol / Multi-Channel Platform)
Standardized protocol and framework connecting agents to external data sources, SaaS platforms, and specialized toolsets.
- **Sources:** [plugins/retail/README.md:5-7]()

### MCP Toolbox
A packaged collection of pre-configured tools defined in YAML (`tools.yaml`) that expose databases, APIs, and search interfaces to agents.
- **Sources:** [plugins/retail/README.md:25-27]()

### reasoning_engine_adapter
A serving layer module (`reasoning_engine_adapter.py`) that bridges the ADK agent runtime (`AdkApp`) with HTTP REST endpoints and streaming adapters.
- **Sources:** [docs/recipe-handbook/skills-catalog.md:154-161]()

### AdkApp
The primary application class representing a deployable ADK agent container. Encapsulates agent configurations, model bindings, and event hooks.
- **Sources:** [docs/recipe-handbook/skills-catalog.md:154-170]()

### Agent Engine
The cloud runtime environment (Vertex AI Agent Engine / Gemini Enterprise) responsible for executing conversational loops, parallel subagents, memory compaction, and guardrail evaluation.
- **Sources:** [plugins/retail/README.md:16-20]()

### Deployable / Containerized Outcomes
Recipes configured with a root `Dockerfile`, `deployable: true` in `manifest.yaml`, and serving dependencies, allowing them to be packaged into container images and published to Cloud Run or Agent Engine.
- **Sources:** [docs/recipe-handbook/troubleshooting.md:110-128]()

### Gates
Automated validation checks (structural, manifest, readmes, container builds) enforced by GitHub Actions workflows to govern pull request merges and deployments.
- **Sources:** [.github/policy.yml:21-45](), [docs/recipe-checklist.md:122-151]()

### Frozen Paths
Retired repository directories (e.g., `python/agents/`) that prohibit new additions or modifications, enforced by [tools/check_frozen_paths.py]().
- **Sources:** [.github/policy.yml:84-110]()

### Suppression Entry
Configuration entries in `.github/dependabot.yml` designed to suppress noisy or breaking dependency update pull requests for locked ecosystems.
- **Sources:** [.github/policy.yml:1-10]()

### Orphan Dependabot PR
Stale dependency update pull requests lacking active reviewer interaction, automatically detected and closed by housekeeping scripts like [.github/scripts/close_orphan_dependabot_prs.py]().
- **Sources:** [.github/scripts/close_orphan_dependabot_prs.py]()

### Runnability Test
Automated smoke test (`tests/test_runnability.py`) that imports a recipe's agent module and asserts `root_agent is not None`, verifying dependency resolution without requiring live credentials.
- **Sources:** [docs/recipe-handbook/skills-catalog.md:141-153]()

### WIF (Workload Identity Federation)
Secure authentication mechanism allowing CI/CD workflows and containerized agents to impersonate Google Cloud service accounts without committing static key files.
- **Sources:** [.github/workflows/recipe-docker-build.yml]()

### agy CLI (Agents CLI)
The recommended command-line interface tool (`uvx google-agents-cli`) used for scaffolding, configuring, and executing ADK agent workflows locally.
- **Sources:** [plugins/README.md:3-13]()

### Triage Label
Metadata labels applied automatically or manually to GitHub issues and pull requests to drive AI routing and prioritization workflows.
- **Sources:** [.github/workflows/4.3-AI-issue-triage.yml]()

### Canary Escalation Ladder
A multi-tier alerting and issue escalation mechanism triggered when canary recipe validation pipelines fail consecutively across builds.
- **Sources:** [.github/workflows/recipe-canary.yml]()

### CI Fault vs Recipe Failure
Distinction made in CI reporting between an infrastructure/runner outage (CI fault) and an actual regression or bug introduced inside a recipe's code or dependencies (recipe failure).
- **Sources:** [docs/recipe-handbook/troubleshooting.md:72-74]()

### Context Budget
The enforced token or context window size allocation assigned to a recipe or subagent, managed via throttling, prompt compression, and memory adapters.
- **Sources:** [docs/recipe-handbook/anatomy.md:41-48]()

### Delegate / Subagent
Modular worker agents orchestrated by a primary harness agent to handle specific sub-tasks (e.g., web research, query generation) via asynchronous calls or A2A messaging.
- **Sources:** [docs/recipe-handbook/skills-catalog.md:154-165]()

### Guardrails
Safety, classification, and circuit-breaker mechanisms integrated into agent loops to halt runaway iterations, enforce permission boundaries, and block unsafe commands.
- **Sources:** [docs/recipe-handbook/anatomy.md:84-95]()

### Evalset
A benchmark suite of test cases, evaluation prompts, and expected outputs defined in `EVAL.yaml` files used to measure agent performance and quality.
- **Sources:** [plugins/retail/README.md:27-29]()

### Q-MODE
The interactive conversational configuration protocol used by plugin skills to query developers (Quick vs Full modes) for GCP project IDs, dataset settings, and catalog presets.
- **Sources:** [plugins/retail/skills/virtual-tryon/README.md:90-94]()

### Insight Status
Telemetry and observability state categorization used by monitoring agents (like AQuA) to track, deduplicate, and report production anomaly insights.
- **Sources:** [plugins/retail/README.md:25-29]()

---

## Architecture Bridges

### Diagram 1: Natural Language Concepts to Code Entities Bridge

```mermaid
flowchart TD
  NLEval[""Evalset (EVAL.yaml)""] -->|Benchmarked by| EvalYaml[""skills/<vertical>/EVAL.yaml""]
  NLRecipe[""Recipe (Concept)""] -->|Implements Core| CoreRecipe[""core/<lang>/<recipe>/""]
  NLRecipe -->|Implements Contrib| ContribRecipe[""contrib/<lang>/<recipe>/""]
  NLManifest[""manifest.yaml""] -->|Validates Schema| ManifestFile[""manifest.yaml""]
  ManifestFile -->|Checked by| ValidateManifest[""tools/validate_manifest.py""]
  NLRepoSkill[""Repo Skill""] -->|Automates via| AgentSkill["".agents/skills/<skill>/SKILL.md""]
  NLAdapter[""Reasoning Engine Adapter""] -->|Wraps AdkApp| AdapterPy[""app_utils/reasoning_engine_adapter.py""]
  NLApp[""AdkApp Instance""] -->|Exposed via| FastAPIApp[""fast_api_app.py""]
  
  classDef codeEntity fill:#none,stroke:#333,stroke-width:1px;
  class CoreRecipe,ContribRecipe,ManifestFile,ValidateManifest,AgentSkill,AdapterPy,FastAPIApp,EvalYaml codeEntity;
```
Sources: [tools/validate_manifest.py:1-45](), [docs/recipe-handbook/skills-catalog.md:3-12](), [docs/recipe-handbook/anatomy.md:9-25]()

### Diagram 2: CI/CD Automation and Governance Entity Bridge

```mermaid
flowchart TD
  NLGates[""Gates & Validation""] -->|Enforced in| PolicyFile["".github/policy.yml""]
  PolicyFile -->|Parsed by| LoadPolicy["".github/scripts/load_policy.py""]
  NLFrozen[""Frozen Paths""] -->|Checked by| CheckFrozen[""tools/check_frozen_paths.py""]
  NLOrphan[""Orphan Dependabot PR""] -->|Closed by| CloseOrphan["".github/scripts/close_orphan_dependabot_prs.py""]
  NLCanary[""Canary Escalation""] -->|Managed in| CanaryWorkflow["".github/workflows/recipe-canary.yml""]
  NLSupression[""Suppression Entry""] -->|Configured in| DependabotConfig["".github/dependabot.yml""]

  classDef codeEntity fill:#none,stroke:#333,stroke-width:1px;
  class PolicyFile,LoadPolicy,CheckFrozen,CloseOrphan,CanaryWorkflow,DependabotConfig codeEntity;
```
Sources: [.github/policy.yml:1-110](), [.github/workflows/recipe-canary.yml:1-30](), [.github/dependabot.yml:1-50]()