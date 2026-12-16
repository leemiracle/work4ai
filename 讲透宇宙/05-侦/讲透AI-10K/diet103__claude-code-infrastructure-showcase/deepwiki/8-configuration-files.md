<!-- source: DeepWiki mcp.deepwiki.com · repo diet103/claude-code-infrastructure-showcase · page 8 Configuration Files · fetched 2026-11-19 -->

# Configuration Files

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

This document covers the two core configuration files that control the Claude Code Infrastructure Showcase system: `settings.json` and `skill-rules.json`. These files enable hook registration, event-based automation, and skill auto-activation.

`settings.json` registers hooks with Claude Code's event system, defining which scripts execute at specific lifecycle events. `skill-rules.json` defines pattern-matching rules that determine when skills should be suggested to users. 

For details about implementing individual hooks, see [Essential Hooks](#3.1) and [Optional Hooks](#3.2). For skill structure and organization, see [Skills System](#4).

**Sources:** [README.md:1-360](), [.claude/hooks/README.md:1-164]()

---

## settings.json Structure

The `settings.json` file resides at `.claude/settings.json` in your project root and registers hooks with Claude Code's event system. This file uses a nested structure mapping event types to hook configurations.

### Configuration File Location and Format

```mermaid
graph TB
    ProjectRoot[".claude/"]
    SettingsFile["settings.json"]
    SkillRulesFile["skill-rules.json"]
    HooksDir["hooks/"]
    SkillsDir["skills/"]
    
    ProjectRoot --> SettingsFile
    ProjectRoot --> SkillRulesFile
    ProjectRoot --> HooksDir
    ProjectRoot --> SkillsDir
    
    SettingsFile --> EventConfig["Event Type Mappings"]
    EventConfig --> UserPromptSubmit["UserPromptSubmit"]
    EventConfig --> PostToolUse["PostToolUse"]
    EventConfig --> Stop["Stop"]
    EventConfig --> PreToolUse["PreToolUse"]
    
    SkillRulesFile --> RulesList["Array of Skill Rules"]
    RulesList --> PatternMatch["Pattern Matching Config"]
```

**Sources:** [.claude/hooks/CONFIG.md:1-70](), [.claude/hooks/README.md:47-63]()

### Event Types

Claude Code provides four event types where hooks can be registered. Each event fires at a specific point in the development workflow:

| Event Type | Trigger Point | Typical Use Cases | Hook Access |
|------------|---------------|-------------------|-------------|
| `UserPromptSubmit` | User submits a prompt | Skill activation, context injection | Prompt text, file context |
| `PreToolUse` | Before tool execution | Validation, guards, pre-checks | Tool name, arguments |
| `PostToolUse` | After tool completes | File tracking, cache management | Tool name, modified files |
| `Stop` | User hits stop button | Validation, cleanup, error checking | Session state, file list |

**Sources:** [.claude/hooks/README.md:8-14](), [.claude/hooks/CONFIG.md:12-54]()

### Hook Registration Format

The `settings.json` structure follows this schema:

```json
{
  "hooks": {
    "<EventType>": [
      {
        "matcher": "<optional-tool-pattern>",
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/<script-name>.sh"
          }
        ]
      }
    ]
  }
}
```

#### Essential Hook Registration Example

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

**Sources:** [.claude/hooks/README.md:47-107](), [.claude/hooks/CONFIG.md:12-55]()

### Matcher Patterns

The `matcher` field filters which tool invocations trigger a hook. This field is optional for most events but critical for `PostToolUse` to avoid triggering on every tool call.

#### Matcher Syntax and Examples

| Matcher Pattern | Matches | Example Use Case |
|----------------|---------|------------------|
| `"Edit"` | Edit tool only | Track single-file modifications |
| `"Edit\|MultiEdit\|Write"` | Multiple tools | Track all file changes |
| `"Bash"` | Bash tool only | Guard dangerous shell commands |
| No matcher | All tool calls | Universal preprocessing |

The matcher uses regex-style pipe (`|`) syntax for multiple values.

**Sources:** [.claude/hooks/README.md:96-106](), [.claude/hooks/CONFIG.md:24-34]()

### Hook Execution Order

When multiple hooks register for the same event, they execute sequentially in the order defined in `settings.json`:

```mermaid
sequenceDiagram
    participant User
    participant Claude["Claude Code"]
    participant Hook1["Hook 1"]
    participant Hook2["Hook 2"]
    participant Hook3["Hook 3"]
    
    User->>Claude: "Trigger Stop Event"
    Claude->>Hook1: "Execute (blocking)"
    Hook1-->>Claude: "Exit code 0"
    Claude->>Hook2: "Execute (blocking)"
    Hook2-->>Claude: "Exit code 0"
    Claude->>Hook3: "Execute (blocking)"
    Hook3-->>Claude: "Exit code 0"
    Claude->>User: "All hooks complete"
```

**Important:** Hooks execute synchronously. A slow or hanging hook blocks subsequent hooks and the user interface.

**Sources:** [.claude/hooks/CONFIG.md:201-219]()

### Environment Variables

Hooks receive these environment variables from Claude Code:

| Variable | Event Types | Content | Example Value |
|----------|-------------|---------|---------------|
| `$CLAUDE_PROJECT_DIR` | All | Absolute project root path | `/home/user/my-project` |
| `$CLAUDE_CONTEXT_FILE` | UserPromptSubmit | Path to JSON with prompt data | `/tmp/claude-prompt-123.json` |
| `$CLAUDE_TOOL_NAME` | PostToolUse, PreToolUse | Name of tool being used | `Edit`, `Bash`, `Write` |
| `$CLAUDE_SESSION_ID` | All | Unique session identifier | `abc123def456` |

**Sources:** [.claude/hooks/CONFIG.md:178-198]()

---

## skill-rules.json Structure

The `skill-rules.json` file resides at `.claude/skill-rules.json` and defines pattern-matching rules for skill auto-activation. The `skill-activation-prompt` hook reads this file to determine which skills to suggest based on prompt content and file context.

### File Location and Relationship to Hooks

```mermaid
graph LR
    UserPrompt["User Submits Prompt"]
    Hook["skill-activation-prompt.sh"]
    TS["skill-activation-prompt.ts"]
    SkillRules["skill-rules.json"]
    Skills[".claude/skills/"]
    
    UserPrompt --> Hook
    Hook --> TS
    TS --> SkillRules
    SkillRules --> Match["Pattern Matching Logic"]
    Match --> Skills
    Skills --> Suggestion["Inject Skill Suggestion"]
    Suggestion --> UserPrompt
```

**Sources:** [.claude/hooks/README.md:20-34](), [README.md:73-80]()

### Trigger Rules Format

Each rule in `skill-rules.json` defines conditions under which a skill should activate:

```json
{
  "skills": [
    {
      "name": "skill-directory-name",
      "triggers": {
        "keywords": ["keyword1", "keyword2", "keyword3"],
        "pathPatterns": ["glob/pattern/**/*.ext", "another/pattern/*"]
      }
    }
  ]
}
```

#### Field Definitions

| Field | Type | Purpose | Example |
|-------|------|---------|---------|
| `name` | string | Skill directory name in `.claude/skills/` | `"backend-dev-guidelines"` |
| `triggers.keywords` | string[] | Words/phrases to match in user prompts | `["error handling", "async", "routes"]` |
| `triggers.pathPatterns` | string[] | Glob patterns matching file paths | `["backend/**/*.ts", "src/services/**"]` |

**Sources:** [.claude/hooks/README.md:26-29]()

### Pattern Matching Logic

The `skill-activation-prompt.ts` script implements a two-phase matching algorithm:

#### Phase 1: Keyword Matching

```mermaid
flowchart TD
    Prompt["User Prompt Text"]
    Keywords["skill.triggers.keywords"]
    
    Prompt --> Normalize1["Normalize: toLowerCase()"]
    Keywords --> Normalize2["Normalize: toLowerCase()"]
    
    Normalize1 --> Check["Check each keyword"]
    Normalize2 --> Check
    
    Check --> Match1{["Prompt includes keyword?"]}
    Match1 -->|Yes| Score1["Increment keyword score"]
    Match1 -->|No| Next["Try next keyword"]
    
    Score1 --> Phase2["Proceed to Phase 2"]
    Next --> Phase2
```

#### Phase 2: Path Pattern Matching

```mermaid
flowchart TD
    Context["Current File Path"]
    Patterns["skill.triggers.pathPatterns"]
    
    Context --> Files["Get file context"]
    Files --> Compare["For each pattern"]
    Patterns --> Compare
    
    Compare --> Glob["Glob match using minimatch"]
    Glob --> Match2{["Pattern matches file?"]}
    
    Match2 -->|Yes| Score2["Increment path score"]
    Match2 -->|No| NextPattern["Try next pattern"]
    
    Score2 --> Combine["Combine scores"]
    NextPattern --> Combine
    
    Combine --> Threshold{["Total score > threshold?"]}
    Threshold -->|Yes| Suggest["Suggest skill"]
    Threshold -->|No| Skip["Skip skill"]
```

**Sources:** [.claude/hooks/README.md:26-29](), [README.md:207-212]()

### Complete Example: Backend Skill Configuration

```json
{
  "skills": [
    {
      "name": "backend-dev-guidelines",
      "triggers": {
        "keywords": [
          "backend",
          "api",
          "routes",
          "controllers",
          "services",
          "repository",
          "middleware",
          "error handling",
          "async",
          "prisma",
          "database",
          "validation"
        ],
        "pathPatterns": [
          "backend/**/*.ts",
          "services/**/*.ts",
          "src/api/**/*.ts",
          "src/controllers/**/*.ts",
          "src/routes/**/*.ts"
        ]
      }
    }
  ]
}
```

**Key considerations:**
- Keywords should be lowercase for case-insensitive matching
- Path patterns use glob syntax (`**` for recursive, `*` for single level)
- More keywords increase activation sensitivity
- More specific path patterns reduce false positives

**Sources:** [README.md:73-80](), [.claude/hooks/README.md:26-34]()

---

## Common Configuration Patterns

### Monorepo Path Pattern Customization

For monorepo structures, path patterns must match the actual directory layout:

#### Packages-based Monorepo

```json
{
  "pathPatterns": [
    "packages/*/src/**/*.ts",
    "packages/api/src/**/*.ts",
    "packages/web/src/**/*.tsx"
  ]
}
```

#### Apps-based Monorepo (Nx/Turborepo)

```json
{
  "pathPatterns": [
    "apps/*/src/**/*.ts",
    "apps/backend/src/**/*.ts",
    "libs/shared/src/**/*.ts"
  ]
}
```

#### Flat Services Structure

```json
{
  "pathPatterns": [
    "frontend/src/**/*.tsx",
    "backend/src/**/*.ts",
    "api/src/**/*.ts"
  ]
}
```

**Sources:** [README.md:267-289](), [.claude/hooks/CONFIG.md:72-80]()

### Selective Hook Registration

Not all projects need all hooks. Common configurations:

#### Minimal Configuration (Skill Activation Only)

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
    ]
  }
}
```

**Use when:** You only want skill auto-activation without validation or tracking.

#### Standard Configuration (Activation + Tracking)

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

**Use when:** You want skill activation plus file change tracking for context management.

#### Full Configuration (All Features)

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

**⚠️ Warning:** Stop hooks require heavy customization for service names and monorepo structure. See [Optional Hooks](#3.2).

**Sources:** [.claude/hooks/CONFIG.md:221-302](), [README.md:238-261]()

---

## Configuration Integration Flow

The following diagram shows how both configuration files integrate with the hook and skill systems:

```mermaid
graph TB
    subgraph "Configuration Files"
        SettingsJSON["settings.json"]
        SkillRulesJSON["skill-rules.json"]
    end
    
    subgraph "Runtime Events"
        UserPrompt["UserPromptSubmit Event"]
        PostTool["PostToolUse Event"]
        StopEvent["Stop Event"]
    end
    
    subgraph "Hook Scripts"
        SAP["skill-activation-prompt.sh"]
        SAPTS["skill-activation-prompt.ts"]
        PTUT["post-tool-use-tracker.sh"]
        TSC["tsc-check.sh"]
        TBR["trigger-build-resolver.sh"]
    end
    
    subgraph "Skills Directory"
        BackendSkill["backend-dev-guidelines/"]
        FrontendSkill["frontend-dev-guidelines/"]
        OtherSkills["Other Skills..."]
    end
    
    subgraph "Cache System"
        TscCache[".claude/tsc-cache/"]
    end
    
    SettingsJSON --> UserPrompt
    SettingsJSON --> PostTool
    SettingsJSON --> StopEvent
    
    UserPrompt --> SAP
    SAP --> SAPTS
    SAPTS --> SkillRulesJSON
    SkillRulesJSON --> BackendSkill
    SkillRulesJSON --> FrontendSkill
    SkillRulesJSON --> OtherSkills
    
    PostTool --> PTUT
    PTUT --> TscCache
    
    StopEvent --> TSC
    StopEvent --> TBR
    TSC --> TscCache
    TBR --> TscCache
```

**Key integration points:**

1. **settings.json** registers hooks with event types
2. **skill-rules.json** is read by `skill-activation-prompt.ts` at runtime
3. **PostToolUse hooks** write to cache for Stop hooks to read
4. **Stop hooks** read cache to determine what to validate

**Sources:** [.claude/hooks/README.md:1-164](), [README.md:204-212]()

---

## Validation and Troubleshooting

### JSON Schema Validation

Both configuration files must be valid JSON. Common syntax errors:

| Error | Cause | Fix |
|-------|-------|-----|
| `Unexpected token }` | Trailing comma in array/object | Remove last comma before `}` or `]` |
| `Unexpected token "` | Unescaped backslash in path | Use forward slashes or escape: `\\` |
| `Expected property name` | Missing quotes around key | Add quotes: `"hooks"` not `hooks` |
| `Unexpected end of JSON` | Missing closing brace | Add missing `}` or `]` |

### Hook Registration Validation

Verify hooks are registered correctly:

```bash
# Check settings.json syntax
cat .claude/settings.json | python -m json.tool

# Verify hook scripts exist and are executable
ls -la .claude/hooks/*.sh | grep rwx

# Test hook execution manually
.claude/hooks/skill-activation-prompt.sh
```

**Sources:** [.claude/hooks/README.md:156-162](), [.claude/hooks/CONFIG.md:327-334]()

### Skill Rules Validation

Common issues with `skill-rules.json`:

#### Issue: Skills Never Activate

**Diagnosis:**
```bash
# Check if skill directory exists
ls -la .claude/skills/

# Verify skill name matches directory name
cat .claude/skill-rules.json | grep "name"
```

**Common causes:**
- Skill `name` doesn't match directory name
- Path patterns don't match actual file structure
- Keywords too specific (user never types them)

#### Issue: Skills Activate Too Often

**Solution:** Make path patterns more specific

```json
{
  "pathPatterns": [
    "backend/**/*.ts",           // TOO BROAD
    "backend/src/services/**/*.ts"  // MORE SPECIFIC
  ]
}
```

**Sources:** [.claude/hooks/CONFIG.md:335-378]()

### Path Pattern Testing

Test path patterns match correctly:

```bash
# Install minimatch for pattern testing
npm install -g minimatch

# Test a pattern
minimatch-cli "backend/src/services/userService.ts" "backend/**/*.ts"
# Output: true

# Test multiple patterns
for pattern in "backend/**/*.ts" "src/**/*.ts"; do
  minimatch-cli "backend/src/userService.ts" "$pattern"
done
```

**Sources:** [README.md:267-289]()

### Hook Execution Debugging

Add debug output to hooks for troubleshooting:

```bash
# In any hook script, add at the top:
set -x  # Enable bash debug mode

# Or add specific debug lines:
echo "DEBUG: CLAUDE_PROJECT_DIR=$CLAUDE_PROJECT_DIR" >&2
echo "DEBUG: Current file: $file_path" >&2
```

View debug output in Claude Code's console/logs.

**Sources:** [.claude/hooks/CONFIG.md:366-380]()

---

## Configuration File Relationships

```mermaid
graph TB
    User["Developer"]
    
    subgraph "Project Root"
        Settings[".claude/settings.json"]
        SkillRules[".claude/skill-rules.json"]
    end
    
    subgraph "Hooks System"
        HookScripts[".claude/hooks/*.sh"]
        HookTS[".claude/hooks/*.ts"]
    end
    
    subgraph "Skills System"
        SkillDirs[".claude/skills/*/"]
        SkillMD["SKILL.md files"]
        Resources["resources/*.md files"]
    end
    
    User -->|"Configures"| Settings
    User -->|"Customizes"| SkillRules
    
    Settings -->|"Registers"| HookScripts
    HookScripts -->|"Executes"| HookTS
    HookTS -->|"Reads"| SkillRules
    SkillRules -->|"References"| SkillDirs
    SkillDirs --> SkillMD
    SkillDirs --> Resources
    
    HookTS -->|"Suggests"| SkillMD
    User -->|"Loads when needed"| Resources
```

**Configuration hierarchy:**
1. `settings.json` defines *when* hooks run
2. Hooks execute and read `skill-rules.json`
3. `skill-rules.json` defines *which* skills to suggest
4. Skills are loaded from `.claude/skills/` directory

**Sources:** [README.md:1-360](), [.claude/hooks/README.md:1-164]()

---

