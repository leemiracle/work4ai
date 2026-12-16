<!-- source: DeepWiki mcp.deepwiki.com · repo 1jehuang/jcode · extra page File and Search Tools · fetched 2026-11-19 -->

# File and Search Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/jcode-app-core/src/catchup.rs](crates/jcode-app-core/src/catchup.rs)
- [crates/jcode-app-core/src/tool/agentgrep.rs](crates/jcode-app-core/src/tool/agentgrep.rs)
- [crates/jcode-app-core/src/tool/agentgrep/args.rs](crates/jcode-app-core/src/tool/agentgrep/args.rs)
- [crates/jcode-app-core/src/tool/agentgrep/context.rs](crates/jcode-app-core/src/tool/agentgrep/context.rs)
- [crates/jcode-app-core/src/tool/agentgrep_tests.rs](crates/jcode-app-core/src/tool/agentgrep_tests.rs)
- [crates/jcode-app-core/src/tool/ambient.rs](crates/jcode-app-core/src/tool/ambient.rs)
- [crates/jcode-app-core/src/tool/batch.rs](crates/jcode-app-core/src/tool/batch.rs)
- [crates/jcode-app-core/src/tool/batch_tests.rs](crates/jcode-app-core/src/tool/batch_tests.rs)
- [crates/jcode-app-core/src/tool/conversation_search.rs](crates/jcode-app-core/src/tool/conversation_search.rs)
- [crates/jcode-app-core/src/tool/mod.rs](crates/jcode-app-core/src/tool/mod.rs)
- [crates/jcode-app-core/src/tool/tests.rs](crates/jcode-app-core/src/tool/tests.rs)
- [crates/jcode-base/src/memory_prompt.rs](crates/jcode-base/src/memory_prompt.rs)
- [crates/jcode-base/src/process_memory.rs](crates/jcode-base/src/process_memory.rs)
- [crates/jcode-base/src/prompt/system_prompt.md](crates/jcode-base/src/prompt/system_prompt.md)
- [crates/jcode-base/src/runtime_memory_log.rs](crates/jcode-base/src/runtime_memory_log.rs)
- [crates/jcode-base/src/runtime_memory_log_tests.rs](crates/jcode-base/src/runtime_memory_log_tests.rs)
- [crates/jcode-base/src/session/memory_profile.rs](crates/jcode-base/src/session/memory_profile.rs)
- [crates/jcode-base/src/session/storage_paths.rs](crates/jcode-base/src/session/storage_paths.rs)
- [crates/jcode-tool-core/src/lib.rs](crates/jcode-tool-core/src/lib.rs)
- [crates/jcode-tool-types/src/lib.rs](crates/jcode-tool-types/src/lib.rs)
- [crates/jcode-tui-tool-display/src/lib.rs](crates/jcode-tui-tool-display/src/lib.rs)
- [crates/jcode-tui/src/tui/app/debug_profile.rs](crates/jcode-tui/src/tui/app/debug_profile.rs)
- [src/cli/dispatch_tests.rs](src/cli/dispatch_tests.rs)

</details>



This page details the file manipulation, diffing, structural search, indexing, and configuration-aware tooling subsystem in `jcode`. These tools allow agent turns and direct client actions to interact safely with disk state, execute structured queries across codebases and past sessions, and track configuration live-reloading.

---

## 1. File Operation Tools

File modification tools in `crates/jcode-app-core/src/tool/` adhere to transactional safety guarantees: edits either apply completely or abort atomically without partial corruption. The foundational operations include `read`, `write`, `edit`, `multiedit`, `patch`, `apply_patch`, and `replace`.

- **`EditTool`**: Performs exact string replacements within a single file. It accepts either an array of `EditOperation` structures or single-edit shorthands (`old_string`/`new_string`) [crates/jcode-app-core/src/tool/edit.rs:22-68]. It verifies occurrence counts (aborting if 0 or >1 unless `replace_all` is set) before applying updates sequentially in memory [crates/jcode-app-core/src/tool/edit.rs:107-132]. Note that legacy aliases like `multiedit` and `multi_edit` map directly into `edit` [crates/jcode-tool-types/src/lib.rs:89-91].
- **`ApplyPatchTool`**: Handles multi-file patches in Codex (`*** Begin Patch`) format or unified diffs, routing plain unified diffs to the inner `PatchTool` [crates/jcode-app-core/src/tool/apply_patch.rs:57-102]. It acquires file locks across all target paths before executing additions, updates, or deletions [crates/jcode-app-core/src/tool/apply_patch.rs:113-123]. Legacy aliases like `patch` map directly into `apply_patch` [crates/jcode-tool-types/src/lib.rs:92].
- **`PatchTool`**: Parses and applies standard unified diffs (`---`/`+++` headers) with chunk verification [crates/jcode-app-core/src/tool/patch.rs:38-99].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A1["UserIntent: \"Edit file contents\""]
        A2["UserIntent: \"Apply multi-file patch\""]
    end
    subgraph "CodeEntitySpace"
        B1["EditTool::execute"]
        B2["ApplyPatchTool::execute"]
        B3["PatchTool::execute"]
        C1["apply_edits"]
        C2["parse_apply_patch"]
        C3["parse_patch"]
    end
    A1 --> B1
    A2 --> B2
    B1 --> C1
    B2 --> C2
    C2 --> B3
    B3 --> C3
```
Sources: `crates/jcode-app-core/src/tool/edit.rs:22-132`, `crates/jcode-app-core/src/tool/apply_patch.rs:57-123`, `crates/jcode-app-core/src/tool/patch.rs:38-99`, `crates/jcode-tool-types/src/lib.rs:71-116`

---

## 2. Diffing and File Snapshotting

To provide rich visual feedback and bus events, file changes generate unified diffs and trigger file touch broadcasts.

- **Snapshotting**: Before mutating files, transactional wrappers snapshot existing file contents using `super::file_diff::snapshot(&resolved)` [crates/jcode-app-core/src/tool/apply_patch.rs:133].
- **Bus Events**: Successful mutations publish file touch and file operation events to the event bus (`Bus` / `FileTouch`), enabling the TUI to render real-time modification previews and diff panes [crates/jcode-app-core/src/tool/apply_patch.rs:159-166].

Sources: `crates/jcode-app-core/src/tool/apply_patch.rs:133-166`, `crates/jcode-app-core/src/tool/patch.rs:72-98`

---

## 3. Structural Search via `AgentGrepTool`

The `agentgrep` tool wraps the underlying `agentgrep` crate to provide multi-modal code inspection [crates/jcode-app-core/src/tool/agentgrep.rs:6-12].

### Supported Modes
1. **`grep`**: Literal or regex searching across workspace files, limited by a default region cap (`DEFAULT_GREP_MAX_REGIONS = 200`) [crates/jcode-app-core/src/tool/agentgrep.rs:44-88].
2. **`find`**: File name searching with whitespace-split ranking terms [crates/jcode-app-core/src/tool/agentgrep.rs:69-99].
3. **`outline`**: Symbol and structure extraction for a single target file [crates/jcode-app-core/src/tool/agentgrep.rs:105-135].
4. **`trace` / `smart`**: Relationship query DSL parsing (`subject:`, `relation:`, `support:`) [crates/jcode-app-core/src/tool/agentgrep.rs:137-174].

### Foreground Budget and Background Promotion
To prevent long-running searches from blocking the agent loop, `agentgrep` enforces a foreground execution budget (`AGENTGREP_FOREGROUND_BUDGET = 5s`) [crates/jcode-app-core/src/tool/agentgrep.rs:23]. If a search exceeds this threshold, execution is promoted to a background task while returning a continuation notice to the agent [crates/jcode-app-core/src/tool/agentgrep_tests.rs:64-91].

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        S1["Query: \"Find references to auth_status\""]
        S2["Query: \"Find files named config\""]
    end
    subgraph "CodeEntitySpace"
        T1["AgentGrepTool::execute"]
        T2["build_grep_args"]
        T3["build_find_args"]
        T4["run_grep"]
        T5["run_find"]
    end
    S1 --> T1
    S2 --> T1
    T1 -->|grep mode| T2
    T1 -->|find mode| T3
    T2 --> T4
    T3 --> T5
```
Sources: `crates/jcode-app-core/src/tool/agentgrep.rs:6-203`, `crates/jcode-app-core/src/tool/agentgrep/args.rs:45-170`, `crates/jcode-app-core/src/tool/agentgrep_tests.rs:64-91`

---

## 4. Session and Conversation Search Indices

Fast conversational and historical retrieval is powered by an incremental hashed-token index (`TokenHashIndex`) backed by compact Bloom filters (`TokenBloom`) [crates/jcode-app-core/src/tool/session_search_index.rs:1-98].

- **Token Hashing**: Text query terms and file bodies are tokenized and hashed using the FNV-1a 32-bit hash algorithm (`hash_token`) [crates/jcode-app-core/src/tool/session_search_index.rs:157-165]. Tokens exceeding `MAX_INDEX_TOKEN_LEN` (32 bytes) are dropped.
- **Bloom Filters**: Each indexed file records a Bloom filter (`TokenBloom`) sized at 8 bits per distinct token (`BLOOM_BITS_PER_TOKEN`) with 4 hash probes (`BLOOM_HASHES`), achieving a ~2–3% false-positive rate while reducing resident memory usage by 4x compared to exact sets [crates/jcode-app-core/src/tool/session_search_index.rs:39-46].
- **Incremental Caching**: Indices verify file identities (`key`, `mtime_ms`, `size`); unchanged files reuse existing Bloom filters without re-reading disk contents [crates/jcode-app-core/src/tool/session_search_index.rs:1-8].

Sources: `crates/jcode-app-core/src/tool/session_search_index.rs:1-176`

---

## 5. Configuration Edit Notices & Liveness Tracking

When an agent or user edits `config.toml`, `jcode` checks whether the modified settings take effect immediately or require a restart.

- **`ConfigEditWatch`**: Monitors active configuration files during write and patch operations [crates/jcode-app-core/src/tool/apply_patch.rs:108].
- **Change Summarization**: `summarize_toml_change` parses before and after states, diffing dotted keys.
- **Liveness Classification**: Keys are categorized as live (re-read via the config cache on each access, e.g., `keybindings.*`, `display.*`) or requiring restart (`gateway.*`, `acp.*`, `launch_hotkeys.*`). Edits that break TOML syntax emit explicit warning notices rather than failing silently.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1["User/Agent modifies config.toml"]
    end
    subgraph "CodeEntitySpace"
        C1["ConfigEditWatch::begin"]
        C2["ApplyPatchTool / WriteTool"]
        C3["ConfigEditWatch::finish"]
        C4["summarize_toml_change"]
        C5["ToolOutput Notice"]
    end
    N1 --> C1
    C1 --> C2
    C2 --> C3
    C3 --> C4
    C4 --> C5
```
Sources: `crates/jcode-app-core/src/tool/apply_patch.rs:108`, `crates/jcode-app-core/src/tool/config_edit_notice_tests.rs:23-140`

---

