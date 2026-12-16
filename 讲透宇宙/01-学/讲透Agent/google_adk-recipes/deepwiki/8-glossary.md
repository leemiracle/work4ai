<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-recipes · page 8 Glossary · fetched 2026-11-13 -->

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