<!-- source: DeepWiki mcp.deepwiki.com · repo diet103/claude-code-infrastructure-showcase · extra page trigger-build-resolver · fetched 2026-11-19 -->

# trigger-build-resolver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/CONFIG.md](.claude/hooks/CONFIG.md)
- [.claude/hooks/README.md](.claude/hooks/README.md)
- [.claude/hooks/trigger-build-resolver.sh](.claude/hooks/trigger-build-resolver.sh)

</details>



## Purpose and Scope

The `trigger-build-resolver` hook is an **optional Stop hook** that provides build orchestration for multi-service monorepo structures. When the user clicks stop, this hook detects which services have uncommitted changes via `git status`, aggregates them, and automatically invokes the `build-error-resolver` agent to address compilation failures across affected services.

This hook is **monorepo-specific** and requires **heavy customization** to match your project's service structure. For information about the TypeScript validation that typically precedes this hook, see [tsc-check](#3.2.1). For details on the agent that this hook invokes, see [auto-error-resolver](#5.1). For guidance on when to integrate optional hooks, see [Phase 4: Optional Components](#7.4).

**Sources:** [.claude/hooks/README.md:141-148](), [.claude/hooks/trigger-build-resolver.sh:1-79]()

---

## Hook Characteristics

| Property | Value |
|----------|-------|
| **Event Type** | `Stop` |
| **Execution Order** | After `tsc-check` in typical configurations |
| **Customization Level** | ⚠️⚠️⚠️ Heavy (hardcoded service names) |
| **Dependencies** | Git repositories per service, `build-error-resolver` agent |
| **Blocks Stop Event** | No (runs asynchronously) |
| **Works Out-of-Box** | ❌ No - requires service name customization |

**Sources:** [.claude/hooks/README.md:141-148](), [.claude/hooks/trigger-build-resolver.sh:12-14]()

---

## Execution Flow Overview

**Diagram: trigger-build-resolver Hook Execution Pipeline**

```mermaid
sequenceDiagram
    participant User
    participant Claude as "Claude Code"
    participant Hook as "trigger-build-resolver.sh"
    participant Git as "git status"
    participant Logger as "/tmp/claude-hook-debug.log"
    participant Agent as "build-error-resolver agent"

    User->>Claude: "Click Stop button"
    Claude->>Hook: "Trigger Stop event"
    
    Hook->>Logger: "echo Hook triggered at $(date)"
    Hook->>Logger: "echo CLAUDE_PROJECT_DIR: $CLAUDE_PROJECT_DIR"
    
    rect rgb(240, 240, 240)
        Note over Hook,Git: Service Detection Loop
        loop "For each service in services_dirs[]"
            Hook->>Hook: "Check $CLAUDE_PROJECT_DIR/$service exists"
            Hook->>Hook: "Check .git directory exists"
            Hook->>Git: "cd $service && git status --porcelain"
            Git-->>Hook: "Return uncommitted changes"
            Hook->>Logger: "Log changes for $service"
            Hook->>Hook: "Add to services_with_changes[]"
        end
    end
    
    rect rgb(240, 240, 240)
        Note over Hook,Agent: Agent Invocation
        Hook->>Hook: "Check ${#services_with_changes[@]} -gt 0"
        Hook->>Logger: "echo Changes detected in: $services_list"
        Hook->>Agent: "claude --agent build-error-resolver"
        Note over Agent: "Build and fix errors in<br/>these specific services only:<br/>${services_list}"
        Hook->>Logger: "echo Claude command completed with exit code: $?"
    end
    
    Hook->>Claude: "exit 0 (always succeeds)"
```

**Sources:** [.claude/hooks/trigger-build-resolver.sh:1-79]()

---

## Hardcoded Service Structure

The hook checks exactly **10 service directories** by name. This is the primary customization point.

**Diagram: Service Detection Logic**

```mermaid
graph TB
    Start["trigger-build-resolver.sh<br/>Stop event triggered"]
    
    DefineServices["services_dirs=()<br/>Line 13"]
    Email["email"]
    Exports["exports"]
    Form["form"]
    Frontend["frontend"]
    Projects["projects"]
    Uploads["uploads"]
    Users["users"]
    Utilities["utilities"]
    Events["events"]
    Database["database"]
    
    DefineServices --> Email
    DefineServices --> Exports
    DefineServices --> Form
    DefineServices --> Frontend
    DefineServices --> Projects
    DefineServices --> Uploads
    DefineServices --> Users
    DefineServices --> Utilities
    DefineServices --> Events
    DefineServices --> Database
    
    Start --> DefineServices
    
    CheckLoop["for service in services_dirs[]<br/>Line 17"]
    
    DefineServices --> CheckLoop
    
    BuildPath["service_path=<br/>$CLAUDE_PROJECT_DIR/$service<br/>Line 18"]
    
    CheckLoop --> BuildPath
    
    CheckExists{"[ -d $service_path ]<br/>Line 22"}
    
    BuildPath --> CheckExists
    
    CheckGit{"[ -d $service_path/.git ]<br/>Line 22"}
    
    CheckExists -->|"Yes"| CheckGit
    CheckExists -->|"No"| Skip["Log: Not a git repository<br/>or doesn't exist<br/>Line 37"]
    
    GitStatus["cd $service_path<br/>git status --porcelain<br/>Lines 26-27"]
    
    CheckGit -->|"Yes"| GitStatus
    CheckGit -->|"No"| Skip
    
    CheckChanges{"[ -n $git_status ]<br/>Line 29"}
    
    GitStatus --> CheckChanges
    
    AddToList["services_with_changes+=($service)<br/>Line 32"]
    NoChanges["Log: No changes<br/>Line 34"]
    
    CheckChanges -->|"Has changes"| AddToList
    CheckChanges -->|"Empty"| NoChanges
    
    AddToList --> CheckLoop
    NoChanges --> CheckLoop
    Skip --> CheckLoop
```

**Sources:** [.claude/hooks/trigger-build-resolver.sh:12-39]()

---

## Git Change Detection

The hook uses `git status --porcelain` to identify uncommitted changes in each service's repository.

**Code Entity Mapping:**

| Variable | Type | Purpose | Line Reference |
|----------|------|---------|----------------|
| `services_dirs` | Bash array | List of service directory names | [.claude/hooks/trigger-build-resolver.sh:13]() |
| `services_with_changes` | Bash array | Accumulates services with git changes | [.claude/hooks/trigger-build-resolver.sh:14]() |
| `service_path` | String | Full path to service: `$CLAUDE_PROJECT_DIR/$service` | [.claude/hooks/trigger-build-resolver.sh:18]() |
| `git_status` | String | Output of `git status --porcelain` | [.claude/hooks/trigger-build-resolver.sh:27]() |
| `services_list` | String | Comma-separated list for agent prompt | [.claude/hooks/trigger-build-resolver.sh:47]() |

**Example Git Status Output:**

```bash
# For service_path="$CLAUDE_PROJECT_DIR/users"
$ cd users && git status --porcelain
 M src/controllers/UserController.ts
 M src/services/UserService.ts
?? src/utils/newHelper.ts
```

If non-empty, `users` is added to `services_with_changes[]`.

**Sources:** [.claude/hooks/trigger-build-resolver.sh:17-39]()

---

## Agent Invocation Mechanism

When services with changes are detected, the hook invokes the `build-error-resolver` agent using the Claude CLI.

**Diagram: Agent Invocation Flow**

```mermaid
graph TB
    CheckArray{"${#services_with_changes[@]}<br/>-gt 0<br/>Line 46"}
    
    BuildList["services_list=<br/>$(IFS=', '; echo ${services_with_changes[*]})<br/>Line 47"]
    
    LogMessage["echo Changes detected in: $services_list<br/>Lines 48-49"]
    
    CheckCLI{"command -v claude<br/>>/dev/null 2>&1<br/>Line 55"}
    
    CheckArray -->|"Yes (changes found)"| BuildList
    CheckArray -->|"No (no changes)"| Skip["echo No services with changes<br/>Line 74-75"]
    
    BuildList --> LogMessage
    LogMessage --> CheckCLI
    
    AgentInvoke["claude --agent build-error-resolver<br/>Line 57"]
    
    CheckCLI -->|"Claude CLI found"| AgentInvoke
    CheckCLI -->|"Not found"| LogError["echo Claude CLI not found in PATH<br/>Line 69"]
    
    AgentPrompt["Build and fix errors in<br/>these specific services only:<br/>${services_list}<br/><br/>Focus on these services in<br/>the monorepo structure.<br/>Lines 58-60"]
    
    AgentInvoke --> AgentPrompt
    
    CheckExit{"$? -ne 0<br/>Line 64"}
    
    AgentPrompt --> CheckExit
    
    Fallback["claude chat<br/>Use the build-error-resolver agent<br/>to build and fix errors in: ${services_list}<br/>Line 66"]
    
    CheckExit -->|"Failed"| Fallback
    CheckExit -->|"Success"| LogExit["echo Claude command completed<br/>with exit code: $?<br/>Line 72"]
    
    Fallback --> LogExit
    
    Exit0["exit 0<br/>Line 79"]
    
    LogExit --> Exit0
    Skip --> Exit0
    LogError --> Exit0
```

**Key Implementation Details:**

- **Primary invocation method:** `claude --agent build-error-resolver` [.claude/hooks/trigger-build-resolver.sh:57]()
- **Fallback method:** `claude chat "Use the build-error-resolver agent..."` [.claude/hooks/trigger-build-resolver.sh:66]()
- **Always exits 0:** Does not block Stop event, even if agent invocation fails [.claude/hooks/trigger-build-resolver.sh:79]()

**Sources:** [.claude/hooks/trigger-build-resolver.sh:46-79]()

---

## Debug Logging Structure

The hook logs extensively to `/tmp/claude-hook-debug.log` for troubleshooting.

**Log Output Structure:**

```bash
# Timestamp and basic info
Hook triggered at Mon Jan 15 14:32:10 PST 2024
Args: 
Stdin:

# Environment context
=== DEBUG SECTION ===
CLAUDE_PROJECT_DIR: /Users/dev/my-project
Current working directory: /Users/dev/my-project

# Per-service checking
Checking service: email at /Users/dev/my-project/email
  -> Is a git repository
  -> Has changes:
     M src/email.service.ts
Checking service: exports at /Users/dev/my-project/exports
  -> Not a git repository or doesn't exist
Checking service: users at /Users/dev/my-project/users
  -> Is a git repository
  -> No changes

# Aggregation result
Services with changes: email frontend users

# Agent invocation
Changes detected in: email, frontend, users — triggering build-error-resolver...
Attempting to run claude with sub-agent...
Claude command completed with exit code: 0
=== END DEBUG SECTION ===
```

**Log Entry Points:**

| Log Statement | Line | Purpose |
|---------------|------|---------|
| `echo "Hook triggered at $(date)"` | [.claude/hooks/trigger-build-resolver.sh:2]() | Execution timestamp |
| `echo "CLAUDE_PROJECT_DIR: $CLAUDE_PROJECT_DIR"` | [.claude/hooks/trigger-build-resolver.sh:9]() | Environment verification |
| `echo "Checking service: $service at $service_path"` | [.claude/hooks/trigger-build-resolver.sh:19]() | Service enumeration |
| `echo "Services with changes: ${services_with_changes[@]}"` | [.claude/hooks/trigger-build-resolver.sh:44]() | Detection summary |
| `echo "Claude command completed with exit code: $?"` | [.claude/hooks/trigger-build-resolver.sh:72]() | Agent invocation result |

**Sources:** [.claude/hooks/trigger-build-resolver.sh:1-79]()

---

## Customization Requirements

This hook **requires heavy customization** to work with your monorepo structure.

### Required Changes

**1. Update Service Names (Line 13)**

Replace the 10 hardcoded service names with your actual service directories:

```bash
# Original - Line 13
services_dirs=("email" "exports" "form" "frontend" "projects" "uploads" "users" "utilities" "events" "database")

# Example customization for different monorepo
services_dirs=("api" "web" "auth" "payments" "notifications" "admin" "mobile-backend")
```

**2. Verify Directory Structure Assumptions**

The hook assumes each service is:
- A **direct child** of `$CLAUDE_PROJECT_DIR` (e.g., `$CLAUDE_PROJECT_DIR/email`)
- A **separate git repository** with its own `.git` directory
- Named exactly as listed in `services_dirs[]`

**Alternative Project Structures:**

| Structure | Requires Hook Modification |
|-----------|---------------------------|
| Monorepo with `packages/` subdirectory | ✅ Yes - update path construction at [.claude/hooks/trigger-build-resolver.sh:18]() |
| Single git repo with multiple services | ✅ Yes - remove git check at [.claude/hooks/trigger-build-resolver.sh:22]() |
| Nx workspace with `apps/` and `libs/` | ✅ Yes - check both directories |
| Services in nested subdirectories | ✅ Yes - update path joining logic |

**Sources:** [.claude/hooks/trigger-build-resolver.sh:12-39](), [.claude/hooks/README.md:141-148]()

---

## Integration with Hook Ecosystem

**Diagram: Position in Hook Execution Chain**

```mermaid
graph LR
    PostToolUse["post-tool-use-tracker.sh<br/>PostToolUse event<br/>Caches file changes"]
    
    StopEvent["User clicks Stop<br/>Stop event triggered"]
    
    TscCheck["tsc-check.sh<br/>Stop hook 1<br/>Validates TypeScript"]
    
    BuildResolver["trigger-build-resolver.sh<br/>Stop hook 2<br/>Detects changed services"]
    
    ErrorReminder["error-handling-reminder.sh<br/>Stop hook 3<br/>Provides guidance"]
    
    Agent["build-error-resolver agent<br/>Fixes compilation errors"]
    
    PostToolUse -->|"Builds cache"| TscCheck
    StopEvent --> TscCheck
    TscCheck -->|"Creates tsc-cache"| BuildResolver
    BuildResolver -->|"May invoke"| Agent
    BuildResolver --> ErrorReminder
    
    style BuildResolver fill:#f5f5f5
```

**Typical settings.json Configuration:**

```json
{
  "hooks": {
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
          },
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/error-handling-reminder.sh"
          }
        ]
      }
    ]
  }
}
```

**Execution Order Rationale:**

1. **tsc-check** runs first to validate TypeScript and create error cache
2. **trigger-build-resolver** runs second to detect services needing builds
3. **error-handling-reminder** runs last to provide context-specific guidance

**Sources:** [.claude/hooks/README.md:141-148](), [.claude/hooks/CONFIG.md:35-54]()

---

## When to Use This Hook

### ✅ Use trigger-build-resolver if:

- You have a **multi-service monorepo** with independent git repositories
- Each service can be built/validated independently
- You want **automated error resolution** across multiple services
- You experience frequent TypeScript errors across service boundaries

### ❌ Skip trigger-build-resolver if:

- You have a **single-service project** (hook adds unnecessary complexity)
- Services are in a **single git repository** (service detection won't work)
- You prefer **manual error resolution** (agent invocation may be disruptive)
- You're in the **initial integration phase** (add after essential hooks work)

**Alternative Approaches:**

| Project Type | Recommended Approach |
|--------------|----------------------|
| Single service | Use only [tsc-check](#3.2.1) for validation |
| Single git repo with multiple packages | Customize git check logic or skip this hook |
| Microservices with CI/CD | Rely on CI pipeline instead of local hook |
| Early integration | Start with [essential hooks](#3.1) only |

**Sources:** [.claude/hooks/README.md:113-148]()

---

## Example: Service Detection Output

For a monorepo with the default 10 services, if user edits files in `email/` and `users/`:

**Git Status Results:**

```
# email service
$ cd /project/email && git status --porcelain
 M src/email.service.ts
 M src/templates/welcome.html

# users service  
$ cd /project/users && git status --porcelain
 M src/controllers/UserController.ts
?? src/middleware/newAuth.ts

# All other services return empty (no changes)
```

**Hook Behavior:**

1. `services_with_changes[]` = `["email", "users"]`
2. `services_list` = `"email, users"`
3. Agent invocation:
   ```bash
   claude --agent build-error-resolver <<EOF
   Build and fix errors in these specific services only: email, users
   
   Focus on these services in the monorepo structure. Each service has its own build process.
   EOF
   ```

**Sources:** [.claude/hooks/trigger-build-resolver.sh:26-60]()

---

## Debugging and Troubleshooting

### Check Debug Log

All execution details are logged to `/tmp/claude-hook-debug.log`:

```bash
# View full log
cat /tmp/claude-hook-debug.log

# Tail log in real-time
tail -f /tmp/claude-hook-debug.log

# Search for specific service
grep "Checking service: email" /tmp/claude-hook-debug.log
```

### Common Issues

| Symptom | Cause | Solution |
|---------|-------|----------|
| "No services with changes" (but you made changes) | Service name mismatch | Verify names in `services_dirs[]` match directory names |
| "Not a git repository or doesn't exist" | Missing `.git` directory | Each service must be its own git repo, or customize line 22 |
| "Claude CLI not found in PATH" | Claude CLI not installed | Install Claude CLI or agent won't invoke |
| Agent invokes for wrong services | Path detection incorrect | Check `$CLAUDE_PROJECT_DIR` environment variable |
| Hook doesn't run at all | Not registered in settings.json | Add to `"Stop"` hooks array |

### Manual Testing

Test the hook without triggering a Stop event:

```bash
# Set required environment variable
export CLAUDE_PROJECT_DIR=/path/to/your/project

# Make some changes to test services
cd $CLAUDE_PROJECT_DIR/email
echo "// test change" >> src/test.ts

# Run hook manually
bash .claude/hooks/trigger-build-resolver.sh

# Check what was detected
tail -20 /tmp/claude-hook-debug.log
```

**Sources:** [.claude/hooks/trigger-build-resolver.sh:1-79](), [.claude/hooks/README.md:151-163]()

---

## Performance Considerations

**Git Status Performance:**

- Each service requires a `cd` and `git status` call [.claude/hooks/trigger-build-resolver.sh:26-27]()
- With 10 services, this means 10 subprocess invocations
- Typical execution time: **100-300ms total** for responsive git repos

**Optimization Strategies:**

1. **Reduce service count:** Only check services actively being developed
2. **Parallel execution:** Modify loop to run `git status` in background
3. **Skip known-unchanged:** Add skip logic for services without TypeScript

**Example Parallel Optimization:**

```bash
# Instead of sequential loop (lines 17-39)
for service in "${services_dirs[@]}"; do
    (
        # Run in subshell background
        service_path="$CLAUDE_PROJECT_DIR/$service"
        if [ -d "$service_path/.git" ]; then
            cd "$service_path"
            if [ -n "$(git status --porcelain)" ]; then
                echo "$service"
            fi
        fi
    ) &
done
wait  # Wait for all background jobs
```

**Sources:** [.claude/hooks/trigger-build-resolver.sh:17-39]()

---

## Related Components

- **[tsc-check](#3.2.1)** - Runs before this hook to validate TypeScript
- **[auto-error-resolver](#5.1)** - Agent invoked by this hook for error resolution
- **[post-tool-use-tracker](#3.1.2)** - Creates cache used by tsc-check
- **[Optional Hooks](#3.2)** - Overview of all Stop hooks
- **[Phase 4: Optional Components](#7.4)** - When to add optional hooks during integration

**Sources:** [.claude/hooks/README.md:141-148]()

---

