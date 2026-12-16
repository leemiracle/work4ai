<!-- source: DeepWiki mcp.deepwiki.com · repo EncidXVII/claude-reverse-engineering-skill · page 2 Skill Architecture and Workflow · fetched 2026-11-16 -->

# Skill Architecture and Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/reverse-engineering/SKILL.md](skills/reverse-engineering/SKILL.md)
- [skills/reverse-engineering/references/workflow.md](skills/reverse-engineering/references/workflow.md)

</details>



## Purpose and Scope

The `reverse-engineering` Agent Skill packages automated analysis scripts, environment checkers, and domain-specific reference playbooks into a cohesive execution model driven by `SKILL.md`. Its architecture allows AI coding agents to process raw binaries, application bundles, or firmware images through a structured triage-first pipeline without relying on external cloud APIs or hardcoded paths. 

For details on frontmatter configurations and playbook mappings, see [SKILL.md Routing Table](#2.1). For reporting guidelines, see [Reporting and Findings Template](#2.2).

Sources: `skills/reverse-engineering/SKILL.md:1-40`

---

## Task Routing and Execution Lifecycle

When a user submits a reverse engineering request, `SKILL.md` orchestrates a multi-step workflow designed to transition from unverified inputs to structured technical insights. The execution model prioritizes local safety, automated environment discovery, and deterministic artifact processing.

The lifecycle begins with toolbox verification using `scripts/check_tools.py` to index available system utilities and optional dependencies such as Ghidra or jadx [skills/reverse-engineering/SKILL.md:67-74](). Following environment discovery, artifacts undergo automated format detection and platform metadata extraction via `scripts/triage.py` and `scripts/app_inspect.py` [skills/reverse-engineering/SKILL.md:76-89](). Agents then establish an isolated workspace before routing the task to specialized CLI tools, Model Context Protocol (MCP) servers, or reference playbooks [skills/reverse-engineering/SKILL.md:91-104]().

```mermaid
graph TD
    UserQuery["User Natural Language Request"] --> SkillRouter["SKILL.md Main Entry"]
    SkillRouter --> CheckTools["python3 -I scripts/check_tools.py"]
    SkillRouter --> TriageArtifact["python3 -I scripts/triage.py"]
    SkillRouter --> AppInspect["python3 -I scripts/app_inspect.py"]
    
    CheckTools --> ToolboxState["Toolbox Environment Registry"]
    TriageArtifact --> FileFacts["Artifact Magic Bytes & Metadata"]
    AppInspect --> PlatformMeta["App Manifests & Entitlements"]
    
    ToolboxState --> ToolRouting["Tool Routing Dispatch"]
    FileFacts --> ToolRouting
    PlatformMeta --> ToolRouting
    
    ToolRouting --> MCPCheck{"MCP Server Connected?"}
    MCPCheck -- Yes --> MCPAction["Drive RE via MCP Tools"]
    MCPCheck -- No --> CLIAction["Shell CLI / Ghidra Headless Export"]
    
    CLIAction --> DecompileExport["DecompileExport.java / extract_endpoints.py"]
    MCPAction --> PlaybookDispatch["Reference Playbooks Dispatch"]
    DecompileExport --> PlaybookDispatch
```
*Figure 1: Natural Language Space to Code Entity Space routing tasks from user prompts to automated script execution.*

Sources: `skills/reverse-engineering/SKILL.md:67-124`, `skills/reverse-engineering/references/workflow.md:1-24`

---

## Workspace Isolation and Tool Dispatch

Safety and reproducibility are enforced by restricting execution boundaries. Agents are instructed to place targets in fresh, empty directories (`mktemp`) and treat unverified binaries as live execution threats [skills/reverse-engineering/SKILL.md:91-95](). 

When processing native targets without a graphical interface, the skill leverages Ghidra headless analysis paired with custom export scripts (`scripts/ghidra/DecompileExport.java`) to batch-export decompiled C code into text slices [skills/reverse-engineering/SKILL.md:105-117](). For extracted directory structures or mobile application trees, endpoint and configuration surfaces are mapped using `scripts/extract_endpoints.py` [skills/reverse-engineering/SKILL.md:127-130]().

```mermaid
graph TD
    Isolation["Workspace Isolation mktemp -d"] --> StaticAnalysis["Static Analysis Pass"]
    StaticAnalysis --> GhidraHeadless["analyzeHeadless DecompileExport.java"]
    StaticAnalysis --> EndpointExtraction["extract_endpoints.py"]
    
    GhidraHeadless --> DecompOutput["$P/decomp.txt"]
    EndpointExtraction --> EndpointOutput["Network & API Surface Map"]
    
    DecompOutput --> Findings["Evidence Collection"]
    EndpointOutput --> Findings
    
    Findings --> ReportTemplate["assets/findings-template.md"]
```
*Figure 2: Task lifecycle tracing inputs through workspace isolation, static extraction scripts, and evidence reporting.*

Sources: `skills/reverse-engineering/SKILL.md:91-132`, `skills/reverse-engineering/references/workflow.md:49-66`

---

## Child Pages Overview

- **[SKILL.md Routing Table](#2.1)**: Covers frontmatter specifications, description constraints, target-type to playbook routing rules, and progressive disclosure mechanisms.
- **[Reporting and Findings Template](#2.2)**: Details the `findings-template.md` asset structure, mandatory evidence citation requirements (addresses, offsets, verification methods), and report formatting rules.

Sources: `skills/reverse-engineering/SKILL.md:1-25`

---

