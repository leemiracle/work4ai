<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · extra page Modernization Agents and Workflows · fetched 2026-11-22 -->

# Modernization Agents and Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/code-modernization/agents/business-rules-extractor.md](plugins/code-modernization/agents/business-rules-extractor.md)
- [plugins/code-modernization/agents/legacy-analyst.md](plugins/code-modernization/agents/legacy-analyst.md)
- [plugins/code-modernization/agents/scaffolder.md](plugins/code-modernization/agents/scaffolder.md)
- [plugins/code-modernization/agents/security-auditor.md](plugins/code-modernization/agents/security-auditor.md)
- [plugins/code-modernization/agents/version-delta-analyst.md](plugins/code-modernization/agents/version-delta-analyst.md)
- [plugins/code-modernization/assets/topology-viewer.html](plugins/code-modernization/assets/topology-viewer.html)
- [plugins/code-modernization/commands/modernize-extract-rules.md](plugins/code-modernization/commands/modernize-extract-rules.md)
- [plugins/code-modernization/commands/modernize-harden.md](plugins/code-modernization/commands/modernize-harden.md)
- [plugins/code-modernization/commands/modernize-map.md](plugins/code-modernization/commands/modernize-map.md)
- [plugins/code-modernization/workflows/extract-rules.js](plugins/code-modernization/workflows/extract-rules.js)
- [plugins/code-modernization/workflows/harden-scan.js](plugins/code-modernization/workflows/harden-scan.js)
- [plugins/code-modernization/workflows/portfolio-assess.js](plugins/code-modernization/workflows/portfolio-assess.js)
- [plugins/code-modernization/workflows/reimagine-scaffold.js](plugins/code-modernization/workflows/reimagine-scaffold.js)
- [plugins/code-modernization/workflows/uplift-deltas.js](plugins/code-modernization/workflows/uplift-deltas.js)
- [plugins/code-modernization/workflows/uplift-migrate.js](plugins/code-modernization/workflows/uplift-migrate.js)

</details>



This page describes the specialized subagents and JavaScript workflow orchestrators used by the `code-modernization` plugin. It focuses on how the workflows coordinate analysis, verification, and migration work, and how their structured results are returned to the calling session. [plugins/code-modernization/workflows/portfolio-assess.js:1-8]()

Sources: [plugins/code-modernization/workflows/portfolio-assess.js:1-8]()

## Specialized Modernization Agents

The modernization workflows dispatch purpose-specific agents with defined roles and structured outputs. The available agent definitions include legacy analysis, business-rule extraction, security review, version-delta analysis, and scaffolding. [plugins/code-modernization/agents/legacy-analyst.md:1-70]() [plugins/code-modernization/agents/business-rules-extractor.md:1-76]() [plugins/code-modernization/agents/security-auditor.md:1-100]() [plugins/code-modernization/agents/version-delta-analyst.md:1-121]() [plugins/code-modernization/agents/scaffolder.md:1-40]()

### Core Agent Roster

| Agent | Role | Responsibility |
|:---|:---|:---|
| `legacy-analyst` | Discovery | Analyzes legacy systems and supplies information used in modernization assessment. [plugins/code-modernization/agents/legacy-analyst.md:1-70]() |
| `business-rules-extractor` | Logic mining | Finds business rules for structured, testable specifications. [plugins/code-modernization/agents/business-rules-extractor.md:1-76]() |
| `security-auditor` | Risk analysis | Reviews security risks such as injection, authentication and access-control gaps, secrets, and vulnerable dependencies. [plugins/code-modernization/agents/security-auditor.md:7-43]() |
| `version-delta-analyst` | Uplift analysis | Identifies breaking or behavioral changes between versions of the same stack that the codebase actually uses. [plugins/code-modernization/agents/version-delta-analyst.md:7-25]() |
| `scaffolder` | Code generation | Scaffolds services based on an approved architecture and behavior contract. [plugins/code-modernization/agents/scaffolder.md:1-40]() |

The security auditor is explicitly read-only, treats source code as data rather than instructions, and reports instruction-shaped content instead of following it. [plugins/code-modernization/agents/security-auditor.md:81-100]()

Sources: [plugins/code-modernization/agents/legacy-analyst.md:1-70](), [plugins/code-modernization/agents/business-rules-extractor.md:1-76](), [plugins/code-modernization/agents/security-auditor.md:7-100](), [plugins/code-modernization/agents/version-delta-analyst.md:7-121](), [plugins/code-modernization/agents/scaffolder.md:1-40]()

## Workflow Orchestrators

Workflow scripts export `meta` describing their registered name, purpose, invocation conditions, and phases. They normalize workflow arguments that may arrive as either parsed objects or JSON strings, validate required inputs, and dispatch agents through workflow primitives such as `pipeline`, `parallel`, and `agent`. [plugins/code-modernization/workflows/portfolio-assess.js:1-20]() [plugins/code-modernization/workflows/harden-scan.js:1-27]() [plugins/code-modernization/workflows/extract-rules.js:1-17]()

| Workflow | Main role | Orchestration pattern | Result or boundary |
|:---|:---|:---|:---|
| `portfolio-assess.js` | Survey a portfolio of systems. [plugins/code-modernization/workflows/portfolio-assess.js:1-8]() | Runs one metrics agent per system through `pipeline()`. [plugins/code-modernization/workflows/portfolio-assess.js:61-88]() | Returns surveyed rows, unmeasured systems, and the complexity-index formula. [plugins/code-modernization/workflows/portfolio-assess.js:90-110]() |
| `harden-scan.js` | Find and verify security findings. [plugins/code-modernization/workflows/harden-scan.js:1-11]() | Parallel class-scoped finders, followed by per-finding verification and additional review for critical findings. [plugins/code-modernization/workflows/harden-scan.js:7-9]() | Supplies triage inputs; remediation drafting and patch review remain in the calling session. [plugins/code-modernization/workflows/harden-scan.js:1-10]() |
| `extract-rules.js` | Mine and verify business rules. [plugins/code-modernization/workflows/extract-rules.js:1-17]() | Uses module-sharded batches or whole-estate lens rounds; verifies fresh rules and then runs a P0 panel and data-object catalog. [plugins/code-modernization/workflows/extract-rules.js:19-41]() | Returns structured rule cards; the caller writes `BUSINESS_RULES.md` and `DATA_OBJECTS.md`. [plugins/code-modernization/workflows/extract-rules.js:5-6]() |
| `uplift-deltas.js` | Catalog same-stack version differences that apply to the code. [plugins/code-modernization/workflows/uplift-deltas.js:1-11]() | Finds deltas by category and verifies each cited delta. [plugins/code-modernization/workflows/uplift-deltas.js:7-10]() | Returns delta cards; migration and build/dual-run gates are outside this workflow. [plugins/code-modernization/workflows/uplift-deltas.js:5-6]() |
| `reimagine-scaffold.js` | Scaffold services from an approved reimagined architecture. [plugins/code-modernization/workflows/reimagine-scaffold.js:1-8]() | Dispatches one agent per service with `parallel()`. [plugins/code-modernization/workflows/reimagine-scaffold.js:59-86]() | Returns per-service outcomes and aggregate counts. [plugins/code-modernization/workflows/reimagine-scaffold.js:88-103]() |
| `uplift-migrate.js` | Fan out same-stack migration across project or module units. [plugins/code-modernization/workflows/uplift-migrate.js:1-14]() | Uses dependency-aware batches and a per-batch build-rate circuit breaker. [plugins/code-modernization/workflows/uplift-migrate.js:4-12]() | Returns results and re-passable unit lists for remaining, failed, or dependency-blocked work. [plugins/code-modernization/workflows/uplift-migrate.js:1-6]() |

Sources: [plugins/code-modernization/workflows/portfolio-assess.js:1-110](), [plugins/code-modernization/workflows/harden-scan.js:1-11](), [plugins/code-modernization/workflows/extract-rules.js:1-58](), [plugins/code-modernization/workflows/uplift-deltas.js:1-11](), [plugins/code-modernization/workflows/reimagine-scaffold.js:1-103](), [plugins/code-modernization/workflows/uplift-migrate.js:1-14]()

### Portfolio assessment

`portfolio-assess.js` requires a `parentDir` and a non-empty `systems` array. It rejects unsafe directory and system names before constructing agent prompts. [plugins/code-modernization/workflows/portfolio-assess.js:16-32]() Each system is surveyed independently by a `code-modernization:legacy-analyst` agent. The requested measurements include source lines, language mix, complexity, dependency-manifest signals, documentation coverage, and modernization risks. [plugins/code-modernization/workflows/portfolio-assess.js:61-81]()

The workflow computes `complexityPerKsloc` and the COCOMO-II basic `complexityIndex` deterministically from the agent results, sorts surveyed systems by that index, and returns failed surveys under `unmeasured`. The index is expressly a relative ranking measure, not a schedule or cost estimate. [plugins/code-modernization/workflows/portfolio-assess.js:84-110]()

Sources: [plugins/code-modernization/workflows/portfolio-assess.js:16-32](), [plugins/code-modernization/workflows/portfolio-assess.js:42-59](), [plugins/code-modernization/workflows/portfolio-assess.js:61-110]()

### Security hardening scan

`harden-scan.js` defines five finder classes: `injection`, `auth`, `secrets`, `deps`, and `input`. Findings use a structured schema with CWE, severity, source location, exploit scenario, recommended fix, and masked evidence; credential metadata and instruction-shaped-content suspects have dedicated fields. [plugins/code-modernization/workflows/harden-scan.js:47-82]() The script also defines a verdict schema for judging whether a finding is real and, when appropriate, adjusting its severity. [plugins/code-modernization/workflows/harden-scan.js:84-96]()

The workflow supports targeted reruns using `classes` and `findings` arguments. These represent earlier coverage gaps: finder classes that did not run and findings that were not verified. [plugins/code-modernization/workflows/harden-scan.js:107-124]() The workflow is limited to scanning and triage input; the calling session handles remediation patches and their per-hunk review. [plugins/code-modernization/workflows/harden-scan.js:1-10]()

Sources: [plugins/code-modernization/workflows/harden-scan.js:1-11](), [plugins/code-modernization/workflows/harden-scan.js:29-45](), [plugins/code-modernization/workflows/harden-scan.js:47-96](), [plugins/code-modernization/workflows/harden-scan.js:98-124]()

### Business-rule extraction

`extract-rules.js` selects between two extraction modes. In module mode, each module gets one extractor covering the three rule lenses, and modules run in ordered batches; each batch’s fresh rules are deduplicated and verified before the next batch. In lens mode, three whole-estate extractors cover calculations, validations, and lifecycle logic in rounds until a stopping condition or `maxRounds` is reached. [plugins/code-modernization/workflows/extract-rules.js:19-41]()

Module names and domains are sanitized as labels, while file paths are validated separately because they identify files to inspect. Malformed entries are logged and reported as dropped modules; an empty or unusable module list is an argument error rather than an implicit switch to whole-estate mode. [plugins/code-modernization/workflows/extract-rules.js:82-115]()

The script uses ordered `parallel()` barriers rather than a completion-ordered pipeline so that agent spawn order is reproducible for journal replay. It returns failure and coverage information so the caller can rerun affected shards; the calling session writes the final rule and data-object artifacts. [plugins/code-modernization/workflows/extract-rules.js:40-58]() [plugins/code-modernization/commands/modernize-extract-rules.md:66-101]()

Sources: [plugins/code-modernization/workflows/extract-rules.js:1-58](), [plugins/code-modernization/workflows/extract-rules.js:82-115](), [plugins/code-modernization/commands/modernize-extract-rules.md:66-101]()

### Version-delta catalog

`uplift-deltas.js` requires `system`, `source`, and `target`, and accepts an optional `projectPattern`. Its schema divides deltas into `API-removed`, `Behavioral-silent`, `Project-system`, and `Dependency`; a delta records its source site, old-to-new change, fix class, and confidence. [plugins/code-modernization/workflows/uplift-deltas.js:19-32]() [plugins/code-modernization/workflows/uplift-deltas.js:47-73]()

Each proposed delta has a referee verdict of `confirmed`, `not-hit`, or `wrong-site`, with an optional corrected site or fix-class correction. The workflow directs agents to treat source as data, remain read-only, and mask credentials. [plugins/code-modernization/workflows/uplift-deltas.js:34-45]() [plugins/code-modernization/workflows/uplift-deltas.js:75-88]()

Sources: [plugins/code-modernization/workflows/uplift-deltas.js:19-45](), [plugins/code-modernization/workflows/uplift-deltas.js:47-88]()

### Reimagined-service scaffolding

`reimagine-scaffold.js` requires a system and a non-empty service list. It validates system and service names because those names participate in filesystem paths, and fences service responsibilities because they derive from analysis of untrusted legacy code. [plugins/code-modernization/workflows/reimagine-scaffold.js:16-40]()

After architecture approval, it dispatches one `code-modernization:scaffolder` agent per service. Agents are scoped to disjoint directories under `modernized/<system>-reimagined/<service>/` and are instructed to read the approved architecture and behavior-contract documents. [plugins/code-modernization/workflows/reimagine-scaffold.js:1-8]() [plugins/code-modernization/workflows/reimagine-scaffold.js:59-86]() The returned object identifies scaffolded and unscaffolded services and totals acceptance tests and pending rules. [plugins/code-modernization/workflows/reimagine-scaffold.js:88-103]()

Sources: [plugins/code-modernization/workflows/reimagine-scaffold.js:1-8](), [plugins/code-modernization/workflows/reimagine-scaffold.js:16-57](), [plugins/code-modernization/workflows/reimagine-scaffold.js:59-103]()

### Dependency-aware uplift migration

`uplift-migrate.js` requires a system, source and target versions, and non-empty migration units. It validates unit names and normalizes relative paths, rejecting traversal, absolute paths, and overlapping unit directories that could cause agents to share write scopes. [plugins/code-modernization/workflows/uplift-migrate.js:21-30]() [plugins/code-modernization/workflows/uplift-migrate.js:37-108]()

Each unit can declare sibling dependencies. The workflow’s documented contract is to batch a unit only after its dependencies have built, so a unit and its dependency do not migrate concurrently. Dependencies outside the current fan-out are treated as already satisfied and logged. [plugins/code-modernization/workflows/uplift-migrate.js:79-92]() [plugins/code-modernization/workflows/uplift-migrate.js:110-119]()

The migration workflow is intended to run only after a pilot migration, a playbook, and human approval. Its result includes re-passable lists for units not attempted, units whose builds failed, and units blocked by dependencies. [plugins/code-modernization/workflows/uplift-migrate.js:1-12]()

Sources: [plugins/code-modernization/workflows/uplift-migrate.js:1-14](), [plugins/code-modernization/workflows/uplift-migrate.js:21-119]()

## Technical Diagrams

### Portfolio Assessment: Natural Language Space to Code Entity Space

This diagram connects the portfolio heat-map task to the argument handling, pipeline, agent type, schema, and formula used by `portfolio-assess.js`. [plugins/code-modernization/workflows/portfolio-assess.js:16-20]() [plugins/code-modernization/workflows/portfolio-assess.js:42-59]() [plugins/code-modernization/workflows/portfolio-assess.js:61-110]()

```mermaid
graph TD
    A["Portfolio heat-map"] --> B["parentDir and systems"]
    B --> C["pipeline()"]
    C --> D["agentType: code-modernization:legacy-analyst"]
    D --> E["SYSTEM_SCHEMA"]
    E --> F["sloc and complexityTotal"]
    F --> G["ksloc = sloc / 1000"]
    G --> H["complexityIndex = 2.94 × KSLOC^1.10"]
    H --> I["rows sorted by complexityIndex"]
    I --> J["analysis/portfolio.html rendered by caller"]
```

Sources: [plugins/code-modernization/workflows/portfolio-assess.js:16-20](), [plugins/code-modernization/workflows/portfolio-assess.js:42-59](), [plugins/code-modernization/workflows/portfolio-assess.js:61-110]()

### Security Scan: Natural Language Space to Code Entity Space

This diagram maps the security-scan task to its finder classes, data schemas, and verification stage. [plugins/code-modernization/workflows/harden-scan.js:47-105]() The security-auditor definition establishes the review scope and read-only, untrusted-content discipline. [plugins/code-modernization/agents/security-auditor.md:7-43]() [plugins/code-modernization/agents/security-auditor.md:81-100]()

```mermaid
graph TD
    A["Security hardening scan"] --> B["legacy/<system>"]
    B --> C["CLASSES"]
    C --> D["injection"]
    C --> E["auth"]
    C --> F["secrets"]
    C --> G["deps"]
    C --> H["input"]
    D --> I["FINDINGS_SCHEMA"]
    E --> I
    F --> I
    G --> I
    H --> I
    I --> J["VERDICT_SCHEMA"]
    J --> K["findings and coverage gaps"]
    K --> L["Calling session writes SECURITY_FINDINGS.md and remediation artifacts"]
```

Sources: [plugins/code-modernization/workflows/harden-scan.js:47-105](), [plugins/code-modernization/agents/security-auditor.md:7-43](), [plugins/code-modernization/commands/modernize-harden.md:47-55](), [plugins/code-modernization/commands/modernize-harden.md:66-101]()

### Rule Extraction: Natural Language Space to Code Entity Space

This diagram connects the extraction request to its two execution modes and the artifacts written by the caller. [plugins/code-modernization/commands/modernize-extract-rules.md:15-35]() [plugins/code-modernization/workflows/extract-rules.js:19-41]()

```mermaid
graph TD
    A["Extract business rules"] --> B["Workflow name: code-modernization:modernize-extract-rules-mine"]
    B --> C["args.system and optional args.modules"]
    C --> D{"modules supplied?"}
    D -->|"yes"| E["Module mode: ordered batches"]
    D -->|"no"| F["Lens mode: calculations, validations, lifecycle"]
    E --> G["Extractor agents"]
    F --> G
    G --> H["Fresh rule cards"]
    H --> I["Citation verification"]
    I --> J["P0 confirmation panel"]
    J --> K["DTO catalog"]
    K --> L["Returned structured results"]
    L --> M["Caller writes BUSINESS_RULES.md and DATA_OBJECTS.md"]
```

Sources: [plugins/code-modernization/workflows/extract-rules.js:1-17](), [plugins/code-modernization/workflows/extract-rules.js:19-41](), [plugins/code-modernization/commands/modernize-extract-rules.md:87-101]()

Sources: [plugins/code-modernization/workflows/portfolio-assess.js:16-110](), [plugins/code-modernization/workflows/harden-scan.js:1-105](), [plugins/code-modernization/workflows/extract-rules.js:1-58]()

## Data Structures and Schemas

### `SYSTEM_SCHEMA`

`portfolio-assess.js` requires `sloc`, `dominantLanguage`, `fileCount`, `metricsTool`, `complexityTotal`, and `maxFileComplexity`. Optional fields include languages, dependency-manifest and freshness signals, documentation coverage, architecture documents, and risk notes. [plugins/code-modernization/workflows/portfolio-assess.js:42-59]()

Sources: [plugins/code-modernization/workflows/portfolio-assess.js:42-59]()

### `FINDINGS_SCHEMA` and `VERDICT_SCHEMA`

`harden-scan.js` defines `FINDINGS_SCHEMA` for reported vulnerabilities, including their CWE, severity, source, exploit scenario, recommended fix, masked evidence, and optional credential metadata. `VERDICT_SCHEMA` records whether a finding is real, the reason, and an optional adjusted severity. [plugins/code-modernization/workflows/harden-scan.js:47-96]()

Sources: [plugins/code-modernization/workflows/harden-scan.js:47-96]()

### Extraction inputs and outputs

`extract-rules.js` accepts `system`, optional `modules`, `batchSize`, `modulePattern`, and `maxRounds`; its metadata describes the returned rule cards and the caller’s responsibility for writing the Markdown artifacts. [plugins/code-modernization/workflows/extract-rules.js:1-17]() The command documents the shard-file input, optional lens mode, and result-rendering flow. [plugins/code-modernization/commands/modernize-extract-rules.md:22-35]() [plugins/code-modernization/commands/modernize-extract-rules.md:87-101]()

Sources: [plugins/code-modernization/workflows/extract-rules.js:1-17](), [plugins/code-modernization/workflows/extract-rules.js:60-115](), [plugins/code-modernization/commands/modernize-extract-rules.md:22-35](), [plugins/code-modernization/commands/modernize-extract-rules.md:87-101]()

---

