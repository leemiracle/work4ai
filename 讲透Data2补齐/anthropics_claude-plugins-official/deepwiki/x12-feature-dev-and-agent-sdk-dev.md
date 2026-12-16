<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · extra page feature-dev and agent-sdk-dev · fetched 2026-11-22 -->

# feature-dev and agent-sdk-dev

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/agent-sdk-dev/.claude-plugin/plugin.json](plugins/agent-sdk-dev/.claude-plugin/plugin.json)
- [plugins/agent-sdk-dev/README.md](plugins/agent-sdk-dev/README.md)
- [plugins/commit-commands/.claude-plugin/plugin.json](plugins/commit-commands/.claude-plugin/plugin.json)
- [plugins/commit-commands/README.md](plugins/commit-commands/README.md)
- [plugins/explanatory-output-style/.claude-plugin/plugin.json](plugins/explanatory-output-style/.claude-plugin/plugin.json)
- [plugins/feature-dev/.claude-plugin/plugin.json](plugins/feature-dev/.claude-plugin/plugin.json)
- [plugins/feature-dev/README.md](plugins/feature-dev/README.md)
- [plugins/frontend-design/.claude-plugin/plugin.json](plugins/frontend-design/.claude-plugin/plugin.json)
- [plugins/hookify/.claude-plugin/plugin.json](plugins/hookify/.claude-plugin/plugin.json)
- [plugins/learning-output-style/.claude-plugin/plugin.json](plugins/learning-output-style/.claude-plugin/plugin.json)
- [plugins/pr-review-toolkit/.claude-plugin/plugin.json](plugins/pr-review-toolkit/.claude-plugin/plugin.json)

</details>



## Purpose and scope

This page documents two internal development plugins: `feature-dev`, which guides feature work through a phased workflow, and `agent-sdk-dev`, which scaffolds and verifies Claude Agent SDK applications in Python or TypeScript. The available documentation describes the feature workflow’s first six phases and identifies the workflow as seven phases; it does not provide details for the seventh phase. [plugins/feature-dev/README.md:7-7]() [plugins/feature-dev/README.md:35-37]() [plugins/agent-sdk-dev/README.md:1-7]()

Sources: `plugins/feature-dev/README.md`, `plugins/agent-sdk-dev/README.md`

## feature-dev Plugin

The `feature-dev` manifest names the plugin `feature-dev` and describes it as a comprehensive feature-development workflow with specialized agents for codebase exploration, architecture design, and quality review. [plugins/feature-dev/.claude-plugin/plugin.json:1-9]() The README says the `/feature-dev` command launches an interactive seven-phase workflow intended to establish codebase context, clarify requirements, design before implementation, and review quality after building. [plugins/feature-dev/README.md:7-21]()

Sources: `plugins/feature-dev/.claude-plugin/plugin.json`, `plugins/feature-dev/README.md`

### Phased Feature Workflow

The documented phases progress from understanding the request to reviewing the implementation. Phases 2, 4, and 6 explicitly launch specialized agents in parallel; phases 3 and 5 include user checkpoints before design proceeds and before implementation begins. [plugins/feature-dev/README.md:35-45]() [plugins/feature-dev/README.md:56-65]() [plugins/feature-dev/README.md:85-112]() [plugins/feature-dev/README.md:113-125]() [plugins/feature-dev/README.md:158-174]() [plugins/feature-dev/README.md:176-191]()

| Phase | Name | Activities and handoffs |
|---|---|---|
| 1 | Discovery | Clarifies the problem, constraints, and requirements, then summarizes understanding for confirmation. [plugins/feature-dev/README.md:37-45]() |
| 2 | Codebase Exploration | Launches 2–3 `code-explorer` agents to investigate similar features, architecture, or related implementations; reads the identified files and presents findings. [plugins/feature-dev/README.md:56-70]() |
| 3 | Clarifying Questions | Uses the request and exploration findings to identify ambiguities such as edge cases, error handling, integration points, compatibility, and performance; waits for answers before continuing. [plugins/feature-dev/README.md:85-112]() |
| 4 | Architecture Design | Launches 2–3 `code-architect` agents to develop minimal-change, clean-architecture, and pragmatic approaches; compares trade-offs, recommends an approach, and asks the user to choose. [plugins/feature-dev/README.md:113-125]() |
| 5 | Implementation | Waits for explicit approval, reads relevant files, implements the selected architecture according to discovered conventions, and tracks progress with todos. [plugins/feature-dev/README.md:158-174]() |
| 6 | Quality Review | Launches three `code-reviewer` agents focused on simplicity/DRY/elegance, bugs/correctness, and conventions/abstractions; consolidates findings and asks whether to fix, defer, or accept issues. [plugins/feature-dev/README.md:176-191]() |
| 7 | Not detailed in available excerpt | The README identifies a seven-phase workflow, but the supplied excerpt does not include the seventh phase’s name or behavior. [plugins/feature-dev/README.md:35-37]() |

Sources: `plugins/feature-dev/README.md`

### Data Flow: Feature Development Lifecycle

The workflow maps a user’s feature request into discovery, repository investigation, clarified requirements, a selected architecture, implementation, and review findings. The README describes agent launches in exploration, architecture design, and quality review, and user approval gates before implementation. [plugins/feature-dev/README.md:19-33]() [plugins/feature-dev/README.md:56-70]() [plugins/feature-dev/README.md:113-125]() [plugins/feature-dev/README.md:158-191]()

**Diagram: `/feature-dev` Workflow and Codebase Handoffs**

```mermaid
flowchart TD
    Request["User request: /feature-dev"] --> Discovery["Phase 1: Discovery"]
    Discovery --> Explore["Phase 2: Codebase Exploration"]
    Explore --> ExplorerAgents["2-3 code-explorer agents"]
    ExplorerAgents --> Findings["Findings and key files"]
    Findings --> Questions["Phase 3: Clarifying Questions"]
    Questions --> Architecture["Phase 4: Architecture Design"]
    Architecture --> ArchitectAgents["2-3 code-architect agents"]
    ArchitectAgents --> Options["Approaches and trade-offs"]
    Options --> Choice["User chooses approach"]
    Choice --> Approval["Phase 5: explicit implementation approval"]
    Approval --> Implement["Implementation using discovered patterns"]
    Implement --> Review["Phase 6: Quality Review"]
    Review --> ReviewerAgents["3 code-reviewer agents"]
    ReviewerAgents --> FindingsReview["Consolidated review findings"]
    FindingsReview --> Decision["User chooses: fix, defer, or proceed"]
```

Sources: `plugins/feature-dev/README.md`

### Phase Handoffs and Review Criteria

Exploration returns analyses and key files for Claude to read; architecture design returns competing approaches and trade-offs for user selection. Implementation is gated on explicit approval. Review findings are consolidated and prioritized, after which the user selects whether issues should be fixed immediately, deferred, or accepted. [plugins/feature-dev/README.md:60-65]() [plugins/feature-dev/README.md:117-125]() [plugins/feature-dev/README.md:162-174]() [plugins/feature-dev/README.md:180-191]()

The review agents have distinct scopes: simplicity and maintainability; functional correctness and logic errors; and project conventions and abstractions. The README’s sample findings include missing error handling, potential memory leaks, simplification opportunities, and configuration-validation extraction. [plugins/feature-dev/README.md:180-185]() [plugins/feature-dev/README.md:193-205]()

Sources: `plugins/feature-dev/README.md`

## agent-sdk-dev Plugin

The `agent-sdk-dev` manifest names the plugin `agent-sdk-dev` and describes it as a Claude Agent SDK development plugin. [plugins/agent-sdk-dev/.claude-plugin/plugin.json:1-9]() Its README describes support for creating and verifying SDK applications in Python and TypeScript, from initial project scaffolding through checks against SDK practices. [plugins/agent-sdk-dev/README.md:1-7]()

Sources: `plugins/agent-sdk-dev/.claude-plugin/plugin.json`, `plugins/agent-sdk-dev/README.md`

### Core Capabilities

The `/new-sdk-app` command interactively gathers project choices, checks for and installs the latest SDK version, creates project files and configuration, sets up `.env.example` and `.gitignore`, and provides an example tailored to the use case. It then runs TypeScript type checking or Python syntax validation and invokes the language-appropriate verifier agent. [plugins/agent-sdk-dev/README.md:11-22]()

| Capability | Behavior |
|---|---|
| Interactive project setup | Asks for language, project name, agent type, starting point, and tooling preference. [plugins/agent-sdk-dev/README.md:34-39]() |
| SDK and project scaffolding | Checks for and installs the latest SDK version and creates project files, configuration, environment-file examples, and a use-case-specific working example. [plugins/agent-sdk-dev/README.md:15-22]() |
| Initial validation | Runs TypeScript type checking or Python syntax validation, then automatically invokes the appropriate verifier. [plugins/agent-sdk-dev/README.md:19-22]() |
| Python verification | `agent-sdk-verifier-py` checks SDK installation/version, Python environment setup, SDK usage, agent configuration, environment and security, error handling/functionality, and documentation. [plugins/agent-sdk-dev/README.md:50-61]() |
| TypeScript verification | `agent-sdk-verifier-ts` checks SDK installation/version, TypeScript configuration, SDK usage, type safety/imports, agent configuration, environment and security, error handling/functionality, and documentation. [plugins/agent-sdk-dev/README.md:83-95]() |

Sources: `plugins/agent-sdk-dev/README.md`

### System Integration

The command accepts an optional project name and interactively gathers the remaining choices. After project creation, it runs the verifier matching the chosen language. The README also describes running the verifier again after modifications or before deployment, either by asking Claude to verify the application or by invoking the language-specific verifier automatically during scaffolding. [plugins/agent-sdk-dev/README.md:24-39]() [plugins/agent-sdk-dev/README.md:63-73]() [plugins/agent-sdk-dev/README.md:97-107]()

**Diagram: `/new-sdk-app` to Language-Specific Verification**

```mermaid
flowchart LR
    Request["/new-sdk-app project-name"] --> Questions["Language, name, agent type, starting point, tooling"]
    Questions --> Scaffold["Create project files and configuration"]
    Scaffold --> EnvFiles[".env.example and .gitignore"]
    Scaffold --> SDK["Latest SDK version"]
    Scaffold --> LanguageCheck["TypeScript type check or Python syntax validation"]
    LanguageCheck --> Language{"Selected language"}
    Language -->|"Python"| PyVerifier["agent-sdk-verifier-py"]
    Language -->|"TypeScript"| TsVerifier["agent-sdk-verifier-ts"]
    PyVerifier --> Report["PASS, PASS WITH WARNINGS, or FAIL"]
    TsVerifier --> Report
    Report --> Recommendations["Issues, passed checks, and recommendations"]
```

Sources: `plugins/agent-sdk-dev/README.md`

### Verification Output and Use

Both verifier agents report an overall `PASS`, `PASS WITH WARNINGS`, or `FAIL` status, along with critical issues, warnings, passed checks, and recommendations that reference SDK documentation. [plugins/agent-sdk-dev/README.md:75-81]() [plugins/agent-sdk-dev/README.md:109-115]() The README describes automatic verification after `/new-sdk-app` and recommends using the verifiers after project changes and before deployment. [plugins/agent-sdk-dev/README.md:63-73]() [plugins/agent-sdk-dev/README.md:97-107]()

Sources: `plugins/agent-sdk-dev/README.md`

## Natural-Language Requests and Code Entities

The plugins expose workflow names and agent names that connect user intent to documented tasks. For `feature-dev`, `/feature-dev` starts the feature workflow, and the `code-explorer`, `code-architect`, and `code-reviewer` agents perform the explicitly documented investigation, design, and review work. [plugins/feature-dev/README.md:19-21]() [plugins/feature-dev/README.md:56-70]() [plugins/feature-dev/README.md:113-125]() [plugins/feature-dev/README.md:176-185]()

**Diagram: User Intent to `feature-dev` Entities**

```mermaid
flowchart LR
    NaturalLanguage["Request to build a feature"] --> Command["/feature-dev"]
    Command --> Discovery["Discovery"]
    Discovery --> Explorer["code-explorer"]
    Explorer --> KeyFiles["Relevant codebase files"]
    KeyFiles --> Architect["code-architect"]
    Architect --> SelectedDesign["User-selected approach"]
    SelectedDesign --> Implementation["Approved implementation"]
    Implementation --> Reviewer["code-reviewer"]
    Reviewer --> ReviewDecision["Fix, defer, or proceed"]
```

Sources: `plugins/feature-dev/README.md`

For SDK application development, `/new-sdk-app` maps a natural-language project goal to scaffolding and language-specific validation; subsequent verification maps to `agent-sdk-verifier-py` or `agent-sdk-verifier-ts`. [plugins/agent-sdk-dev/README.md:11-22]() [plugins/agent-sdk-dev/README.md:34-39]() [plugins/agent-sdk-dev/README.md:50-61]() [plugins/agent-sdk-dev/README.md:83-95]()

**Diagram: SDK App Request to Verifier Entities**

```mermaid
flowchart LR
    NaturalLanguage["Request for a Claude Agent SDK app"] --> Command["/new-sdk-app"]
    Command --> LanguageChoice["Python or TypeScript"]
    Command --> ProjectChoices["Project name, agent type, starting point, tooling"]
    LanguageChoice --> Scaffolding["Generated project and configuration"]
    ProjectChoices --> Scaffolding
    Scaffolding --> PythonPath["Python syntax validation"]
    Scaffolding --> TypeScriptPath["TypeScript type checking"]
    PythonPath --> PythonVerifier["agent-sdk-verifier-py"]
    TypeScriptPath --> TypeScriptVerifier["agent-sdk-verifier-ts"]
    PythonVerifier --> VerificationReport["Status and recommendations"]
    TypeScriptVerifier --> VerificationReport
```

Sources: `plugins/agent-sdk-dev/README.md`

---

