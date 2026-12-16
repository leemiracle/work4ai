<!-- source: DeepWiki mcp.deepwiki.com · repo diet103/claude-code-infrastructure-showcase · page 9 Error Detection and Resolution Workflow · fetched 2026-11-19 -->

# Error Detection and Resolution Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/agents/auto-error-resolver.md](.claude/agents/auto-error-resolver.md)
- [.claude/hooks/post-tool-use-tracker.sh](.claude/hooks/post-tool-use-tracker.sh)
- [.claude/hooks/trigger-build-resolver.sh](.claude/hooks/trigger-build-resolver.sh)
- [.claude/hooks/tsc-check.sh](.claude/hooks/tsc-check.sh)

</details>



## Purpose and Scope

This document describes the complete error detection and resolution pipeline that runs automatically when files are edited in the Claude Code Infrastructure. The workflow consists of four sequential phases: (1) file tracking via `post-tool-use-tracker`, (2) TypeScript validation via `tsc-check`, (3) build error detection via `trigger-build-resolver`, and (4) automatic fixing via `auto-error-resolver` agent. This system ensures that TypeScript errors are caught immediately and resolved systematically.

For information about the hook system architecture and event types, see [Hooks System](#3). For details on individual hooks, see [Essential Hooks](#3.1) and [Optional Hooks](#3.2). For agent-specific documentation, see [Agents System](#5).

---

## Sequential Workflow Overview

**Diagram: Complete Error Detection and Resolution Pipeline**

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant PostTool as post-tool-use-tracker.sh
    participant Cache as .claude/tsc-cache/
    participant TscCheck as tsc-check.sh
    participant BuildRes as trigger-build-resolver.sh
    participant AutoErr as auto-error-resolver
    
    rect rgb(240, 240, 240)
        Note over User,Cache: PHASE 1: File Tracking (PostToolUse Event)
        User->>Claude: Edit files in backend/api/users.ts
        Claude->>PostTool: PostToolUse event triggered
        PostTool->>PostTool: detect_repo() extracts "backend"
        PostTool->>PostTool: get_tsc_command() determines "npx tsc --noEmit"
        PostTool->>PostTool: get_build_command() determines "npm run build"
        PostTool->>Cache: Write edited-files.log
        PostTool->>Cache: Write affected-repos.txt
        PostTool->>Cache: Write commands.txt
    end
    
    rect rgb(240, 240, 240)
        Note over User,Cache: PHASE 2: TypeScript Validation (Stop Event)
        User->>Claude: Click Stop button
        Claude->>TscCheck: Stop event triggered
        TscCheck->>Cache: Read affected-repos.txt
        TscCheck->>TscCheck: get_tsc_command() for each repo
        TscCheck->>TscCheck: Run "npx tsc --noEmit"
        alt Errors Found
            TscCheck->>Cache: Write last-errors.txt
            TscCheck->>Cache: Write tsc-commands.txt
            TscCheck->>Claude: Exit code 1 (blocks Stop)
            Claude->>User: Display error preview
        else No Errors
            TscCheck->>Claude: Exit code 0 (allows Stop)
        end
    end
    
    rect rgb(240, 240, 240)
        Note over User,BuildRes: PHASE 3: Build Error Detection (Stop Event)
        Claude->>BuildRes: Stop event triggered (parallel)
        BuildRes->>BuildRes: Check git status in 10 services
        BuildRes->>BuildRes: Detect changed services
        alt Changes Detected
            BuildRes->>AutoErr: Invoke build-error-resolver agent
        else No Changes
            BuildRes->>Claude: Skip (no action needed)
        end
    end
    
    rect rgb(240, 240, 240)
        Note over AutoErr,Cache: PHASE 4: Automatic Resolution
        AutoErr->>Cache: Read last-errors.txt
        AutoErr->>Cache: Read tsc-commands.txt
        AutoErr->>AutoErr: Analyze error patterns
        AutoErr->>AutoErr: Group by type (imports, types, etc.)
        loop Fix Errors
            AutoErr->>Claude: Edit/MultiEdit to fix issues
            AutoErr->>AutoErr: Run tsc command for verification
            alt Errors Remain
                AutoErr->>AutoErr: Continue fixing
            else All Fixed
                AutoErr->>User: Report success
            end
        end
    end
```

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:1-178](), [.claude/hooks/tsc-check.sh:1-173](), [.claude/hooks/trigger-build-resolver.sh:1-79](), [.claude/agents/auto-error-resolver.md:1-97]()

---

## Phase 1: Post-Tool File Tracking

The `post-tool-use-tracker.sh` hook executes after every `Edit`, `MultiEdit`, or `Write` tool operation. It builds a session cache that later phases use for validation and error resolution.

### Trigger Conditions

The hook processes only file modification tools and skips markdown files:

```
- Triggered by: Edit, MultiEdit, Write tools
- Skipped: Markdown files (.md, .markdown)
- Event type: PostToolUse
```

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:18-26]()

### Repository Detection

The `detect_repo()` function extracts the repository identifier from the file path:

**Diagram: Repository Detection Logic**

```mermaid
flowchart TD
    FilePath["File Path<br/>(e.g., backend/api/users.ts)"]
    RemoveRoot["Remove project root"]
    ExtractFirst["Extract first directory"]
    
    FilePath --> RemoveRoot
    RemoveRoot --> ExtractFirst
    
    ExtractFirst --> CheckPattern{Match Pattern?}
    
    CheckPattern -->|"frontend|client|web|app|ui"| ReturnFrontend["Return repo name"]
    CheckPattern -->|"backend|server|api|src|services"| ReturnBackend["Return repo name"]
    CheckPattern -->|"database|prisma|migrations"| ReturnDB["Return repo name"]
    CheckPattern -->|"packages"| ExtractPackage["Extract packages/{name}"]
    CheckPattern -->|"examples"| ExtractExample["Extract examples/{name}"]
    CheckPattern -->|"Root file"| ReturnRoot["Return 'root'"]
    CheckPattern -->|"Other"| ReturnUnknown["Return 'unknown'"]
    
    ExtractPackage --> ReturnPackage["Return 'packages/package-name'"]
    ExtractExample --> ReturnExample["Return 'examples/example-name'"]
```

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:32-85]()

### Build Command Discovery

The hook automatically determines build commands by inspecting project structure:

| Detection Method | Command Output | Precedence |
|-----------------|----------------|------------|
| Check `package.json` for `"build"` script | `cd {repo} && {pm} build` | Primary |
| Check for lock files | pnpm (pnpm-lock.yaml) > npm (package-lock.json) > yarn (yarn.lock) | Package manager |
| Check for Prisma schema | `cd {repo} && npx prisma generate` | Database repos |
| No build script found | Empty string | Fallback |

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:87-120]()

### TSC Command Discovery

The `get_tsc_command()` function determines the TypeScript compilation command:

**Diagram: TSC Command Detection Flow**

```mermaid
flowchart TD
    Start["Check repository"]
    CheckTsconfig{tsconfig.json<br/>exists?}
    
    Start --> CheckTsconfig
    
    CheckTsconfig -->|Yes| CheckApp{tsconfig.app.json<br/>exists?}
    CheckTsconfig -->|No| ReturnEmpty["Return empty string"]
    
    CheckApp -->|Yes| ReturnApp["npx tsc --project tsconfig.app.json --noEmit"]
    CheckApp -->|No| ReturnStandard["npx tsc --noEmit"]
```

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:122-141]()

### Cache Structure

The hook creates a session-specific cache directory at `.claude/tsc-cache/{session_id}/`:

| File | Format | Purpose |
|------|--------|---------|
| `edited-files.log` | `{timestamp}:{file_path}:{repo}` | Log of all edited files |
| `affected-repos.txt` | One repo per line | Unique list of changed repos |
| `commands.txt` | `{repo}:build:{command}` or `{repo}:tsc:{command}` | Cached build/tsc commands |

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:28-175]()

---

## Phase 2: TypeScript Validation

The `tsc-check.sh` hook runs on Stop events and validates TypeScript compilation for all affected repositories.

### Execution Context

```
Event: Stop (user clicks stop button)
Priority: Runs before trigger-build-resolver
Behavior: Can BLOCK the Stop event with exit code 1
```

**Sources:** [.claude/hooks/tsc-check.sh:1-10]()

### Repository Identification

The hook extracts repository names from file paths using patterns specific to the project structure:

**Diagram: Repo Identification in tsc-check**

```mermaid
flowchart LR
    ToolInput["Tool Input<br/>(Write/Edit/MultiEdit)"]
    ExtractPaths["Extract file_path(s)"]
    FilterTS["Filter .ts/.tsx/.js/.jsx files"]
    
    ToolInput --> ExtractPaths
    ExtractPaths --> FilterTS
    
    FilterTS --> GetRepo["get_repo_for_file()"]
    
    GetRepo --> CheckMatch{Matches known<br/>repo pattern?}
    
    CheckMatch -->|Yes| KnownRepos["email, exports, form,<br/>frontend, projects,<br/>uploads, users,<br/>utilities, events,<br/>database"]
    CheckMatch -->|No| Skip["Skip (empty string)"]
    
    KnownRepos --> Collect["Collect unique repos<br/>for validation"]
```

**Sources:** [.claude/hooks/tsc-check.sh:18-34](), [.claude/hooks/tsc-check.sh:83-101]()

### TSC Command Detection

The `get_tsc_command()` function determines the correct TypeScript configuration:

| Configuration File | Command | Use Case |
|-------------------|---------|----------|
| `tsconfig.app.json` | `npx tsc --project tsconfig.app.json --noEmit` | Vite/React projects |
| `tsconfig.build.json` | `npx tsc --project tsconfig.build.json --noEmit` | Build-specific config |
| `tsconfig.json` with references | `npx tsc --build --noEmit` | Project references setup |
| `tsconfig.json` (standard) | `npx tsc --noEmit` | Default TypeScript projects |

**Sources:** [.claude/hooks/tsc-check.sh:36-60]()

### Validation Loop

**Diagram: TypeScript Validation Process**

```mermaid
flowchart TD
    Start["tsc-check triggered"]
    CollectRepos["Collect repos from modified TS/JS files"]
    
    Start --> CollectRepos
    CollectRepos --> HasRepos{Repos to check?}
    
    HasRepos -->|No| Exit0["Exit 0 (allow Stop)"]
    HasRepos -->|Yes| Loop["For each repo"]
    
    Loop --> GetCmd["Get or cache TSC command"]
    GetCmd --> RunTsc["Run TSC command"]
    
    RunTsc --> CheckErrors{Exit code != 0<br/>OR contains<br/>'error TS'?}
    
    CheckErrors -->|Yes| RecordError["Increment ERROR_COUNT<br/>Append to ERROR_OUTPUT<br/>Add to FAILED_REPOS"]
    CheckErrors -->|No| OutputOK["Output ✅ OK"]
    
    RecordError --> NextRepo{More repos?}
    OutputOK --> NextRepo
    
    NextRepo -->|Yes| Loop
    NextRepo -->|No| CheckCount{ERROR_COUNT > 0?}
    
    CheckCount -->|Yes| SaveCache["Save to cache:<br/>- last-errors.txt<br/>- affected-repos.txt<br/>- tsc-commands.txt"]
    CheckCount -->|No| Exit0b["Exit 0 (allow Stop)"]
    
    SaveCache --> OutputError["Output error preview to stderr"]
    OutputError --> Exit1["Exit 1 (BLOCK Stop)"]
```

**Sources:** [.claude/hooks/tsc-check.sh:62-166]()

### Error Caching

When TypeScript errors are detected, the hook saves detailed information for the auto-error-resolver agent:

**Cache Files Written:**

| File | Content | Purpose |
|------|---------|---------|
| `last-errors.txt` | Full TSC output with error messages | Complete error context |
| `affected-repos.txt` | Space-separated list of failed repos | Target repositories |
| `tsc-commands.txt` | `{repo}: {tsc_command}` per line | Verification commands |

**Sources:** [.claude/hooks/tsc-check.sh:133-143]()

### Blocking Behavior

The hook uses exit code 1 to make errors visible and prevent the Stop event from completing:

```
Exit 0: TypeScript validation passed → Stop event continues
Exit 1: TypeScript errors found → Stop event BLOCKED → stderr output visible
```

The stderr output includes:
- Error count and affected repos
- Instruction to use `auto-error-resolver` agent
- Preview of first 10 errors
- "WE DO NOT LEAVE A MESS BEHIND" message

**Sources:** [.claude/hooks/tsc-check.sh:145-164]()

---

## Phase 3: Build Error Detection

The `trigger-build-resolver.sh` hook runs on Stop events in parallel with `tsc-check` and monitors git status for changes in specific service directories.

### Service Directory Configuration

The hook checks a hardcoded list of 10 service directories:

```bash
services_dirs=("email" "exports" "form" "frontend" "projects" 
               "uploads" "users" "utilities" "events" "database")
```

This configuration is **monorepo-specific** and requires customization for other project structures.

**Sources:** [.claude/hooks/trigger-build-resolver.sh:12-13]()

### Git Status Monitoring

**Diagram: Service Change Detection**

```mermaid
flowchart TD
    Start["trigger-build-resolver.sh triggered"]
    InitArray["Initialize services_with_changes[]"]
    
    Start --> InitArray
    InitArray --> Loop["For each service in services_dirs"]
    
    Loop --> CheckDir{Directory exists<br/>AND .git exists?}
    
    CheckDir -->|No| SkipService["Log: Not a git repo<br/>Continue to next"]
    CheckDir -->|Yes| ChangeDir["cd into service directory"]
    
    ChangeDir --> GitStatus["Run: git status --porcelain"]
    
    GitStatus --> HasChanges{Output<br/>non-empty?}
    
    HasChanges -->|Yes| AddService["Add service to<br/>services_with_changes[]"]
    HasChanges -->|No| LogNoChanges["Log: No changes"]
    
    AddService --> NextService{More services?}
    LogNoChanges --> NextService
    SkipService --> NextService
    
    NextService -->|Yes| Loop
    NextService -->|No| CheckArray{services_with_changes<br/>count > 0?}
    
    CheckArray -->|Yes| InvokeAgent["Invoke build-error-resolver agent<br/>with service list"]
    CheckArray -->|No| Exit0["Log: No changes<br/>Exit 0"]
    
    InvokeAgent --> TryCommand["Try: claude --agent build-error-resolver"]
    TryCommand --> CheckSuccess{Success?}
    
    CheckSuccess -->|No| AltCommand["Try: claude chat with agent instruction"]
    CheckSuccess -->|Yes| Exit0b["Exit 0"]
    AltCommand --> Exit0b
```

**Sources:** [.claude/hooks/trigger-build-resolver.sh:17-76]()

### Agent Invocation

The hook attempts to invoke the `build-error-resolver` agent using the Claude CLI:

```bash
# Primary attempt: Direct agent invocation
claude --agent build-error-resolver <<EOF
Build and fix errors in these specific services only: ${services_list}

Focus on these services in the monorepo structure. 
Each service has its own build process.
EOF

# Fallback: Alternative syntax
claude chat "Use the build-error-resolver agent to build and fix errors in: ${services_list}"
```

**Sources:** [.claude/hooks/trigger-build-resolver.sh:54-71]()

### Debug Logging

All execution details are logged to `/tmp/claude-hook-debug.log`:

```
- Hook trigger timestamp
- Arguments and stdin content
- CLAUDE_PROJECT_DIR value
- Each service directory check result
- Git status output for changed services
- Agent invocation attempts and exit codes
```

**Sources:** [.claude/hooks/trigger-build-resolver.sh:2-78]()

---

## Phase 4: Automatic Error Resolution

The `auto-error-resolver` agent reads cached error information and systematically fixes TypeScript compilation errors.

### Agent Configuration

```yaml
name: auto-error-resolver
description: Automatically fix TypeScript compilation errors
tools: Read, Write, Edit, MultiEdit, Bash
```

**Sources:** [.claude/agents/auto-error-resolver.md:1-5]()

### Cache Reading

The agent reads three key files from the tsc-cache directory:

**Diagram: Cache File Usage**

```mermaid
flowchart LR
    Agent["auto-error-resolver agent"]
    
    Agent --> ReadErrors["Read: ~/.claude/tsc-cache/{session_id}/<br/>last-errors.txt"]
    Agent --> ReadRepos["Read: ~/.claude/tsc-cache/{session_id}/<br/>affected-repos.txt"]
    Agent --> ReadCommands["Read: ~/.claude/tsc-cache/{session_id}/<br/>tsc-commands.txt"]
    
    ReadErrors --> ErrorInfo["Full TypeScript error output<br/>with file paths and line numbers"]
    ReadRepos --> RepoList["List of repositories<br/>that failed validation"]
    ReadCommands --> CmdMap["TSC command per repository<br/>for verification"]
    
    ErrorInfo --> Analyze["Analyze errors"]
    RepoList --> Analyze
    CmdMap --> Verify["Verify fixes"]
```

**Sources:** [.claude/agents/auto-error-resolver.md:11-14]()

### Error Analysis Strategy

The agent groups errors by type and prioritizes based on cascading effects:

| Priority | Error Type | Rationale |
|----------|-----------|-----------|
| 1 | Missing imports | May cause type resolution failures |
| 2 | Missing dependencies | Required for import resolution |
| 3 | Type mismatches | Core TypeScript errors |
| 4 | Property errors | Often caused by incorrect types |
| 5 | Other issues | Remaining problems |

**Sources:** [.claude/agents/auto-error-resolver.md:22-31]()

### Fix Patterns

**Common Error Patterns and Resolutions:**

| Error Pattern | Fix Strategy | Example |
|--------------|--------------|---------|
| `Cannot find module` | Verify import path, check module existence, install missing packages | Correct relative paths, add to package.json |
| `Type 'X' is not assignable to type 'Y'` | Check function signatures, verify interface implementations, add type annotations | Update type definitions |
| `Property 'X' does not exist on type 'Y'` | Check for typos, verify object structure, add missing properties to interfaces | Extend interface or correct property name |

**Sources:** [.claude/agents/auto-error-resolver.md:38-54]()

### Verification Loop

**Diagram: Fix and Verify Cycle**

```mermaid
flowchart TD
    Start["Agent reads error cache"]
    GroupErrors["Group errors by type:<br/>1. Imports<br/>2. Dependencies<br/>3. Type mismatches<br/>4. Property errors"]
    
    Start --> GroupErrors
    GroupErrors --> SelectError["Select next error to fix"]
    
    SelectError --> AnalyzeError["Analyze error:<br/>- File path and line number<br/>- Error message<br/>- Context"]
    
    AnalyzeError --> DetermineStrategy["Determine fix strategy"]
    
    DetermineStrategy --> ApplyFix["Apply fix:<br/>- Edit for single file<br/>- MultiEdit for similar issues<br/>across multiple files"]
    
    ApplyFix --> GetTscCmd["Get TSC command from<br/>tsc-commands.txt"]
    
    GetTscCmd --> RunVerify["Run TSC command for verification"]
    
    RunVerify --> CheckResult{TypeScript<br/>errors remain?}
    
    CheckResult -->|Yes| MoreErrors{Different<br/>errors than before?}
    CheckResult -->|No| AllFixed{More errors<br/>in queue?}
    
    MoreErrors -->|Yes| ProgressMade["Log progress<br/>Continue fixing"]
    MoreErrors -->|No| InvestigateIssue["Investigate why fix didn't work"]
    
    ProgressMade --> SelectError
    InvestigateIssue --> SelectError
    
    AllFixed -->|Yes| SelectError
    AllFixed -->|No| ReportSuccess["Report completion:<br/>Summary of fixes applied"]
```

**Sources:** [.claude/agents/auto-error-resolver.md:8-36](), [.claude/agents/auto-error-resolver.md:63-96]()

### Service Log Integration

For projects using PM2 process management, the agent can check runtime logs:

```bash
# Real-time logs
pm2 logs [service-name]

# Last 100 lines
pm2 logs [service-name] --lines 100

# Error logs
tail -n 50 [service]/logs/[service]-error.log
```

Monitored services: `frontend`, `form`, `email`, `users`, `projects`, `uploads`

**Sources:** [.claude/agents/auto-error-resolver.md:16-20]()

### Guidelines for Quality Fixes

The agent follows strict principles:

```
✓ ALWAYS verify fixes by running the correct TSC command
✓ Fix the root cause over adding @ts-ignore
✓ Create proper type definitions when types are missing
✓ Keep fixes minimal and focused on the errors
✗ Don't refactor unrelated code
```

**Sources:** [.claude/agents/auto-error-resolver.md:56-61]()

---

## Cache Directory Structure

The complete cache structure created by the workflow:

```
$HOME/.claude/tsc-cache/
└── {session_id}/
    ├── edited-files.log              # Created by: post-tool-use-tracker
    │   Format: {timestamp}:{file_path}:{repo}
    │
    ├── affected-repos.txt            # Created by: post-tool-use-tracker & tsc-check
    │   Format: One repo per line
    │
    ├── commands.txt                  # Created by: post-tool-use-tracker
    │   Format: {repo}:build:{command} or {repo}:tsc:{command}
    │
    ├── last-errors.txt              # Created by: tsc-check
    │   Format: Full TypeScript error output
    │
    ├── tsc-commands.txt             # Created by: tsc-check
    │   Format: {repo}: {tsc_command}
    │
    └── {repo}-tsc-cmd.cache         # Created by: tsc-check (one per repo)
        Format: Single line with cached TSC command
```

**Cleanup:** Cache directories older than 7 days are automatically removed.

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:28-175](), [.claude/hooks/tsc-check.sh:9-171](), [.claude/agents/auto-error-resolver.md:11-14]()

---

## Integration with Hook System

### Event Mapping in settings.json

The workflow hooks are mapped to specific events:

```json
{
  "hooks": {
    "UserPromptSubmit": [".claude/hooks/skill-activation-prompt.sh"],
    "PostToolUse": [".claude/hooks/post-tool-use-tracker.sh"],
    "Stop": [
      ".claude/hooks/tsc-check.sh",
      ".claude/hooks/trigger-build-resolver.sh"
    ]
  }
}
```

**Execution order on Stop event:**
1. `tsc-check.sh` runs first (can block with exit code 1)
2. `trigger-build-resolver.sh` runs in parallel
3. Both complete before Stop event proceeds (unless blocked)

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:1-5](), [.claude/hooks/tsc-check.sh:1-10](), [.claude/hooks/trigger-build-resolver.sh:1-6]()

### Customization Requirements

| Component | Customization Level | Reason |
|-----------|-------------------|--------|
| `post-tool-use-tracker.sh` | Minimal | Generic repository patterns work for most projects |
| `tsc-check.sh` | Moderate | May need to adjust known repo list at lines 26-29 |
| `trigger-build-resolver.sh` | Heavy | Hardcoded service list (line 13) is monorepo-specific |
| `auto-error-resolver.md` | None | Reads cache files generically |

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:43-84](), [.claude/hooks/tsc-check.sh:25-30](), [.claude/hooks/trigger-build-resolver.sh:12-13]()

---

## Example Workflow Execution

**Complete workflow for a file edit:**

| Step | Component | Action | Output |
|------|-----------|--------|--------|
| 1 | User | Edit `backend/api/users.ts` | File modified |
| 2 | `post-tool-use-tracker.sh` | Detect repo: `backend` | Cache updated |
| 3 | `post-tool-use-tracker.sh` | Determine TSC: `npx tsc --noEmit` | `commands.txt` written |
| 4 | User | Click Stop button | Stop event triggered |
| 5 | `tsc-check.sh` | Read cache, run `npx tsc --noEmit` | Find 3 errors in `backend` |
| 6 | `tsc-check.sh` | Save errors to `last-errors.txt` | Exit code 1 (BLOCKED) |
| 7 | Claude | Display error preview in UI | User sees errors |
| 8 | `trigger-build-resolver.sh` | Check git status in 10 services | Detect changes in `backend` |
| 9 | `trigger-build-resolver.sh` | Invoke `build-error-resolver` agent | Agent starts |
| 10 | `auto-error-resolver` | Read `last-errors.txt` | Parse 3 TypeScript errors |
| 11 | `auto-error-resolver` | Fix missing import | Edit file |
| 12 | `auto-error-resolver` | Fix type mismatch | Edit file |
| 13 | `auto-error-resolver` | Fix property error | Edit file |
| 14 | `auto-error-resolver` | Run `npx tsc --noEmit` for verification | No errors found |
| 15 | `auto-error-resolver` | Report success | Workflow complete |

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:1-178](), [.claude/hooks/tsc-check.sh:1-173](), [.claude/hooks/trigger-build-resolver.sh:1-79](), [.claude/agents/auto-error-resolver.md:1-97]()