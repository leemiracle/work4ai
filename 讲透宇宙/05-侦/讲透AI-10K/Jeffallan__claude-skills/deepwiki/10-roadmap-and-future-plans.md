<!-- source: DeepWiki mcp.deepwiki.com · repo Jeffallan/claude-skills · page 10 Roadmap and Future Plans · fetched 2026-11-19 -->

# Roadmap and Future Plans

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [docs/ideas/documentation-site.md](docs/ideas/documentation-site.md)
- [docs/v0.5.0-narrative.md](docs/v0.5.0-narrative.md)
- [docs/v0.5.0-plan.md](docs/v0.5.0-plan.md)
- [specs/v050-roadmap-consolidation.spec.md](specs/v050-roadmap-consolidation.spec.md)

</details>



This document describes the planned development trajectory for the claude-skills repository from the current version (v0.4.7) through v1.0.0 and beyond. It covers upcoming features, architectural changes, and the rationale for the sequencing of major work streams.

For details on the current skill system architecture, see [Skill Architecture](#2.1). For workflow command usage patterns, see [Workflow Lifecycle Phases](#3.1). For contribution guidelines during development, see [Development Guide](#8).

---

## Current Status

**Version:** v0.4.7 (Released January 2026)

The repository currently contains:
- **66 Skills** across 12 domains
- **365 Reference Files** implementing progressive disclosure architecture
- **9 Workflow Commands** managing epic lifecycle from discovery through retrospectives
- **50% Token Reduction** achieved through selective reference loading
- Atlassian MCP integration for Jira/Confluence operations

Sources: [ROADMAP.md:1-13]()

---

## Development Timeline

```mermaid
graph LR
    V042["v0.4.7<br/>(Current)<br/>January 2026"]
    V050["v0.5.0<br/>Workflow<br/>Overhaul"]
    V060["v0.6.0<br/>Local-First<br/>Config"]
    V070["v0.7.0<br/>Enhanced<br/>Routing"]
    V100["v1.0.0<br/>Stable<br/>Release"]
    
    V042 --> V050
    V050 --> V060
    V060 --> V070
    V070 --> V100
    
    V050_SCOPE["Backend Adapters<br/>Intake Commands<br/>Discovery Rework"]
    V060_SCOPE["Per-Project Config<br/>Workflow State<br/>Context Persistence"]
    V070_SCOPE["Skill Metadata<br/>Cross-Domain Links<br/>Common Ground Hooks"]
    V100_SCOPE["Production Ready<br/>Security Audit<br/>Long-term Support"]
    
    V050 -.-> V050_SCOPE
    V060 -.-> V060_SCOPE
    V070 -.-> V070_SCOPE
    V100 -.-> V100_SCOPE
```

**Diagram: Version Progression and Major Features**

The roadmap follows a sequential dependency pattern where each version builds on capabilities introduced in the previous release. v0.5.0 establishes backend flexibility, v0.6.0 adds per-project customization, v0.7.0 enhances skill intelligence, and v1.0.0 provides production stability.

Sources: [ROADMAP.md:16-22](), [docs/v0.5.0-plan.md:1-26]()

---

## Version 0.5.0: Workflow Overhaul

**Status:** Planned | **Focus:** Backend decoupling and workflow lifecycle redesign

### Scope

v0.5.0 removes the hard dependency on Jira/Confluence by introducing a backend adapter pattern that allows workflow commands to operate against local files, GitHub Issues, or Jira/Confluence based on per-project configuration.

**Core Changes:**
- Backend adapter pattern via `.claude/workflow-config.json`
- Namespace simplification from `project:phase:action` to `phase:action`
- Three new intake commands for project onboarding
- Discovery rework to support topic-based research
- Epic creation fix (GitHub issue #103)
- 11 total commands (3 new, 7 reworked, 1 removed)

Sources: [ROADMAP.md:42-46](), [docs/v0.5.0-plan.md:7-15]()

### Backend Adapter Architecture

```mermaid
graph TB
    subgraph "Consumer Project"
        CONFIG[".claude/workflow-config.json<br/>{ticketing: 'local'|'jira'|'github-issues'<br/>documentation: 'local'|'confluence'|'github-wiki'}"]
    end
    
    subgraph "Command Execution"
        CMD["Workflow Command<br/>(discovery:create,<br/>planning:epic-plan, etc.)"]
        PHASE0["Phase 0:<br/>Config Resolution"]
    end
    
    subgraph "Backend Reference Files"
        TICK_LOCAL["ticketing-local.md<br/>YAML frontmatter<br/>docs/epics/{phase}/{epic}/"]
        TICK_JIRA["ticketing-jira.md<br/>Atlassian MCP<br/>atlassian-mcp skill"]
        TICK_GH["ticketing-github-issues.md<br/>gh CLI<br/>labels + milestones"]
        
        DOCS_LOCAL["docs-local.md<br/>Structured docs/<br/>Docusaurus setup"]
        DOCS_CONF["docs-confluence.md<br/>Atlassian MCP<br/>atlassian-mcp skill"]
        DOCS_WIKI["docs-github-wiki.md<br/>gh CLI<br/>wiki pages"]
    end
    
    subgraph "Abstract Operations"
        OPS["create_epic()<br/>create_ticket()<br/>transition_status()<br/>publish_document()<br/>move_document()"]
    end
    
    CMD --> PHASE0
    PHASE0 --> CONFIG
    
    CONFIG -->|"ticketing: 'local'"| TICK_LOCAL
    CONFIG -->|"ticketing: 'jira'"| TICK_JIRA
    CONFIG -->|"ticketing: 'github-issues'"| TICK_GH
    
    CONFIG -->|"documentation: 'local'"| DOCS_LOCAL
    CONFIG -->|"documentation: 'confluence'"| DOCS_CONF
    CONFIG -->|"documentation: 'github-wiki'"| DOCS_WIKI
    
    TICK_LOCAL --> OPS
    TICK_JIRA --> OPS
    TICK_GH --> OPS
    DOCS_LOCAL --> OPS
    DOCS_CONF --> OPS
    DOCS_WIKI --> OPS
    
    OPS --> CMD
```

**Diagram: Backend Adapter Resolution Pattern**

Each workflow command implements a Phase 0 step that loads `.claude/workflow-config.json` from the consumer project root, then loads the appropriate backend-specific reference files from `commands/references/`. Commands use abstract operations like "create ticket" or "publish document" rather than hardcoded Jira/Confluence API calls.

Sources: [ROADMAP.md:48-51](), [docs/v0.5.0-plan.md:31-46]()

### Intake Phase Commands

Three new commands establish project context before feature work begins:

| Command | Purpose | Output | YAML Definition |
|---------|---------|--------|-----------------|
| `intake:document-codebase` | Generate docstrings for undocumented functions/classes | Documentation report | `commands/intake/document-codebase.yaml` |
| `intake:capture-behavior` | Create characterization tests for untested code | Test suite + coverage report | `commands/intake/capture-behavior.yaml` |
| `intake:create-system-description` | Generate SOC2-style system overview | `docs/system-description.md` | `commands/intake/create-system-description.yaml` |

These commands run once during project onboarding to establish a documented, tested baseline with a comprehensive system description that subsequent workflow commands reference.

Sources: [ROADMAP.md:53-55](), [docs/v0.5.0-plan.md:295-340](), [docs/v0.5.0-narrative.md:12-44]()

### Discovery Rework

The discovery phase changes from epic-centric to topic-centric:

**v0.4.x Behavior:**
- `project:discovery:create-epic-discovery` requires an existing Jira epic key
- Assumes ticketing artifacts already exist
- Produces tickets only, not epics

**v0.5.0 Behavior:**
- `discovery:create` accepts a **topic** (value proposition, feature area, research question)
- Accepts local sources (markdown files, PDFs, URLs, meeting notes, feature-forge specs)
- `discovery:approve` **creates epics first**, then creates tickets linked to those epics
- Fixes GitHub issue #103 (epic creation gap)

Sources: [ROADMAP.md:57-59](), [docs/v0.5.0-plan.md:74-83](), [docs/v0.5.0-narrative.md:104-141]()

### Feature-Forge Integration

The `feature-forge` skill integrates with the workflow lifecycle:

**System Description Context:**
- Feature-forge reads `docs/system-description.md` before interviews
- Skip questions already answered by system description
- Reference existing components/APIs during structured interviews

**Discovery Recommendation:**
- Every interview question includes standing option: "Needs additional discovery"
- Flagged unknowns surface as Discovery Recommendation section in spec
- Present options: run discovery, skip to planning, or handle research separately

**Skill-Aware Ticket Generation:**
- Planning commands (`planning:epic-plan`, `planning:impl-plan`) read installed skills from consumer project
- Ticket descriptions explicitly reference appropriate skills
- Example: React component ticket includes "Invoke `react-expert` for implementation"

Sources: [ROADMAP.md:61-63](), [docs/v0.5.0-plan.md:361-448](), [docs/v0.5.0-narrative.md:80-100]()

### Namespace Changes

Command paths simplify by dropping the `project:` prefix:

| Old Command | New Command | File Path |
|-------------|-------------|-----------|
| `project:discovery:create-epic-discovery` | `discovery:create` | `commands/discovery/create.md` |
| `project:discovery:synthesize-discovery` | `discovery:synthesize` | `commands/discovery/synthesize.md` |
| `project:discovery:approve-synthesis` | `discovery:approve` | `commands/discovery/approve.md` |
| `project:planning:create-epic-plan` | `planning:epic-plan` | `commands/planning/epic-plan.md` |
| `project:planning:create-implementation-plan` | `planning:impl-plan` | `commands/planning/impl-plan.md` |
| `project:execution:execute-ticket` | `execution:execute-ticket` | `commands/execution/execute-ticket.md` |
| `project:execution:complete-ticket` | `execution:complete-ticket` | `commands/execution/complete-ticket.md` |
| `project:retrospectives:complete-epic` | `retrospectives:complete-epic` | `commands/retrospectives/complete-epic.md` |
| `project:retrospectives:complete-sprint` | **REMOVED** | — |

Directory structure changes from `commands/project/{phase}/` to `commands/{phase}/`.

Sources: [ROADMAP.md:64-66](), [docs/v0.5.0-plan.md:49-67](), [docs/v0.5.0-plan.md:453-523]()

### Implementation Status

```mermaid
graph TB
    subgraph "Completed"
        YAML["YAML Workflow Definitions<br/>commands/workflow-manifest.yaml<br/>12 command definitions<br/>18 phase/command docs"]
        NARRATIVE["Narrative Restructure<br/>docs/v0.5.0-narrative.md<br/>Per-command input/output format"]
    end
    
    subgraph "GitHub Issues - v0.5.0 Milestone"
        I62["#62: Backend Adapter Pattern<br/>9 reference files<br/>Config resolution"]
        I119["#119: Backend Adapter Refs<br/>ticketing-*.md<br/>docs-*.md"]
        I120["#120: Intake Commands<br/>3 new commands<br/>2 reference files"]
        I121["#121: Discovery Rework<br/>Topic-based input<br/>Epic creation fix"]
        I122["#122: Feature-Forge Integration<br/>System context<br/>Skill-aware tickets"]
        I123["#123: Namespace Change<br/>Directory restructure<br/>commands/project → commands/"]
        I126["#126: CI Portability Check<br/>npx skills detection<br/>GitHub Actions"]
    end
    
    subgraph "Dependencies"
        I62 --> I119
        I119 --> I120
        I119 --> I121
        I119 --> I122
        I120 --> I123
        I121 --> I123
        I122 --> I123
    end
    
    YAML -.-> I62
    NARRATIVE -.-> I122
```

**Diagram: v0.5.0 Implementation Dependency Graph**

Phase 1 (YAML definitions and narrative) completed as part of roadmap consolidation spec. Remaining work tracked via GitHub issues #62, #119-123, #126.

Sources: [ROADMAP.md:67-76](), [docs/v0.5.0-plan.md:133-148](), [specs/v050-roadmap-consolidation.spec.md:226-297]()

---

## Version 0.6.0: Local-First Configuration

**Status:** Planned | **Focus:** Per-project customization and workflow state management

### Scope

v0.6.0 migrates configuration from global to per-project, enabling teams to customize skill sets and workflow behavior per repository. This version provides the foundation for stateful workflow execution and persistent context.

**Core Changes:**
- Global-to-local config migration (GitHub Discussion #112)
- Per-project skill activation via `.claude/skills/`
- Context persistence across workflow phases (#50)
- State validation preventing out-of-order command execution (#51)
- Error recovery with resume/rollback/retry (#52)
- Shared checkpoint templates (#53)
- Regression test suite for workflow commands (#54)
- Performance and security testing integration (#55)
- Common Ground local storage (#109)

Sources: [ROADMAP.md:79-99]()

### Configuration Migration Pattern

```mermaid
graph TB
    subgraph "v0.4.x: Global Configuration"
        GLOBAL_INSTALL["~/.claude/plugins/<br/>fullstack-dev-skills/<br/>66 skills always active"]
        GLOBAL_COMMON["~/.claude/common-ground/<br/>All projects share config"]
    end
    
    subgraph "v0.6.0: Per-Project Configuration"
        PROJECT[".claude/<br/>project root"]
        SKILLS_CONFIG[".claude/skills/<br/>Selective activation"]
        WORKFLOW_CONFIG[".claude/workflow-config.json<br/>Backend selection"]
        COMMON_LOCAL[".claude/common-ground/<br/>{project}/ground.index.json"]
        STATE[".claude/workflow-state.json<br/>Phase progression<br/>Command history"]
    end
    
    subgraph "Meta-Skill System"
        ANALYZER["project-analyzer skill<br/>Analyzes codebase<br/>Recommends skills"]
        INSTALL["Selective Installation<br/>activate('react-expert')<br/>activate('nestjs-expert')"]
    end
    
    GLOBAL_INSTALL -.->|"Migration"| SKILLS_CONFIG
    GLOBAL_COMMON -.->|"Migration"| COMMON_LOCAL
    
    PROJECT --> SKILLS_CONFIG
    PROJECT --> WORKFLOW_CONFIG
    PROJECT --> COMMON_LOCAL
    PROJECT --> STATE
    
    ANALYZER --> INSTALL
    INSTALL --> SKILLS_CONFIG
```

**Diagram: Global-to-Local Configuration Migration**

The migration introduces a project analyzer that scans the codebase and recommends appropriate skills. Teams selectively activate skills per repository rather than loading all 66 skills globally.

Sources: [ROADMAP.md:85-87](), [docs/v0.5.0-plan.md:17-19]()

### Workflow State Management

The workflow infrastructure enhancements depend on per-project configuration being available:

| Feature | GitHub Issue | Description |
|---------|--------------|-------------|
| Context Persistence | #50 | Auto-store epic workflow state in `.claude/workflow-state.json` |
| State Validation | #51 | Prevent commands from running out of order (e.g., `execution:execute-ticket` before `planning:impl-plan`) |
| Error Recovery | #52 | Resume/rollback/retry mechanisms for failed command executions |
| Shared Templates | #53 | Centralize checkpoint patterns across all workflow commands |
| Regression Testing | #54 | Automated execution testing for workflow command sequences |
| Performance/Security | #55 | Systematic integration testing with security audit integration |

Each feature requires `.claude/workflow-state.json` for persistence, which is a per-project file introduced in v0.6.0.

Sources: [ROADMAP.md:89-96](), [specs/v050-roadmap-consolidation.spec.md:246-247]()

### Common Ground Local Storage

GitHub issue #109 moves Common Ground assumption tracking from global to per-project:

**Current (v0.4.x):** `~/.claude/common-ground/{project}/ground.index.json` (keyed by project path)

**v0.6.0:** `.claude/common-ground/ground.index.json` (stored in project root)

This enables project-specific assumptions to be version-controlled and shared across team members.

Sources: [ROADMAP.md:98-99](), [specs/v050-roadmap-consolidation.spec.md:247]()

---

## Version 0.7.0: Enhanced Skill Routing

**Status:** Planned | **Focus:** Skill metadata enhancement and intelligent routing

### Scope

v0.7.0 improves skill discovery and routing through enhanced metadata and cross-domain recommendations. It also integrates Common Ground with the workflow lifecycle established in v0.5.0.

**Core Changes:**
- Cross-domain skill recommendations (#65)
- Enhanced routing logic with context-aware selection (#66)
- Skill dependency mapping and DAG visualization (#68)
- Structured metadata enhancement (#69)
- Common Ground SessionStart hook (#108)
- Progressive disclosure for assumption surfacing (#110)
- UserPromptSubmit hook for contextual checks (#111)

Sources: [ROADMAP.md:102-118]()

### Skill Metadata Enhancement

GitHub issue #69 defines the structured metadata schema:

```yaml
# Example: skills/react-expert/SKILL.md frontmatter
name: react-expert
description: "React 18+ specialist with Server Components, Suspense, and modern patterns"
triggers:
  - "react"
  - "jsx"
  - "server components"
role: specialist
scope: implementation
output-format: code
metadata:
  domain: ["frontend", "web"]
  complementary: ["typescript-expert", "test-master"]
  prerequisite: []
  alternative: ["vue-expert", "angular-expert"]
  compatibility:
    languages: ["typescript", "javascript"]
    frameworks: ["next.js", "remix", "vite"]
```

The `metadata.*` field provides structured relationship data consumed by both agents (for runtime cross-references) and the documentation site (for internal link generation).

Sources: [ROADMAP.md:110-111](), [docs/ideas/documentation-site.md:41-54]()

### Cross-Reference System Enhancement

```mermaid
graph TB
    subgraph "Skill Metadata (YAML)"
        REACT["react-expert<br/>metadata.complementary:<br/>['typescript-expert',<br/>'test-master']"]
        TS["typescript-expert<br/>metadata.complementary:<br/>['react-expert',<br/>'nestjs-expert']"]
        TEST["test-master<br/>metadata.complementary:<br/>['react-expert',<br/>'debugging-wizard']"]
    end
    
    subgraph "Runtime Cross-References"
        CROSSREF["CrossRefChecker<br/>validate-skills.py:285-324<br/>Bidirectional validation"]
        ROUTING["Enhanced Routing Logic<br/>Context-aware selection<br/>Multi-skill workflows"]
    end
    
    subgraph "Documentation Site"
        LINKS["Internal Link Graph<br/>< a href='/skills/typescript-expert' ><br/>SEO + LLM retrieval"]
    end
    
    REACT --> CROSSREF
    TS --> CROSSREF
    TEST --> CROSSREF
    
    CROSSREF -->|"Validated"| ROUTING
    CROSSREF -->|"Validated"| LINKS
    
    ROUTING -.->|"Issue #65"| REACT
    LINKS -.->|"Issue #69"| REACT
```

**Diagram: Skill Metadata Flow and Validation**

The `CrossRefChecker` class validates bidirectional relationships in skill metadata. Enhanced routing logic (#66) uses these relationships for context-aware skill selection. The documentation site (#69) transforms metadata into HTML internal links.

Sources: [ROADMAP.md:106-111](), [docs/ideas/documentation-site.md:41-54]()

### Common Ground Integration

Common Ground enhancements depend on both per-project config (v0.6.0) and the workflow lifecycle (v0.5.0):

| Feature | GitHub Issue | Integration Point |
|---------|--------------|-------------------|
| SessionStart Hook | #108 | Automatically surface assumptions when agent conversation begins |
| Progressive Disclosure | #110 | Phased assumption surfacing based on confidence tiers (ESTABLISHED → WORKING → OPEN) |
| UserPromptSubmit Hook | #111 | Contextual assumption checks before executing commands |

The optimal invocation points within the v0.5.0 workflow need to be determined during v0.7.0 implementation.

Sources: [ROADMAP.md:112-116](), [specs/v050-roadmap-consolidation.spec.md:251-254]()

### Smart Skill Discovery

GitHub issue #64 consolidates semantic search and ranking features:

**Scope (requires third-party tooling evaluation):**
- Vector embeddings for skill descriptions
- Semantic search via MCP tool integration
- Context analysis for automatic skill activation
- Usage-history-based routing

**Status:** Converted to GitHub Discussion (needs feasibility assessment)

Issues #70, #71, #72 merged into #64 as they all require similar infrastructure for semantic search and embeddings.

Sources: [ROADMAP.md:117-119](), [specs/v050-roadmap-consolidation.spec.md:320-336]()

---

## Version 1.0.0: Stable Release

**Status:** Planned | **Focus:** Production readiness and long-term support

### Production Readiness Checklist

```mermaid
graph TB
    subgraph "Quality Assurance"
        TEST["Comprehensive Test Coverage<br/>Unit + Integration + E2E"]
        BENCH["Performance Benchmarks<br/>Baseline metrics established"]
        AUDIT["Security Audit<br/>Dependency scanning<br/>Code review"]
    end
    
    subgraph "Documentation"
        DOCS["Complete Documentation<br/>All commands + skills + config"]
        MIGRATION["Migration Guides<br/>v0.4 → v0.5 → v0.6 → v0.7 → v1.0"]
        API["API Stability Guarantees<br/>Semantic versioning"]
    end
    
    subgraph "Support Infrastructure"
        SEMVER["Semantic Versioning Commitment<br/>MAJOR.MINOR.PATCH"]
        COMPAT["Backward Compatibility<br/>Within major version"]
        LTS["Long-term Support Model<br/>Previous minor version maintained"]
    end
    
    TEST --> DOCS
    BENCH --> DOCS
    AUDIT --> DOCS
    
    DOCS --> SEMVER
    MIGRATION --> COMPAT
    API --> COMPAT
    
    SEMVER --> LTS
    COMPAT --> LTS
```

**Diagram: v1.0.0 Production Readiness Requirements**

v1.0.0 establishes the baseline for production use with comprehensive testing, security auditing, complete documentation, and long-term support commitments.

Sources: [ROADMAP.md:122-137]()

### Semantic Versioning Commitment

| Version Type | Scope | Examples |
|--------------|-------|----------|
| **MAJOR** | Breaking changes, major architecture shifts | v2.0.0: Command interface redesign, metadata format change |
| **MINOR** | New features, new skills, backward-compatible additions | v1.1.0: +5 skills, new workflow phase |
| **PATCH** | Bug fixes, documentation updates, minor improvements | v1.0.1: Fix skill validation, update guides |

**Release Cadence:**
- Minor versions: Quarterly
- Patch versions: As needed
- Major versions: When significant architecture changes occur

**Backward Compatibility:**
- Skills maintain compatibility within major versions
- Deprecation notices provided one minor version in advance
- Migration guides for breaking changes
- Support for previous minor version maintained

Sources: [ROADMAP.md:176-193]()

---

## Beyond v1.0.0: Future Considerations

Post-v1.0.0 exploratory features:

| Feature | Description | Feasibility |
|---------|-------------|-------------|
| Community Marketplace | User-contributed skills with review/approval process | Requires moderation infrastructure |
| Plugin Architecture | Custom integrations beyond MCP servers | Depends on Agent Skills spec evolution |
| Team Collaboration | Multi-agent workflows with role assignment | Requires agent-to-agent communication protocol |
| IDE Integrations | Native VS Code/JetBrains extensions | Language-specific implementation effort |
| CI/CD Connectors | GitHub Actions/GitLab CI workflow integration | Depends on CI provider APIs |

These features are not committed to any version. They represent potential directions based on community feedback and technical feasibility assessments.

Sources: [ROADMAP.md:140-147]()

---

## Contributing to the Roadmap

### Feature Suggestion Process

```mermaid
graph LR
    IDEA["Feature Idea"]
    ISSUE["GitHub Issue<br/>enhancement label<br/>Template"]
    DISCUSS["Community Discussion<br/>Upvotes + refinement"]
    TRIAGE["Maintainer Triage<br/>Assign to milestone<br/>or needs-third-party"]
    IMPLEMENT["Implementation<br/>Pull request"]
    
    IDEA --> ISSUE
    ISSUE --> DISCUSS
    DISCUSS --> TRIAGE
    TRIAGE -->|"Approved"| IMPLEMENT
    TRIAGE -->|"Needs research"| DISCUSS
```

**Diagram: Feature Request Lifecycle**

**Steps:**
1. Open GitHub issue with `enhancement` label
2. Use feature request template
3. Explain use case and expected benefits
4. Community votes via reactions and comments
5. Maintainers assign to appropriate milestone or mark `needs-third-party` for features requiring evaluation

Sources: [ROADMAP.md:150-173]()

### Priority Voting

Community members influence prioritization by:
- **Reacting** to existing feature requests (👍 = high priority)
- **Commenting** with specific use cases
- **Refining** feature specifications through discussion
- **Contributing** pull requests for approved features

Features with significant community engagement receive higher priority during milestone planning.

Sources: [ROADMAP.md:159-162]()

### Skill Contributions

Contributors can add skills outside the formal roadmap:
- Follow skill authorship standards (see [Creating and Modifying Skills](#2.4))
- Submit pull requests for new skills
- Improve existing skill documentation and reference files
- Validation occurs via `scripts/validate-skills.py` (see [Skill Validation](#7.1))

Sources: [ROADMAP.md:164-167]()

---

## Version Dependencies and Release Sequence

```mermaid
graph TB
    V040["v0.4.7<br/>(Current)<br/>66 skills<br/>9 commands<br/>Jira/Confluence only"]
    
    V050["v0.5.0<br/>Backend Adapters<br/>Intake Phase<br/>Discovery Rework"]
    
    V060["v0.6.0<br/>Local Config<br/>Context Persistence<br/>State Validation"]
    
    V070["v0.7.0<br/>Skill Metadata<br/>Cross-Domain Links<br/>Common Ground Hooks"]
    
    V100["v1.0.0<br/>Test Coverage<br/>Security Audit<br/>LTS Commitment"]
    
    V040 -->|"Backend flexibility enables"| V050
    V050 -->|"Per-project config requires"| V060
    V060 -->|"Local state enables"| V070
    V070 -->|"Feature complete enables"| V100
    
    V050_BLOCK["Blocks: #50-55<br/>(need local config)"]
    V060_BLOCK["Blocks: #108-111<br/>(need workflow lifecycle)"]
    V070_BLOCK["Blocks: v1.0.0<br/>(need feature freeze)"]
    
    V050 -.->|"Unblocks"| V050_BLOCK
    V060 -.->|"Unblocks"| V060_BLOCK
    V070 -.->|"Unblocks"| V070_BLOCK
    
    V050_BLOCK --> V060
    V060_BLOCK --> V070
    V070_BLOCK --> V100
```

**Diagram: Version Dependencies and Blocking Relationships**

Each version depends on capabilities introduced in the previous release:
- v0.6.0 requires v0.5.0's backend adapter pattern for per-project workflow configuration
- v0.7.0 requires v0.6.0's local config for skill activation and Common Ground storage
- v1.0.0 requires v0.7.0's feature set to be complete and stable

GitHub issues #50-55 (workflow infrastructure) moved from v0.5.0 to v0.6.0 because they depend on per-project configuration. Issues #108-111 (Common Ground enhancements) moved to v0.7.0 because they need both local config (v0.6.0) and the established workflow lifecycle (v0.5.0).

Sources: [ROADMAP.md:79-120](), [specs/v050-roadmap-consolidation.spec.md:246-254](), [specs/v050-roadmap-consolidation.spec.md:309-314]()

---

## File Structure Changes Across Versions

| Version | Structural Changes | Impact |
|---------|-------------------|--------|
| **v0.5.0** | `commands/project/` → `commands/`<br/>`commands/references/` (9 files)<br/>`commands/intake/` (3 commands) | Namespace simplification<br/>Backend adapter reference files<br/>New intake phase |
| **v0.6.0** | `.claude/skills/` per-project installation<br/>`.claude/workflow-state.json` state persistence<br/>`.claude/common-ground/` local storage | Per-project configuration<br/>Stateful workflow execution<br/>Version-controlled assumptions |
| **v0.7.0** | `skills/*/SKILL.md` frontmatter enhancement<br/>`metadata.*` structured relationships | Skill metadata schema v2<br/>Cross-reference validation |
| **v1.0.0** | No structural changes (stability freeze) | API stability guarantees<br/>Backward compatibility commitment |

Sources: [ROADMAP.md:42-137](), [docs/v0.5.0-plan.md:453-523]()

---

## Tracking Progress

**Primary Sources:**
- **GitHub Milestones:** [github.com/Jeffallan/claude-skills/milestones](https://github.com/Jeffallan/claude-skills/milestones)
- **Issues by Version:** Filter by milestone (v0.5.0, v0.6.0, v0.7.0, v1.0.0)
- **Release History:** [github.com/Jeffallan/claude-skills/releases](https://github.com/Jeffallan/claude-skills/releases)
- **Discussions:** [github.com/Jeffallan/claude-skills/discussions](https://github.com/Jeffallan/claude-skills/discussions)

**Documentation:**
- This roadmap: [ROADMAP.md:1-206]()
- v0.5.0 detailed plan: [docs/v0.5.0-plan.md:1-753]()
- v0.5.0 narrative walkthrough: [docs/v0.5.0-narrative.md:1-243]()

Sources: [ROADMAP.md:196-202]()

---

