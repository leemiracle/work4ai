<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · extra page security-guidance Runtime and Launcher · fetched 2026-11-22 -->

# security-guidance Runtime and Launcher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/bump-tracking.json](.github/bump-tracking.json)
- [plugins/hookify/hooks/hooks.json](plugins/hookify/hooks/hooks.json)
- [plugins/security-guidance/.claude-plugin/plugin.json](plugins/security-guidance/.claude-plugin/plugin.json)
- [plugins/security-guidance/hooks/ensure_agent_sdk.py](plugins/security-guidance/hooks/ensure_agent_sdk.py)
- [plugins/security-guidance/hooks/hooks.json](plugins/security-guidance/hooks/hooks.json)
- [plugins/security-guidance/hooks/reporesolve.py](plugins/security-guidance/hooks/reporesolve.py)
- [plugins/security-guidance/hooks/session_state.py](plugins/security-guidance/hooks/session_state.py)
- [plugins/security-guidance/hooks/sg-python.sh](plugins/security-guidance/hooks/sg-python.sh)
- [plugins/security-guidance/tests/test_bootstrap_spawn_cwd.py](plugins/security-guidance/tests/test_bootstrap_spawn_cwd.py)
- [plugins/security-guidance/tests/test_chained_commit_push.py](plugins/security-guidance/tests/test_chained_commit_push.py)
- [plugins/security-guidance/tests/test_interp_reparse_metric.py](plugins/security-guidance/tests/test_interp_reparse_metric.py)
- [plugins/security-guidance/tests/test_launcher_newer_python.py](plugins/security-guidance/tests/test_launcher_newer_python.py)
- [plugins/security-guidance/tests/test_launcher_probe_env.py](plugins/security-guidance/tests/test_launcher_probe_env.py)
- [plugins/security-guidance/tests/test_launcher_process_count.py](plugins/security-guidance/tests/test_launcher_process_count.py)
- [plugins/security-guidance/tests/test_launcher_redirector.py](plugins/security-guidance/tests/test_launcher_redirector.py)
- [plugins/security-guidance/tests/test_launcher_unreadable_script.py](plugins/security-guidance/tests/test_launcher_unreadable_script.py)
- [plugins/security-guidance/tests/test_repo_resolution.py](plugins/security-guidance/tests/test_repo_resolution.py)
- [plugins/security-guidance/tests/test_sdk_install_timeout.py](plugins/security-guidance/tests/test_sdk_install_timeout.py)
- [plugins/security-guidance/tests/test_state_dir_mode.py](plugins/security-guidance/tests/test_state_dir_mode.py)
- [plugins/security-guidance/tests/test_state_file.py](plugins/security-guidance/tests/test_state_file.py)
- [plugins/security-guidance/tests/test_turn_commits_metric.py](plugins/security-guidance/tests/test_turn_commits_metric.py)

</details>



## Purpose and scope

This page documents the runtime plumbing for the `security-guidance` plugin: how `sg-python.sh` selects and prepares a Python interpreter, how the `SessionStart` hook invokes `ensure_agent_sdk.py`, how repository-resolution helpers identify Git repositories, and how session state and bootstrap outcomes are represented. It focuses on the launcher and supporting runtime components rather than the security analysis layers. [plugins/security-guidance/hooks/sg-python.sh:1-21](), [plugins/security-guidance/hooks/hooks.json:1-20](), [plugins/security-guidance/hooks/ensure_agent_sdk.py:1-14](), [plugins/security-guidance/hooks/reporesolve.py:1-19](), [plugins/security-guidance/hooks/session_state.py:1-11]()

Sources: `plugins/security-guidance/hooks/sg-python.sh`, `plugins/security-guidance/hooks/hooks.json`, `plugins/security-guidance/hooks/ensure_agent_sdk.py`, `plugins/security-guidance/hooks/reporesolve.py`, `plugins/security-guidance/hooks/session_state.py`

## Runtime entry points and data flow

The plugin manifest identifies the plugin as `security-guidance`; its hook wiring is in `hooks/hooks.json`. `SessionStart` runs `sg-python.sh` with `ensure_agent_sdk.py`, while prompt, tool-use, and stop events run the same launcher with `security_reminder_hook.py`. The `PostToolUse` wiring covers edit tools and Git commit/push-related commands; `Stop` is configured for an asynchronous review. [plugins/security-guidance/.claude-plugin/plugin.json:1-10](), [plugins/security-guidance/hooks/hooks.json:1-100]()

The launcher is therefore a shared process boundary: hook configuration supplies the script path, and the launcher chooses a Python interpreter and passes the target script to it. The SDK bootstrap is a `SessionStart` task; it supports the later agentic review by making `claude_agent_sdk` importable when necessary. [plugins/security-guidance/hooks/hooks.json:4-13](), [plugins/security-guidance/hooks/hooks.json:15-23](), [plugins/security-guidance/hooks/hooks.json:25-64](), [plugins/security-guidance/hooks/hooks.json:87-99](), [plugins/security-guidance/hooks/sg-python.sh:1-21](), [plugins/security-guidance/hooks/ensure_agent_sdk.py:1-14]()

Sources: `plugins/security-guidance/.claude-plugin/plugin.json`, `plugins/security-guidance/hooks/hooks.json`, `plugins/security-guidance/hooks/sg-python.sh`, `plugins/security-guidance/hooks/ensure_agent_sdk.py`

### Runtime sequence: hook configuration to Python target

**Diagram: Hook event to runtime script**

```mermaid
flowchart TD
    A["hooks.json SessionStart"] --> B["bash sg-python.sh"]
    B --> C["ensure_agent_sdk.py"]
    D["hooks.json UserPromptSubmit"] --> E["bash sg-python.sh"]
    F["hooks.json PostToolUse"] --> E
    G["hooks.json Stop"] --> E
    E --> H["security_reminder_hook.py"]
    C --> I["SDK bootstrap outcomes"]
    H --> J["Security hook runtime"]
```

Sources: `plugins/security-guidance/hooks/hooks.json:4-99`, `plugins/security-guidance/hooks/sg-python.sh:1-21`, `plugins/security-guidance/hooks/ensure_agent_sdk.py:1-14`

## `sg-python.sh`: interpreter bootstrap

### Candidate selection and probe behavior

The launcher documents an ordered search strategy: try `python3`, then `python`, then the Windows `py -3` launcher. This accommodates common platform differences, including Windows Git Bash environments where `python3` may resolve to a Microsoft Store redirector and some Linux systems where `python` may be Python 2. [plugins/security-guidance/hooks/sg-python.sh:1-21]()

Before starting Python, the script sets `PYTHONUTF8=1`, which forces UTF-8 behavior for Python filesystem and I/O operations. It clears `SG_LAUNCHER_FALLBACK` initially; the comments identify that variable as the signal used when the interpreter must be found by its real path. [plugins/security-guidance/hooks/sg-python.sh:24-37]()

The `probe` function runs an interpreter with a short Python command. It checks the version and, when a hook target was supplied, whether the target is a readable file. On Windows, it also prints `sys.executable` for Python 3.10 or later. `on_path` avoids probing missing executables and treats Windows App Installer aliases specially. [plugins/security-guidance/hooks/sg-python.sh:78-110](), [plugins/security-guidance/hooks/sg-python.sh:119-141]()

### Windows path conversion

When `cygpath` is available, the launcher converts absolute script arguments to native Windows paths before executing a Windows Python interpreter. For Git Bash/MSYS drive mounts, it handles `/c/...`-style paths directly; other absolute paths use `cygpath -w`. On systems without `cygpath`, this conversion block is skipped. [plugins/security-guidance/hooks/sg-python.sh:39-76]()

This path normalization is applied to the launcher’s arguments before it identifies the target script. The target is taken from the first argument when that argument is nonempty and does not begin with `-`. [plugins/security-guidance/hooks/sg-python.sh:78-83]()

### Launcher concepts mapped to code entities

**Diagram: Interpreter-selection concepts and implementation symbols**

```mermaid
flowchart LR
    A["Find a working Python interpreter"] --> B["sg-python.sh"]
    B --> C["probe"]
    B --> D["on_path"]
    D --> E["sg_is_redirector"]
    C --> F["SG_TARGET"]
    B --> G["PYTHONUTF8"]
    B --> H["SG_LAUNCHER_FALLBACK"]
    B --> I["cygpath -w"]
```

Sources: `plugins/security-guidance/hooks/sg-python.sh:24-37`, `plugins/security-guidance/hooks/sg-python.sh:39-83`, `plugins/security-guidance/hooks/sg-python.sh:88-110`, `plugins/security-guidance/hooks/sg-python.sh:119-147`

**Diagram: Hook wiring mapped to runtime files**

```mermaid
flowchart LR
    A["SessionStart"] --> B["hooks.json"]
    B --> C["sg-python.sh"]
    C --> D["ensure_agent_sdk.py"]
    E["UserPromptSubmit / PostToolUse / Stop"] --> B
    B --> F["sg-python.sh"]
    F --> G["security_reminder_hook.py"]
    D --> H["_base.state_dir"]
    G --> I["reporesolve.py"]
    G --> J["session_state.py"]
```

Sources: `plugins/security-guidance/hooks/hooks.json:4-99`, `plugins/security-guidance/hooks/sg-python.sh:1-21`, `plugins/security-guidance/hooks/ensure_agent_sdk.py:27-36`, `plugins/security-guidance/hooks/reporesolve.py:1-8`, `plugins/security-guidance/hooks/session_state.py:1-24`

## `ensure_agent_sdk.py`: SDK provisioning

### Bootstrap intent and state directory

`ensure_agent_sdk.py` is documented as a `SessionStart` bootstrap for the agentic commit reviewer. Its stated fast path is to do nothing if `claude_agent_sdk` already imports in the current Python. Otherwise, it creates a virtual environment under `~/.claude/security/` and installs the SDK there. The reminder hook can then use that environment as a fallback when the system installation is missing. [plugins/security-guidance/hooks/ensure_agent_sdk.py:1-14]()

The bootstrap imports shared helpers from `_base`, including `state_dir`, `make_state_dir`, output helpers, and metric helpers. It aliases `state_dir` as `_resolve_state_dir`. `_spawn_cwd()` resolves the plugin’s state directory and attempts to create/use it as the working directory for child Python processes; if that raises `OSError`, it falls back to the plugin directory. The accompanying comment explains that this avoids importing repository files such as `claude_agent_sdk.py`, `venv.py`, or `pip.py` instead of the real modules. [plugins/security-guidance/hooks/ensure_agent_sdk.py:27-53]()

### Bootstrap outcomes and diagnostic codes

The module defines stable integer outcome constants for SDK provisioning. They distinguish already-available SDK cases, successful installation paths, build failures, concurrent-build and cooldown skips, incompatible hook Python, and the “reviews switched off” skip. The comments explicitly reserve retired outcome value `4` and state that telemetry values are kept stable. [plugins/security-guidance/hooks/ensure_agent_sdk.py:55-85]()

It also defines integer maps for bootstrap phases and error categories. The comments explain that plugin metrics accept boolean or finite numeric values, and that string-valued phase/error metrics had been dropped by the metrics pipeline. The codes are append-only, with a reserved unknown category described in the comments. [plugins/security-guidance/hooks/ensure_agent_sdk.py:101-139]()

| Area | Code symbols | Documented meaning |
|---|---|---|
| Outcome | `NOOP_SYSTEM`, `NOOP_VENV`, `BUILT`, `BUILD_FAILED` | SDK already importable, venv already usable, installation completed, or build failed. [plugins/security-guidance/hooks/ensure_agent_sdk.py:55-59]() |
| Outcome | `SKIP_SENTINEL`, `HOOK_PY_INCOMPATIBLE`, `BUILT_TARGET`, `NOOP_TARGET` | Another build is in progress, hook Python is too old, target installation succeeded, or target libraries are already importable. [plugins/security-guidance/hooks/ensure_agent_sdk.py:60-74]() |
| Outcome | `SKIP_COOLDOWN`, `SKIP_REVIEWS_OFF` | Skip retries after specified failure conditions, or avoid provisioning when SDK-loading reviews are disabled. [plugins/security-guidance/hooks/ensure_agent_sdk.py:75-85]() |
| Phase | `SDK_BOOTSTRAP_PHASE_CODES` | Numeric labels for `pre`, `venv`, `pip`, `main`, and `pip_target` phases. [plugins/security-guidance/hooks/ensure_agent_sdk.py:101-123]() |
| Error | `SDK_BOOTSTRAP_ERR_CODES` | Numeric labels for listed installation and subprocess error categories. [plugins/security-guidance/hooks/ensure_agent_sdk.py:124-139]() |

The bootstrap declares two retry cooldown periods: 24 hours after a signal-killed build and one hour after a pip-install timeout. The comments describe the first as a mitigation for repeated resource-heavy build failures and the second as a mitigation for repeated wheel downloads on slow connections. [plugins/security-guidance/hooks/ensure_agent_sdk.py:87-99]()

### SDK provisioning flow

**Diagram: `ensure_agent_sdk.py` bootstrap concepts**

```mermaid
flowchart TD
    A["SessionStart"] --> B["ensure_agent_sdk.py"]
    B --> C["_resolve_state_dir"]
    C --> D["_spawn_cwd"]
    B --> E["SDK already imports"]
    E --> F["NOOP_SYSTEM"]
    B --> G["Build or reuse SDK environment"]
    G --> H["NOOP_VENV / BUILT"]
    G --> I["ensurepip fallback"]
    I --> J["BUILT_TARGET / NOOP_TARGET"]
    G --> K["BUILD_FAILED"]
    K --> L["SDK_BOOTSTRAP_PHASE_CODES"]
    K --> M["SDK_BOOTSTRAP_ERR_CODES"]
    G --> N["SKIP_COOLDOWN / SKIP_REVIEWS_OFF"]
```

Sources: `plugins/security-guidance/hooks/hooks.json:4-13`, `plugins/security-guidance/hooks/ensure_agent_sdk.py:1-14`, `plugins/security-guidance/hooks/ensure_agent_sdk.py:27-53`, `plugins/security-guidance/hooks/ensure_agent_sdk.py:55-99`, `plugins/security-guidance/hooks/ensure_agent_sdk.py:101-139`

## Repository resolution

### Command parsing and repository candidates

`reporesolve.py` defines resolution result constants (`RES_NONE`, `RES_CWD`, `RES_COMMAND`, `RES_SHA_SCAN`, `RES_TOUCHED_PATHS`, and `RES_HINT`) and sets of commit and push subcommands. The commit set includes `git commit`, `gt create`, and `gt modify`; the push set includes `git push` and `gt submit`. [plugins/security-guidance/hooks/reporesolve.py:11-19]()

`dirs_from_command()` tokenizes a command and tracks directory changes and push/pop directory operations. For Git commands it recognizes `-C`, `-c`, `--git-dir`, and `--work-tree`, and can restrict candidates to a supplied subcommand set. Its tokenizer treats shell separators as statement boundaries and has a Windows-specific backslash adjustment. [plugins/security-guidance/hooks/reporesolve.py:52-68](), [plugins/security-guidance/hooks/reporesolve.py:70-163]()

`toplevel_from_command()` checks candidate directories from `dirs_from_command()` and asks `_git_toplevel()` for the repository root of existing directories. `scan_roots()` gathers existing roots from the current working directory and `CLAUDE_PROJECT_DIR`. Repository scanning has configurable maximum depth, maximum repository count, and time budget; the skip-directory set includes common generated or dependency directories such as `node_modules`, `.venv`, `.git`, and `vendor`. [plugins/security-guidance/hooks/reporesolve.py:21-27](), [plugins/security-guidance/hooks/reporesolve.py:166-188]()

### Resolution concepts mapped to code entities

**Diagram: Repository-resolution concepts and implementation symbols**

```mermaid
flowchart LR
    A["Git command / working directory"] --> B["dirs_from_command"]
    B --> C["toplevel_from_command"]
    C --> D["_git_toplevel"]
    A --> E["scan_roots"]
    E --> F["iter_git_repos"]
    F --> G["SCAN_MAX_DEPTH"]
    F --> H["SCAN_MAX_REPOS"]
    F --> I["SCAN_BUDGET_S"]
    B --> J["COMMIT_SUBCOMMANDS"]
    B --> K["PUSH_SUBCOMMANDS"]
```

Sources: `plugins/security-guidance/hooks/reporesolve.py:7-27`, `plugins/security-guidance/hooks/reporesolve.py:52-68`, `plugins/security-guidance/hooks/reporesolve.py:70-188`

### Resolution test coverage

The repository-resolution tests exercise command forms including `cd`, subshells, `git -C`, Git directory/work-tree options, environment prefixes, push/pop directory chains, and `gt` commands. They also cover SHA-based repository lookup, bounded repository scans, ignored directories, repository caps, path-to-repository grouping, and `resolve_repo_root()` precedence cases. [plugins/security-guidance/tests/test_repo_resolution.py:20-99](), [plugins/security-guidance/tests/test_repo_resolution.py:102-149](), [plugins/security-guidance/tests/test_repo_resolution.py:152-167]()

Sources: `plugins/security-guidance/tests/test_repo_resolution.py:20-167`

## Session state

### State-file identity and location

`session_state.py` provides per-session state-file plumbing. `_state_key()` prefers `CLAUDE_CODE_REMOTE_SESSION_ID` over the supplied session ID, then replaces characters outside `[A-Za-z0-9._-]` and limits the key to 128 characters. `get_state_file()`, `get_lock_file()`, and `get_commit_log_file()` use that key to form files under the shared state directory. [plugins/security-guidance/hooks/session_state.py:1-11](), [plugins/security-guidance/hooks/session_state.py:26-53]()

`commit_log_files()` lists commit-log files updated since a supplied time, allowing a small five-second timestamp allowance. `cleanup_old_state_files()` removes matching state, lock, temporary, and commit files older than 30 days; its comments also describe cleanup of legacy lock files at the `~/.claude` root. [plugins/security-guidance/hooks/session_state.py:56-72](), [plugins/security-guidance/hooks/session_state.py:75-111]()

### State read and write behavior

`load_state()` reads JSON and normalizes a legacy list into a dictionary with `shown_warnings`; dictionaries receive a default `shown_warnings` list. Missing files produce an empty warnings state, while unreadable or malformed data produces an empty state marked with `state_resets`. [plugins/security-guidance/hooks/session_state.py:114-135]()

For writes, `_RENAME_INTO_PLACE` is false on Windows. `_write_then_rename()` writes a temporary file in the state directory and replaces the destination; on permission failure it returns `False`. `_write_in_place()` is documented as the fallback for Windows or directories that refuse rename-based replacement. [plugins/security-guidance/hooks/session_state.py:137-172]()

The module’s header describes `with_locked_state` as the locked read-modify-write helper and notes that the `atomic_check_*` helpers remain in `security_reminder_hook.py`; the provided excerpt does not include the implementation of `with_locked_state` or the atomic helpers. [plugins/security-guidance/hooks/session_state.py:1-11]()

### Session state mapped to code entities

**Diagram: Session identity to persisted files**

```mermaid
flowchart TD
    A["session_id"] --> B["_state_key"]
    C["CLAUDE_CODE_REMOTE_SESSION_ID"] --> B
    B --> D["get_state_file"]
    B --> E["get_lock_file"]
    B --> F["get_commit_log_file"]
    D --> G["load_state"]
    H["cleanup_old_state_files"] --> D
    H --> E
    H --> F
```

Sources: `plugins/security-guidance/hooks/session_state.py:23-53`, `plugins/security-guidance/hooks/session_state.py:75-135`

Sources: `plugins/security-guidance/hooks/session_state.py:1-11`, `plugins/security-guidance/hooks/session_state.py:23-53`, `plugins/security-guidance/hooks/session_state.py:56-72`, `plugins/security-guidance/hooks/session_state.py:75-172`

## Telemetry and observability

### Launcher and bootstrap metrics

`ensure_agent_sdk.py` imports `interp_reparse_metric`, `launcher_direct_metric`, and `launcher_probe_metrics` from `_base`, alongside output-related helpers. The available excerpt establishes those metric helper names but does not include their implementations or the code that calls them. [plugins/security-guidance/hooks/ensure_agent_sdk.py:27-36]()

The bootstrap’s outcome constants and phase/error maps define numeric telemetry categories. The module comments state that numeric values are used because string-valued plugin metrics were not reaching the metrics warehouse, and that code values must remain stable or append-only for historical interpretation. [plugins/security-guidance/hooks/ensure_agent_sdk.py:55-85](), [plugins/security-guidance/hooks/ensure_agent_sdk.py:101-139]()

### Metric-related test evidence

The provided tests show that test helpers extract metrics from hook output and that bootstrap tests assert returned outcome tuples. For example, the timeout test expects `BUILD_FAILED` with phase `pip` and error `subprocess_timeout`; these are test assertions, not a complete description of the bootstrap’s internal metric-emission path. [plugins/security-guidance/tests/test_sdk_install_timeout.py:97-118](), [plugins/security-guidance/tests/test_chained_commit_push.py:56-59]()

The repository includes additional launcher and state tests for interpreter reparse metrics, spawn working directory, unreadable targets, redirectors, probe environment, Python version selection, state-directory mode, process count, and state-file behavior. Their contents were not included in the supplied excerpts, so their precise assertions are not described here. [plugins/security-guidance/tests/test_interp_reparse_metric.py](), [plugins/security-guidance/tests/test_bootstrap_spawn_cwd.py](), [plugins/security-guidance/tests/test_launcher_unreadable_script.py](), [plugins/security-guidance/tests/test_launcher_redirector.py](), [plugins/security-guidance/tests/test_launcher_probe_env.py](), [plugins/security-guidance/tests/test_launcher_newer_python.py](), [plugins/security-guidance/tests/test_state_dir_mode.py](), [plugins/security-guidance/tests/test_launcher_process_count.py](), [plugins/security-guidance/tests/test_state_file.py]()

Sources: `plugins/security-guidance/hooks/ensure_agent_sdk.py:27-36`, `plugins/security-guidance/hooks/ensure_agent_sdk.py:55-85`, `plugins/security-guidance/hooks/ensure_agent_sdk.py:101-139`, `plugins/security-guidance/tests/test_sdk_install_timeout.py:97-118`, `plugins/security-guidance/tests/test_chained_commit_push.py:56-59`, `plugins/security-guidance/tests/test_interp_reparse_metric.py`, `plugins/security-guidance/tests/test_bootstrap_spawn_cwd.py`, `plugins/security-guidance/tests/test_launcher_unreadable_script.py`, `plugins/security-guidance/tests/test_launcher_redirector.py`, `plugins/security-guidance/tests/test_launcher_probe_env.py`, `plugins/security-guidance/tests/test_launcher_newer_python.py`, `plugins/security-guidance/tests/test_state_dir_mode.py`, `plugins/security-guidance/tests/test_launcher_process_count.py`, `plugins/security-guidance/tests/test_state_file.py`

## Operational constraints and boundaries

- The launcher sets UTF-8 mode before starting Python and converts paths when running under an environment that provides `cygpath`. These are startup-time measures; the launcher comments explicitly state that setting `PYTHONUTF8` inside the interpreter would be too late. [plugins/security-guidance/hooks/sg-python.sh:24-33](), [plugins/security-guidance/hooks/sg-python.sh:39-76]()
- SDK provisioning state is intended to persist under the shared security state directory across plugin updates. The bootstrap comments explain that persistence avoids rebuilding the SDK environment on each update. [plugins/security-guidance/hooks/ensure_agent_sdk.py:5-14]()
- Repository scans are bounded by configurable depth, count, and time-budget settings; the resolver also excludes common dependency/build directories from scans. [plugins/security-guidance/hooks/reporesolve.py:21-27]()
- State keys are sanitized before being used as filename components, and old state files are garbage-collected after a 30-day age threshold. [plugins/security-guidance/hooks/session_state.py:26-35](), [plugins/security-guidance/hooks/session_state.py:75-95]()

Sources: `plugins/security-guidance/hooks/sg-python.sh:24-76`, `plugins/security-guidance/hooks/ensure_agent_sdk.py:5-14`, `plugins/security-guidance/hooks/reporesolve.py:21-27`, `plugins/security-guidance/hooks/session_state.py:26-35`, `plugins/security-guidance/hooks/session_state.py:75-95`

---

