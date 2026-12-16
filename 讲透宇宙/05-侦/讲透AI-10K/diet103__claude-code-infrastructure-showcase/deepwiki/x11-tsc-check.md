<!-- source: DeepWiki mcp.deepwiki.com · repo diet103/claude-code-infrastructure-showcase · extra page tsc-check · fetched 2026-11-19 -->

# tsc-check

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/CONFIG.md](.claude/hooks/CONFIG.md)
- [.claude/hooks/README.md](.claude/hooks/README.md)
- [.claude/hooks/tsc-check.sh](.claude/hooks/tsc-check.sh)

</details>



**Purpose:** This page documents the `tsc-check.sh` hook, an optional Stop event hook that validates TypeScript compilation across multiple services in a monorepo. It reads cached file modifications, executes TypeScript checks for affected repositories, and reports errors to trigger automated resolution workflows.

**Scope:** This page covers the hook's architecture, service detection logic, TSC command selection, error reporting, and cache integration. For information about the cache generation that feeds this hook, see [post-tool-use-tracker](#3.1.2). For information about the agent that resolves detected errors, see [auto-error-resolver](#5.1). For the hook that automatically launches the resolver agent, see [trigger-build-resolver](#3.2.2).

---

## Overview

`tsc-check.sh` is an optional Stop hook that performs TypeScript compilation validation when a user hits the Stop button in Claude Code. Unlike essential hooks that work out-of-the-box, this hook requires heavy customization because it contains hardcoded service name detection logic specific to the original monorepo structure.

| Property | Value |
|----------|-------|
| Event Type | `Stop` |
| File Path | `.claude/hooks/tsc-check.sh` |
| Dependencies | `post-tool-use-tracker.sh` (cache generation) |
| Customization | ⚠️⚠️⚠️ Heavy (service names) |
| Integration Risk | High (can block Stop if misconfigured) |
| Target Projects | Multi-service TypeScript monorepos |

**When to use:**
- ✅ Multi-service monorepo with TypeScript
- ✅ Each service has its own `package.json` and `tsconfig.json`
- ✅ Need immediate validation feedback on Stop

**When to skip:**
- ❌ Single-service projects
- ❌ Non-TypeScript projects
- ❌ Different build tool setup (e.g., Webpack without TypeScript)

**Sources:** [.claude/hooks/README.md:115-139](), [.claude/hooks/tsc-check.sh:1-173]()

---

## Execution Flow

The following diagram shows how `tsc-check.sh` integrates with the cache system and error resolution pipeline:

```mermaid
sequenceDiagram
    participant User
    participant StopEvent as "Stop Event"
    participant TscCheck as "tsc-check.sh"
    participant Cache as ".claude/tsc-cache/"
    participant FS as "File System"
    participant Agent as "auto-error-resolver"

    User->>StopEvent: "Hits Stop button"
    StopEvent->>TscCheck: "Trigger hook"
    
    TscCheck->>Cache: "Read modified_files.txt"
    Cache-->>TscCheck: "List of modified .ts/.tsx files"
    
    TscCheck->>TscCheck: "Extract file paths from HOOK_INPUT"
    Note over TscCheck: "TOOL_NAME: Write|Edit|MultiEdit"
    
    loop "For each modified file"
        TscCheck->>TscCheck: "get_repo_for_file(file_path)"
        Note over TscCheck: "Extract repo from path:<br/>frontend/src/App.tsx → frontend"
        TscCheck->>TscCheck: "Match against hardcoded services"
        Note over TscCheck: "case $repo in<br/>  email|exports|form|...)"
    end
    
    TscCheck->>TscCheck: "Deduplicate repos: sort -u"
    
    loop "For each affected repo"
        TscCheck->>Cache: "Read $repo-tsc-cmd.cache"
        Cache-->>TscCheck: "npx tsc --project tsconfig.app.json --noEmit"
        
        TscCheck->>FS: "cd $CLAUDE_PROJECT_DIR/$repo"
        TscCheck->>FS: "eval $tsc_cmd"
        FS-->>TscCheck: "TSC output + exit code"
        
        alt "Errors detected"
            TscCheck->>TscCheck: "ERROR_COUNT++"
            TscCheck->>TscCheck: "Append to ERROR_OUTPUT"
        else "No errors"
            TscCheck->>User: "✅ OK (stderr)"
        end
    end
    
    alt "ERROR_COUNT > 0"
        TscCheck->>Cache: "Write last-errors.txt"
        TscCheck->>Cache: "Write affected-repos.txt"
        TscCheck->>Cache: "Write tsc-commands.txt"
        TscCheck->>User: "🚨 Error summary (stderr)<br/>Preview first 10 errors<br/>Recommend auto-error-resolver"
        TscCheck->>StopEvent: "exit 1 (make stderr visible)"
        Note over User: "Can now launch auto-error-resolver<br/>which reads from cache"
    else "All checks passed"
        TscCheck->>User: "⚡ TypeScript check: all OK"
        TscCheck->>StopEvent: "exit 0"
    end
```

**Sources:** [.claude/hooks/tsc-check.sh:83-168]()

---

## Service Detection Logic

The core customization point is the `get_repo_for_file()` function, which extracts service names from file paths and validates them against a hardcoded whitelist.

### Function: `get_repo_for_file()`

**Location:** [.claude/hooks/tsc-check.sh:18-34]()

```bash
get_repo_for_file() {
    local file_path="$1"
    local relative_path="${file_path#$CLAUDE_PROJECT_DIR/}"
    
    if [[ "$relative_path" =~ ^([^/]+)/ ]]; then
        local repo="${BASH_REMATCH[1]}"
        case "$repo" in
            email|exports|form|frontend|projects|uploads|users|utilities|events|database)
                echo "$repo"
                return 0
                ;;
        esac
    fi
    echo ""
    return 1
}
```

### Customization Steps

| Step | Action | Example |
|------|--------|---------|
| 1 | Identify service directories | `ls -d */` in monorepo root |
| 2 | Update case statement | Replace `email\|exports\|form\|...` with your services |
| 3 | Handle nested structures | Modify regex for `apps/*/src/**` patterns |
| 4 | Test extraction | `get_repo_for_file "frontend/src/App.tsx"` should echo `frontend` |

### Path Pattern Examples

| File Path | Extracted Repo | Match Result |
|-----------|---------------|--------------|
| `frontend/src/components/Button.tsx` | `frontend` | ✅ (if in case list) |
| `backend/services/user.service.ts` | `backend` | ❌ (not in original list) |
| `packages/shared/types.ts` | `packages` | ❌ (not in original list) |
| `src/index.ts` | `src` | ❌ (not in original list) |

**Warning:** If your project structure differs (e.g., `apps/*`, `packages/*`, single `src/` directory), this function will return empty strings and no TypeScript checks will run.

**Sources:** [.claude/hooks/tsc-check.sh:18-34](), [.claude/hooks/README.md:129-134]()

---

## TSC Command Detection

The hook intelligently detects the correct TypeScript configuration for each repository using the `get_tsc_command()` function.

### Detection Algorithm

```mermaid
flowchart TD
    Start["get_tsc_command(repo_path)"]
    Start --> CD["cd $repo_path"]
    
    CD --> CheckApp{"tsconfig.app.json<br/>exists?"}
    CheckApp -->|"Yes"| UseApp["Return:<br/>npx tsc --project tsconfig.app.json --noEmit"]
    
    CheckApp -->|"No"| CheckBuild{"tsconfig.build.json<br/>exists?"}
    CheckBuild -->|"Yes"| UseBuild["Return:<br/>npx tsc --project tsconfig.build.json --noEmit"]
    
    CheckBuild -->|"No"| CheckBase{"tsconfig.json<br/>exists?"}
    CheckBase -->|"No"| Default["Return:<br/>npx tsc --noEmit"]
    
    CheckBase -->|"Yes"| CheckRefs{"Has 'references'<br/>in tsconfig.json?"}
    CheckRefs -->|"No"| UseBase["Return:<br/>npx tsc --noEmit"]
    
    CheckRefs -->|"Yes"| CheckAppAgain{"tsconfig.app.json<br/>exists?"}
    CheckAppAgain -->|"Yes"| UseApp
    
    CheckAppAgain -->|"No"| CheckSrc{"tsconfig.src.json<br/>exists?"}
    CheckSrc -->|"Yes"| UseSrc["Return:<br/>npx tsc --project tsconfig.src.json --noEmit"]
    
    CheckSrc -->|"No"| UseBuildMode["Return:<br/>npx tsc --build --noEmit"]
```

**Sources:** [.claude/hooks/tsc-check.sh:36-60]()

### Command Caching

To optimize performance across Stop events, detected commands are cached per repository:

| Cache File | Purpose | Format |
|-----------|---------|--------|
| `$CACHE_DIR/$repo-tsc-cmd.cache` | Store detected TSC command | Single-line text: `npx tsc --project tsconfig.app.json --noEmit` |
| Cache Lifetime | Session-based | Lives in `$HOME/.claude/tsc-cache/$SESSION_ID/` |
| Invalidation | Manual only | Set `FORCE_DETECT=1` to re-detect |

**Function:** [.claude/hooks/tsc-check.sh:62-80]()

```bash
run_tsc_check() {
    local repo="$1"
    local repo_path="$CLAUDE_PROJECT_DIR/$repo"
    local cache_file="$CACHE_DIR/$repo-tsc-cmd.cache"
    
    cd "$repo_path" 2>/dev/null || return 1
    
    # Get or cache the TSC command for this repo
    local tsc_cmd
    if [ -f "$cache_file" ] && [ -z "$FORCE_DETECT" ]; then
        tsc_cmd=$(cat "$cache_file")
    else
        tsc_cmd=$(get_tsc_command "$repo_path")
        echo "$tsc_cmd" > "$cache_file"
    fi
    
    eval "$tsc_cmd" 2>&1
}
```

**Sources:** [.claude/hooks/tsc-check.sh:62-80]()

---

## Hook Input Processing

The hook receives input via stdin as JSON from Claude Code's Stop event. It processes file modification tools to determine which repositories need checking.

### Input Structure

```json
{
  "tool_name": "Write" | "Edit" | "MultiEdit",
  "tool_input": {
    "file_path": "frontend/src/App.tsx",  // For Write, Edit
    "edits": [                             // For MultiEdit
      { "file_path": "frontend/src/A.tsx" },
      { "file_path": "backend/src/B.ts" }
    ]
  }
}
```

### Processing Logic

**Location:** [.claude/hooks/tsc-check.sh:83-102]()

```bash
# Only process file modification tools
case "$TOOL_NAME" in
    Write|Edit|MultiEdit)
        # Extract file paths
        if [ "$TOOL_NAME" = "MultiEdit" ]; then
            FILE_PATHS=$(echo "$TOOL_INPUT" | jq -r '.edits[].file_path // empty')
        else
            FILE_PATHS=$(echo "$TOOL_INPUT" | jq -r '.file_path // empty')
        fi
        
        # Collect repos that need checking (only for TS/JS files)
        REPOS_TO_CHECK=$(echo "$FILE_PATHS" | grep -E '\.(ts|tsx|js|jsx)$' | while read -r file_path; do
            if [ -n "$file_path" ]; then
                repo=$(get_repo_for_file "$file_path")
                [ -n "$repo" ] && echo "$repo"
            fi
        done | sort -u | tr '\n' ' ')
```

### File Type Filtering

Only TypeScript and JavaScript files trigger checks:

| Extension | Checked | Reason |
|-----------|---------|--------|
| `.ts` | ✅ | TypeScript source |
| `.tsx` | ✅ | TypeScript React |
| `.js` | ✅ | JavaScript (may have type errors) |
| `.jsx` | ✅ | JavaScript React |
| `.json` | ❌ | Not compiled by TSC |
| `.md` | ❌ | Documentation |
| `.css` | ❌ | Styling |

**Sources:** [.claude/hooks/tsc-check.sh:83-102]()

---

## Error Detection and Reporting

When TypeScript errors are found, the hook performs three actions: saves error details to cache, displays a summary to the user, and exits with code 1 to ensure stderr visibility.

### Error Detection Logic

**Location:** [.claude/hooks/tsc-check.sh:111-130]()

```bash
for repo in $REPOS_TO_CHECK; do
    echo -n "  Checking $repo... " >&2
    
    # Run the check and capture output
    CHECK_OUTPUT=$(run_tsc_check "$repo" 2>&1)
    CHECK_EXIT_CODE=$?
    
    # Check for TypeScript errors in output
    if [ $CHECK_EXIT_CODE -ne 0 ] || echo "$CHECK_OUTPUT" | grep -q "error TS"; then
        echo "❌ Errors found" >&2
        ERROR_COUNT=$((ERROR_COUNT + 1))
        FAILED_REPOS="$FAILED_REPOS $repo"
        ERROR_OUTPUT="${ERROR_OUTPUT}

=== Errors in $repo ===
$CHECK_OUTPUT"
    else
        echo "✅ OK" >&2
    fi
done
```

### Cache Files Written

When errors are detected, three cache files are created for the `auto-error-resolver` agent:

| File | Content | Usage |
|------|---------|-------|
| `last-errors.txt` | Full TSC output with all errors | Agent reads to understand what's broken |
| `affected-repos.txt` | Space-separated list of repos with errors | Agent knows which directories to fix |
| `tsc-commands.txt` | TSC command for each repo | Agent uses to verify fixes |

**Location:** [.claude/hooks/tsc-check.sh:133-143]()

```bash
# Save error information for the agent
echo "$ERROR_OUTPUT" > "$CACHE_DIR/last-errors.txt"
echo "$FAILED_REPOS" > "$CACHE_DIR/affected-repos.txt"

# Save the TSC commands used for each repo
echo "# TSC Commands by Repo" > "$CACHE_DIR/tsc-commands.txt"
for repo in $FAILED_REPOS; do
    cmd=$(cat "$CACHE_DIR/$repo-tsc-cmd.cache" 2>/dev/null || echo "npx tsc --noEmit")
    echo "$repo: $cmd" >> "$CACHE_DIR/tsc-commands.txt"
done
```

### User-Facing Output

The hook outputs to stderr (visible in Claude Code UI) with structured formatting:

```
⚡ TypeScript check on: frontend backend
  Checking frontend... ❌ Errors found
  Checking backend... ✅ OK

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🚨 TypeScript errors found in 1 repo(s):  frontend
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

👉 IMPORTANT: Use the auto-error-resolver agent to fix the errors

WE DO NOT LEAVE A MESS BEHIND
Error Preview:
frontend/src/App.tsx:45:12 - error TS2322: Type 'string' is not assignable to type 'number'.
frontend/src/utils/helper.ts:12:5 - error TS2304: Cannot find name 'undefined'.
...

... and 8 more errors
```

**Sources:** [.claude/hooks/tsc-check.sh:133-164]()

---

## Cache Integration

The hook integrates with the cache system created by `post-tool-use-tracker.sh` and consumed by `auto-error-resolver`.

### Cache Directory Structure

```
$HOME/.claude/tsc-cache/
└── $SESSION_ID/
    ├── modified_files.txt              # Created by post-tool-use-tracker
    ├── frontend-tsc-cmd.cache          # Created by tsc-check (per repo)
    ├── backend-tsc-cmd.cache           # Created by tsc-check (per repo)
    ├── last-errors.txt                 # Created by tsc-check (on error)
    ├── affected-repos.txt              # Created by tsc-check (on error)
    └── tsc-commands.txt                # Created by tsc-check (on error)
```

### Cache Lifecycle

```mermaid
graph TB
    subgraph "PostToolUse Event"
        PTU["post-tool-use-tracker.sh"]
        PTU --> CreateCache["Create session cache dir:<br/>$HOME/.claude/tsc-cache/$SESSION_ID"]
        CreateCache --> WriteFiles["Write modified_files.txt"]
    end
    
    subgraph "Stop Event - First Run"
        Stop1["tsc-check.sh runs"]
        Stop1 --> DetectCmd["Detect TSC commands<br/>for each repo"]
        DetectCmd --> CacheCmd["Write $repo-tsc-cmd.cache"]
        CacheCmd --> RunTSC["Run TSC with cached cmd"]
    end
    
    subgraph "Stop Event - Subsequent Runs"
        Stop2["tsc-check.sh runs"]
        Stop2 --> ReadCache["Read $repo-tsc-cmd.cache"]
        ReadCache --> RunTSC2["Run TSC with cached cmd<br/>(skip detection)"]
    end
    
    subgraph "Error Scenario"
        Errors["TSC errors detected"]
        Errors --> WriteErrors["Write last-errors.txt<br/>affected-repos.txt<br/>tsc-commands.txt"]
        WriteErrors --> AgentReads["auto-error-resolver reads cache"]
    end
    
    subgraph "Cleanup"
        Cleanup["Automatic cleanup"]
        Cleanup --> FindOld["find cache dirs > 7 days old"]
        FindOld --> Remove["rm -rf old dirs"]
    end
    
    WriteFiles -.-> Stop1
    Stop1 -.-> Stop2
    RunTSC -.-> Errors
    RunTSC2 -.-> Errors
```

**Sources:** [.claude/hooks/tsc-check.sh:8-12](), [.claude/hooks/tsc-check.sh:170-171]()

### Session ID

The `$SESSION_ID` environment variable is provided by Claude Code and isolates cache between different sessions:

```bash
SESSION_ID="${session_id:-default}"
CACHE_DIR="$HOME/.claude/tsc-cache/$SESSION_ID"
```

**Fallback:** If `session_id` is not set, defaults to `"default"` directory.

**Sources:** [.claude/hooks/tsc-check.sh:8-9]()

---

## Configuration Requirements

### settings.json Registration

To enable the hook, add it to the Stop event in `.claude/settings.json`:

```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/tsc-check.sh"
          }
        ]
      }
    ]
  }
}
```

**Warning:** If the hook exits with code 1 (errors found), the Stop event will be blocked until the error is addressed or the hook is removed from settings.

### File Permissions

The hook must be executable:

```bash
chmod +x .claude/hooks/tsc-check.sh
```

### Environment Variables

| Variable | Source | Default | Purpose |
|----------|--------|---------|---------|
| `CLAUDE_PROJECT_DIR` | Claude Code | `$HOME/project` | Project root path |
| `session_id` | Claude Code | `default` | Isolate cache between sessions |
| `FORCE_DETECT` | User | (unset) | Force re-detection of TSC commands |

**Sources:** [.claude/hooks/tsc-check.sh:6-9](), [.claude/hooks/CONFIG.md:178-198]()

---

## Integration with Other Components

### Upstream: post-tool-use-tracker

The `post-tool-use-tracker.sh` hook runs on PostToolUse events and creates the initial cache structure. While `tsc-check.sh` doesn't directly read files created by the tracker, they share the same cache directory and session ID for consistency.

**Related page:** [post-tool-use-tracker](#3.1.2)

### Downstream: auto-error-resolver

When `tsc-check.sh` detects errors, it writes cache files specifically for the `auto-error-resolver` agent to consume:

```bash
# In tsc-check.sh
echo "$ERROR_OUTPUT" > "$CACHE_DIR/last-errors.txt"
echo "$FAILED_REPOS" > "$CACHE_DIR/affected-repos.txt"

# Later, in auto-error-resolver agent
errors=$(cat "$HOME/.claude/tsc-cache/$SESSION_ID/last-errors.txt")
affected_repos=$(cat "$HOME/.claude/tsc-cache/$SESSION_ID/affected-repos.txt")
```

**Related pages:** [auto-error-resolver](#5.1), [trigger-build-resolver](#3.2.2)

### Parallel: trigger-build-resolver

The `trigger-build-resolver.sh` hook also runs on Stop events (typically after `tsc-check.sh`) and automatically launches the `auto-error-resolver` agent if errors are detected.

**Related page:** [trigger-build-resolver](#3.2.2)

**Sources:** [.claude/hooks/tsc-check.sh:133-143]()

---

## Common Issues and Troubleshooting

### Issue: Hook Not Running

**Symptoms:** No TypeScript checks when hitting Stop

**Diagnosis:**
1. Check hook registration: `cat .claude/settings.json | grep tsc-check`
2. Check permissions: `ls -la .claude/hooks/tsc-check.sh | grep rwx`
3. Check syntax: `bash -n .claude/hooks/tsc-check.sh`

**Solutions:**
- Add to settings.json if missing
- Run `chmod +x .claude/hooks/tsc-check.sh`
- Fix any bash syntax errors

### Issue: No Repos Detected

**Symptoms:** Hook runs but says "⚡ TypeScript check on: (empty)"

**Cause:** Service names don't match the hardcoded case statement at [.claude/hooks/tsc-check.sh:25-30]()

**Diagnosis:**
```bash
# Test service detection manually
echo "frontend/src/App.tsx" | .claude/hooks/tsc-check.sh
# Should output: frontend (if configured)
```

**Solution:** Update the `case "$repo" in` statement with your actual service names:
```bash
case "$repo" in
    your-frontend|your-backend|your-api|...)
        echo "$repo"
        return 0
        ;;
esac
```

### Issue: Wrong TSC Command

**Symptoms:** Hook reports errors but TSC runs successfully manually

**Cause:** Incorrect TSC command detection or stale cache

**Diagnosis:**
```bash
# Check cached command
cat $HOME/.claude/tsc-cache/default/frontend-tsc-cmd.cache

# Run manually
cd frontend && npx tsc --noEmit
```

**Solutions:**
- Force re-detection: `FORCE_DETECT=1` before next Stop
- Clear cache: `rm $HOME/.claude/tsc-cache/default/*-tsc-cmd.cache`
- Override detection in `get_tsc_command()` for specific repos

### Issue: Hook Blocks Stop

**Symptoms:** Cannot stop Claude Code session after hitting Stop

**Cause:** Hook exits with code 1 (errors found) which blocks Stop event

**Immediate fix:** Comment out hook in settings.json:
```json
{
  "hooks": {
    "Stop": [
      {
        "hooks": [
          // {
          //   "type": "command",
          //   "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/tsc-check.sh"
          // }
        ]
      }
    ]
  }
}
```

**Permanent fix:**
- Fix TypeScript errors in code
- Or use `auto-error-resolver` agent to fix automatically
- Or modify hook to exit 0 even on errors (not recommended)

**Sources:** [.claude/hooks/README.md:119-139](), [.claude/hooks/CONFIG.md:326-347]()

---

## Performance Considerations

### Execution Time

TypeScript compilation checks can be slow for large repositories:

| Repository Size | Typical Time | Impact |
|----------------|-------------|---------|
| < 100 files | < 2 seconds | Negligible |
| 100-500 files | 2-10 seconds | Noticeable delay |
| 500-1000 files | 10-30 seconds | Significant delay |
| > 1000 files | > 30 seconds | May want to disable |

### Optimization Strategies

1. **Cache TSC commands** (already implemented): Avoids re-detection on each Stop
2. **Filter by file type** (already implemented): Only checks `.ts`/`.tsx`/`.js`/`.jsx` files
3. **Parallel execution** (not implemented): Could run TSC checks in parallel
4. **Incremental compilation**: Use `--incremental` flag if supported by project

**Example optimization in `get_tsc_command()`:**
```bash
# Add incremental flag if tsconfig supports it
if grep -q '"incremental": true' tsconfig.json 2>/dev/null; then
    echo "npx tsc --noEmit --incremental"
else
    echo "npx tsc --noEmit"
fi
```

### Cache Cleanup

Old cache directories are automatically cleaned up:

**Location:** [.claude/hooks/tsc-check.sh:170-171]()
```bash
# Cleanup old cache directories (older than 7 days)
find "$HOME/.claude/tsc-cache" -maxdepth 1 -type d -mtime +7 -exec rm -rf {} \; 2>/dev/null || true
```

**Sources:** [.claude/hooks/tsc-check.sh:170-171]()

---

## Alternative Approaches

For projects where `tsc-check.sh` doesn't fit:

### Single-Service Projects

Remove service detection entirely:

```bash
# Instead of get_repo_for_file(), use:
REPOS_TO_CHECK="."  # Always check current directory
```

### Different Directory Structures

Adapt the regex pattern in `get_repo_for_file()`:

```bash
# For apps/* structure
if [[ "$relative_path" =~ ^apps/([^/]+)/ ]]; then
    local repo="apps/${BASH_REMATCH[1]}"
    echo "$repo"
    return 0
fi

# For packages/* structure
if [[ "$relative_path" =~ ^packages/([^/]+)/ ]]; then
    local repo="packages/${BASH_REMATCH[1]}"
    echo "$repo"
    return 0
fi
```

### Non-TypeScript Build Tools

Replace TSC with other validation commands:

```bash
# For ESLint
run_check() {
    local repo="$1"
    cd "$CLAUDE_PROJECT_DIR/$repo"
    npx eslint src/ 2>&1
}

# For custom build tools
run_check() {
    local repo="$1"
    cd "$CLAUDE_PROJECT_DIR/$repo"
    pnpm run type-check 2>&1
}
```

**Sources:** [.claude/hooks/CONFIG.md:82-97](), [.claude/hooks/CONFIG.md:406-435]()

---

