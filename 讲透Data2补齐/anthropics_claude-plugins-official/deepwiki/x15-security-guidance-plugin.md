<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · extra page security-guidance Plugin · fetched 2026-11-22 -->

# security-guidance Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/security-guidance/README.md](plugins/security-guidance/README.md)
- [plugins/security-guidance/hooks/_base.py](plugins/security-guidance/hooks/_base.py)
- [plugins/security-guidance/hooks/diffstate.py](plugins/security-guidance/hooks/diffstate.py)
- [plugins/security-guidance/hooks/extensibility.py](plugins/security-guidance/hooks/extensibility.py)
- [plugins/security-guidance/hooks/gitutil.py](plugins/security-guidance/hooks/gitutil.py)
- [plugins/security-guidance/hooks/llm.py](plugins/security-guidance/hooks/llm.py)
- [plugins/security-guidance/hooks/patterns.py](plugins/security-guidance/hooks/patterns.py)
- [plugins/security-guidance/hooks/security_reminder_hook.py](plugins/security-guidance/hooks/security_reminder_hook.py)
- [plugins/security-guidance/tests/test_add_failure_metric.py](plugins/security-guidance/tests/test_add_failure_metric.py)
- [plugins/security-guidance/tests/test_bare_repo_toplevel.py](plugins/security-guidance/tests/test_bare_repo_toplevel.py)
- [plugins/security-guidance/tests/test_baseline_lookup.py](plugins/security-guidance/tests/test_baseline_lookup.py)
- [plugins/security-guidance/tests/test_call_argument_patterns.py](plugins/security-guidance/tests/test_call_argument_patterns.py)
- [plugins/security-guidance/tests/test_credential_routing.py](plugins/security-guidance/tests/test_credential_routing.py)
- [plugins/security-guidance/tests/test_custom_regex_time_limit.py](plugins/security-guidance/tests/test_custom_regex_time_limit.py)
- [plugins/security-guidance/tests/test_custom_rule_brace_globs.py](plugins/security-guidance/tests/test_custom_rule_brace_globs.py)
- [plugins/security-guidance/tests/test_custom_rule_path_globs.py](plugins/security-guidance/tests/test_custom_rule_path_globs.py)
- [plugins/security-guidance/tests/test_custom_rule_stats.py](plugins/security-guidance/tests/test_custom_rule_stats.py)
- [plugins/security-guidance/tests/test_nested_repos.py](plugins/security-guidance/tests/test_nested_repos.py)
- [plugins/security-guidance/tests/test_network_failure_class.py](plugins/security-guidance/tests/test_network_failure_class.py)
- [plugins/security-guidance/tests/test_pattern_false_positives.py](plugins/security-guidance/tests/test_pattern_false_positives.py)
- [plugins/security-guidance/tests/test_patterns_file_shape.py](plugins/security-guidance/tests/test_patterns_file_shape.py)
- [plugins/security-guidance/tests/test_project_config_files.py](plugins/security-guidance/tests/test_project_config_files.py)
- [plugins/security-guidance/tests/test_project_rules_after_cd.py](plugins/security-guidance/tests/test_project_rules_after_cd.py)
- [plugins/security-guidance/tests/test_renamed_into_review.py](plugins/security-guidance/tests/test_renamed_into_review.py)
- [plugins/security-guidance/tests/test_review_session_persistence.py](plugins/security-guidance/tests/test_review_session_persistence.py)
- [plugins/security-guidance/tests/test_reviewer_context_metrics.py](plugins/security-guidance/tests/test_reviewer_context_metrics.py)
- [plugins/security-guidance/tests/test_reviewer_oauth_token.py](plugins/security-guidance/tests/test_reviewer_oauth_token.py)
- [plugins/security-guidance/tests/test_reviewer_tools.py](plugins/security-guidance/tests/test_reviewer_tools.py)
- [plugins/security-guidance/tests/test_secret_shaped_paths.py](plugins/security-guidance/tests/test_secret_shaped_paths.py)
- [plugins/security-guidance/tests/test_stop_diff_memory.py](plugins/security-guidance/tests/test_stop_diff_memory.py)
- [plugins/security-guidance/tests/test_stop_finding_no_edit_record.py](plugins/security-guidance/tests/test_stop_finding_no_edit_record.py)
- [plugins/security-guidance/tests/test_stop_review_paths.py](plugins/security-guidance/tests/test_stop_review_paths.py)
- [plugins/security-guidance/tests/test_windows_cli_lookup.py](plugins/security-guidance/tests/test_windows_cli_lookup.py)

</details>



## Purpose and Scope

The `security-guidance` plugin reviews Claude-generated code through three complementary layers: immediate pattern warnings, an LLM review of session changes, and an agentic review associated with commits [plugins/security-guidance/README.md:1-9](), [plugins/security-guidance/hooks/security_reminder_hook.py:5-22](). This parent page summarizes the pipeline, hook integration, Git baseline, pattern rules, and extension points. For runtime and launcher details, see [security-guidance Runtime and Launcher](#5.6.1.1); for test coverage, see [security-guidance Test Suite](#5.6.1.2).

Sources: [plugins/security-guidance/README.md:1-9](), [plugins/security-guidance/hooks/security_reminder_hook.py:5-22]()

## Analysis Pipeline Architecture

The layers provide different kinds of feedback: pattern checks are fast and run on file writes; the Stop-hook review analyzes changes since a session baseline; and the commit reviewer can use related-file context to investigate issues that span files [plugins/security-guidance/README.md:3-9](), [plugins/security-guidance/hooks/security_reminder_hook.py:10-22](). The layers have independent environment-variable controls; pattern checks do not require LLM credentials [plugins/security-guidance/README.md:53-75]().

### 1. Pattern-Based Rules (Layer 1)

Pattern checks run after file-write tools and provide concise reminders through hook context [plugins/security-guidance/hooks/security_reminder_hook.py:10-15](). Built-in examples include hardcoded secrets, SQL and command injection, path traversal, unsafe deserialization, and unsafe session configurations [plugins/security-guidance/README.md:3-9](). Project-specific patterns can supplement the built-in rules; see [Extensibility](#extensibility).

### 2. LLM Diff Review (Layer 2)

When Claude finishes a turn, the Stop hook reviews a Git diff against the baseline captured at `UserPromptSubmit`. The review includes a vulnerability scan and an areas-of-concern analysis; findings can send Claude back to address issues before it finishes [plugins/security-guidance/hooks/security_reminder_hook.py:17-22](). The baseline is advanced after analysis so a subsequent Stop iteration can focus on newer changes [plugins/security-guidance/hooks/security_reminder_hook.py:24-35]().

### 3. Agentic Commit Review (Layer 3)

The plugin also provides agentic security review for commits. Unlike a diff-only check, this review can inspect related files to trace data flow across the codebase and investigate cross-file issues [plugins/security-guidance/README.md:3-9](). For interpreter setup, SDK provisioning, and runtime behavior, see [security-guidance Runtime and Launcher](#5.6.1.1).

### Event-to-Code Mapping

This diagram connects the workflow events described by the plugin to its hook entry point and imported implementation modules.

**Workflow events and implementation modules**

```mermaid
flowchart TD
    Prompt["UserPromptSubmit"] --> Hook["security_reminder_hook.py"]
    Edit["Edit or Write"] --> Hook
    Stop["Stop"] --> Hook
    Commit["git commit"] --> Hook
    Hook --> Patterns["patterns.py: SECURITY_PATTERNS"]
    Hook --> DiffState["diffstate.py: save_baseline_sha and consume_stop_state"]
    Hook --> GitUtil["gitutil.py: get_git_diff"]
    Hook --> LLM["llm.py: LLM analysis"]
    Hook --> Extensions["extensibility.py: load_for_session"]
```

Sources: [plugins/security-guidance/hooks/security_reminder_hook.py:5-22](), [plugins/security-guidance/hooks/security_reminder_hook.py:83-105](), [plugins/security-guidance/hooks/diffstate.py:50-65](), [plugins/security-guidance/hooks/gitutil.py:1-15](), [plugins/security-guidance/hooks/extensibility.py:76-103]()

### Review Inputs and Outputs

The pattern layer emits short reminders for the current edit. LLM review uses a Git diff, while agentic commit review may inspect related files; both LLM-based layers depend on available credentials [plugins/security-guidance/hooks/security_reminder_hook.py:10-22](), [plugins/security-guidance/README.md:53-64]().

**Review layer to inputs and feedback**

```mermaid
flowchart LR
    Edit["File edit"] --> PatternCheck["Pattern rules"]
    PatternCheck --> Reminder["additionalContext reminder"]
    Baseline["Git baseline"] --> Diff["Session diff"]
    Diff --> DiffReview["LLM diff review"]
    DiffReview --> Findings["Findings to Claude"]
    Commit["Commit event"] --> Agentic["Agentic review"]
    Agentic --> Related["Related-file investigation"]
    Related --> CommitFindings["Security findings"]
```

Sources: [plugins/security-guidance/hooks/security_reminder_hook.py:10-22](), [plugins/security-guidance/hooks/security_reminder_hook.py:24-35](), [plugins/security-guidance/README.md:3-9]()

## Git Baseline Management

At `UserPromptSubmit`, the plugin captures a baseline representing the working-tree state, including existing uncommitted changes. At Stop, it compares changes against that baseline so pre-existing work is excluded from the session review; after analysis, it updates the baseline for later review iterations [plugins/security-guidance/hooks/security_reminder_hook.py:24-35](). This approach also accounts for commits made during a session, because the comparison is anchored to the captured snapshot rather than only to the current `HEAD` [plugins/security-guidance/hooks/security_reminder_hook.py:32-35]().

`diffstate.py` owns baseline persistence and Stop-state handling: `save_baseline_sha()` and `load_baseline_sha()` store and retrieve the SHA, while `consume_stop_state()` snapshots review state and clears touched paths under a lock [plugins/security-guidance/hooks/diffstate.py:50-65](), [plugins/security-guidance/hooks/diffstate.py:140-151](). For state files, repository resolution, and launcher behavior, see [security-guidance Runtime and Launcher](#5.6.1.1).

**Baseline capture and review cycle**

```mermaid
sequenceDiagram
    participant ClaudeCode as "Claude Code"
    participant Hook as "security_reminder_hook.py"
    participant State as "diffstate.py"
    participant Git as "gitutil.py"
    ClaudeCode->>Hook: "UserPromptSubmit"
    Hook->>State: "save_baseline_sha"
    ClaudeCode->>Hook: "PostToolUse"
    Hook->>State: "record_touched_path"
    ClaudeCode->>Hook: "Stop"
    Hook->>State: "consume_stop_state"
    Hook->>Git: "get_git_diff"
    Hook->>Hook: "LLM diff analysis"
```

Sources: [plugins/security-guidance/hooks/security_reminder_hook.py:24-35](), [plugins/security-guidance/hooks/diffstate.py:50-85](), [plugins/security-guidance/hooks/diffstate.py:140-151](), [plugins/security-guidance/hooks/gitutil.py:1-5]()

## Configuration and Hooks

The plugin is hook-based: its entry-point documentation identifies `UserPromptSubmit`, `PostToolUse`, and `Stop` as hook events [plugins/security-guidance/hooks/security_reminder_hook.py:5-6](). The README describes the three review layers and their toggles; exact hook matcher configuration is maintained separately in `hooks/hooks.json` [plugins/security-guidance/README.md:66-75](), [plugins/security-guidance/hooks/security_reminder_hook.py:5-22]().

### Hook Events and Layer Controls

| Workflow event | Role | Configuration reference |
|---|---|---|
| `UserPromptSubmit` | Captures the session Git baseline [plugins/security-guidance/hooks/security_reminder_hook.py:24-30]() | Hook event is identified in the entry point [plugins/security-guidance/hooks/security_reminder_hook.py:5-6]() |
| `PostToolUse` for edits | Runs pattern-based reminders [plugins/security-guidance/hooks/security_reminder_hook.py:10-15]() | `ENABLE_PATTERN_RULES` controls pattern checks [plugins/security-guidance/README.md:66-75]() |
| `Stop` | Reviews session changes with an LLM [plugins/security-guidance/hooks/security_reminder_hook.py:17-22]() | `ENABLE_CODE_SECURITY_REVIEW` controls LLM reviews [plugins/security-guidance/README.md:66-75]() |
| Commit review | Runs the agentic review layer [plugins/security-guidance/README.md:3-7]() | `ENABLE_COMMIT_REVIEW` controls commit review [plugins/security-guidance/README.md:66-75]() |

Sources: [plugins/security-guidance/hooks/security_reminder_hook.py:5-22](), [plugins/security-guidance/README.md:66-75]()

### Environment Variables and Toggles

Configuration is primarily through environment variables. `SECURITY_GUIDANCE_DISABLE=1` disables the plugin; `ENABLE_PATTERN_RULES=0`, `ENABLE_CODE_SECURITY_REVIEW=0`, and `ENABLE_COMMIT_REVIEW=0` disable their corresponding layers [plugins/security-guidance/README.md:66-75](). `SECURITY_REVIEW_MODEL` controls the diff-review model, while `SG_AGENTIC_MODEL` controls the agentic reviewer [plugins/security-guidance/README.md:29-51]().

Sources: [plugins/security-guidance/README.md:29-51](), [plugins/security-guidance/README.md:66-75]()

## Pattern Pipeline

The built-in `SECURITY_PATTERNS` rules are applied by the pattern layer, which is intended to provide fast reminders on file writes [plugins/security-guidance/hooks/security_reminder_hook.py:10-15](), [plugins/security-guidance/hooks/security_reminder_hook.py:95-100](). The README highlights examples including unsafe YAML and PyTorch loading, untrusted pickle deserialization, raw `innerHTML`, and hardcoded secrets [plugins/security-guidance/README.md:3-5]().

Custom patterns are loaded by `extensibility.load_for_session()` and exposed through `user_patterns()` for use alongside the built-ins [plugins/security-guidance/hooks/extensibility.py:76-113](). Custom rules can use project-specific files and are additive; malformed configuration is non-fatal, and suspiciously slow regex structures are refused [plugins/security-guidance/hooks/extensibility.py:25-39](), [plugins/security-guidance/hooks/extensibility.py:79-103]().

| Pattern category | Example documented behavior | Layer |
|---|---|---|
| Unsafe deserialization | Checks include unsafe `yaml.load`, `torch.load(weights_only=False)`, and `pickle.load` on untrusted data [plugins/security-guidance/README.md:3-5]() | Pattern reminders |
| Injection and browser risks | Examples include SQL injection, command injection, and raw `innerHTML` [plugins/security-guidance/README.md:3-9]() | Pattern reminders |
| Custom project rules | User-defined regex or substring rules supplement built-ins [plugins/security-guidance/hooks/extensibility.py:3-11]() | Pattern reminders |

Sources: [plugins/security-guidance/README.md:3-9](), [plugins/security-guidance/hooks/security_reminder_hook.py:10-15](), [plugins/security-guidance/hooks/extensibility.py:3-11](), [plugins/security-guidance/hooks/extensibility.py:76-113]()

## Extensibility

The plugin supports two additive project-level extension points: `claude-security-guidance.md` appends organization-specific guidance to LLM review prompts, and `security-patterns.yaml`, `.yml`, or `.json` supplies custom pattern rules [plugins/security-guidance/hooks/extensibility.py:3-11](), [plugins/security-guidance/hooks/extensibility.py:54-65](). Discovery includes user configuration and project `.claude` configuration, including local variants [plugins/security-guidance/hooks/extensibility.py:13-23](), [plugins/security-guidance/hooks/extensibility.py:140-154]().

The extension code treats project guidance as additive rather than allowing it to suppress findings, and validates custom regexes to reject patterns that appear vulnerable to catastrophic backtracking [plugins/security-guidance/hooks/extensibility.py:25-39](). For test coverage of custom rules and the broader hook system, see [security-guidance Test Suite](#5.6.1.2).

Sources: [plugins/security-guidance/hooks/extensibility.py:3-39](), [plugins/security-guidance/hooks/extensibility.py:54-65](), [plugins/security-guidance/hooks/extensibility.py:140-154]()

---

