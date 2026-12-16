<!-- source: DeepWiki mcp.deepwiki.com · repo nicobailon/visual-explainer · page 4 Slash Commands · fetched 2026-11-19 -->

# Slash Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prompts/diff-review.md](prompts/diff-review.md)
- [prompts/fact-check.md](prompts/fact-check.md)
- [prompts/generate-web-diagram.md](prompts/generate-web-diagram.md)
- [prompts/plan-review.md](prompts/plan-review.md)
- [prompts/project-recap.md](prompts/project-recap.md)

</details>



This page provides an overview of the five prompt templates that serve as specialized entrypoints to the visual-explainer skill. Each slash command is a pre-configured workflow designed for a specific use case, from general-purpose diagram generation to sophisticated verification and review tasks.

For detailed documentation of each individual command including options, output structure, and examples, see the child pages: [/generate-web-diagram](#4.1), [/diff-review](#4.2), [/plan-review](#4.3), [/project-recap](#4.4), and [/fact-check](#4.5).

For information about the core workflow that all commands execute, see [The Four-Phase Workflow](#2.1).

## What Are Slash Commands

Slash commands are markdown files stored in the agent's prompt directory that provide pre-configured invocation patterns for the visual-explainer skill. When a user types `/command-name` in their agent conversation, the agent loads the corresponding `.md` file from `~/.pi/agent/prompts/` (Pi) or `~/.claude/prompts/` (Claude Code) and executes the instructions within.

Each command file in [prompts/]() defines:
- A description for agent command completion
- Instructions for loading the visual-explainer skill
- Specific data gathering steps
- Verification requirements
- Output structure specifications
- Arguments via `$1`, `$2`, or `$@` placeholders

The commands act as **specialized wrappers** around the core [SKILL.md]() workflow, configuring it for different contexts (git diffs, plan reviews, project recaps, verification) while maintaining consistent aesthetic and quality standards.

Sources: [README.md:44-64](), [prompts/generate-web-diagram.md:1-11](), [prompts/diff-review.md:1-4]()

## Command Inventory

The visual-explainer skill provides five prompt templates, each optimized for a distinct use case:

| Command | File | Primary Use Case | Data Source | Output Type |
|---------|------|------------------|-------------|-------------|
| `/generate-web-diagram` | [prompts/generate-web-diagram.md]() | General-purpose visualization | User-provided topic | Single diagram (any template) |
| `/diff-review` | [prompts/diff-review.md]() | Git change analysis | Git commands, code files | 10-section HTML review |
| `/plan-review` | [prompts/plan-review.md]() | Implementation plan validation | Plan file + codebase | 9-section HTML review |
| `/project-recap` | [prompts/project-recap.md]() | Context switching aid | Git history + project files | 8-section HTML recap |
| `/fact-check` | [prompts/fact-check.md]() | Document verification | Existing document + code | Corrected document + summary |

The commands form a **spectrum of complexity**: `/generate-web-diagram` requires no data gathering, while `/fact-check` performs exhaustive verification and surgical corrections across multiple source files.

Sources: [README.md:56-64](), [prompts/generate-web-diagram.md:1-11](), [prompts/diff-review.md:1-69](), [prompts/plan-review.md:1-87](), [prompts/project-recap.md:1-62](), [prompts/fact-check.md:1-64]()

## Command Architecture

```mermaid
graph TB
    subgraph "User Invocation"
        USER["User types:<br/>/diff-review main<br/>/plan-review docs/spec.md<br/>/project-recap 2w"]
    end
    
    subgraph "Prompt Template Layer"
        DIFFMD["prompts/diff-review.md<br/>Lines 8-15: scope detection<br/>Lines 16-26: data gathering<br/>Lines 27-32: verification"]
        PLANMD["prompts/plan-review.md<br/>Lines 8-11: input parsing<br/>Lines 12-32: data gathering<br/>Lines 33-38: verification"]
        RECAPMD["prompts/project-recap.md<br/>Lines 8-12: time window<br/>Lines 14-24: data gathering<br/>Lines 25-30: verification"]
        GENMD["prompts/generate-web-diagram.md<br/>Lines 4-6: workflow loading<br/>No data gathering phase"]
        FACTMD["prompts/fact-check.md<br/>Lines 8-11: target detection<br/>Lines 17-23: claim extraction<br/>Lines 26-36: verification"]
    end
    
    subgraph "Core Skill System"
        SKILL["SKILL.md<br/>4-phase pipeline"]
        REFS["references/<br/>css-patterns.md<br/>libraries.md<br/>responsive-nav.md"]
    end
    
    subgraph "Data Gathering Strategies"
        GITSTRAT["Git strategy:<br/>git diff --stat<br/>git log --oneline<br/>git show ref:file"]
        FILESTRAT["File reading:<br/>Read plan doc<br/>Read source files<br/>Cross-reference"]
        NOSTRAT["No gathering:<br/>Generate from topic"]
    end
    
    subgraph "Verification Layer"
        VERIFY["Verification checkpoint:<br/>Extract all claims<br/>Re-run git commands<br/>Re-read files<br/>Classify: Confirmed/Corrected/Unverifiable"]
        FACTSHEET["Fact sheet:<br/>Source of truth for HTML generation"]
    end
    
    subgraph "Output Generation"
        TEMPLATE["Template selection:<br/>architecture.html<br/>mermaid-flowchart.html<br/>data-table.html"]
        HTML["~/.agent/diagrams/<br/>filename.html"]
    end
    
    USER --> DIFFMD
    USER --> PLANMD
    USER --> RECAPMD
    USER --> GENMD
    USER --> FACTMD
    
    DIFFMD --> SKILL
    PLANMD --> SKILL
    RECAPMD --> SKILL
    GENMD --> SKILL
    FACTMD --> SKILL
    
    DIFFMD --> GITSTRAT
    PLANMD --> FILESTRAT
    RECAPMD --> GITSTRAT
    GENMD --> NOSTRAT
    FACTMD --> FILESTRAT
    
    GITSTRAT --> VERIFY
    FILESTRAT --> VERIFY
    NOSTRAT -.skip.-> TEMPLATE
    
    VERIFY --> FACTSHEET
    FACTSHEET --> TEMPLATE
    
    SKILL --> REFS
    REFS --> TEMPLATE
    TEMPLATE --> HTML
```

**Prompt Template to Workflow Integration**

The diagram shows how slash commands bridge user intent to the core skill system. Each command in `prompts/*.md` contains three types of instructions:

1. **Skill loading**: All commands call `Load the visual-explainer skill` ([generate-web-diagram.md:4](), [diff-review.md:4](), [plan-review.md:4](), [project-recap.md:4](), [fact-check.md:4]())
2. **Data gathering**: Commands that analyze existing code define git commands or file reading operations before HTML generation
3. **Verification**: Commands that make factual claims require a checkpoint that produces a fact sheet before rendering

Only `/generate-web-diagram` bypasses data gathering and verification—it generates directly from the user's topic description.

Sources: [prompts/generate-web-diagram.md:1-11](), [prompts/diff-review.md:1-69](), [prompts/plan-review.md:1-87](), [prompts/project-recap.md:1-62](), [prompts/fact-check.md:1-64]()

## Command Categories by Complexity

The five commands fall into three complexity tiers:

### Tier 1: Direct Generation

**`/generate-web-diagram`** ([prompts/generate-web-diagram.md]())
- No data gathering phase
- No verification checkpoint
- Generates from user-provided topic: `$@` placeholder captures all arguments
- Aesthetic selection drives entire process
- Single-template output (any of the three templates)

**Usage pattern**: `/generate-web-diagram authentication flow for microservices`

Sources: [prompts/generate-web-diagram.md:1-11](), [README.md:60]()

### Tier 2: Analysis Commands

These commands gather data from git or files, perform verification, and produce multi-section structured outputs.

**`/diff-review`** ([prompts/diff-review.md]())
- **Scope detection** [diff-review.md:8-15](): Parses `$1` as branch name, commit hash, `HEAD`, PR number, or range
- **Data gathering** [diff-review.md:16-26](): Runs `git diff --stat`, `git diff --name-status`, line count comparisons, feature inventories
- **Verification checkpoint** [diff-review.md:27-32](): Produces fact sheet of all quantitative and behavioral claims
- **Output structure** [diff-review.md:34-59](): 10 sections including executive summary, KPI dashboard, architecture diagrams, code review, decision log

**`/plan-review`** ([prompts/plan-review.md]())
- **Input parsing** [plan-review.md:8-11](): `$1` is plan file path, `$2` is optional codebase directory
- **Data gathering** [plan-review.md:12-32](): Reads plan file, reads referenced files, maps blast radius (imports, tests, configs)
- **Verification checkpoint** [plan-review.md:33-38](): Cross-references plan claims against actual code
- **Output structure** [plan-review.md:40-77](): 9 sections including current vs. planned architecture, change-by-change breakdown, risk assessment

**`/project-recap`** ([prompts/project-recap.md]())
- **Time window parsing** [project-recap.md:8-12](): Converts `$1` like `2w`, `30d`, `3m` to `--since` format (default: `2w`)
- **Data gathering** [project-recap.md:14-24](): Runs `git log --oneline --since`, `git status`, scans TODO comments, reads progress docs
- **Verification checkpoint** [project-recap.md:25-30](): Verifies all quantitative and architectural claims
- **Output structure** [project-recap.md:34-56](): 8 sections emphasizing decision log and cognitive debt hotspots

Sources: [prompts/diff-review.md:8-59](), [prompts/plan-review.md:8-77](), [prompts/project-recap.md:8-56]()

### Tier 3: Meta-Analysis

**`/fact-check`** ([prompts/fact-check.md]())
- **Target detection** [fact-check.md:8-11](): `$1` is file path or defaults to most recent `.html` in `~/.agent/diagrams/`
- **Claim extraction** [fact-check.md:17-24](): Parses document for quantitative, naming, behavioral, structural, and temporal claims
- **Verification** [fact-check.md:26-36](): Re-runs git commands, re-reads files, classifies as Confirmed/Corrected/Unverifiable
- **Surgical corrections** [fact-check.md:38-44](): Edits original file to fix errors while preserving structure
- **Verification summary** [fact-check.md:45-54](): Adds banner/section with counts of checked, confirmed, corrected claims

Unlike other commands, `/fact-check` **modifies an existing document** rather than creating new output.

Sources: [prompts/fact-check.md:1-64](), [README.md:64]()

## Argument Handling Patterns

```mermaid
graph LR
    subgraph "generate-web-diagram.md"
        GENARGS["$@<br/>All arguments<br/>forwarded to skill"]
    end
    
    subgraph "diff-review.md"
        DIFFARGS["$1<br/>Optional git ref"]
        DIFFSW{{"Scope detection switch"}}
        DIFFBRANCH["Branch name<br/>→ working tree vs branch"]
        DIFFCOMMIT["Commit hash<br/>→ git show hash"]
        DIFFHEAD["HEAD<br/>→ uncommitted only"]
        DIFFPR["#42<br/>→ gh pr diff 42"]
        DIFFRANGE["abc..def<br/>→ range diff"]
        DIFFDEFAULT["No arg<br/>→ default to main"]
    end
    
    subgraph "plan-review.md"
        PLANARGS["$1: plan file path<br/>$2: codebase dir (optional)"]
        PLANREAD["Read plan file<br/>Read codebase files<br/>Cross-reference"]
    end
    
    subgraph "project-recap.md"
        RECAPARGS["$1<br/>Time window"]
        RECAPSW{{"Time pattern match"}}
        RECAPTIME["2w, 30d, 3m<br/>→ parse to --since"]
        RECAPTEXT["Other text<br/>→ treat as context"]
        RECAPDEFAULT["No arg<br/>→ default 2w"]
    end
    
    subgraph "fact-check.md"
        FACTARGS["$1<br/>File path (optional)"]
        FACTSW{{"Target detection"}}
        FACTPATH["Explicit path<br/>→ verify that file"]
        FACTDEFAULT["No arg<br/>→ ls -t ~/.agent/diagrams/*.html | head -1"]
    end
    
    DIFFARGS --> DIFFSW
    DIFFSW --> DIFFBRANCH
    DIFFSW --> DIFFCOMMIT
    DIFFSW --> DIFFHEAD
    DIFFSW --> DIFFPR
    DIFFSW --> DIFFRANGE
    DIFFSW --> DIFFDEFAULT
    
    RECAPARGS --> RECAPSW
    RECAPSW --> RECAPTIME
    RECAPSW --> RECAPTEXT
    RECAPSW --> RECAPDEFAULT
    
    FACTARGS --> FACTSW
    FACTSW --> FACTPATH
    FACTSW --> FACTDEFAULT
```

**Command-Specific Argument Patterns**

Each command uses different argument parsing strategies:

- **`/generate-web-diagram`**: Captures all arguments via `$@` and forwards to skill [generate-web-diagram.md:4]()
- **`/diff-review`**: Parses `$1` through scope detection switch logic [diff-review.md:8-15]()
- **`/plan-review`**: Uses positional `$1` (required plan file) and `$2` (optional codebase) [plan-review.md:8-11]()
- **`/project-recap`**: Pattern-matches `$1` for time window (e.g., `2w`) with fallback parsing [project-recap.md:8-12]()
- **`/fact-check`**: Defaults to most recent diagram if `$1` omitted [fact-check.md:8-11]()

Sources: [prompts/generate-web-diagram.md:4](), [prompts/diff-review.md:8-15](), [prompts/plan-review.md:8-11](), [prompts/project-recap.md:8-12](), [prompts/fact-check.md:8-11]()

## Data Gathering Phase Structure

Commands that analyze code follow a consistent data gathering pattern before HTML generation:

### Git-Based Gathering (`/diff-review`, `/project-recap`)

**`/diff-review`** data gathering [diff-review.md:16-26]():
```
git diff --stat <ref>                    # File-level overview
git diff --name-status <ref>             # New/modified/deleted
git show <ref>:file | wc -l              # Line counts (before)
wc -l file                               # Line counts (after)
grep added lines for public API          # New exports/functions
Check CHANGELOG.md for entry             # Documentation tracking
Read all changed files in full           # Full context for validation
```

**`/project-recap`** data gathering [project-recap.md:14-24]():
```
git log --oneline --since=<window>       # Commit history
git log --stat --since=<window>          # File change scope
git shortlog -sn --since=<window>        # Contributor activity
git status                               # Uncommitted changes
git branch --no-merged                   # Stale branches
grep TODO/FIXME in changed files         # Tech debt markers
Read ~/.agent/memory/{project}/progress.md   # Progress docs
```

Sources: [prompts/diff-review.md:16-26](), [prompts/project-recap.md:14-24]()

### File-Based Gathering (`/plan-review`, `/fact-check`)

**`/plan-review`** data gathering [plan-review.md:12-32]():
```
Read plan file in full                   # Extract all proposals
Read every referenced file               # Current state verification
grep for import paths                    # Dependency mapping
Find test files (*.test.*, *.spec.*)     # Test coverage assessment
Identify config files, types, schemas    # Blast radius mapping
Cross-reference plan vs. code            # Validate assumptions
```

**`/fact-check`** claim extraction [fact-check.md:17-24]():
```
Extract quantitative claims              # Line/file/function counts
Extract naming claims                    # Function/type/module names
Extract behavioral claims                # Code behavior descriptions
Extract structural claims                # Architecture assertions
Extract temporal claims                  # Git history facts
Re-run original git commands             # Verify numbers
Re-read original files                   # Verify existence/behavior
```

Sources: [prompts/plan-review.md:12-32](), [prompts/fact-check.md:17-24]()

## Verification Checkpoint Pattern

Commands that make factual claims about code implement a **verification checkpoint** between data gathering and HTML generation. This prevents hallucination by forcing explicit claim tracking.

The checkpoint pattern [diff-review.md:27-32](), [plan-review.md:33-38](), [project-recap.md:25-30]():

1. **Extract all claims**: Every quantitative figure, function/type name, behavior description, structural assertion
2. **Cite sources**: Link each claim to the git command output or file:line that produced it
3. **Verify against code**: Re-run commands, re-read files to confirm claims match reality
4. **Classify results**: Mark as Confirmed (matches), Corrected (was wrong), or Unverifiable (can't check)
5. **Generate fact sheet**: This becomes the "source of truth" for HTML generation—the agent may not deviate from it

**Example fact sheet structure** (inferred from verification checkpoint descriptions):
```
Claim: "48 files changed"
Source: git diff --stat main
Verified: Confirmed (re-ran command, output matches)

Claim: "processCleanup function added in worker.ts"
Source: git diff main -- src/worker.ts
Verified: Corrected (actual name is runCleanup, not processCleanup)

Claim: "15 new test files"
Source: git diff --name-status main | grep 'A.*test'
Verified: Unverifiable (command shows 14, but user claims 15—need clarification)
```

The fact sheet prevents the agent from making unsourced inferences during HTML generation. If a claim couldn't be verified, it's marked uncertain rather than stated as fact.

Sources: [prompts/diff-review.md:27-32](), [prompts/plan-review.md:33-38](), [prompts/project-recap.md:25-30](), [prompts/fact-check.md:26-36]()

## Installation and Setup

### For Pi Agents

```bash
# Clone skill
git clone https://github.com/nicobailon/visual-explainer.git \
  ~/.pi/agent/skills/visual-explainer

# Install prompt templates for slash commands
cp ~/.pi/agent/skills/visual-explainer/prompts/*.md \
  ~/.pi/agent/prompts/

# Restart Pi to load skill
```

After installation, the five commands become available in Pi's command completion [README.md:44-48]().

Sources: [README.md:29-48]()

### For Claude Code Agents

```bash
# Clone skill
git clone https://github.com/nicobailon/visual-explainer.git \
  ~/.claude/skills/visual-explainer

# Install prompt templates
cp ~/.claude/skills/visual-explainer/prompts/*.md \
  ~/.claude/prompts/
```

Sources: [README.md:37-38]()

### For Generic Agents

For agents that don't follow the Agent Skills specification directory structure:
1. Point the agent at the directory containing [SKILL.md]()
2. Or paste [SKILL.md]() contents into the agent's system prompt
3. Manually configure prompt loading for slash commands

Sources: [README.md:40-42]()

## Output Directory and Browser Opening

All commands write HTML output to `~/.agent/diagrams/` and automatically open the file in the default browser. The skill calls platform-specific browser commands:

- **macOS**: `open filename.html`
- **Linux**: `xdg-open filename.html`
- **Windows**: `start filename.html`

The output directory can be customized by editing [SKILL.md]() workflow instructions.

Sources: [README.md:54](), [README.md:100]()

## Proactive Table Rendering Integration

The visual-explainer skill includes automatic activation for complex tables in terminal output. When an agent is about to output a table with 4+ rows or 3+ columns, the skill intercepts and renders HTML instead of ASCII box-drawing characters.

This proactive behavior works for any table-generating task, even without explicit slash command invocation. The system routes table data to [templates/data-table.html]() with sticky headers, KPI cards, and status badges.

For details on the proactive table detection mechanism, see [Proactive Table Rendering](#2.3).

Sources: [README.md:54]()

## Command Selection Decision Tree

```mermaid
graph TD
    START{{"What do you need to visualize?"}}
    
    START -->|"Generic topic or system"| GEN["/generate-web-diagram<br/>General purpose<br/>No data gathering"]
    
    START -->|"Recent code changes"| DIFF["/diff-review<br/>Git-based analysis<br/>10 sections"]
    
    START -->|"Implementation plan"| PLAN["/plan-review<br/>Plan validation<br/>9 sections"]
    
    START -->|"Project after time away"| RECAP["/project-recap<br/>Context rebuilding<br/>8 sections"]
    
    START -->|"Verify existing document"| FACT["/fact-check<br/>Claim verification<br/>Surgical corrections"]
    
    DIFF --> DIFFUSE{{"Scope?"}}
    DIFFUSE -->|"Feature branch vs main"| DIFFDEFAULT["/diff-review<br/>defaults to main"]
    DIFFUSE -->|"Single commit"| DIFFCOMMIT["/diff-review abc123"]
    DIFFUSE -->|"Uncommitted changes"| DIFFHEAD["/diff-review HEAD"]
    DIFFUSE -->|"Pull request"| DIFFPR["/diff-review #42"]
    
    PLAN --> PLANUSE["/plan-review path/to/plan.md<br/>Compares plan vs codebase"]
    
    RECAP --> RECAPUSE{{"Time window?"}}
    RECAPUSE -->|"Last 2 weeks (default)"| RECAPDEFAULT["/project-recap"]
    RECAPUSE -->|"Last 30 days"| RECAP30["/project-recap 30d"]
    RECAPUSE -->|"Last 3 months"| RECAP3M["/project-recap 3m"]
    
    FACT --> FACTUSE{{"Target file?"}}
    FACTUSE -->|"Specific file"| FACTPATH["/fact-check path/to/file.html"]
    FACTUSE -->|"Most recent diagram"| FACTDEFAULT["/fact-check<br/>auto-detects latest"]
```

**Command Selection Guide**

Use this decision tree to choose the appropriate slash command:

- **Creating new visualization**: `/generate-web-diagram` for any topic
- **Reviewing code changes**: `/diff-review` with optional scope specifier
- **Validating plans**: `/plan-review` with plan file path
- **Returning to project**: `/project-recap` with optional time window
- **Verifying accuracy**: `/fact-check` on existing documents

The tree shows common argument patterns for each command's specialized use cases.

Sources: [README.md:56-84](), [prompts/generate-web-diagram.md:1-11](), [prompts/diff-review.md:8-15](), [prompts/plan-review.md:8-11](), [prompts/project-recap.md:8-12](), [prompts/fact-check.md:8-11]()

## Common Output Structure Patterns

While each analysis command produces a different number of sections, they share common structural patterns:

### Section Hierarchy Pattern

All multi-section outputs follow a visual hierarchy [diff-review.md:60](), [plan-review.md:78]():

| Depth Tier | Sections | Treatment | Purpose |
|------------|----------|-----------|---------|
| **Hero** | 1-3 | Larger type (20-24px), accent-tinted background, elevated depth | Visual anchor—should dominate viewport on load |
| **Elevated** | Core content sections | Standard depth with box-shadow | Primary information |
| **Flat/Recessed** | 6+ (reference material) | Compact layout, optional `<details>` collapse | Supporting details |

### Standard Section Types

Common sections across commands:

- **Executive Summary** / **Plan Summary**: Hero-depth intro with intuition (why changes exist) before facts (what changed)
- **KPI Dashboard**: Metrics cards with trend indicators—lines changed, files touched, test coverage
- **Architecture Diagrams**: Mermaid graphs with mandatory zoom controls [diff-review.md:37](), [plan-review.md:46]()
- **Decision Log**: Styled cards with rationale, alternatives, confidence indicators [diff-review.md:48-53]()
- **Code/Plan Review**: Good/Bad/Ugly/Questions structure with color-coded left borders [diff-review.md:42-47]()
- **Re-entry Context** / **Mental Model Essentials**: Gotchas and invariants for future readers

### Overflow Protection Pattern

All commands apply consistent overflow prevention [diff-review.md:38](), [plan-review.md:50](), [project-recap.md:57]():

- `min-width: 0` on all grid/flex children
- `overflow-wrap: break-word` on text containers
- Absolute positioning for `<li>` markers (never `display: flex` on list items)

These patterns are defined in [references/css-patterns.md]() and enforced across all commands.

Sources: [prompts/diff-review.md:34-60](), [prompts/plan-review.md:40-78](), [prompts/project-recap.md:34-57](), [references/css-patterns.md]()

## Extensibility

New slash commands can be added by creating `.md` files in the agent's `prompts/` directory following the established pattern:

1. **Front matter**: Description for command completion
2. **Skill loading**: `Load the visual-explainer skill`
3. **Argument parsing**: Define `$1`, `$2`, or `$@` placeholders
4. **Data gathering**: Specify git commands, file reads, or other data sources
5. **Verification checkpoint**: For factual claims, define fact sheet generation
6. **Output structure**: Enumerate sections with visual hierarchy notes
7. **Ultrathink directive**: Close with `Ultrathink.` to trigger deep reasoning

The agent will automatically pick up new command files after restart (Pi) or configuration reload (other agents).

Sources: [prompts/generate-web-diagram.md:1-11](), [prompts/diff-review.md:1-69]()

---

