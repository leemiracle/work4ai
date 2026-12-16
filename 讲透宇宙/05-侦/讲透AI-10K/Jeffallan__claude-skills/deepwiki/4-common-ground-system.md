<!-- source: DeepWiki mcp.deepwiki.com · repo Jeffallan/claude-skills · page 4 Common Ground System · fetched 2026-11-19 -->

# Common Ground System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [commands/common-ground/COMMAND.md](commands/common-ground/COMMAND.md)
- [commands/common-ground/references/assumption-classification.md](commands/common-ground/references/assumption-classification.md)
- [commands/common-ground/references/file-management.md](commands/common-ground/references/file-management.md)
- [commands/common-ground/references/reasoning-graph.md](commands/common-ground/references/reasoning-graph.md)
- [scripts/update-docs.py](scripts/update-docs.py)

</details>



## Purpose and Scope

The Common Ground System is a context engineering mechanism that surfaces, validates, and tracks Claude's assumptions about a project. It addresses the problem of Claude making incorrect decisions based on unvalidated premises by creating an explicit record of what Claude believes to be true about the codebase, technology choices, coding standards, and user preferences.

This document covers the assumption tracking system, command interface, file storage architecture, and reasoning graph generation. For information about how Common Ground integrates with individual skills, see [Skills System](#2). For workflow command integration, see [Workflow Commands](#3).

**Sources:** [commands/common-ground/COMMAND.md:1-17](), [README.md:72-73]()

---

## Core Concepts

### Assumption Classification Framework

The system classifies assumptions along two independent dimensions: **type** (how it was derived) and **tier** (confidence level). Types are immutable for audit trail purposes, while tiers can be adjusted based on validation.

#### Assumption Types

| Type | Derivation Method | Evidence Source | Mutability |
|------|------------------|-----------------|------------|
| `stated` | Direct user statements | Explicit quotes from conversation | Immutable |
| `inferred` | Logical conclusions from code/config | Code patterns, config files, project structure | Immutable |
| `assumed` | Best-practice defaults | Industry standards, common patterns | Immutable |
| `uncertain` | Gaps or ambiguities | None, conflicting, or incomplete | Immutable |

**Sources:** [commands/common-ground/references/assumption-classification.md:8-47]()

#### Confidence Tiers

| Tier | Confidence | Claude's Behavior | When to Use |
|------|-----------|-------------------|-------------|
| `ESTABLISHED` | High | Act confidently without re-asking | User-validated facts, verified through direct observation |
| `WORKING` | Medium | Use as basis for work, flag if contradicted | Inferred from patterns, informally confirmed |
| `OPEN` | Low | Ask before making decisions | Unvalidated, conflicting signals, high-impact assumptions |

**Sources:** [commands/common-ground/references/assumption-classification.md:49-86]()

#### Tier Transition Rules

```mermaid
stateDiagram-v2
    direction LR
    [*] --> OPEN: "Initial (uncertain type)"
    OPEN --> WORKING: "User confirms informally"
    WORKING --> ESTABLISHED: "User explicitly validates"
    ESTABLISHED --> WORKING: "Exception noted"
    WORKING --> OPEN: "Contradiction found"
    ESTABLISHED --> Archived: "Superseded"
    WORKING --> Archived: "Superseded"
    OPEN --> Archived: "Superseded"
```

**Sources:** [commands/common-ground/references/assumption-classification.md:89-98]()

---

## Command Interface

### Command Modes Overview

The `/common-ground` command operates in four distinct modes, determined by argument flags:

```mermaid
flowchart TD
    CMD["/common-ground $ARGUMENTS"]
    
    CMD --> PARSE["Parse arguments"]
    
    PARSE --> DEFAULT{"No flags?"}
    PARSE --> LIST{"--list?"}
    PARSE --> CHECK{"--check?"}
    PARSE --> GRAPH{"--graph?"}
    
    DEFAULT -->|"Yes"| MODE_DEFAULT["Surface & Adjust Flow"]
    LIST -->|"Yes"| MODE_LIST["Read-only Display"]
    CHECK -->|"Yes"| MODE_CHECK["Quick Validation"]
    GRAPH -->|"Yes"| MODE_GRAPH["Generate Reasoning Graph"]
    
    MODE_DEFAULT --> PHASE1["Phase 1: Surface & Select"]
    PHASE1 --> PHASE2["Phase 2: Adjust Tiers"]
    PHASE2 --> WRITE["Write ground files"]
    
    MODE_LIST --> LOAD["Load ground.index.json"]
    LOAD --> DISPLAY["Display by tier"]
    
    MODE_CHECK --> LOAD_CHECK["Load ground file"]
    LOAD_CHECK --> VALIDATE["AskUserQuestion validation"]
    
    MODE_GRAPH --> RUN_CG["Run common-ground flow"]
    RUN_CG --> ANALYZE["Analyze reasoning structure"]
    ANALYZE --> GENERATE["Generate mermaid diagram"]
```

**Sources:** [commands/common-ground/COMMAND.md:18-28]()

### Default Mode: Surface & Adjust

When invoked without flags, the command executes a two-phase interactive workflow.

#### Phase 1: Surface & Select

```mermaid
flowchart TD
    START["Identify project via git remote"]
    START --> SCAN["Scan configuration files<br/>tsconfig.json, package.json, .eslintrc"]
    SCAN --> REVIEW["Review conversation context"]
    REVIEW --> LOAD_EXISTING["Check existing ground file"]
    
    LOAD_EXISTING --> CLASSIFY["Classify assumptions by type & tier"]
    CLASSIFY --> GROUP["Group by category:<br/>Architecture, Standards, Testing, Other"]
    
    GROUP --> ASK["AskUserQuestion multiSelect:<br/>Which assumptions to track?"]
    
    ASK --> UNCERTAIN{"Uncertain items<br/>present?"}
    UNCERTAIN -->|"Yes"| CLARIFY["Ask direct clarifying questions"]
    UNCERTAIN -->|"No"| PHASE2["Proceed to Phase 2"]
    CLARIFY --> PHASE2
```

The command uses `AskUserQuestion` with multiSelect to present assumptions grouped into up to 4 categories, allowing users to choose which categories to track.

**Sources:** [commands/common-ground/COMMAND.md:60-93]()

#### Phase 2: Adjust Tiers

```mermaid
flowchart TD
    SHOW["Display selected assumptions<br/>with proposed tiers"]
    SHOW --> ASK["AskUserQuestion:<br/>Any adjustments needed?"]
    
    ASK --> OPT1["Accept all proposed tiers"]
    ASK --> OPT2["Promote to higher confidence"]
    ASK --> OPT3["Demote to lower confidence"]
    ASK --> OPT4["Add new assumptions"]
    
    OPT2 --> PROMOTE["OPEN→WORKING→ESTABLISHED"]
    OPT3 --> DEMOTE["ESTABLISHED→WORKING→OPEN"]
    OPT4 --> FORMAT["Parse format:<br/>assumption [tier] [type]"]
    
    OPT1 --> WRITE["Write ground files"]
    PROMOTE --> WRITE
    DEMOTE --> WRITE
    FORMAT --> WRITE
    
    WRITE --> MARKDOWN["~/.claude/common-ground/{project_id}/<br/>COMMON-GROUND.md"]
    WRITE --> JSON["ground.index.json"]
    WRITE --> INDEX["Update global index.md"]
```

**Sources:** [commands/common-ground/COMMAND.md:94-137]()

### List Mode (--list)

Read-only display of all tracked assumptions, grouped by tier:

```
## Common Ground: All Assumptions

**Project:** {project_name}
**Last Updated:** {timestamp}

### ESTABLISHED (5)
1. {title} - {assumption} [{type}]
...

### WORKING (8)
1. {title} - {assumption} [{type}]
...

### OPEN (2)
1. {title} - {assumption} [{type}]
...
```

**Sources:** [commands/common-ground/COMMAND.md:142-177]()

### Check Mode (--check)

Quick validation workflow that presents a summary via `AskUserQuestion`:

| Option | Action | Next Step |
|--------|--------|-----------|
| "All still valid" | Update `last_validated` timestamp | Confirm and exit |
| "Some need updates" | Ask which ones | Enter Phase 2 of default flow |
| "Need full review" | Run full surface & adjust | Execute default mode |

**Sources:** [commands/common-ground/COMMAND.md:179-210]()

### Graph Mode (--graph)

Generates a mermaid diagram visualizing Claude's reasoning structure—not just assumptions, but the decision tree that led to the current approach. See [Reasoning Graphs](#reasoning-graphs) section below.

**Sources:** [commands/common-ground/COMMAND.md:212-289]()

---

## File Storage Architecture

### Directory Structure

```
~/.claude/common-ground/
├── index.md                                    # Global registry of all projects
└── {project-id}/
    ├── COMMON-GROUND.md                       # Human-readable assumptions
    ├── ground.index.json                      # Machine-readable index
    └── archive/
        └── {timestamp}-{reason}.md            # Archived versions (future)
```

**Sources:** [commands/common-ground/references/file-management.md:8-20]()

### Project Identification Strategy

```mermaid
flowchart TD
    START["Project identification needed"]
    START --> TRY_GIT["Execute:<br/>git remote get-url origin"]
    
    TRY_GIT --> GIT_SUCCESS{"Success?"}
    
    GIT_SUCCESS -->|"Yes"| PARSE_URL["Parse URL:<br/>https://github.com/user/repo.git"]
    PARSE_URL --> NORMALIZE["Normalize:<br/>1. Remove protocol (https://, git@)<br/>2. Remove .git suffix<br/>3. Replace : with /"]
    NORMALIZE --> PROJECT_ID_GIT["project_id: github.com/user/repo"]
    
    GIT_SUCCESS -->|"No"| FALLBACK["Execute: pwd"]
    FALLBACK --> PATH_NORMALIZE["Normalize path:<br/>1. Prefix with local/<br/>2. Replace / with -<br/>3. Remove leading slash"]
    PATH_NORMALIZE --> PROJECT_ID_PATH["project_id: local/home-user-projects-my-app"]
    
    PROJECT_ID_GIT --> USE["Use as {project_id}<br/>in file operations"]
    PROJECT_ID_PATH --> USE
```

**Sources:** [commands/common-ground/COMMAND.md:43-56](), [commands/common-ground/references/file-management.md:22-57]()

### File Formats

#### COMMON-GROUND.md Structure

The human-readable markdown file organizes assumptions by tier:

```markdown
# Project Common Ground

**Project:** {project_name}
**Project ID:** {project_id}
**Created:** {created_timestamp}
**Last Updated:** {updated_timestamp}

---

## ESTABLISHED

High confidence assumptions. Treat as premises.

### {id}: {title}

- **Type:** {stated|inferred|assumed}
- **Assumption:** {description}
- **Source:** {evidence or citation}
- **Validated:** {date}
- **Context:** {when this applies}

---

## WORKING

Medium confidence. Use but flag if contradicted.

### {id}: {title}
...

---

## OPEN

Low confidence. Ask before assuming.

### {id}: {title}
...

---

## History

| Date | Action | ID | Details |
|------|--------|------|---------|
| {date} | {Created/Promoted/Demoted/Archived} | {id} | {details} |
```

Assumption IDs follow the format `A{number}` (e.g., A001, A002) and are never reused.

**Sources:** [commands/common-ground/references/file-management.md:90-167]()

#### ground.index.json Schema

The machine-readable JSON file serves as the source of truth for all ground file operations:

```json
{
  "version": "1.0",
  "project_id": "{project_id}",
  "project_name": "{human_readable_name}",
  "created": "{ISO_timestamp}",
  "last_updated": "{ISO_timestamp}",
  "next_id": 4,
  "assumptions": [
    {
      "id": "A001",
      "title": "{short_title}",
      "type": "stated|inferred|assumed|uncertain",
      "tier": "ESTABLISHED|WORKING|OPEN",
      "assumption": "{full_description}",
      "source": "{evidence}",
      "validated": "{ISO_date}",
      "context": "{when_applies}",
      "created": "{ISO_timestamp}",
      "history": [
        {
          "date": "{ISO_timestamp}",
          "action": "created|promoted|demoted",
          "from_tier": null,
          "to_tier": "WORKING",
          "reason": "{optional}"
        }
      ]
    }
  ],
  "archived": []
}
```

The `ground.index.json` file is the authoritative source—`COMMON-GROUND.md` is regenerated from it on every update.

**Sources:** [commands/common-ground/references/file-management.md:169-220]()

#### Global Index (index.md)

Located at `~/.claude/common-ground/index.md`, this file maintains a registry of all tracked projects:

```markdown
# Common Ground: Project Registry

Last Updated: {timestamp}

## Tracked Projects

| Project | ID | Assumptions | Last Check |
|---------|----|-----------:|------------|
| {name} | {project_id} | {count} | {date} |

---

*Auto-generated by /common-ground command*
```

**Sources:** [commands/common-ground/references/file-management.md:60-87]()

### File Operation Lifecycle

```mermaid
flowchart TD
    subgraph "Create New Ground File"
        C1["Check ~/.claude/common-ground/ exists"]
        C1 --> C2["Create {project_id}/ directory"]
        C2 --> C3["Write COMMON-GROUND.md from template"]
        C3 --> C4["Write ground.index.json<br/>with empty assumptions array"]
        C4 --> C5["Update global index.md"]
    end
    
    subgraph "Update Existing Ground File"
        U1["Read ground.index.json"]
        U1 --> U2["Apply changes:<br/>add/promote/demote"]
        U2 --> U3["Update last_updated timestamp"]
        U3 --> U4["Regenerate COMMON-GROUND.md<br/>from index.json"]
        U4 --> U5["Update global index.md counts"]
    end
    
    subgraph "Read Ground File"
        R1["Check {project_id}/ground.index.json exists"]
        R1 --> R2{"Exists?"}
        R2 -->|"Yes"| R3["Parse JSON and return"]
        R2 -->|"No"| R4["Return null<br/>(trigger fresh start)"]
    end
```

**Sources:** [commands/common-ground/references/file-management.md:222-245]()

---

## Reasoning Graphs

The `--graph` flag generates mermaid flowcharts that visualize Claude's decision-making structure, showing not just the final assumptions but the decision tree that led to them.

### Node Type System

```mermaid
flowchart TD
    subgraph "Node Types in Reasoning Graphs"
        ROOT["ROOT: Task/Goal<br/>Rectangle, Default color"]
        D1{"D1: Decision Point<br/>Diamond, Yellow"}
        P1["P1: Chosen Path<br/>Rectangle, Green"]
        A1["A1: Alternative<br/>Rectangle, Gray"]
        U1["U1: Uncertain<br/>Rectangle, Orange"]
        I1["I1: Implementation<br/>Rectangle, Blue"]
    end
    
    subgraph "Node ID Conventions"
        PREFIX_ROOT["ROOT + [label]"]
        PREFIX_D["D{n} + {Question?}"]
        PREFIX_P["P{n} + [Path Name]"]
        PREFIX_A["A{n} + [Alternative]"]
        PREFIX_U["U{n} + [Uncertain]"]
        PREFIX_I["I{n} + [Detail]"]
    end
```

| Node Type | Shape | ID Prefix | Mermaid Syntax | Semantic Meaning |
|-----------|-------|-----------|----------------|------------------|
| Task/Goal | Rectangle | `ROOT` | `ROOT["Task: ..."]` | Root of reasoning tree |
| Decision Point | Diamond | `D{n}` | `D1{"Question?"}` | Fork requiring choice |
| Chosen Path | Rectangle | `P{n}` | `P1["Path Name"]` | High confidence, taken branch |
| Alternative | Rectangle | `A{n}` | `A2["Alternative"]` | Considered but not taken |
| Uncertain | Rectangle | `U{n}` | `U1["Uncertain"]` | Low confidence, needs clarification |
| Implementation | Rectangle | `I{n}` | `I1["Detail"]` | Concrete decision/action |

**Sources:** [commands/common-ground/references/reasoning-graph.md:46-58](), [commands/common-ground/references/reasoning-graph.md:109-132]()

### Edge Labeling Convention

Edges include weight and source tags to indicate confidence and derivation:

```mermaid
flowchart LR
    D1{"Decision"} -->|"weight: 0.8 [stated]"| P1["Chosen"]
    D1 -->|"weight: 0.5 [inferred]"| A1["Alternative"]
    D1 -->|"[uncertain]"| U1["Uncertain"]
```

| Source Tag | Meaning | Typical Weight Range |
|-----------|---------|---------------------|
| `[stated]` | User explicitly said this | 0.8 - 1.0 |
| `[inferred]` | Derived from code/config | 0.6 - 0.8 |
| `[assumed]` | Best practice default | 0.5 - 0.7 |
| `[uncertain]` | Needs clarification | 0.2 - 0.5 |
| `[alternative]` | Considered but not taken | 0.1 - 0.3 |

**Sources:** [commands/common-ground/references/reasoning-graph.md:85-106]()

### Graph Generation Process

```mermaid
flowchart TD
    START["--graph flag invoked"]
    START --> CHECK{"Existing<br/>ground file?"}
    CHECK -->|"No"| RUN_DEFAULT["Execute default mode first"]
    RUN_DEFAULT --> ANALYZE
    CHECK -->|"Yes"| ANALYZE["Analyze reasoning structure:<br/>- Decision points<br/>- Alternatives considered<br/>- Confidence at each node"]
    
    ANALYZE --> IDENTIFY["Identify root task from context"]
    IDENTIFY --> MAP["Map major decisions:<br/>For each ESTABLISHED/WORKING assumption,<br/>trace back to decision point"]
    
    MAP --> BUILD["Build decision tree:<br/>Connect decisions hierarchically"]
    BUILD --> LEAVES["Add leaf implementations:<br/>Concrete ESTABLISHED decisions"]
    LEAVES --> MARK["Mark uncertainty:<br/>Flag OPEN assumptions"]
    
    MARK --> STYLE["Apply styling rules:<br/>- Decision points: yellow<br/>- Chosen paths: green<br/>- Alternatives: gray<br/>- Uncertain: orange<br/>- Implementations: blue"]
    
    STYLE --> EMBED["Embed in COMMON-GROUND.md<br/>as ## Reasoning Graph section"]
    EMBED --> OPTIONAL{"User wants<br/>standalone?"}
    OPTIONAL -->|"Yes"| STANDALONE["Create REASONING.mermaid<br/>in project root"]
    OPTIONAL -->|"No"| DONE["Complete"]
    STANDALONE --> DONE
```

**Sources:** [commands/common-ground/references/reasoning-graph.md:133-187]()

### Interactive Graph Navigation

Since mermaid is text-based, graph manipulation happens conversationally:

| User Input | Claude Action | Result |
|-----------|---------------|--------|
| "Expand the MVP branch" | Find `A1["MVP/Prototype"]` node, add downstream decisions | Regenerate graph with expanded subtree |
| "Why not Redis?" | Explain reasoning behind alternative path | Potentially adjust edge weights |
| "I actually want Redis sessions" | Swap styling: uncertain→green, chosen→orange | Update graph, adjust weights |
| "What's downstream of token rotation?" | Find `I3["Token rotation"]` node, add child nodes | Regenerate with expanded leaf |

After each significant interaction, the graph is regenerated showing the updated state.

**Sources:** [commands/common-ground/references/reasoning-graph.md:293-322]()

### Complete Example: Authentication System

Context: User wants to build authentication. Through conversation, production-grade was confirmed (inferred), stateless preferred (assumed), JWT chosen over sessions (working assumption).

```mermaid
flowchart TD
    ROOT["Task: Build auth system"] --> D1{"MVP or Production?"}
    D1 -->|"0.8 [inferred]"| P1["Production-grade"]
    D1 -->|"0.2 [alternative]"| A1["MVP/Prototype"]

    P1 --> D2{"Stateless required?"}
    D2 -->|"0.7 [assumed]"| P2["JWT + refresh tokens"]
    D2 -->|"0.3 [uncertain]"| U1["Redis sessions"]

    P2 --> I1["Access token: 15min"]
    P2 --> I2["Refresh token: 7 days"]
    P2 --> I3["Token rotation on refresh"]

    U1 --> I4["Session in Redis"]
    U1 --> I5["Cookie-based ID"]
    U1 --> D3{"Scaling concern?"}
    D3 -->|"[uncertain]"| U2["Redis cluster needed"]
    D3 -->|"[alternative]"| A2["Single instance OK"]
```

The graph is embedded in `COMMON-GROUND.md` with a legend explaining the color coding.

**Sources:** [commands/common-ground/references/reasoning-graph.md:186-232]()

---

## Integration with Skills and Workflows

### Skills Integration

Skills reference the Common Ground system in their constraints:

```mermaid
flowchart LR
    SKILL["SKILL.md constraints"]
    SKILL --> CHECK["Check ground file:<br/>~/.claude/common-ground/<br/>{project_id}/ground.index.json"]
    
    CHECK --> ESTABLISHED["ESTABLISHED tier:<br/>Use without asking"]
    CHECK --> WORKING["WORKING tier:<br/>Use but flag if contradicted"]
    CHECK --> OPEN["OPEN tier:<br/>Ask before assuming"]
    
    ESTABLISHED --> ACT["Act confidently on assumption"]
    WORKING --> FLAG["Use assumption,<br/>surface if conflict detected"]
    OPEN --> ASK["Request user clarification<br/>before proceeding"]
```

Skills can query the ground file to understand:
- Technology stack choices (inferred from `package.json`, confirmed in ground)
- Coding standards (ESLint config + user preferences)
- Testing requirements (coverage targets, test types)
- User communication preferences (verbose vs. concise)

**Sources:** [commands/common-ground/COMMAND.md:11-15]()

### Workflow Commands Integration

The 9 workflow commands interact with Common Ground at key decision points:

| Workflow Phase | Common Ground Usage | Example |
|---------------|-------------------|---------|
| Discovery (`create-epic-discovery`) | Surface architecture assumptions before research | "SSR required?" surfaces as OPEN assumption |
| Planning (`create-epic-plan`) | Validate tech stack before implementation plan | Check ESTABLISHED assumptions about framework choice |
| Execution (`execute-ticket`) | Reference coding standards during implementation | Use WORKING assumptions about style preferences |
| Retrospectives (`complete-epic`) | Update assumptions based on learnings | Promote validated patterns to ESTABLISHED |

**Sources:** [README.md:75-81]()

---

## Usage Patterns

### Initial Project Setup

```mermaid
flowchart TD
    NEW["New project or conversation"]
    NEW --> INVOKE["/common-ground"]
    INVOKE --> SCAN["Claude scans:<br/>- package.json, tsconfig.json<br/>- .eslintrc, .prettierrc<br/>- Recent conversation"]
    
    SCAN --> SURFACE["Surfaces assumptions:<br/>- Tech stack (inferred)<br/>- Coding standards (inferred)<br/>- Testing approach (assumed)<br/>- User preferences (uncertain)"]
    
    SURFACE --> USER_SELECT["User selects which to track<br/>via AskUserQuestion multiSelect"]
    USER_SELECT --> CLARIFY["Claude asks clarifying questions<br/>for uncertain items"]
    
    CLARIFY --> TIER_ADJUST["User adjusts confidence tiers"]
    TIER_ADJUST --> WRITE["Write ground files:<br/>~/.claude/common-ground/{project}/"]
    
    WRITE --> READY["Project context established"]
```

### Ongoing Validation

```mermaid
flowchart TD
    WORK["Working on project"]
    WORK --> CONFLICT{"Contradicting<br/>evidence found?"}
    
    CONFLICT -->|"Yes"| FLAG["Flag contradiction:<br/>'Ground file says X,<br/>but code shows Y'"]
    FLAG --> USER_RESOLVE["User resolves conflict"]
    USER_RESOLVE --> UPDATE["/common-ground --check"]
    
    CONFLICT -->|"No"| PERIODIC{{"Time to<br/>validate?"}}
    PERIODIC -->|"Yes"| CHECK["/common-ground --check"]
    CHECK --> CONFIRM["User confirms:<br/>All still valid"]
    CONFIRM --> TIMESTAMP["Update last_validated<br/>in ground.index.json"]
    
    PERIODIC -->|"No"| CONTINUE["Continue working"]
    UPDATE --> CONTINUE
    TIMESTAMP --> CONTINUE
```

### Graph-Assisted Decision Making

```mermaid
flowchart TD
    DECISION["Complex architectural decision"]
    DECISION --> GRAPH["/common-ground --graph"]
    
    GRAPH --> VISUALIZE["Claude generates reasoning graph:<br/>- Current approach<br/>- Alternatives considered<br/>- Decision rationale"]
    
    VISUALIZE --> USER_REVIEW["User reviews graph"]
    USER_REVIEW --> EXPLORE{"Explore<br/>alternatives?"}
    
    EXPLORE -->|"Yes"| EXPAND["'Expand the Redis branch'"]
    EXPAND --> REGEN["Claude regenerates graph<br/>with expanded subtree"]
    REGEN --> USER_REVIEW
    
    EXPLORE -->|"No"| DECIDE{"Change<br/>decision?"}
    
    DECIDE -->|"Yes"| SWITCH["'I actually want Redis'"]
    SWITCH --> UPDATE_GRAPH["Update graph:<br/>- Swap styling<br/>- Adjust weights<br/>- Expand chosen path"]
    UPDATE_GRAPH --> UPDATE_GROUND["Update ground file:<br/>- Demote JWT to alternative<br/>- Promote Redis to chosen<br/>- Update assumptions"]
    
    DECIDE -->|"No"| CONFIRM["Confirm current approach"]
    CONFIRM --> DOCUMENT["Graph embedded in<br/>COMMON-GROUND.md<br/>for future reference"]
    UPDATE_GROUND --> DOCUMENT
```

**Sources:** [commands/common-ground/COMMAND.md:212-289](), [commands/common-ground/references/reasoning-graph.md:293-350]()

---

