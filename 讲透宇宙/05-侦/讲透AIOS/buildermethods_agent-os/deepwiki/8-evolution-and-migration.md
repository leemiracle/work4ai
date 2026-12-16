<!-- source: DeepWiki mcp.deepwiki.com · repo buildermethods/agent-os · page 8 Evolution and Migration · fetched 2026-11-16 -->

# Evolution and Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



This page documents the architectural evolution of Agent OS from its initial v1.0 release through the v3.0 standards-centric redesign. It covers the major philosophical shifts, structural changes to the codebase, and the rationale behind each version's design decisions. For practical migration steps, see [Migration Guide](#8.2). For a chronological list of changes, see [Version History](#8.3).

---

## Historical Timeline

Agent OS has undergone three major architectural phases since its July 2025 release. Each phase represents a strategic response to the evolving AI coding tool landscape.

### Version Progression Diagram

```mermaid
timeline
    title Agent OS Version History
    section v1.x Era
        2025-07-21 : v1.0 Initial Release
                   : Full scaffolding workflow
                   : Core instructions for plan/spec/execute
        2025-07-29 : v1.1 Context Optimization
                   : Lite files for efficiency
                   : Language-specific code styles
        2025-07-29 : v1.2 Claude Code Subagents
                   : Specialized subagents (test-runner, git-workflow)
                   : Agent detection pattern
        2025-08-01 : v1.3 Pre-flight System
                   : Centralized agent detection
                   : Restructured instructions/core/ and instructions/meta/
        2025-08-17 : v1.4 Two-Tier Installation
                   : Base + Project installations
                   : Profile inheritance system
                   : config.yml introduction
    section v2.x Era
        2025-10-07 : v2.0 Dual Mode Architecture
                   : Multi-agent and single-agent modes
                   : Roles system introduced
                   : Verification workflows
        2025-10-21 : v2.1 Skills and Config Refactor
                   : Claude Code Skills support
                   : Retired roles system
                   : 6-phase development workflow
    section v3.x Era
        2026-01-20 : v3.0 Standards-Centric Redesign
                   : Retired implementation phases
                   : New commands (discover-standards, inject-standards)
                   : Simplified profile inheritance in config.yml
                   : Focus on standards management core strength
```

Sources: [CHANGELOG.md:1-485]()

---

## Architectural Evolution

### Installation Model Changes

The installation architecture evolved significantly across versions to support different use cases and team collaboration patterns.

```mermaid
graph TB
    subgraph "v1.0-v1.3: Single Installation"
        V1Home["~/.agent-os/"]
        V1Inst["instructions/"]
        V1Std["standards/"]
        V1Setup["setup.sh"]
        
        V1Home --> V1Inst
        V1Home --> V1Std
        V1Setup -->|creates| V1Home
    end
    
    subgraph "v1.4-v2.x: Two-Tier Model"
        V2Base["~/agent-os/<br/>(Base Installation)"]
        V2BaseInst["instructions/"]
        V2BaseStd["standards/"]
        V2BaseProf["profiles/"]
        V2BaseConf["config.yml"]
        V2BaseSetup["setup/base.sh"]
        
        V2Proj[".agent-os/<br/>(Project Installation)"]
        V2ProjInst[".agent-os/instructions/"]
        V2ProjStd[".agent-os/standards/"]
        V2ProjSetup["setup/project.sh"]
        
        V2Base --> V2BaseInst
        V2Base --> V2BaseStd
        V2Base --> V2BaseProf
        V2Base --> V2BaseConf
        V2BaseSetup -->|creates| V2Base
        
        V2ProjSetup -->|copies from| V2Base
        V2ProjSetup -->|creates| V2Proj
        V2Proj --> V2ProjInst
        V2Proj --> V2ProjStd
    end
    
    subgraph "v3.0: Standards-Focused Model"
        V3Base["~/agent-os/<br/>(Base Installation)"]
        V3BaseProf["profiles/"]
        V3BaseCmd["commands/"]
        V3BaseConf["config.yml<br/>(inheritance in config)"]
        V3BaseScripts["scripts/"]
        
        V3Proj[".agent-os/<br/>(Project Installation)"]
        V3ProjStd[".agent-os/standards/"]
        V3ProjIdx[".agent-os/standards/index.yml"]
        V3ProjProd[".agent-os/product/"]
        V3ProjSpecs[".agent-os/specs/"]
        V3ClaudeCmd[".claude/commands/agent-os/"]
        
        V3Base --> V3BaseProf
        V3Base --> V3BaseCmd
        V3Base --> V3BaseConf
        V3Base --> V3BaseScripts
        
        V3BaseScripts -->|project-install.sh| V3Proj
        V3Proj --> V3ProjStd
        V3Proj --> V3ProjIdx
        V3Proj --> V3ProjProd
        V3Proj --> V3ProjSpecs
        V3BaseCmd -.->|copied to| V3ClaudeCmd
    end
    
    style V1Home fill:#f9f9f9
    style V2Base fill:#f9f9f9
    style V2Proj fill:#e8f4f8
    style V3Base fill:#f9f9f9
    style V3Proj fill:#e8f4f8
```

**Key Changes:**

| Version | Installation Script | Base Location | Project Structure | Committable |
|---------|-------------------|---------------|-------------------|-------------|
| v1.0-v1.3 | `setup.sh` | `~/.agent-os/` | External references | No |
| v1.4-v2.x | `setup/base.sh`, `setup/project.sh` | `~/agent-os/` | `.agent-os/` self-contained | Yes |
| v3.0 | `scripts/base-install.sh`, `scripts/project-install.sh` | `~/agent-os/` | `.agent-os/` with `index.yml` | Yes |

Sources: [CHANGELOG.md:247-293](), [CHANGELOG.md:6-44]()

---

### Command Structure Evolution

The command structure reflects the strategic refocusing from full scaffolding to standards management.

```mermaid
graph LR
    subgraph "v1.x Commands (instruction files)"
        V1PlanProd["plan-product.md"]
        V1CreateSpec["create-spec.md"]
        V1ExecTasks["execute-tasks.md"]
        V1ExecTask["execute-task.md"]
        V1Analyze["analyze-product.md"]
    end
    
    subgraph "v2.x Commands (6 phases)"
        V2PlanProd["plan-product"]
        V2ShapeSpec["shape-spec"]
        V2WriteSpec["write-spec"]
        V2CreateTasks["create-tasks"]
        V2ImplTasks["implement-tasks"]
        V2OrchTasks["orchestrate-tasks"]
    end
    
    subgraph "v3.0 Commands (standards-focused)"
        V3PlanProd["/plan-product"]
        V3Discover["/discover-standards"]
        V3Index["/index-standards"]
        V3Inject["/inject-standards"]
        V3Shape["/shape-spec"]
    end
    
    V1CreateSpec -->|split into phases| V2ShapeSpec
    V1CreateSpec -->|split into phases| V2WriteSpec
    V1CreateSpec -->|split into phases| V2CreateTasks
    V1ExecTasks -->|split into phases| V2ImplTasks
    V1ExecTasks -->|split into phases| V2OrchTasks
    
    V2WriteSpec -.->|retired in v3.0| V3Shape
    V2CreateTasks -.->|retired in v3.0| Claude["Claude Plan Mode"]
    V2ImplTasks -.->|retired in v3.0| Models["Frontier Models"]
    V2OrchTasks -.->|retired in v3.0| Thinking["Extended Thinking"]
    
    V2PlanProd --> V3PlanProd
    V2ShapeSpec --> V3Shape
    
    style V2WriteSpec fill:#ffcccc
    style V2CreateTasks fill:#ffcccc
    style V2ImplTasks fill:#ffcccc
    style V2OrchTasks fill:#ffcccc
    style V3Discover fill:#ccffcc
    style V3Index fill:#ccffcc
    style V3Inject fill:#ccffcc
```

**Command File Locations:**

| Version | Command Files Location | Format | Integration |
|---------|----------------------|--------|-------------|
| v1.x | `instructions/*.md` | Instruction markdown | Direct file references |
| v2.x | `commands/` | Agent OS commands | `.claude/commands/agent-os/` |
| v3.0 | `commands/*.md` | Agent OS commands | `.claude/commands/agent-os/` |

Sources: [CHANGELOG.md:130-150](), [CHANGELOG.md:22-36]()

---

### Configuration Format Evolution

The `config.yml` structure changed significantly to support new architectural patterns.

```mermaid
graph TD
    subgraph "v1.4-v2.0: Initial Config"
        C1["config.yml"]
        C1V["version: 1.4.0"]
        C1Mode["claude_code_commands: true<br/>agent_os_commands: true"]
        C1Default["default_project_type: default"]
        C1Types["project_types:<br/>  rails: path/to/rails"]
        
        C1 --> C1V
        C1 --> C1Mode
        C1 --> C1Default
        C1 --> C1Types
    end
    
    subgraph "v2.1: Config Expansion"
        C2["config.yml"]
        C2V["version: 2.1.0"]
        C2Mode["claude_code_commands: true<br/>use_claude_code_subagents: true<br/>agent_os_commands: true"]
        C2Skills["standards_as_claude_code_skills: false"]
        C2Default["default_project_type: default"]
        C2Types["project_types:<br/>  rails: path/to/rails"]
        
        C2 --> C2V
        C2 --> C2Mode
        C2 --> C2Skills
        C2 --> C2Default
        C2 --> C2Types
    end
    
    subgraph "v3.0: Simplified Config"
        C3["config.yml"]
        C3V["version: 3.0"]
        C3Default["default_profile: default"]
        C3Profiles["profiles/<br/>  default/<br/>  rails/"]
        C3Inherit["Profile inheritance<br/>defined in config.yml<br/>not separate files"]
        
        C3 --> C3V
        C3 --> C3Default
        C3 --> C3Profiles
        C3 --> C3Inherit
    end
    
    C1Types -.->|renamed| C3Profiles
    C2Skills -.->|retired| C3Inject["/inject-standards<br/>replaces Skills"]
```

**v1.4-v2.x config.yml:**
```yaml
version: 2.1.0
claude_code_commands: true
use_claude_code_subagents: true
agent_os_commands: true
standards_as_claude_code_skills: false
default_project_type: default
project_types:
  rails: ~/agent-os/project-types/rails
```

**v3.0 config.yml:**
```yaml
version: 3.0
default_profile: default
profiles:
  default:
    path: profiles/default
  rails:
    path: profiles/rails
    inherits_from: default
```

Sources: [CHANGELOG.md:34-35](), [CHANGELOG.md:96-111]()

---

## Major Version Transitions

### v1.x Era: Full Scaffolding (July-August 2025)

The v1.x series provided complete end-to-end workflows from product planning through implementation.

#### Core Philosophy
Agent OS v1.x attempted to scaffold every phase of development, including spec writing, task breakdown, and implementation orchestration. This approach was valid when AI tools lacked built-in planning and execution capabilities.

#### Key Files and Structures

```mermaid
graph TD
    subgraph "v1.x File Structure"
        Instructions["instructions/"]
        InstructCore["instructions/core/"]
        InstructMeta["instructions/meta/"]
        
        Standards["standards/"]
        StdCodeStyle["standards/code-style.md"]
        StdBestPrac["standards/best-practices.md"]
        StdTechStack["standards/tech-stack.md"]
        
        Product[".agent-os/product/"]
        ProdMission["mission.md / mission-lite.md"]
        ProdRoadmap["roadmap.md"]
        ProdDecisions["decisions.md"]
        
        Specs[".agent-os/specs/"]
        SpecFolder["spec-001-feature-name/"]
        SpecReq["requirements.md"]
        SpecMd["spec.md / spec-lite.md"]
        SpecTasks["tasks.md"]
        
        Instructions --> InstructCore
        Instructions --> InstructMeta
        InstructCore --> PlanProd["plan-product.md"]
        InstructCore --> CreateSpec["create-spec.md"]
        InstructCore --> ExecTasks["execute-tasks.md"]
        InstructCore --> ExecTask["execute-task.md"]
        InstructMeta --> PreFlight["pre-flight.md"]
        
        Standards --> StdCodeStyle
        Standards --> StdBestPrac
        Standards --> StdTechStack
        
        Product --> ProdMission
        Product --> ProdRoadmap
        Product --> ProdDecisions
        
        Specs --> SpecFolder
        SpecFolder --> SpecReq
        SpecFolder --> SpecMd
        SpecFolder --> SpecTasks
    end
```

#### Notable v1.x Features

**Context Optimization (v1.1):**
- Introduced `-lite.md` files to reduce token usage
- Added conditional loading blocks in instructions
- [CHANGELOG.md:419-452]()

**Claude Code Subagents (v1.2):**
- `test-runner.md` agent for test execution
- `git-workflow.md` agent for git operations
- `context-fetcher.md` agent for file loading
- `file-creator.md` agent for file creation
- [CHANGELOG.md:382-413]()

**Pre-flight System (v1.3):**
- Centralized agent detection in `instructions/meta/pre-flight.md`
- Eliminated redundant agent checks across instruction files
- [CHANGELOG.md:356-380]()

**Two-Tier Installation (v1.4):**
- Split into base installation (`~/agent-os/`) and project installation (`.agent-os/`)
- Introduced `config.yml` for version tracking
- Project types system for different standards sets
- Self-contained project installations committable to version control
- [CHANGELOG.md:247-335]()

Sources: [CHANGELOG.md:454-484](), [CHANGELOG.md:356-452]()

---

### v2.x Era: Dual Mode Architecture (October 2025)

Version 2.x introduced dual mode support to accommodate both multi-agent tools (Claude Code) and single-agent tools (Cursor, other IDEs).

#### Architectural Shift

```mermaid
graph TB
    subgraph "v2.0 Dual Mode System"
        Config["config.yml"]
        
        MultiAgent["Multi-Agent Mode"]
        SingleAgent["Single-Agent Mode"]
        
        ClaudeCode["Claude Code<br/>(with subagents)"]
        Cursor["Cursor"]
        Other["Other AI Tools"]
        
        Roles["roles/<br/>implementers.yml<br/>verifiers.yml"]
        
        Verification["Verification Workflows"]
        SpecVerify["Spec verification"]
        TaskVerify["Task verification"]
        PostVerify["Post-execution verification"]
        
        Config -->|claude_code_commands: true| MultiAgent
        Config -->|agent_os_commands: true| SingleAgent
        
        MultiAgent --> ClaudeCode
        MultiAgent --> Roles
        
        SingleAgent --> Cursor
        SingleAgent --> Other
        
        MultiAgent --> Verification
        Verification --> SpecVerify
        Verification --> TaskVerify
        Verification --> PostVerify
    end
    
    subgraph "v2.1 Refinements"
        Config21["config.yml"]
        
        NoModes["No mode subfolders"]
        Skills["Claude Code Skills"]
        SkillsOpt["standards_as_claude_code_skills: true"]
        SubagentOpt["use_claude_code_subagents: true/false"]
        
        SixPhases["6 Development Phases"]
        Phase1["plan-product"]
        Phase2["shape-spec"]
        Phase3["write-spec"]
        Phase4["create-tasks"]
        Phase5["implement-tasks"]
        Phase6["orchestrate-tasks"]
        
        Config21 --> NoModes
        Config21 --> SkillsOpt
        Config21 --> SubagentOpt
        Config21 --> Skills
        
        NoModes --> SixPhases
        SixPhases --> Phase1
        SixPhases --> Phase2
        SixPhases --> Phase3
        SixPhases --> Phase4
        SixPhases --> Phase5
        SixPhases --> Phase6
    end
    
    Roles -.->|retired in v2.1| Phase6
```

#### Key v2.x Changes

**v2.0 Dual Mode (October 7, 2025):**
- Introduced multi-agent and single-agent modes
- Added roles system (`roles/implementers.yml`, `roles/verifiers.yml`)
- Comprehensive verification workflows at spec, task, and completion levels
- [CHANGELOG.md:195-208]()

**v2.1 Refinements (October 21, 2025):**
- Replaced mode-based folder structure with flexible config options
- Added Claude Code Skills support via `standards_as_claude_code_skills` config
- Introduced `improve-skills` command for optimizing skill descriptions
- Retired roles system in favor of orchestrate-tasks phase
- Removed verification bloat (spec verification, task documentation, specialized verifiers)
- Expanded from 4 to 6 development phases for granular workflow control
- [CHANGELOG.md:46-158]()

**Configuration Evolution:**

| Config Option | Purpose | Version |
|--------------|---------|---------|
| `claude_code_commands` | Enable Claude Code command installation | v2.0+ |
| `agent_os_commands` | Enable Agent OS command installation | v2.0+ |
| `use_claude_code_subagents` | Enable/disable subagent delegation | v2.1+ |
| `standards_as_claude_code_skills` | Convert standards to Claude Skills | v2.1+ |

Sources: [CHANGELOG.md:54-158]()

---

### v3.0: Standards-Centric Focus (January 2026)

Version 3.0 represents a fundamental strategic pivot, retiring implementation phases and refocusing entirely on standards management.

#### Philosophical Shift

By early 2026, AI coding tools had evolved significantly:
- **Claude Code Plan Mode** handles spec writing better than scaffolded workflows
- **Extended thinking** enables agents to break down complex tasks autonomously  
- **Frontier models** manage implementation and orchestration without external frameworks

Agent OS v3.0 acknowledges these improvements and focuses on what the framework does uniquely well: discovering, managing, and intelligently injecting project standards.

#### New Standards-Centric Commands

```mermaid
graph LR
    subgraph "v3.0 Command Set"
        Discover["/discover-standards"]
        Index["/index-standards"]
        Inject["/inject-standards"]
        Shape["/shape-spec"]
        Plan["/plan-product"]
        
        Codebase["Existing Codebase"]
        IndexYml["index.yml"]
        Standards["standards/*.md"]
        PlanMode["Claude Plan Mode"]
        Context["Any AI Context"]
        
        Codebase -->|analyzes| Discover
        Discover -->|creates| Standards
        Standards -->|catalogs| Index
        Index -->|generates| IndexYml
        
        IndexYml -->|queries| Inject
        Standards -->|reads| Inject
        Inject -->|enhances| PlanMode
        Inject -->|injects into| Context
        
        Shape -->|uses| Inject
        Shape -->|enhances| PlanMode
    end
    
    style Discover fill:#e8f4e8
    style Index fill:#e8f4e8
    style Inject fill:#e8f4e8
```

**File Locations:**

| Command | File Path | Purpose |
|---------|-----------|---------|
| `/discover-standards` | `commands/discover-standards.md` | Extract patterns from codebase |
| `/index-standards` | `commands/index-standards.md` | Rebuild `standards/index.yml` catalog |
| `/inject-standards` | `commands/inject-standards.md` | Inject standards into any context |
| `/shape-spec` | `commands/shape-spec.md` | Enhance Plan Mode with standards |
| `/plan-product` | `commands/plan-product.md` | Create product documentation |

#### Retired Components

**Removed in v3.0:**

| Component | v2.x Location | Reason for Removal |
|-----------|--------------|-------------------|
| `/write-spec` | `commands/write-spec.md` | Plan Mode handles spec writing |
| `/create-tasks` | `commands/create-tasks.md` | Plan Mode automatically creates todos |
| `/implement-tasks` | `commands/implement-tasks.md` | Frontier models handle implementation |
| `/orchestrate-tasks` | `commands/orchestrate-tasks.md` | Extended thinking manages orchestration |
| Roles system | `roles/*.yml` | Unnecessary with modern AI capabilities |
| Claude Code Skills config | `config.yml` | Replaced by `/inject-standards` |
| Multi-agent mode configs | `config.yml` | Simplified to profile-based system |

#### Profile Inheritance Simplification

**v2.x Profile Structure:**
```
profiles/
  default/
    standards/
    profile.yml (inherits_from: ...)
  rails/
    standards/
    profile.yml (inherits_from: default)
```

**v3.0 Profile Structure:**
```
profiles/
  default/
    standards/
  rails/
    standards/

config.yml:
  profiles:
    rails:
      inherits_from: default
```

Profile inheritance moved from individual `profile.yml` files into the main `config.yml`, reducing file count and centralizing configuration.

Sources: [CHANGELOG.md:6-44]()

---

## Breaking Changes Across Versions

### Installation Script Changes

```mermaid
graph TD
    subgraph "v1.x Installation"
        V1Setup["setup.sh"]
        V1CC["setup-claude-code.sh"]
        V1Cursor["setup-cursor.sh"]
        V1Home["~/.agent-os/"]
        
        V1Setup -->|creates| V1Home
        V1CC -->|adds Claude Code commands| V1Home
        V1Cursor -->|adds Cursor rules| V1Home
    end
    
    subgraph "v1.4-v2.x Installation"
        V2Base["setup/base.sh"]
        V2Proj["setup/project.sh"]
        V2Common["common-functions.sh"]
        V2BaseDir["~/agent-os/"]
        V2ProjDir[".agent-os/"]
        
        V2Base -->|creates| V2BaseDir
        V2Base -->|uses| V2Common
        V2Proj -->|creates| V2ProjDir
        V2Proj -->|uses| V2Common
        V2Proj -->|copies from| V2BaseDir
    end
    
    subgraph "v3.0 Installation"
        V3BaseInstall["scripts/base-install.sh"]
        V3ProjInstall["scripts/project-install.sh"]
        V3Common["scripts/common-functions.sh"]
        V3BaseDir["~/agent-os/"]
        V3ProjDir[".agent-os/"]
        
        V3BaseInstall -->|creates| V3BaseDir
        V3BaseInstall -->|uses| V3Common
        V3ProjInstall -->|creates| V3ProjDir
        V3ProjInstall -->|uses| V3Common
        V3ProjInstall -->|resolves profiles| V3Common
    end
    
    V1Setup -.->|replaced by| V2Base
    V1CC -.->|replaced by| V2Base
    V1Cursor -.->|replaced by| V2Base
    
    V2Base -.->|renamed to| V3BaseInstall
    V2Proj -.->|renamed to| V3ProjInstall
```

**Installation Command Evolution:**

| Version | Base Install | Project Install |
|---------|-------------|-----------------|
| v1.0-v1.3 | `curl ... \| bash` → `~/.agent-os/` | N/A (external references) |
| v1.4-v2.x | `curl ... setup/base.sh` → `~/agent-os/` | `~/agent-os/setup/project.sh` |
| v3.0 | `curl ... scripts/base-install.sh` → `~/agent-os/` | `~/agent-os/scripts/project-install.sh` |

Sources: [CHANGELOG.md:313-320](), [CHANGELOG.md:265-293]()

---

### Command Name Changes

Breaking changes in command naming and invocation across versions.

| v1.x Instruction | v2.x Command | v3.0 Command | Status |
|-----------------|-------------|--------------|--------|
| `plan-product.md` | `/plan-product` | `/plan-product` | Maintained |
| `create-spec.md` | `/shape-spec` + `/write-spec` + `/create-tasks` | `/shape-spec` | Simplified |
| `execute-tasks.md` | `/implement-tasks` + `/orchestrate-tasks` | N/A | Retired |
| `execute-task.md` | N/A | N/A | Retired |
| `analyze-product.md` | N/A | N/A | Retired |
| N/A | N/A | `/discover-standards` | New |
| N/A | N/A | `/index-standards` | New |
| N/A | N/A | `/inject-standards` | New |
| N/A | `/improve-skills` | N/A | Retired |

Sources: [CHANGELOG.md:67-73](), [CHANGELOG.md:24-26]()

---

### Directory Structure Changes

The project directory structure evolved to support new features and eliminate unused components.

```mermaid
graph TD
    subgraph "v1.x Structure"
        V1AOS[".agent-os/"]
        V1Prod["product/<br/>mission.md<br/>mission-lite.md<br/>roadmap.md<br/>decisions.md<br/>tech-stack.md"]
        V1Specs["specs/<br/>spec-NNN-name/<br/>  requirements.md<br/>  spec.md<br/>  spec-lite.md<br/>  tasks.md"]
        
        V1AOS --> V1Prod
        V1AOS --> V1Specs
    end
    
    subgraph "v2.x Structure"
        V2AOS[".agent-os/"]
        V2Inst["instructions/<br/>(copied from base)"]
        V2Std["standards/<br/>(copied from base)"]
        V2Prod["product/<br/>mission.md<br/>roadmap.md<br/>decisions.md<br/>tech-stack.md"]
        V2Specs["specs/<br/>spec-NNN-name/<br/>  requirements.md<br/>  spec.md<br/>  tasks.md<br/>  verification/"]
        V2Roles["roles/<br/>implementers.yml<br/>verifiers.yml"]
        V2Cmd["commands/<br/>(Agent OS commands)"]
        
        V2AOS --> V2Inst
        V2AOS --> V2Std
        V2AOS --> V2Prod
        V2AOS --> V2Specs
        V2AOS --> V2Roles
        V2AOS --> V2Cmd
    end
    
    subgraph "v3.0 Structure"
        V3AOS[".agent-os/"]
        V3Std["standards/<br/>*.md<br/>subdirs/*.md<br/>index.yml"]
        V3Prod["product/<br/>mission.md<br/>roadmap.md<br/>tech-stack.md"]
        V3Specs["specs/<br/>spec-NNN-name/<br/>  (Plan Mode output)"]
        
        V3AOS --> V3Std
        V3AOS --> V3Prod
        V3AOS --> V3Specs
    end
    
    V1Prod -.->|decisions.md removed| V2Prod
    V2Inst -.->|removed (no instructions)| V3AOS
    V2Roles -.->|removed| V3AOS
    V2Cmd -.->|moved to .claude/commands| V3Claude[".claude/commands/agent-os/"]
    V2Std -.->|added index.yml| V3Std
```

**Removed Directories:**

| Directory | Version Removed | Reason |
|-----------|----------------|--------|
| `.agent-os/instructions/` | v3.0 | Commands moved to `.claude/commands/agent-os/` |
| `.agent-os/roles/` | v2.1 → v3.0 | Roles system retired |
| `.agent-os/specs/*/verification/` | v2.1 | Verification bloat removed |
| `.agent-os/product/decisions.md` | v1.4.1 | Replaced with recaps |

**Added Files:**

| File | Version Added | Purpose |
|------|--------------|---------|
| `.agent-os/standards/index.yml` | v3.0 | Automatic detection rules for standards |
| `.agent-os/product/recaps.md` | v1.4.1 | Implementation summaries |

Sources: [CHANGELOG.md:222-228](), [CHANGELOG.md:120-127]()

---

## Configuration Migration Patterns

### config.yml Schema Evolution

The configuration file structure changed significantly to support new features while simplifying others.

**v1.4 Schema:**
```yaml
version: 1.4.0
claude_code: true
cursor: true
default_project_type: default
project_types:
  rails:
    path: ~/agent-os/project-types/rails
    inherits_from: default
```

**v2.1 Schema:**
```yaml
version: 2.1.0
claude_code_commands: true
use_claude_code_subagents: true
agent_os_commands: true
standards_as_claude_code_skills: false
default_project_type: default
project_types:
  default:
    path: ~/agent-os/profiles/default
  rails:
    path: ~/agent-os/profiles/rails
    inherits_from: default
```

**v3.0 Schema:**
```yaml
version: 3.0
default_profile: default
```

Note: Profile inheritance in v3.0 is defined in the main `config.yml` rather than in individual profile files.

### Common Migration Tasks

When migrating between major versions, certain file operations are consistently required:

1. **Backup custom standards:** Always preserve `.agent-os/standards/` customizations
2. **Backup product docs:** Preserve `.agent-os/product/` content (format stays compatible)
3. **Remove deprecated files:** Clean up old command files and directory structures
4. **Regenerate index:** Run `/index-standards` after migration to rebuild `index.yml`
5. **Update base installation:** Pull latest from repository or re-run base install script

Sources: [CHANGELOG.md:296-335](), [CHANGELOG.md:34-35]()

---

This page provides the technical foundation for understanding Agent OS's evolution. For step-by-step migration instructions, see [Migration Guide](#8.2). For a complete chronological changelog, see [Version History](#8.3).

---

