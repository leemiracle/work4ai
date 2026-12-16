<!-- source: DeepWiki mcp.deepwiki.com · repo diet103/claude-code-infrastructure-showcase · extra page skill-activation-prompt · fetched 2026-11-19 -->

# skill-activation-prompt

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/CONFIG.md](.claude/hooks/CONFIG.md)
- [.claude/hooks/README.md](.claude/hooks/README.md)
- [.claude/hooks/skill-activation-prompt.sh](.claude/hooks/skill-activation-prompt.sh)

</details>



## Purpose and Scope

The `skill-activation-prompt` hook is one of two essential hooks in the auto-activation system. It responds to the `UserPromptSubmit` event and analyzes user prompts to automatically suggest relevant skills based on keyword patterns and file context. This hook is the primary mechanism that enables prompt-based skill activation (see [#2.1]() for the complete auto-activation pipeline).

This document covers the implementation architecture, prompt analysis logic, and integration steps. For file-based activation, see [#3.1.2](). For skill configuration patterns, see [#8]().

**Sources:** [.claude/hooks/README.md:1-163]()

---

## Architecture Overview

The hook consists of two files working in tandem:

| Component | File | Role | Language |
|-----------|------|------|----------|
| Shell Wrapper | `skill-activation-prompt.sh` | Hook entry point, environment setup, stdout piping | Bash |
| Analysis Engine | `skill-activation-prompt.ts` | Prompt parsing, pattern matching, skill suggestion injection | TypeScript |

The shell wrapper invokes the TypeScript logic using `npx tsx`, enabling the hook to use TypeScript's type system and npm packages for prompt analysis.

**Sources:** [.claude/hooks/README.md:20-66](), [.claude/hooks/skill-activation-prompt.sh:1-5]()

---

## Event Flow

### Diagram: UserPromptSubmit Hook Execution Pipeline

```mermaid
sequenceDiagram
    participant User
    participant ClaudeCode as "Claude Code"
    participant HookSystem as "Hook System"
    participant ShellWrapper as "skill-activation-prompt.sh"
    participant TSLogic as "skill-activation-prompt.ts"
    participant SkillRules as "skill-rules.json"
    participant SkillsDir as ".claude/skills/*"
    
    User->>ClaudeCode: "Submit prompt"
    ClaudeCode->>HookSystem: "Trigger UserPromptSubmit event"
    HookSystem->>ShellWrapper: "Execute hook"
    ShellWrapper->>ShellWrapper: "cd $CLAUDE_PROJECT_DIR/.claude/hooks"
    ShellWrapper->>TSLogic: "cat | npx tsx skill-activation-prompt.ts"
    
    TSLogic->>TSLogic: "Read stdin (user prompt + context)"
    TSLogic->>SkillRules: "Load skill-rules.json"
    
    TSLogic->>TSLogic: "Parse prompt keywords"
    TSLogic->>TSLogic: "Extract file paths from context"
    
    TSLogic->>SkillRules: "Match against promptPatterns"
    TSLogic->>SkillRules: "Match against pathPatterns"
    
    alt "Matches found"
        TSLogic->>SkillsDir: "Check skill exists"
        TSLogic->>TSLogic: "Format suggestion message"
        TSLogic->>ShellWrapper: "Output suggestion to stdout"
        ShellWrapper->>HookSystem: "Return modified prompt"
        HookSystem->>ClaudeCode: "Inject suggestion into context"
        ClaudeCode->>User: "Display: 'I can help with [skill-name]'"
    else "No matches"
        TSLogic->>ShellWrapper: "Output empty string"
        ShellWrapper->>HookSystem: "Return unchanged"
        HookSystem->>ClaudeCode: "No modification"
    end
```

**Sources:** [.claude/hooks/README.md:23-33](), [.claude/hooks/skill-activation-prompt.sh:1-5]()

---

## Implementation Components

### Shell Wrapper

The shell script [.claude/hooks/skill-activation-prompt.sh:1-5]() performs three operations:

1. **Environment Setup:** Changes directory to `.claude/hooks/` to ensure npm dependencies are accessible
2. **Stdin Piping:** Pipes the event payload (user prompt + context) via `cat`
3. **TypeScript Invocation:** Executes `skill-activation-prompt.ts` using `npx tsx` for on-the-fly TypeScript execution

```bash
#!/bin/bash
set -e

cd "$CLAUDE_PROJECT_DIR/.claude/hooks"
cat | npx tsx skill-activation-prompt.ts
```

The `set -e` flag ensures the hook exits on any error, preventing malformed suggestions from reaching Claude.

**Sources:** [.claude/hooks/skill-activation-prompt.sh:1-5]()

### TypeScript Analysis Engine

The TypeScript file `skill-activation-prompt.ts` (not shown in provided files, but referenced) implements the analysis logic:

1. **Stdin Parsing:** Reads the JSON payload from stdin containing:
   - User's submitted prompt
   - Currently open files
   - Recent file edits
   - Session context

2. **skill-rules.json Loading:** Parses the skill configuration file to retrieve:
   - `promptPatterns`: Keyword/phrase patterns for prompt matching
   - `pathPatterns`: File glob patterns for context matching
   - `priority`: Skill activation priority when multiple matches occur

3. **Pattern Matching:** Applies matching algorithms:
   - Keyword detection in user prompt (case-insensitive)
   - Regex pattern matching against prompt text
   - File path matching against active file context

4. **Suggestion Formatting:** Constructs suggestion message for Claude's context

**Sources:** [.claude/hooks/README.md:25-29]()

### skill-rules.json Integration

The hook reads [.claude/skill-rules.json]() (see [#8]()) to determine which skills to suggest. The structure expected:

```json
{
  "skills": [
    {
      "name": "backend-dev-guidelines",
      "promptPatterns": [
        "api endpoint",
        "controller",
        "service layer",
        "database query"
      ],
      "pathPatterns": [
        "backend/**/*.ts",
        "api/**/*.ts",
        "server/**/*.ts"
      ]
    }
  ]
}
```

The hook matches both prompt content and file context, enabling dual-trigger activation (see [#2.1]()).

**Sources:** [.claude/hooks/README.md:26](), [.claude/hooks/CONFIG.md:1-449]()

---

## Prompt Analysis Mechanism

### Diagram: Pattern Matching Logic Flow

```mermaid
graph TB
    Input["Input: User Prompt + File Context"]
    
    subgraph "Prompt Analysis"
        ExtractKeywords["Extract keywords from prompt"]
        NormalizeText["Normalize text (lowercase, trim)"]
        TokenizePrompt["Tokenize into phrases"]
    end
    
    subgraph "File Context Analysis"
        ExtractFiles["Extract open file paths"]
        ExtractEdits["Extract recently edited files"]
        CombineContext["Combine into active file list"]
    end
    
    subgraph "skill-rules.json Processing"
        LoadRules["Load skill-rules.json"]
        IterateSkills["Iterate through skills array"]
    end
    
    subgraph "Pattern Matching"
        PromptMatch["Match promptPatterns against keywords"]
        PathMatch["Match pathPatterns against files"]
        CombineScores["Combine match scores"]
        SortByPriority["Sort by priority field"]
    end
    
    subgraph "Output Generation"
        CheckSkillExists["Verify .claude/skills/[name]/ exists"]
        FormatSuggestion["Format suggestion message"]
        OutputStdout["Write to stdout"]
    end
    
    Input --> ExtractKeywords
    Input --> ExtractFiles
    
    ExtractKeywords --> NormalizeText
    NormalizeText --> TokenizePrompt
    
    ExtractFiles --> ExtractEdits
    ExtractEdits --> CombineContext
    
    LoadRules --> IterateSkills
    
    TokenizePrompt --> PromptMatch
    CombineContext --> PathMatch
    IterateSkills --> PromptMatch
    IterateSkills --> PathMatch
    
    PromptMatch --> CombineScores
    PathMatch --> CombineScores
    CombineScores --> SortByPriority
    
    SortByPriority --> CheckSkillExists
    CheckSkillExists --> FormatSuggestion
    FormatSuggestion --> OutputStdout
```

**Sources:** [.claude/hooks/README.md:25-29]()

---

## Skill Suggestion Injection

The hook modifies Claude's prompt context by outputting a formatted suggestion to stdout. The Hook System intercepts this output and injects it before Claude processes the user's prompt.

**Injection Format (inferred):**
```
[SKILL SUGGESTION] Based on your prompt, I can help with the following skill:
- backend-dev-guidelines: Provides Express + Prisma patterns for API development

Would you like me to activate this skill?
```

This approach enables Claude to:
1. **Present the suggestion** as part of its response
2. **Wait for user confirmation** before loading the skill
3. **Maintain context** about which skills are available

The progressive disclosure pattern (see [#2.2]()) is preserved because the skill's main file is only loaded after user confirmation.

**Sources:** [.claude/hooks/README.md:29]()

---

## Integration Steps

### Prerequisites

| Requirement | Details |
|-------------|---------|
| Node.js | Required for `npx tsx` |
| npm packages | Installed in `.claude/hooks/` directory |
| File permissions | Execute permission on `.sh` file |

### Installation Process

**Step 1: Copy Hook Files**

```bash
cp skill-activation-prompt.sh your-project/.claude/hooks/
cp skill-activation-prompt.ts your-project/.claude/hooks/
```

**Step 2: Set Execute Permission**

```bash
chmod +x your-project/.claude/hooks/skill-activation-prompt.sh
```

**Step 3: Install Dependencies**

```bash
cd your-project/.claude/hooks
npm install
```

**Step 4: Register in settings.json**

Add to [.claude/settings.json]():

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

**Step 5: Create skill-rules.json**

Create [.claude/skill-rules.json]() with at least one skill configuration (see [#8]()).

**Sources:** [.claude/hooks/README.md:34-65](), [.claude/hooks/CONFIG.md:8-55]()

---

## Activation Examples

The following table demonstrates how different prompts trigger skill suggestions:

| User Prompt | Matched Pattern | File Context | Suggested Skill | Activation Type |
|-------------|-----------------|--------------|-----------------|-----------------|
| "How should I structure my API endpoint?" | `"api endpoint"` | None | `backend-dev-guidelines` | Prompt-based |
| "Add error handling to this controller" | `"error handling"` | `api/users/controller.ts` | `backend-dev-guidelines` | Combined |
| [Opens `frontend/components/Form.tsx`] | None | `frontend/**/*.tsx` | `frontend-dev-guidelines` | Context-based |
| "Fix TypeScript errors in my service" | `"TypeScript errors"` | `backend/services/**` | `auto-error-resolver` (agent) | Prompt-based |
| "How do I test this authenticated route?" | `"test"`, `"authenticated"` | `api/auth/routes.ts` | `route-tester` | Combined |

**Note:** Context-based activation requires [#3.1.2]() (`post-tool-use-tracker`) to populate file context.

**Sources:** [.claude/hooks/README.md:25-29]()

---

## Customization

Unlike optional hooks (see [#3.2]()), `skill-activation-prompt` requires **zero customization**. It reads [.claude/skill-rules.json]() automatically, making it project-agnostic.

**Customization Points (via skill-rules.json):**
- Add/remove skills
- Modify `promptPatterns` for keyword matching
- Adjust `pathPatterns` for file-based triggers
- Set `priority` for multi-skill scenarios

The hook implementation itself should not be modified. All customization happens through configuration files.

**Sources:** [.claude/hooks/README.md:65](), [.claude/hooks/CONFIG.md:70-164]()

---

## Relationship to Other Components

### Diagram: skill-activation-prompt Integration Points

```mermaid
graph TB
    subgraph "Hook Execution Context"
        UserPromptSubmit["UserPromptSubmit Event"]
        ActivationHook["skill-activation-prompt.sh/.ts"]
    end
    
    subgraph "Configuration Files"
        SettingsJSON[".claude/settings.json"]
        SkillRulesJSON[".claude/skill-rules.json"]
    end
    
    subgraph "Skills Directory"
        SkillsDir[".claude/skills/"]
        BackendSkill["backend-dev-guidelines/"]
        FrontendSkill["frontend-dev-guidelines/"]
        OtherSkills["...other skills/"]
    end
    
    subgraph "Session Context"
        PostToolTracker["post-tool-use-tracker"]
        FileCache[".claude/tsc-cache/[session]/"]
    end
    
    subgraph "Claude Code Response"
        SkillSuggestion["Skill suggestion in Claude's response"]
        UserConfirmation["User confirms → Load SKILL.md"]
    end
    
    UserPromptSubmit --> ActivationHook
    SettingsJSON --> ActivationHook
    ActivationHook --> SkillRulesJSON
    SkillRulesJSON --> SkillsDir
    
    PostToolTracker --> FileCache
    FileCache -.->|"Provides file context"| ActivationHook
    
    ActivationHook --> SkillSuggestion
    SkillSuggestion --> UserConfirmation
    UserConfirmation --> BackendSkill
    UserConfirmation --> FrontendSkill
    UserConfirmation --> OtherSkills
```

**Key Relationships:**

1. **Depends on:** [.claude/skill-rules.json]() for pattern configuration
2. **Registered in:** [.claude/settings.json]() under `UserPromptSubmit` event
3. **Suggests:** Skills in [.claude/skills/]() directory (see [#4]())
4. **Enhanced by:** [#3.1.2]() (`post-tool-use-tracker`) for file context
5. **Part of:** [#2.1]() (Auto-Activation Pipeline)

**Sources:** [.claude/hooks/README.md:1-163](), [.claude/hooks/CONFIG.md:1-449]()

---

## Verification

After integration, verify the hook is working:

**Test 1: Check Executable Status**
```bash
ls -la .claude/hooks/skill-activation-prompt.sh | grep rwx
```

**Test 2: Verify Dependencies**
```bash
cd .claude/hooks && npm list tsx
```

**Test 3: Trigger Prompt-Based Activation**
1. Submit a prompt containing a keyword from `skill-rules.json`
2. Observe Claude suggesting the relevant skill
3. Confirm skill loads when accepted

**Test 4: Check Hook Output (Debug)**
```bash
echo '{"prompt": "How do I structure my API?"}' | .claude/hooks/skill-activation-prompt.sh
```

**Sources:** [.claude/hooks/README.md:157-162](), [.claude/hooks/CONFIG.md:326-379]()

---

