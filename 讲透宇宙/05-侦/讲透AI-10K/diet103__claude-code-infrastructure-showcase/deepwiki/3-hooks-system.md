<!-- source: DeepWiki mcp.deepwiki.com · repo diet103/claude-code-infrastructure-showcase · page 3 Hooks System · fetched 2026-11-19 -->

# Hooks System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/CONFIG.md](.claude/hooks/CONFIG.md)
- [.claude/hooks/README.md](.claude/hooks/README.md)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document introduces the event-driven hooks system that enables automation and skill auto-activation in Claude Code. It covers the three primary event types (`UserPromptSubmit`, `PostToolUse`, `Stop`), the distinction between essential and optional hooks, hook configuration via `settings.json`, and the overall architecture that connects events to hook scripts.

For detailed information about individual hooks, see:
- Essential hooks (skill-activation-prompt, post-tool-use-tracker): [Essential Hooks](#3.1)
- Optional hooks (tsc-check, trigger-build-resolver, etc.): [Optional Hooks](#3.2)
- Skill auto-activation mechanism: [Auto-Activation Pipeline](#2.1)

---

## What Are Hooks?

Hooks are shell scripts or executable programs that run at specific points in Claude Code's workflow. They can:

- **Modify prompts** before Claude processes them
- **Track state** across tool executions
- **Block actions** when validation fails
- **Inject context** into Claude's workspace
- **Trigger external processes** (e.g., build validation, error resolution agents)

The hooks system addresses Claude Code's limitation: skills and context cannot activate themselves automatically. Hooks bridge this gap by monitoring user actions and file changes, then programmatically activating relevant skills or validation processes.

**Sources:** [README.md:1-90](), [.claude/hooks/README.md:1-20]()

---

## Event-Driven Architecture

The hooks system operates on an event-driven model where Claude Code emits events at specific lifecycle points. Hooks register themselves to respond to these events via `.claude/settings.json` configuration.

### Event Types

| Event Type | When Triggered | Primary Use Case | Can Block? |
|------------|----------------|------------------|------------|
| `UserPromptSubmit` | User submits a prompt | Analyze prompt, suggest skills | No |
| `PostToolUse` | After Edit/Write/MultiEdit completes | Track file changes, cache state | No |
| `Stop` | User clicks stop button | Validate work, check errors | Yes |
| `PreToolUse` | Before tool execution | Guard against unsafe operations | Yes |

**Sources:** [.claude/hooks/README.md:8-15](), [.claude/hooks/CONFIG.md:14-52]()

---

## Hook Event Lifecycle

**Diagram: Claude Code Event Lifecycle with Hook Execution Points**

```mermaid
sequenceDiagram
    participant User
    participant ClaudeCode as "Claude Code"
    participant UserPromptHooks as "UserPromptSubmit<br/>Hooks"
    participant PostToolHooks as "PostToolUse<br/>Hooks"
    participant StopHooks as "Stop<br/>Hooks"
    
    User->>ClaudeCode: "Type prompt"
    ClaudeCode->>UserPromptHooks: "Emit UserPromptSubmit event"
    UserPromptHooks->>UserPromptHooks: "skill-activation-prompt.sh"
    UserPromptHooks-->>ClaudeCode: "Inject skill suggestions"
    ClaudeCode->>User: "Present modified context"
    
    User->>ClaudeCode: "Claude executes Edit tool"
    ClaudeCode->>ClaudeCode: "File modification"
    ClaudeCode->>PostToolHooks: "Emit PostToolUse event"
    PostToolHooks->>PostToolHooks: "post-tool-use-tracker.sh"
    PostToolHooks->>PostToolHooks: "Write to .claude/tsc-cache/"
    PostToolHooks-->>ClaudeCode: "Success"
    
    User->>ClaudeCode: "Click stop"
    ClaudeCode->>StopHooks: "Emit Stop event"
    StopHooks->>StopHooks: "tsc-check.sh<br/>Run tsc --noEmit"
    alt TypeScript Errors Found
        StopHooks-->>ClaudeCode: "Block: Exit code 1"
        ClaudeCode->>User: "Show validation error"
    else No Errors
        StopHooks->>StopHooks: "trigger-build-resolver.sh"
        StopHooks-->>ClaudeCode: "Allow: Exit code 0"
        ClaudeCode->>User: "Stop successful"
    end
```

**Sources:** [.claude/hooks/README.md:9-15](), [.claude/hooks/CONFIG.md:202-220]()

---

## Hook Configuration in settings.json

Hooks are registered in `.claude/settings.json` in the project root. The configuration maps event types to executable commands.

### Configuration Structure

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
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/tsc-check.sh"
          },
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/trigger-build-resolver.sh"
          }
        ]
      }
    ]
  }
}
```

### Key Configuration Elements

- **`$CLAUDE_PROJECT_DIR`**: Environment variable pointing to project root
- **`matcher`**: Optional regex pattern to filter tool names (e.g., `"Edit|MultiEdit|Write"` matches file modification tools)
- **`type`**: Always `"command"` for shell scripts
- **`command`**: Absolute or relative path to hook executable

**Sources:** [.claude/hooks/CONFIG.md:7-55](), [.claude/hooks/README.md:47-63]()

---

## Essential vs Optional Hooks

The repository contains 6 hooks divided into two categories based on customization requirements:

### Essential Hooks (2)

Work **out-of-the-box** with zero customization. These form the foundation of the auto-activation system.

| Hook | Event | Purpose | Customization | File |
|------|-------|---------|---------------|------|
| `skill-activation-prompt` | UserPromptSubmit | Suggest skills based on prompt analysis | ✅ None needed | [.claude/hooks/skill-activation-prompt.sh]() |
| `post-tool-use-tracker` | PostToolUse | Track file changes and cache build commands | ✅ None needed | [.claude/hooks/post-tool-use-tracker.sh]() |

**Why essential:** These hooks enable the core value proposition—automatic skill activation. Without them, skills remain dormant and require manual invocation.

**Sources:** [README.md:158-169](), [.claude/hooks/README.md:19-110]()

### Optional Hooks (4)

Require **heavy customization** for project-specific structures, particularly monorepos.

| Hook | Event | Purpose | Customization | File |
|------|-------|---------|---------------|------|
| `tsc-check` | Stop | Validate TypeScript compilation | ⚠️ Heavy (service names) | [.claude/hooks/tsc-check.sh]() |
| `trigger-build-resolver` | Stop | Invoke auto-error-resolver agent on build failures | ✅ None (depends on tsc-check) | [.claude/hooks/trigger-build-resolver.sh]() |
| `error-handling-reminder` | Stop | Display error handling pattern reminders | ⚠️ Moderate (file categories) | [.claude/hooks/error-handling-reminder.sh]() |
| `stop-build-check-enhanced` | Stop | Enhanced build validation with error counting | ⚠️ Moderate (thresholds) | [.claude/hooks/stop-build-check-enhanced.sh]() |

**Why optional:** These hooks contain hardcoded assumptions about directory structure (e.g., specific service names in monorepos). They can **block** user actions if misconfigured, making them unsuitable for generic installation.

**Sources:** [README.md:164-167](), [.claude/hooks/README.md:113-148]()

---

## Hook File System Architecture

**Diagram: Hook System File Structure and Dependencies**

```mermaid
graph TB
    subgraph ProjectRoot["$CLAUDE_PROJECT_DIR"]
        SettingsJSON[".claude/settings.json<br/>Hook registration"]
        SkillRulesJSON[".claude/skills/skill-rules.json<br/>Activation patterns"]
        
        subgraph HooksDir[".claude/hooks/"]
            PromptSH["skill-activation-prompt.sh<br/>Shell wrapper"]
            PromptTS["skill-activation-prompt.ts<br/>TypeScript logic"]
            TrackerSH["post-tool-use-tracker.sh<br/>Bash script"]
            TscCheckSH["tsc-check.sh<br/>Bash script"]
            BuildResolverSH["trigger-build-resolver.sh<br/>Bash script"]
            ErrorReminderSH["error-handling-reminder.sh<br/>Shell wrapper"]
            ErrorReminderTS["error-handling-reminder.ts<br/>TypeScript logic"]
            StopBuildSH["stop-build-check-enhanced.sh<br/>Bash script"]
            PackageJSON["package.json<br/>npm dependencies"]
        end
        
        subgraph CacheDir[".claude/tsc-cache/"]
            SessionCache["[session-id]/<br/>build_commands.txt<br/>tsc_commands.txt<br/>project_repos.txt"]
        end
        
        subgraph AgentsDir[".claude/agents/"]
            AutoErrorAgent["auto-error-resolver.md"]
            BuildErrorAgent["build-error-resolver.md"]
        end
    end
    
    SettingsJSON -->|"registers"| PromptSH
    SettingsJSON -->|"registers"| TrackerSH
    SettingsJSON -->|"registers"| TscCheckSH
    SettingsJSON -->|"registers"| BuildResolverSH
    
    PromptSH -->|"executes"| PromptTS
    PromptTS -->|"reads"| SkillRulesJSON
    PromptTS -->|"requires"| PackageJSON
    
    ErrorReminderSH -->|"executes"| ErrorReminderTS
    ErrorReminderTS -->|"requires"| PackageJSON
    
    TrackerSH -->|"writes to"| SessionCache
    TrackerSH -->|"creates"| SessionCache
    
    TscCheckSH -->|"reads from"| SessionCache
    TscCheckSH -->|"validates using"| SessionCache
    
    BuildResolverSH -->|"reads from"| SessionCache
    BuildResolverSH -->|"may invoke"| BuildErrorAgent
    BuildErrorAgent -->|"uses"| AutoErrorAgent
```

**Sources:** [README.md:110-138](), [.claude/hooks/README.md:34-110](), [.claude/hooks/CONFIG.md:306-321]()

---

## Hook Execution Flow

### UserPromptSubmit Flow (skill-activation-prompt)

1. User types prompt in Claude Code
2. Claude Code emits `UserPromptSubmit` event
3. [.claude/hooks/skill-activation-prompt.sh:1-50]() executes as shell wrapper
4. Shell script invokes [.claude/hooks/skill-activation-prompt.ts:1-200]() with environment variables
5. TypeScript logic:
   - Parses `skill-rules.json` for activation patterns
   - Analyzes prompt text for keyword matches
   - Checks file context from `PROMPT_PAYLOAD`
   - Matches file paths against `pathPatterns`
6. Outputs skill suggestions to stdout
7. Claude Code injects suggestions into context

**Sources:** [.claude/hooks/README.md:21-66](), [README.md:70-80]()

### PostToolUse Flow (post-tool-use-tracker)

1. User accepts tool use (Edit, MultiEdit, or Write)
2. Tool modifies files
3. Claude Code emits `PostToolUse` event with tool payload
4. [.claude/hooks/post-tool-use-tracker.sh:1-300]() executes
5. Script functions:
   - `detect_repo()`: Identifies repository/service from file path
   - `get_build_command()`: Determines npm/pnpm/yarn build command
   - `get_tsc_command()`: Finds TypeScript compilation command
6. Writes to [.claude/tsc-cache/[session-id]/:1-10]():
   - `build_commands.txt`
   - `tsc_commands.txt`
   - `project_repos.txt`
7. Cache persists for session, feeds Stop hooks

**Sources:** [.claude/hooks/README.md:69-110](), [.claude/hooks/CONFIG.md:73-97]()

### Stop Flow (tsc-check → trigger-build-resolver)

1. User clicks stop button
2. Claude Code emits `Stop` event
3. **First:** [.claude/hooks/tsc-check.sh:1-150]() executes:
   - Reads cache from [.claude/tsc-cache/[session-id]/:1-10]()
   - Runs `npx tsc --noEmit` for each repository
   - **If errors found:** Exit code 1 → **BLOCKS** stop event
   - **If no errors:** Exit code 0 → Continue
4. **Second:** [.claude/hooks/trigger-build-resolver.sh:1-200]() executes:
   - Reads `git status` to find modified services
   - Checks 10 hardcoded service names (monorepo-specific)
   - If build failures detected, suggests invoking `build-error-resolver` agent
5. User receives validation results

**Sources:** [.claude/hooks/README.md:115-148](), [.claude/hooks/CONFIG.md:202-214]()

---

## Cache Management System

The `post-tool-use-tracker` creates a session-based cache that persists knowledge across tool executions and feeds Stop hooks.

### Cache Structure

```
$CLAUDE_PROJECT_DIR/.claude/tsc-cache/
└── [session-id]/
    ├── build_commands.txt    # Commands to build each service
    ├── tsc_commands.txt       # Commands to run tsc for each service
    └── project_repos.txt      # List of detected repositories/services
```

### Cache Lifecycle

| Phase | Action | Responsible Hook |
|-------|--------|------------------|
| **Creation** | Session starts, first file edit | `post-tool-use-tracker.sh` |
| **Population** | Each Edit/Write/MultiEdit | `post-tool-use-tracker.sh` |
| **Reading** | Stop event validation | `tsc-check.sh`, `trigger-build-resolver.sh` |
| **Cleanup** | Successful build completes | `stop-build-check-enhanced.sh` |

**Sources:** [.claude/hooks/CONFIG.md:304-325](), [.claude/hooks/README.md:75-77]()

---

## Hook Dependencies and Prerequisites

### TypeScript Hooks

Hooks `skill-activation-prompt` and `error-handling-reminder` require Node.js dependencies.

**Installation:**
```bash
cd .claude/hooks
npm install
```

The [.claude/hooks/package.json:1-20]() includes dependencies for TypeScript compilation and prompt parsing.

### Bash-Only Hooks

Hooks `post-tool-use-tracker`, `tsc-check`, `trigger-build-resolver`, and `stop-build-check-enhanced` are pure Bash scripts with no external dependencies beyond standard Unix utilities (`grep`, `sed`, `awk`, `git`, `npx`).

### File Permissions

All hook scripts must be executable:
```bash
chmod +x .claude/hooks/*.sh
```

**Sources:** [.claude/hooks/README.md:42-45](), [.claude/hooks/CONFIG.md:59-68]()

---

## Integration Patterns

### Minimal Setup (Auto-Activation Only)

Register only the two essential hooks:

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

**Use case:** Projects that want skill auto-activation without validation gates.

**Sources:** [.claude/hooks/CONFIG.md:223-243](), [README.md:264-279]()

### Full Validation Setup (Monorepo)

Add Stop hooks for build validation (requires customization):

```json
{
  "hooks": {
    "UserPromptSubmit": [...],
    "PostToolUse": [...],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/tsc-check.sh"
          },
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/trigger-build-resolver.sh"
          }
        ]
      }
    ]
  }
}
```

**Use case:** Multi-service TypeScript monorepos requiring compilation validation before stopping.

**Sources:** [.claude/hooks/CONFIG.md:245-302](), [README.md:238-261]()

---

## Blocking vs Non-Blocking Hooks

### Non-Blocking Events

- **UserPromptSubmit**: Cannot block (prompt always proceeds)
- **PostToolUse**: Cannot block (tool already executed)

These hooks inject context or track state but never prevent user actions.

### Blocking Events

- **Stop**: Can block with exit code 1
- **PreToolUse**: Can block with exit code 1

**Example:** [.claude/hooks/tsc-check.sh:100-120]() exits with code 1 when TypeScript errors are found, preventing the stop action until errors are resolved.

**Sources:** [README.md:14-15](), [.claude/hooks/README.md:157-158]()

---

## Customization Requirements by Hook

**Table: Hook Customization Matrix**

| Hook | Customization Level | What Needs Customization | Example Location |
|------|---------------------|--------------------------|------------------|
| `skill-activation-prompt` | ✅ None | Reads `skill-rules.json` automatically | N/A |
| `post-tool-use-tracker` | ✅ None | Auto-detects structure via `detect_repo()` | N/A |
| `tsc-check` | ⚠️ Heavy | Service/repository names in case statement | [.claude/hooks/tsc-check.sh:28-50]() |
| `trigger-build-resolver` | ✅ None | Depends on `tsc-check` being configured | N/A |
| `error-handling-reminder` | ⚠️ Moderate | File category detection patterns | [.claude/hooks/error-handling-reminder.ts:20-40]() |
| `stop-build-check-enhanced` | ⚠️ Moderate | Error count thresholds | [.claude/hooks/stop-build-check-enhanced.sh:80-90]() |

**Sources:** [README.md:158-169](), [.claude/hooks/README.md:113-148](), [.claude/hooks/CONFIG.md:71-177]()

---

## Hook Interaction with Other Systems

**Diagram: Hooks System Integration Points**

```mermaid
graph TB
    subgraph HooksSystem["Hooks System"]
        PromptHook["skill-activation-prompt"]
        TrackerHook["post-tool-use-tracker"]
        TscHook["tsc-check"]
        BuildResolverHook["trigger-build-resolver"]
    end
    
    subgraph SkillsSystem["Skills System"]
        SkillRules["skill-rules.json"]
        BackendSkill["backend-dev-guidelines/"]
        FrontendSkill["frontend-dev-guidelines/"]
    end
    
    subgraph AgentsSystem["Agents System"]
        AutoErrorAgent["auto-error-resolver.md"]
        BuildErrorAgent["build-error-resolver.md"]
    end
    
    subgraph CommandsSystem["Commands System"]
        DevDocs["/dev-docs"]
    end
    
    subgraph FileSystem["File System"]
        TscCache[".claude/tsc-cache/"]
        SettingsJSON[".claude/settings.json"]
    end
    
    PromptHook -->|"reads patterns from"| SkillRules
    PromptHook -->|"suggests"| BackendSkill
    PromptHook -->|"suggests"| FrontendSkill
    
    TrackerHook -->|"writes session data to"| TscCache
    
    TscHook -->|"reads build commands from"| TscCache
    TscHook -->|"validates using npx tsc"| TscCache
    
    BuildResolverHook -->|"reads cache from"| TscCache
    BuildResolverHook -->|"may suggest"| BuildErrorAgent
    BuildErrorAgent -->|"invokes"| AutoErrorAgent
    
    SettingsJSON -->|"registers"| PromptHook
    SettingsJSON -->|"registers"| TrackerHook
    SettingsJSON -->|"registers"| TscHook
    SettingsJSON -->|"registers"| BuildResolverHook
```

**Sources:** [README.md:204-235](), [.claude/hooks/README.md:1-164]()

---

## Phased Integration Approach

The recommended integration strategy installs hooks in phases:

1. **Phase 1 (Essential):** Install `skill-activation-prompt` and `post-tool-use-tracker`
2. **Phase 2 (Verify):** Test that skills activate automatically
3. **Phase 3 (Optional):** Add Stop hooks only if needed for validation

This phased approach ensures core auto-activation works before adding potentially blocking validation hooks.

For complete integration instructions, see [Integration Guide](#7).

**Sources:** [README.md:264-289](), [.claude/hooks/README.md:151-164]()

---

## Summary

The hooks system is an event-driven architecture that:

- **Listens** to three primary events: `UserPromptSubmit`, `PostToolUse`, `Stop`
- **Activates** skills automatically via prompt and file analysis
- **Tracks** file changes and build commands in session cache
- **Validates** TypeScript compilation on stop events (optional)
- **Integrates** with skills, agents, and commands systems

The two essential hooks (`skill-activation-prompt`, `post-tool-use-tracker`) work universally across projects with zero customization, while four optional hooks require project-specific configuration for monorepo structures.

**Sources:** [README.md:1-360](), [.claude/hooks/README.md:1-164](), [.claude/hooks/CONFIG.md:1-449]()

---

