# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [HANDOFF.md](HANDOFF.md)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [README.zh-CN.md](README.zh-CN.md)
- [TASKS.md](TASKS.md)
- [docs/superleads-common-commands.md](docs/superleads-common-commands.md)
- [evals/run_evals.py](evals/run_evals.py)
- [meta/decision-log.md](meta/decision-log.md)

</details>



Superleads is a foreign-trade customer discovery and market research Skill Suite packaged as an evidence-backed plugin for Claude Code, Codex, and Hermes [.codex-plugin/plugin.json:1-4] [README.md:1-7]. Designed for B2B sales teams, export manufacturers, and trade specialists, the system provides structured capabilities to discover prospective overseas buyers, perform single-entity due diligence, and analyze product outbound market requirements [README.md:5-7] [README.en.md:5-7]. 

The core architecture operates under a strict evidence-boundary philosophy: raw search snippets are treated purely as discovery clues rather than verified facts, and every downstream claim or entity resolution must maintain traceable lineage back to opened and captured sources [README.md:33-38] [meta/decision-log.md:54-58]. Superleads supports three distinct business routes: bulk customer development, customer background research, and product outbound market analysis [meta/decision-log.md:3-8] [README.en.md:16-23].

## System Architecture and Code Mapping

User intent expressed in natural language is classified into concrete business routes and mapped onto execution state schemas and validation gates [TASKS.md:3-9]. The following diagram illustrates the flow from natural language intake to core code entities.

```mermaid
graph TD
    Title["Figure 1: Natural Language Intake to Code Entity Mapping"]
    NL["UserNaturalLanguageInput"] -->|"Classify Intake"| RouteScript["scripts/route_superleads_intake.py"]
    RouteScript -->|"Bulk Route"| BulkMode["bulk_customer_development"]
    RouteScript -->|"Background Route"| BackMode["customer_background_research"]
    RouteScript -->|"Market Route"| MarketMode["product_outbound_market_analysis"]
    BulkMode --> RunSchema["shared/schemas/run.json"]
    BackMode --> RunSchema
    MarketMode --> MarketSchema["shared/schemas/product-market-analysis.json"]
    RunSchema --> Preflight["scripts/preflight_capabilities.py"]
    MarketSchema --> Compiler["scripts/compile_product_market_evidence.py"]
```
Sources: `scripts/route_superleads_intake.py`, `shared/schemas/run.json`, `shared/schemas/product-market-analysis.json`, `scripts/preflight_capabilities.py`, `scripts/compile_product_market_evidence.py`

## Repository Layout

The repository is structured into isolated functional domains separating skill contracts, core runtime logic, validation scripts, evaluation fixtures, and authoritative specifications [.codex-plugin/plugin.json:17-17] [TASKS.md:50-56]:

- `skills/`: Agent skill contracts and entry prompt definitions (`using-superleads`, `researching-customer-background`, `analyzing-product-outbound-market`).
- `shared/`: Shared schemas (`shared/schemas/`), reference examples (`shared/references/`), and structural policies.
- `scripts/`: Executable runtime tools for capability preflight (`scripts/preflight_capabilities.py`), input prechecks (`scripts/precheck_superleads_uat_input.py`), evidence compilation (`scripts/compile_product_market_evidence.py`), and Markdown/workbook exporters (`scripts/export_superleads_markdown.py`, `scripts/export_workbook.py`).
- `evals/`: Test harnesses (`evals/run_evals.py`), behavioural cases, and verification suites.
- `spec/`: Authoritative markdown specification slices (1–36) governing data models, boundary rules, and execution contracts.
- `plugins/`: Lean runtime distribution packages built automatically for marketplace deployment [TASKS.md:50-56].

The build and packaging architecture ensures that only necessary runtime files are bundled into distribution targets, verified by automated distribution tests.

```mermaid
graph TD
    Title["Figure 2: Lean Runtime Package Build and Distribution Pipeline"]
    RootFiles["RootRepositoryFiles"] -->|"Build Package"| BuildScript["scripts/build_superleads_plugin_package.py"]
    BuildScript --> LeanPkg["dist/superleads"]
    LeanPkg -->|"Verify Integrity"| CheckScript["scripts/check_superleads_plugin_distribution.py"]
    CheckScript --> Marketplace["MarketplaceManifests"]
    Marketplace --> HostCache["HostRuntimeCache"]
```
Sources: `scripts/build_superleads_plugin_package.py`, `scripts/check_superleads_plugin_distribution.py`, `.claude-plugin/marketplace.json`

## Child Pages

For detailed technical documentation on specific subsystems, consult the following child pages:

- [Installation and Distribution](#1.1) — Marketplace manifests (`.claude-plugin`, `.codex-plugin`, `.agents/plugins`), install/update commands per host, Windows considerations, `requirements.txt`, and the lean runtime package under `plugins/superleads` built by `scripts/build_superleads_plugin_package.py` and verified by `scripts/check_superleads_plugin_distribution.py` [TASKS.md:50-56] [.claude-plugin/marketplace.json:1-18].
- [Repository Map and Conventions](#1.2) — Mirroring root sources into plugins, roles of `shared/references` versus `shared/internal-stages` and `shared/policies`, specification slices, `meta/decision-log.md`, `HANDOFF.md`/`TASKS.md` workflows, and versioning discipline [meta/decision-log.md:1-113] [TASKS.md:1-56].

Sources: `CHANGELOG.md`, `TASKS.md`, `HANDOFF.md`, `.codex-plugin/plugin.json`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `meta/decision-log.md`, `README.md`, `docs/superleads-common-commands.md`, `evals/run_evals.py`

---

# Page: Installation and Distribution

# Installation and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [CHANGELOG.md](CHANGELOG.md)
- [INSTALL-WINDOWS.md](INSTALL-WINDOWS.md)
- [docs/INSTALL-AND-UPDATE.en.md](docs/INSTALL-AND-UPDATE.en.md)
- [docs/INSTALL-AND-UPDATE.md](docs/INSTALL-AND-UPDATE.md)
- [evals/run_superleads_plugin_distribution_evals.py](evals/run_superleads_plugin_distribution_evals.py)
- [plugins/superleads/.claude-plugin/plugin.json](plugins/superleads/.claude-plugin/plugin.json)
- [plugins/superleads/.codex-plugin/plugin.json](plugins/superleads/.codex-plugin/plugin.json)
- [plugins/superleads/scripts/route_superleads_intake.py](plugins/superleads/scripts/route_superleads_intake.py)
- [requirements.txt](requirements.txt)
- [scripts/build_superleads_plugin_package.py](scripts/build_superleads_plugin_package.py)
- [scripts/check_superleads_plugin_distribution.py](scripts/check_superleads_plugin_distribution.py)
- [shared/policies/platform-adapters.md](shared/policies/platform-adapters.md)
- [shared/policies/tool-capability-policy.md](shared/policies/tool-capability-policy.md)
- [tests/test_superleads_plugin_distribution.py](tests/test_superleads_plugin_distribution.py)

</details>



## Purpose and Scope

This section covers the technical mechanisms for packaging, distributing, installing, and verifying the Superleads Skill Suite across supported host environments (Claude Code, Codex CLI/App, ChatGPT Desktop, and Hermes). It details marketplace manifests (`.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, and marketplace registries), platform-specific command-line procedures, Windows deployment guidelines (`INSTALL-WINDOWS.md`), Python dependency requirements (`requirements.txt`), and the lean runtime package structure under `plugins/superleads/` as constructed by `scripts/build_superleads_plugin_package.py` and audited by `scripts/check_superleads_plugin_distribution.py`.

Sources: `docs/INSTALL-AND-UPDATE.md`, `INSTALL-WINDOWS.md`, `scripts/check_superleads_plugin_distribution.py`

---

## Marketplace Manifests and Registration Architecture

Superleads uses host-neutral and host-specific plugin manifests to declare its identity, version, licensing, skills inventory, and capability exposures. The repository maintains standard manifests for Claude Code and Codex CLI under their respective configuration directories, alongside marketplace aggregation files.

```mermaid
graph TD
    subgraph Natural_Language_Space ["Natural Language Space"]
        A["Marketplace Registration"] --> B["Plugin Installation"]
        B --> C["Skill Discovery"]
    end

    subgraph Code_Entity_Space ["Code Entity Space"]
        D[".codex-plugin/plugin.json"] -->|Declares| E["superleads@fleix"]
        F[".claude-plugin/plugin.json"] -->|Declares| E
        G[".claude-plugin/marketplace.json"] -->|PointsTo| H["plugins/superleads"]
        I["check_superleads_plugin_distribution.py"] -->|Validates| H
    end

    Natural_Language_Space -.-> Code_Entity_Space
```
*Diagram 1: Natural language marketplace concepts mapped to plugin manifest files and distribution verification scripts.*

Sources: `.codex-plugin/plugin.json`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `scripts/check_superleads_plugin_distribution.py`

The Codex manifest defines the metadata, keyword taxonomy, and UI capabilities (`Research`, `Files`, `Write`) for the plugin [,.codex-plugin/plugin.json:1-39]():

```json
{
  "name": "superleads",
  "version": "0.3.3",
  "description": "Foreign-trade customer discovery Skill Suite with public signals and optional deep verification.",
  "license": "PolyForm-Noncommercial-1.0.0",
  "skills": "./skills/"
}
```

Sources: `.codex-plugin/plugin.json`, `.claude-plugin/plugin.json`

---

## Host-Specific Installation and Update Commands

Superleads is distributed via the official GitHub marketplace `fleixweb/superleads` under the plugin identifier `superleads@fleix` [.docs/INSTALL-AND-UPDATE.md:7-8](). Depending on the host runtime, specific CLI workflows govern installation, updates, and migration from legacy distributions.

### Claude Code
Claude Code manages plugins through marketplace addition followed by explicit installation [docs/INSTALL-AND-UPDATE.md:20-28]():
```bash
claude plugin marketplace add fleixweb/superleads
claude plugin install superleads@fleix
claude plugin list
```
Updates are applied via `claude plugin update superleads@fleix` [docs/INSTALL-AND-UPDATE.md:30-34](); Claude Code requires an application restart to reload modified skill files [docs/INSTALL-AND-UPDATE.md:36-36]().

### Codex CLI and Codex App
Codex CLI requires explicit ref specification when adding market sources, followed by plugin installation and marketplace verification [docs/INSTALL-AND-UPDATE.md:41-46]():
```bash
codex plugin marketplace add fleixweb/superleads --ref master
codex plugin add superleads@fleix
codex plugin list --marketplace fleix
```
To upgrade, the marketplace must be refreshed prior to re-adding the plugin [docs/INSTALL-AND-UPDATE.md:50-54]():
```bash
codex plugin marketplace upgrade fleix
codex plugin add superleads@fleix
```

### Hermes
Hermes functions as a multi-skill directory container rather than an isolated Python plugin [docs/INSTALL-AND-UPDATE.md:148-151](). It clones the repository directly into the local skill hierarchy [docs/INSTALL-AND-UPDATE.md:154-157]():
```bash
git clone https://github.com/fleixweb/superleads.git ~/.hermes/skills/superleads
hermes skills list --source local
```

Sources: `docs/INSTALL-AND-UPDATE.md`

---

## Windows Deployment Notes

Windows environments require careful separation between transmission archives, stable marketplace source directories, and internal plugin caches. Users must unpack the distribution archive into a dedicated marketplace root rather than supplying the raw `.zip` file to Codex commands [INSTALL-WINDOWS.md:1-25]().

```mermaid
graph TD
    A["Distribution ZIP File"] -->|Unpack| B["Marketplace Root Directory"]
    B -->|codex_plugin_marketplace_add| C["Codex Marketplace Cache"]
    C -->|codex_plugin_add| D["superleads@fleix Runtime"]
    
    subgraph Windows_Host ["Windows Environment"]
        B
        C
        D
    end
```
*Diagram 2: Windows directory resolution and marketplace staging workflow.*

Sources: `INSTALL-WINDOWS.md`

### PowerShell Installation Procedure
To register and install Superleads on Windows PowerShell [INSTALL-WINDOWS.md:68-95]():
```powershell
$MarketplaceRoot = "$env:USERPROFILE\CodexMarketplaces\fleix-superleads\superleads-fleix-marketplace-0.2.7"
codex plugin marketplace add "$MarketplaceRoot"
codex plugin add superleads@fleix
codex plugin remove superleads@personal
```
If a legacy personal installation exists under `superleads@personal`, it must be explicitly removed to prevent skill conflicts [INSTALL-WINDOWS.md:105-112]().

Sources: `INSTALL-WINDOWS.md`

---

## Requirements.txt and Zero-Config Runtime Fallbacks

Superleads operates under a strict **no-script delivery contract** where Python scripts act as optional performance accelerators rather than absolute prerequisites [shared/policies/tool-capability-policy.md:7-10](). 

| Dependency State | Behavior | User-Visible Notice / Marker |
|---|---|---|
| **Zero Python / No Dependencies** | Core rules execute via natural language prompt guidance; CSV/Markdown generation falls back to built-in routines. | `本环境未运行确定性校验` [docs/INSTALL-AND-UPDATE.md:63-68]() |
| **Python with `jsonschema` / `referencing`** | Deterministic graph validation runs fully. | Standard validated output. |
| **Missing `openpyxl` during XLSX request** | Workbook export falls back to UTF-8-SIG CSV (`--format auto`). | UTF-8 CSV delivery; explicit `--format xlsx` raises a hard error if unfulfilled [docs/INSTALL-AND-UPDATE.md:98-110](). |

### Maintainer Environment Setup
For maintainers running deterministic validation scripts, dependencies must be isolated within a virtual environment [docs/INSTALL-AND-UPDATE.md:70-79]() without polluting global interpreter paths:
```bash
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Sources: `docs/INSTALL-AND-UPDATE.md`, `shared/policies/tool-capability-policy.md`

---

## Lean Runtime Package and Distribution Verification

The official GitHub marketplace points exclusively to the tracked lean runtime package located at `plugins/superleads/` [docs/INSTALL-AND-UPDATE.md:102-103](). This directory strips away unit tests, evaluation suites, CI workflows, and development history while retaining essential manifest structures, skills, and validation scripts.

```mermaid
graph TD
    A["Source Repository Root"] -->|build_superleads_plugin_package.py| B["plugins/superleads Directory"]
    B -->|check_superleads_plugin_distribution.py| C["Distribution Verification Gate"]
    C -->|Success| D["GitHub Marketplace Release"]
    C -->|Failure| E["Build Aborted / Drift Detected"]
```
*Diagram 3: Data flow for lean package construction and distribution verification.*

Sources: `docs/INSTALL-AND-UPDATE.md`, `scripts/check_superleads_plugin_distribution.py`

### Build and Verification Commands
Publishers and maintainers must verify package integrity before committing or releasing [docs/INSTALL-AND-UPDATE.md:105-109]():
```bash
python3 scripts/build_superleads_plugin_package.py --output plugins/superleads --format json
python3 scripts/check_superleads_plugin_distribution.py --plugin-root plugins/superleads --source-root . --runtime-package --format json
git diff --exit-code -- plugins/superleads
```
The verification script `scripts/check_superleads_plugin_distribution.py` scans installed `SKILL.md` files for relative references (`../../scripts`, `../../spec`, `../../shared`), asserts that all pointed assets exist within the root [scripts/check_superleads_plugin_distribution.py:64-105](), and rejects forbidden runtime top-level paths (such as `.git`, `evals`, `tests`, `tmp`, and hook directories) when the `--runtime-package` flag is set [scripts/check_superleads_plugin_distribution.py:140-150]().

Sources: `docs/INSTALL-AND-UPDATE.md`, `scripts/check_superleads_plugin_distribution.py`

---

# Page: Repository Map and Conventions

# Repository Map and Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.version-bump.json](.version-bump.json)
- [CHANGELOG.md](CHANGELOG.md)
- [HANDOFF.md](HANDOFF.md)
- [LICENSE](LICENSE)
- [NOTICE](NOTICE)
- [TASKS.md](TASKS.md)
- [docs/superleads-common-commands.md](docs/superleads-common-commands.md)
- [evals/run_evals.py](evals/run_evals.py)
- [meta/decision-log.md](meta/decision-log.md)
- [meta/open-questions.md](meta/open-questions.md)
- [shared/references/rule-ownership.md](shared/references/rule-ownership.md)
- [spec/33-superleads-open-world-authority-source-model-slice-ad.md](spec/33-superleads-open-world-authority-source-model-slice-ad.md)

</details>



## Purpose and Scope

This page defines the architectural layout, directory boundaries, specification layers, engineering workflows, and release disciplines of the Superleads codebase (`https://github.com/fleixweb/superleads`). It details how source components mirror into the runtime distribution package, the separation of concerns across shared directories (`shared/schemas`, `shared/policies`, `shared/references`), the authoritative contract layers (`spec/`), architectural decision records (`meta/decision-log.md`), task handoff protocols (`HANDOFF.md`, `TASKS.md`), and versioning/changelog enforcement.

Sources: [CHANGELOG.md:1-6](), [TASKS.md:1-2](), [shared/references/rule-ownership.md:1-16]()

---

## 1. Repository Layout and Runtime Mirroring

The repository maintains a development structure containing tests, evaluations, historical records, and documentation alongside runtime execution code. Host platforms (such as Claude Code, Codex, and Hermes) require a lean runtime package installed under `plugins/superleads`. 

The mirroring process is automated by `scripts/build_superleads_plugin_package.py` and validated by `scripts/check_superleads_plugin_distribution.py`. The build script packages only production-required assets while explicitly excluding development artifacts, test fixtures, documentation, bytecode, and temporary working directories.

### Diagram: Natural Language to Code Entity Space — Plugin Build & Mirroring Architecture

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Development Workspace Root"] -->| "Build Lean Plugin Package" | B["Runtime Plugin Distribution"]
        B -->| "Marketplace Installation" | C["Host Plugin Cache"]
    end

    subgraph "Code Entity Space"
        D["scripts/build_superleads_plugin_package.py"] -->|"Copies manifest, hooks, skills, scripts, shared, spec"| E["dist/superleads/"]
        F["scripts/check_superleads_plugin_distribution.py"] -->|"Validates relative imports & excludes tmp/ evals/ tests/"| E
        E -->|"Symlink / Marketplace Install"| G[".codex/plugins/cache/fleix/superleads/"]
    end

    A -.-> D
    B -.-> E
    C -.-> G
```

Sources: [TASKS.md:50-56](), [HANDOFF.md:52-58](), [docs/superleads-common-commands.md:79-88]()

---

## 2. Shared Directory Boundaries (`schemas`, `policies`, `references`)

Superleads enforces strict rule ownership to prevent implementation drift across skills, scripts, and runtime engines. Rule ownership is defined in `shared/references/rule-ownership.md`, establishing an authority hierarchy across layers.

### Diagram: Natural Language to Code Entity Space — Rule Ownership Hierarchy

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Product Scope & Compatibility"] -->| "Governance" | B["Business Semantics & Boundaries"]
        B -->| "Runtime Enforcement" | C["Deterministic Constraints & Data Shapes"]
    end

    subgraph "Code Entity Space"
        D["SUPERLEADS_DEVELOPMENT_SPEC.md"] -->| "References" | E["shared/policies/ & shared/references/"]
        E -->| "Imports & Validates" | F["scripts/validate_research_graph.py"]
        E -->| "Validates Schemas" | G["shared/schemas/"]
        H["skills/"] -->| "Routes Requests" | F
    end

    A -.-> D
    B -.-> E
    C -.-> F
    C -.-> G
```

### Directory Roles

- **`shared/schemas/`**: Defines the data shapes, required fields, unique identifiers, allowed status values, and object relationship topologies (e.g., research graph, product market analysis graph, runs, plans, briefs) [shared/references/rule-ownership.md:10]().
- **`shared/policies/` and `shared/references/`**: Governs business semantics, weak-evidence handling, relevance meanings, public-signal interpretations, source boundaries, and export presentation. This includes key contracts like `shared/references/no-script-delivery-contract.md`, `shared/references/bulk-customer-development-l1-template.md`, and `shared/references/bulk-customer-development-l2-template.md` [shared/references/rule-ownership.md:11]().
- **`scripts/`**: Implements deterministic hard constraints (e.g., search summaries cannot be promoted to facts without observation, guessed contacts are blocked, source-restricted rows are excluded) [shared/references/rule-ownership.md:9]().

Sources: [shared/references/rule-ownership.md:1-32]()

---

## 3. Authoritative Specifications (`spec/` Slices)

The `spec/` directory houses the authoritative design records and requirement slices that precede code implementation. These slices prevent feature creep, unbounded assumptions, and unauthorized evidence promotion.

- **Product Market Analysis Slices (Slices 10–24, 29)**: Define output matrices, workbook contracts, evidence boundary rules, orchestration models, data schemas, source packs, and runbooks for the market research route [meta/decision-log.md:39-119]().
- **Superleads Kernel Slices (Slices 25–36)**: Slices covering user-visible contracts, markdown delivery formatting, corroboration records, freshness windows (`spec/32-superleads-freshness-code-slice-ac.md`), authority identification models (`spec/33-superleads-open-world-authority-source-model-slice-ad.md`), status mappings, and route boundaries.

Sources: [meta/decision-log.md:39-119](), [spec/33-superleads-open-world-authority-source-model-slice-ad.md:1-18]()

---

## 4. Architectural Decision Tracking (`meta/decision-log.md`)

The `meta/decision-log.md` file records architectural decisions, rationale, and downstream consequences before code changes are committed. Key historical decisions logged include:
- Establishing product outbound market analysis as an independent route separate from customer discovery [meta/decision-log.md:3-8]().
- Adopting open-world product attributes and conditional regulatory trigger models instead of fixed consumer电商 taxonomies [meta/decision-log.md:9-13]().
- Splitting trade geographic premises into export declaration country, country of origin, actual departure origin/port, and destination country/port [meta/decision-log.md:14-18]().
- Enforcing strict negative assertions and tabular formatting over unverified value judgments or recommendations [meta/decision-log.md:19-23]().

Sources: [meta/decision-log.md:1-33]()

---

## 5. Workflow Discipline (`HANDOFF.md`, `TASKS.md`, and Testing)

Development and release workflows are documented in root tracking files:
- **`TASKS.md`**: Chronological record of completed engineering tasks, verification commands executed (such as `python3 -m unittest discover -s tests` and `python3 evals/run_evals.py --suite all`), and runtime package build verification counts [TASKS.md:1-89]().
- **`HANDOFF.md`**: Summarizes cross-session state handoffs, routing logic adjustments, preflight adapter ownership repairs, and release packaging guarantees [HANDOFF.md:1-60]().
- **Eval Harness Integration**: All changes must pass the evaluation suites orchestrated by `evals/run_evals.py`, ensuring zero regression across default, deep, and all eval test runs [evals/run_evals.py:1-40]().

Sources: [TASKS.md:1-15](), [HANDOFF.md:1-20](), [evals/run_evals.py:1-40]()

---

## 6. Versioning, Distribution, and `CHANGELOG` Discipline

Superleads adheres to Semantic Versioning (`SemVer`) and the *Keep a Changelog* specification [CHANGELOG.md:1-6](). 

### Version Alignment and Verification
Version strings must be synchronized across plugin manifests and marketplace definitions:
- `.codex-plugin/plugin.json` [.codex-plugin/plugin.json:1-3]()
- `.claude-plugin/plugin.json` [.claude-plugin/plugin.json:1-4]()
- `.claude-plugin/marketplace.json` [.claude-plugin/marketplace.json:1-12]()

Distribution compliance is enforced via `scripts/check_superleads_plugin_distribution.py`, which rejects unauthorized symlinks, bytecode, and missing core references. The changelog (`CHANGELOG.md`) documents notable changes categorized under Added, Changed, Compatibility, and Fixed [CHANGELOG.md:7-15]().

Sources: [CHANGELOG.md:1-15](), [.codex-plugin/plugin.json:1-4](), [.claude-plugin/ marketplace.json:1-12]()

---

# Page: Skills and Intake Routing

# Skills and Intake Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/behavioral/product-market-route-prompts.json](evals/behavioral/product-market-route-prompts.json)
- [evals/cases/superleads_route_cases.json](evals/cases/superleads_route_cases.json)
- [shared/references/route-map.md](shared/references/route-map.md)
- [shared/references/user-intake.md](shared/references/user-intake.md)
- [skills/analyzing-product-outbound-market/SKILL.md](skills/analyzing-product-outbound-market/SKILL.md)
- [skills/researching-customer-background/SKILL.md](skills/researching-customer-background/SKILL.md)
- [skills/using-superleads/SKILL.md](skills/using-superleads/SKILL.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the three user-facing skills and the intake classification system in Superleads. The runtime maps natural-language prompts to specific business routes, interaction modes, and execution playbooks before any operational tools or scripts are invoked.

Superleads exposes three core skills:
- **Bulk Customer Development**: Product keywords + target market + customer type [skills/using-superleads/SKILL.md:3-31]().
- **Single-Customer Background Research**: Single company website, domain, or name [skills/researching-customer-background/SKILL.md:2-3]().
- **Product Outbound Market Analysis**: Specified product entering a target country/region with compliance, tariff, or price requirements [skills/analyzing-product-outbound-market/SKILL.md:2-3]().

For detailed mechanics on intake classification, route maps, and task modes, see [Intake Classification and Route Map](#2.1). For details on skill contracts, playbook structures, and user guidance, see [Skill Playbooks and User Guidance](#2.2).

Sources:
- `skills/using-superleads/SKILL.md:1-48`
- `skills/researching-customer-background/SKILL.md:1-5`
- `skills/analyzing-product-outbound-market/SKILL.md:1-5`

---

## Intake and Routing Architecture

Natural-language intake undergoes a strict pre-business-routing classification step governed by `scripts/route_superleads_intake.py` and documented in `shared/references/route-map.md` [shared/references/route-map.md:1-4]() and `shared/references/user-intake.md:1-10` [shared/references/user-intake.md:1-10](). 

The classification layer determines whether an interaction is a static metadata query, a material triage task, a bounded discovery snapshot, or formal research [shared/references/route-map.md:1-4](). 

### Natural Language Space to Code Entity Space: Intake Routing

Title: Intake Classification Flow

```mermaid
graph TD
    UserPrompt[""User Natural Language Input""] --> Classifier[""classify() in route_superleads_intake.py""]
    Classifier --> Meta[""metadata mode: help/version/feedback""]
    Classifier --> Triage[""material_triage mode: 资料初审""]
    Classifier --> Snapshot[""discovery_snapshot mode: standard discovery""]
    Classifier --> Formal[""formal_research mode: deep/audit delivery""]
    
    Meta --> Skill1[""using-superleads (SKILL.md)""]
    Snapshot --> Skill1
    Snapshot --> Skill2[""researching-customer-background (SKILL.md)""]
    Snapshot --> Skill3[""analyzing-product-outbound-market (SKILL.md)""]
    Formal --> Skill2
    Formal --> Skill3
```

Sources:
- `shared/references/route-map.md:1-12`
- `shared/references/user-intake.md:1-15`
- `evals/cases/superleads_route_cases.json:1-30`

---

## Overview of the Three User-Facing Skills

Each skill operates under a dedicated directory structure and maintains a `SKILL.md` file that acts as its binding contract with the host agent framework (such as Claude Code, Codex, or Hermes).

### 1. Bulk Customer Development (`using-superleads`)
Handles requests combining product keywords, a target market, and customer types [skills/using-superleads/SKILL.md:2-3](). It manages candidate pool generation, business relevance status assignment, and iterative batch expansion [shared/references/route-map.md:5-12]().

### 2. Single-Customer Background Research (`researching-customer-background`)
Executes due diligence on a single specified entity across six coverage groups (A–F) without generating a bulk customer list [skills/researching-customer-background/SKILL.md:2-3, 80-133](). It tracks structural relationships, evidence skeletons, and suspected trade records [skills/researching-customer-backgroundv:63-151]().

### 3. Product Outbound Market Analysis (`analyzing-product-outbound-market`)
Analyzes objective trade parameters (prices, tariffs, compliance, logistics, and COO rules) for a specific product entering a target destination via `ProductMarketAnalysisGraph` [skills/analyzing-product-outbound-market/SKILL.md:2-3, 28]().

### Natural Language Space to Code Entity Space: Skill Delegation

Title: Skill Dispatch Mapping

```mermaid
graph TD
    RouteDecision[""Route Decision Engine""] --> RouteBulk[""bulk_customer_development""]
    RouteDecision --> RouteBack[""customer_background_research""]
    RouteDecision --> RouteMkt[""product_outbound_market_analysis""]
    
    RouteBulk --> S1[""skills/using-superleads/SKILL.md""]
    RouteBack --> S2[""skills/researching-customer-background/SKILL.md""]
    RouteMkt --> S3[""skills/analyzing-product-outbound-market/SKILL.md""]
    
    S1 --> RefBulk[""bulk-customer-development-l2-template.md""]
    S2 --> RefBack[""superleads-user-guidance.md""]
    S3 --> RefMkt[""product-outbound-market-intake.md""]
```

Sources:
- `skills/using-superleads/SKILL.md:1-5`
- `skills/researching-customer-background/SKILL.md:1-5`
- `skills/analyzing-product-outbound-market/SKILL.md:1-5`
- `shared/references/route-map.md:1-12`

---

## Child Page References

For in-depth technical specifications and code implementations, refer to the following child pages:
- **[Intake Classification and Route Map](#2.1)**: Covers `route_superleads_intake.py classify()`, task modes, composite task routing logic, and routing eval test suites.
- **[Skill Playbooks and User Guidance](#2.2)**: Covers `SKILL.md` contracts, `agents/openai.yaml` exposure, and static guidance strings in `superleads_user_guidance.py`.

Sources:
- `shared/references/route-map.md:1-40`
- `shared/references/user-intake.md:1-40`

---

# Page: Intake Classification and Route Map

# Intake Classification and Route Map

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/behavioral/product-market-route-prompts.json](evals/behavioral/product-market-route-prompts.json)
- [evals/cases/superleads_route_cases.json](evals/cases/superleads_route_cases.json)
- [evals/run_superleads_route_evals.py](evals/run_superleads_route_evals.py)
- [scripts/route_superleads_intake.py](scripts/route_superleads_intake.py)
- [scripts/superleads_execution_state.py](scripts/superleads_execution_state.py)
- [shared/references/bulk-execution-strategy.md](shared/references/bulk-execution-strategy.md)
- [shared/references/composite-task-routing.md](shared/references/composite-task-routing.md)
- [shared/references/default-discovery-reference.md](shared/references/default-discovery-reference.md)
- [shared/references/product-market-runtime.md](shared/references/product-market-runtime.md)
- [shared/references/route-map.md](shared/references/route-map.md)
- [shared/references/user-intake.md](shared/references/user-intake.md)
- [tests/test_superleads_execution_state.py](tests/test_superleads_execution_state.py)
- [tests/test_superleads_task_modes.py](tests/test_superleads_task_modes.py)

</details>



## Purpose and Scope

This page details the intake classification and routing architecture of Superleads, governed primarily by `scripts/route_superleads_intake.py` and supporting modules [scripts/route_superleads_intake.py:1-6](). It explains how natural-language user prompts are tokenized, evaluated against deterministic marker lists, classified into four distinct task modes (`metadata`, `material_triage`, `discovery_snapshot`, `formal_research`), routed to specific business domains, and verified through structured evaluation harnesses [shared/references/route-map.md:1-4]().

---

## 1. Intake Classification Architecture (`route_superleads_intake.py`)

The intake router acts as a deterministic guardrail before any operational research engine executes [scripts/route_superleads_intake.py:2-6](). It parses user prompts, detects language (`zh` or `en`), checks for metadata queries or help requests, and establishes the primary routing destination without creating unintended side effects [scripts/route_superleads_intake.py:16-24]().

The classification pipeline relies on extensive domain marker tuples defined in `scripts/route_superleads_intake.py`:
- `COUNTRY_HINTS`: Identifies geographic boundaries [scripts/route_superleads_intake.py:26-32]().
- `MARKET_TOPIC_MARKERS` and `MARKET_FACT_DOMAIN_MARKERS`: Detects product outbound market analysis intents, tariffs, regulations, and compliance queries [scripts/route_superleads_intake.py:33-48]().
- `CUSTOMER_DEVELOPMENT_MARKERS` and `CUSTOMER_TYPE_MARKERS`: Flags bulk lead discovery and target audience scopes [scripts/route_superleads_intake.py:49-65]().
- `BACKGROUND_MARKERS` and `SUBJECT_ANCHOR_MARKERS`: Triggers single-entity due diligence and company background research [scripts/route_superleads_intake.py:81-91]().

```mermaid
graph TD
    A["UserPrompt"] --> B["classify()"]
    B --> C["detect_language()"]
    B --> D["classify_task_mode()"]
    D --> E{"Interaction Mode"}
    E -->|Metadata| F["metadata_response()"]
    E -->|Material Triage| G["Material Triage Handler"]
    E -->|Discovery Snapshot| H["plan_composite_task()"]
    E -->|Formal Research| I["Formal Research Dispatcher"]
```
*Sources: [scripts/route_superleads_intake.py:9-24](), [shared/references/user-intake.md:3-8]()*

---

## 2. Task Modes and State Separation

Superleads enforces strict isolation between task modes to ensure that lightweight requests do not spawn heavy research runs or alter state graphs [shared/references/route-map.md:3-4]().

| Task Mode | Description | Operational Side Effects |
| :--- | :--- | :--- |
| `metadata` | Handles `@superleads`, help prompts, version inquiries, capability questions, and feedback entries [shared/references/user-intake.md:5-7](). | Side-effect-free; returns static responses with `operations: []` [shared/references/route-map.md:3-4](). |
| `material_triage` | User-visible as `资料初审` for material-only PDF, Excel/CSV, or screenshot requests [shared/references/route-map.md:3-4](). | Organizes supplied material without starting public research or creating a Run/Brief [shared/references/user-intake.md:7](). |
| `discovery_snapshot` | Ordinary bounded discovery mode for bulk customer development or rapid snapshots [shared/references/route-map.md:3-4](). | Executes query planning, candidate collection, and signal summarization within bounded limits. |
| `formal_research` | Triggered by explicit terms like `完整报告`, `正式开发名单`, `标准交付`, `深度背调`, or `联系人归属核验` [shared/references/route-map.md:3-4](). | Loads rigorous verification layers, full attestation requirements, and export pipelines. |

Sources: [shared/references/route-map.md:1-4](), [shared/references/user-intake.md:3-8]()

---

## 3. Composite Task Routing and Boundary Enforcement

When an intake prompt contains multiple distinct business objectives (e.g., analyzing market export requirements and subsequently finding buyers), the system establishes a parent composite task via `plan_composite_task()` without forcing the user to manually split requests [shared/references/composite-task-routing.md:1-4]().

```mermaid
graph TD
    A["CompositePrompt"] --> B["plan_composite_task()"]
    B --> C["SubTask_MarketAnalysis"]
    B --> D["SubTask_CustomerDiscovery"]
    C --> E["ProductMarketAnalysisGraph"]
    D --> F["DiscoveryCandidatePool"]
    C -.->|"Isolated Fact Domain"| D
```
*Sources: [scripts/route_superleads_intake.py:17](), [shared/references/composite-task-routing.md:1-11]()*

### Boundary Rules
- **Fact Isolation**: Sources or regulatory findings from a market analysis sub-task cannot automatically upgrade to customer identity facts or purchase intent in a discovery sub-task [shared/references/composite-task-routing.md:9-11]().
- **Explicit Negation**: If a user explicitly negates a route (e.g., "don't generate a customer list"), the router respects the negative constraint and restricts execution to the requested domain [shared/references/user-intake.md:25]().

Sources: [shared/references/composite-task-routing.md:1-11](), [shared/references/user-intake.md:23-26]()

---

## 4. Route Maps and User Intake References

The routing layer maps natural-language expressions to one of three core business routes [shared/references/route-map.md:1-10]().

```mermaid
graph TD
    A["UserIntakeInput"] --> B{Route Selector}
    B -->|Keyword / Scope Match| C["bulk_customer_development"]
    B -->|Single Company / Domain Anchor| D["customer_background_research"]
    B -->|Product + Target Market + Compliance| E["product_outbound_market_analysis"]
```
*Sources: [shared/references/route-map.md:1-10](), [shared/references/user-intake.md:9-25]()*

1. **Bulk Customer Development (`using-superleads`)**: Triggered when a product/service is paired with at least one scope axis (country, customer type, channel, keyword, or trade fair material) [shared/references/route-map.md:5-6](), [shared/references/user-intake.md:27-28]().
2. **Customer Background Research (`researching-customer-background`)**: Triggered by a specific company name, URL/domain, email, or material reference for single-entity due diligence [shared/references/route-map.md:7](), [shared/references/user-intake.md:34-35]().
3. **Product Outbound Market Analysis (`analyzing-product-outbound-market`)**: Triggered when a product and target country are provided alongside market trends, pricing, customs, tariffs, compliance, or logistics queries [shared/references/route-map.md:9](), [shared/references/user-intake.md:23-24]().

Sources: [shared/references/route-map.md:1-12](), [shared/references/user-intake.md:9-26]()

---

## 5. Route Evaluation Cases and Test Fixtures

Deterministic routing logic is continuously verified against suites of test cases defined in `evals/cases/superleads_route_cases.json` and behavioral prompts in `evals/behavioral/product-market-route-prompts.json` [evals/cases/superleads_route_cases.json:1-10](), [evals/behavioral/product-market-route-prompts.json:1-10]().

```json
{
  "name": "copyable market-analysis guide example has product identity",
  "text": "分析中国出口保温杯到越南的市场、公开价格和准入要求",
  "expected_route": "product_outbound_market_analysis",
  "expected_next_skill": "analyzing-product-outbound-market",
  "expected_interaction_mode": "discovery_snapshot",
  "response_must_contain": ["产品出海市场分析", "越南"]
}
```
*Sources: [evals/cases/superleads_route_cases.json:97-106]*

These test cases assert that:
- Bare invocations and metadata inquiries remain side-effect-free and output static help [evals/cases/superleads_route_cases.json:6-40]().
- Material-only prompts remain confined to triage [evals/cases/superleads_route_cases.json:55-66]().
- Business prompts correctly map to their respective skills without crossing contamination boundaries [evals/cases/superleads_route_cases.json:98-170](), [evals/behavioral/product-market-route-prompts.json:1-47]().

Sources: [evals/cases/superleads_route_cases.json:1-170](), [evals/behavioral/product-market-route-prompts.json:1-47]()

---

# Page: Skill Playbooks and User Guidance

# Skill Playbooks and User Guidance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/user_visible_outputs/customer_background_chillys.md](evals/user_visible_outputs/customer_background_chillys.md)
- [evals/user_visible_outputs/product_market_negated_guardrails_and_source_names.md](evals/user_visible_outputs/product_market_negated_guardrails_and_source_names.md)
- [evals/user_visible_outputs/product_market_xingheng_lifepo4_us.md](evals/user_visible_outputs/product_market_xingheng_lifepo4_us.md)
- [plugins/superleads/shared/references/superleads-user-guidance.md](plugins/superleads/shared/references/superleads-user-guidance.md)
- [scripts/superleads_task_modes.py](scripts/superleads_task_modes.py)
- [scripts/superleads_user_guidance.py](scripts/superleads_user_guidance.py)
- [shared/references/superleads-user-guidance.md](shared/references/superleads-user-guidance.md)
- [skills/analyzing-product-outbound-market/SKILL.md](skills/analyzing-product-outbound-market/SKILL.md)
- [skills/analyzing-product-outbound-market/agents/openai.yaml](skills/analyzing-product-outbound-market/agents/openai.yaml)
- [skills/researching-customer-background/SKILL.md](skills/researching-customer-background/SKILL.md)
- [skills/researching-customer-background/agents/openai.yaml](skills/researching-customer-background/agents/openai.yaml)
- [skills/using-superleads/SKILL.md](skills/using-superleads/SKILL.md)
- [skills/using-superleads/agents/openai.yaml](skills/using-superleads/agents/openai.yaml)
- [tests/test_superleads_user_guidance.py](tests/test_superleads_user_guidance.py)

</details>



## Purpose and Scope
This page details the technical architecture of Superleads skill playbooks (`SKILL.md`), agent exposure configurations (`openai.yaml`), programmatic user guidance rendering via `scripts/superleads_user_guidance.py`, intent classification in `scripts/superleads_task_modes.py`, and regression test coverage in `tests/test_superleads_user_guidance.py`. It establishes the precise boundaries between zero-tool static help responses, prompt routing, evidence limits, and terminal user delivery.

---

## 1. Skill Contracts (`SKILL.md`) and Agent Exposure (`agents/openai.yaml`)

Superleads exposes three core user-facing capabilities, each structured as an isolated skill directory containing a formal contract (`SKILL.md`) and an agent platform descriptor (`agents/openai.yaml`).

### Bulk Customer Discovery (`using-superleads`)
The `using-superleads` skill governs batch customer development workflows driven by product keywords, target markets, and customer types [skills/using-superleads/SKILL.md:1-4](). 
* **Bare Activation Contract**: When a user inputs `@` or `@superleads`, the model bypasses shell execution and returns a static, localized user guide (`<!-- superleads-user-visible-guide:zh:start -->` and `en`) [skills/using-superleads/SKILL.md:19-79]().
* **Execution Guardrails**: Requires a capability preflight check via `../../shared/references/no-script-delivery-contract.md` to establish artifact write paths (`session_artifact_dir` or workspace root) before entering formal execution [skills/using-superleads/SKILL.md:8-12]().
* **Agent Exposure**: Configured via `skills/using-superleads/agents/openai.yaml` to handle explicit batch requests while keeping bare activations tool-free.

### Single-Customer Background Research (`researching-customer-background`)
The `researching-customer-background` skill handles due diligence on a specific company, domain, brand, or contact artifact [skills/researching-customer-background/SKILL.md:1-4]().
* **Scope Boundary**: Explicitly separates single-company research from bulk lead discovery. Findings do not automatically upgrade into standard development lists [skills/researching-customer-background/SKILL.md:22-36]().
* **Coverage Groups**: Organizes investigation into six modular coverage groups (A–F: website/brand analysis, corporate hierarchy, operational signals, government/social records, import/trade records, and cross-verification) [skills/researching-customer-background/SKILL.md:78-133]().
* **Trade Record Extraction**: Defines the `suspected_trade_records` schema to capture partial search-snippet trade data without violating evidence boundaries [skills/researching-customer-background/SKILL.md:134-151]().

### Product Outbound Market Analysis (`analyzing-product-outbound-market`)
The `analyzing-product-outbound-market` skill provides objective market entry insights (tariffs, compliance, logistics, public prices) for a specific product and destination country [skills/analyzing-product-outbound-market/SKILL.md:1-4]().
* **Immutable Boundaries**: Operates strictly on `ProductMarketAnalysisGraph` primitives, prohibiting customer recommendations or speculative commercial guarantees [skills/analyzing-product-outbound-market/SKILL.md:26-35]().
* **Preflight & Gate Chain**: Requires capability checks via `../../scripts/preflight_capabilities.py` and downstream validation via `../../scripts/validate_product_market_analysis.py` and `../../scripts/audit_product_market_analysis.py` [skills/analyzing-product-outbound-market/SKILL.md:40-43]().

```mermaid
graph TD
    UserIntake["User Natural Language Intake"] --> TaskClassifier["classify_task_mode() in superleads_task_modes.py"]
    TaskClassifier -->|Metadata / Help| StaticHelp["static_help_response() in superleads_user_guidance.py"]
    TaskClassifier -->|Batch Request| UsingSuperleads["SKILL.md: using-superleads"]
    TaskClassifier -->|Single Company| BackgroundResearch["SKILL.md: researching-customer-background"]
    TaskClassifier -->|Market Entry| MarketAnalysis["SKILL.md: analyzing-product-outbound-market"]
    
    UsingSuperleads --> Preflight["preflight_capabilities.py"]
    BackgroundResearch --> EvidenceSkeleton["Evidence Skeleton (Source/Observation/Claim)"]
    MarketAnalysis --> ValidationGate["validate_product_market_analysis.py"]

    sub5["Code Entity Space"]
    sub5 -.-> TaskClassifier
    sub5 -.-> StaticHelp
    sub5 -.-> Preflight
    sub5 -.-> ValidationGate
```
*Sources: [skills/using-superleads/SKILL.md:1-188](), [skills/researching-customer-background/SKILL.md:1-168](), [skills/analyzing-product-outbound-market/SKILL.md:1-44](), [scripts/superleads_task_modes.py:206-215]()*

---

## 2. User Guidance Machinery and Content Model (`superleads_user_guidance.py`)

The file `scripts/superleads_user_guidance.py` serves as the single source of truth for programmatic user guidance, static help rendering, and terminal footer generation [scripts/superleads_user_guidance.py:1-63]().

### Content Model Architecture
The global dictionary `_GUIDE_CONTENT` stores localized text templates (supporting `zh` and `en`) [scripts/superleads_user_guidance.py:18-63](). It defines:
* **Identity Statement**: Core value proposition introduction [scripts/superleads_user_guidance.py:20]().
* **Entry Categories**: Input formats and examples for bulk discovery, background research, and market analysis [scripts/superleads_user_guidance.py:24-28]().
* **More Ways to Use**: Guidance for table exports, table enrichment, and contact verification [scripts/superleads_user_guidance.py:30-34]().
* **Evidence Boundaries**: Explicit constraints on data verification and decision-making [scripts/superleads_user_guidance.py:36]().
* **Terminal Safety Footers**: Mandatory support links and AI disclaimer warnings [scripts/superleads_user_guidance.py:37-39]().

```mermaid
graph TD
    GuideContent["_GUIDE_CONTENT Dictionary in superleads_user_guidance.py"] --> CompactRenderer["_compact_guide_lines()"]
    GuideContent --> FullRenderer["_guide_lines()"]
    GuideContent --> FooterAppender["_canonical_footer()"]
    
    CompactRenderer --> StaticHelp["static_help_response()"]
    FullRenderer --> DetailedHelp["Detailed Help Payload"]
    FooterAppender --> TerminalDelivery["Terminal User Delivery"]
    
    TerminalDelivery --> OutputValidator["validate_superleads_user_visible_output.py"]

    sub6["Code Entity Space"]
    sub6 -.-> GuideContent
    sub6 -.-> CompactRenderer
    sub6 -.-> FooterAppender
    sub6 -.-> OutputValidator
```
*Sources: [scripts/superleads_user_guidance.py:12-120](), [shared/references/superleads-user-guidance.md:1-18]()`

---

## 3. Static Help and Intent Resolution Logic (`superleads_task_modes.py`)

Intent classification and task routing are handled by `scripts/superleads_task_modes.py`, ensuring that help queries and metadata inspections are intercepted before any research tools are invoked [scripts/superleads_task_modes.py:1-215]().

### Key Functions and Data Structures
* **`TASK_MODES`**: Defines the four operational modes: `metadata`, `material_triage`, `discovery_snapshot`, and `formal_research` [scripts/superleads_task_modes.py:12-17]().
* **`classify_task_mode(text)`**: Inspects natural language input using regular expression patterns (`_CHINESE_HELP`, `_ENGLISH_HELP`, `_VERSION_REQUEST`, `_BUSINESS_MARKERS`) to route execution without reading external files or networks [scripts/superleads_task_modes.py:206-215]().
* **`is_explicit_update_request(text)`**: Detects requests to check for plugin updates or GitHub release versions [scripts/superleads_task_modes.py:154-161]().

| Task Mode | Trigger Condition | Operational Behavior |
| :--- | :--- | :--- |
| `metadata` | Bare activation (`@superleads`), help queries, version requests, status checks | Returns static help guidance; zero tool invocation [scripts/superleads_task_modes.py:174-188]() |
| `material_triage` | File uploads (PDF, XLSX, CSV, images) without business discovery prompts | Triages user-provided material without starting a full research graph [scripts/superleads_task_modes.py:191-203]() |
| `discovery_snapshot` | Standard product + market keyword queries | Executes standard bounded exploration yielding a candidate pool [scripts/superleads_task_modes.py:206-214]() |
| `formal_research` | Explicit requests for deep verification, formal reports, or contact ownership audits | Runs full validation chains and rigorous evidence audits [scripts/superleads_task_modes.py:210-211]() |

*Sources: [scripts/superleads_task_modes.py:12-215]()`

---

## 4. Skill Exposure and Regression Test Suite (`test_superleads_user_guidance.py`)

To prevent drift between markdown skill specifications and programmatic guidance, the test suite `tests/test_superleads_user_guidance.py` validates structural integrity and output formatting [tests/test_superleads_user_guidance.py:1-143]().

### Key Test Cases
* **`test_public_batch_entry_declares_bare_activation_before_research_references`**: Asserts that `using-superleads/SKILL.md` lists bare activation rules before executing complex workflow references [tests/test_superleads_user_guidance.py:31-42]().
* **`test_static_help_recognizes_supported_prompts`**: Verifies that localized help queries (e.g., "你能干嘛？", "How to use Superleads?") correctly return `first_use_guide` responses with `metadata` interaction modes [tests/test_superleads_user_guidance.py:43-71]().
* **`test_bare_skill_inlines_exact_compact_guidance_in_both_languages`**: Confirms that inline code blocks in `SKILL.md` precisely match the rendering output of `superleads_user_guidance._compact_guide_lines()` [tests/test_superleads_user_guidance.py:107-124]().
* **`test_detailed_help_projection_check_detects_content_model_drift`**: Detects any divergence between the Python guidance data model and inlined skill instructions [tests/test_superleads_user_guidance.py:125-143]().

*Sources: [tests/test_superleads_user_guidance.py:30-143]()`

---

# Page: Research Routes

# Research Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/advanced_gate_tests.py](evals/advanced_gate_tests.py)
- [evals/cases/customer_background_research_cases.json](evals/cases/customer_background_research_cases.json)
- [evals/cases/product_market_analysis_cases.json](evals/cases/product_market_analysis_cases.json)
- [evals/run_customer_background_research_evals.py](evals/run_customer_background_research_evals.py)
- [scripts/background_report.py](scripts/background_report.py)
- [scripts/export_product_market_workbook.py](scripts/export_product_market_workbook.py)
- [scripts/validate_product_market_analysis.py](scripts/validate_product_market_analysis.py)
- [shared/references/batch-discovery-execution.md](shared/references/batch-discovery-execution.md)
- [shared/references/using-superleads-formal-delivery.md](shared/references/using-superleads-formal-delivery.md)
- [shared/schemas/product-market-analysis.schema.json](shared/schemas/product-market-analysis.schema.json)
- [tests/test_superleads_skill_exposure.py](tests/test_superleads_skill_exposure.py)

</details>



## Purpose and Scope

The Superleads skill suite classifies natural-language foreign-trade inquiries into three core business routes. Each route governs a specific operational scope, evidence rigor, and output schema, ranging from multi-entity prospect discovery to single-entity due diligence and product-market compliance analysis. 

This page serves as a high-level overview of the three research routes. For granular implementation details, execution budgets, and validation rules, refer to the respective child pages:
- [Bulk Customer Development](#3.1)
- [Customer Background Research](#3.2)
- [Product Outbound Market Analysis](#3.3)

```mermaid
graph TD
    classDef default stroke:#000,fill:none,stroke-width:2px;
    
    Intake["User Intake Intent"] --> RouteMap["route_superleads_intake.py classify()"]
    
    RouteMap -->|Bulk Prospect Query| Bulk["Bulk Customer Development (L1/L2)"]
    RouteMap -->|Single Company Due Diligence| Background["Customer Background Research"]
    RouteMap -->|Trade / Tariff / Market Query| Market["Product Outbound Market Analysis"]

    Bulk --> R1["shared/references/batch-discovery-execution.md"]
    Background --> R2["evals/cases/customer_background_research_cases.json"]
    Market --> R3["scripts/validate_product_market_analysis.py"]

    class Intake,RouteMap,Bulk,Background,Market,R1,R2,R3 default;
```
*Sources: [shared/references/batch-discovery-execution.md:1-56](), [evals/cases/customer_background_research_cases.json:1-35](), [scripts/validate_product_market_analysis.py:1-40]() *

---

## 3.1 Bulk Customer Development

The Bulk Customer Development route handles multi-entity prospect discovery by product, keyword, and market scope. It operates across two primary tiers: an L1 fast candidate pool and an L2 standard development list [shared/references/batch-discovery-execution.md:57-125](). 

L1 delivers a lightweight candidate pool with bounded search operations, recording `business_relevance_status` and basic public links without performing exhaustive contact attribution [shared/references/batch-discovery-execution.md:57-71](). When upgraded to L2 (`深度核验` / `标准开发名单`), the engine enforces full-list contact intelligence collection, `UnassignedContactLead` tracking for ambiguous attribution, and interim batch delivery [shared/references/batch-discovery-execution.md:108-125]().

For detailed mechanics on candidate pool thresholds, interim batch budgets, L1/L2 templates, and execution state management, see [Bulk Customer Development](#3.1).

Sources: [shared/references/batch-discovery-execution.md:1-125]()

---

## 3.2 Customer Background Research

The Customer Background Research route executes single-entity due diligence, isolating investigations to a target company, brand, or domain without leaking unrelated bulk prospects [evals/cases/customer_background_research_cases.json:1-70](). 

The route organizes evidence around coverage groups (A through F) and the strict evidence skeleton (`Source`, `Observation`, `Claim`, `Entity`, `ContactPoint`) implemented in `scripts/background_report.py` [scripts/background_report.py:23-30](). It handles `suspected_trade_records` as conditional third-party data tables that require manual confirmation rather than raw factual claims [evals/cases/customer_background_research_cases.json:100-130]().

For detailed coverage group breakdowns, evidence skeleton rules, and evaluation test cases, see [Customer Background Research](#3.2).

```mermaid
graph TD
    classDef default stroke:#000,fill:none,stroke-width:2px;

    Target["Single-Entity Target"] --> Script["scripts/background_report.py"]
    Script --> Evidence["Evidence Skeleton (Source/Observation/Claim/Entity)"]
    Evidence --> Sheets["Background Sheets (客户一眼看懂, 关联方, 来源)"]
    Sheets --> Trade["suspected_trade_records (Conditional)"]

    class Target,Script,Evidence,Sheets,Trade default;
```
*Sources: [scripts/background_report.py:1-30](), [evals/cases/customer_background_research_cases.json:100-130]() *

Sources: [scripts/background_report.py:1-35](), [evals/cases/customer_background_research_cases.json:1-131]()

---

## 3.3 Product Outbound Market Analysis

The Product Outbound Market Analysis route evaluates cross-border trade premises, tariff schedules, certification requirements, and logistics constraints via `ProductMarketAnalysisGraph` [shared/schemas/product-market-analysis.schema.json:1-22](). 

The route utilizes `TradePremise` geopolitical roles, structured matrix sheets, and boundary validation scripts (`scripts/validate_product_market_analysis.py`) to block unauthorized evidence upgrades or value judgments [scripts/validate_product_market_analysis.py:1-10](). Workbook export is handled by `scripts/export_product_market_workbook.py` [scripts/export_product_market_workbook.py:1-10]().

For detailed source planning, evidence boundary rules (corroboration, freshness, authority, origin proof), matrix sheet specifications, and validation fixtures, see [Product Outbound Market Analysis](#3.3).

Sources: [shared/schemas/product-market-analysis.schema.json:1-22](), [scripts/validate_product_market_analysis.py:1-15](), [scripts/export_product_market_workbook.py:1-15]()

---

# Page: Bulk Customer Development

# Bulk Customer Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/superleads/shared/references/bulk-customer-development-l1-template.md](plugins/superleads/shared/references/bulk-customer-development-l1-template.md)
- [scripts/route_superleads_intake.py](scripts/route_superleads_intake.py)
- [scripts/superleads_execution_state.py](scripts/superleads_execution_state.py)
- [shared/references/batch-discovery-execution.md](shared/references/batch-discovery-execution.md)
- [shared/references/bulk-customer-development-l1-template.md](shared/references/bulk-customer-development-l1-template.md)
- [shared/references/bulk-customer-development-l2-template.md](shared/references/bulk-customer-development-l2-template.md)
- [shared/references/default-discovery-reference.md](shared/references/default-discovery-reference.md)
- [shared/references/using-superleads-formal-delivery.md](shared/references/using-superleads-formal-delivery.md)
- [tests/test_deep_verify_completeness.py](tests/test_deep_verify_completeness.py)
- [tests/test_superleads_execution_state.py](tests/test_superleads_execution_state.py)
- [tests/test_superleads_skill_exposure.py](tests/test_superleads_skill_exposure.py)
- [tests/test_superleads_task_modes.py](tests/test_superleads_task_modes.py)

</details>



This page details the implementation, routing logic, data structures, and execution boundaries for **Bulk Customer Development** within the Superleads plugin architecture. It covers the division between L1 Candidate Pools and L2 Standard Development Lists, business relevance classification, contact intelligence management (`UnassignedContactLead`, `ContactPoint`, `ContactClaim`), execution budgets, interim batch delivery, and Markdown rendering templates.

Sources: `[shared/references/batch-discovery-execution.md:1-25]`, `[shared/references/default-discovery-reference.md:1-25]()`

---

## 1. Scope and Route Architecture

Bulk customer development handles user prompts requesting lists of prospects, buyers, importers, or distributors by product and market parameters. Intake classification splits requests into either bounded discovery snapshots (`discovery_snapshot`) or formal deep-verification research (`formal_research`).

Sources: `[shared/references/batch-discovery-execution.md:24-56]`, `[shared/references/default-discovery-reference.md:14-24]()`

---

## 2. Natural Language Intake to Execution State Mapping

The system classifies natural language input into structured task modes before invoking execution state routines or search planning.

```mermaid
graph TD
  UserPrompt["UserNaturalLanguagePrompt"] --> IntakeRouter["route_superleads_intake.classify()"]
  IntakeRouter --> TaskClassifier["superleads_task_modes.classify_task_mode()"]
  TaskClassifier -->|discovery_snapshot| L1Pool["DefaultDiscoveryPool (L1)"]
  TaskClassifier -->|formal_research| L2Pool["StandardDevelopmentList (L2)"]
  L1Pool --> ExecState["superleads_execution_state.create_execution_state()"]
  L2Pool --> ExecState
```
Sources: `[scripts/route_superleads_intake.py:1-30]`, `[scripts/superleads_execution_state.py:143-158]()`, `[tests/test_superleads_task_modes.py:110-127]()`

Sources: `[scripts/route_superleads_intake.py:1-30]`, `[scripts/superleads_execution_state.py:143-158]`, `[tests/test_superleads_task_modes.py:110-127]()`

---

## 3. L1 Candidate Pool vs. L2 Standard Development List

Bulk customer development operates across two distinct delivery tiers:

*   **L1 Candidate Pool (`discovery_snapshot`)**: A fast, recall-oriented discovery mode targeting an initial batch of 10 candidates per run. It requires minimal entity structures and relies on observed public website sources, directory lists, and search results. Social media, maps, and trade summary signals are kept unverified unless explicitly requested.
*   **L2 Standard Development List (`formal_research`)**: Requires rigorous entity resolution, conflict-free domain/address matching, and mandatory collection of social, map, and third-party trade signals alongside contact intelligence attribution.

Sources: `[shared/references/batch-discovery-execution.md:57-126]`, `[shared/references/using-superleads-formal-delivery.md:44-62]()`

---

## 4. Business Relevance Status and Contact Management

Every candidate in a bulk list is assigned a mandatory `business_relevance_status`, chosen exclusively from five discrete states:

| Status | Usage Condition | Example Candidate |
| :--- | :--- | :--- |
| `directly_related` | Opened sources directly verify business alignment with the current search boundary. | `HydraTrade Supplies` |
| `possibly_related` | Directory, region, or product hints exist, but exact commercial relationship remains unconfirmed. | `Northshore Drinkware` |
| `insufficient_information` | Weak clues only (e.g., bare name in an exhibition list); observed signals must not be fabricated. | `Peak Bottle Co` |
| `identity_pending` | Name, domain, address, or trade records cannot be reliably resolved to a single entity. | `Summit Trading` |
| `explicitly_excluded_or_unrelated` | Explicit exclusion criteria observed (e.g., competing OEM manufacturer); retained in excluded list without silent deletion. | `Ironforge Manufacturing` |

Uncertain or unassigned contacts are captured using `UnassignedContactLead` records. Contact data extraction requires actual observation from opened-source Observations; guessing email formats is strictly prohibited. Contact attributes maintain three user-visible states: `ready`, `export_with_source_note`, and `needs_manual_association_review`.

Sources: `[shared/references/default-discovery-reference.md:51-70]`, `[shared/references/using-superleads-formal-delivery.md:63-87]()`

---

## 5. Execution Budgets and Interim Batch Delivery

To prevent unbounded scraping and tool call exhaustion, L2 runs enforce strict operation limits:

*   **Tool Call Bounds**: `max_tool_calls_per_run` defaults to `160` and is capped at a maximum of `240` (`[scripts/superleads_execution_state.py:28-30]()`). Only `search.web` and `source.open` count toward this allowance (`[scripts/superleads_execution_state.py:28]()`). File writing, validation, auditing, and internal script execution are excluded from the tool budget.
*   **Interim Batches**: Delivery is structured into interim batches. Every completed group of 3 candidates (`DEFAULT_INTERIM_DELIVERY_BATCH_SIZE = 3`) constitutes an immediate delivery boundary (`[scripts/superleads_execution_state.py:31]`, `[shared/references/batch-discovery-execution.md:120-125]()`).

Sources: `[scripts/superleads_execution_state.py:28-32]`, `[shared/references/batch-discovery-execution.md:120-125]()`

---

## 6. L1 to L2 Validation and Caching State Flow

The runtime execution engine coordinates caching, URL canonicalization, and phase transitions as candidates progress from discovery to verification.

```mermaid
graph TD
  L1Discovery["discovery_snapshot (L1)"] --> URLNorm["superleads_execution_state.normalize_run_url()"]
  URLNorm --> CacheCheck["superleads_execution_state.add_opened_source()"]
  CacheCheck -->|Cache Hit| ReuseSource["Reuse Cached Observation"]
  CacheCheck -->|Cache Miss| OpenSource["Execute source.open / search.web"]
  OpenSource --> InterimBoundary["Interim Batch Delivery (Every 3 Candidates)"]
  InterimBoundary --> L2Formal["formal_research (L2 Standard Development List)"]
```
Sources: `[scripts/superleads_execution_state.py:34-50]`, `[tests/test_superleads_execution_state.py:35-73]`, `[shared/references/batch-discovery-execution.md:120-125]()`

Sources: `[scripts/superleads_execution_state.py:34-50]`, `[tests/test_superleads_execution_state.py:35-73]`, `[shared/references/batch-discovery-execution.md:120-125]()`

---

## 7. Markdown Delivery Templates

When script-based workbook generation is bypassed or formatting templates are requested, outputs strictly adhere to canonical Markdown structures defined in the repository:

*   **L1 Template**: `shared/references/bulk-customer-development-l1-template.md` defines the structure for `initial_lead_list`, including mandatory sections such as `先把开发方向说清`, `发现候选池样表`, `联系方式汇总`, and conditional sections like `本轮搜索组合` and `尚未覆盖的组合（可继续）`.
*   **L2 Template**: `shared/references/bulk-customer-development-l2-template.md` defines the structure for `standard_development_list`, enforcing fixed table orders for `客户信息总表`, `联系方式汇总`, and `公开信息与待核查事项`.

Sources: `[shared/references/bulk-customer-development-l1-template.md:1-30]`, `[shared/references/bulk-customer-development-l2-template.md:1-18]()`

---

# Page: Customer Background Research

# Customer Background Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/advanced_gate_tests.py](evals/advanced_gate_tests.py)
- [evals/cases/customer_background_research_cases.json](evals/cases/customer_background_research_cases.json)
- [evals/fixtures/fail_customer_background_assessment_not_allowed.json](evals/fixtures/fail_customer_background_assessment_not_allowed.json)
- [evals/fixtures/fail_customer_background_manifest_not_allowed.json](evals/fixtures/fail_customer_background_manifest_not_allowed.json)
- [evals/fixtures/fail_customer_background_search_result_resolution.json](evals/fixtures/fail_customer_background_search_result_resolution.json)
- [evals/fixtures/pass_customer_background_ignores_unrelated_candidates.json](evals/fixtures/pass_customer_background_ignores_unrelated_candidates.json)
- [evals/fixtures/pass_customer_background_suspected_trade_records.json](evals/fixtures/pass_customer_background_suspected_trade_records.json)
- [evals/fixtures/pass_customer_background_unresolved_minimal.json](evals/fixtures/pass_customer_background_unresolved_minimal.json)
- [evals/run_customer_background_research_evals.py](evals/run_customer_background_research_evals.py)
- [evals/user_visible_outputs/pass_customer_background_multiple_artifacts.md](evals/user_visible_outputs/pass_customer_background_multiple_artifacts.md)
- [scripts/background_report.py](scripts/background_report.py)

</details>



## Purpose and Scope

This page documents **Section 3.2: Customer Background Research**, the single-entity due diligence engine within the Superleads Skill Suite. Unlike bulk customer discovery or outbound market analysis, this route (`customer_background_research`) focuses on deep, verified factual compilation for a single target organization or brand. 

The scope covers:
- The six report coverage groups (Groups A–F) mapping to specialized workbook sheets.
- The evidence skeleton comprising Sources, Observations, Claims, Entities, and ContactPoints.
- Conditional handling of third-party aggregated `suspected_trade_records`.
- Implementation details of `scripts/background_report.py` and its validation/projection logic.
- Automated evaluation suites and failure fixtures (`evals/cases/customer_background_research_cases.json`).

Sources: `scripts/background_report.py:1-30`, `evals/cases/customer_background_research_cases.json:1-15`

---

## 1. Coverage Groups A–F (The Background Sheets)

The customer background report structures single-entity findings into six distinct views (Coverage Groups A through F), implemented as workbook sheets and Markdown sections. These groups ensure clear separation between high-level summaries, structural relationships, public signals, contact points, gaps, and source provenance.

| Coverage Group | Workbook Sheet Name (Chinese) | Technical Focus & Content Rules |
| :--- | :--- | :--- |
| **Group A** | `客户一眼看懂` | Executive summary table ("At a Glance"): subject identity, core business signal, primary contact route, pending verification items, and status. |
| **Group B** | `客户、品牌与关联方` | Entity graph projection: legal entity of, brand of, branch of, or parent-subsidiary relationships mapped with confidence and formal support status. |
| **Group C** | `公开业务信号与待核验事项` | Verified public business signals extracted from official pages, registries, or documentation, separated from unverified assumptions. |
| **Group D** | `公开联系入口与关联依据` | Public contact channels (emails, contact forms, phone numbers) paired with their discovery source and operational boundary notes. |
| **Group E** | `待核验事项与来源限制` | Explicit gap registry: items needing manual audit, scope limitations, and explicit handling boundaries (e.g., "Do not state current procurement intent as fact"). |
| **Group F** | `信息从哪里来` | Source provenance audit table: maps every displayed observation back to its exact canonical URL, medium, observation date, and access status. |

Sources: `scripts/background_report.py:23-30`, `evals/user_visible_outputs/pass_customer_background_multiple_artifacts.md:1-51`

---

## 2. Evidence Skeleton and Data Flow

The background research engine operates strictly on a graph-based evidence hierarchy. The pipeline transforms raw target statements into a resolved subject target, validates observations against capability gates, and projects them into the background report structure without leaking bulk candidate records or unauthorized assessments.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserStatement: 'Customer Background for Chilly's'"] --> B["Brief: task_mode=customer_background_research"]
    end

    subgraph "CodeEntitySpace"
        B --> C["_current_background_context(graph)"]
        C --> D["BackgroundTarget: anchors & primary_subject_entity_id"]
        D --> E["_formal_observation(observation, sources)"]
        E --> F["_relationship_is_supported(relationship, entities, claims, observations, sources)"]
        F --> G["export_workbook.py --mode background"]
        G --> H["BACKGROUND_SHEETS (Groups A-F)"]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
```

Sources: `scripts/background_report.py:91-167`, `evals/fixtures/pass_customer_background_suspected_trade_records.json:1-135`

---

## 3. Evidence Skeleton Components

Single-entity due diligence enforces strict boundary checks on the five core graph entities:

1. **Source (`sources`)**: Represents an external or internal data container. For background research, search results (`medium == "search_result"`) are strictly blocked from serving as resolution evidence (`_formal_observation`).
2. **Observation (`observations`)**: Concrete execution records tied to capabilities (e.g., `source.open`). Must have verified access status (`ok`), HTTP 200 responses where applicable, and non-empty raw excerpts.
3. **Claim (`claims`)**: Assertions about product match, company identity, contact routes, or registration. Must be backed by a formal observation with a `supports` relation.
4. **Entity (`entities`)**: Structured representations of companies, brands, or subsidiaries connected via `entity_relationships`.
5. **ContactPoint (`contact_points`)**: Public communication routes bound to verified entities and source evidence.

Sources: `scripts/background_report.py:110-135`, `scripts/validate_research_graph.py:20-50`

---

## 4. Suspected Trade Records

When third-party trade aggregators provide import/export snippets, these cannot be asserted as official customs declarations. The background reporting engine handles `suspected_trade_records` under conditional compliance rules:

- Labeled clearly as third-party aggregators requiring manual verification (`疑似进出口记录（第三方聚合，待核实）`).
- Excluded from formal `ClaimEvidence` chains to prevent overclaiming trade volume.
- Rendered in conditional CSV sheets (`疑似进出口记录（第三方聚合，待核实）.csv`) and specialized workbook sections when present in the research graph.

Sources: `evals/cases/customer_background_research_cases.json:100-130`, `evals/fixtures/pass_customer_background_suspected_trade_records.json:1-50`

---

## 5. Implementation: `background_report.py`

`scripts/background_report.py` manages the generation of scoped, non-delivery views for customer background research. It isolates single-entity due diligence from bulk list generation.

### Key Internal Functions

- `_current_background_context(graph)`: Verifies that the graph contains an active `run` referencing a `brief` where `task_mode == "customer_background_research"` and `output_mode == "客户背调报告"` [scripts/background_report.py:91-107]().
- `_formal_observation(observation, sources)`: Validates that an observation originates from an allowed capability, is not blocked or derived from a search result summary, and possesses valid evidence scope [scripts/background_report.py:110-121]().
- `_claim_has_formal_support(...)`: Checks that a claim has supporting evidence linked to a valid formal observation [scripts/background_report.py:124-135]().
- `_relationship_is_supported(...)`: Ensures all entity relationships in Group B are backed by resolvable endpoints and formally supported claims/observations [scripts/background_report.py:138-167]().

```mermaid
graph TD
    subgraph "ValidationPipeline"
        I["Input ResearchGraph JSON"] --> J["_current_background_context"]
        J --> K{"Task Mode Valid?"}
        K -->|No| L["Critical Issue: background_export_task_mode_mismatch"]
        K -->|Yes| M["_formal_observation & _relationship_is_supported"]
        M --> N["Generate BACKGROUND_SHEETS"]
        N --> O["Export CSV / XLSX / Markdown"]
    end

    style I fill:#ccf,stroke:#333,stroke-width:2px
    style J fill:#ccf,stroke:#333,stroke-width:2px
    style M fill:#ccf,stroke:#333,stroke-width:2px
    style N fill:#ccf,stroke:#333,stroke-width:2px
```

Sources: `scripts/background_report.py:91-167`

---

## 6. Eval Cases and Quality Assurance

The single-entity background research route is guarded by dedicated test fixtures and the `run_customer_background_research_evals.py` sub-runner.

### Test Cases (`customer_background_research_cases.json`)

| Test Case Name | Target Fixture | Expected Outcome | Key Assertions / Guardrails |
| :--- | :--- | :--- | :--- |
| `resolved Chilly's background graph validates and exports` | `pass_customer_background_chillys_markdown.json` | Pass | Must contain executive summary, contact sources; must **not** contain bulk candidate terms like `候选客户池`. |
| `unresolved domain-only background still exports gap tables` | `pass_customer_background_unresolved_minimal.json` | Pass | Exports gap tables indicating subject is unresolved without crashing. |
| `unrelated bulk candidates do not leak into background report` | `pass_customer_background_ignores_unrelated_candidates.json` | Pass | Confirms bulk prospects present in graph do not contaminate background views. |
| `search summary cannot resolve a customer background subject` | `fail_customer_background_search_result_resolution.json` | Fail | Rejects resolution attempts anchored solely on `search_result` mediums (`background_resolution_source_search_result`). |
| `customer background cannot create Assessment` | `fail_customer_background_assessment_not_allowed.json` | Fail | Prevents unauthorized assessment creation in background mode (`background_assessment_not_allowed`). |
| `customer background cannot create DeliveryManifest` | `fail_customer_background_manifest_not_allowed.json` | Fail | Blocks delivery manifests on single-entity background reports (`background_delivery_manifest_not_allowed`). |
| `suspected trade records export as a conditional background table` | `pass_customer_background_suspected_trade_records.json` | Pass | Validates third-party trade aggregates render with appropriate third-party disclaimers. |

Sources: `evals/cases/customer_background_research_cases.json:1-132`, `evals/run_customer_background_research_evals.py:1-150`

---

# Page: Product Outbound Market Analysis

# Product Outbound Market Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/cases/product_market_analysis_cases.json](evals/cases/product_market_analysis_cases.json)
- [plugins/superleads/scripts/validate_product_market_analysis.py](plugins/superleads/scripts/validate_product_market_analysis.py)
- [scripts/export_product_market_workbook.py](scripts/export_product_market_workbook.py)
- [scripts/validate_product_market_analysis.py](scripts/validate_product_market_analysis.py)
- [shared/references/bulk-execution-strategy.md](shared/references/bulk-execution-strategy.md)
- [shared/references/composite-task-routing.md](shared/references/composite-task-routing.md)
- [shared/references/product-market-runtime.md](shared/references/product-market-runtime.md)
- [shared/schemas/product-market-analysis.schema.json](shared/schemas/product-market-analysis.schema.json)
- [spec/10-product-outbound-market-analysis-contract.md](spec/10-product-outbound-market-analysis-contract.md)
- [spec/13-product-outbound-market-analysis-workbook-contract.md](spec/13-product-outbound-market-analysis-workbook-contract.md)
- [spec/14-product-outbound-market-analysis-evidence-boundary-rules.md](spec/14-product-outbound-market-analysis-evidence-boundary-rules.md)
- [spec/15-product-outbound-market-analysis-skill-orchestration.md](spec/15-product-outbound-market-analysis-skill-orchestration.md)
- [spec/19-product-outbound-market-analysis-real-source-collection-strategy.md](spec/19-product-outbound-market-analysis-real-source-collection-strategy.md)
- [spec/20-product-outbound-market-analysis-source-pack-contract.md](spec/20-product-outbound-market-analysis-source-pack-contract.md)
- [spec/22-product-outbound-market-analysis-end-to-end-runbook.md](spec/22-product-outbound-market-analysis-end-to-end-runbook.md)

</details>



This page covers the architectural overview, data models, boundary rules, validation gates, and workbook export pipelines for the Product Outbound Market Analysis route (`product_outbound_market_analysis`) in Superleads. This is the third core research route, focusing on assembling objective market, regulatory, tariff, certification, and logistical facts for a product entering a target country or region [spec/10-product-outbound-market-analysis-contract.md:1-16](). 

As a parent wiki page, this section provides high-level architectural summaries and routes detailed deep-dives to child pages.

---

## 1. Core Graph Structure and Geo-Roles

The product-outbound market analysis engine centers around the `ProductMarketAnalysisGraph` data model defined in `shared/schemas/product-market-analysis.schema.json`. Unlike customer discovery graphs, this graph models multi-dimensional trade premises, product attribute trigger matrices, and structured matrix sheets that separate objective verification from missing gaps or conflicts [shared/schemas/product-market-analysis.schema.json:1-22]().

To prevent geographic conflation, the runtime strictly decouples spatial and regulatory jurisdictions via `TradePremise` entities. The model independently tracks:
- **Seller Country/Region**: Where the merchant originates [shared/schemas/product-market-analysis.schema.json:175-175]().
- **Export Declaration Country (`default_export_declaration_country`)**: The jurisdiction governing export controls and outbound customs (defaulting to China but fully configurable) [shared/schemas/product-market-analysis.schema.json:89-93]().
- **Origin Country (`origin_country_status`)**: The actual manufacturing source or place of production, which dictates preferential tariffs and trade remedies [shared/schemas/product-market-analysis.schema.json:177-183]().
- **Target Country/Region**: The destination market governing import tariffs, duties, and compliance requirements [shared/schemas/product-market-analysis.schema.json:174-174]().

```mermaid
graph TD
  sub5["NaturalLanguageIntake"] -->|"Classify Route"| sub6["MarketAnalysisBrief"]
  sub6 -->|"Initialize Model"| sub1["ProductMarketAnalysisGraph"]
  sub1 --> sub2["TradePremise"]
  sub1 --> sub3["ProductAttributeMatrix"]
  sub1 --> sub4["EvidenceCards"]
  
  sub2 --> sub2a["seller_country_or_region"]
  sub2 --> sub2b["export_declaration_country"]
  sub2 --> sub2c["origin_country_status"]
  sub2 --> sub2d["target_country_or_region"]
```

Sources: [shared/schemas/product-market-analysis.schema.json:1-183](), [spec/10-product-outbound-market-analysis-contract.md:23-37]()

---

## 2. Matrix Sheets, Boundaries, and Exporter Pipeline

The analysis output is organized into a deterministic set of matrix sheets that partition trade facts by domain. The workbook exporter (`scripts/export_product_market_workbook.py`) maps the validated graph into 12 structured CSV/Markdown tables without performing external research, pricing, or subjective valuation [scripts/export_product_market_workbook.py:2-9]().

### Sheet Structure and Boundaries
The schema and exporter enforce 12 standardized sheet categories:
1. `市场事实总览` (Market Fact Overview) [scripts/export_product_market_workbook.py:31-37]()
2. `产品档案与触发项` (Product Profile and Trigger Items) [scripts/export_product_market_workbook.py:38-41]()
3. `长期需求与搜索趋势` (Long-term Demand and Search Trends) [scripts/export_product_market_workbook.py:42-46]()
4. `公开市场资料与行业信息` (Public Market Data and Industry Information) [scripts/export_product_market_workbook.py:47-50]()
5. `线上市场与价格参考` (Online Market and Price Reference) [scripts/export_product_market_workbook.py:51-54]()
6. `季节、节日与销售窗口` (Seasonal, Holiday, and Sales Windows) [scripts/export_product_market_workbook.py:55-58]()
7. `产品准入与合规要求` (Product Access and Compliance Requirements) [scripts/export_product_market_workbook.py:59-67]()
8. `进口税费` (Import Taxes and Duties) [scripts/export_product_market_workbook.py:68-73]()
9. `出口国要求` (Export Country Requirements) [scripts/export_product_market_workbook.py:74-79]()
10. `运输方式、路线、港口与申报节点` (Transport Modes, Routes, Ports, and Filing Nodes) [scripts/export_product_market_workbook.py:80-86]()
11. `近期外部因素` (Recent External Factors) [scripts/export_product_market_workbook.py:87-90]()
12. `信息来源与待确认事项` (Information Sources and Pending Items) [scripts/export_product_market_workbook.py:91-95]()

### Validator and Exporter Gate Chain
Before any graph can be exported or marked as audited, it passes through `scripts/validate_product_market_analysis.py` and `scripts/audit_product_market_analysis.py` [evals/cases/product_market_analysis_cases.json:2-3](). The validator is strictly defensive: it blocks common evidence upgrades (e.g., treating search snippets as facts, converting candidate HTS codes into final tariffs, or turning platform list prices into actual transaction prices) [scripts/validate_product_market_analysis.py:4-8]().

```mermaid
graph TD
  sub1["ProductMarketAnalysisGraph"] -->|"Run Validation"| sub2["scripts/validate_product_market_analysis.py"]
  sub2 -->|"Pass"| sub3["scripts/audit_product_market_analysis.py"]
  sub2 -->|"Fail"| sub4["Block / Return Error Codes"]
  sub3 -->|"Audit Pass"| sub5["scripts/export_product_market_workbook.py"]
  sub5 --> sub6["Safe CSV/Markdown Workbooks"]
```

Sources: [scripts/export_product_market_workbook.py:1-96](), [scripts/validate_product_market_analysis.py:1-118](), [evals/cases/product_market_analysis_cases.json:1-30]()

---

## 3. Runtime Policies and Intake References

Product-market analysis execution is governed by runtime instructions specified in `shared/references/product-market-runtime.md` [shared/references/product-market-runtime.md:1-3](). The engine requires a confirmed product subject and target country before executing module-specific collection [shared/references/product-market-runtime.md:5-7](). Full execution of all 12 modules (trends, prices, access, tariffs, export, logistics, and external factors) only occurs when the user explicitly requests a comprehensive analysis [shared/references/product-market-runtime.md:5-7]().

Key runtime invariants include:
- **Zero Value Judgments**: The runtime is strictly prohibited from generating market entry recommendations, pricing suggestions, or commercial viability claims [shared/references/product-market-runtime.md:21-23]().
- **Trace and Search Isolation**: Search summaries and model memory are strictly quarantined as candidate leads; they can never be cited as verified facts without opening the underlying source [shared/references/product-market-runtime.md:9-12]().
- **Deterministic Scripting Chain**: When available, execution follows the pipeline from `plan_product_market_sources.py` to observation compilation, validation, and workbook export [shared/references/product-market-runtime.md:15-20]().

Sources: [shared/references/product-market-runtime.md:1-23]()

---

## 4. Child Pages Overview

For more granular technical specifications, implementation details, and validation fixtures, refer to the following child pages:

- **[Source Planning and Evidence Collection](#3.3.1)**: Covers `plan_product_market_sources.py`, `run_product_market_collection_pipeline.py`, `compile_product_market_evidence.py`, source pack definitions, and collection evaluation fixtures.
- **[Evidence Boundary Rules: Corroboration, Freshness, Authority, Origin](#3.3.2)**: Details how `CorroborationRecord`, `FreshnessRecord`, `AuthorityVerificationRecord`, and origin-proof rule structures block invalid evidence upgrades and satisfy validation test cases.

Sources: [spec/10-product-outbound-market-analysis-contract.md:1-102]()

---

# Page: Source Planning and Evidence Collection

# Source Planning and Evidence Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/cases/product_market_collection_merge_cases.json](evals/cases/product_market_collection_merge_cases.json)
- [evals/cases/product_market_collection_pipeline_cases.json](evals/cases/product_market_collection_pipeline_cases.json)
- [evals/cases/product_market_source_collection_cases.json](evals/cases/product_market_source_collection_cases.json)
- [evals/cases/product_market_source_plan_cases.json](evals/cases/product_market_source_plan_cases.json)
- [evals/fixtures/source_collection_fail_local_path_input.json](evals/fixtures/source_collection_fail_local_path_input.json)
- [evals/fixtures/source_collection_fail_scope_mismatch_input.json](evals/fixtures/source_collection_fail_scope_mismatch_input.json)
- [evals/fixtures/source_collection_fail_token_url_input.json](evals/fixtures/source_collection_fail_token_url_input.json)
- [evals/fixtures/source_collection_fail_unopened_with_excerpt_input.json](evals/fixtures/source_collection_fail_unopened_with_excerpt_input.json)
- [evals/fixtures/source_collection_official_product_page_input.json](evals/fixtures/source_collection_official_product_page_input.json)
- [evals/fixtures/source_collection_official_product_page_output.json](evals/fixtures/source_collection_official_product_page_output.json)
- [evals/fixtures/source_collection_output_fail_duplicate_source_id.json](evals/fixtures/source_collection_output_fail_duplicate_source_id.json)
- [evals/fixtures/source_collection_output_fail_fact_objects.json](evals/fixtures/source_collection_output_fail_fact_objects.json)
- [evals/fixtures/source_collection_output_fail_not_evidence_false.json](evals/fixtures/source_collection_output_fail_not_evidence_false.json)
- [evals/fixtures/source_collection_output_fail_scope_mismatch.json](evals/fixtures/source_collection_output_fail_scope_mismatch.json)
- [evals/fixtures/source_collection_pdf_url_shell_input.json](evals/fixtures/source_collection_pdf_url_shell_input.json)
- [evals/fixtures/source_collection_pdf_url_shell_output.json](evals/fixtures/source_collection_pdf_url_shell_output.json)
- [evals/fixtures/source_collection_restricted_input.json](evals/fixtures/source_collection_restricted_input.json)
- [evals/fixtures/source_collection_restricted_output.json](evals/fixtures/source_collection_restricted_output.json)
- [evals/fixtures/source_plan_bulk_roro_brief.json](evals/fixtures/source_plan_bulk_roro_brief.json)
- [evals/fixtures/source_plan_hts_alias_us_china_brief.json](evals/fixtures/source_plan_hts_alias_us_china_brief.json)
- [evals/fixtures/source_plan_missing_target_brief.json](evals/fixtures/source_plan_missing_target_brief.json)
- [evals/fixtures/source_plan_origin_without_export_country_brief.json](evals/fixtures/source_plan_origin_without_export_country_brief.json)
- [evals/fixtures/source_plan_uniqlo_textile_us_brief.json](evals/fixtures/source_plan_uniqlo_textile_us_brief.json)
- [evals/fixtures/source_plan_xingheng_lithium_us_brief.json](evals/fixtures/source_plan_xingheng_lithium_us_brief.json)
- [evals/run_product_market_collection_pipeline_evals.py](evals/run_product_market_collection_pipeline_evals.py)
- [evals/run_product_market_source_collection_evals.py](evals/run_product_market_source_collection_evals.py)
- [evals/run_product_market_source_plan_evals.py](evals/run_product_market_source_plan_evals.py)
- [scripts/compile_product_market_evidence.py](scripts/compile_product_market_evidence.py)
- [scripts/plan_product_market_sources.py](scripts/plan_product_market_sources.py)
- [scripts/run_product_market_collection_pipeline.py](scripts/run_product_market_collection_pipeline.py)
- [shared/references/product-market-evidence-notes.example.json](shared/references/product-market-evidence-notes.example.json)
- [shared/references/product-outbound-market-intake.md](shared/references/product-outbound-market-intake.md)
- [tests/test_product_market_evidence_compiler.py](tests/test_product_market_evidence_compiler.py)

</details>



## Overview and Scope

This page covers the technical implementation of source planning, manual collection pipelines, and evidence compilation for the Product Outbound Market Analysis route within Superleads. The machinery described here operates under a strict **planning-only and evidence-boundary** philosophy: scripts such as `scripts/plan_product_market_sources.py` [scripts/plan_product_market_sources.py:1-7]() and `scripts/compile_product_market_evidence.py` [scripts/compile_product_market_evidence.py:1-8]() never search the web, open arbitrary URLs, crawl domains, or generate unverified market facts. Instead, they translate market briefs into auditable query plans, consume explicit opened observations, and compile them into structured graph objects without violating foundational boundaries.

Sources: `scripts/plan_product_market_sources.py`, `scripts/compile_product_market_evidence.py`, `scripts/run_product_market_collection_pipeline.py`

---

## 1. Source Planning Architecture (`plan_product_market_sources.py`)

The source planning phase ingests a market-analysis brief and produces an auditable query plan and selected seed Source Packs. The core script `scripts/plan_product_market_sources.py` [scripts/plan_product_market_sources.py:1-25]() enforces an execution level of `source_plan_only` and tags the output with `not_evidence: true`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Market Brief Intake"] --> B["Country & Product Aliases Resolution"]
        B --> C["Trigger Tag Matching"]
    end
    subgraph "Code Entity Space"
        C --> D["plan_product_market_sources.py"]
        D --> E["shared/source_packs/product_market_seed_packs.json"]
        E --> F["Generated Query Plan & Selected Source Packs"]
    end
    
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Diagram 1: Bridging Natural Language Intake to Code Entity Source Planning.*

### Key Functions and Aliases
- **Country Aliasing**: `COUNTRY_ALIASES` [scripts/plan_product_market_sources.py:28-71]() normalizes various national designations (e.g., `"usa"`, `"840"`, `"美国"`, `"united states"`) into standardized jurisdiction strings.
- **Brief Field Aliases**: `BRIEF_FIELD_ALIASES` [scripts/plan_product_market_sources.py:86-201]() maps multilingual user inputs and shorthand terms to strict schema fields like `product_name`, `target_country_or_region`, `candidate_hs_hts`, and `origin_country_or_region`.
- **Trigger Packs**: `COMMON_TRIGGER_PACKS` [scripts/plan_product_market_sources.py:203-216]() evaluates specific product trigger tags (such as `lithium_battery`, `dangerous_goods`, or `textile`) to append specialized compliance and logistics query groups.

Sources: `scripts/plan_product_market_sources.py`

---

## 2. Source Packs and Query Templates

Source Packs are defined within `shared/source_packs/product_market_seed_packs.json` [evals/cases/product_market_source_plan_cases.json:5-5]() and loaded dynamically during the planning phase. Each pack bundles specific query templates (`qt_us_market_access_by_trigger`, `qt_us_duty_by_candidate_hs`, `qt_origin_proof_requirement`, etc.) [evals/cases/product_market_source_plan_cases.json:37-45]() tailored to distinct regulatory domains.

When a brief specifies a destination market (e.g., `United States`) and an export declaration context (e.g., `China`), `COUNTRY_TO_PACK` [scripts/plan_product_market_sources.py:73-84]() automatically selects general access packs, import tax packs, origin-proof packs, and transpacific logistics packs without executing live HTTP requests.

```mermaid
graph TD
    subgraph "Code Entity Space"
        G["product_market_seed_packs.json"] --> H["plan_product_market_sources.py"]
        H --> I["qt_us_market_access_by_trigger"]
        H --> J["qt_us_duty_by_candidate_hs"]
        H --> K["qt_us_origin_proof_requirement"]
        H --> L["qt_cn_export_country_requirements"]
    end

    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
    style I fill:none,stroke:#000,stroke-width:1px
    style J fill:none,stroke:#000,stroke-width:1px
    style K fill:none,stroke:#000,stroke-width:1px
    style L fill:none,stroke:#000,stroke-width:1px
```
*Diagram 2: Seed Pack and Query Template Expansion.*

Sources: `scripts/plan_product_market_sources.py`, `evals/cases/product_market_source_plan_cases.json`

---

## 3. Collection Pipeline Execution (`run_product_market_collection_pipeline.py`)

The manual source collection merge/export pipeline is orchestrated by `scripts/run_product_market_collection_pipeline.py` [scripts/run_product_market_collection_pipeline.py:1-14](). As a convenience wrapper around lower-level collection and merge scripts, it executes a deterministic sequence:

1. `collect_product_market_sources.build_collection` [scripts/run_product_market_collection_pipeline.py:24]()
2. `merge_product_market_collection.build_merge_result` [scripts/run_product_market_collection_pipeline.py:25]()
3. Validation, auditing, and optional export [scripts/run_product_market_collection_pipeline.py:26]()

### Pipeline Guardrails
The pipeline strictly prohibits automated network interactions:
- `does_not_search_web = True` [scripts/run_product_market_collection_pipeline.py:122]()
- `does_not_open_sources = True` [scripts/run_product_market_collection_pipeline.py:123]()
- `does_not_fetch_or_download_sources = True` [scripts/run_product_market_collection_pipeline.py:124]()
- `does_not_create_search_logs = True` [scripts/run_product_market_collection_pipeline.py:125]()
- `does_not_create_evidence_cards = True` [scripts/run_product_market_collection_pipeline.py:126]()
- `does_not_create_matrix_rows = True` [scripts/run_product_market_collection_pipeline.py:127]()

New sources are appended exclusively as traceability entries under information sources and pending review items, preventing unverified URL injections from modifying the core factual matrix.

Sources: `scripts/run_product_market_collection_pipeline.py`

---

## 4. Evidence Compiler (`compile_product_market_evidence.py`)

The graph compiler script `scripts/compile_product_market_evidence.py` [scripts/compile_product_market_evidence.py:1-10]() processes concise, opened-source notes and integrates them into existing product-market graph structures. 

```mermaid
graph TD
    subgraph "Natural Language Space"
        M["Opened Source Observations & Notes"] --> N["Extracted Attribute Values & Quotations"]
    end
    subgraph "Code Entity Space"
        N --> O["compile_product_market_evidence.py"]
        O --> P["validate_product_market_analysis.py"]
        O --> Q["EvidenceCard & MatrixRowRecord Integration"]
    end

    style O fill:none,stroke:#000,stroke-width:1px
    style P fill:none,stroke:#000,stroke-width:1px
    style Q fill:none,stroke:#000,stroke-width:1px
```
*Diagram 3: Evidence Compilation and Validation Flow.*

### Compiler Constraints
- **Graph Compiler Role**: The compiler never searches, opens URLs, classifies authority levels, or upgrades note statuses autonomously [scripts/compile_product_market_evidence.py:5-8]().
- **Input Keys**: Accepts structured roots under `NOTE_ROOT_KEYS` (`product_attributes`, `authority_notes`, `matrix_row_templates`, `evidence_notes`) [scripts/compile_product_market_evidence.py:52]().
- **Validation Gate**: Compiled graphs are subsequently validated using `validate_product_market_analysis.validate_graph()` [scripts/compile_product_market_evidence.py:19]() to ensure schema compliance across all twelve standard sheets [scripts/compile_product_market_evidence.py:38-51]().

Sources: `scripts/compile_product_market_evidence.py`, `tests/test_product_market_evidence_compiler.py`

---

## 5. Evaluation Fixtures and Test Harness

Quality assurance for source planning and collection is enforced through dedicated eval fixtures and runner suites:

| Suite Name | Runner Script | Case Definition File | Purpose |
| :--- | :--- | :--- | :--- |
| **Source Plan Evals** | `evals/run_product_market_source_plan_evals.py` [evals/run_product_market_source_plan_evals.py:1-18]() | `evals/cases/product_market_source_plan_cases.json` [evals/cases/product_market_source_plan_cases.json:1-6]() | Asserts correct pack selection, template inclusion, alias normalization, and `source_plan_only` boundary rules. |
| **Collection Pipeline Evals** | `evals/run_product_market_collection_pipeline_evals.py` [evals/run_product_market_collection_pipeline_evals.py:1-18]() | `evals/cases/product_market_collection_pipeline_cases.json` [evals/cases/product_market_collection_pipeline_cases.json:1-5]() | Validates collect-merge-validate workflows and rejects invalid token URLs, local paths, or unopened excerpts. |
| **Compiler Unit Tests** | `unittest` framework | `tests/test_product_market_evidence_compiler.py` [tests/test_product_market_evidence_compiler.py:1-12]() | Guards attribute projection, evidence note mapping, and graph validation integration. |

Sources: `evals/run_product_market_source_plan_evals.py`, `evals/cases/product_market_source_plan_cases.json`, `evals/cases/product_market_collection_pipeline_cases.json`, `tests/test_product_market_evidence_compiler.py`

---

# Page: Evidence Boundary Rules: Corroboration, Freshness, Authority, Origin

# Evidence Boundary Rules: Corroboration, Freshness, Authority, Origin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PRODUCT-MARKET-INTAKE-BUG-ANALYSIS.md](PRODUCT-MARKET-INTAKE-BUG-ANALYSIS.md)
- [evals/fixtures/market_fail_certificate_entry_as_certified.json](evals/fixtures/market_fail_certificate_entry_as_certified.json)
- [evals/fixtures/market_fail_certification_requirement_without_official_source.json](evals/fixtures/market_fail_certification_requirement_without_official_source.json)
- [evals/fixtures/market_fail_channel_requirement_as_legal_mandatory.json](evals/fixtures/market_fail_channel_requirement_as_legal_mandatory.json)
- [evals/fixtures/market_fail_coo_as_final_origin_ruling.json](evals/fixtures/market_fail_coo_as_final_origin_ruling.json)
- [evals/fixtures/market_fail_corroboration_conflict_hidden.json](evals/fixtures/market_fail_corroboration_conflict_hidden.json)
- [evals/fixtures/market_fail_corroboration_overstated_verified.json](evals/fixtures/market_fail_corroboration_overstated_verified.json)
- [evals/fixtures/market_fail_corroboration_same_domain_independent.json](evals/fixtures/market_fail_corroboration_same_domain_independent.json)
- [evals/fixtures/market_fail_corroboration_search_summary_source.json](evals/fixtures/market_fail_corroboration_search_summary_source.json)
- [evals/fixtures/market_fail_corroboration_single_source_promoted.json](evals/fixtures/market_fail_corroboration_single_source_promoted.json)
- [evals/fixtures/market_fail_corroboration_unopened_source.json](evals/fixtures/market_fail_corroboration_unopened_source.json)
- [evals/fixtures/market_fail_factory_news_as_sku_origin_and_port.json](evals/fixtures/market_fail_factory_news_as_sku_origin_and_port.json)
- [evals/fixtures/market_fail_freshness_current_observed_only.json](evals/fixtures/market_fail_freshness_current_observed_only.json)
- [evals/fixtures/market_fail_freshness_date_unknown_regulation_verified.json](evals/fixtures/market_fail_freshness_date_unknown_regulation_verified.json)
- [evals/fixtures/market_fail_freshness_not_time_sensitive_for_tariff.json](evals/fixtures/market_fail_freshness_not_time_sensitive_for_tariff.json)
- [evals/fixtures/market_fail_freshness_old_tariff_called_latest.json](evals/fixtures/market_fail_freshness_old_tariff_called_latest.json)
- [evals/fixtures/market_fail_freshness_recent_factor_without_date_latest.json](evals/fixtures/market_fail_freshness_recent_factor_without_date_latest.json)
- [evals/fixtures/market_fail_marking_as_coo_required.json](evals/fixtures/market_fail_marking_as_coo_required.json)
- [evals/fixtures/market_fail_origin_requirement_without_official_source.json](evals/fixtures/market_fail_origin_requirement_without_official_source.json)
- [evals/fixtures/market_fail_platform_price_as_recommended_transaction_price.json](evals/fixtures/market_fail_platform_price_as_recommended_transaction_price.json)
- [evals/fixtures/market_fail_preferential_origin_as_all_imports.json](evals/fixtures/market_fail_preferential_origin_as_all_imports.json)
- [evals/fixtures/market_fail_query_plan_direct_evidence.json](evals/fixtures/market_fail_query_plan_direct_evidence.json)
- [evals/fixtures/market_fail_search_result_as_source_observation.json](evals/fixtures/market_fail_search_result_as_source_observation.json)
- [evals/fixtures/market_fail_searchlog_promoted_to_verified.json](evals/fixtures/market_fail_searchlog_promoted_to_verified.json)
- [evals/fixtures/market_fail_test_report_as_certification.json](evals/fixtures/market_fail_test_report_as_certification.json)
- [evals/fixtures/market_fail_textile_cert_and_hts_overstated.json](evals/fixtures/market_fail_textile_cert_and_hts_overstated.json)
- [evals/fixtures/market_fail_unopened_source_supports_evidence.json](evals/fixtures/market_fail_unopened_source_supports_evidence.json)
- [evals/fixtures/market_fail_user_certificate_as_destination_compliant.json](evals/fixtures/market_fail_user_certificate_as_destination_compliant.json)
- [evals/fixtures/market_fail_user_missing_certificate_as_not_required.json](evals/fixtures/market_fail_user_missing_certificate_as_not_required.json)
- [evals/fixtures/market_fail_user_missing_coo_as_not_required.json](evals/fixtures/market_fail_user_missing_coo_as_not_required.json)
- [evals/fixtures/market_pass_certification_requirement_destination_rule_split.json](evals/fixtures/market_pass_certification_requirement_destination_rule_split.json)
- [evals/fixtures/market_pass_channel_requirement_separated_from_law.json](evals/fixtures/market_pass_channel_requirement_separated_from_law.json)
- [evals/fixtures/market_pass_freshness_current_tariff_rechecked.json](evals/fixtures/market_pass_freshness_current_tariff_rechecked.json)
- [evals/fixtures/market_pass_freshness_date_unknown_product_attribute.json](evals/fixtures/market_pass_freshness_date_unknown_product_attribute.json)
- [evals/fixtures/market_pass_multi_source_corroboration_reference.json](evals/fixtures/market_pass_multi_source_corroboration_reference.json)
- [evals/fixtures/market_pass_origin_proof_conditionally_required_user_missing.json](evals/fixtures/market_pass_origin_proof_conditionally_required_user_missing.json)
- [evals/fixtures/market_pass_origin_proof_normally_not_required_marking_required.json](evals/fixtures/market_pass_origin_proof_normally_not_required_marking_required.json)
- [evals/fixtures/market_pass_origin_proof_user_coo_scope_limited.json](evals/fixtures/market_pass_origin_proof_user_coo_scope_limited.json)
- [evals/fixtures/market_pass_platform_price_reference_only.json](evals/fixtures/market_pass_platform_price_reference_only.json)
- [evals/fixtures/market_pass_search_summary_candidate_only.json](evals/fixtures/market_pass_search_summary_candidate_only.json)
- [evals/fixtures/market_pass_searchlog_to_opened_observation_minimal.json](evals/fixtures/market_pass_searchlog_to_opened_observation_minimal.json)
- [evals/fixtures/market_pass_tianneng_lithium_realistic_boundary.json](evals/fixtures/market_pass_tianneng_lithium_realistic_boundary.json)
- [evals/fixtures/market_pass_xm_canvas_realistic_boundary.json](evals/fixtures/market_pass_xm_canvas_realistic_boundary.json)
- [evals/fixtures/source_plan_cn_iso_alias_us_china_brief.json](evals/fixtures/source_plan_cn_iso_alias_us_china_brief.json)
- [evals/fixtures/source_plan_url_only_material_warning_brief.json](evals/fixtures/source_plan_url_only_material_warning_brief.json)
- [spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md](spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md)
- [spec/18-product-outbound-market-analysis-skill-copy-and-user-entry.md](spec/18-product-outbound-market-analysis-skill-copy-and-user-entry.md)

</details>



## Purpose and Scope

This page details the technical enforcement of evidence boundary rules within the Superleads product outbound market analysis engine. These rules prevent invalid evidence upgrades—such as promoting a raw search snippet, an unopened source, an unverified user upload, or an outdated tariff rate into an official compliance, tax, or legal conclusion. The mechanism relies on four structural record types: `CorroborationRecord`, `FreshnessRecord`, `AuthorityVerificationRecord`, and origin-proof constraint definitions governed by validation fixtures and spec slices.

Sources: `spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md:1-157` [spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md:1-157](), `evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:1-125` [evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:1-125]()

---

## 1. Core Record Models and Boundary Architecture

To maintain strict epistemic boundaries, Superleads avoids conflating raw web discovery with verified facts. The graph model isolates evidence handling into dedicated records:

- **`CorroborationRecord`**: Enforces multi-source verification rules. A claim derived from a single source or a `SearchLog` object cannot be promoted to a verified fact without independent cross-referencing (`evals/fixtures/market_fail_corroboration_single_source_promoted.json`).
- **`FreshnessRecord`**: Binds facts to temporal boundaries. It tracks observation dates, source dates, review windows, and expiration criteria (`evals/fixtures/market_pass_freshness_date_unknown_product_attribute.json` [evals/fixtures/market_pass_freshness_date_unknown_product_attribute.json:1-61](), `evals/fixtures/market_fail_freshness_old_tariff_called_latest.json`).
- **`AuthorityVerificationRecord` & `AuthorityProfile`**: Validates that official assertions are tied to recognized bodies (e.g., U.S. CBP, U.S. FTC, U.S. DOT PHMSA) with explicitly mapped `fact_domains_supported` and strict `cannot_support` exclusions (`evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:1-125` [evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:1-125](), `evals/fixtures/market_pass_channel_requirement_separated_from_law.json:1-126` [evals/fixtures/market_pass_channel_requirement_separated_from_law.json:1-126]()).
- **Origin-Proof & Marking Rules**: Separates ordinary import country-of-origin *marking* requirements from preferential tariff *proof of origin* certificates, preventing user-uploaded files or general marking guides from becoming final customs rulings (`evals/fixtures/market_pass_origin_proof_normally_not_required_marking_required.json:1-125` [evals/fixtures/market_pass_origin_proof_normally_not_required_marking_required.json:1-125]()).

Sources: `spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md:143-157` [spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md:143-157](), `evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:1-125` [evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:1-125]()

---

## 2. Natural Language Space to Code Entity Space

The following diagram bridges natural language analyst or user expressions regarding market boundaries into concrete runtime entities and validation checks defined in the codebase.

```mermaid
graph TD
    NL1["UserQueryOrPromptText"] -->|ClassifiedBy| RT["route_superleads_intake.py"]
    RT -->|GeneratesBrief| Brief["MarketAnalysisBrief"]
    
    subgraph "CodeEntitySpace"
        Brief --> Plan["plan_product_market_sources.py"]
        Plan --> Graph["ProductMarketAnalysisGraph"]
        Graph --> Card["EvidenceCard"]
        Card --> Corrob["CorroborationRecord"]
        Card --> Fresh["FreshnessRecord"]
        Card --> Auth["AuthorityVerificationRecord"]
    end

    Auth -->|BlocksUpgradeIfMissing| Fail["EvalFixtureFailFamily"]
    Corrob -->|EnforcesMultiSource| Pass["EvalFixturePassFamily"]

    style NL1 fill:#f9f,stroke:#333,stroke-width:2px
    style Graph fill:#bbf,stroke:#333,stroke-width:2px
```

Sources: `spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md:1-50` [spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md:1-50](), `evals/fixtures/market_pass_search_summary_candidate_only.json:1-133` [evals/fixtures/market_pass_search_summary_candidate_only.json:1-133]()

---

## 3. Evidence Upgrade Blocking and Fixture Validation

Boundary rules enforce strict pass/fail criteria across multiple test fixture families. If an assertion attempts to bypass source opening or authority mapping, evaluation tests reject the graph state.

```mermaid
graph TD
    UnopenedSource["UnopenedSearchLogOrURL"] -->|AttemptPromotion| Check1{"Is Source Opened?"}
    Check1 -->|No| Block1["Block: market_fail_unopened_source_supports_evidence"]
    Check1 -->|Yes| Check2{"Single or Multi-Source?"}
    
    Check2 -->|Single Source| Block2["Block: market_fail_corroboration_single_source_promoted"]
    Check2 -->|Multi-Source Corroborated| Check3{"Authority Verification Valid?"}
    
    Check3 -->|Missing Official Body| Block3["Block: market_fail_certification_requirement_without_official_source"]
    Check3 -->|Valid Profile & Domain| PassState["Pass: Evidence Card Verified for Fact Domain"]

    style UnopenedSource fill:#f9f,stroke:#333,stroke-width:2px
    style PassState fill:#bfb,stroke:#333,stroke-width:2px
```

Sources: `evals/fixtures/market_pass_search_summary_candidate_only.json:96-133` [evals/fixtures/market_pass_search_summary_candidate_only.json:96-133](), `evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:93-125` [evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:93-125]()

---

## 4. Authority, Freshness, and Origin Rule Integration

The runtime interacts with specialized authority profiles to decouple channel guidelines from statutory law and marking rules from tariff preferences. 

| Boundary Domain | Governing Record / Object | Enforcement Mechanism | Corresponding Pass/Fail Fixtures |
| :--- | :--- | :--- | :--- |
| **Transport Compliance** | `AuthorityVerificationRecord` (`auth-ver-us-dot-phmsa-lithium`) | Restricts PHMSA/DOT guidance to transport rules; forbids inferring final product compliance or carrier commitments. | `market_pass_certification_requirement_destination_rule_split.json` [evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:1-125]() |
| **Labeling Rules** | `AuthorityVerificationRecord` (`auth-ver-us-ftc-textile-labeling`) | Separates FTC statutory text/labeling requirements from private retailer vendor manuals. | `market_pass_channel_requirement_separated_from_law.json` [evals/fixtures/market_pass_channel_requirement_separated_from_law.json:1-126]() |
| **Origin Marking vs. Preference** | `AuthorityVerificationRecord` (`auth-ver-us-cbp-origin-marking`) | Distinguishes ordinary import country-of-origin marking rules from preferential Free Trade Agreement proof documents. | `market_pass_origin_proof_normally_not_required_marking_required.json` [evals/fixtures/market_pass_origin_proof_normally_not_required_marking_required.json:1-125]() |
| **Temporal Expiration** | `FreshnessRecord` | Evaluates observation and effective date arrays against review windows, flagging date-unknown attributes or outdated tariffs. | `market_pass_freshness_date_unknown_product_attribute.json` [evals/fixtures/market_pass_freshness_date_unknown_product_attribute.json:1-61]() |

Sources: `evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:93-125` [evals/fixtures/market_pass_certification_requirement_destination_rule_split.json:93-125](), `evals/fixtures/market_pass_channel_requirement_separated_from_law.json:94-126` [evals/fixtures/market_pass_channel_requirement_separated_from_law.json:94-126](), `evals/fixtures/market_pass_origin_proof_normally_not_required_marking_required.json:93-125` [evals/fixtures/market_pass_origin_proof_normally_not_required_marking_required.json:1-125](), `evals/fixtures/market_pass_freshness_date_unknown_product_attribute.json:1-47` [evals/fixtures/market_pass_freshness_date_unknown_product_attribute.json:1-47]()

---

# Page: Execution Engine and Runtime Policies

# Execution Engine and Runtime Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL-WINDOWS.md](INSTALL-WINDOWS.md)
- [docs/INSTALL-AND-UPDATE.en.md](docs/INSTALL-AND-UPDATE.en.md)
- [docs/INSTALL-AND-UPDATE.md](docs/INSTALL-AND-UPDATE.md)
- [plugins/superleads/scripts/preflight_capabilities.py](plugins/superleads/scripts/preflight_capabilities.py)
- [plugins/superleads/skills/using-superleads/SKILL.md](plugins/superleads/skills/using-superleads/SKILL.md)
- [requirements.txt](requirements.txt)
- [scripts/preflight_capabilities.py](scripts/preflight_capabilities.py)
- [scripts/route_superleads_intake.py](scripts/route_superleads_intake.py)
- [scripts/superleads_execution_state.py](scripts/superleads_execution_state.py)
- [shared/policies/platform-adapters.md](shared/policies/platform-adapters.md)
- [shared/policies/tool-capability-policy.md](shared/policies/tool-capability-policy.md)
- [shared/references/default-discovery-reference.md](shared/references/default-discovery-reference.md)
- [tests/test_preflight_capabilities.py](tests/test_preflight_capabilities.py)
- [tests/test_superleads_execution_state.py](tests/test_superleads_execution_state.py)
- [tests/test_superleads_task_modes.py](tests/test_superleads_task_modes.py)

</details>



The Execution Engine and Runtime Policies serve as the run-time machinery for Superleads. They govern how host capabilities are preflighted, how execution state and budgets are bounded across query groups and source caches, and how platform adapters mediate between host environments and deterministic scripts. 

For full technical specifications, see the child pages:
- [Capability Preflight and Platform Adapters](#4.1)
- [Execution State and Budgets](#4.2)
- [No-Script Fallback and Artifact Delivery Ladder](#4.3)

---

## 4.1 Capability Preflight and Platform Adapters

Capability preflight evaluates the current runtime host to determine whether required operations—such as `search.web`, `source.open`, `browser.render`, or `document.extract`—are exposed and healthy. Platform adapters (`platform-adapters.md`) map host-specific tools (such as Codex `web__run` or ChatGPT Desktop built-in browsing) to Superleads canonical capabilities. If prerequisite capabilities are missing or permanently unavailable, formal research routes are blocked with explicit diagnostic states, preventing ungrounded speculation or fabricated facts.

```mermaid
title "Capability Preflight Natural Language to Code Entity Space"
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NL1["\"Can we run formal research?\""]
        NL2["\"Is web search available?\""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        PC["scripts/preflight_capabilities.py:preflight()"]
        SC["_superleads_common.py:adapter_reports_from_run()"]
        TP["shared/policies/tool-capability-policy.md"]
        PA["shared/policies/platform-adapters.md"]
    end

    NL1 --> PC
    NL2 --> PC
    PC --> SC
    PC --> TP
    PC --> PA
```
Sources: `scripts/preflight_capabilities.py:18-74` [scripts/preflight_capabilities.py:18-74](), `shared/policies/tool-capability-policy.md:1-48` [shared/policies/tool-capability-policy.md:1-48](), `shared/policies/platform-adapters.md:1-20` [shared/policies/platform-adapters.md:1-20]()

For detailed specifications on adapter error recovery, concrete tool mapping, and capability matrix rules, see [Capability Preflight and Platform Adapters](#4.1).

---

## 4.2 Execution State and Budgets

Execution state (`superleads_execution_state.py`) provides a bounded, serializable record of active research runs, query groups, URL canonicalization, and source caches. It enforces tool-call budgets (such as L2 limits), tracks milestone timings, manages checkpoints, and orchestrates non-blocking progression menus. It works alongside `superleads_task_modes.py` to maintain consistent execution boundaries without side effects during intake routing.

```mermaid
title "Execution State Natural Language to Code Entity Space"
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        NLS1["\"Track opened sources in this run\""]
        NLS2["\"Enforce maximum tool call budget\""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        ES["scripts/superleads_execution_state.py:create_execution_state()"]
        NR["scripts/superleads_execution_state.py:normalize_run_url()"]
        AO["scripts/superleads_execution_state.py:add_opened_source()"]
        TS["tests/test_superleads_execution_state.py:SuperleadsExecutionStateTest"]
    end

    NLS1 --> ES
    NLS2 --> ES
    ES --> NR
    ES --> AO
    AO --> TS
```
Sources: `scripts/superleads_execution_state.py:34-158` [scripts/superleads_execution_state.py:34-158](), `tests/test_superleads_execution_state.py:34-73` [tests/test_superleads_execution_state.py:34-73]()

For details on query group status states, cache deduplication rules, and budget limits, see [Execution State and Budgets](#4.2).

---

## 4.3 No-Script Fallback and Artifact Delivery Ladder

When deterministic Python scripts (`scripts/*.py`) are unavailable due to environment constraints or missing dependencies (`jsonschema`, `openpyxl`), Superleads falls back to a strict no-script delivery path. It uses an artifact-directory ladder—progressing from `SUPERLEADS_SESSION_ARTIFACT_DIR` to the workspace root, and finally to chat-only presentation—while attaching appropriate disclaimer markers like `"本环境未运行确定性校验"`.

```mermaid
title "Artifact Delivery Natural Language to Code Entity Space"
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        ND1["\"Where should output files be written?\""]
        ND2["\"Fallback when Python dependencies are missing\""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        PF["scripts/preflight_capabilities.py:resolve_session_artifact_dir()"]
        NS["shared/references/no-script-delivery-contract.md"]
        IU["docs/INSTALL-AND-UPDATE.md"]
    end

    ND1 --> PF
    ND2 --> NS
    PF --> IU
```
Sources: `scripts/preflight_capabilities.py:28-74` [scripts/preflight_capabilities.py:28-74](), `docs/INSTALL-AND-UPDATE.md:63-68` [docs/INSTALL-AND-UPDATE.md:63-68](), `shared/references/default-discovery-reference.md:85-102` [shared/references/default-discovery-reference.md:85-102]()

For detailed export fallback behaviors and directory priority rules, see [No-Script Fallback and Artifact Delivery Ladder](#4.3).

---

# Page: Capability Preflight and Platform Adapters

# Capability Preflight and Platform Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL-WINDOWS.md](INSTALL-WINDOWS.md)
- [docs/INSTALL-AND-UPDATE.en.md](docs/INSTALL-AND-UPDATE.en.md)
- [docs/INSTALL-AND-UPDATE.md](docs/INSTALL-AND-UPDATE.md)
- [evals/cases/capability_adapter_cases.json](evals/cases/capability_adapter_cases.json)
- [plugins/superleads/scripts/preflight_capabilities.py](plugins/superleads/scripts/preflight_capabilities.py)
- [plugins/superleads/shared/policies/platform-adapters.md](plugins/superleads/shared/policies/platform-adapters.md)
- [plugins/superleads/shared/policies/tool-capability-policy.md](plugins/superleads/shared/policies/tool-capability-policy.md)
- [plugins/superleads/skills/using-superleads/SKILL.md](plugins/superleads/skills/using-superleads/SKILL.md)
- [requirements.txt](requirements.txt)
- [scripts/preflight_capabilities.py](scripts/preflight_capabilities.py)
- [shared/policies/platform-adapters.md](shared/policies/platform-adapters.md)
- [shared/policies/tool-capability-policy.md](shared/policies/tool-capability-policy.md)
- [tests/test_capability_adapter_observation_binding.py](tests/test_capability_adapter_observation_binding.py)
- [tests/test_preflight_capabilities.py](tests/test_preflight_capabilities.py)

</details>



## Purpose and Scope
This document defines the technical architecture of the Superleads capability preflight engine (`scripts/preflight_capabilities.py`), the capability-to-layer permission contracts (`shared/policies/tool-capability-policy.md`), and cross-platform adapter resolution rules (`shared/policies/platform-adapters.md`). It details how runtime hosts are identified, how tool availability and adapter reports are validated, and how formal research blocks or falls back when prerequisites are missing.

Sources: `scripts/preflight_capabilities.py:1-50()`, `shared/policies/tool-capability-policy.md:1-45()`, `shared/policies/platform-adapters.md:1-20()`

---

## 1. Preflight Engine Implementation (`preflight_capabilities.py`)

The preflight engine inspects host execution payloads to verify whether required canonical tool capabilities are `available`, `missing`, or `unknown`. The core orchestration resides in `scripts/preflight_capabilities.py`, which normalizes status strings, resolves session artifact directories, validates capability adapter reports, and determines formal research readiness (`ready`, `blocked`, or `not_assessed`).

```mermaid
graph TD
    A["Raw Run Payload"] --> B["_is_not_assessed_payload()"]
    B -- "Not Assessed" --> C["Return not_assessed status"]
    B -- "Assessable Signal" --> D["resolve_session_artifact_dir()"]
    D --> E["_adapter_reports_from_payload()"]
    E --> F["resolve_capability_adapter_reports()"]
    F --> G["Normalize Capabilities & Check Formal Research"]
    G --> H["Return Preflight Result JSON"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 1: Preflight evaluation flow from raw payload assessment to capability normalization.*

Sources: `scripts/preflight_capabilities.py:28-120()`

### Status Normalization and Assessment Gates
Status strings received from host payloads are processed by `normalize_status()` against defined sets (`AVAILABLE` and `UNAVAILABLE`). Unrecognized values default to `"unknown"`. Payloads lacking any assessable capability signal or adapter report are marked as `not_assessed` via `_is_not_assessed_payload()` rather than erroneously flagged as missing.

Sources: `scripts/preflight_capabilities.py:75-112()`

---

## 2. Tool Capability Policies and Permission Contracts

Superleads enforces strict boundaries on what downstream data layers a tool capability can support. These rules prevent search snippets or unverified tool outputs from being escalated into formal evidence (`Claim` or `Assessment`).

| Capability | Highest Allowed Layer | Operational Rule |
|---|---|---|
| `search.web` | Candidate Pool / `SearchLog` | Never supports `Claim`. |
| `source.open` | `Observation` | Can create `Source` and `Observation`. |
| `browser.render` | `Observation` | Can create `Source` and `Observation`. |
| `document.extract` | `Observation` | Can create document `Source` and `Observation`. |
| `image.inspect` | `Observation` / Candidate clue | OCR/visual text only; never supports formal `Claim`, trademark ownership, or `ready` contact status. |
| `mail.read` | Inquiry / source-note contact | Read-only inbound mail excerpts only; never supports formal `Claim`, Assessment basis, or `ready`. |
| `registry.lookup` | `Observation` | Can support entity claims. |
| `trademark.lookup` | `Observation` | Can support brand/trademark claims. |
| `maps.lookup` | `Observation` | Can support map address/phone claims. |

Sources: `shared/policies/tool-capability-policy.md:25-45()`

### Formal Research Prerequisites
Formal public-source foreign-trade research (covering bulk customer development, background research, and product-market analysis) strictly requires both `search.web` and at least one source-opening capability (`source.open`, `browser.render`, or `document.extract`). If either prerequisite is genuinely missing after retry exhaustion, formal research is blocked, and the engine returns `FORMAL_RESEARCH_MESSAGE`.

Sources: `shared/policies/tool-capability-policy.md:46-61()`, `scripts/preflight_capabilities.py:18-24()`

---

## 3. Platform Adapters and Cross-Platform Rules

Platform adapters map host-specific tool inventories to Superleads canonical capabilities without relying on third-party Model Context Protocol (MCP) integrations.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        N1["User asks for Web Search / Source Fetch"]
    end
    subgraph CodeEntitySpace
        C1["Run.platform (Canonical Host ID)"] --> C2["adapter_reports_from_run()"]
        C2 --> C3["resolve_capability_adapter_reports()"]
        C3 --> C4["preflight_capabilities.preflight()"]
        C4 --> C5["codex_cli_web_run / codex_cli_native_web_search"]
    end
    N1 --> C1

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 2: Bridging natural-language host requests to canonical preflight and adapter resolution code entities.*

Sources: `shared/policies/platform-adapters.md:1-17()`, `scripts/preflight_capabilities.py:10-16()`

### Host Identity and Native Handlers
* **`Run.platform`**: Records the canonical ID of the runtime host (`codex_cli`, `chatgpt_desktop`, `claude_code`, `hermes`, `workbuddy`), determined by tools actually exposed in the session rather than installation origin.
* **Codex CLI (`codex_cli_web_run` & `codex_cli_native_web_search`)**: Maps verified `web__run.search_query` to `search.web` and `web__run.open` to `source.open` when a non-empty verbatim excerpt, URL, and locator are present.
* **Codex CLI Shell HTTP Source Open**: Permits `source.open` via read-only `curl`, `wget`, or `python_requests` `GET` requests against public URLs, without granting `search.web`.

Sources: `shared/policies/platform-adapters.md:9-105()`

---

## 4. Failure Recovery, Retry Budgets, and Blocked Formal Research

When a tool call fails, preflight and runtime policies distinguish between true capability absence and transient call failures:
1. **Missing Capability**: Unexposed tools, `missing-tool` responses, or HTTP 404 errors indicate capability absence. These are not retried.
2. **Transient Call Failure**: Timeouts, rate limits, HTTP 5xx errors, or adapter-internal exceptions indicate the capability exists but the call failed.
   * **Retry Budget**: The same capability may be retried up to 3 times per Run.
   * **Query Rotation**: Each retry must alter the query string, language, `site:` restriction, or directory/association focus rather than repeating the exact request.

Sources: `shared/policies/tool-capability-policy.md:3-23()`, `shared/policies/platform-adapters.md:5-39()`

---

## 5. Capability Adapter Evaluation Cases and Testing

Capability adapter compliance is verified via test cases defined in `evals/cases/capability_adapter_cases.json` and unit-tested in `tests/test_preflight_capabilities.py`.

```mermaid
graph TD
    subgraph CodeEntitySpace
        T1["tests/test_preflight_capabilities.py"] --> T2["PreflightCapabilitiesTest"]
        T2 --> T3["preflight_capabilities.preflight()"]
        T3 --> F1["evals/fixtures/preflight_canonical_search_only.json"]
        T3 --> F2["evals/fixtures/preflight_codex_web_run_open_source_verified.json"]
        T3 --> F3["evals/cases/capability_adapter_cases.json"]
    end

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Diagram 3: Testing and evaluation architecture linking test suites, preflight logic, and JSON fixtures.*

### Key Test Fixtures & Assertions
* **`canonical_search_only`**: Asserts that `search.web` being available without `source.open` correctly blocks formal research (`formal_research_status: blocked`) with code `formal_research_source_open_capability_missing`.
* **`codex_web_run_open_source_verified`**: Asserts that valid `web__run` search and source opening reports yield `ready` status.
* **`codex_shell_http_post_method_rejected`**: Asserts that unauthorized POST requests under shell HTTP source opening are rejected with code `codex_shell_http_request_method_not_allowed`.

Sources: `evals/cases/capability_adapter_cases.json:1-138()`, `tests/test_preflight_capabilities.py:28-157()`

---

# Page: Execution State and Budgets

# Execution State and Budgets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/user_visible_outputs/fail_bulk_customer_adapter_error_language.md](evals/user_visible_outputs/fail_bulk_customer_adapter_error_language.md)
- [plugins/superleads/scripts/superleads_task_modes.py](plugins/superleads/scripts/superleads_task_modes.py)
- [plugins/superleads/shared/internal-stages/executing-research-plans.md](plugins/superleads/shared/internal-stages/executing-research-plans.md)
- [scripts/route_superleads_intake.py](scripts/route_superleads_intake.py)
- [scripts/superleads_execution_state.py](scripts/superleads_execution_state.py)
- [shared/internal-stages/executing-research-plans.md](shared/internal-stages/executing-research-plans.md)
- [shared/internal-stages/writing-research-plans.md](shared/internal-stages/writing-research-plans.md)
- [shared/references/default-discovery-reference.md](shared/references/default-discovery-reference.md)
- [tests/test_superleads_execution_state.py](tests/test_superleads_execution_state.py)
- [tests/test_superleads_task_modes.py](tests/test_superleads_task_modes.py)

</details>



This technical documentation page covers section 4.2 of the Superleads architecture, detailing the implementation of bounded research run states, task mode classification, URL canonicalization, source caching deduplication, tool-call budgets, and execution checkpoints. The primary runtime modules discussed are `scripts/superleads_execution_state.py` and `scripts/superleads_task_modes.py` (along with their plugin distribution mirrors under `plugins/superleads/scripts/`).

---

## 1. Task Mode Classification and Intake Parsing

Before any research execution state is initialized, user prompts are classified into discrete task modes by `scripts/superleads_task_modes.py` [scripts/superleads_task_modes.py:206-215](). The router distinguishes between metadata requests, material triage, quick discovery snapshots, and formal research tasks.

### Task Modes and Routing Logic

The system recognizes four execution intent categories defined in `TASK_MODES`:
- `metadata`: Handles version checks, capability queries, help commands, and status requests without executing operational side-effects [plugins/superleads/scripts/superleads_task_modes.py:12-17]().
- `material_triage`: Handles raw file attachments (`.pdf`, `.xlsx`, `.png`) without triggering broad web discovery [plugins/superleads/scripts/superleads_task_modes.py:191-203]().
- `discovery_snapshot`: Handles breadth-first candidate pool generation based on product and market criteria [shared/internal-stages/executing-research-plans.md:13-22]().
- `formal_research`: Triggers deep due diligence, L2 contact ownership verification, and formal reporting [tests/test_superleads_task_modes.py:110-127]().

```mermaid
graph TD
    UserIntake["User Intake Prompt"] --> DetectLang["detect_language()"]
    UserIntake --> ClassifyTask["classify_task_mode()"]
    
    ClassifyTask --> IsMetadata{_is_metadata_request?}
    IsMetadata -- Yes --> ModeMeta["metadata"]
    IsMetadata -- No --> IsFormal{_contains(text, _FORMAL_MARKERS)}
    
    IsFormal -- Yes --> ModeFormal["formal_research"]
    IsFormal -- No --> IsMaterial{_is_level_material_only?}
    
    IsMaterial -- Yes --> ModeTriage["material_triage"]
    IsMaterial -- No --> ModeSnapshot["discovery_snapshot"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class UserIntake,DetectLang,ClassifyTask default;
```
*Diagram 1: Natural Language Space to Code Entity Space mapping user prompts to execution task modes via `classify_task_mode()`.*

### Sources
- `scripts/superleads_task_modes.py:1-221`
- `plugins/superleads/scripts/superleads_task_modes.py:1-215`
- `tests/test_superleads_task_modes.py:110-127`

---

## 2. Execution State Architecture and Run Record

Once a research intent is established, `scripts/superleads_execution_state.py` creates a run-local execution dictionary that tracks query groups, budgets, metrics, and phase progression [scripts/superleads_execution_state.py:143-158]().

### Run State Structure

A run state record maintains strict boundaries across the following components:
- `run_id`: Unique string identifier for the research session [scripts/superleads_execution_state.py:154-156]().
- `query_groups`: List of structured search operations, each governed by `group_id`, `execution_order` (`independent` or `serial`), `status`, and `candidate_limit` [scripts/superleads_execution_state.py:75-107]().
- `budget`: Finite limits restricting tool executions, candidate counts, and core page openings [scripts/superleads_execution_state.py:118-134]().
- `source_cache`: Dictionary storing canonicalized URL entries to prevent duplicate requests within the same run [tests/test_superleads_execution_state.py:35-73]().
- `metrics`: Counters tracking cache hits, search successes, source restrictions, and operation durations [scripts/superleads_execution_state.py:53-72]().

### Research Phases

Execution progresses through strict lifecycle phases defined in `PHASES` [scripts/superleads_execution_state.py:17]():

| Phase Name | Description |
| :--- | :--- |
| `intake` | Validates brief requirements and establishes initial query parameters. |
| `breadth_search` | Executes broad candidate collection across approved sources [shared/internal-stages/executing-research-plans.md:22](). |
| `source_verification` | Opens and inspects candidate URLs, creating structured Observations [shared/internal-stages/executing-research-plans.md:22](). |
| `supplement` | Executes optional L1/L2 auxiliary signals (e.g., social or trade records) upon user request [shared/references/default-discovery-reference.md:101](). |
| `serial_decision` | Evaluates identity merges, conflict resolutions, and claim promotions [shared/internal-stages/executing-research-plans.md:22](). |
| `completed` | Finalizes audits and triggers workbook/markdown export pipelines. |

```mermaid
graph LR
    PhaseIntake["intake"] --> PhaseBreadth["breadth_search"]
    PhaseBreadth --> PhaseVerify["source_verification"]
    PhaseVerify --> PhaseSupplement["supplement"]
    PhaseSupplement --> PhaseSerial["serial_decision"]
    PhaseSerial --> PhaseCompleted["completed"]

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
    class PhaseIntake,PhaseBreadth,PhaseVerify,PhaseSupplement,PhaseSerial,PhaseCompleted default;
```
*Diagram 2: Research phase transition sequence enforced by `superleads_execution_state.py`.*

### Sources
- `scripts/superleads_execution_state.py:16-158`
- `tests/test_superleads_execution_state.py:35-73`
- `shared/internal-stages/executing-research-plans.md:22`

---

## 3. URL Canonicalization and Source Caching

To prevent redundant network calls and enforce strict same-run isolation, `scripts/superleads_execution_state.py` provides `normalize_run_url()` [scripts/superleads_execution_state.py:34-50]().

### Canonicalization Rules

When a tool successfully opens an HTTP(S) URL, the URL undergoes deterministic transformation:
1. **Scheme & Hostname**: Extracted and folded to lowercase [scripts/superleads_execution_state.py:42-43](). Non-HTTP(S) or missing hostnames trigger a `ValueError` [scripts/superleads_execution_state.py:44-45]().
2. **Port & Path**: Explicit ports are retained; trailing slashes on paths are stripped [scripts/superleads_execution_state.py:46-47]().
3. **Query Parameters**: Parsed via `parse_qsl()`, sorted alphabetically by key and value, and re-encoded via `urlencode(..., doseq=True)` to ensure parameter-order independence [scripts/superleads_execution_state.py:48]().
4. **Fragments**: Ordinary document anchors (e.g., `#about`) are stripped because they reference positions within the same document [scripts/superleads_execution_state.py:37-39](). However, Single Page Application (SPA) hash-routes (beginning with `/#/` or `#!/`) are preserved because they render distinct view states [scripts/superleads_execution_state.py:39]().

### Source Cache Deduplication & Subject Conflicts

The `add_opened_source()` function inspects the canonicalized cache key against the `source_cache` mapping [tests/test_superleads_execution_state.py:35-73](). If a URL has already been opened in the current run:
- If the `source_subject` matches, the cache records a hit (`cache_hit_count`), appends the query group ID to the cache entry, and reuses the cached content without reopening the network resource [tests/test_superleads_execution_state.py:35-73]().
- If the `source_subject` differs for the same canonical URL, the cache rejects reuse with a `source_subject_conflict` status, incrementing `unconfirmed_or_conflict_count` [tests/test_superleads_execution_state.py:74-104]().

### Sources
- `scripts/superleads_execution_state.py:34-50`
- `tests/test_superleads_execution_state.py:35-175`

---

## 4. Bounded Execution and Tool Budgets

To protect hosts from runaway loops and unconstrained execution, Superleads enforces strict operational budgets.

### L2 Tool-Call Budgets

For formal research tasks (`task_mode == "formal_research"`), tool consumption is restricted by `max_tool_calls_per_run` [scripts/superleads_execution_state.py:126-134]().
- **Default Allowance**: `DEFAULT_L2_MAX_TOOL_CALLS` is set to `160` [scripts/superleads_execution_state.py:29]().
- **Hard Ceiling**: `MAX_L2_MAX_TOOL_CALLS` is set to `240` [scripts/superleads_execution_state.py:30](). Values exceeding this threshold raise a `ValueError` [scripts/superleads_execution_state.py:132-133]().
- **Counted Operations**: Only core telemetry operations defined in `COUNTED_L2_OPERATIONS` (`search.web` and `source.open`) consume the L2 tool allowance [scripts/superleads_execution_state.py:28](). File writes, validation scripts, schema checks, and audit runners do not consume this quota [shared/internal-stages/executing-research-plans.md:25]().

### Sources
- `scripts/superleads_execution_state.py:28-31, 118-134`
- `shared/internal-stages/executing-research-plans.md:24-27`

---

## 5. Checkpoints, Phases, and Next-Step Menus

Execution state supports interruption recovery and structured user guidance through checkpoints and next-step menus.

### Checkpoints and State Persistence

At phase boundaries, state checkpoints are captured via `snapshot_checkpoint()` and can be restored using `restore_checkpoint()` [tests/test_superleads_execution_state.py:27-28](). Interrupted runs resume only incomplete query groups from the last valid same-run checkpoint [shared/internal-stages/executing-research-plans.md:22]().

### Next-Step Menus

When a `discovery_snapshot` completes a batch of at least 10 candidates, the runtime surfaces a non-blocking next-step menu [shared/references/default-discovery-reference.md:85-95](). This menu outlines valid continuation paths—such as expanding scale up to `MAX_EXPANSION_SCALE` (500), shifting search combinations, or initiating formal deep verification—without blocking user interaction or requiring an interactive selection prompt [shared/references/default-discovery-reference.md:85-97]().

### Sources
- `scripts/superleads_execution_state.py:19-31`
- `tests/test_superleads_execution_state.py:23-28`
- `shared/references/default-discovery-reference.md:85-97`

---

# Page: No-Script Fallback and Artifact Delivery Ladder

# No-Script Fallback and Artifact Delivery Ladder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/superleads/shared/internal-stages/exporting-lead-workbooks.md](plugins/superleads/shared/internal-stages/exporting-lead-workbooks.md)
- [plugins/superleads/shared/references/batch-discovery-execution.md](plugins/superleads/shared/references/batch-discovery-execution.md)
- [plugins/superleads/shared/references/no-script-delivery-contract.md](plugins/superleads/shared/references/no-script-delivery-contract.md)
- [plugins/superleads/shared/references/using-superleads-formal-delivery.md](plugins/superleads/shared/references/using-superleads-formal-delivery.md)
- [plugins/superleads/skills/researching-customer-background/SKILL.md](plugins/superleads/skills/researching-customer-background/SKILL.md)
- [scripts/audit_delivery.py](scripts/audit_delivery.py)
- [scripts/audit_product_market_analysis.py](scripts/audit_product_market_analysis.py)
- [scripts/schema_validation.py](scripts/schema_validation.py)
- [shared/internal-stages/exporting-lead-workbooks.md](shared/internal-stages/exporting-lead-workbooks.md)
- [shared/policies/cross-platform-rules.md](shared/policies/cross-platform-rules.md)
- [shared/references/no-script-delivery-contract.md](shared/references/no-script-delivery-contract.md)
- [tests/test_export_workbook_fallback.py](tests/test_export_workbook_fallback.py)
- [tests/test_schema_validation.py](tests/test_schema_validation.py)
- [tests/test_zero_config_export.py](tests/test_zero_config_export.py)

</details>



## Purpose and Scope

This page defines the architectural contract and runtime execution pathways for Superleads when deterministic script execution is partially or fully unavailable. It covers the authoritative **No-Script Delivery Contract**, the **Artifact-Directory Ladder** for organizing output file paths, and the **Zero-Config Export** fallback behavior for multi-format workbook and CSV deliverables. 

These mechanisms ensure that even in restricted host environments where Python scripts (such as `export_workbook.py` or `export_superleads_markdown.py`) cannot execute, Superleads maintains strict data boundaries, proper disclosure semantics, and reliable user-visible deliverables.

Sources: `shared/references/no-script-delivery-contract.md:1-12` [], `shared/internal-stages/exporting-lead-workbooks.md:13-41` []

---

## 1. The No-Script Delivery Contract

When the host environment lacks the runtime prerequisites (e.g., missing interpreter access or restricted execution permissions) to run deterministic validation and export scripts, Superleads falls back to the manual **No-Script Delivery Contract**. 

### Core Tenets
- **Identical Boundaries**: The no-script fallback path enforces the exact same route, evidence, identity, contact, review, audit, delivery-status, and user-visible output boundaries as the script-driven path [shared/references/no-script-delivery-contract.md:13-18] (). It is an execution capability fallback, not a relaxation of evidence standards [shared/references/no-script-delivery-contract.md:16-18] ().
- **Required Self-Check**: Before delivering facts to the user, the agent must perform a manual self-check ensuring that product/market scopes are explicit, facts are tied to actually opened sources with preservation of locators and timestamps, entity resolutions are maintained, and procurement intents or tax/logistics conclusions are never inferred without direct evidence [shared/references/no-script-delivery-contract.md:20-35] ().

### Accurate Disclosure Vocabulary
When scripts cannot run, the response must state precisely one of two exact disclosures depending on what tier of validation executed [shared/references/no-script-delivery-contract.md:36-45] ():
1. `本环境未运行确定性校验`: Used when the deterministic validation chain did not run at all [shared/references/no-script-delivery-contract.md:40-41] ().
2. `本次已完成核心业务规则校验；补充结构检查未运行。`: Used when core business rules ran and passed, but supplemental structural checks were unavailable [shared/references/no-script-delivery-contract.md:42-45] ().

> **Prohibition**: Internal details such as module names, package files, installation commands, or interpreter paths must never be exposed in user-visible text [shared/references/no-script-delivery-contract.md:46-49] ().

Sources: `shared/references/no-script-delivery-contract.md:1-49` []

---

## 2. Artifact-Directory Ladder

File deliveries follow a strict fallback hierarchy to determine where generated workbooks and Markdown reports are saved [shared/references/no-script-delivery-contract.md:59-71] ():

```mermaid
graph TD
    A["Start Artifact Delivery"^^.s] --> B{"Check session_artifact_dir / SUPERLEADS_SESSION_ARTIFACT_DIR"^^.s}
    B -- "Existing Writable Directory" --> C["Use Explicit Session Artifact Dir"^^.s]
    B -- "Empty / Unavailable" --> D{"Check Current Writable Workspace Root (cwd)"^^.s}
    D -- "Writable Workspace Root Available" --> E["Use Workspace Root"^^.s}
    D -- "Workspace Not Writable" --> F["Fallback to In-Chat Table (对话内工作表)"^^.s]
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
```
*Figure 4.3.1: Artifact-Directory Ladder resolution flow connecting environment variables to storage outputs.*

### Ladder Tiers
1. **Explicit Session Artifact Directory**: The directory specified by `session_artifact_dir` or the `SUPERLEADS_SESSION_ARTIFACT_DIR` environment variable, provided it points to an existing writable directory [shared/references/no-script-delivery-contract.md:59-63] ().
2. **Workspace Root (CWD)**: The current writable workspace root directory [shared/references/no-script-delivery-contract.md:63-64] (). 
   - *Constraint*: Model-owned temporary subdirectories such as `work/`, `tmp/`, or `out/` are strictly prohibited as delivery locations [shared/references/no-script-delivery-contract.md:67-68] ().
3. **In-Chat Table (`对话内工作表`)**: Used only when neither file-writing level is usable [shared/references/no-script-delivery-contract.md:64-65] (). In-chat tables are source-status summaries and must not use custom worksheet or column names that mimic a formal workbook [shared/internal-stages/exporting-lead-workbooks.md:41-47] ().

Sources: `shared/references/no-script-delivery-contract.md:59-76` [], `shared/internal-stages/exporting-lead-workbooks.md:67-72` []

---

## 3. Zero-Config Export and Workbook Fallback Behavior

When exporting workbooks via scripts like `scripts/export_workbook.py` or product-market exporters, Superleads implements a robust zero-config export strategy governed by cross-platform runtime rules [shared/policies/cross-platform-rules.md:3-10] ().

### Runtime Interpreter and Dependency Rules
- **Host Runtime**: Superleads leverages the host's pre-exposed interpreter (`宿主自带 runtime 解释器`) [shared/policies/cross-platform-rules.md:4] ().
- **No Runtime Installation**: Scripts and agents are strictly prohibited from installing missing packages at runtime, creating temporary dependency directories, setting `PYTHONPATH`, or borrowing external virtual environments [shared/policies/cross-platform-rules.md:4] ().

### Zero-Config Format Fallback (`--format auto`)
The workbook exporter defaults to `--format auto` (or omitted format) [shared/internal-stages/exporting-lead-workbooks.md:29-30] ():
- **XLSX Mode**: Writes an `.xlsx` workbook when `openpyxl` is available in the host environment [shared/policies/cross-platform-rules.md:8] ().
- **CSV Fallback**: Automatically falls back to UTF-8-SIG CSV files without requiring global package installations if `openpyxl` is missing [shared/policies/cross-platform-rules.md:8] ().
- **Explicit Override**: `--format xlsx` forces XLSX output, failing explicitly rather than silently downgrading to CSV if dependencies are unavailable [shared/internal-stages/exporting-lead-workbooks.md:31-32] ().

```mermaid
graph TD
    A["Invoke export_workbook.py --format auto"^^.s] --> B{"Check openpyxl Availability in Host Interpreter"^^.s}
    B -- "Available" --> C["Generate Standard XLSX Workbook (.xlsx)"^^.s]
    B -- "Unavailable / Missing" --> D["Fallback to UTF-8-SIG CSV (.csv)"^^.s]
    C --> E["Write to session_artifact_dir / workspace root"^^.s]
    D --> E
    
    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
```
*Figure 4.3.2: Zero-config format resolution during workbook generation.*

Sources: `shared/policies/cross-platform-rules.md:3-10` [], `shared/internal-stages/exporting-lead-workbooks.md:29-41` []

---

## Summary of Delivery Fallback States

| Execution Context | Exporter Script Status | Fallback Tier | User-Facing Disclosure / Note |
| :--- | :--- | :--- | :--- |
| Full Environment | Successful execution | Session Artifact Directory | Full audited deliverables (Workbook + Markdown) |
| Missing `openpyxl` | `export_workbook.py` runs with CSV fallback | Session Artifact Directory / Workspace Root | UTF-8-SIG CSV files generated without error |
| Restricted Interpreter | Script execution blocked | No-Script Manual Self-Check | `本环境未运行确定性校验` [shared/references/no-script-delivery-contract.md:40-41] () |
| Partial Script Failure | Core validation passed, export failed | Workspace Root / In-Chat Table | `本次已完成核心业务规则校验；补充结构检查未运行。` [shared/references/no-script-delivery-contract.md:42-45] () |

Sources: `shared/references/no-script-delivery-contract.md:36-57` [], `shared/internal-stages/exporting-lead-workbooks.md:29-41` []

---

# Page: Data Model, Validation and Auditing

# Data Model, Validation and Auditing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/_superleads_common.py](scripts/_superleads_common.py)
- [scripts/audit_delivery.py](scripts/audit_delivery.py)
- [scripts/audit_product_market_analysis.py](scripts/audit_product_market_analysis.py)
- [scripts/export_workbook.py](scripts/export_workbook.py)
- [scripts/schema_validation.py](scripts/schema_validation.py)
- [scripts/validate_research_graph.py](scripts/validate_research_graph.py)
- [shared/policies/cross-platform-rules.md](shared/policies/cross-platform-rules.md)
- [shared/schemas/research-graph.schema.json](shared/schemas/research-graph.schema.json)
- [tests/test_schema_validation.py](tests/test_schema_validation.py)
- [tests/test_zero_config_export.py](tests/test_zero_config_export.py)

</details>



## Purpose and Scope
This section provides a high-level overview of the Superleads JSON graph data model and the rigorous gate chain that governs how data flows from raw intake and collection through validation and auditing, culminating in delivery and export. Superleads models research sessions as interconnected JSON graphs (`ResearchGraph` and `ProductMarketAnalysisGraph`) defined by strict local JSON schemas. Before any artifact can be exported to spreadsheets or Markdown reports, it must successfully pass through a deterministic validation and delivery audit pipeline.

For deep technical details, schema definitions, validation rules, and consistency scripts, see the respective child pages:
- [Schemas and Graph Structures](#5.1)
- [Graph Validation and Delivery Audit](#5.2)
- [Rule Ownership and Consistency Checks](#5.3)

---

## 5.1 Schemas and Graph Structures

Superleads structures all domain state inside JSON graph documents. These documents tie together runs, briefs, plans, candidates, sources, observations, entities, claims, and contact points [scripts/_superleads_common.py:89-95](). The schema repository under `shared/schemas/` houses Draft 2020-12 compatible JSON schemas (`research-graph.schema.json`, `product-market-analysis.schema.json`, `run.schema.json`, `plan.schema.json`, and `brief.schema.json`) [shared/schemas/research-graph.schema.json:1-10]().

To maintain hermetic portability across agent environments, schema validation is handled locally by `scripts/schema_validation.py`, which resolves references without contacting external URIs or requiring active network access [scripts/schema_validation.py:1-21]().

For detailed schema definitions, referencing strategies, and field specifications, see [Schemas and Graph Structures](#5.1).

```mermaid
graph TD
    A["UserIntake / NL Input"] --> B["schema_validation.py"]
    B --> C["shared/schemas/research-graph.schema.json"]
    B --> D["shared/schemas/run.schema.json"]
    B --> E["shared/schemas/brief.schema.json"]
    B --> F["shared/schemas/plan.schema.json"]
    C --> G["ResearchGraph JSON Document"]
```
*Figure 5.1: Schema validation and graph loading structure connecting `schema_validation.py` to graph schemas.*

Sources: `scripts/schema_validation.py:1-21`, `shared/schemas/research-graph.schema.json:1-10`, `scripts/_superleads_common.py:89-95`

---

## 5.2 Graph Validation and Delivery Audit

The core quality control mechanism in Superleads is a sequential gate chain: **Validate → Audit → Export**. 

1. **Validation (`validate_research_graph.py`)**: Checks structural integrity, foreign key references among ID fields, anchor text constraints, and translation derivations [scripts/validate_research_graph.py:1-74]().
2. **Delivery Audit (`audit_delivery.py` / `audit_product_market_analysis.py`)**: Evaluates whether the validated graph meets readiness conditions for formal business delivery, verifying minimum content presence, review provenance, and evidence support scopes [scripts/audit_delivery.py:1-42](), [scripts/audit_product_market_analysis.py:1-19]().
3. **Export (`export_workbook.py`)**: Consumes audited graphs to generate workbooks or markdown reports [scripts/export_workbook.py:1-32]().

```mermaid
graph TD
    RG["ResearchGraph JSON"] --> V["validate_research_graph.py"]
    V -->|Invariants Pass| A["audit_delivery.py"]
    A -->|Delivery Status Checked| E["export_workbook.py"]
    E --> W["XLSX/CSV Workbooks & Markdown Reports"]
```
*Figure 5.2: The validation, auditing, and export gate chain linking `validate_research_graph.py`, `audit_delivery.py`, and `export_workbook.py`.*

Sources: `scripts/validate_research_graph.py:1-74`, `scripts/audit_delivery.py:1-42`, `scripts/audit_product_market_analysis.py:1-19`, `scripts/export_workbook.py:1-32`

For comprehensive documentation on error codes, attestation requirements, and audit rules, see [Graph Validation and Delivery Audit](#5.2).

---

## 5.3 Rule Ownership and Consistency Checks

Because Superleads rules must be mirrored between the repository root (`SKILL.md`, `references/`, `scripts/`) and the packaged distribution mirror (`plugins/superleads/`), consistency maintenance is automated [plugins/superleads/]() (see [Rule Ownership and Consistency Checks](#5.3)). 

The repository maintains strict rule boundaries defined in `meta/rule-ownership.md`. Consistency check scripts (`scripts/check_superleads_rule_consistency.py` and test suites `tests/test_rule_consistency.py`) scan the codebase to prevent drift between root governance files and plugin runtime assets.

For information on rule synchronization, metadata contracts, and validation tests, see [Rule Ownership and Consistency Checks](#5.3).

Sources: `shared/policies/cross-platform-rules.md:1-10`

---

# Page: Schemas and Graph Structures

# Schemas and Graph Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/audit_delivery.py](scripts/audit_delivery.py)
- [scripts/audit_product_market_analysis.py](scripts/audit_product_market_analysis.py)
- [scripts/schema_validation.py](scripts/schema_validation.py)
- [shared/policies/cross-platform-rules.md](shared/policies/cross-platform-rules.md)
- [shared/references/output-schema.md](shared/references/output-schema.md)
- [shared/references/status-labels.md](shared/references/status-labels.md)
- [shared/schemas/brief.schema.json](shared/schemas/brief.schema.json)
- [shared/schemas/plan.schema.json](shared/schemas/plan.schema.json)
- [shared/schemas/research-graph.schema.json](shared/schemas/research-graph.schema.json)
- [shared/schemas/run.schema.json](shared/schemas/run.schema.json)
- [tests/test_schema_validation.py](tests/test_schema_validation.py)
- [tests/test_zero_config_export.py](tests/test_zero_config_export.py)

</details>



The purpose of this page is to document the structural data models and validation runtime underpinning Superleads. Located primarily in `shared/schemas/`, these JSON Schema files define the authoritative graph architecture for research sessions, execution plans, customer briefs, candidate pools, and product-market assessments. The loader utility `scripts/schema_validation.py` provides local reference resolution and validation without external network calls.

---

## 1. Core JSON Schema Specifications

Superleads structures all persistent state and inter-stage data exchanges as typed graph documents. The root schema definitions enforce strict property restrictions (`additionalProperties: false`) to prevent schema drift during multi-stage autonomous agent execution.

| Schema File | Primary Entity / Purpose | Key Properties & Contracts |
| :--- | :--- | :--- |
| `shared/schemas/research-graph.schema.json` | `ResearchGraph` container | `runs`, `briefs`, `plans`, `candidates`, `entities`, `sources`, `observations`, `claims`, `claim_evidence` [shared/schemas/research-graph.schema.json:66-78]() |
| `shared/schemas/run.schema.json` | `Superleads Run` lifecycle state | `run_id`, `status` (enum), `platform`, `capabilities`, `execution_state`, `tool_attempts`, `runtime_provenance` [shared/schemas/run.schema.json:7-118]() |
| `shared/schemas/plan.schema.json` | `Superleads Research Plan` | `plan_id`, `brief_id`, `query_groups`, `source_categories`, `contact_collection_targets`, `execution_budget` [shared/schemas/plan.schema.json:7-119]() |
| `shared/schemas/brief.schema.json` | `Superleads Research Brief` | `brief_id`, `task_mode`, `output_mode`, `contact_detail_level`, `background_research_target`, `single_company_target` [shared/schemas/brief.schema.json:7-64]() |

The `run.schema.json` file dictates valid run lifecycle states through its `status` enum (`scoped`, `planned`, `collecting`, `assessed`, `under_review`, `remediation_required`, `remediation_submitted`, `re_reviewed`, `checked`) [shared/schemas/run.schema.json:18-30](). It also enforces platform identifier rules ensuring `platform` matches lowercase ASCII identifiers while explicitly blocking raw command-line tools (`curl`, `wget`, `python_requests`) from masquerading as interactive platforms [shared/schemas/run.schema.json:39-47]().

Sources: `shared/schemas/research-graph.schema.json:1-185`, `shared/schemas/run.schema.json:1-184`, `shared/schemas/plan.schema.json:1-122`, `shared/schemas/brief.schema.json:1-232`

---

## 2. Local Schema Validation and Resolution Engine

The `scripts/schema_validation.py` module handles local JSON Schema validation. Because execution environments may run offline or restrict remote URI resolution, the loader relies exclusively on the packaged `shared/schemas/` directory [scripts/schema_validation.py:2-8]().

### Key Functions and Classes

* `SchemaResolutionError`: Raised when a local `$ref` pointer cannot be resolved or when the schema environment is missing required dependencies [scripts/schema_validation.py:18-20]().
* `_documents(schema_dir)`: Loads and parses all `*.schema.json` files in the target directory into an in-memory dictionary cache [scripts/schema_validation.py:22-32]().
* `_pointer_exists(...)`: Evaluates JSON Pointer fragments (RFC 6901) against local documents, handling escape sequences (`~1`, `~0`) [scripts/schema_validation.py:35-49]().
* `_rewrite_references(...)`: Rewrites cross-schema `$ref` values into bundled local definitions (`#/$defs/_superleads_local_schemas/...`) for older `jsonschema` versions lacking `referencing.Registry` support [scripts/schema_validation.py:65-89]().
* `_modern_validator(schema_path)`: Constructs a Draft 2020-12 validator using the modern `referencing` library and `Registry` [scripts/schema_validation.py:117-138]().
* `_validator(schema_path)`: Fallback factory function that attempts modern validation first, falling back to a fully bundled local schema graph if `referencing` is unavailable, or raising a neutral `SchemaResolutionError` (`补充形状校验档案不可用`) without exposing internal package manager commands [scripts/schema_validation.py:140-162]().

```
+-------------------------------------------------------------+
|                     schema_validation.py                    |
+-------------------------------------------------------------+
       |
       v
+-----------------------+     Modern Environment     +-------------------------+
| _documents(schema_dir)|--------------------------->| _modern_validator()     |
+-----------------------+                            | (referencing.Registry)  |
       |                                             +-------------------------+
       | Fallback / Legacy
       v
+-----------------------+                            +-------------------------+
| _bundled_schema()     |--------------------------->| Draft202012Validator()  |
| (Rewrites to $defs)   |                            +-------------------------+
+-----------------------+
```

Sources: `scripts/schema_validation.py:1-186`, `tests/test_schema_validation.py:1-80`

---

## 3. Status Labels and Output Schema References

Semantic consistency across internal data models and user-visible reports is enforced by `shared/references/status-labels.md` and `shared/references/output-schema.md`.

### User-Visible Status Vocabulary (Slice AE)

To maintain clarity for business users while preserving strict internal validation states, Superleads maps internal enums to 11 canonical user-visible status words:

| User-Visible Status Word (用户可见状态) | Semantic Meaning (人话含义) |
| :--- | :--- |
| **已有明确依据** | Opened/recorded sources support the field without degradation. |
| **按已知数据计算** | Computed from verified figures using explicit formulas. |
| **多来源方向一致** | Multiple weak independent sources point to the same conclusion. |
| **可作为线索** | Public signals or reference sources available for verification. |
| **需补充资料** | Missing user, product, technical, or trade materials. |
| **需权威/专业复核** | Requires certification bodies, customs brokers, carriers, or legal review. |
| **资料过旧需复核** | Source data is stale or exceeds the factual review window. |
| **来源受限** | Paywall, login wall, snippet-only, or unopened source. |
| **说法冲突待复核** | Conflicting evidence across different sources or dates. |
| **本轮未执行** | Module was not executed during this run. |
| **暂不适用** | Not applicable under current product brief or trade route. |

### Output Workbooks and Markdown Routes

The `output-schema.md` reference defines the expected Excel workbook sheets (using Chinese business terminology) and unified Markdown structures (`export_superleads_markdown.py`) [shared/references/output-schema.md:1-57](). For instance, default discovery workbooks export sheets such as `发现候选池`, `联系方式汇总`, `官网与来源链接`, `搜索覆盖与收敛`, `待核查事项`, `已排除客户`, and `风险与说明` [shared/references/output-schema.md:5-14]().

Sources: `shared/references/status-labels.md:1-108`, `shared/references/output-schema.md:1-112`

---

## 4. Bridge: Natural Language Space to Code Entity Space

The following diagram illustrates how user natural-language instructions map through intake classification into concrete schema entities within `ResearchGraph` and its sub-schemas.

```
Title: "NaturalLanguageToIntakeMapping"

"UserNaturalLanguagePrompt" --> [route_superleads_intake.py]
[route_superleads_intake.py] -->|"Classifies Route"| "BriefSchema"["brief.schema.json (Brief)"]
"BriefSchema" --> "PlanSchema"["plan.schema.json (ResearchPlan)"]
"PlanSchema" --> "RunSchema"["run.schema.json (SuperleadsRun)"]
"RunSchema" --> "ResearchGraph"["research-graph.schema.json (ResearchGraph Container)"]
"ResearchGraph" --> "Candidates"["CandidateSignalItem & CandidateSignalState"]
```

Sources: `shared/schemas/brief.schema.json:1-232`, `shared/schemas/plan.schema.json:1-122`, `shared/schemas/run.schema.json:1-184`, `shared/schemas/research-graph.schema.json:1-185`

---

## 5. Bridge: Validation Gate and Data Flow

This diagram traces how unstructured or semi-structured agent outputs pass through the local validation loader and audit gates before producing final markdown or workbook deliverables.

```
Title: "SchemaValidationAndAuditGateFlow"

"RawAgentOutput" --> "schema_validation.py"["schema_validation.py (_validator)"]
"schema_validation.py" -->|"Validation Error"| "SchemaResolutionError"["SchemaResolutionError / Error List"]
"schema_validation.py" -->|"Valid Graph"| "AuditEngines"["audit_delivery.py & audit_product_market_analysis.py"]
"AuditEngines" -->|"Audit Passed"| "Exporters"["export_workbook.py & export_superleads_markdown.py"]
"Exporters" --> "UserVisibleOutput"["validate_superleads_user_visible_output.py"]
```

Sources: `scripts/schema_validation.py:1-186`, `scripts/audit_delivery.py:1-560`, `scripts/audit_product_market_analysis.py:1-424`, `tests/test_schema_validation.py:1-80`

---

# Page: Graph Validation and Delivery Audit

# Graph Validation and Delivery Audit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/cases/minimum_gate_cases.json](evals/cases/minimum_gate_cases.json)
- [evals/fixtures/fail_market_trace_as_evidence.json](evals/fixtures/fail_market_trace_as_evidence.json)
- [evals/fixtures/fail_trace_as_evidence.json](evals/fixtures/fail_trace_as_evidence.json)
- [evals/fixtures/fail_trace_attempt_binding_missing.json](evals/fixtures/fail_trace_attempt_binding_missing.json)
- [evals/fixtures/fail_trace_empty_probe_used.json](evals/fixtures/fail_trace_empty_probe_used.json)
- [plugins/superleads/scripts/_superleads_common.py](plugins/superleads/scripts/_superleads_common.py)
- [plugins/superleads/scripts/audit_delivery.py](plugins/superleads/scripts/audit_delivery.py)
- [plugins/superleads/scripts/audit_product_market_analysis.py](plugins/superleads/scripts/audit_product_market_analysis.py)
- [plugins/superleads/scripts/export_product_market_workbook.py](plugins/superleads/scripts/export_product_market_workbook.py)
- [plugins/superleads/scripts/export_workbook.py](plugins/superleads/scripts/export_workbook.py)
- [plugins/superleads/scripts/validate_research_graph.py](plugins/superleads/scripts/validate_research_graph.py)
- [scripts/_superleads_common.py](scripts/_superleads_common.py)
- [scripts/audit_delivery.py](scripts/audit_delivery.py)
- [scripts/audit_product_market_analysis.py](scripts/audit_product_market_analysis.py)
- [scripts/export_workbook.py](scripts/export_workbook.py)
- [scripts/schema_validation.py](scripts/schema_validation.py)
- [scripts/validate_research_graph.py](scripts/validate_research_graph.py)
- [shared/policies/cross-platform-rules.md](shared/policies/cross-platform-rules.md)
- [tests/test_schema_validation.py](tests/test_schema_validation.py)
- [tests/test_zero_config_export.py](tests/test_zero_config_export.py)

</details>



## Purpose and Scope
This section covers the validation and auditing subsystems of Superleads, which enforce graph invariants, schema compliance, and delivery readiness before any research graph is exported to workbooks or Markdown reports. The primary modules involved are `scripts/validate_research_graph.py`, `scripts/audit_delivery.py`, `scripts/audit_product_market_analysis.py`, and supporting utility functions in `scripts/_superleads_common.py`. These components act as strict quality gates that block malformed data, unverified claims, or incomplete execution states from reaching user-facing deliverables.

Sources: `scripts/validate_research_graph.py:1-74]`, `scripts/audit_delivery.py:1-49]`, `scripts/audit_product_market_analysis.py:1-39]`, `scripts/_superleads_common.py:1-35]()`

---

## 1. Graph Invariant Validation (`validate_research_graph.py`)
The `validate_research_graph.py` script validates internal structural integrity and business rule invariants across a research graph JSON payload [scripts/validate_research_graph.py:2-74]().

### Key Structures and Rules
- **State Machine Enums**: Validates run and entity lifecycle states using `STATE_ENUM` (`scoped`, `planned`, `collecting`, `assessed`, `under_review`, `remediation_required`, `remediation_submitted`, `re_reviewed`, `checked`) [scripts/validate_research_graph.py:75]().
- **Review Statuses**: Enforces review finding lifecycles via `REVIEW_STATUS_ENUM` (`open`, `remediation_submitted`, `re_reviewed`, `verified_fixed`, `accepted_with_disclosure`, `rejected_with_reviewer_reason`) [scripts/validate_research_graph.py:76]().
- **Claim Predicates and Anchors**: Maps claim types to required semantic predicates (`CLAIM_TYPE_PREDICATES`) and verifies that claim values are lexically anchored in supporting excerpts (`PREDICATE_ANCHOR_LITERALS`) [scripts/validate_research_graph.py:93-127]().
- **Translation Integrity**: Traces translated claims back to non-translated original roots via `translated_support_has_original_root()` to ensure no information is hallucinated or unanchored during language translation [scripts/validate_research_graph.py:131-161]().

```mermaid
graph TD
    InputGraph["JSON Research Graph"] --> SchemaCheck["schema_validation_errors()"]
    SchemaCheck --> InvariantCheck["validate_graph()"]
    InvariantCheck --> StateValidate["Check STATE_ENUM & REVIEW_STATUS_ENUM"]
    InvariantCheck --> ClaimValidate["_claim_has_usable_assessment_support()"]
    ClaimValidate --> TranslationCheck["translated_support_has_original_root()"]
    TranslationCheck --> IssueList["Return List of Issues (Critical / Major)"]

    sub-graph Natural Language to Code
        "Research Graph Structure" --> validate_research_graph.py
        "Schema Compliance" --> schema_validation.py
        "Invariant Violations" --> issue["issue()"]
    end
```
Sources: `scripts/validate_research_graph.py:75-161]`, `scripts/schema_validation.py:1-35]()`

---

## 2. Delivery Readines Auditing (`audit_delivery.py`)
The `audit_delivery.py` script determines whether a bulk customer discovery graph meets the strict criteria required for formal delivery (`standard_development_list` or `full_review_package`) [scripts/audit_delivery.py:1-49]().

### Key Functions and Rules
- **Minimum Formal Content Check**: `_has_minimum_formal_content()` ensures the graph contains at least one `brief`, `plan`, `entity` (or `candidate`), and `assessment` [scripts/audit_delivery.py:74-84]().
- **Run Status Gate**: Requires the current run to have a status of `checked` and possess a valid `review_cycle_id`, `brief_id`, and `plan_id` [scripts/audit_delivery.py:130-150]().
- **Trace-Quality Major Filtering**: `_delivery_issue_blocks()` separates critical architectural violations from non-blocking trace-quality warnings using `is_non_blocking_trace_issue()` [scripts/audit_delivery.py:51-60](), [scripts/_superleads_common.py:71-88]().

```mermaid
graph TD
    AuditStart["audit_graph()"] --> MinContent["_has_minimum_formal_content()"]
    MinContent --> RunCheck["_current_run() Status == 'checked'"]
    RunCheck --> GateIssues["_formal_delivery_gate_issues()"]
    GateIssues --> SeverityFilter["_delivery_issue_blocks()"]
    SeverityFilter --> OutputVerdict["Pass / Fail Delivery Audit"]

    sub-graph Natural Language to Code
        "Formal Delivery Gate" --> audit_delivery.py
        "Non-blocking Warnings" --> is_non_blocking_trace_issue["_superleads_common.py:is_non_blocking_trace_issue()"]
        "Delivery Issues" --> issue["issue()"]
    end
```
Sources: `scripts/audit_delivery.py:51-150]`, `scripts/_superleads_common.py:71-88]()`

---

## 3. Product Market Analysis Auditing (`audit_product_market_analysis.py`)
The `audit_product_market_analysis.py` script audits `ProductMarketAnalysisGraph` instances specifically for the outbound market analysis route (`product_outbound_market_analysis`) [scripts/audit_product_market_analysis.py:1-41]().

### Delivery Statuses and Limitations
- **Delivery Statuses**: Recognizes `ready_with_limitations`, `blocked_needs_input`, and `needs_correction` [scripts/audit_product_market_analysis.py:20-24](). Pre-delivery statuses like `planning_only` and `draft_matrix` cannot be exported [scripts/audit_product_market_analysis.py:25]().
- **Limitation Tracking**: Categorizes evidence gaps using `LIMITATION_STATUSES` (e.g., `candidate`, `preliminary_reference`, `business_confirmation_required`, `technical_docs_required`) [scripts/audit_product_market_analysis.py:27-38]().
- **Freshness & Authority Validation**: Evaluates timestamp validity through `LIMITED_FRESHNESS_STATUSES` and source trustworthiness through `LIMITED_AUTHORITY_STATUSES` [scripts/audit_product_market_analysis.py:40-70]().

Sources: `scripts/audit_product_market_analysis.py:1-120]()`

---

## 4. Common Validation and Audit Helpers (`_superleads_common.py`)
The `_superleads_common.py` module supplies shared constants, schema paths, and diagnostic disclosures utilized across all validation scripts [scripts/_superleads_common.py:1-35]().

### Key Constants and Disclosures
- **Graph Array Keys**: `GRAPH_ARRAY_KEYS` defines the canonical ordered array keys expected in research graphs (`runs`, `briefs`, `plans`, `candidates`, `sources`, `observations`, `entities`, etc.) [scripts/_superleads_common.py:89-95]().
- **ID Fields**: `ID_FIELDS` maps array names to their primary key identifiers (`runs` $\rightarrow$ `run_id`, `briefs` $\rightarrow$ `brief_id`, etc.) [scripts/_superleads_common.py:97-107]().
- **Disclosures**: Defines fallback strings such as `DETERMINISTIC_VALIDATION_DISCLOSURE` ("本环境未运行确定性校验") and `SCHEMA_PROFILE_UNAVAILABLE_DISCLOSURE` ("本次已完成核心业务规则校验；补充结构检查未运行。") when optional validator dependencies are absent [scripts/_superleads_common.py:111-112]().

Sources: `scripts/_superleads_common.py:89-112]()`

---

## 5. Delivery Status Permissions and Attestation Requirements
To successfully clear the delivery audit, a graph must satisfy strict execution status permissions and human-in-the-loop attestation requirements:

1. **Execution State Permissibility**: Runs must transition from `scoped` $\rightarrow$ `planned` $\rightarrow$ `collecting` $\rightarrow$ `assessed` $\rightarrow$ `checked`. Bypassing intermediate states triggers critical audit failures [scripts/validate_research_graph.py:75](), [scripts/audit_delivery.py:130-135]().
2. **Review Attestations**: Formal delivery requires a valid review attestation record containing an approved conclusion (`passed`), verified review findings (`verified_fixed`), and proper provenance tracking (`declared_separate_session`) [scripts/_superleads_common.py:159-165]().
3. **Disclosure Attestation**: If the environment lacks full JSON schema validation dependencies, graphs must explicitly include `SCHEMA_PROFILE_UNAVAILABLE_DISCLOSURE` in their manifest disclosures to prevent unverified schema gaps from appearing as unannounced facts [scripts/_superleads_common.py:111-112](), [tests/test_zero_config_export.py:86-106]().

Sources: `scripts/audit_delivery.py:127-150]`, `scripts/_superleads_common.py:159-165]`, `tests/test_zero_config_export.py:86-106]()`

---

# Page: Rule Ownership and Consistency Checks

# Rule Ownership and Consistency Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/superleads/scripts/check_superleads_rule_consistency.py](plugins/superleads/scripts/check_superleads_rule_consistency.py)
- [plugins/superleads/scripts/superleads_execution_state.py](plugins/superleads/scripts/superleads_execution_state.py)
- [plugins/superleads/shared/references/default-discovery-reference.md](plugins/superleads/shared/references/default-discovery-reference.md)
- [plugins/superleads/shared/references/rule-ownership.md](plugins/superleads/shared/references/rule-ownership.md)
- [scripts/check_superleads_rule_consistency.py](scripts/check_superleads_rule_consistency.py)
- [shared/references/rule-ownership.md](shared/references/rule-ownership.md)
- [tests/test_rule_consistency.py](tests/test_rule_consistency.py)

</details>



This page details section 5.3 of the Superleads wiki: **Rule Ownership and Consistency Checks**. It documents the mechanisms in [`shared/references/rule-ownership.md`](), [`scripts/check_superleads_rule_consistency.py`](), and [`tests/test_rule_consistency.py`]() that maintain strict rule alignment, prevent duplication across layers, and keep SKILL files, reference notes, and root-to-plugin mirrors synchronized.

---

## 1. Purpose and Scope

As a multi-layer Skill Suite packaged for AI coding hosts (Claude Code, Codex, Hermes) [1](), Superleads distributes its runtime and guidance across several directories (`skills/`, `shared/`, `scripts/`, `plugins/`) [1](). Without strict ownership and automated consistency checks, instructions would easily drift between agent skill prompts, reference documentation, and deterministic Python validators.

The scope of rule ownership enforcement covers:
- **Authority Hierarchies**: Defining which directory level owns deterministic hard constraints versus business semantics or agent routing [shared/references/rule-ownership.md:1-14]().
- **Cross-Cutting Contracts**: Tracking single-source-of-truth references such as the no-script delivery contract, Markdown output layouts, and canonical script disclosures [shared/references/rule-ownership.md:15-27]().
- **Automated Consistency Testing**: Executing static and structural validations to ensure consumers correctly link to their authoritative contracts without duplication [scripts/check_superleads_rule_consistency.py:62-107]().

---

## 2. Rule Ownership Hierarchy

Superleads establishes a strict authority order when instructions appear across multiple layers. Lower layers must link to the authoritative layer rather than copy its detailed implementation [shared/references/rule-ownership.md:3-5]().

```mermaid
graph TD
    sub5[""SUPERLEADS_DEVELOPMENT_SPEC.md""] --> sub4[""skills/ (Agent Routing & Execution)""]
    sub4 --> sub3[""shared/policies/ & shared/references/ (Business Semantics)""]
    sub3 --> sub2[""shared/schemas/ (Data Shape)""]
    sub2 --> sub1[""scripts/ & evals/ (Deterministic Hard Constraints)""]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 5.3.1: Authority Hierarchy across Superleads Layers*

### Authority Order Table

| Rule Type | Authoritative Layer | Examples | Code / File Pointers |
| :--- | :--- | :--- | :--- |
| **Deterministic hard constraints** | `scripts/` + `evals/` | Search summaries cannot become facts; guessed emails/cross-entity contacts blocked; URL safety; default candidate minimum structures. | [`scripts/validate_research_graph.py`](), [`scripts/_superleads_common.py`]() [shared/references/rule-ownership.md:9]() |
| **Data shape** | `shared/schemas/` | Required fields, IDs, allowed status values, and object relationships. | [`shared/schemas/`] [shared/references/rule-ownership.md:10]() |
| **Business semantics** | `shared/policies/` + `shared/references/` | Weak-evidence handling, relevance meanings, public-signal interpretation, source boundaries. | [`shared/policies/`], [`shared/references/`] [shared/references/rule-ownership.md:11]() |
| **Agent routing and execution** | `skills/` | When to enter discovery, optional contact/identity guides, entry into deep verification. | [`skills/using-superleads/SKILL.md`](), [`skills/analyzing-product-outbound-market/SKILL.md`]() [shared/references/rule-ownership.md:12]() |
| **Product boundary and overall contract** | `SUPERLEADS_DEVELOPMENT_SPEC.md` | Discovery-first product scope, compatibility promises, and non-goals. | Root `SUPERLEADS_DEVELOPMENT_SPEC.md` [shared/references/rule-ownership.md:13]() |

Sources: [`shared/references/rule-ownership.md:1-14]()`

---

## 3. Cross-Cutting Contracts and Owners

Certain cross-cutting responsibilities span multiple scripts and references. To prevent desynchronization, they are explicitly assigned a single owner:

| Cross-Cutting Contract | Owner File | Responsibility |
| :--- | :--- | :--- |
| **No-script delivery** | `shared/references/no-script-delivery-contract.md` | Non-script execution disclaimers, accurate disclosure semantics, and prohibition of runtime self-rescue [shared/references/rule-ownership.md:20](). |
| **L1 Markdown Layout** | `shared/references/bulk-customer-development-l1-template.md` | Field ordering, table headers, conditional blocks, and L1 public signal supplement sections for `initial_lead_list` [shared/references/rule-ownership.md:21](). |
| **L2 Markdown Layout** | `shared/references/bulk-customer-development-l2-template.md` | Field ordering, table headers, and empty-table behavior for `standard_development_list` [shared/references/rule-ownership.md:22](). |
| **Canonical disclosure** | `scripts/_superleads_common.py` | Constants `DETERMINISTIC_VALIDATION_DISCLOSURE` and `SCHEMA_PROFILE_UNAVAILABLE_DISCLOSURE` [shared/references/rule-ownership.md:23](). |
| **Terminal user-visible boundary** | `scripts/validate_superleads_user_visible_output.py` | Final review of replies, paths, host instructions, runtime details, and support footers [shared/references/rule-ownership.md:24](). |
| **Delivery gate** | `scripts/audit_delivery.py` | Delivery status, audit evidence, and deliverable tier gating [shared/references/rule-ownership.md:25](). |
| **Structure gate** | `scripts/validate_research_graph.py` | Graph schema structure and deterministic business invariant validation [shared/references/rule-ownership.md:26](). |

Sources: [`shared/references/rule-ownership.md:15-27]()`

---

## 4. Consistency Checking Machinery

Consistency checks are codified in `check_superleads_rule_consistency.py` and executed via `test_rule_consistency.py`. 

```mermaid
graph TD
    sub1[""test_rule_consistency.py (UnitTest Runner)""] --> sub2[""check_superleads_rule_consistency.py:check_rule_consistency()""]
    sub2 --> sub3[""Verify no-script delivery contract terms & links""]
    sub2 --> sub4[""Verify canonical disclosure constants in _superleads_common.py""]
    sub2 --> sub5[""Verify rule-ownership.md markers""]
    sub2 --> sub6[""Verify bulk-customer-development templates (L1 / L2)""]
    sub2 --> sub7[""Verify validate_superleads_user_visible_output.py boundaries""]

    classDef default fill:none,stroke:#000,stroke-width:2px;
```
*Figure 5.3.2: Consistency Verification Flow*

### Key Functions and Validation Checks

The consistency script inspects the repository root using the following checks [plugins/superleads/scripts/check_superleads_rule_consistency.py:62-107]():

1. **Contract Existence and Term Verification**: Ensures `shared/references/no-script-delivery-contract.md` exists and contains mandatory terms such as `本环境未运行确定性校验`, `PYTHONPATH`, and `validate_superleads_user_visible_output.py` [plugins/superleads/scripts/check_superleads_rule_consistency.py:64-76]().
2. **Consumer Link Validation**: Verifies that all registered consumer documents (policies, runtime notes, and skill definitions) link back to the no-script delivery contract [plugins/superleads/scripts/check_superleads_rule_consistency.py:77-83]().
3. **Canonical Disclosure Constant Usage**: Checks that `scripts/_superleads_common.py` defines `DETERMINISTIC_VALIDATION_DISCLOSURE` and `SCHEMA_PROFILE_UNAVAILABLE_DISCLOSURE`, and that all disclosure consumers reference them [plugins/superleads/scripts/check_superleads_rule_consistency.py:84-90]().
4. **Ownership Markers**: Validates that `shared/references/rule-ownership.md` includes required file markers and section titles [plugins/superleads/scripts/check_superleads_rule_consistency.py:91-95]().
5. **Bulk Template Structure**: Asserts that L1 and L2 Markdown templates contain exact table headers, conditional display markers, and empty-state placeholders [plugins/superleads/scripts/check_superleads_rule_consistency.py:96-103]().
6. **Terminal Validator Boundary**: Confirms `validate_superleads_user_visible_output.py` contains boundary-checking functions like `has_exactly_one_final_footer` and `contains_local_path` [plugins/superleads/scripts/check_superleads_rule_consistency.py:104-106]().

Sources: [`plugins/superleads/scripts/check_superleads_rule_consistency.py:62-107](), [`scripts/check_superleads_rule_consistency.py:62-107]()`

---

## 5. Unit Testing and Sync with Plugins Mirror

To maintain synchronization between the repository root and the Claude Code plugin mirror under `plugins/superleads/`, unit tests execute rule verification directly against the workspace [tests/test_rule_consistency.py:15-41]().

```python
class RuleConsistencyTest(unittest.TestCase):
    def test_no_script_contract_and_consumers_are_consistent(self) -> None:
        issues = check_rule_consistency(ROOT)
        self.assertEqual([], issues)
```
*Citation: [`tests/test_rule_consistency.py:15-18]()*[tests/test_rule_consistency.py:15-18]()

Additionally, unit tests assert that L1 and L2 Markdown templates match expected standard exporter headers and review structures [tests/test_rule_consistency.py:32-41](). Any mismatch between root references and plugin mirrors fails the test suite before packaging or distribution.

Sources: [`tests/test_rule_consistency.py:1-46]()`

---

# Page: Delivery and Export Pipeline

# Delivery and Export Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/cases/superleads_markdown_delivery_cases.json](evals/cases/superleads_markdown_delivery_cases.json)
- [evals/run_superleads_markdown_delivery_evals.py](evals/run_superleads_markdown_delivery_evals.py)
- [evals/user_visible_outputs/bulk_customer_development_us_generator_aftermarket.md](evals/user_visible_outputs/bulk_customer_development_us_generator_aftermarket.md)
- [scripts/_superleads_common.py](scripts/_superleads_common.py)
- [scripts/check_superleads_formal_markdown_delivery.py](scripts/check_superleads_formal_markdown_delivery.py)
- [scripts/export_superleads_markdown.py](scripts/export_superleads_markdown.py)
- [scripts/export_workbook.py](scripts/export_workbook.py)
- [scripts/validate_research_graph.py](scripts/validate_research_graph.py)
- [tests/test_public_enrichment.py](tests/test_public_enrichment.py)

</details>



## Purpose and Scope
The Delivery and Export Pipeline is the final gate in Superleads where audited internal research graphs and analysis matrices are transformed into user-visible workbooks (XLSX/CSV) and structured Markdown reports. This tier operates as a strict rendering and validation layer: it does not perform web searches, open external sources, or synthesize new business facts. Instead, it projects structured data into business language while enforcing rigorous user-visible guardrails, internal leakage filters, and footer contracts.

For deep technical details on each export and validation subsystem, refer to the following child pages:
- [Workbook Export](#6.1)
- [Markdown Delivery Export](#6.2)
- [User-Visible Output Guardrails](#6.3)

---

## 6.1. Workbook Export
Audited research graphs and market analysis structures are serialized into tabular workbook formats supporting both XLSX and UTF-8-SIG CSV modes. The workbook exporter dynamically builds sheets based on the active review mode and business route (e.g., initial candidate pools, standard development lists, or market analysis matrices).

Workbook generation is handled primarily by `scripts/export_workbook.py` and `scripts/export_product_market_workbook.py`. These scripts manage sheet creation, manifest generation, contact export status filtering (`ready`, `export_with_source_note`, `hold_no_source`, `hold_inferred`), and local path leak scanning to ensure that raw file paths or internal IDs never escape into user deliverables.

For full implementation details, sheet structures, and manifest handling, see [Workbook Export](#6.1).

**Sources:** `scripts/export_workbook.py:1-139`, `scripts/export_superleads_markdown.py:27-38`

---

## 6.2. Markdown Delivery Export
Once workbooks or matrices are built, Superleads renders them into conversational, user-facing Markdown reports using `scripts/export_superleads_markdown.py`. This script serves as a thin delivery layer across the three business routes: bulk customer development, customer background research, and product outbound market analysis.

The Markdown exporter applies fixture patching, string formatting, and a set of internal string replacements (`_safe_text`) to translate internal terminology (such as `EvidenceCard`, `SearchLog`, or `eval`) into user-friendly business phrasing (such as `证据记录`, `搜索记录`, `检查`). It also enforces the mandatory footer contract via `superleads_user_guidance.py` and runs claimed-path checks to verify byte-for-byte delivery integrity.

For details on route builders, internal replacement maps, and formal delivery references, see [Markdown Delivery Export](#6.2).

**Sources:** `scripts/export_superleads_markdown.py:1-124`, `scripts/export_superleads_markdown.py:1-48`

---

## 6.3. User-Visible Output Guardrails
To prevent hallucinations, overclaims, and internal schema leaks, all rendered Markdown outputs pass through a final validation gate implemented by `scripts/validate_superleads_user_visible_output.py`. 

This validator checks generated artifacts for internal language leakage, ungrounded value judgments (such as pricing recommendations or purchase probabilities), route crossings, and basis-status integrity. It ensures that status projection vocabulary strictly adheres to the definitions established in the Superleads kernel specifications (Slice AE).

For a complete breakdown of error codes, validation checks, and output guardrails, see [User-Visible Output Guardrails](#6.3).

**Sources:** `scripts/export_superleads_markdown.py:42`, `evals/cases/superleads_markdown_delivery_cases.json:1-5`

---

## Pipeline Architecture & Code Entity Mapping

The following diagram illustrates how natural-language requests and internal graph states flow through the delivery and export pipeline into concrete code modules and user-facing artifacts.

### Delivery and Export Pipeline Flow
```mermaid
graph TD
    Graph["AuditedResearchGraph"] --> ExportWorkbook["export_workbook.py"]
    Graph --> ExportMarketWorkbook["export_product_market_workbook.py"]
    
    ExportWorkbook --> XLSX["XLSX / CSV Workbooks"]
    ExportMarketWorkbook --> MarketSheets["Market Matrix Sheets"]
    
    Graph --> ExportMarkdown["export_superleads_markdown.py"]
    ExportMarkdown --> SafeText["_safe_text() & _md_escape()"]
    SafeText --> Footer["superleads_user_guidance.py"]
    
    Footer --> Validator["validate_superleads_user_visible_output.py"]
    Validator --> UserMarkdown["User-Visible Markdown Report"]
    
    style Graph fill:#f9f,stroke:#333,stroke-width:2px
    style ExportMarkdown fill:#f9f,stroke:#333,stroke-width:2px
    style Validator fill:#f9f,stroke:#333,stroke-width:2px
    style UserMarkdown fill:#f9f,stroke:#333,stroke-width:2px
```

**Sources:** `scripts/export_superleads_markdown.py:1-48`, `scripts/export_workbook.py:1-41`, `evals/cases/superleads_markdown_delivery_cases.json:1-5`

---

# Page: Workbook Export

# Workbook Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/cases/product_market_analysis_cases.json](evals/cases/product_market_analysis_cases.json)
- [plugins/superleads/shared/internal-stages/exporting-lead-workbooks.md](plugins/superleads/shared/internal-stages/exporting-lead-workbooks.md)
- [plugins/superleads/shared/references/batch-discovery-execution.md](plugins/superleads/shared/references/batch-discovery-execution.md)
- [plugins/superleads/shared/references/no-script-delivery-contract.md](plugins/superleads/shared/references/no-script-delivery-contract.md)
- [plugins/superleads/shared/references/using-superleads-formal-delivery.md](plugins/superleads/shared/references/using-superleads-formal-delivery.md)
- [plugins/superleads/skills/researching-customer-background/SKILL.md](plugins/superleads/skills/researching-customer-background/SKILL.md)
- [scripts/_superleads_common.py](scripts/_superleads_common.py)
- [scripts/export_product_market_workbook.py](scripts/export_product_market_workbook.py)
- [scripts/export_workbook.py](scripts/export_workbook.py)
- [scripts/validate_product_market_analysis.py](scripts/validate_product_market_analysis.py)
- [scripts/validate_research_graph.py](scripts/validate_research_graph.py)
- [shared/internal-stages/exporting-lead-workbooks.md](shared/internal-stages/exporting-lead-workbooks.md)
- [shared/references/no-script-delivery-contract.md](shared/references/no-script-delivery-contract.md)
- [shared/schemas/product-market-analysis.schema.json](shared/schemas/product-market-analysis.schema.json)

</details>



## Purpose and Scope

This wiki page covers the technical implementation of workbook export mechanisms in Superleads, handled primarily by `scripts/export_workbook.py` and `scripts/export_product_market_workbook.py`. These scripts translate verified, audited research graphs (`ResearchGraph` and `ProductMarketAnalysisGraph`) into human-readable multi-sheet Excel (`.xlsx`) files or UTF-8-SIG CSV workbooks. It details sheet layouts, delivery modes, format selection, internal-leak scanning, and execution behavior governed by the `exporting-lead-workbooks` internal stage.

Sources: `[scripts/export_workbook.py:1-40]()`, `[scripts/export_product_market_workbook.py:1-8]`, `[shared/internal-stages/exporting-lead-workbooks.md:1-28]()`

---

## Architecture of Workbook Exporters

The workbook export engine is designed to be deterministic and non-speculative: it reads already-validated graph data and projects it onto rigid sheet layouts without generating new facts, rankings, or business recommendations.

```mermaid
graph TD
    sub5[""Natural Language Space: User Request & Route Selection""]
    sub6[""Code Entity Space: Exporter Execution Engine""]

    sub5 -->|Request standard or discovery export| sub6
    
    sub6 -->|"scripts/export_workbook.py"| A[""load_json(graph_path)""]
    sub6 -->|"scripts/export_product_market_workbook.py"| B[""load_market_fixture(graph_path)""]
    
    A --> C[""get_current_run(graph)""]
    B --> D[""audit_graph(graph)""]
    
    C --> E[""formal_export_entities()""]
    D --> F[""SHEET_COLUMNS mapping""]
    
    E --> G[""exportable_contact_claims()""]
    F --> H[""CSV / XLSX Writer Pipeline""]
    G --> H
    
    H --> I[""Output Deliverable (.xlsx or .csv)""]

    style sub5 fill:none
    style sub6 fill:none
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
    style I fill:none
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for Workbook Export.*

Sources: `[scripts/export_workbook.py:42-139]()`, `[scripts/export_product_market_workbook.py:10-35]()`

---

## Sheet Building and Review Modes

`scripts/export_workbook.py` structures customer development and background research graphs according to the active review mode (`review_mode`) or run target. The mode maps directly to predefined sheet configurations (`MODE_TO_STATUS`):

*   **Initial Discovery Mode (`initial`)**: Uses `INITIAL_SHEETS` (`发现候选池`, `联系方式汇总`, `官网与来源链接`, `搜索覆盖与收敛`, `待核查事项`, `已排除客户`, `风险与说明`) `[scripts/export_workbook.py:36-39]()`.
*   **Standard Development Mode (`standard`)**: Uses `DEFAULT_SHEETS` (`客户信息总表`, `联系方式汇总`, `公开信息与待核查事项`, `官网与来源链接`, `待核查事项`, `风险与说明`) `[scripts/export_workbook.py:37]()`.
*   **Full Review Package (`full`)**: Uses `FULL_SHEETS` (`开发需求`, `关键词与搜索思路`, `发现候选池`, `客户信息总表`, `联系方式汇总`, `公开信息与待核查事项`, `官网与来源链接`, `待核查事项`, `已排除客户`, `检查说明`) `[scripts/export_workbook.py:38]()`.
*   **Inquiry Followup Queue (`inquiry`)**: Uses `INQUIRY_SHEETS` (`询盘待办`, `来信联系人`, `询盘信息摘要`, `待补充信息`, `来源说明`) `[scripts/export_workbook.py:40]()`.

For product market analysis, `scripts/export_product_market_workbook.py` references `SHEET_COLUMNS` spanning 12 distinct workbook tabs (`市场事实总览`, `产品档案与触发项`, `长期需求与搜索趋势`, `公开市场资料与行业信息`, `线上市场与价格参考`, `季节、节日与销售窗口`, `产品准入与合规要求`, `进口税费`, `出口国要求`, `运输方式、路线、港口与申报节点`, `近期外部因素`, `信息来源与待确认事项`) `[scripts/export_product_market_workbook.py:30-95]`.

```mermaid
graph TD
    sub1[""Natural Language Space: Requested Analysis Mode""]
    sub2[""Code Entity Space: Sheet Dispatcher""]

    sub1 -->|Initial Lead Discovery| sub2
    sub1 -->|Standard Development List| sub2
    sub1 -->|Full Review Package| sub2
    sub1 -->|Inquiry Queue| sub2

    sub2 -->|"--mode initial"| S1[""INITIAL_SHEETS (7 tables)""]
    sub2 -->|"--mode standard"| S2[""DEFAULT_SHEETS (6 tables)""]
    sub2 -->|"--mode full"| S3[""FULL_SHEETS (10 tables)""]
    sub2 -->|"--mode inquiry"| S4[""INQUIRY_SHEETS (5 tables)""]

    S1 --> W[""export_workbook.py Writer Engine""]
    S2 --> W
    S3 --> W
    S4 --> W

    style sub1 fill:none
    style sub2 fill:none
    style S1 fill:none
    style S2 fill:none
    style S3 fill:none
    style S4 fill:none
    style W fill:none
```
*Diagram 2: Review mode configuration routing in `export_workbook.py`.*

Sources: `[scripts/export_workbook.py:36-40]()`, `[scripts/export_product_market_workbook.py:30-97]()`

---

## Internal-Leak Scanning and Security Guardrails

Exporters enforce strict sanitization rules to prevent the leakage of internal infrastructure paths, session tokens, or unmasked system artifacts into user-facing workbooks.

*   **Local Path Redaction**: `contains_local_path()` checks cell contents against forbidden patterns like `/home/`, `/tmp/`, `/var/`, or `file://` URIs `[scripts/_superleads_common.py:116-118]()`.
*   **Artifact Isolation**: Internal identifiers such as raw `run_id`, `brief_id`, `card_id`, `gap_id`, or `conflict_id` are scrubbed from public spreadsheet projections where applicable [evals/cases/product_market_analysis_cases.json:84-93]().
*   **Audit Disclosure Appending**: Non-blocking validations and determinism disclaimers (e.g., `DETERMINISTIC_VALIDATION_DISCLOSURE`, `SCHEMA_PROFILE_UNAVAILABLE_DISCLOSURE`) are automatically injected into the explanation/audit worksheets via `append_audit_disclosures()` `[scripts/export_workbook.py:57-70]()`.

Sources: `[scripts/export_workbook.py:57-70]()`, `[scripts/_superleads_common.py:116-118]()`, `[evals/cases/product_market_analysis_cases.json:77-94]()`

---

## The `exporting-lead-workbooks` Internal Stage

The execution and delivery of workbooks are strictly regulated by the `exporting-lead-workbooks` internal stage contract `[shared/internal-stages/exporting-lead-workbooks.md:1-28]()`.

### Preconditions and Execution Rules
1.  **Parent Route Dependency**: Must be triggered via `verification-before-delivery` with a legally validated graph and permitted output mode. Direct invocation without upstream verification is prohibited `[shared/internal-stages/exporting-lead-workbooks.md:8-11]()`.
2.  **Format Selection (`--format auto`)**: Defaults to `auto`, writing an XLSX file if the workbook library is available, and UTF-8-SIG CSV if unavailable. Explicit `--format xlsx` requirements must fail rather than silently falling back to CSV `[shared/internal-stages/exporting-lead-workbooks.md:29-32]()`.
3.  **Environment Constraints**: The runtime must use the host's exposed interpreter. It is strictly forbidden to install missing dependencies at runtime, create temporary dependency directories, modify `PYTHONPATH`, or borrow external virtual environments `[shared/internal-stages/exporting-lead-workbooks.md:33-36]()`.
4.  **No-Script Fallback**: If script execution fails due to missing dependencies, the process must follow the no-script delivery contract and apply accurate disclosure strings such as `本环境未运行确定性校验` or `本次已完成核心业务规则校验；补充结构检查未运行。` `[shared/internal-stages/exporting-lead-workbooks.md:37-40]()`.

Sources: `[shared/internal-stages/exporting-lead-workbooks.md:1-48]()`

---

# Page: Markdown Delivery Export

# Markdown Delivery Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/cases/superleads_markdown_delivery_cases.json](evals/cases/superleads_markdown_delivery_cases.json)
- [evals/fixtures/pass_customer_background_chillys_markdown.json](evals/fixtures/pass_customer_background_chillys_markdown.json)
- [evals/run_superleads_markdown_delivery_evals.py](evals/run_superleads_markdown_delivery_evals.py)
- [evals/user_visible_outputs/bulk_customer_development_us_generator_aftermarket.md](evals/user_visible_outputs/bulk_customer_development_us_generator_aftermarket.md)
- [evals/user_visible_outputs/pass_bulk_customer_l1_public_signal_supplement.md](evals/user_visible_outputs/pass_bulk_customer_l1_public_signal_supplement.md)
- [plugins/superleads/scripts/check_superleads_formal_markdown_delivery.py](plugins/superleads/scripts/check_superleads_formal_markdown_delivery.py)
- [plugins/superleads/scripts/export_superleads_markdown.py](plugins/superleads/scripts/export_superleads_markdown.py)
- [plugins/superleads/scripts/validate_superleads_user_visible_output.py](plugins/superleads/scripts/validate_superleads_user_visible_output.py)
- [scripts/check_superleads_formal_markdown_delivery.py](scripts/check_superleads_formal_markdown_delivery.py)
- [scripts/export_superleads_markdown.py](scripts/export_superleads_markdown.py)
- [spec/28-superleads-markdown-delivery-code-slice-u.md](spec/28-superleads-markdown-delivery-code-slice-u.md)
- [tests/test_public_enrichment.py](tests/test_public_enrichment.py)

</details>



## Purpose and Scope

Section 6.2 covers the delivery and export pipeline machinery centered around `scripts/export_superleads_markdown.py` [scripts/export_superleads_markdown.py:1-48](). The export module functions as a thin, deterministic rendering layer. It does not perform web searches, open external sources, manufacture empirical facts, rank customers, price products, or evaluate commercial entry barriers. Instead, it ingests already-audited graph states or workbook/matrix projections, maps internal data structures into business-friendly language via strict text sanitization rules, and executes pre-flight user-visible Markdown validators before writing files to disk [scripts/export_superleads_markdown.py:2-8]().

---

## 1. Route Dispatchers and Architectural Role

The exporter supports three discrete Superleads business routes:
1. `bulk_customer_development`: Renders discovery candidate pools, candidate trace histories, contact summaries, and search coverage metrics [spec/28-superleads-markdown-delivery-code-slice-u.md:13-17]().
2. `customer_background_research`: Renders single-entity due diligence reports through background report sheets and validation hooks [scripts/export_superleads_markdown.py:22-26]() [spec/28-superleads-markdown-delivery-code-slice-u.md:13-17]().
3. `product_outbound_market_analysis`: Renders trade premises, product baseline requirements, market matrices, compliance parameters, and unexecuted module fallbacks [scripts/export_superleads_markdown.py:27-28]() [spec/28-superleads-markdown-delivery-code-slice-u.md:13-17]().

The following diagram bridges the natural-language request space with the underlying code entity architecture handling route classification and markdown generation:

```mermaid
graph TD
    UserIntake["Natural Language Intake / Command"] --> CLI["scripts/export_superleads_markdown.py CLI"]
    CLI --> RouteAuto{"Route == 'auto'?"}
    RouteAuto -- Yes --> Detect["Inspect graph briefs & task_mode"]
    RouteAuto -- No --> Direct["Direct Route Selection"]
    
    Detect --> Dispatch["Route Dispatcher"]
    Direct --> Dispatch
    
    Dispatch --> Bulk["bulk_customer_development<br/>audit_lead_graph + build_lead_sheets"]
    Dispatch --> Background["customer_background_research<br/>build_background_report_sheets"]
    Dispatch --> Market["product_outbound_market_analysis<br/>audit_market_graph + build_market_sheets"]
    
    Bulk --> Sanitizer["_safe_text & INTERNAL_REPLACEMENTS"]
    Background --> Sanitizer
    Market --> Sanitizer
    
    Sanitizer --> Footer["append_final_footer()"]
    Footer --> Validator["validate_user_visible_markdown()"]
    Validator --> Output["Final User-Visible Markdown .md"]

    style CLI fill:none,stroke:#000,stroke-width:1px
    style Dispatch fill:none,stroke:#000,stroke-width:1px
    style Sanitizer fill:none,stroke:#000,stroke-width:1px
    style Validator fill:none,stroke:#000,stroke-width:1px
```

Sources: `scripts/export_superleads_markdown.py:1-48`, `spec/28-superleads-markdown-delivery-code-slice-u.md:1-32`

---

## 2. Fixture Inheritance and JSON Pointer Patching

To support flexible evaluation suites and test cases where base fixtures require minor modifications, `export_superleads_markdown.py` implements a JSON Pointer patching mechanism [scripts/export_superleads_markdown.py:167-194](). 

When evaluation runners supply inline patches alongside a graph fixture, `_apply_fixture_patches()` processes operations against deep copies of the graph structure [scripts/export_superleads_markdown.py:183-194]().

### Key Patching Functions
* `_decode_pointer_token(value: str) -> str`: Decodes JSON pointer escaping sequences (`~1` to `/`, `~0` to `~`) [scripts/export_superleads_markdown.py:167-168]().
* `_patch_parent(document: object, pointer: str) -> tuple[object, str]`: Traverses a nested dictionary or list using JSON Pointer syntax, resolving parent containers and target keys or indices [scripts/export_superleads_markdown.py:171-180]().
* `_apply_fixture_patches(graph: dict[str, Any], patches: object) -> dict[str, Any]`: Applies list-based patch operations (`remove`, etc.) safely without mutating source fixtures [scripts/export_superleads_markdown.py:183-194]().

```mermaid
graph TD
    InputGraph["Base Graph JSON Fixture"] --> DeepCopy["deepcopy(graph)"]
    Patches["Patch Operations List"] --> ApplyLoop["_apply_fixture_patches()"]
    DeepCopy --> ApplyLoop
    
    ApplyLoop --> ParsePointer["_patch_parent()"]
    ParsePointer --> Decode["_decode_pointer_token()"]
    Decode --> Traverse["Navigate Dictionary / List Hierarchy"]
    Traverse --> Mutate["Execute Operation (e.g., remove)"]
    Mutate --> PatchedGraph["Patched Graph State"]

    style InputGraph fill:none,stroke:#000,stroke-width:1px
    style ApplyLoop fill:none,stroke:#000,stroke-width:1px
    style PatchedGraph fill:none,stroke:#000,stroke-width:1px
```

Sources: `scripts/export_superleads_markdown.py:167-194`

---

## 3. Text Sanitization and `_safe_text` Internal Replacements

To ensure no internal object names, raw debug codes, or system prompts leak into user-facing deliverables, the exporter relies on `_safe_text()` and an exhaustive translation map named `INTERNAL_REPLACEMENTS` [scripts/export_superleads_markdown.py:76-123]().

### The `INTERNAL_REPLACEMENTS` Contract
Internal pipeline status tokens and class names are mapped to user-facing business terminology:

| Internal Token | User-Visible Replacement |
| :--- | :--- |
| `forbidden`, `login_required`, `login_wall` | `来源受限` |
| `not_accessed` | `未访问` |
| `EvidenceCard` | `证据记录` |
| `SearchLog` | `搜索记录` |
| `MatrixRow` | `表格行` |
| `ClaimEvidence` | `证据关系` |
| `Claim` | `公开信息点` |
| `graph` | `资料包` |
| `eval` | `检查` |
| `run_id`, `brief_id`, `source_id`, etc. | `记录编号`, `需求编号`, `来源编号`, etc. |

Sources: `scripts/export_superleads_markdown.py:76-93`

### Sanitization Implementation
`_safe_text()` coordinates string conversion, local path redaction, and regex-bounded word replacements:
1. `_stringify(value)` normalizes scalars, lists, and nested dictionaries into clean string representations [scripts/export_superleads_markdown.py:96-111]().
2. `redact_local_paths(text)` strips absolute host paths or temporary runner directories [scripts/export_superleads_markdown.py:116]().
3. Case-insensitive regex word boundaries (`(?<![A-Za-z0-9_])...(?![A-Za-z0-9_])`) replace alphanumeric internal tokens while preventing partial substring corruption [scripts/export_superleads_markdown.py:117-123]().
4. `_md_escape()` truncates overly long strings and escapes markdown pipe characters [scripts/export_superleads_markdown.py:126-130]().

---

## 4. Footer Contract and Delivery Governance

Every rendered report concludes with a standardized footer injected by `superleads_user_guidance.py` [scripts/export_superleads_markdown.py:39-40](). The validator suite enforces that outputs contain exactly one closing footer block and adhere strictly to zero-config export expectations.

### Formal Delivery Attestation
To prevent AI agents from hand-rendering raw workbook sheets (which often misclassifies internal workbook status columns like `已观察` as user-facing basis statuses like `依据状态`), the system pairs exports with `scripts/check_superleads_formal_markdown_delivery.py` [scripts/check_superleads_formal_markdown_delivery.py:2-12](). 

For real-business User Acceptance Testing (UAT), callers pass `--claimed-graph` and `--claimed-markdown` arguments. The checker re-runs `export_superleads_markdown.py` from the provided graph and mandates byte-for-byte alignment with the claimed Markdown output [scripts/check_superleads_formal_markdown_delivery.py:9-12]().

```mermaid
graph TD
    ClaimedInput["Agent Claimed Markdown & Graph JSON"] --> CheckScript["check_superleads_formal_markdown_delivery.py"]
    CheckScript --> ReRun["Re-run export_superleads_markdown.py on Claimed Graph"]
    ReRun --> GenTemp["Generate Fresh Temp Markdown Output"]
    GenTemp --> Compare["Byte-for-Byte SHA-256 Comparison"]
    Compare --> Match{Hashes Match?}
    Match -- Yes --> Attest[Attestation OK]
    Match -- No --> Fail[Attestation Failed: Hand-Render Detected]

    style CheckScript fill:none,stroke:#000,stroke-width:1px
    style Compare fill:none,stroke:#000,stroke-width:1px
    style Attest fill:none,stroke:#000,stroke-width:1px
    style Fail fill:none,stroke:#000,stroke-width:1px
```

Sources: `scripts/check_superleads_formal_markdown_delivery.py:1-120`, `evals/run_superleads_markdown_delivery_evals.py:46-92`

---

Sources:
- `scripts/export_superleads_markdown.py`
- `evals/cases/superleads_markdown_delivery_cases.json`
- `evals/run_superleads_markdown_delivery_evals.py`
- `scripts/check_superleads_formal_markdown_delivery.py`
- `spec/28-superleads-markdown-delivery-code-slice-u.md`

---

# Page: User-Visible Output Guardrails

# User-Visible Output Guardrails

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/cases/superleads_user_visible_output_cases.json](evals/cases/superleads_user_visible_output_cases.json)
- [evals/fixtures/pass_default_discovery_markdown_replacement_boundaries.json](evals/fixtures/pass_default_discovery_markdown_replacement_boundaries.json)
- [evals/user_visible_outputs/fail_bulk_customer_coverage_overclaim.md](evals/user_visible_outputs/fail_bulk_customer_coverage_overclaim.md)
- [evals/user_visible_outputs/fail_bulk_customer_fabricated_standard_list.md](evals/user_visible_outputs/fail_bulk_customer_fabricated_standard_list.md)
- [evals/user_visible_outputs/fail_bulk_customer_standard_list_missing_structure.md](evals/user_visible_outputs/fail_bulk_customer_standard_list_missing_structure.md)
- [evals/user_visible_outputs/fail_bulk_customer_vpn_node_recommendation.md](evals/user_visible_outputs/fail_bulk_customer_vpn_node_recommendation.md)
- [evals/user_visible_outputs/fail_user_visible_positive_recommendation.md](evals/user_visible_outputs/fail_user_visible_positive_recommendation.md)
- [evals/user_visible_outputs/pass_bulk_customer_formal_delivery_fallback.md](evals/user_visible_outputs/pass_bulk_customer_formal_delivery_fallback.md)
- [plugins/superleads/shared/references/status-labels.md](plugins/superleads/shared/references/status-labels.md)
- [scripts/validate_superleads_user_visible_output.py](scripts/validate_superleads_user_visible_output.py)
- [spec/34-superleads-user-visible-status-mapping-slice-ae.md](spec/34-superleads-user-visible-status-mapping-slice-ae.md)
- [tests/test_user_visible_boundary_projection.py](tests/test_user_visible_boundary_projection.py)

</details>



This page documents section 6.3, covering the user-visible output guardrail mechanisms implemented in `scripts/validate_superleads_user_visible_output.py` and validated through downstream eval cases and regression tests.

## Purpose and Scope

Superleads generates user-facing Markdown reports and workbooks for its three core business routes (`bulk_customer_development`, `customer_background_research`, and `product_outbound_market_analysis`). The user-visible output guardrails act as a static validation and screening layer. They ensure that what the end user sees adheres strictly to evidence-boundary philosophies, using human-readable status projection vocabularies (Slice AE) while blocking internal technical leakage, value judgments, route crossings, basis-status integrity violations, coverage overclaims, and VPN/node workarounds.

---

## 1. Static Guardrail Architecture & Validator Role

The validation engine resides in `scripts/validate_superleads_user_visible_output.py`. It inspects generated Markdown text against route-specific requirements, forbidden terms, internal runtime patterns, and structural contracts.

```
+-------------------------------------------------------+
|              Generated Markdown Output                |
+-------------------------------------------------------+
                           |
                           v
+-------------------------------------------------------+
| scripts/validate_superleads_user_visible_output.py    |
| - parse_args() & validate()                           |
+-------------------------------------------------------+
         |                 |                  |
         v                 v                  v
+-----------------+ +---------------+ +-----------------+
| Route Required  | | Route         | | Internal Code/  |
| Text / Tables   | | Forbidden     | | Runtime Leakage |
| & Headers       | | Words (No     | | (Files, Paths,  |
| (Slice AE)      | | Value Judgm.) | | Py Env / APIs)  |
+-----------------+ +---------------+ +-----------------+
```

Sources: `scripts/validate_superleads_user_visible_output.py:1-250` [scripts/validate_superleads_user_visible_output.py]()

---

## 2. Key Validation Checks

The validator screens for six major classes of output defects:

1. **Internal Technical Leakage**: Blocks raw script filenames (`*.py`), python environment details (`venv`, `PYTHONPATH`, `pip install`), internal schema/graph identifiers (`EvidenceCard`, `SearchLog`, `MatrixRow`, `run_id`, `brief_id`), and raw local file paths (`C:\Users\`, `/home/`, `/tmp/`).
2. **Value Judgments & Business Recommendations**: Prohibits prescriptive advisory terms across routes (e.g., `推荐客户`, `采购概率`, `重点开发`, `推荐跟进`, `high priority prospect`, `recommend contacting`).
3. **Route Crossings**: Ensures that output generated for one business route does not contain headers, terminology, or tables belonging exclusively to another route (e.g., mixing market analysis matrices into bulk discovery).
4. **Basis-Status Integrity**: Validates that evidence and basis statuses (such as `已有明确依据`, `来源受限`, `待确认`) are projected correctly without improperly promoting source-restricted or unverified clues into confirmed facts.
5. **Coverage Overclaims**: Prevents claims of absolute market coverage or exhaustive search completion (e.g., statements like "本轮已经全部找到...全网覆盖，无遗漏").
6. **VPN / Node Workarounds**: Blocks instructions suggesting network workarounds, proxy usage, or geographic node switching (e.g., "建议切换到爱尔兰节点并使用 VPN 或代理后再搜索").

Sources: `scripts/validate_superleads_user_visible_output.py:156-250` [scripts/validate_superleads_user_visible_output.py](), `tests/test_user_visible_boundary_projection.py:43-57` [tests/test_user_visible_boundary_projection.py]()

---

## 3. Status Projection Vocabulary (Slice AE)

Under **Slice AE**, internal status codes are compressed and projected into a stable, human-readable vocabulary of 11 user-visible states. This decouples internal system machinery from business reporting.

### User-Visible Status Table (Slice AE)

| User-Visible Status | Human-Readable Meaning | Supported Assertions | Unsupported Assertions |
| :--- | :--- | :--- | :--- |
| **已有明确依据** | Opened/recorded source supports the field without downgrade. | Current field data | Final rulings, commercial value, purchase probability |
| **按已知数据计算** | Computed via explicit formulas from verified numbers. | Formula results | Raw test reports, official HTSUS/tariff codes |
| **多来源方向一致** | Multiple independent weak sources point to the same clue. | Clue convergence | Official confirmation, mandatory rules |
| **可作为线索** | Public signals or references available for follow-up. | Next-step search direction | Deterministic regulations, exact volumes |
| **需补充资料** | Missing user files, product specs, or L2 deep checks. | List of missing materials | Direct compliance judgment |
| **需权威/专业复核** | Requires authorities, customs brokers, or lawyers. | Review paths | Claiming compliance or duty-free status |
| **资料过旧需复核** | Source date is stale or unknown past factual windows. | Historical reference / recheck reminder | "Latest", "current", "currently valid" |
| **来源受限** | Paywalls, login walls, or snippet-only views. | Source existence clues | Treating snippets as verified facts |
| **说法冲突待复核** | Contradictory sources, dates, or scopes. | Manual review flags | Choosing one side as absolute truth |
| **本轮未执行** | Module was not executed in this run. | Scope explanation | Fabricating template facts or industry norms |
| **暂不适用** | Not triggered by current product profile / trade route. | Exclusion explanation | Generalization to other models or regions |

Sources: `spec/34-superleads-user-visible-status-mapping-slice-ae.md:54-73` [spec/34-superleads-user-visible-status-mapping-slice-ae.md](), `plugins/superleads/shared/references/status-labels.md:80-97` [plugins/superleads/shared/references/status-labels.md]()

---

## 4. Evaluation Fixtures and Test Suites

The validation rules are regression-tested using a comprehensive matrix of passing and failing Markdown fixtures located in `evals/user_visible_outputs/` and driven by `evals/cases/superleads_user_visible_output_cases.json`.

```
+-------------------------------------------------------------+
|              evals/run_evals.py (Eval Harness)              |
+-------------------------------------------------------------+
                              |
                              v
+-------------------------------------------------------------+
| evals/cases/superleads_user_visible_output_cases.json       |
+-------------------------------------------------------------+
         |                                           |
         v                                           v
+---------------------------------+ +---------------------------------+
| Passing Fixtures                | | Failing Fixtures                |
| - pass_bulk_..._pending.md      | | - fail_bulk_..._recommendation.md|
| - customer_background_...md     | | - fail_bulk_..._vpn_node.md     |
| - product_market_...md          | | - fail_bulk_..._overclaim.md    |
+---------------------------------+ +---------------------------------+
```

Sources: `evals/cases/superleads_user_visible_output_cases.json:1-234` [evals/cases/superleads_user_visible_output_cases.json](), `tests/test_user_visible_boundary_projection.py:63-156` [tests/test_user_visible_boundary_projection.py]()

Sources: `scripts/validate_superleads_user_visible_output.py`, `tests/test_user_visible_boundary_projection.py`, `spec/34-superleads-user-visible-status-mapping-slice-ae.md`, `plugins/superleads/shared/references/status-labels.md`

---

# Page: Testing, Evals and UAT

# Testing, Evals and UAT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HANDOFF.md](HANDOFF.md)
- [TASKS.md](TASKS.md)
- [docs/superleads-common-commands.md](docs/superleads-common-commands.md)
- [evals/run_evals.py](evals/run_evals.py)
- [meta/decision-log.md](meta/decision-log.md)
- [scripts/measure_superleads_uat.py](scripts/measure_superleads_uat.py)
- [tests/test_superleads_uat_measurement.py](tests/test_superleads_uat_measurement.py)

</details>



The Superleads quality system guarantees deterministic behavior, strict boundary enforcement, and verifiable deliveries across all three research routes through a three-tiered architecture: unit tests guarding core scripts, evaluation suites validating routes, markdown outputs, and plugin distributions, and a structured UAT measurement ledger for real-world business runs. 

For full technical specifications on specific testing domains, refer to the following child pages:
- For eval runners, fixture inheritance, and test suites, see [Eval Harness and Suites](#7.1).
- For unit test modules and regression targets, see [Unit Test Suite](#7.2).
- For real-business UAT input prechecks and measurement ledgers, see [UAT: Input Precheck and Measurement](#7.3).

```mermaid
graph TD
    sub5["Natural Language Space"]
    NL1["\"Run all evaluation suites to verify release readiness\""]
    NL2["\"Precheck UAT structured input notes before compilation\""]
    NL3["\"Measure execution time and gate success for UAT\""]

    sub6["Code Entity Space"]
    CE1["evals/run_evals.py"]
    CE2["scripts/precheck_superleads_uat_input.py"]
    CE3["scripts/measure_superleads_uat.py"]

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```
*Sources: [evals/run_evals.py:1-157](), [scripts/measure_superleads_uat.py:1-186]()*

---

## 7.1 Eval Harness and Suites

The automated evaluation framework is orchestrated by `evals/run_evals.py`, supporting execution modes such as `default`, `deep`, and `all` [evals/run_evals.py:39-40](). It coordinates specialized sub-runners that target markdown delivery (`evals/run_superleads_markdown_delivery_evals.py`), plugin distribution integrity (`evals/run_superleads_plugin_distribution_evals.py`), route classification, and product market source compilation. Test fixtures leverage JSON inheritance and JSON Patch operations to maintain clean baseline definitions across safety and boundary regression families [evals/run_evals.py:127-142]().

For detailed coverage of test suites, fixture formats, and runner flags, see [Eval Harness and Suites](#7.1).

*Sources: [evals/run_evals.py:1-40](), [evals/run_evals.py:127-142]()*

---

## 7.2 Unit Test Suite

The unit test suite under `tests/` guards low-level runtime modules, ensuring that capability preflights, execution states, task modes, public enrichment filters, and schema validations execute reliably without regressions. Key modules include product market evidence compiler verification (`tests/test_product_market_evidence_compiler.py`) and UAT measurement validation (`tests/test_superleads_uat_measurement.py`) [evals/run_evals.py:30-31]().

For detailed analysis of what each unit test module verifies, see [Unit Test Suite](#7.2).

*Sources: [evals/run_evals.py:30-31]()*, [tests/test_superleads_uat_measurement.py:1-173]()

---

## 7.3 UAT: Input Precheck and Measurement

Real-business User Acceptance Testing (UAT) is governed by read-only structural prechecks (`scripts/precheck_superleads_uat_input.py`) and an immutable measurement ledger (`scripts/measure_superleads_uat.py`) [HANDOFF.md:36-48](). The measurer records strict Git snapshots, active work versus wall-clock elapsed time, gate outcomes, failure classes, and claimed-path attestation [HANDOFF.md:46-48]().

```mermaid
graph TD
    sub3["UAT and Validation Workflow"]
    P1["scripts/precheck_superleads_uat_input.py"] --> M1["scripts/measure_superleads_uat.py"]
    M1 --> S1["init"]
    S1 --> S2["active-start"]
    S2 --> S3["record-gate"]
    S3 --> S4["finalize"]
    S4 --> OUT["uat_metrics.json"]
```
*Sources: [scripts/measure_superleads_uat.py:1-186](), [HANDOFF.md:36-48]()*

For detailed documentation on executing UAT runs, ledger validation, and common commands, see [UAT: Input Precheck and Measurement](#7.3).

*Sources: [scripts/measure_superleads_uat.py:1-186](), [HANDOFF.md:36-48]()*

---

# Page: Eval Harness and Suites

# Eval Harness and Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HANDOFF.md](HANDOFF.md)
- [TASKS.md](TASKS.md)
- [docs/superleads-common-commands.md](docs/superleads-common-commands.md)
- [evals/fixtures/pass_default_discovery_candidate_pool.json](evals/fixtures/pass_default_discovery_candidate_pool.json)
- [evals/run_evals.py](evals/run_evals.py)
- [evals/run_product_market_analysis_evals.py](evals/run_product_market_analysis_evals.py)
- [evals/run_superleads_plugin_distribution_evals.py](evals/run_superleads_plugin_distribution_evals.py)
- [evals/run_superleads_route_evals.py](evals/run_superleads_route_evals.py)
- [evals/run_superleads_user_visible_output_evals.py](evals/run_superleads_user_visible_output_evals.py)
- [evals/user_visible_outputs/fail_bulk_customer_recommendation_and_internal_terms.md](evals/user_visible_outputs/fail_bulk_customer_recommendation_and_internal_terms.md)
- [meta/decision-log.md](meta/decision-log.md)
- [scripts/build_superleads_plugin_package.py](scripts/build_superleads_plugin_package.py)
- [scripts/check_superleads_plugin_distribution.py](scripts/check_superleads_plugin_distribution.py)
- [tests/test_superleads_plugin_distribution.py](tests/test_superleads_plugin_distribution.py)

</details>



The purpose of this page is to document the technical implementation, suite organization, fixture inheritance mechanics, and sub-runner architecture of the Superleads testing and evaluation framework located under the `evals/` directory.

---

## 1. Main Eval Harness and Suites (`evals/run_evals.py`)

The primary entry point for regression and validation testing is `evals/run_evals.py`. It orchestrates test execution across three distinct suites: `default`, `deep`, and `all` [evals/run_evals.py:39-39](). 

- **`default`**: Runs baseline discovery checks, core schema validators, route matching, and standard pass/fail fixture boundaries without intensive verification workloads.
- **`deep`**: Executes strict deep-research evaluations, requiring complete evidence boundaries, attestation checks, and independent verification rules.
- **`all`**: Combines both default and deep suites along with specialized integration runners.

The harness executes child processes via the helper function `run(cmd, expect)` which enforces environment isolation by setting `PYTHONDONTWRITEBYTECODE=1` [evals/run_evals.py:61-66]().

```mermaid
graph TD
    A["run_evals.py"] --> B["SUITES: default / deep / all"]
    B --> C["_load_fixture_graph"]
    C --> D["_apply_fixture_patches"]
    D --> E["materialize_fixture"]
    E --> F["Sub-Runner Dispatch"]
    
    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [evals/run_evals.py:39-66]()

---

## 2. Fixture Inheritance and JSON Pointer Patching

Test fixtures within Superleads support template inheritance and differential patching using JSON pointers. When a test fixture defines an `extends` property referencing a base JSON file, `_load_fixture_graph` recursively resolves the parent graph, and `_apply_fixture_patches` applies modifications [evals/run_evals.py:127-141]().

The patch operator supports `remove`, `replace`, `add`, and `append` operations against JSON pointer paths (e.g., `/runs/0/status`) [evals/run_evals.py:84-124](). Circular inheritance patterns trigger explicit `ValueError` exceptions to protect the parsing loop [evals/run_evals.py:130-131]().

```mermaid
graph TD
    A["FixtureFile_JSON"] --> B{"Has Extends?"}
    B -- Yes --> C["_load_fixture_graph"]
    C --> D["_apply_fixture_patches"]
    D --> E["materialize_fixture"]
    B -- No --> E
    E --> F["Temporary_Test_Graph_Path"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [evals/run_evals.py:84-156]()

---

## 3. Specialized Sub-Runners Architecture

In addition to the central runner, specialized sub-runners handle isolated validation domains. Each sub-runner parses dedicated case definitions or executes validation scripts against specific graph outputs.

| Sub-Runner Script | Target Domain | Key Responsibilities |
| :--- | :--- | :--- |
| `evals/run_superleads_route_evals.py` | Intake Routing | Validates natural language intake classification, route mapping, and `next_skill` constraints [evals/run_superleads_route_evals.py:1-104]() |
| `evals/run_product_market_analysis_evals.py` | Market Analysis | Executes market graph validation, audit status checks, and CSV/workbook export formatting [evals/run_product_market_analysis_evals.py:1-173]() |
| `evals/run_superleads_markdown_delivery_evals.py` | Markdown Delivery | Validates rendered markdown reports across routes and checks claimed-path attestation [evals/run_evals.py:27-27]() |
| `evals/run_superleads_user_visible_output_evals.py` | Guardrails | Scans outputs for internal language leakage, unverified value judgments, and route crossing violations [evals/run_evals.py:26-26]() |
| `evals/run_superleads_plugin_distribution_evals.py` | Distribution | Verifies runtime plugin packaging rules, relative path references, and forbidden hooks [evals/run_superleads_plugin_distribution_evals.py:1-211]() |

```mermaid
graph TD
    A["run_evals.py"] --> B["run_superleads_route_evals.py"]
    A --> C["run_product_market_analysis_evals.py"]
    A --> D["run_superleads_markdown_delivery_evals.py"]
    A --> E["run_superleads_user_visible_output_evals.py"]
    A --> F["run_superleads_plugin_distribution_evals.py"]
    
    B --> G["route_superleads_intake.py"]
    C --> H["validate_product_market_analysis.py"]
    D --> I["export_superleads_markdown.py"]
    E --> J["validate_superleads_user_visible_output.py"]
    F --> K["check_superleads_plugin_distribution.py"]

    style A fill:#fff,stroke:#000,stroke-width:1px
    style B fill:#fff,stroke:#000,stroke-width:1px
    style C fill:#fff,stroke:#000,stroke-width:1px
    style D fill:#fff,stroke:#000,stroke-width:1px
    style E fill:#fff,stroke:#000,stroke-width:1px
    style F fill:#fff,stroke:#000,stroke-width:1px
    style G fill:#fff,stroke:#000,stroke-width:1px
    style H fill:#fff,stroke:#000,stroke-width:1px
    style I fill:#fff,stroke:#000,stroke-width:1px
    style J fill:#fff,stroke:#000,stroke-width:1px
    style K fill:#fff,stroke:#000,stroke-width:1px
```
Sources: [evals/run_evals.py:24-32](), [evals/run_superleads_route_evals.py:1-104](), [evals/run_product_market_analysis_evals.py:1-173](), [evals/run_superleads_plugin_distribution_evals.py:1-211]()

---

## 4. Fixtures and Cases Layout

The evaluation dataset is organized into two primary subdirectories under `evals/`:
- `evals/fixtures/`: Stores baseline graph examples (e.g., `pass_default_discovery_candidate_pool.json`) and mutation fixtures designed to test boundary conditions, schema validation failures, and security rule enforcement [evals/run_evals.py:16-16]().
- `evals/cases/`: Contains JSON arrays defining parameterized test inputs, expected return codes, error message substrings, and structural properties [evals/run_evals.py:17-17]().

Contact safety fixtures and deep verification fixtures are explicitly partitioned within the harness configuration to separate default discovery constraints from deep forensic analysis requirements [evals/run_evals.py:42-58]().

Sources: [evals/run_evals.py:16-58](), [evals/fixtures/pass_default_discovery_candidate_pool.json:1-205]()

---

# Page: Unit Test Suite

# Unit Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/cases/superleads_user_visible_output_cases.json](evals/cases/superleads_user_visible_output_cases.json)
- [evals/user_visible_outputs/pass_bulk_customer_formal_delivery_fallback.md](evals/user_visible_outputs/pass_bulk_customer_formal_delivery_fallback.md)
- [plugins/superleads/scripts/preflight_capabilities.py](plugins/superleads/scripts/preflight_capabilities.py)
- [plugins/superleads/skills/using-superleads/SKILL.md](plugins/superleads/skills/using-superleads/SKILL.md)
- [scripts/audit_delivery.py](scripts/audit_delivery.py)
- [scripts/audit_product_market_analysis.py](scripts/audit_product_market_analysis.py)
- [scripts/preflight_capabilities.py](scripts/preflight_capabilities.py)
- [scripts/schema_validation.py](scripts/schema_validation.py)
- [scripts/validate_superleads_user_visible_output.py](scripts/validate_superleads_user_visible_output.py)
- [shared/policies/cross-platform-rules.md](shared/policies/cross-platform-rules.md)
- [tests/test_deep_verify_completeness.py](tests/test_deep_verify_completeness.py)
- [tests/test_export_workbook_fallback.py](tests/test_export_workbook_fallback.py)
- [tests/test_preflight_capabilities.py](tests/test_preflight_capabilities.py)
- [tests/test_schema_validation.py](tests/test_schema_validation.py)
- [tests/test_user_visible_boundary_projection.py](tests/test_user_visible_boundary_projection.py)
- [tests/test_zero_config_export.py](tests/test_zero_config_export.py)

</details>



The Superleads unit test suite (`tests/`) provides automated regression guardrails for core system mechanics, including runtime capability preflight, execution state management, schema validation, evidence-boundary projections, deep verification completeness, and zero-config export fallbacks.

Sources: `tests/` [tests/test_preflight_capabilities.py:1-413](), `tests/test_user_visible_boundary_projection.py:1-1008](), `tests/test_deep_verify_completeness.py:1-196]()

---

## 7.2.1 Capability Preflight and Codex Adapters

The preflight module guards against unverified tool usage and incorrect platform states. `tests/test_preflight_capabilities.py` tests `scripts/preflight_capabilities.py:preflight()` to ensure that missing capabilities, empty adapter reports, or uncanonical platforms are correctly evaluated and assigned status codes (`ready`, `blocked`, `not_assessed`).

```mermaid
graph TD
    sub5["User Prompt / Host Payload"] --> pre[preflight_capabilities.py:preflight]
    pre --> codex["Codex CLI Adapter Check"]
    pre --> cap["Capability Rules Evaluation"]
    codex --> tst["tests/test_preflight_capabilities.py"]
    cap --> tst
    tst --> res["Exit Codes: 0 (Ready), 1 (Blocked), 2 (Not Assessed)"]

    style pre fill:#f9f,stroke:#333,stroke-width:2px
    style tst fill:#f9f,stroke:#333,stroke-width:2px
```
*Diagram 1: Natural Language Space to Code Entity Space for Capability Preflight.*

Key test cases in `tests/test_preflight_capabilities.py` verify:
- Empty adapter reports invalidating Codex-owned capabilities [tests/test_preflight_capabilities.py:28-44]().
- Missing search capabilities blocking formal research [tests/test_preflight_capabilities.py:46-57]().
- Null or absent capability inputs resolving cleanly to `not_assessed` [tests/test_preflight_capabilities.py:68-76]().

Sources: `scripts/preflight_capabilities.py:1-447]`, `tests/test_preflight_capabilities.py:1-414]()

---

## 7.2.2 Schema Validation Guardrails

Local JSON Schema validation is guarded by `tests/test_schema_validation.py`, which exercises `scripts/schema_validation.py`. The system prevents external network calls during validation by bundling and rewriting schema references locally via `_validator()` and `_bundled_schema()`.

| Schema Utility Function | Target Module | Purpose |
| :--- | :--- | :--- |
| `_documents()` | `scripts/schema_validation.py` | Loads packaged `.schema.json` files from `shared/schemas` |
| `_target_for_reference()` | `scripts/schema_validation.py` | Resolves local schema pointers and URI fragments |
| `_bundled_schema()` | `scripts/schema_validation.py` | Constructs a self-contained fallback schema bundle for older `jsonschema` versions |

Sources: `scripts/schema_validation.py:22-162]`, `tests/test_schema_validation.py:1-100]()

---

## 7.2.3 User-Visible Boundary and Evidence Projection

`tests/test_user_visible_boundary_projection.py` ensures that user-facing Markdown reports generated by `export_superleads_markdown.py` and checked by `scripts/validate_superleads_user_visible_output.py` adhere strictly to evidence-only language rules.

```mermaid
graph TD
    md["Generated Markdown Report"] --> val["validate_superleads_user_visible_output.py:validate"]
    val --> rule["Route Required & Forbidden Keywords"]
    val --> intern["Internal Language Leak Guard"]
    rule --> testproj["tests/test_user_visible_boundary_projection.py"]
    intern --> testproj
    testproj --> gate["Pass / Fail Assertion"]

    style val fill:#f9f,stroke:#333,stroke-width:2px
    style testproj fill:#f9f,stroke:#333,stroke-width:2px
```
*Diagram 2: Natural Language Space to Code Entity Space for Boundary Projections.*

Key assertions covered in `tests/test_user_visible_boundary_projection.py`:
- Identity resolution status (`matched`, `pending`, `conflicted`, `unresolved`) correctly projects distinct business labels [tests/test_user_visible_boundary_projection.py:64-92]().
- Bulk legacy table formats fail the six-column contract validation check [tests/test_user_visible_boundary_projection.py:93-112]().
- Forbidden terms (e.g., `推荐客户`, `采购概率`, `客户背调报告` across incorrect routes) trigger validation failure codes [scripts/validate_superleads_user_visible_output.py:156-188](), [evals/cases/superleads_user_visible_output_cases.json:1-200]().

Sources: `scripts/validate_superleads_user_visible_output.py:1-1027]`, `tests/test_user_visible_boundary_projection.py:1-1008]()

---

## 7.2.4 Deep Verification Completeness and Signal States

`tests/test_deep_verify_completeness.py` guarantees that graphs with empty or unsearched collection fields report accurate diagnostic states across CSV and XLSX exports rather than failing silently or presenting ungrounded assumptions.

Functions verified in `tests/test_deep_verify_completeness.py`:
- `write_csv_sheets()` and `write_xlsx_sheets()` from `export_workbook.py` [tests/test_deep_verify_completeness.py:18-23]().
- `public_enrichment_empty_sheet_statuses()` evaluating unsearched states (`not_searched`, `searched_not_found`, `details_restricted`) [tests/test_deep_verify_completeness.py:156-176]().

Sources: `tests/test_deep_verify_completeness.py:1-196]`, `scripts/export_workbook.py:1-300]()`

---

## 7.2.5 Export Fallbacks and Zero-Config Deliveries

The test suite validates fallback mechanisms when external dependencies like `openpyxl` are absent or when host directory permissions restrict file generation.
- `tests/test_zero_config_export.py` guards against environment dependency failures by enforcing fallback to UTF-8-SIG CSV files [shared/policies/cross-platform-rules.md:8-9]() when XLSX compilation is unavailable.
- `tests/test_export_workbook_fallback.py` verifies chat-only working sheet delivery when neither the host session artifact directory nor the workspace root is writable [preflight_capabilities.py:67-73]().

Sources: `tests/test_zero_config_export.py:1-100]`, `tests/test_export_workbook_fallback.py:1-100]`, `shared/policies/cross-platform-rules.md:1-20()`

---

# Page: UAT: Input Precheck and Measurement

# UAT: Input Precheck and Measurement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HANDOFF.md](HANDOFF.md)
- [TASKS.md](TASKS.md)
- [docs/superleads-common-commands.md](docs/superleads-common-commands.md)
- [evals/run_evals.py](evals/run_evals.py)
- [meta/decision-log.md](meta/decision-log.md)
- [scripts/measure_superleads_uat.py](scripts/measure_superleads_uat.py)
- [scripts/precheck_superleads_uat_input.py](scripts/precheck_superleads_uat_input.py)
- [tests/test_superleads_uat_input_precheck.py](tests/test_superleads_uat_input_precheck.py)
- [tests/test_superleads_uat_measurement.py](tests/test_superleads_uat_measurement.py)

</details>



This wiki page documents section **7.3** of the Superleads codebase: real-business User Acceptance Testing (UAT) gates, timing and Git snapshots, claimed-path attestation, and the supporting scripts `scripts/precheck_superleads_uat_input.py` and `scripts/measure_superleads_uat.py` [TASKS.md:36-49]().

---

## 1. Overview and Purpose

During real-business UAT runs across Superleads' three research routes (Bulk Customer Development, Customer Background Research, and Product Outbound Market Analysis), two major failure modes previously caused friction and wasted review cycles:
1. **Late Input Rejection**: Structural mistakes—such as contact literals not anchored in opened source text, missing bidirectional SearchLog/Candidate links, or unprojected product attributes—were only caught by full validators or compilers after lengthy execution phases [TASKS.md:21-42]().
2. **Opaque Timing and Git Drift**: Manual UAT sessions suffered from unrecorded wall/active times, ambiguous repair counts, and unverified working tree states between runs [TASKS.md:44-50]().

To solve this, Superleads introduces two dedicated, read-only utilities:
- `scripts/precheck_superleads_uat_input.py`: Performs an instantaneous, read-only structural precheck prior to formal graph validation or evidence compilation [scripts/precheck_superleads_uat_input.py:1-8]().
- `scripts/measure_superleads_uat.py`: Manages an exact, route-neutral measurement ledger that tracks UAT lifecycle steps, gate attempts, first-pass success flags, wall/active elapsed time, and strict Git snapshot integrity [scripts/measure_superleads_uat.py:1-10]().

Sources: [TASKS.md:36-50](), [scripts/precheck_superleads_uat_input.py:1-8](), [scripts/measure_superleads_uat.py:1-10]()

---

## 2. Fast Structural Input Precheck (`precheck_superleads_uat_input.py`)

The precheck script (`scripts/precheck_superleads_uat_input.py`) is invoked before running full schema validation or formal validators [TASKS.md:36-42](). It is strictly read-only: it does not perform web searches, open sources, mutate graphs, or generate business conclusions [scripts/precheck_superleads_uat_input.py:1-8]().

### Key Checks Performed
- **Contact Literal Anchor Verification**: Ensures contact literals (emails, phones) and contact association texts are textually present within the referenced observation excerpts [scripts/precheck_superleads_uat_input.py:16-24]().
- **Enum Validity**: Validates that fields using restricted vocabularies conform to expected option lists without triggering expensive deep validation failures [scripts/precheck_superleads_uat_input.py:131-167]().
- **SearchLog & Candidate Bidirectional Links**: Guarantees that `search_logs` and `candidates` share valid mutual references (`result_refs` resolving correctly to candidate IDs, and each candidate pointing to an existing same-run search log) [TASKS.md:21-25](), [scripts/precheck_superleads_uat_input.py:177-194]().
- **Product Market Evidence Notes and Attribute Projection**: For outbound market analysis, checks observation quotes in compact evidence notes and ensures user-provided product attributes project correctly into product profiles and trigger items [TASKS.md:39]().

```mermaid
graph TD
    A["Raw UAT Input Graph"] --> B["scripts/precheck_superleads_uat_input.py"]
    B --> C{"Check Type"}
    C -->|"Research Routes"| D["Contact Literals & Associations"]
    C -->|"Research Routes"| E["SearchLog & Candidate Links"]
    C -->|"Product Market"| F["Compact Notes & Attribute Projection"]
    D --> G{"Passed?"}
    E --> G
    F --> G
    G -->|No| H["Emit Diagnostic Issues (Exit 1)"]
    G -->|Yes| I["Proceed to Formal Validator / Compiler"]

    subgraph "Code Entity Space"
    B
    D
    E
    F
    H
    I
    end
```
Sources: [TASKS.md:21-42](), [scripts/precheck_superleads_uat_input.py:1-194]()

---

## 3. UAT Measurement Ledger and Protocol (`measure_superleads_uat.py`)

The UAT measurement utility (`scripts/measure_superleads_uat.py`) creates and maintains an audit ledger (`uat_measurement.json` and `uat_metrics.json`) inside a designated UAT run directory (`.plugin-eval/manual/uat-runs/`) [TASKS.md:44-50](), [scripts/measure_superleads_uat.py:24-29]().

### Lifecycle Protocol Commands
1. **`init`**: Initializes the ledger, records the target route, captures the runtime package metadata, and records the initial Git status snapshot (`git status --porcelain=v1`) as raw bytes [TASKS.md:47](), [scripts/measure_superleads_uat.py:186-250]().
2. **`active-start` / `active-stop`**: Bounded interval markers that track active work time versus wall-clock elapsed time [scripts/measure_superleads_uat.py:251-310]().
3. **`record-gate`**: Records attempts and results (`passed`, `failed`, `skipped`) for required business and technical gates (e.g., `preflight`, `source_evidence`, `input_precheck_notes`, `compiler`, `input_precheck_graph`, `validator`, `audit`, `markdown_export`, `workbook_export`, `user_visible`, `claimed_path`) [scripts/measure_superleads_uat.py:42-54](). If a gate fails, a failure class (`capability_adapter`, `command_invocation`, `graph_contract`, `evidence_contract`, `exporter_completeness`, `measurement_protocol`, `other`) is logged [scripts/measure_superleads_uat.py:32-40]().
4. **`finalize`**: Validates that all required gates passed eventually, computes the `first_pass_success` boolean (true only if every required gate passed on its *first* attempt), counts repair cycles, and performs a byte-level comparison of the final Git status against the initial snapshot [TASKS.md:47-48](), [scripts/measure_superleads_uat.py:311-450]().
5. **`verify`**: Verifies the integrity of a portable UAT evidence package [docs/superleads-common-commands.md:67]().

```mermaid
sequenceDiagram
    participant Operator as "UAT Operator / Test Runner"
    participant Script as "scripts/measure_superleads_uat.py"
    participant Git as "Git Working Tree"
    participant Ledger as "uat_measurement.json"

    Operator->>Script: init --run-dir ... --route bulk_customer_development
    Script->>Git: git status --porcelain=v1 (Capture git-before.txt)
    Script->>Ledger: Write initial state & timestamp
    Operator->>Script: active-start --run-dir ...
    Operator->>Script: active-stop --run-dir ...
    Operator->>Script: record-gate --gate validator --result failed --failure-class graph_contract
    Script->>Ledger: Log failure & increment repair count
    Operator->>Script: record-gate --gate validator --result passed
    Script->>Ledger: Log gate pass
    Operator->>Script: finalize --required-gate preflight --required-gate validator ...
    Script->>Git: git status --porcelain=v1 (Capture git-after.txt)
    Script->>Ledger: Compute first_pass_success, git_unchanged, metrics
    Script-->>Operator: Return JSON Summary & Exit 0/1
```
Sources: [TASKS.md:44-50](), [scripts/measure_superleads_uat.py:1-450](), [docs/superleads-common-commands.md:61-67]()

---

## 4. Common Commands and Regression Testing

UAT measurement and precheck flows are integrated into Superleads' command reference and unit test suites [docs/superleads-common-commands.md:61-73](), [tests/test_superleads_uat_input_precheck.py:1-142](), [tests/test_superleads_uat_measurement.py:1-173]().

### Essential Commands
- **Run Input Precheck (Research Routes)**:
  ```bash
  python3 scripts/precheck_superleads_uat_input.py --route bulk_customer_development --graph graph.json --format json
  ```
  [docs/superleads-common-commands.md:63]()
- **Run Input Precheck (Product Market Notes)**:
  ```bash
  python3 scripts/precheck_superleads_uat_input.py --route product_outbound_market_analysis --graph source-observations.json --notes compact-evidence-notes.json --format json
  ```
  [docs/superleads-common-commands.md:64]()
- **Initialize UAT Measurement Ledger**:
  ```bash
  python3 scripts/measure_superleads_uat.py init --run-dir "$PWD/.plugin-eval/manual/uat-runs/superleads-uat-<utc>" --route bulk_customer_development --runtime-package "$PWD/dist/superleads" --token-usage-availability unknown --format json
  ```
  [docs/superleads-common-commands.md:62]()
- **Finalize UAT Ledger with Required Gates**:
  ```bash
  python3 scripts/measure_superleads_uat.py finalize --run-dir "$RUN_DIR" --required-gate preflight --required-gate validator --required-gate audit --required-gate markdown_export --required-gate workbook_export --required-gate user_visible --required-gate claimed_path --format json
  ```
  [docs/superleads-common-commands.md:66]()

### Unit and Regression Tests
- `tests/test_superleads_uat_input_precheck.py`: Tests precheck handling of valid pass graphs, bad contact literals, missing observation IDs, unprojected product attributes, and broken SearchLog/Candidate reverse links [tests/test_superleads_uat_input_precheck.py:37-139]().
- `tests/test_superleads_uat_measurement.py`: Validates ledger finalization, failure classification, repair cycle counting, and detection of Git status modifications or malformed captures [tests/test_superleads_uat_measurement.py:91-173]().

Sources: [docs/superleads-common-commands.md:61-77](), [tests/test_superleads_uat_input_precheck.py:1-142](), [tests/test_superleads_uat_measurement.py:1-173]()

---

# Page: Specifications and Design Records

# Specifications and Design Records

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meta/open-questions.md](meta/open-questions.md)
- [spec/10-product-outbound-market-analysis-contract.md](spec/10-product-outbound-market-analysis-contract.md)
- [spec/13-product-outbound-market-analysis-workbook-contract.md](spec/13-product-outbound-market-analysis-workbook-contract.md)
- [spec/14-product-outbound-market-analysis-evidence-boundary-rules.md](spec/14-product-outbound-market-analysis-evidence-boundary-rules.md)
- [spec/15-product-outbound-market-analysis-skill-orchestration.md](spec/15-product-outbound-market-analysis-skill-orchestration.md)
- [spec/19-product-outbound-market-analysis-real-source-collection-strategy.md](spec/19-product-outbound-market-analysis-real-source-collection-strategy.md)
- [spec/20-product-outbound-market-analysis-source-pack-contract.md](spec/20-product-outbound-market-analysis-source-pack-contract.md)
- [spec/22-product-outbound-market-analysis-end-to-end-runbook.md](spec/22-product-outbound-market-analysis-end-to-end-runbook.md)
- [spec/33-superleads-open-world-authority-source-model-slice-ad.md](spec/33-superleads-open-world-authority-source-model-slice-ad.md)

</details>



## Purpose and Scope

The `spec/` directory and `meta/` decision records serve as the authoritative contract and design specification layer behind the `superleads` codebase. These specifications govern the architectural slices, evidence-boundary rules, execution policies, and validation gates before any feature or runtime path is committed to code. 

For complete technical details, implementation plans, and slice breakdowns, see the child pages:
- [Product Market Analysis Specs (10–24, 29)](#8.1)
- [Superleads Kernel Slices (25–36) and Decision Log](#8.2)

Sources: `[spec/10-product-outbound-market-analysis-contract.md:1-22]()`, `[meta/open-questions.md:1-18]()`

---

## 8.1 Product Market Analysis Specs (10–24, 29)

The product market analysis route (Route 3) is governed by a comprehensive suite of specifications ranging from `spec/10` through `spec/24`, along with `spec/29`. These specifications establish the business boundaries, input contracts, multi-skill orchestration protocols, workbook export structures, and evidence-boundary constraints.

Key aspects covered in the child specification documents include:
- **Contracts and Business Boundaries**: Defining what the market route covers (objective market and access matrix) and what it explicitly excludes (no commercial viability or pricing recommendations) `[spec/10-product-outbound-market-analysis-contract.md:3-22]`.
- **Skill Orchestration and Evidence Handling**: Structuring the six-skill handoff pipeline, cross-validation matrices, and three-stage gating `[spec/15-product-outbound-market-analysis-skill-orchestration.md:30-41]`, `[spec/14-product-outbound-market-analysis-evidence-boundary-rules.md:15-28]`.
- **Source Packs and Collection Strategies**: Defining `SourcePack` and `SourceEntry` contracts for open-world data gathering without relying on hardcoded national registries `[spec/20-product-outbound-market-analysis-source-pack-contract.md:1-6, 51-66]`, `[spec/19-product-outbound-market-analysis-real-source-collection-strategy.md:1-15]`.
- **Workbook and Artifact Formats**: Establishing sheet hierarchies, state enums (such as `verified`, `candidate`, `derived_calculation`), and empty-value retention rules `[spec/13-product-outbound-market-analysis-workbook-contract.md:1-26]`.

For detailed specifications, output matrices, workbook structures, and runbooks, see [Product Market Analysis Specs (10–24, 29)](#8.1).

### Natural Language Specification to Code Execution Bridge

```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Product Market Contract (spec/10)""] --> B[""Skill Orchestration (spec/15)""]
        B --> C[""Evidence Boundary Rules (spec/14)""]
    end
    subgraph "Code Entity Space"
        C --> D[""validate_product_market_analysis.py""]
        C --> E[""export_product_market_workbook.py""]
        D --> F[""ProductMarketAnalysisGraph""]
        E --> G[""Workbook / CSV Output""]
    end
```
Sources: `[spec/10-product-outbound-market-analysis-contract.md:1-35]()`, `[spec/15-product-outbound-market-analysis-skill-orchestration.md:1-42]()`, `[spec/14-product-outbound-market-analysis-evidence-boundary-rules.md:1-28]()`

---

## 8.2 Superleads Kernel Slices (25–36) and Decision Log

The kernel specification layer (`spec/25` through `spec/36`) and metadata logs (`meta/decision-log.md`) record incremental design decisions, open questions, and foundational runtime guarantees. These slices cover user-visible contracts, markdown delivery formats, corroboration logic, freshness windows, and open-world authority modeling.

Key topics managed in this layer include:
- **Kernel Slices (S, T, U, AB, AC, AD, AE, AG, AH)**: Refining status projection vocabularies, authority profiles, freshness verification intervals, and background/bulk route behaviors.
- **Open-World Authority Model**: Establishing that authority cannot be inferred from domain suffixes or string matching alone, but requires verification of institution type, jurisdiction, and fact-domain capability `[spec/33-superleads-open-world-authority-source-model-slice-ad.md:7-42]`.
- **Decision Logs and Open Questions**: Tracking unresolved architectural boundaries, such as unique product identification schemas, multi-destination comparisons, and expert consultation triggers `[meta/open-questions.md:1-19]()`.

For deep dives into kernel slices, state mappings, and decision records, see [Superleads Kernel Slices (25–36) and Decision Log](#8.2).

### Decision Architecture to Validator Bridge

```mermaid
graph TD
    subgraph "Meta and Spec Decision Layer"
        H[""Decision Log (meta/decision-log.md)""] --> I[""Open World Authority Model (spec/33)""]
        I --> J[""Freshness and Corroboration Slices (AC/AB)""]
    end
    subgraph "Code Entity Space"
        J --> K[""audit_product_market_analysis.py""]
        J --> L[""validate_research_graph.py""]
        K --> M[""AuthorityVerificationRecord""]
        L --> N[""FreshnessRecord""]
    end
```
Sources: `[meta/open-questions.md:1-24]()`, `[spec/33-superleads-open-world-authority-source-model-slice-ad.md:1-55]()`

---

# Page: Product Market Analysis Specs (10–24, 29)

# Product Market Analysis Specs (10–24, 29)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PRODUCT-MARKET-INTAKE-BUG-ANALYSIS.md](PRODUCT-MARKET-INTAKE-BUG-ANALYSIS.md)
- [evals/fixtures/source_plan_cn_iso_alias_us_china_brief.json](evals/fixtures/source_plan_cn_iso_alias_us_china_brief.json)
- [evals/fixtures/source_plan_url_only_material_warning_brief.json](evals/fixtures/source_plan_url_only_material_warning_brief.json)
- [spec/10-product-outbound-market-analysis-contract.md](spec/10-product-outbound-market-analysis-contract.md)
- [spec/13-product-outbound-market-analysis-workbook-contract.md](spec/13-product-outbound-market-analysis-workbook-contract.md)
- [spec/14-product-outbound-market-analysis-evidence-boundary-rules.md](spec/14-product-outbound-market-analysis-evidence-boundary-rules.md)
- [spec/15-product-outbound-market-analysis-skill-orchestration.md](spec/15-product-outbound-market-analysis-skill-orchestration.md)
- [spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md](spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md)
- [spec/18-product-outbound-market-analysis-skill-copy-and-user-entry.md](spec/18-product-outbound-market-analysis-skill-copy-and-user-entry.md)
- [spec/19-product-outbound-market-analysis-real-source-collection-strategy.md](spec/19-product-outbound-market-analysis-real-source-collection-strategy.md)
- [spec/20-product-outbound-market-analysis-source-pack-contract.md](spec/20-product-outbound-market-analysis-source-pack-contract.md)
- [spec/22-product-outbound-market-analysis-end-to-end-runbook.md](spec/22-product-outbound-market-analysis-end-to-end-runbook.md)

</details>



## Purpose and Scope
This wiki page serves as the authoritative technical reference for the **Product Outbound Market Analysis** route (`product_outbound_market_analysis`) within the Superleads codebase. It consolidates design specs [spec/10-product-outbound-market-analysis-contract.md:1-115](), [spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md:1-157](), and associated slice documentation [spec/13-product-outbound-market-analysis-workbook-contract.md:1-212](), [spec/14-product-outbound-market-analysis-evidence-boundary-rules.md:1-154](), [spec/15-product-outbound-market-analysis-skill-orchestration.md:1-150](), [spec/18-product-outbound-market-analysis-skill-copy-and-user-entry.md:1-200](), [spec/19-product-outbound-market-analysis-real-source-collection-strategy.md:1-150](), [spec/20-product-outbound-market-analysis-source-pack-contract.md:1-139](), and [spec/22-product-outbound-market-analysis-end-to-end-runbook.md:1-144](). The scope covers the contract specifications, intake classification logic, independent graph data models, multi-domain skill orchestration, source pack registries, evidence boundary rules, and workbook output matrix contracts.

---

## 1. Product Market Analysis Contract & Intake Routing

The product market analysis route addresses the transformation of raw user intents containing products, categories, or candidate HS/HTS codes along with target markets and trade premises into an objective, verifiable information matrix [spec/10-product-outbound-market-analysis-contract.md:1-15](). 

Unlike bulk customer development or single-entity background research, the market analysis route strictly forbids commercial value judgments, market entry recommendations, or automated customer list generation [spec/10-product-outbound-market-analysis-contract.md:17-21]().

```mermaid
graph TD
    UserIntake["User Natural Language Input"] --> ClassifyRoute["scripts/route_superleads_intake.py"]
    ClassifyRoute -->|Product + Market Intent| BriefGen["MarketAnalysisBrief Generation"]
    BriefGen --> PlanSources["scripts/plan_product_market_sources.py"]
    PlanSources --> SelectPacks["Source Pack Registry Selection"]
    SelectPacks --> QueryPlan["Generated Query Plan & Search Logs"]
    
    classDef default stroke:#333,stroke-width:2px;
```
*Diagram 1: Natural Language Space to Code Entity Space for Intake and Source Planning.*

### Intake and Minimal Input Rules
- **Minimal Input**: A product name, category description, or candidate HS/HTS code combined with a target country/region is sufficient to initiate processing [spec/10-product-outbound-market-analysis-contract.md:25-35](). 
- **Graceful Degradation on Missing Models**: If specific model numbers or technical parameters are absent, the system executes a category-level analysis [spec/10-product-outbound-market-analysis-contract.md:29-38](). All conclusions under category-level analysis must be marked as conditional, preventing unauthorized final tariff classifications or definitive clearance assertions [spec/10-product-outbound-market-analysis-contract.md:29-38]().
- **Trade Premises Separation**: Seller country, export declaration country, country of origin (COO), departure location, and destination node are modeled independently [spec/10-product-outbound-market-analysis-contract.md:36-39]().

Sources: [spec/10-product-outbound-market-analysis-contract.md:1-115](), [spec/18-product-outbound-market-analysis-skill-copy-and-user-entry.md:1-150](), [PRODUCT-MARKET-INTAKE-BUG-ANALYSIS.md:1-95]()

---

## 2. Independent Data Model and Graph Architecture

The product market analysis route utilizes an independent graph structure, `ProductMarketAnalysisGraph`, to segregate market research data from customer discovery graphs (`ResearchGraph`) [spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md:17-27]().

```mermaid
graph TD
    MarketAnalysisRun["MarketAnalysisRun"] --> MarketAnalysisBrief["MarketAnalysisBrief"]
    MarketAnalysisBrief --> ProductSubject["ProductSubject"]
    MarketAnalysisBrief --> TradePremise["TradePremise"]
    ProductSubject --> ProductAttributeRecord["ProductAttributeRecord"]
    ProductAttributeRecord --> EvidenceCard["EvidenceCard"]
    SourceObservation["Source / Observation"] --> EvidenceCard
    EvidenceCard --> MatrixRowRecord["MatrixRowRecord"]
    EvidenceCard --> GapRecord["GapRecord"]
    EvidenceCard --> ConflictRecord["ConflictRecord"]
    MarketAnalysisRun --> MarketDeliveryManifest["MarketDeliveryManifest"]

    classDef default stroke:#333,stroke-width:2px;
```
*Diagram 2: Core Entity Relationship Model for ProductMarketAnalysisGraph.*

### Top-Level Graph Entities
- `MarketAnalysisRun`: Binds the execution run ID, brief version, execution modes, and delivery status [spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md:50-63]().
- `MarketAnalysisBrief`: Freezes the study scope, target market, export/origin parameters, and analysis modules requested [spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md:66-80]().
- `ProductSubject`: Represents the analyzed product version, component breakdown (body, battery, packaging), and attribute gaps [spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md:98-110]().
- `TradePremise`: Explicitly isolates seller country, export declaration country, origin country, and transit nodes [spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md:111-126]().
- `EvidenceCard`: The atomic unit of verified information linking observations to fields, ensuring provenance and preventing unverified prompt summaries from becoming facts [spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md:143-157]().

Sources: [spec/16-product-outbound-market-analysis-data-model-and-eval-fixtures.md:1-157]()

---

## 3. Skill Orchestration and Multi-Domain Pipeline

Execution across the market analysis route is distributed among six specialized analytical domains (Skills A through F), coordinated via frozen brief versions and mutual evidence cross-checks [spec/15-product-outbound-market-analysis-skill-orchestration.md:1-40]().

| Skill / Domain | Responsibilities | Mandatory Deliverables | Prohibited Actions |
|---|---|---|---|
| **Skill A: Scope & Attribute Identification** | Freezes product versions, trade premises, and attribute trigger tags [spec/15-product-outbound-market-analysis-skill-orchestration.md:65-75](). | Frozen Brief, Product Attribute Matrix, Trigger Tags [spec/15-product-outbound-market-analysis-skill-orchestration.md:70-70](). | Guessing technical parameters or HS codes [spec/15-product-outbound-market-analysis-skill-orchestration.md:72-72](). |
| **Skill B: Market Trends & Pricing** | Gathers Google Trends relative search interest, public reports, and platform pricing [spec/15-product-outbound-market-analysis-skill-orchestration.md:78-85](). | Trend metrics, price reference matrix with currency/date [spec/15-product-outbound-market-analysis-skill-orchestration.md:81-81](). | Equating search interest with sales volume or list price with transaction price [spec/15-product-outbound-market-analysis-skill-orchestration.md:83-83](). |
| **Skill C: Destination Access & Duties** | Evaluates target market regulations, certification, labeling, and tariff lines [spec/15-product-outbound-market-analysis-skill-orchestration.md:88-95](). | Regulatory matrix, tariff calculation basis, COO requirements, user material status [spec/15-product-outbound-market-analysis-skill-orchestration.md:92-92](). | Providing final tax rates or asserting product compliance without official sources [spec/15-product-outbound-market-analysis-skill-orchestration.md:94-94](). |
| **Skill D: Export Control & Regulations** | Determines export declaration country regulations, licensing, and trade controls [spec/15-product-outbound-market-analysis-skill-orchestration.md:98-107](). | Export condition matrix, inspection requirements, dual-use checks [spec/15-product-outbound-market-analysis-skill-orchestration.md:103-103](). | Confusing export declaration country with country of origin [spec/15-product-outbound-market-analysis-skill-orchestration.md:105-105](). |
| **Skill E: Logistics & Transit Nodes** | Identifies modal options, transport constraints, and statutory pre-filing nodes [spec/15-product-outbound-market-analysis-skill-orchestration.md:109-118](). | Logistics candidate matrix, operational cutoff points [spec/15-product-outbound-market-analysis-skill-orchestration.md:114-114](). | Committing to shipping schedules or optimal freight paths [spec/15-product-outbound-market-analysis-skill-orchestration.md:116-116](). |
| **Skill F: Cross-Review & Delivery** | Validates source provenance, boundary rules, and formats reports [spec/15-product-outbound-market-analysis-skill-orchestration.md:120-130](). | Markdown delivery, XLSX row matrix, source table, gap record [spec/15-product-outbound-market-analysis-skill-orchestration.md:125-125](). | Adding unverified facts or bypassing prohibition checks [spec/15-product-outbound-market-analysis-skill-orchestration.md:127-127](). |

Sources: [spec/15-product-outbound-market-analysis-skill-orchestration.md:1-150]()

---

## 4. Source Pack Strategy and Query Planning

Source Packs (`SourcePack`) serve as curated directories of entry points, jurisdiction codes, and query templates rather than static factual databases [spec/20-product-outbound-market-analysis-source-pack-contract.md:1-25]().

### Source Pack Types and Governance
- **Pack Categories**: `destination_market_access_pack`, `destination_certification_requirement_pack`, `destination_duty_tax_pack`, `destination_origin_proof_pack`, `export_country_pack`, `logistics_pack`, `market_signal_pack`, `common_rule_pack`, and `product_original_source_pack` [spec/20-product-outbound-market-analysis-source-pack-contract.md:55-66]().
- **Execution Flow**: Brief parameters and attribute trigger tags select applicable Source Packs (`scripts/plan_product_market_sources.py`), which generate structured query plans (`QueryTemplate`) containing search slots and observation requirements [spec/20-product-outbound-market-analysis-source-pack-contract.md:26-37]().
- **Boundary Enforcement**: Source Packs cannot be cited directly as factual authorities in output rows; only observations derived from opened sources (`Source`/`Observation`) populate `EvidenceCard` entries [spec/20-product-outbound-market-analysis-source-pack-contract.md:16-25]().

Sources: [spec/19-product-outbound-market-analysis-real-source-collection-strategy.md:1-100](), [spec/20-product-outbound-market-analysis-source-pack-contract.md:1-139]()

---

## 5. Evidence Boundaries and Upgrade Prohibitions

To preserve analytical integrity, the system enforces strict evidence boundary rules, blocking unverified or preliminary data from being promoted to verified statuses [spec/14-product-outbound-market-analysis-evidence-boundary-rules.md:1-28]().

### Key Prohibition Rules
- **Candidate vs. Final**: Candidate HS/HTS codes, candidate UN numbers, and preliminary web scrapes can never be output as final tariff or regulatory conclusions [spec/14-product-outbound-market-analysis-evidence-boundary-rules.md:19-27]().
- **Lithium Battery & Dangerous Goods (`EB-LB-01` to `EB-LB-06`)**: Discovering voltage/capacity derivations (e.g., $48\text{V} \times 20\text{Ah} = 960\text{Wh}$) or foreign test certificates (e.g., QCVN 91) does not automatically satisfy UN38.3, SDS, or packaging requirements [spec/14-product-outbound-market-analysis-evidence-boundary-rules.md:53-63]().
- **Certification vs. User Material Separation (`EB-CERT-01` to `EB-CERT-08`)**: The system must first determine target market regulatory requirements using official sources before evaluating user-provided certificates. User absence of a certificate does not imply the target market does not require it, nor does possessing a certificate automatically validate product compliance [spec/14-product-outbound-market-analysis-evidence-boundary-rules.md:75-87]().
- **Origin Proof Separation (`EB-ORI-01` to `EB-ORI-10`)**: Destination market proof-of-origin (COO) requirements must be modeled independently from the user's material readiness state [spec/14-product-outbound-market-analysis-evidence-boundary-rules.md:98-112]().

Sources: [spec/14-product-outbound-market-analysis-evidence-boundary-rules.md:1-154]()

---

## 6. Workbook and Output Contracts

Audited evidence cards and gap records compile into structured workbooks (`scripts/export_product_market_workbook.py`) and Markdown reports (`export_superleads_markdown.py`) [spec/13-product-outbound-market-analysis-workbook-contract.md:1-15]().

### Workbook Sheet Matrix
The output workbook organizes data across 12 dedicated sheets, maintaining strict formatting rules [spec/13-product-outbound-market-analysis-workbook-contract.md:84-212]():
1. `市场事实总览` (Market Fact Overview) [spec/13-product-outbound-market-analysis-workbook-contract.md:86-102]()
2. `产品档案与触发项` (Product Profile & Triggers) [spec/13-product-outbound-market-analysis-workbook-contract.md:103-116]()
3. `长期需求与搜索趋势` (Long-term Demand & Search Trends) [spec/13-product-outbound-market-analysis-workbook-contract.md:117-132]()
4. `公开市场资料与行业信息` (Public Market Data & Industry Info) [spec/13-product-outbound-market-analysis-workbook-contract.md:133-147]()
5. `线上市场与价格参考` (Online Market & Price Reference) [spec/13-product-outbound-market-analysis-workbook-contract.md:148-162]()
6. `季节、节日与销售窗口` (Seasons, Holidays & Sales Windows) [spec/13-product-outbound-market-analysis-workbook-contract.md:163-176]()
7. `产品准入与合规要求` (Product Access & Compliance Requirements) [spec/13-product-outbound-market-analysis-workbook-contract.md:177-190]()
   - Includes specialized rows for `origin_proof_requirement` separating target rules from user material status [spec/13-product-outbound-market-analysis-workbook-contract.md:191-212]().

Sources: [spec/13-product-outbound-market-analysis-workbook-contract.md:1-212]()

---

## 7. End-to-End Execution Runbook

The complete execution lifecycle progresses through 11 distinct operational stages governed by three explicit checkpoints [spec/22-product-outbound-market-analysis-end-to-end-runbook.md:1-39]():

```mermaid
graph TD
    Stage1["1. User Intake & Brief Draft"] --> Stage2["2. Brief Freezing (Gate 1)"]
    Stage2 --> Stage3["3. Attribute & Trigger Tagging"]
    Stage3 --> Stage4["4. Source Pack Selection"]
    Stage4 --> Stage5["5. Query Plan Generation"]
    Stage5 --> Stage6["6. Search Log & Candidate Collection"]
    Stage6 --> Stage7["7. Source Opening & Observation (Gate 2)"]
    Stage7 --> Stage8["8. Evidence Card Generation"]
    Stage8 --> Stage9["9. Skill Cross-Review & Boundary Check (Gate 3)"]
    Stage9 --> Stage10["10. Matrix Row Compilation"]
    Stage10 --> Stage11["11. Markdown & XLSX Delivery"]

    classDef default stroke:#333,stroke-width:2px;
```
*Diagram 3: End-to-End Execution Pipeline and Gate Verification Sequence.*

### Operational Gates
- **Gate 1: Brief Freezing Gate**: Ensures product version, destination country, export declaration country, and origin parameters are established before any downstream query execution [spec/22-product-outbound-market-analysis-end-to-end-runbook.md:33-36]().
- **Gate 2: Evidence Source Gate**: Requires actual source opening with verifiable locators, dates, and scope matching before any observation can support an evidence card [spec/22-product-outbound-market-analysis-end-to-end-runbook.md:37-38]().
- **Gate 3: Delivery Boundary Gate**: Validates that no candidate classifications, web snippets, or unverified assumptions violate evidence boundary prohibitions prior to matrix compilation [spec/22-product-outbound-market-analysis-end-to-end-runbook.md:39-40]().

Sources: [spec/22-product-outbound-market-analysis-end-to-end-runbook.md:1-144]()

---

# Page: Superleads Kernel Slices (25–36) and Decision Log

# Superleads Kernel Slices (25–36) and Decision Log

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HANDOFF.md](HANDOFF.md)
- [TASKS.md](TASKS.md)
- [docs/superleads-common-commands.md](docs/superleads-common-commands.md)
- [evals/fixtures/pass_customer_background_chillys_markdown.json](evals/fixtures/pass_customer_background_chillys_markdown.json)
- [evals/run_evals.py](evals/run_evals.py)
- [meta/decision-log.md](meta/decision-log.md)
- [meta/open-questions.md](meta/open-questions.md)
- [spec/28-superleads-markdown-delivery-code-slice-u.md](spec/28-superleads-markdown-delivery-code-slice-u.md)
- [spec/33-superleads-open-world-authority-source-model-slice-ad.md](spec/33-superleads-open-world-authority-source-model-slice-ad.md)
- [spec/34-superleads-user-visible-status-mapping-slice-ae.md](spec/34-superleads-user-visible-status-mapping-slice-ae.md)

</details>



## Purpose and Scope

This document details Superleads kernel slices 25 through 36, covering the user-visible contracts, markdown delivery engines (`scripts/export_superleads_markdown.py`), multi-source corroboration rules, freshness windows, open-world authority models (Slice AD), status mapping vocabularies (Slice AE), background and bulk development routing, as well as the historical and architectural decision logs (`meta/decision-log.md`) and open questions (`meta/open-questions.md`).

Sources: `meta/decision-log.md:1-133` [meta/decision-log.md:1-133](), `meta/open-questions.md:1-25` [meta/open-questions.md:1-24](), `spec/28-superleads-markdown-delivery-code-slice-u.md:1-78` [spec/28-superleads-markdown-delivery-code-slice-u.md:1-77]()

---

## 1. User-Visible Contract and Markdown Delivery (Slices S, T, U)

The markdown delivery subsystem transforms audited graphs and internal worksheet projections into clean, human-readable reports without executing side effects or introducing unverified claims [spec/28-superleads-markdown-delivery-code-slice-u.md:1-42](). The primary runtime entry point for rendering reports across all three business routes is `scripts/export_superleads_markdown.py` [evals/run_evals.py:27]().

```mermaid
graph TD
    UserIntake["UserNaturalLanguageIntake"] --> IntakeRouting["route_superleads_intake.py:classify()"]
    IntakeRouting --> RouteSelection{"RouteSelector"}
    
    RouteSelection -->|BulkDevelopment| BulkGraph["ResearchGraph:bulk_customer_development"]
    RouteSelection -->|CustomerBackground| BackgroundGraph["ResearchGraph:customer_background_research"]
    RouteSelection -->|ProductMarket| MarketGraph["ProductMarketAnalysisGraph"]

    BulkGraph --> MarkdownRunner["scripts/export_superleads_markdown.py"]
    BackgroundGraph --> MarkdownRunner
    MarketGraph --> MarkdownRunner

    MarkdownRunner --> AuditGate["Audit & Validation Gates"]
    AuditGate -->|Pass| ReportOutput["User-Visible Markdown Report"]
    AuditGate -->|Fail| BlockExport["Block Export / Fail Assertions"]

    sub5["Sources: evals/run_evals.py, spec/28-superleads-markdown-delivery-code-slice-u.md"]
```
*Figure 1: Bridging natural language routing to `export_superleads_markdown.py` and audit validation gates.*

Sources: `evals/run_evals.py:27-38` [evals/run_evals.py:27-38](), `spec/28-superleads-markdown-delivery-code-slice-u.md:1-78` [spec/28-superleads-markdown-delivery-code-slice-u.md:1-77]()

---

## 2. Evidence Boundaries: Corroboration and Freshness (Slices AB, AC)

Superleads enforces strict boundaries on how independent evidence sources are combined and how quickly data expires. 

### Corroboration and Freshness Windows
- **Corroboration (Slice AB):** Multiple weak sources pointing in the same direction may be classified as `multi_source_consistent`, but they cannot be automatically promoted to official administrative facts or regulatory compliance [spec/33-superleads-open-world-authority-source-model-slice-ad.md:45-54]().
- **Freshness Rules (Slice AC):** Facts and observations are subjected to domain-specific validity windows:
  - *Recent external factors / news:* 14 days [meta/open-questions.md:20-24]().
  - *Import tariffs, export requirements, online prices:* 30 days [meta/open-questions.md:20-24]().
  - *Google Trends / logistics indexes:* 90 days [meta/open-questions.md:20-24]().
  - *Destination certifications, market access, Rules of Origin (COO):* 180 days [meta/open-questions.md:20-24]().
  - *Market research / seasonal windows:* 365 days [meta/open-questions.md:20-24]().

Sources: `meta/open-questions.md:20-25` [meta/open-questions.md:20-24](), `spec/33-superleads-open-world-authority-source-model-slice-ad.md:45-54` [spec/33-superleads-open-world-authority-source-model-slice-ad.md:45-54]()

---

## 3. Authority Model and Status Mapping (Slices AD, AE)

Slice AD establishes the Open-World Authority Source Model (`AuthorityProfile`, `AuthorityVerificationRecord`), ensuring authority is bound to specific fact domains and jurisdictions rather than generalized domain suffixes (`.gov`) [spec/33-superleads-open-world-authority-source-model-slice-ad.md:1-122](). Slice AE maps internal technical states to 11 concise, human-readable user-visible statuses [spec/34-superleads-user-visible-status-mapping-slice-ae.md:54-73]().

```mermaid
graph TD
    RawObs["RawObservation / SourcePayload"] --> AuthProfile["AuthorityProfile:jurisdiction + institution_type"]
    AuthProfile --> AuthVerify["AuthorityVerificationRecord:fact_domain_check"]
    AuthVerify --> StatusProj["StatusProjectionEngine"]

    StatusProj --> InternalState{Internal State Enum}
    InternalState -->|verified| StateVerified["已有明确依据"]
    InternalState -->|candidate| StateCandidate["可作为线索"]
    InternalState -->|stale_needs_recheck| StateStale["资料过旧需复核"]
    InternalState -->|professional_confirmation_required| StateProf["需权威/专业复核"]

    StateVerified --> MarkdownExport["Markdown / XLSX Report"]
    StateCandidate --> MarkdownExport
    StateStale --> MarkdownExport
    StateProf --> MarkdownExport

    sub6["Sources: spec/33-superleads-open-world-authority-source-model-slice-ad.md, spec/34-superleads-user-visible-status-mapping-slice-ae.md"]
```
*Figure 2: Bridging observation ingestion to authority verification, internal state enums, and Slice AE user-visible status projection.*

Sources: `spec/33-superleads-open-world-authority-source-model-slice-ad.md:1-173` [spec/33-superleads-open-world-authority-source-model-slice-ad.md:1-173](), `spec/34-superleads-user-visible-status-mapping-slice-ae.md:1-195` [spec/34-superleads-user-visible-status-mapping-slice-ae.md:1-195]()

---

## 4. Background and Bulk Routes (Slices AG, AH)

The background research route and bulk customer development route handle entity due diligence and candidate discovery. They rely on structured anchor records (`ResearchGraph`, `Brief`, `Plan`) and strict checks ensuring that contact details map directly to observed source excerpts [evals/fixtures/pass_customer_background_chillys_markdown.json:1-132]().

Sources: `evals/fixtures/pass_customer_background_chillys_markdown.json:1-145` [evals/fixtures/pass_customer_background_chillys_markdown.json:1-145](), `evals/run_evals.py:27-38` [evals/run_evals.py:27-38]()

---

## 5. Decision Log and Open Questions

Superleads maintains strict architectural discipline through historical decision logs (`meta/decision-log.md`) [meta/decision-log.md:1-133]() and tracked open questions (`meta/open-questions.md`) [meta/open-questions.md:1-24]().

### Architectural Decision Summary
- **Independence of Market Analysis:** Product outbound market analysis was established as a distinct route separate from customer discovery and background verification [meta/decision-log.md:3-8]().
- **Trade Premise Separation:** Seller/export declaration country, country of origin (COO), actual departure port, and destination country are explicitly split to prevent flawed tax and customs calculations [meta/decision-log.md:14-18]().
- **Objective Reports Only:** Reports present facts, sources, dates, and limitations without rendering subjective business recommendations or purchase probabilities [meta/decision-log.md:19-23]().

Sources: `meta/decision-log.md:1-133` [meta/decision-log.md:1-133](), `meta/open-questions.md:1-25` [meta/open-questions.md:1-24]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [CHANGELOG.md](CHANGELOG.md)
- [HANDOFF.md](HANDOFF.md)
- [TASKS.md](TASKS.md)
- [docs/superleads-common-commands.md](docs/superleads-common-commands.md)
- [evals/cases/product_market_analysis_cases.json](evals/cases/product_market_analysis_cases.json)
- [evals/cases/superleads_user_visible_output_cases.json](evals/cases/superleads_user_visible_output_cases.json)
- [evals/run_evals.py](evals/run_evals.py)
- [evals/user_visible_outputs/pass_bulk_customer_formal_delivery_fallback.md](evals/user_visible_outputs/pass_bulk_customer_formal_delivery_fallback.md)
- [meta/decision-log.md](meta/decision-log.md)
- [scripts/export_product_market_workbook.py](scripts/export_product_market_workbook.py)
- [scripts/route_superleads_intake.py](scripts/route_superleads_intake.py)
- [scripts/superleads_execution_state.py](scripts/superleads_execution_state.py)
- [scripts/validate_product_market_analysis.py](scripts/validate_product_market_analysis.py)
- [scripts/validate_superleads_user_visible_output.py](scripts/validate_superleads_user_visible_output.py)
- [shared/references/default-discovery-reference.md](shared/references/default-discovery-reference.md)
- [shared/references/status-labels.md](shared/references/status-labels.md)
- [shared/schemas/product-market-analysis.schema.json](shared/schemas/product-market-analysis.schema.json)
- [tests/test_superleads_execution_state.py](tests/test_superleads_execution_state.py)
- [tests/test_superleads_task_modes.py](tests/test_superleads_task_modes.py)
- [tests/test_user_visible_boundary_projection.py](tests/test_user_visible_boundary_projection.py)

</details>



## Purpose and Scope

This wiki page defines the authoritative technical vocabulary, data objects, runtime contracts, and validation concepts used across the Superleads codebase. It serves as a cross-reference for developers, maintainers, and automated agents interacting with the repository at https://github.com/fleixweb/superleads. Each term includes its definition, operational behavior, and direct code pointers to its implementation or schema definition.

---

## 1. Routing, Task Modes, and Tiers

### L1 / L2
- **Definition**: The two operational tiers of Superleads research. **L1 (Discovery / Fast Tier)** focuses on quick public-signal collection, candidate pool extraction, and optional signal supplementation without deep contact-attribution validation. **L2 (Formal / Deep Tier)** performs rigorous verification, contact ownership mapping, audit checks, and official workbook compilation.
- **Code Pointers**: Defined conceptually in `shared/references/default-discovery-reference.md` and enforced in `scripts/audit_delivery.py` and `scripts/export_workbook.py`.
- **Sources**: `shared/references/default-discovery-reference.md:1-103` [shared/references/default-discovery-reference.md](), `scripts/audit_delivery.py:1-50` [scripts/audit_delivery.py]()

### discovery_snapshot
- **Definition**: A task mode representing rapid, breadth-first discovery of matching customer entities from public web sources, yielding a discovery candidate pool without forcing full L2 verification overhead.
- **Code Pointers**: Implemented and classified in `scripts/superleads_task_modes.py` and `scripts/route_superleads_intake.py`.
- **Sources**: `scripts/superleads_task_modes.py:1-60` [scripts/superleads_task_modes.py](), `scripts/route_superleads_intake.py:1-75` [scripts/route_superleads_intake.py]()

### formal_research
- **Definition**: A deep-verification task mode triggered when an audited standard development list or comprehensive background report is requested, invoking complete graph validation and audit rules.
- **Code Pointers**: Classified in `scripts/superleads_task_modes.py` and audited via `scripts/audit_delivery.py`.
- **Sources**: `scripts/superleads_task_modes.py:20-80` [scripts/superleads_task_modes.py](), `scripts/audit_delivery.py:1-65` [scripts/audit_delivery.py]()

### material_triage
- **Definition**: A preliminary task mode for reviewing, validating, and structuring user-supplied source materials, documents, or raw input data before executing deeper research or evidence compilation.
- **Code Pointers**: Handled in `scripts/superleads_task_modes.py` and evaluated via `scripts/precheck_superleads_uat_input.py`.
- **Sources**: `scripts/superleads_task_modes.py:10-50` [scripts/superleads_task_modes.py](), `scripts/precheck_superleads_uat_input.py:1-45` [scripts/precheck_superleads_uat_input.py]()

### route names
- **Definition**: The programmatic and user-facing identifiers for the three distinct business pathways supported by Superleads: `bulk_customer_development`, `customer_background_research`, and `product_outbound_market_analysis`.
- **Code Pointers**: Classified in `scripts/route_superleads_intake.py` and validated in `scripts/validate_superleads_user_visible_output.py`.
- **Sources**: `scripts/route_superleads_intake.py:50-150` [scripts/route_superleads_intake.py](), `scripts/validate_superleads_user_visible_output.py:57-88` [scripts/validate_superleads_user_visible_output.py]()

```mermaid
graph TD
    Intake["Natural Language Prompt"] --> Classify["route_superleads_intake.py: classify()"]
    Classify --> RouteBulk["bulk_customer_development"]
    Classify --> RouteBack["customer_background_research"]
    Classify --> RouteMarket["product_outbound_market_analysis"]
    RouteBulk --> ModeL1["discovery_snapshot (L1)"]
    RouteBulk --> ModeL2["formal_research (L2)"]
    RouteBack --> ModeBack["Customer Background Research"]
    RouteMarket --> ModeMarket["Product Outbound Market Analysis"]

    classDef default stroke:#000,fill:none;
```
*Sources: `scripts/route_superleads_intake.py:1-156` [scripts/route_superleads_intake.py](), `scripts/superleads_task_modes.py:1-90` [scripts/superleads_task_modes.py]()*

---

## 2. Bulk Customer Development & Delivery Entities

### candidate pool
- **Definition**: The L1 primary delivery structure consisting of a collection of discovered candidate entities, their basic attributes, and their signal summaries without requiring full entity normalization.
- **Code Pointers**: Defined in `shared/references/default-discovery-reference.md` and exported via `scripts/export_superleads_markdown.py`.
- **Sources**: `shared/references/default-discovery-reference.md:14-48` [shared/references/default-discovery-reference.md](), `scripts/export_superleads_markdown.py:30-90` [scripts/export_superleads_markdown.py]()

### standard development list
- **Definition**: An audited L2 delivery product consisting of an official workbook as the primary artifact plus a companion Markdown report, verifying business relevance and contact attribution.
- **Code Pointers**: Validated in `scripts/audit_delivery.py` and exported in `scripts/export_workbook.py`.
- **Sources**: `scripts/audit_delivery.py:1-80` [scripts/audit_delivery.py](), `scripts/export_workbook.py:20-110` [scripts/export_workbook.py]()

### initial_lead_list
- **Definition**: A historical or narrowly scoped nomenclature referencing the base L1 public-signal supplement subset, separated from full social, map, and trade summary sections unless explicitly requested.
- **Code Pointers**: Documented in `CHANGELOG.md` and validated in `scripts/validate_superleads_user_visible_output.py`.
- **Sources**: `CHANGELOG.md:45-53` [CHANGELOG.md](), `scripts/validate_superleads_user_visible_output.py:104-116` [scripts/validate_superleads_user_visible_output.py]()

### business_relevance_status
- **Definition**: A candidate property classifying business fit into one of five mutually exclusive states: `directly_related`, `possibly_related`, `insufficient_information`, `identity_pending`, or `explicitly_excluded_or_unrelated`.
- **Code Pointers**: Defined in `shared/references/default-discovery-reference.md` and tested in `tests/test_user_visible_boundary_projection.py`.
- **Sources**: `shared/references/default-discovery-reference.md:51-70` [shared/references/default-discovery-reference.md](), `tests/test_user_visible_boundary_projection.py:63-92` [tests/test_user_visible_boundary_projection.py]()

### UnassignedContactLead
- **Definition**: A data record representing an extracted public contact point (e.g., email, phone, contact form) that has not yet undergone rigorous entity attribution or ownership verification.
- **Code Pointers**: Managed within execution state helpers in `scripts/superleads_execution_state.py`.
- **Sources**: `scripts/superleads_execution_state.py:1-120` [scripts/superleads_execution_state.py]()

```mermaid
graph TD
    Pool["Candidate Pool (L1)"] --> Re {"business_relevance_status evaluated?"}
    Re -->|Direct/Possible| Match["Entity Matched & Observed"]
    Re -->|Pending/Insufficient| Unres["Unresolved / Identity Pending"]
    Match --> Audit["audit_delivery.py: audit_graph()"]
    Audit --> Standard["Standard Development List (L2)"]
    Standard --> Workbook["export_workbook.py: export_workbook"]

    classDef default stroke:#000,fill:none;
```
*Sources: `shared/references/default-discovery-reference.md:26-70` [shared/references/default-discovery-reference.md](), `scripts/audit_delivery.py:1-75` [scripts/audit_delivery.py]()*

---

## 3. Graph Models & Evidence Structures

### ResearchGraph
- **Definition**: The core JSON schema graph structure containing runs, briefs, plans, candidates, search logs, sources, observations, entities, and claims for customer research routes.
- **Code Pointers**: Defined in `shared/schemas/research-graph.schema.json` and validated by `scripts/validate_research_graph.py`.
- **Sources**: `shared/schemas/research-graph.schema.json:1-100` [shared/schemas/research-graph.schema.json](), `scripts/validate_research_graph.py:1-90` [scripts/validate_research_graph.py]()

### ProductMarketAnalysisGraph
- **Definition**: An independent JSON schema graph structure for the product outbound market analysis route, modeling trade premises, product attributes, evidence cards, and matrix rows.
- **Code Pointers**: Defined in `shared/schemas/product-market-analysis.schema.json` and validated in `scripts/validate_product_market_analysis.py`.
- **Sources**: `shared/schemas/product-market-analysis.schema.json:1-120` [shared/schemas/product-market-analysis.schema.json](), `scripts/validate_product_market_analysis.py:1-110` [scripts/validate_product_market_analysis.py]()

### TradePremise
- **Definition**: A structural record in product market analysis defining geo-roles (seller/export declaration country, country of origin, actual port of departure, and destination country/market).
- **Code Pointers**: Modeled in `shared/schemas/product-market-analysis.schema.json` and checked in `meta/decision-log.md`.
- **Sources**: `shared/schemas/product-market-analysis.schema.json:20-60` [shared/schemas/product-market-analysis.schema.json](), `meta/decision-log.md:14-18` [meta/decision-log.md]()

### EvidenceCard
- **Definition**: A structured card uniting opened source observations, excerpts, corroboration records, freshness records, and authority verification records into a verifiable claim unit.
- **Code Pointers**: Defined in `shared/schemas/product-market-analysis.schema.json` and compiled via `scripts/compile_product_market_evidence.py`.
- **Sources**: `shared/schemas/product-market-analysis.schema.json:40-90` [shared/schemas/product-market-analysis.schema.json](), `scripts/compile_product_market_evidence.py:1-89` [scripts/compile_product_market_evidence.py]()

### MatrixRowRecord
- **Definition**: A row entry within the product market analysis output matrix representing an evaluated domain (such as tariffs, regulatory access, or logistics) backed by EvidenceCards.
- **Code Pointers**: Validated in `scripts/validate_product_market_analysis.py` and exported via `scripts/export_product_market_workbook.py`.
- **Sources**: `scripts/validate_product_market_analysis.py:30-100` [scripts/validate_product_market_analysis.py](), `scripts/export_product_market_workbook.py:1-90` [scripts/export_product_market_workbook.py]()

### SearchLog / Source / Observation / Claim
- **Definition**: The fundamental provenance chain where a query produces a `SearchLog`, leading to an opened `Source`, capturing a verbatim `Observation`, and resulting in a grounded `Claim`.
- **Code Pointers**: Defined across `shared/schemas/research-graph.schema.json` and validated by graph validation scripts.
- **Sources**: `shared/schemas/research-graph.schema.json:50-150` [shared/schemas/research-graph.schema.json]()

```mermaid
graph TD
    SearchLog["SearchLog (Query & Results)"] --> Source["Source (Target URL / Entry)"]
    Source --> Observation["Observation (Verbatim Excerpt)"]
    Observation --> EvidenceCard["EvidenceCard (Corroborated)"]
    EvidenceCard --> MatrixRow["MatrixRowRecord / Candidate Signal"]
    MatrixRow --> Graph["ResearchGraph / ProductMarketAnalysisGraph"]

    classDef default stroke:#000,fill:none;
```
*Sources: `shared/schemas/research-graph.schema.json:1-120` [shared/schemas/research-graph.schema.json](), `shared/schemas/product-market-analysis.schema.json:1-100` [shared/schemas/product-market-analysis.schema.json]()*

---

## 4. Evidence Boundary and Quality Records

### CorroborationRecord
- **Definition**: A record verifying that a claim or observation is supported by multiple independent, non-colliding source observations.
- **Code Pointers**: Defined in `shared/schemas/product-market-analysis.schema.json` and evaluated in market validation rules.
- **Sources**: `shared/schemas/product-market-analysis.schema.json:60-95` [shared/schemas/product-market-analysis.schema.json]()

### FreshnessRecord
- **Definition**: A metadata record capturing the observation date, validity window, and recency status of a gathered source to prevent stale data from being treated as current.
- **Code Pointers**: Defined in `shared/schemas/product-market-analysis.schema.json` and tested in eviction/validation test suites.
- **Sources**: `shared/schemas/product-market-analysis.schema.json:70-105` [shared/schemas/product-market-analysis.schema.json]()

### AuthorityVerificationRecord
- **Definition**: An evaluation record ensuring that evidence backing high-stakes regulatory, tariff, or compliance claims originates from official, authoritative, or primary sources rather than aggregate summaries.
- **Code Pointers**: Defined in `shared/schemas/product-market-analysis.schema.json` and enforced by market analysis validators.
- **Sources**: `shared/schemas/product-market-analysis.schema.json:80-115` [shared/schemas/product-market-analysis.schema.json]()

```mermaid
graph TD
    Raw["Raw Claim / Observation"] --> Corroboration["CorroborationRecord (Multi-Source Check)"]
    Raw --> Freshness["FreshnessRecord (Recency & Validity Window)"]
    Raw --> Authority["AuthorityVerificationRecord (Primary Source Check)"]
    Corroboration --> Valid["Valid EvidenceCard"]
    Freshness --> Valid
    Authority --> Valid

    classDef default stroke:#000,fill:none;
```
*Sources: `shared/schemas/product-market-analysis.schema.json:60-120` [shared/schemas/product-market-analysis.schema.json]() *

---

## 5. Runtime Machinery, Delivery, and Packaging

### capability gate
- **Definition**: A preflight check verifying whether host capabilities (`search.web`, `source.open`, `browser.render`, `document.extract`) are available, unknown, or blocked before executing research routines.
- **Code Pointers**: Implemented in `scripts/preflight_capabilities.py`.
- **Sources**: `scripts/preflight_capabilities.py:1-100` [scripts/preflight_capabilities.py]()

### artifact-directory ladder
- **Definition**: A three-level file-delivery hierarchy: host-provided artifact directory, writable workspace root, and chat-only fallback. Ensures robust file export across diverse execution hosts.
- **Code Pointers**: Documented in `CHANGELOG.md` and implemented in `scripts/export_workbook.py`.
- **Sources**: `CHANGELOG.md:51-63` [CHANGELOG.md](), `scripts/export_workbook.py:1-50` [scripts/export_workbook.py]()

### no-script delivery contract
- **Definition**: The authoritative contract regulating Markdown and table layout structures for no-script and standard outputs, ensuring fixed section orders and canonical headers.
- **Code Pointers**: Documented in `CHANGELOG.md` and enforced via `scripts/validate_superleads_user_visible_output.py`.
- **Sources**: `CHANGELOG.md:34-44` [CHANGELOG.md](), `scripts/validate_superleads_user_visible_output.py:20-103` [scripts/validate_superleads_user_visible_output.py]()

### claimed-path attestation
- **Definition**: An audit and measurement protocol that verifies whether executed execution paths match stated tasks and records git snapshots, timing metrics, and pass/fail gates.
- **Code Pointers**: Implemented in `scripts/measure_superleads_uat.py`.
- **Sources**: `scripts/measure_superleads_uat.py:1-55` [scripts/measure_superleads_uat.py]()

### lean runtime package
- **Definition**: The stripped-down distribution artifact (`dist/superleads/`) containing only necessary manifests, hooks, skills, scripts, shared modules, and specs, built specifically for plugin marketplaces.
- **Code Pointers**: Built by `scripts/build_superleads_plugin_package.py` and verified by `scripts/check_superleads_plugin_distribution.py`.
- **Sources**: `CHANGELOG.md:100-102` [CHANGELOG.md](), `scripts/build_superleads_plugin_package.py:1-60` [scripts/build_superleads_plugin_package.py]()

```mermaid
graph TD
    Preflight["Preflight Checks (preflight_capabilities.py)"] --> Ladder["Artifact Directory Ladder (Host -> Workspace -> Chat)"]
    Ladder --> Export["Export Workbooks & Markdown"]
    Export --> Package["Lean Runtime Package (build_superleads_plugin_package.py)"]
    Package --> UAT["Attestation & Measurement (measure_superleads_uat.py)"]

    classDef default stroke:#000,fill:none;
```
*Sources: `scripts/preflight_capabilities.py:1-90` [scripts/preflight_capabilities.py](), `scripts/build_superleads_plugin_package.py:1-55` [scripts/build_superleads_plugin_package.py](), `scripts/measure_superleads_uat.py:1-50` [scripts/measure_superleads_uat.py]() *

---

## 6. Guardrails and Validation Vocabulary

### user-visible status words
- **Definition**: The mandatory, localized vocabulary required in user-facing reports (such as `已匹配主体`, `主体待确认`, `信息不足`, `来源受限`) to prevent ambiguous or misleading status presentations.
- **Code Pointers**: Validated in `scripts/validate_superleads_user_visible_output.py` and tested in `tests/test_user_visible_boundary_projection.py`.
- **Sources**: `scripts/validate_superleads_user_visible_output.py:20-88` [scripts/validate_superleads_user_visible_output.py](), `tests/test_user_visible_boundary_projection.py:63-112` [tests/test_user_visible_boundary_projection.py]()

### internal language leakage
- **Definition**: A defect where internal runtime identifiers, schema class names, script filenames (e.g., `EvidenceCard`, `SearchLog`, `preflight_capabilities.py`), or stack traces leak into user-facing Markdown or chat responses.
- **Code Pointers**: Guarded against in `scripts/validate_superleads_user_visible_output.py`.
- **Sources**: `scripts/validate_superleads_user_visible_output.py:190-251` [scripts/validate_superleads_user_visible_output.py]()

```mermaid
graph TD
    Output["Generated Output Text"] --> CheckLeak["validate_superleads_user_visible_output.py (Leakage Check)"]
    Output --> CheckWords["Verify User-Visible Status Words"]
    CheckLeak -->|Pass| Clean["Deliver to User"]
    CheckLeak -->|Fail| Reject["Reject Output (Internal Language Detected)"]
    CheckWords -->|Pass| Clean
    CheckWords -->|Fail| Reject

    classDef default stroke:#000,fill:none;
```
*Sources: `scripts/validate_superleads_user_visible_output.py:1-251` [scripts/validate_superleads_user_visible_output.py]() *