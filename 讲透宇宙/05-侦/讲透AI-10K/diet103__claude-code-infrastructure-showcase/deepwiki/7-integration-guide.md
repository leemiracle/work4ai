<!-- source: DeepWiki mcp.deepwiki.com · repo diet103/claude-code-infrastructure-showcase · page 7 Integration Guide · fetched 2026-11-19 -->

# Integration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CLAUDE_INTEGRATION_GUIDE.md](CLAUDE_INTEGRATION_GUIDE.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



**Purpose:** This document provides the complete integration workflow for adding Claude Code Infrastructure components to your project. It covers the recommended 30-minute phased setup, tech stack compatibility verification, and adaptation strategies for different frameworks.

**Scope:** This guide focuses on the practical integration process. For component-specific documentation, see:
- Auto-activation system internals: [Auto-Activation Pipeline](#2.1)
- Individual hook implementations: [Hooks System](#3)
- Skill structure and content: [Skills System](#4)
- Standalone agents: [Agents System](#5)

---

## Integration Overview

The integration process follows a phased approach that prioritizes essential functionality first, then adds optional enhancements. The goal is to establish working auto-activation within 30 minutes.

### Four-Phase Integration Model

```mermaid
graph LR
    Start["New Project"] --> Phase1["Phase 1:<br/>Essential Hooks<br/>(15 min)"]
    Phase1 --> Phase2["Phase 2:<br/>First Skill<br/>(10 min)"]
    Phase2 --> Phase3["Phase 3:<br/>Verification<br/>(5 min)"]
    Phase3 --> Decision{"Works?"}
    Decision -->|"Yes"| Phase4["Phase 4:<br/>Optional<br/>Components"]
    Decision -->|"No"| Troubleshoot["Troubleshoot"]
    Troubleshoot --> Phase3
    Phase4 --> Complete["Integrated<br/>System"]
```

**Integration Decision Points**

| Phase | Required | Output | Can Skip If... |
|-------|----------|--------|----------------|
| Phase 1 | ✅ Essential | Auto-activation enabled | Never - this is the foundation |
| Phase 2 | ✅ Essential | One working skill | Never - need at least one skill |
| Phase 3 | ✅ Essential | Verified functionality | Never - must validate |
| Phase 4 | ⚠️ Optional | Enhanced features | Simple project, basic needs met |

**Sources:** [README.md:264-290](), [CLAUDE_INTEGRATION_GUIDE.md:76-87]()

---

## Phase 1: Essential Hooks Setup (15 Minutes)

Essential hooks enable the auto-activation system. These two hooks work universally across all project structures with zero customization required.

### Components to Install

```mermaid
graph TB
    subgraph "Essential Hooks Installation"
        SAP["skill-activation-prompt.sh<br/>+ skill-activation-prompt.ts"]
        PTU["post-tool-use-tracker.sh"]
        Settings["settings.json<br/>(UserPromptSubmit + PostToolUse)"]
        Deps["node_modules/<br/>(if TypeScript hook used)"]
        
        SAP --> Settings
        PTU --> Settings
        SAP -.->|"requires"| Deps
    end
    
    subgraph "Event Mappings"
        UserPrompt["UserPromptSubmit event"] --> SAP
        PostTool["PostToolUse event<br/>(Edit|MultiEdit|Write)"] --> PTU
    end
```

**Sources:** [README.md:159-171](), [CLAUDE_INTEGRATION_GUIDE.md:351-432]()

### Step-by-Step Installation

#### 1. Copy Hook Files

Copy both essential hook files to your project:

```bash
# Copy skill-activation-prompt hook (shell + TypeScript)
cp .claude/hooks/skill-activation-prompt.sh $CLAUDE_PROJECT_DIR/.claude/hooks/
cp .claude/hooks/skill-activation-prompt.ts $CLAUDE_PROJECT_DIR/.claude/hooks/

# Copy post-tool-use-tracker hook
cp .claude/hooks/post-tool-use-tracker.sh $CLAUDE_PROJECT_DIR/.claude/hooks/

# Make executable
chmod +x $CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.sh
chmod +x $CLAUDE_PROJECT_DIR/.claude/hooks/post-tool-use-tracker.sh
```

**File References:**
- [.claude/hooks/skill-activation-prompt.sh]()
- [.claude/hooks/skill-activation-prompt.ts]()
- [.claude/hooks/post-tool-use-tracker.sh]()

#### 2. Install Dependencies

If the TypeScript hook is present, install its dependencies:

```bash
# Copy package.json if it exists
cp .claude/hooks/package.json $CLAUDE_PROJECT_DIR/.claude/hooks/

# Install dependencies
cd $CLAUDE_PROJECT_DIR/.claude/hooks && npm install
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:369-375]()

#### 3. Configure settings.json

Add hook configurations to `settings.json`. If the file doesn't exist, create it. If it exists, merge these sections with your existing configuration.

**settings.json Hook Configuration:**

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.sh"
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Edit|MultiEdit|Write",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/post-tool-use-tracker.sh"
          }
        ]
      }
    ]
  }
}
```

**Configuration Keys:**
- `hooks.UserPromptSubmit[]` - Triggered when user submits a prompt
- `hooks.PostToolUse[]` - Triggered after file edit operations
- `matcher: "Edit|MultiEdit|Write"` - Regex pattern matching tool names

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:378-429]()

### Why These Hooks Are Essential

**skill-activation-prompt Hook Behavior:**

```mermaid
sequenceDiagram
    participant User
    participant Hook as "skill-activation-prompt.sh/.ts"
    participant Rules as "skill-rules.json"
    participant Claude
    
    User->>Claude: "Submit prompt"
    Claude->>Hook: "UserPromptSubmit event"
    Hook->>Rules: "Read skill patterns"
    Hook->>Hook: "Parse prompt + file context"
    Hook->>Hook: "Match patterns"
    Hook->>Claude: "Inject skill suggestions"
    Claude->>User: "Display suggested skills"
```

**post-tool-use-tracker Hook Behavior:**

```mermaid
sequenceDiagram
    participant Claude
    participant Hook as "post-tool-use-tracker.sh"
    participant Cache as ".claude/tsc-cache/*"
    participant Rules as "skill-rules.json"
    
    Claude->>Hook: "PostToolUse: Edit file"
    Hook->>Hook: "detect_repo() function"
    Hook->>Hook: "get_build_command()"
    Hook->>Cache: "Write session data"
    Hook->>Rules: "Check pathPatterns"
    Hook->>Claude: "Trigger skill if matched"
```

**Sources:** [README.md:204-213](), [CLAUDE_INTEGRATION_GUIDE.md:353-432]()

---

## Phase 2: First Skill Integration (10 Minutes)

After essential hooks are installed, add one skill that matches your primary development work.

### Skill Selection Decision Tree

```mermaid
graph TD
    Start["Choose First Skill"] --> Question1{"Primary<br/>development<br/>work?"}
    
    Question1 -->|"Backend API"| Backend{"Tech stack?"}
    Question1 -->|"Frontend UI"| Frontend{"Tech stack?"}
    Question1 -->|"Creating skills"| SkillDev["skill-developer"]
    Question1 -->|"API testing"| RouteTester["route-tester"]
    Question1 -->|"Error monitoring"| ErrorTrack["error-tracking"]
    
    Backend -->|"Express + Prisma"| BackendDirect["Copy backend-dev-guidelines"]
    Backend -->|"Different stack"| BackendAdapt["Adapt backend-dev-guidelines<br/>OR extract patterns"]
    
    Frontend -->|"React + MUI v7"| FrontendDirect["Copy frontend-dev-guidelines"]
    Frontend -->|"Different stack"| FrontendAdapt["Adapt frontend-dev-guidelines<br/>OR extract patterns"]
```

**Skill Directory Structure:**

```
.claude/skills/
├── backend-dev-guidelines/
│   ├── SKILL.md                    # Main file (304 lines)
│   └── resources/
│       ├── architecture-overview.md
│       ├── async-and-errors.md
│       ├── database-patterns.md
│       └── ... (12 resource files total)
├── frontend-dev-guidelines/
│   ├── SKILL.md                    # Main file (398 lines)
│   └── resources/
│       └── ... (11 resource files)
└── skill-rules.json                # Activation configuration
```

**Sources:** [README.md:144-156](), [CLAUDE_INTEGRATION_GUIDE.md:90-220]()

### Step-by-Step Skill Integration

#### 1. Copy Skill Directory

```bash
# Example: Copying backend-dev-guidelines
cp -r .claude/skills/backend-dev-guidelines $CLAUDE_PROJECT_DIR/.claude/skills/
```

#### 2. Create or Update skill-rules.json

The `skill-rules.json` file defines when skills activate. Each skill has two trigger types: file-based (`pathPatterns`) and prompt-based (`keywords`).

**skill-rules.json Structure:**

```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "src/**/*.ts",
        "backend/**/*.ts"
      ]
    },
    "promptKeywords": {
      "keywords": [
        "controller",
        "service",
        "repository",
        "API",
        "endpoint",
        "route",
        "prisma",
        "database"
      ]
    }
  }
}
```

**Configuration Fields:**

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `fileTriggers.pathPatterns[]` | Glob patterns | Match file paths for auto-activation | `"src/**/*.ts"` |
| `promptKeywords.keywords[]` | String array | Match prompt content | `"controller"`, `"API"` |

**Sources:** [README.md:204-213](), [CLAUDE_INTEGRATION_GUIDE.md:110-183]()

#### 3. Customize Path Patterns for Project Structure

**Critical:** Update `pathPatterns` to match your actual project structure. The example patterns may not match your layout.

**Pattern Customization by Project Type:**

```mermaid
graph TB
    ProjectType["Determine Project Type"]
    
    ProjectType --> Monorepo["Monorepo<br/>(multiple packages/apps)"]
    ProjectType --> Single["Single Application"]
    ProjectType --> MultiService["Multi-Service<br/>(independent services)"]
    
    Monorepo --> MonoPattern["pathPatterns:<br/>packages/*/src/**/*.ts<br/>apps/*/src/**/*.tsx"]
    Single --> SinglePattern["pathPatterns:<br/>src/**/*.ts<br/>backend/**/*.ts"]
    MultiService --> ServicePattern["pathPatterns:<br/>services/api/**/*.ts<br/>services/auth/**/*.ts"]
```

**Example Configurations:**

| Project Type | Directory Structure | pathPatterns Example |
|--------------|---------------------|---------------------|
| Yarn Workspaces | `packages/api/`, `packages/web/` | `["packages/*/src/**/*.ts"]` |
| Nx Monorepo | `apps/api/`, `libs/shared/` | `["apps/*/src/**/*.ts", "libs/*/src/**/*.ts"]` |
| Single Backend | `src/api/`, `src/services/` | `["src/**/*.ts"]` |
| Multi-Service | `email-service/`, `user-service/` | `["*-service/src/**/*.ts"]` |
| Generic (safe) | Unknown structure | `["**/*.ts", "src/**/*.ts"]` |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:128-169](), [CLAUDE_INTEGRATION_GUIDE.md:552-595]()

---

## Phase 3: Verification (5 Minutes)

Validate that the integration works correctly before proceeding.

### Verification Checklist

**File System Checks:**

```bash
# 1. Verify hooks are executable
ls -la $CLAUDE_PROJECT_DIR/.claude/hooks/*.sh
# Expected output: -rwxr-xr-x permissions

# 2. Verify skill directory exists
ls -la $CLAUDE_PROJECT_DIR/.claude/skills/[skill-name]/

# 3. Validate skill-rules.json syntax
cat $CLAUDE_PROJECT_DIR/.claude/skills/skill-rules.json | jq .
# Should parse without errors

# 4. Validate settings.json syntax
cat $CLAUDE_PROJECT_DIR/.claude/settings.json | jq .
# Should parse without errors

# 5. Check hook dependencies (if applicable)
ls $CLAUDE_PROJECT_DIR/.claude/hooks/node_modules/
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:627-648]()

### Functional Testing

**Test File-Based Activation:**

```mermaid
sequenceDiagram
    participant User
    participant File as "Matching File<br/>(e.g., src/api/users.ts)"
    participant PTU as "post-tool-use-tracker.sh"
    participant Rules as "skill-rules.json"
    participant Skill as "Skill SKILL.md"
    
    User->>File: "Edit file"
    File->>PTU: "PostToolUse event"
    PTU->>Rules: "Match pathPatterns"
    Rules->>Skill: "Pattern matches"
    Skill->>User: "Skill activates automatically"
```

**Test Steps:**
1. Edit a file in a path matching your `pathPatterns`
2. Observe skill activation in Claude's interface
3. If skill doesn't activate, check path pattern matching

**Test Prompt-Based Activation:**

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant SAP as "skill-activation-prompt"
    participant Rules as "skill-rules.json"
    participant Skill
    
    User->>Claude: "How do I structure an API endpoint?"
    Claude->>SAP: "UserPromptSubmit event"
    SAP->>Rules: "Match keywords: 'API', 'endpoint'"
    Rules->>Skill: "Keywords match"
    Skill->>Claude: "Suggest skill"
    Claude->>User: "I can help with backend-dev-guidelines"
```

**Test Steps:**
1. Ask a question using keywords from `promptKeywords.keywords[]`
2. Observe skill suggestion
3. If skill doesn't suggest, check keyword matching

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:649-653]()

### Common Integration Issues

| Symptom | Likely Cause | Fix |
|---------|--------------|-----|
| Hook doesn't run | Not executable | `chmod +x .claude/hooks/*.sh` |
| Skill doesn't activate on file edit | Path pattern mismatch | Update `pathPatterns` in skill-rules.json |
| Skill doesn't suggest on prompt | Keyword mismatch | Add relevant keywords to `promptKeywords.keywords[]` |
| JSON parse error | Invalid JSON syntax | Run `jq .` to identify syntax errors |
| TypeScript hook fails | Missing dependencies | Run `npm install` in `.claude/hooks/` |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:656-681]()

---

## Phase 4: Optional Components

After verifying essential functionality, optionally add advanced components based on project needs.

### Optional Component Categories

```mermaid
graph TB
    Optional["Phase 4: Optional Components"]
    
    Optional --> MoreSkills["Additional Skills"]
    Optional --> Agents["Standalone Agents"]
    Optional --> Commands["Slash Commands"]
    Optional --> StopHooks["Stop Hooks<br/>(⚠️ Advanced)"]
    
    MoreSkills --> MS1["frontend-dev-guidelines"]
    MoreSkills --> MS2["route-tester"]
    MoreSkills --> MS3["error-tracking"]
    MoreSkills --> MS4["skill-developer"]
    
    Agents --> A1["auto-error-resolver"]
    Agents --> A2["code-architecture-reviewer"]
    Agents --> A3["auth-route-tester"]
    
    Commands --> C1["/dev-docs"]
    Commands --> C2["/dev-docs-update"]
    Commands --> C3["/route-research-for-testing"]
    
    StopHooks --> SH1["tsc-check.sh<br/>(TypeScript validation)"]
    StopHooks --> SH2["trigger-build-resolver.sh<br/>(Build orchestration)"]
```

**Sources:** [README.md:285-289](), [CLAUDE_INTEGRATION_GUIDE.md:483-548]()

### Adding Additional Skills

Follow the same process as Phase 2:
1. Copy skill directory
2. Add entry to skill-rules.json
3. Customize pathPatterns
4. Test activation

**Skill-rules.json with Multiple Skills:**

```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": ["src/api/**/*.ts"]
    },
    "promptKeywords": {
      "keywords": ["controller", "service", "API"]
    }
  },
  "frontend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": ["src/components/**/*.tsx"]
    },
    "promptKeywords": {
      "keywords": ["component", "React", "MUI"]
    }
  }
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:113-127]()

### Adding Agents

Agents are standalone and require no configuration:

```bash
# Copy agent file
cp .claude/agents/auto-error-resolver.md $CLAUDE_PROJECT_DIR/.claude/agents/
```

Agents work immediately without integration with the hook system. Invoke via the Task tool with `subagent_type: "[agent-name]"`.

**Available Agents:**
- `auto-error-resolver` - Fix TypeScript errors automatically
- `code-architecture-reviewer` - Review architectural consistency
- `auth-route-tester` - Test authenticated endpoints
- `frontend-error-fixer` - Debug frontend errors
- Additional agents in [.claude/agents/]()

**Sources:** [README.md:173-190](), [CLAUDE_INTEGRATION_GUIDE.md:483-525]()

### Adding Slash Commands

```bash
# Copy command file
cp .claude/commands/dev-docs.md $CLAUDE_PROJECT_DIR/.claude/commands/
```

Commands may reference default paths. Update path references to match your project:
- Default: `dev/active/[task-name]/`
- Update to your preferred documentation location

**Sources:** [README.md:192-198](), [CLAUDE_INTEGRATION_GUIDE.md:527-548]()

### Stop Hooks (Advanced - Use Cautiously)

**Warning:** Stop hooks are optional and require heavy customization. Only add if you have a multi-service monorepo and need automated validation.

#### tsc-check.sh

Runs TypeScript validation on Stop event. Blocks Stop if errors found.

**Customization Required:**
- Update `detect_repo()` function with your service names
- Update `get_tsc_command()` for your project structure
- Test manually before adding to settings.json

**Example Customization in tsc-check.sh:**

```bash
# Original (line ~30-40 in tsc-check.sh)
case "$repo" in
    email|exports|form|frontend|projects|uploads|users|utilities|events|database)
        echo "$repo"
        return 0
        ;;
esac

# Customize to your services
case "$repo" in
    api|web|auth|payments|notifications)  # Your service names
        echo "$repo"
        return 0
        ;;
esac
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:435-480]()

#### trigger-build-resolver.sh

Orchestrates build checks across multiple services. Invokes `auto-error-resolver` agent if errors found.

**Customization Required:**
- Update service list to match your monorepo
- Update build command patterns
- Configure agent invocation paths

**When to Skip Stop Hooks:**
- Single-service projects (overkill)
- Different build systems (requires rewrite)
- Non-TypeScript projects (tsc-check irrelevant)

**Sources:** [README.md:163-167](), [CLAUDE_INTEGRATION_GUIDE.md:435-480]()

---

## Tech Stack Adaptation Strategies

When your tech stack differs from skill requirements, choose from three adaptation strategies.

### Skill Tech Stack Requirements

**Tech-Specific Skills:**

| Skill | Required Tech Stack |
|-------|---------------------|
| `backend-dev-guidelines` | Node.js, Express, TypeScript, Prisma, Sentry |
| `frontend-dev-guidelines` | React 18+, MUI v7, TanStack Query, TanStack Router, TypeScript |
| `route-tester` | JWT cookie-based authentication (framework-agnostic) |
| `error-tracking` | Sentry (works with most backends) |

**Tech-Agnostic Skills:**

| Skill | Requirements |
|-------|--------------|
| `skill-developer` | None - meta-skill works for any tech stack |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:20-73]()

### Adaptation Decision Tree

```mermaid
graph TD
    Start["Skill Required Tech<br/>vs Your Tech"] --> Match{"Tech stack<br/>matches?"}
    
    Match -->|"Yes"| CopyDirect["Option 0:<br/>Copy Directly"]
    Match -->|"No"| Similar{"Conceptually<br/>similar?"}
    
    Similar -->|"Yes"| Adapt["Option 1:<br/>Adapt Existing Skill"]
    Similar -->|"Somewhat"| Extract["Option 2:<br/>Extract Patterns"]
    Similar -->|"No"| Reference["Option 3:<br/>Use as Reference"]
    
    Adapt --> Examples["Replace framework-specific code<br/>Keep architecture patterns"]
    Extract --> Patterns["Extract framework-agnostic patterns<br/>Create minimal skill"]
    Reference --> Scratch["Browse existing skill<br/>Create new skill from scratch"]
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:222-346]()

### Option 1: Adapt Existing Skill

**When to use:** Your tech stack is similar but uses different frameworks/libraries.

**Process:**
1. Copy skill as starting point
2. Identify framework-specific vs framework-agnostic content
3. Replace framework-specific code examples
4. Keep architectural patterns and principles
5. Update skill name and triggers

**Adaptation Example: React → Vue**

| Aspect | Original (React) | Adapted (Vue) | Keep or Replace? |
|--------|------------------|---------------|------------------|
| Component definition | `React.FC<Props>` | `defineComponent<Props>` | Replace |
| Component library | MUI v7 | Vuetify / PrimeVue | Replace |
| Data fetching | TanStack Query | Vue composables | Replace |
| File organization | `features/` pattern | `features/` pattern | Keep |
| Performance principles | Memoization, lazy loading | Memoization, lazy loading | Keep |
| TypeScript standards | Type safety, interfaces | Type safety, interfaces | Keep |

**What Usually Transfers:**

```mermaid
graph LR
    subgraph "Framework-Agnostic (Keep)"
        Arch["Layered Architecture"]
        FileOrg["File Organization"]
        Perf["Performance Principles"]
        Testing["Testing Strategies"]
        TS["TypeScript Standards"]
    end
    
    subgraph "Framework-Specific (Replace)"
        Components["Component Syntax"]
        APIs["Library APIs"]
        Routing["Routing Patterns"]
        State["State Management"]
        Imports["Import Statements"]
    end
    
    Arch --> NewSkill["Adapted Skill"]
    FileOrg --> NewSkill
    Perf --> NewSkill
    Testing --> NewSkill
    TS --> NewSkill
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:227-270](), [CLAUDE_INTEGRATION_GUIDE.md:311-346]()

### Option 2: Extract Framework-Agnostic Patterns

**When to use:** Tech stacks are very different, but core architectural principles apply.

**Process:**
1. Read through existing skill
2. Identify framework-agnostic patterns
3. Create new skill with only those patterns
4. Add framework-specific examples later as you establish them

**Extractable Patterns from backend-dev-guidelines:**

| Pattern | Framework-Agnostic Principle |
|---------|------------------------------|
| Routes → Controllers → Services → Repositories | Layered architecture works in Django, NestJS, Laravel |
| Separation of concerns | Universal software principle |
| Error handling philosophy | AppError classes translate to any framework |
| Input validation importance | Zod → Joi, Yup, class-validator |
| Repository pattern | Data access abstraction works anywhere |
| Async/await patterns | Node.js, Python asyncio, etc. |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:272-299]()

### Option 3: Use as Reference Only

**When to use:** Stacks are completely different, but you want structural inspiration.

**Process:**
1. Browse existing skill structure
2. Note modular organization (main file + resources)
3. Create new skill from scratch following same structure
4. Use existing skill's section organization as template

**Structural Elements to Copy:**
- Progressive disclosure pattern (< 500 lines per file)
- Resource file organization
- Section structure within SKILL.md
- Navigation approach in main file

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:301-309]()

---

## Project Structure Customization

The `pathPatterns` configuration in skill-rules.json must match your actual project structure. This section provides patterns for common project layouts.

### Path Pattern Syntax

```json
{
  "pathPatterns": [
    "**/*.ts",              // All TypeScript files anywhere
    "src/**/*.ts",          // All TypeScript files under src/
    "backend/**/*.ts",      // All TypeScript files under backend/
    "packages/*/src/**/*.ts", // Glob with wildcard for package names
    "!**/node_modules/**",  // Negation pattern (exclude)
    "!**/*.test.ts"         // Exclude test files
  ]
}
```

**Glob Pattern Reference:**

| Pattern | Meaning | Example Match |
|---------|---------|---------------|
| `*` | Single directory segment | `src/*/file.ts` matches `src/api/file.ts` |
| `**` | Any number of directory segments | `src/**/*.ts` matches `src/a/b/c/file.ts` |
| `!` | Negation (exclude) | `!**/*.test.ts` excludes test files |
| `{a,b}` | Alternatives | `{src,backend}/**/*.ts` |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:128-169]()

### Common Project Structures

#### Monorepo: Yarn/NPM Workspaces

**Structure:**
```
packages/
├── api/
│   └── src/
├── web/
│   └── src/
└── shared/
    └── src/
```

**pathPatterns:**
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "packages/api/src/**/*.ts",
        "packages/shared/src/**/*.ts"
      ]
    }
  },
  "frontend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "packages/web/src/**/*.tsx",
        "packages/web/src/**/*.ts"
      ]
    }
  }
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:132-144](), [CLAUDE_INTEGRATION_GUIDE.md:566-575]()

#### Monorepo: Nx Structure

**Structure:**
```
apps/
├── api/
│   └── src/
└── web/
    └── src/
libs/
├── shared/
│   └── src/
└── ui/
    └── src/
```

**pathPatterns:**
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "apps/api/src/**/*.ts",
        "libs/shared/src/**/*.ts"
      ]
    }
  },
  "frontend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "apps/web/src/**/*.tsx",
        "libs/ui/src/**/*.tsx"
      ]
    }
  }
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:576-584]()

#### Multi-Service (Independent Services)

**Structure:**
```
services/
├── email-service/
│   └── src/
├── user-service/
│   └── src/
└── auth-service/
    └── src/
```

**pathPatterns:**
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "services/*/src/**/*.ts",
        "services/*-service/src/**/*.ts"
      ]
    }
  }
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:552-595]()

#### Single Application

**Structure:**
```
src/
├── api/
├── services/
├── repositories/
└── utils/
```

**pathPatterns:**
```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "src/**/*.ts"
      ]
    }
  }
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:146-158](), [CLAUDE_INTEGRATION_GUIDE.md:585-594]()

#### Safe Generic Patterns (When Structure Unknown)

When project structure is uncertain or highly variable:

```json
{
  "backend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "**/*.ts",
        "src/**/*.ts",
        "backend/**/*.ts",
        "server/**/*.ts",
        "api/**/*.ts"
      ]
    }
  },
  "frontend-dev-guidelines": {
    "fileTriggers": {
      "pathPatterns": [
        "**/*.tsx",
        "src/**/*.tsx",
        "frontend/**/*.tsx",
        "web/**/*.tsx",
        "client/**/*.tsx"
      ]
    }
  }
}
```

**Warning:** Broad patterns may cause skills to activate in unexpected contexts. Prefer specific patterns when possible.

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:160-169]()

---

## Configuration File Reference

### skill-rules.json Schema

Complete structure of skill-rules.json:

```json
{
  "[skill-name]": {
    "fileTriggers": {
      "pathPatterns": [
        "glob/pattern/**/*.ts"
      ]
    },
    "promptKeywords": {
      "keywords": [
        "keyword1",
        "keyword2"
      ]
    }
  }
}
```

**Field Descriptions:**

| Field Path | Type | Required | Purpose |
|------------|------|----------|---------|
| `[skill-name]` | Object key | Yes | Must match skill directory name |
| `fileTriggers` | Object | Optional | File-based activation rules |
| `fileTriggers.pathPatterns[]` | String array | Optional | Glob patterns for file paths |
| `promptKeywords` | Object | Optional | Prompt-based activation rules |
| `promptKeywords.keywords[]` | String array | Optional | Keywords to match in prompts |

**Sources:** [README.md:204-213](), [CLAUDE_INTEGRATION_GUIDE.md:110-127]()

### settings.json Hook Configuration

Hook configuration structure within settings.json:

```json
{
  "hooks": {
    "[EventType]": [
      {
        "matcher": "optional-regex-pattern",
        "hooks": [
          {
            "type": "command",
            "command": "path/to/hook-script.sh"
          }
        ]
      }
    ]
  }
}
```

**Event Types:**

| Event Type | When Triggered | Used By |
|------------|----------------|---------|
| `UserPromptSubmit` | User submits a prompt | skill-activation-prompt |
| `PostToolUse` | After Edit/Write/MultiEdit | post-tool-use-tracker |
| `Stop` | User clicks Stop button | tsc-check, trigger-build-resolver |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:378-429](), [CLAUDE_INTEGRATION_GUIDE.md:596-624]()

### settings.json Merging Strategy

**Critical:** Never replace existing settings.json. Always merge configurations.

```mermaid
graph TD
    Check{"settings.json<br/>exists?"}
    
    Check -->|"No"| Create["Create new file<br/>with hook configurations"]
    Check -->|"Yes"| Read["Read existing file"]
    
    Read --> Parse["Parse JSON"]
    Parse --> Merge["Merge hook configurations<br/>Preserve existing config"]
    Merge --> Validate["Validate JSON syntax"]
    Validate --> Write["Write merged file"]
```

**Example Merge:**

```json
// Original settings.json
{
  "mcpServers": { /* ... */ },
  "hooks": {
    "Stop": [ /* existing stop hooks */ ]
  }
}

// After merge (preserves existing, adds new)
{
  "mcpServers": { /* ... */ },  // Preserved
  "hooks": {
    "Stop": [ /* existing stop hooks */ ],  // Preserved
    "UserPromptSubmit": [ /* NEW */ ],       // Added
    "PostToolUse": [ /* NEW */ ]              // Added
  }
}
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:598-624]()

---

## Troubleshooting Integration Issues

### Diagnostic Commands

**File System Verification:**

```bash
# Check hook permissions
ls -la $CLAUDE_PROJECT_DIR/.claude/hooks/
# Must show -rwxr-xr-x (executable)

# Validate JSON syntax
jq . $CLAUDE_PROJECT_DIR/.claude/skills/skill-rules.json
jq . $CLAUDE_PROJECT_DIR/.claude/settings.json

# Check hook dependencies
ls $CLAUDE_PROJECT_DIR/.claude/hooks/node_modules/

# Test hook manually
$CLAUDE_PROJECT_DIR/.claude/hooks/skill-activation-prompt.sh
```

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:627-648]()

### Common Issues and Solutions

**Issue: Hook Doesn't Execute**

```mermaid
graph TD
    Issue["Hook doesn't execute"] --> Check1{"Executable<br/>permission?"}
    Check1 -->|"No"| Fix1["chmod +x hook.sh"]
    Check1 -->|"Yes"| Check2{"Correct path<br/>in settings.json?"}
    Check2 -->|"No"| Fix2["Update command path<br/>Use $CLAUDE_PROJECT_DIR"]
    Check2 -->|"Yes"| Check3{"Dependencies<br/>installed?"}
    Check3 -->|"No"| Fix3["npm install in .claude/hooks/"]
    Check3 -->|"Yes"| Check4["Check hook logs<br/>for error output"]
```

**Issue: Skill Doesn't Activate on File Edit**

| Diagnostic Step | Command | Expected Result |
|-----------------|---------|-----------------|
| 1. Verify hook runs | Check Claude output | Should see hook execution |
| 2. Check path matching | Review file path vs patterns | Path must match glob pattern |
| 3. Validate skill-rules.json | `jq . skill-rules.json` | Must parse without errors |
| 4. Check skill directory | `ls .claude/skills/[name]` | SKILL.md must exist |

**Fix:** Update `pathPatterns` to match your actual file locations.

**Issue: Skill Doesn't Suggest on Prompt**

| Diagnostic Step | Action |
|-----------------|--------|
| 1. Check keywords | Ensure prompt contains keywords from `promptKeywords.keywords[]` |
| 2. Verify hook execution | Check if skill-activation-prompt hook runs |
| 3. Test with explicit keyword | Ask "help with [exact-keyword-from-config]" |

**Fix:** Add relevant keywords to `promptKeywords.keywords[]` array.

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:656-681]()

### Integration Validation Matrix

**Post-Integration Checklist:**

| Component | Validation Method | Success Criteria |
|-----------|-------------------|------------------|
| Essential Hooks | Edit file, check activation | Skill activates automatically |
| Essential Hooks | Ask keyword question | Skill suggestion appears |
| skill-rules.json | `jq . skill-rules.json` | Parses without error |
| settings.json | `jq . settings.json` | Parses without error |
| Hook permissions | `ls -la .claude/hooks/` | Shows `-rwxr-xr-x` |
| Hook dependencies | `ls .claude/hooks/node_modules/` | Shows installed packages |
| Skill files | `ls .claude/skills/[name]/` | Shows SKILL.md + resources/ |

**Sources:** [CLAUDE_INTEGRATION_GUIDE.md:627-653]()

---

## Next Steps After Integration

Once integration is verified, proceed based on your needs:

### Immediate Next Steps

1. **Test with real development work** - Use the integrated skill during actual coding tasks
2. **Refine pathPatterns** - Adjust patterns based on which files should trigger skills
3. **Add relevant keywords** - Expand `promptKeywords.keywords[]` as you discover common terms

### Expansion Options

**Add More Skills:**
- Repeat Phase 2 process for additional skills
- Ensure skill-rules.json patterns don't overlap inappropriately

**Integrate Agents:**
- Copy relevant agent files to `.claude/agents/`
- Invoke via Task tool as needed

**Add Dev Docs Commands:**
- Copy command files to `.claude/commands/`
- Use `/dev-docs` before starting complex tasks

**Consider Stop Hooks (Advanced):**
- Only if you have multi-service monorepo
- Requires significant customization
- Test thoroughly before enabling

**Sources:** [README.md:285-289]()

### Learning Resources

For deeper understanding of components:
- Auto-activation internals: [Auto-Activation Pipeline](#2.1)
- Hook implementation details: [Essential Hooks](#3.1)
- Skill content and structure: [Skills System](#4)
- Agent usage patterns: [Agents System](#5)

---

**Integration complete.** The auto-activation system is now operational. Skills will suggest themselves based on your file edits and prompts.

---

