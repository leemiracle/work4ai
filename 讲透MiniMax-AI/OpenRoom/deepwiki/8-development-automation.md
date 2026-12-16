<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenRoom · page 8 Development Automation · fetched 2026-12-14 -->

# Development Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/claude-review.yml](.github/workflows/claude-review.yml)
- [CLAUDE.md](CLAUDE.md)

</details>



Development Automation in OpenRoom encompasses AI-assisted systems that accelerate the development workflow while maintaining quality standards. This includes automated code review on pull requests using Claude, and the `/vibe` command system that orchestrates end-to-end VibeApp creation and modification through multi-stage pipelines.

This document covers the automation infrastructure and workflows. For details on the VibeApp runtime environment that these tools create, see [VibeApp Platform](#7). For build system configuration, see [Build System and Testing](#9).

---

## Overview

OpenRoom features two complementary automation systems that work together to streamline development:

| System | Trigger | Purpose | Implementation |
|--------|---------|---------|----------------|
| **Claude Code Review** | Pull request events, `@claude` mentions | AI-powered code review and Q&A | GitHub Actions workflow |
| **/vibe Command** | `/vibe {AppName} {Description}` | Automated VibeApp development | Multi-stage workflow orchestrator |

Both systems enforce strict quality requirements: unit tests must pass, code coverage must exceed 90% on changed lines, and E2E tests must cover affected user flows. The systems share a common rule base in `.claude/rules/` to ensure consistency across all automated development activities.

Sources: [CLAUDE.md:1-171](), [.github/workflows/claude-review.yml:1-72]()

---

## GitHub Actions Integration

### Workflow Configuration

The Claude Code Review system is implemented as a GitHub Actions workflow in `.github/workflows/claude-review.yml`. It responds to two categories of events:

**Automatic Review Events:**
- `pull_request` with types `[opened, synchronize]` on the `main` branch
- Triggers the `auto-review` job automatically

**Interactive Events:**
- `issue_comment` with type `[created]` containing `@claude`
- `pull_request_review_comment` with type `[created]` containing `@claude`
- Triggers the `interactive` job on-demand

```yaml
permissions:
  contents: read
  pull-requests: write
  issues: write
  id-token: write
```

Sources: [.github/workflows/claude-review.yml:3-16]()

### Auto-Review Job

The `auto-review` job executes automatically when a pull request is opened or updated:

```yaml
auto-review:
  if: github.event_name == 'pull_request'
  runs-on: ubuntu-latest
  timeout-minutes: 10
  concurrency:
    group: claude-review-${{ github.event.pull_request.number }}
    cancel-in-progress: true
```

**Key Configuration:**
- Uses `anthropics/claude-code-action@v1`
- Model: `MiniMax-M2.5` (via MiniMax API proxy)
- Max turns: 20
- Allowed tools: `Bash(git:*)`, `Bash(gh:*)`, `Read`, `Glob`, `Grep`, `WebFetch`, `Write`
- Concurrency: One review per PR at a time, cancels in-progress reviews on new pushes

**Review Focus Areas:**
1. Code correctness and potential bugs
2. TypeScript type safety
3. React best practices and performance
4. Security concerns
5. Code style consistency

The job instructs Claude to retrieve the PR diff using `gh pr diff $PR_NUMBER`, analyze changes, and post findings as a PR comment using `gh pr comment $PR_NUMBER --body-file /tmp/review.md`.

Sources: [.github/workflows/claude-review.yml:19-51]()

### Interactive Job

The `interactive` job provides on-demand Q&A when developers mention `@claude` in PR comments:

```yaml
interactive:
  if: |
    (github.event_name == 'issue_comment' && contains(github.event.comment.body, '@claude')) ||
    (github.event_name == 'pull_request_review_comment' && contains(github.event.comment.body, '@claude'))
  runs-on: ubuntu-latest
  timeout-minutes: 15
```

**Differences from Auto-Review:**
- Timeout: 15 minutes (vs. 10 for auto-review)
- Additional tool: `Edit` (allows Claude to modify files)
- Triggered only by explicit mentions
- Concurrency key includes comment ID to handle multiple conversations

This mode enables developers to ask Claude questions about specific code sections, request explanations, or get help with implementation decisions during code review.

Sources: [.github/workflows/claude-review.yml:53-71]()

---

## Workflow Orchestrator Architecture

### Command Entry Point

The `/vibe` command serves as the single entry point to the workflow orchestrator:

**Syntax:**
```
/vibe {AppName} {Description}          # Create or modify
/vibe {AppName}                        # Resume existing workflow
/vibe {AppName} --from=04-codegen      # Re-run from specific stage
```

The orchestrator automatically detects whether to run in **creation mode** (6 stages) or **change mode** (4 stages) based on whether the target app already exists at `src/pages/{AppName}/`.

**Auto-Detection:**
- If the app directory doesn't exist → Creation mode
- If the app directory exists → Change mode
- Detection logic is in `.claude/commands/vibe.md`

Sources: [CLAUDE.md:7-14]()

### Directory Structure

The workflow system is organized in the `.claude/` directory:

```
.claude/
├── commands/
│   └── vibe.md                    # Orchestrator entry point
├── workflow/
│   ├── stages/                    # Stage definitions (loaded on-demand)
│   │   ├── 01-analysis.md         # Create: Requirement Analysis
│   │   ├── 02-architecture.md     # Create: Architecture Design
│   │   ├── 03-planning.md         # Create: Task Planning
│   │   ├── 04-codegen.md          # Create: Code Generation
│   │   ├── 05-assets.md           # Create: Asset Generation
│   │   ├── 06-integration.md      # Create: Project Integration
│   │   ├── 01-change-analysis.md       # Change: Impact Analysis
│   │   ├── 02-change-planning.md       # Change: Task Planning
│   │   ├── 03-change-codegen.md        # Change: Code Implementation
│   │   └── 04-change-verification.md   # Change: Verification
│   └── rules/                     # Stage-specific rules
│       ├── app-definition.md
│       ├── responsive-layout.md
│       ├── guide-md.md
│       └── meta-yaml.md
└── rules/                         # Global rules (always loaded)
    ├── data-interaction.md
    ├── design-tokens.md
    ├── concurrent-execution.md
    └── post-task-check.md
```

**Workflow State Storage:**
```
.claude/thinking/{AppName}/
├── workflow.json                  # Current stage, mode, status
├── 01-requirement-analysis.md     # Stage outputs
├── 02-architecture-design.md
├── 03-task-planning.md
└── outputs/                       # Structured artifacts
    ├── requirement-breakdown.json
    ├── solution-design.json
    └── workflow-todolist.json
```

Sources: [CLAUDE.md:45-82]()

### Workflow State Diagram

**Workflow Orchestration Flow:**

```mermaid
stateDiagram-v2
    [*] --> ParseCommand: "/vibe {AppName} {Desc}"
    
    ParseCommand --> DetectMode: "Load .claude/commands/vibe.md"
    
    state DetectMode <<choice>>
    DetectMode --> CreationMode: "App not exists at\nsrc/pages/{AppName}/"
    DetectMode --> ChangeMode: "App exists"
    DetectMode --> ResumeMode: "workflow.json exists\nNo new description"
    
    state CreationMode {
        [*] --> Stage01: "01-analysis.md"
        Stage01 --> Stage02: "02-architecture.md"
        Stage02 --> Stage03: "03-planning.md"
        Stage03 --> Stage04: "04-codegen.md"
        Stage04 --> Stage05: "05-assets.md"
        Stage05 --> Stage06: "06-integration.md"
        Stage06 --> [*]
    }
    
    state ChangeMode {
        [*] --> ChangeStage01: "01-change-analysis.md"
        ChangeStage01 --> ChangeStage02: "02-change-planning.md"
        ChangeStage02 --> ChangeStage03: "03-change-codegen.md"
        ChangeStage03 --> ChangeStage04: "04-change-verification.md"
        ChangeStage04 --> [*]
    }
    
    state ResumeMode {
        [*] --> LoadState: "Read workflow.json"
        LoadState --> ContinueStage: "Resume from\nlast_completed_stage + 1"
        ContinueStage --> [*]
    }
    
    CreationMode --> SaveState: "Update .claude/thinking/{AppName}/"
    ChangeMode --> SaveState
    ResumeMode --> SaveState
    
    SaveState --> RunTests: "Enforce quality bar"
    
    state RunTests {
        [*] --> UnitTests: "cd apps/webuiapps &&\npnpm test"
        UnitTests --> Coverage: "pnpm test:coverage\nRequire >90%"
        Coverage --> E2ETests: "pnpm test:e2e"
        E2ETests --> [*]
    }
    
    RunTests --> [*]: "All pass"
```

Sources: [CLAUDE.md:7-14](), [CLAUDE.md:45-82]()

---

## Creation Pipeline Stages

The 6-stage creation pipeline generates a complete VibeApp from requirements:

| Stage | File | Input | Output | Purpose |
|-------|------|-------|--------|---------|
| **01** | `01-analysis.md` | User description | `requirement-breakdown.json` | Parse requirements into functional modules |
| **02** | `02-architecture.md` | Requirements | `solution-design.json` | Design component hierarchy and data flow |
| **03** | `03-planning.md` | Architecture | `workflow-todolist.json` | Break down into concrete implementation tasks |
| **04** | `04-codegen.md` | Task list | Source files in `src/pages/{AppName}/` | Generate React components and TypeScript code |
| **05** | `05-assets.md` | Component needs | Image assets in `assets/` directory | Generate visual assets (icons, illustrations) |
| **06** | `06-integration.md` | Complete app | Updated project files | Integrate app into Shell, update routing |

### Stage Output Structure

Each stage produces two types of outputs:
1. **Markdown documentation** in `.claude/thinking/{AppName}/0X-stage-name.md`
2. **Structured JSON artifacts** in `.claude/thinking/{AppName}/outputs/`

**Example workflow.json:**
```json
{
  "app_name": "MusicPlayer",
  "mode": "create",
  "current_stage": "04-codegen",
  "last_completed_stage": "03-planning",
  "stages_completed": ["01-analysis", "02-architecture", "03-planning"],
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T11:45:00Z"
}
```

Sources: [CLAUDE.md:12-13](), [CLAUDE.md:45-82]()

---

## Change Pipeline Stages

The 4-stage change pipeline modifies existing VibeApps:

| Stage | File | Input | Output | Purpose |
|-------|------|-------|--------|---------|
| **01** | `01-change-analysis.md` | Change description | Impact analysis | Identify affected files and components |
| **02** | `02-change-planning.md` | Impact analysis | Task list | Plan specific modifications |
| **03** | `03-change-codegen.md` | Task list | Modified source files | Implement changes |
| **04** | `04-change-verification.md` | Modified code | Test results | Validate changes work correctly |

**Change Detection Logic:**

The orchestrator enters change mode when:
- Explicit target: "add lyrics feature to MusicApp"
- Implicit target: User says "add lyrics display" when only one app exists
- App directory already exists at `src/pages/{AppName}/`

**Cases that do NOT trigger:**
- Fine-grained modifications: "change this button color to red"
- Questions or chat: "how does the MusicPlayer work?"
- Explicit `/vibe` command with `--from` flag (handled separately)

Sources: [CLAUDE.md:12-13](), [CLAUDE.md:109-123]()

---

## Development Rules System

### Global Rules

Four global rules in `.claude/rules/` apply to all stages and all development:

| Rule File | Purpose | Key Requirements |
|-----------|---------|------------------|
| `data-interaction.md` | Data persistence patterns | Use repository pattern, Cloud NAS via `@/lib`, session-scoped storage |
| `design-tokens.md` | Visual consistency | Follow design token system, use CSS variables, maintain brand colors |
| `concurrent-execution.md` | Task scheduling | Batch independent tasks, respect dependencies, parallel execution when safe |
| `post-task-check.md` | Quality gates | Unit tests pass, >90% coverage, E2E tests complete, validation report |

These rules are **always loaded** by the orchestrator and apply to both creation and change modes.

Sources: [CLAUDE.md:84-93]()

### Stage-Specific Rules

Additional rules in `.claude/workflow/rules/` are loaded on-demand by specific stages:

| Rule File | Used By | Purpose |
|-----------|---------|---------|
| `app-definition.md` | Stage 01 (Analysis) | Define app structure requirements |
| `responsive-layout.md` | Stage 04 (Codegen) | Ensure mobile-first responsive design |
| `guide-md.md` | Stage 06 (Integration) | Format user guide documentation |
| `meta-yaml.md` | Stage 06 (Integration) | Structure app metadata files |

Sources: [CLAUDE.md:62-66](), [CLAUDE.md:95-96]()

### Quality Bar Enforcement

**Post-Task Completion Checklist:**

Before declaring any task complete, the following must be satisfied:

1. **Unit Tests Pass**
   ```bash
   cd apps/webuiapps && pnpm test
   ```
   All tests for affected package(s) must pass.

2. **Code Coverage >90%**
   ```bash
   cd apps/webuiapps && pnpm test:coverage
   ```
   Coverage on changed code must exceed 90%, regardless of existing config thresholds.

3. **E2E Coverage Complete**
   ```bash
   pnpm test:e2e
   ```
   Primary user paths, state transitions, and behavior assertions must be tested. Prefer `data-testid` selectors over fragile class/text selectors.

4. **Validation Report**
   Report exact commands run, pass/fail results, and any known gaps.

**Minimum Expectation:**
No task is "done" if unit tests are red, coverage is below 90% on changed code, or E2E coverage is missing.

Sources: [CLAUDE.md:150-170]()

---

## Testing Integration

### Unit Testing

**Framework:** Vitest  
**Location:** `apps/webuiapps/`

```bash
cd apps/webuiapps && pnpm test        # Single run
cd apps/webuiapps && pnpm test:watch  # Watch mode
cd apps/webuiapps && pnpm test:coverage  # With coverage report
```

Unit tests are run from the `webuiapps` package and test individual components, hooks, and utilities in isolation.

Sources: [CLAUDE.md:125-133]()

### E2E Testing

**Framework:** Playwright  
**Location:** `e2e/` (repository root)  
**Config:** `playwright.config.ts`

```bash
pnpm test:e2e          # Headless, Chromium only
pnpm test:e2e:ui       # Interactive UI mode
```

**Key Features:**
- Dev server auto-starts on port 3000 (or reuses if already running)
- Only Chromium configured by default
- Tests cover full user workflows across the application
- Run after code changes affecting UI or routing

Sources: [CLAUDE.md:135-148]()

### Pull Request Checklist

The PR template enforces quality checks before merge:

```markdown
## Checklist

- [ ] `pnpm run lint` passes
- [ ] `pnpm build` passes
- [ ] Documentation updated (if applicable)
- [ ] Self-reviewed the code changes
- [ ] AI code review passed (auto-triggered on PR)
```

Sources: [.github/pull_request_template.md:13-19]()

---

## Auto-Trigger Detection

The workflow orchestrator can automatically activate when users describe requirements in natural language, without explicitly using the `/vibe` command.

### Creating New Apps

**Detection Rules:**
- User message contains explicit new app requirement
  - Examples: "build a XX app", "I need a XX", "help me develop XX"
- AppName automatically extracted in PascalCase format
- Description is the user's full requirement text
- Equivalent to: `/vibe {AppName} {Description}`

### Modifying Existing Apps

**Detection Rules:**
- User message targets existing app with change request
  - Examples: "add lyrics feature to MusicApp", "MusicApp needs to support XX"
- Includes cases where app name inferred from context
  - Example: Only one app exists, user says "add a lyrics display feature"
- AppName automatically identified
- Description is the change requirement text
- Equivalent to: `/vibe {AppName} {ChangeDescription}`

### Non-Triggering Cases

Auto-trigger is **disabled** for:
- Questions or general chat: "how does this work?"
- Fine-grained code modifications: "change this button color to red"
- Explicit `/vibe` commands (handled directly)
- Resume or re-run requests (requires explicit command)

Sources: [CLAUDE.md:97-123]()

---

## Development Automation Architecture

**Integration of Claude Review and /vibe System:**

```mermaid
graph TB
    subgraph "Developer Actions"
        CreatePR["Create/Update PR<br/>(push to main)"]
        CommentPR["Comment with @claude<br/>(ask questions)"]
        VibeCmd["Execute /vibe command<br/>(in chat)"]
        NaturalReq["Describe requirement<br/>(natural language)"]
    end
    
    subgraph "GitHub Actions Workflows"
        AutoReview["auto-review job<br/>claude-review.yml:19-51"]
        Interactive["interactive job<br/>claude-review.yml:53-71"]
        
        ClaudeAction["anthropics/claude-code-action@v1<br/>Model: MiniMax-M2.5<br/>Tools: Bash, Read, Glob, Grep, Write"]
        
        PostComment["gh pr comment<br/>--body-file /tmp/review.md"]
        ReplyComment["gh pr reply<br/>(conversation mode)"]
    end
    
    subgraph "Workflow Orchestrator"
        VibeEntry[".claude/commands/vibe.md<br/>Entry point"]
        ModeDetect{"App exists at<br/>src/pages/{AppName}/?"}
        
        CreatePipeline["Creation Pipeline<br/>6 stages"]
        ChangePipeline["Change Pipeline<br/>4 stages"]
        ResumePipeline["Resume from<br/>workflow.json"]
        
        Stage01["01-analysis.md"]
        Stage02["02-architecture.md"]
        Stage03["03-planning.md"]
        Stage04["04-codegen.md"]
        Stage05["05-assets.md"]
        Stage06["06-integration.md"]
        
        ChangeStage01["01-change-analysis.md"]
        ChangeStage02["02-change-planning.md"]
        ChangeStage03["03-change-codegen.md"]
        ChangeStage04["04-change-verification.md"]
    end
    
    subgraph "Global Rules"
        DataRule[".claude/rules/<br/>data-interaction.md"]
        DesignRule["design-tokens.md"]
        ConcurrentRule["concurrent-execution.md"]
        CheckRule["post-task-check.md"]
    end
    
    subgraph "Testing & Validation"
        UnitTests["pnpm test<br/>(Vitest)"]
        Coverage["pnpm test:coverage<br/>(>90% required)"]
        E2E["pnpm test:e2e<br/>(Playwright)"]
        ValidationReport["Validation Report<br/>(commands + results)"]
    end
    
    subgraph "Outputs"
        PRReview["PR Review Comment"]
        CodeChanges["Modified Source Files<br/>src/pages/{AppName}/"]
        WorkflowState[".claude/thinking/{AppName}/<br/>workflow.json + artifacts"]
        IntegratedApp["Integrated VibeApp<br/>(in Shell)"]
    end
    
    %% GitHub Actions flow
    CreatePR --> AutoReview
    CommentPR --> Interactive
    AutoReview --> ClaudeAction
    Interactive --> ClaudeAction
    ClaudeAction --> PostComment
    ClaudeAction --> ReplyComment
    PostComment --> PRReview
    ReplyComment --> PRReview
    
    %% Workflow orchestrator flow
    VibeCmd --> VibeEntry
    NaturalReq --> VibeEntry
    VibeEntry --> ModeDetect
    ModeDetect -->|"No"| CreatePipeline
    ModeDetect -->|"Yes"| ChangePipeline
    ModeDetect -->|"workflow.json exists"| ResumePipeline
    
    CreatePipeline --> Stage01
    Stage01 --> Stage02
    Stage02 --> Stage03
    Stage03 --> Stage04
    Stage04 --> Stage05
    Stage05 --> Stage06
    
    ChangePipeline --> ChangeStage01
    ChangeStage01 --> ChangeStage02
    ChangeStage02 --> ChangeStage03
    ChangeStage03 --> ChangeStage04
    
    %% Rules enforcement
    DataRule -.->|"Enforces"| Stage04
    DataRule -.->|"Enforces"| ChangeStage03
    DesignRule -.->|"Enforces"| Stage04
    ConcurrentRule -.->|"Applies to"| Stage03
    CheckRule -.->|"Validates"| Stage06
    CheckRule -.->|"Validates"| ChangeStage04
    
    %% Testing flow
    Stage06 --> UnitTests
    ChangeStage04 --> UnitTests
    UnitTests --> Coverage
    Coverage --> E2E
    E2E --> ValidationReport
    
    %% Final outputs
    Stage06 --> CodeChanges
    ChangeStage04 --> CodeChanges
    Stage06 --> WorkflowState
    ChangeStage04 --> WorkflowState
    Stage06 --> IntegratedApp
    ValidationReport --> IntegratedApp
```

Sources: [.github/workflows/claude-review.yml:1-72](), [CLAUDE.md:1-171]()

---

## Technical Stack Reference

### Claude Code Review Dependencies

**GitHub Action:** `anthropics/claude-code-action@v1`

**Configuration:**
- Base URL: `https://api.minimax.io/anthropic` (MiniMax proxy)
- API Key: `${{ secrets.MINIMAX_API_KEY }}`
- Model: `MiniMax-M2.5`
- Max turns: 20
- Checkout depth: 0 (full history for `git` commands)

**Available CLI Tools:**
- `gh`: GitHub CLI (for PR operations)
- `git`: Git commands (for diff inspection)

Sources: [.github/workflows/claude-review.yml:27-51](), [.github/workflows/claude-review.yml:62-71]()

### /vibe System Tech Stack

**Frontend Framework:**
- React 18 + TypeScript + Vite
- Tailwind CSS (for H5 pages)
- CSS Modules (for components)
- Lucide React (icons, no emoji)

**Data Layer:**
- Cloud NAS via `@/lib` (repository pattern)
- Session-scoped storage: `~/.openroom/sessions/{charId}/{modId}/apps/`

**Communication:**
- `postMessage` API via `@/lib` (app-to-agent communication)

**File Structure Convention:**
```
src/pages/{AppName}/
├── components/       # UI Components
├── pages/            # Sub-pages (H5 templates)
├── data/             # Seed data (JSON only)
├── assets/           # Generated images
├── mock/             # Dev mock data (TypeScript)
├── store/            # Context/Reducer
├── actions/          # Action definitions
├── styles/           # CSS variables
├── i18n/             # en.ts + zh.ts
├── meta/
│   ├── meta_cn/      # guide.md + meta.yaml
│   └── meta_en/      # guide.md + meta.yaml
├── index.tsx         # Entry point (lifecycle reports only)
├── index.module.scss
└── types.ts
```

Sources: [CLAUDE.md:16-43]()

---

## Summary

The Development Automation system in OpenRoom combines AI-powered code review with workflow orchestration to accelerate development:

**Claude Code Review** provides continuous quality feedback through automatic PR analysis and interactive Q&A, helping developers catch issues early and make informed decisions.

**The /vibe Command** automates the full lifecycle of VibeApp development—from requirement analysis through code generation, asset creation, and project integration—reducing multi-hour tasks to minutes while maintaining strict quality standards.

Both systems enforce a rigorous quality bar: unit tests must pass, coverage must exceed 90% on changed code, and E2E tests must verify affected user flows. This combination of automation and quality enforcement enables rapid development without sacrificing reliability.

Sources: [.github/workflows/claude-review.yml:1-72](), [CLAUDE.md:1-171]()

---

