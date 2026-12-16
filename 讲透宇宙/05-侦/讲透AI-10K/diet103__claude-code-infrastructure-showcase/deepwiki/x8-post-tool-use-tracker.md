<!-- source: DeepWiki mcp.deepwiki.com · repo diet103/claude-code-infrastructure-showcase · extra page post-tool-use-tracker · fetched 2026-11-19 -->

# post-tool-use-tracker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/CONFIG.md](.claude/hooks/CONFIG.md)
- [.claude/hooks/README.md](.claude/hooks/README.md)
- [.claude/hooks/post-tool-use-tracker.sh](.claude/hooks/post-tool-use-tracker.sh)

</details>



## Purpose and Scope

The `post-tool-use-tracker` hook is one of two essential hooks that enable auto-activation and context management in the Claude Code Infrastructure system. This hook executes after Edit, MultiEdit, or Write tool operations complete, tracking which files were modified and maintaining a session-scoped cache of project structure information.

The hook's primary responsibilities are:
- Detecting which repository/service a modified file belongs to
- Determining appropriate build and TypeScript validation commands
- Creating persistent cache files that downstream hooks consume
- Maintaining a log of edited files and affected repositories per session

This hook works universally across project structures with no customization required. For information about the companion prompt-based activation hook, see [skill-activation-prompt](#3.1.1). For details on how this hook's cache is consumed by validation hooks, see [tsc-check](#3.2.1) and [trigger-build-resolver](#3.2.2).

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:1-178](), [.claude/hooks/README.md:69-110]()

---

## Hook Trigger and Execution Flow

### Event Registration

The hook is registered in `.claude/settings.json` to respond to `PostToolUse` events with a matcher for specific tool types:

```json
{
  "hooks": {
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

### Execution Pipeline

```mermaid
graph TB
    ToolComplete["PostToolUse Event Triggered"]
    ReadStdin["Read JSON from stdin<br/>(tool_info)"]
    ExtractData["Extract tool_name, file_path, session_id"]
    ToolCheck{"tool_name matches<br/>Edit|MultiEdit|Write?"}
    PathCheck{"file_path exists?"}
    MarkdownCheck{"file_path ends in<br/>.md or .markdown?"}
    
    DetectRepo["detect_repo(file_path)"]
    RepoCheck{"repo == 'unknown'<br/>or empty?"}
    
    LogFile["Append to edited-files.log:<br/>timestamp:file_path:repo"]
    UpdateRepos["Update affected-repos.txt:<br/>Add repo if not present"]
    
    GetBuild["get_build_command(repo)"]
    GetTsc["get_tsc_command(repo)"]
    
    StoreCommands["Append to commands.txt.tmp:<br/>repo:build:command<br/>repo:tsc:command"]
    Deduplicate["sort -u commands.txt.tmp<br/> > commands.txt"]
    
    ExitSkip["exit 0 (skip)"]
    ExitClean["exit 0 (success)"]
    
    ToolComplete --> ReadStdin
    ReadStdin --> ExtractData
    ExtractData --> ToolCheck
    ToolCheck -->|No| ExitSkip
    ToolCheck -->|Yes| PathCheck
    PathCheck -->|No| ExitSkip
    PathCheck -->|Yes| MarkdownCheck
    MarkdownCheck -->|Yes| ExitSkip
    MarkdownCheck -->|No| DetectRepo
    DetectRepo --> RepoCheck
    RepoCheck -->|Yes| ExitSkip
    RepoCheck -->|No| LogFile
    LogFile --> UpdateRepos
    UpdateRepos --> GetBuild
    GetBuild --> GetTsc
    GetTsc --> StoreCommands
    StoreCommands --> Deduplicate
    Deduplicate --> ExitClean
```

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:8-26](), [.claude/hooks/post-tool-use-tracker.sh:143-176]()

### Skip Conditions

The hook exits early (status 0) under these conditions:

| Condition | Check Location | Reason |
|-----------|---------------|--------|
| Tool name not Edit/MultiEdit/Write | Line 19 | Only track file modifications |
| No file path in tool input | Line 19 | Cannot process without path |
| File is markdown (`.md`, `.markdown`) | Line 24-26 | Documentation changes don't affect builds |
| Detected repo is "unknown" or empty | Line 147-149 | Cannot cache without repo context |

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:18-26](), [.claude/hooks/post-tool-use-tracker.sh:146-149]()

---

## Cache Directory Structure

### Session-Scoped Cache Location

The hook creates a session-specific cache at:

```
$CLAUDE_PROJECT_DIR/.claude/tsc-cache/${session_id:-default}/
```

If no session ID is provided, it defaults to "default". This structure allows multiple concurrent Claude Code sessions to maintain separate caches.

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:29-30]()

### Cache File Contents

```mermaid
graph LR
    CacheDir[".claude/tsc-cache/session-xyz/"]
    
    EditedLog["edited-files.log"]
    ReposFile["affected-repos.txt"]
    CommandsFile["commands.txt"]
    TmpFile["commands.txt.tmp"]
    
    CacheDir --> EditedLog
    CacheDir --> ReposFile
    CacheDir --> CommandsFile
    CacheDir --> TmpFile
    
    EditedLog --> LogFormat["Format:<br/>timestamp:file_path:repo<br/>Example:<br/>1704067200:backend/api/users.ts:backend"]
    
    ReposFile --> RepoFormat["Format:<br/>One repo per line<br/>Example:<br/>backend<br/>frontend<br/>packages/shared"]
    
    CommandsFile --> CmdFormat["Format:<br/>repo:type:command<br/>Example:<br/>backend:build:cd backend && npm run build<br/>backend:tsc:cd backend && npx tsc --noEmit"]
    
    TmpFile --> TmpNote["Temporary file<br/>Sorted and deduped<br/>into commands.txt"]
```

| File | Purpose | Format | Consuming Hooks |
|------|---------|--------|-----------------|
| `edited-files.log` | Historical record of all file edits | `timestamp:file_path:repo` | Debugging, analytics |
| `affected-repos.txt` | List of unique repos touched this session | One repo per line | [tsc-check](#3.2.1), [trigger-build-resolver](#3.2.2) |
| `commands.txt` | Deduplicated build and tsc commands | `repo:type:command` | [tsc-check](#3.2.1), [trigger-build-resolver](#3.2.2) |
| `commands.txt.tmp` | Temporary staging file | Same as commands.txt | Internal use only |

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:152-175](), [.claude/hooks/CONFIG.md:306-324]()

---

## Repository Detection Logic

### `detect_repo` Function

The `detect_repo()` function at [.claude/hooks/post-tool-use-tracker.sh:32-85]() implements pattern matching to identify which part of a monorepo or multi-service project a file belongs to.

```mermaid
graph TD
    Input["file_path:<br/>$CLAUDE_PROJECT_DIR/backend/api/users.ts"]
    StripRoot["Strip project root:<br/>backend/api/users.ts"]
    ExtractFirst["Extract first directory:<br/>backend"]
    
    CaseMatch{"Match against<br/>known patterns"}
    
    Frontend["Match: frontend|client|web|app|ui<br/>Return: 'frontend'"]
    Backend["Match: backend|server|api|src|services<br/>Return: 'backend'"]
    Database["Match: database|prisma|migrations<br/>Return: 'database'"]
    Packages["Match: packages<br/>Extract second component"]
    Examples["Match: examples<br/>Extract second component"]
    RootFile["No slash in path<br/>Return: 'root'"]
    Unknown["Return: 'unknown'"]
    
    Input --> StripRoot
    StripRoot --> ExtractFirst
    ExtractFirst --> CaseMatch
    
    CaseMatch --> Frontend
    CaseMatch --> Backend
    CaseMatch --> Database
    CaseMatch --> Packages
    CaseMatch --> Examples
    CaseMatch --> RootFile
    CaseMatch --> Unknown
    
    Packages --> PackageReturn["Return: 'packages/package-name'"]
    Examples --> ExampleReturn["Return: 'examples/example-name'"]
```

### Pattern Matching Table

| Pattern | Detected Repo | Example Input | Example Output |
|---------|--------------|---------------|----------------|
| `frontend/`, `client/`, `web/`, `app/`, `ui/` | First directory | `frontend/src/App.tsx` | `frontend` |
| `backend/`, `server/`, `api/`, `src/`, `services/` | First directory | `backend/api/users.ts` | `backend` |
| `database/`, `prisma/`, `migrations/` | First directory | `database/schema.prisma` | `database` |
| `packages/*` | Monorepo package | `packages/shared/utils.ts` | `packages/shared` |
| `examples/*` | Example directory | `examples/basic/index.ts` | `examples/basic` |
| No slash (root files) | Root | `index.ts` | `root` |
| Unmatched | Unknown | `random/file.ts` | `unknown` |

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:32-85](), [.claude/hooks/CONFIG.md:73-96]()

### Monorepo Support

For monorepo structures, the function extracts the second path component:

```bash
# Example: packages/auth/src/index.ts
# repo = "packages" (first component)
# package = "auth" (second component)
# Result: "packages/auth"
```

This granular detection allows different packages in a monorepo to have independent build and TypeScript configurations.

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:58-75]()

---

## Build Command Detection

### `get_build_command` Function

The `get_build_command()` function at [.claude/hooks/post-tool-use-tracker.sh:87-120]() determines the appropriate build command for each detected repository.

```mermaid
graph TD
    Input["repo = 'backend'"]
    CheckPkgJson{"package.json exists<br/>in repo path?"}
    CheckBuildScript{"Has 'build' script<br/>in package.json?"}
    
    DetectPM["Detect package manager"]
    
    PnpmCheck{"pnpm-lock.yaml<br/>exists?"}
    NpmCheck{"package-lock.json<br/>exists?"}
    YarnCheck{"yarn.lock<br/>exists?"}
    
    PnpmCmd["Return: cd repo && pnpm build"]
    NpmCmd["Return: cd repo && npm run build"]
    YarnCmd["Return: cd repo && yarn build"]
    DefaultNpm["Return: cd repo && npm run build"]
    
    PrismaCheck{"Is database/prisma repo?"}
    SchemaCheck{"schema.prisma<br/>exists?"}
    PrismaCmd["Return: cd repo && npx prisma generate"]
    
    NoCmd["Return: empty string"]
    
    Input --> CheckPkgJson
    CheckPkgJson -->|No| PrismaCheck
    CheckPkgJson -->|Yes| CheckBuildScript
    CheckBuildScript -->|No| PrismaCheck
    CheckBuildScript -->|Yes| DetectPM
    
    DetectPM --> PnpmCheck
    PnpmCheck -->|Yes| PnpmCmd
    PnpmCheck -->|No| NpmCheck
    NpmCheck -->|Yes| NpmCmd
    NpmCheck -->|No| YarnCheck
    YarnCheck -->|Yes| YarnCmd
    YarnCheck -->|No| DefaultNpm
    
    PrismaCheck -->|Yes| SchemaCheck
    PrismaCheck -->|No| NoCmd
    SchemaCheck -->|Yes| PrismaCmd
    SchemaCheck -->|No| NoCmd
```

### Package Manager Priority

The function detects package managers in this priority order:

1. **pnpm** - If `pnpm-lock.yaml` exists
2. **npm** - If `package-lock.json` exists  
3. **yarn** - If `yarn.lock` exists
4. **npm (default)** - If no lock files found

This allows the hook to work correctly in projects using any Node.js package manager.

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:94-106]()

### Special Case: Prisma

For database repositories, the function checks for Prisma schema files and returns `npx prisma generate` instead of a build command:

```bash
# Checks these locations:
# - $repo_path/schema.prisma
# - $repo_path/prisma/schema.prisma
```

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:111-116]()

---

## TypeScript Command Detection

### `get_tsc_command` Function

The `get_tsc_command()` function at [.claude/hooks/post-tool-use-tracker.sh:122-141]() determines the appropriate TypeScript validation command.

```mermaid
graph TD
    Input["repo = 'frontend'"]
    CheckTsConfig{"tsconfig.json exists<br/>in repo path?"}
    
    CheckVite{"tsconfig.app.json<br/>exists?<br/>(Vite/React pattern)"}
    
    ViteCmd["Return:<br/>cd repo && npx tsc<br/>--project tsconfig.app.json<br/>--noEmit"]
    
    StandardCmd["Return:<br/>cd repo && npx tsc<br/>--noEmit"]
    
    NoCmd["Return: empty string"]
    
    Input --> CheckTsConfig
    CheckTsConfig -->|No| NoCmd
    CheckTsConfig -->|Yes| CheckVite
    CheckVite -->|Yes| ViteCmd
    CheckVite -->|No| StandardCmd
```

### TypeScript Configuration Detection

| Config File | Command Returned | Use Case |
|-------------|------------------|----------|
| `tsconfig.json` only | `npx tsc --noEmit` | Standard TypeScript projects |
| `tsconfig.json` + `tsconfig.app.json` | `npx tsc --project tsconfig.app.json --noEmit` | Vite/React projects with split configs |
| No config | Empty string | Non-TypeScript repositories |

The `--noEmit` flag is always included to prevent generating output files during validation, as this is only for type checking.

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:122-141](), [.claude/hooks/CONFIG.md:117-132]()

---

## Integration with Downstream Hooks

### Cache Consumer Architecture

```mermaid
graph LR
    PTU["post-tool-use-tracker.sh"]
    Cache[".claude/tsc-cache/session-id/"]
    
    EditedLog["edited-files.log"]
    ReposFile["affected-repos.txt"]
    CommandsFile["commands.txt"]
    
    TscCheck["tsc-check.sh<br/>(Stop hook)"]
    BuildResolver["trigger-build-resolver.sh<br/>(Stop hook)"]
    
    PTU -->|Writes| Cache
    Cache --> EditedLog
    Cache --> ReposFile
    Cache --> CommandsFile
    
    ReposFile -->|Reads| TscCheck
    CommandsFile -->|Reads| TscCheck
    
    ReposFile -->|Reads| BuildResolver
    CommandsFile -->|Reads| BuildResolver
```

### How `tsc-check` Consumes Cache

The [tsc-check](#3.2.1) hook reads:
- `affected-repos.txt` - To determine which repositories to validate
- `commands.txt` - To find the `tsc` command for each repository

Example workflow:
1. User edits `backend/api/users.ts` and `frontend/src/App.tsx`
2. `post-tool-use-tracker` writes to cache:
   - `affected-repos.txt`: `backend\nfrontend`
   - `commands.txt`: `backend:tsc:cd backend && npx tsc --noEmit\nfrontend:tsc:cd frontend && npx tsc --noEmit`
3. User clicks Stop
4. `tsc-check` reads cache and runs both `tsc` commands
5. If errors found, blocks Stop event

**Sources:** [.claude/hooks/README.md:115-138]()

### How `trigger-build-resolver` Consumes Cache

The [trigger-build-resolver](#3.2.2) hook reads the same cache files to:
- Identify which services have changes (`affected-repos.txt`)
- Determine if those services have build errors (runs commands from `commands.txt`)
- Invoke the `auto-error-resolver` agent if needed

This creates a complete validation pipeline: file tracking → type checking → build validation → automated fixes.

**Sources:** [.claude/hooks/README.md:141-148]()

---

## Configuration and Customization

### Zero Configuration Default

Unlike optional hooks, `post-tool-use-tracker` requires **no customization** for most projects. It automatically:
- Detects common directory patterns (frontend, backend, packages, etc.)
- Identifies package managers (pnpm, npm, yarn)
- Finds TypeScript configurations (tsconfig.json, tsconfig.app.json)
- Handles Prisma schemas

**Sources:** [.claude/hooks/README.md:109](), [.claude/hooks/CONFIG.md:70-79]()

### Adding Custom Directory Patterns

For projects with non-standard directory names, edit the `detect_repo()` function:

```bash
# File: .claude/hooks/post-tool-use-tracker.sh
# Location: Lines 44-85

case "$repo" in
    # Add custom patterns here
    my-service|admin|dashboard)
        echo "$repo"
        ;;
    # Existing patterns follow...
    frontend|client|web|app|ui)
        echo "$repo"
        ;;
esac
```

**Sources:** [.claude/hooks/CONFIG.md:81-96]()

### Customizing Build Commands

For services with non-standard build processes:

```bash
# File: .claude/hooks/post-tool-use-tracker.sh
# Location: Lines 88-120

get_build_command() {
    local repo="$1"
    
    # Add custom build logic before standard detection
    if [[ "$repo" == "my-service" ]]; then
        echo "cd $repo_path && make build"
        return
    fi
    
    # Standard detection follows...
}
```

**Sources:** [.claude/hooks/CONFIG.md:98-115]()

### Customizing TypeScript Validation

For projects with custom tsconfig files:

```bash
# File: .claude/hooks/post-tool-use-tracker.sh  
# Location: Lines 123-141

get_tsc_command() {
    local repo="$1"
    
    # Add custom TypeScript config handling
    if [[ "$repo" == "my-service" ]]; then
        echo "cd $repo_path && npx tsc --project tsconfig.build.json --noEmit"
        return
    fi
    
    # Standard detection follows...
}
```

**Sources:** [.claude/hooks/CONFIG.md:117-132]()

### Docker/Container Projects

For build commands that must run inside containers:

```bash
# In get_build_command()
if [[ "$repo" == "api" ]]; then
    echo "docker-compose exec api npm run build"
    return
fi
```

**Sources:** [.claude/hooks/CONFIG.md:424-435]()

---

## Debugging and Troubleshooting

### Verifying Hook Execution

Check that the hook is executable and registered:

```bash
# Verify executable permission
ls -la .claude/hooks/post-tool-use-tracker.sh | grep rwx

# Verify registration in settings.json
cat .claude/settings.json | jq '.hooks.PostToolUse'
```

**Sources:** [.claude/hooks/README.md:158-162]()

### Inspecting Cache Contents

```bash
# View most recent session (if you know session ID)
cat .claude/tsc-cache/your-session-id/edited-files.log
cat .claude/tsc-cache/your-session-id/affected-repos.txt
cat .claude/tsc-cache/your-session-id/commands.txt

# Find most recent session automatically
ls -lt .claude/tsc-cache/ | head -n 5
```

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| Hook not executing | Missing executable permission | Run `chmod +x .claude/hooks/post-tool-use-tracker.sh` |
| Empty `affected-repos.txt` | All repos detected as "unknown" | Add custom patterns to `detect_repo()` |
| Missing tsc commands | No `tsconfig.json` found | Verify TypeScript is configured in repo |
| Cache not found by downstream hooks | Wrong session ID | Check `$CLAUDE_PROJECT_DIR` environment variable |

**Sources:** [.claude/hooks/CONFIG.md:327-347]()

### Enabling Debug Output

Add debug mode at the top of the script:

```bash
#!/bin/bash
set -x  # Enable trace mode
set -e

# ... rest of script
```

This will output each command as it executes, visible in Claude Code's logs.

**Sources:** [.claude/hooks/CONFIG.md:366-379]()

---

## Cache Lifecycle Management

### Automatic Cache Creation

The cache directory is created on-demand:

```bash
# From post-tool-use-tracker.sh:29-30
cache_dir="$CLAUDE_PROJECT_DIR/.claude/tsc-cache/${session_id:-default}"
mkdir -p "$cache_dir"
```

No manual setup is required. The first file edit in a session creates the cache.

### Session Isolation

Each Claude Code session maintains a separate cache, preventing conflicts when multiple sessions run concurrently. The session ID is provided by Claude Code in the tool information JSON.

### Manual Cache Cleanup

```bash
# Remove all cached data
rm -rf $CLAUDE_PROJECT_DIR/.claude/tsc-cache/*

# Remove specific session
rm -rf $CLAUDE_PROJECT_DIR/.claude/tsc-cache/abc123-session-id
```

The cache is intentionally persistent across context resets, allowing validation hooks to maintain state even when Claude's conversation memory is cleared.

**Sources:** [.claude/hooks/CONFIG.md:306-324]()

---

**Sources:** [.claude/hooks/post-tool-use-tracker.sh:1-178](), [.claude/hooks/README.md:69-110](), [.claude/hooks/CONFIG.md:1-449]()

---

