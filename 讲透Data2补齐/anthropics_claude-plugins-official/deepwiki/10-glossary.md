<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · page 10 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/bump-tracking.json](.github/bump-tracking.json)
- [plugins/code-modernization/.claude-plugin/plugin.json](plugins/code-modernization/.claude-plugin/plugin.json)
- [plugins/code-modernization/CHANGELOG.md](plugins/code-modernization/CHANGELOG.md)
- [plugins/code-modernization/README.md](plugins/code-modernization/README.md)
- [plugins/code-modernization/agents/architecture-critic.md](plugins/code-modernization/agents/architecture-critic.md)
- [plugins/code-modernization/agents/test-engineer.md](plugins/code-modernization/agents/test-engineer.md)
- [plugins/code-modernization/commands/modernize-assess.md](plugins/code-modernization/commands/modernize-assess.md)
- [plugins/code-modernization/commands/modernize-brief.md](plugins/code-modernization/commands/modernize-brief.md)
- [plugins/code-modernization/commands/modernize-preflight.md](plugins/code-modernization/commands/modernize-preflight.md)
- [plugins/code-modernization/commands/modernize-reimagine.md](plugins/code-modernization/commands/modernize-reimagine.md)
- [plugins/code-modernization/commands/modernize-status.md](plugins/code-modernization/commands/modernize-status.md)
- [plugins/code-modernization/commands/modernize-transform.md](plugins/code-modernization/commands/modernize-transform.md)
- [plugins/code-modernization/commands/modernize-uplift.md](plugins/code-modernization/commands/modernize-uplift.md)
- [plugins/security-guidance/.claude-plugin/plugin.json](plugins/security-guidance/.claude-plugin/plugin.json)
- [plugins/security-guidance/hooks/diffstate.py](plugins/security-guidance/hooks/diffstate.py)
- [plugins/security-guidance/hooks/ensure_agent_sdk.py](plugins/security-guidance/hooks/ensure_agent_sdk.py)
- [plugins/security-guidance/hooks/gitutil.py](plugins/security-guidance/hooks/gitutil.py)
- [plugins/security-guidance/hooks/security_reminder_hook.py](plugins/security-guidance/hooks/security_reminder_hook.py)
- [plugins/security-guidance/tests/test_add_failure_metric.py](plugins/security-guidance/tests/test_add_failure_metric.py)
- [plugins/security-guidance/tests/test_bare_repo_toplevel.py](plugins/security-guidance/tests/test_bare_repo_toplevel.py)
- [plugins/security-guidance/tests/test_baseline_lookup.py](plugins/security-guidance/tests/test_baseline_lookup.py)
- [plugins/security-guidance/tests/test_bootstrap_spawn_cwd.py](plugins/security-guidance/tests/test_bootstrap_spawn_cwd.py)
- [plugins/security-guidance/tests/test_interp_reparse_metric.py](plugins/security-guidance/tests/test_interp_reparse_metric.py)
- [plugins/security-guidance/tests/test_nested_repos.py](plugins/security-guidance/tests/test_nested_repos.py)
- [plugins/security-guidance/tests/test_renamed_into_review.py](plugins/security-guidance/tests/test_renamed_into_review.py)
- [plugins/security-guidance/tests/test_sdk_install_timeout.py](plugins/security-guidance/tests/test_sdk_install_timeout.py)
- [plugins/security-guidance/tests/test_stop_diff_memory.py](plugins/security-guidance/tests/test_stop_diff_memory.py)
- [plugins/security-guidance/tests/test_stop_finding_no_edit_record.py](plugins/security-guidance/tests/test_stop_finding_no_edit_record.py)
- [plugins/security-guidance/tests/test_stop_review_paths.py](plugins/security-guidance/tests/test_stop_review_paths.py)

</details>



## Purpose and scope

This glossary defines repository-specific terms using the supplied marketplace, `security-guidance`, and `code-modernization` files. It focuses on terms whose meanings can be tied to those file contents; it does not infer implementation details for components whose source was not provided. [`.claude-plugin/marketplace.json:1-20`]() [`plugins/security-guidance/hooks/security_reminder_hook.py:1-53`]() [`plugins/code-modernization/README.md:34-62`]()  
Sources: [`.claude-plugin/marketplace.json:1-20`]() [`plugins/security-guidance/hooks/security_reminder_hook.py:1-53`]() [`plugins/code-modernization/README.md:34-62`]()

## Core Concepts

### Marketplace

The marketplace is the registry described by `.claude-plugin/marketplace.json`. Its top-level metadata includes the marketplace name, description, owner, and a `renames` mapping; its `plugins` array contains plugin entries with fields such as `name`, `description`, `category`, and `source`. [`.claude-plugin/marketplace.json:1-22`]() [`.claude-plugin/marketplace.json:23-37`]()  
The registry uses categories including `security`, `development`, and `productivity` in the entries shown. [`.claude-plugin/marketplace.json:23-37`]() [`.claude-plugin/marketplace.json:55-65`]() [`.claude-plugin/marketplace.json:97-112`]()  
The supplied content establishes the registry structure and examples; it does not specify the runtime process by which Claude Code fetches or displays the registry. [`.claude-plugin/marketplace.json:1-22`]()  
Sources: [`.claude-plugin/marketplace.json:1-37`]() [`.claude-plugin/marketplace.json:55-65`]() [`.claude-plugin/marketplace.json:97-112`]()

### Plugin

A plugin is represented in the supplied files by a marketplace entry and, for `security-guidance`, a plugin manifest at `.claude-plugin/plugin.json`. That manifest declares the plugin’s `name`, `version`, `description`, `author`, and `homepage`. [`plugins/security-guidance/.claude-plugin/plugin.json:1-10`]()  
The marketplace contains both local-path sources, such as `./plugins/agent-sdk-dev`, and external source descriptions, including `git-subdir` and `url` entries. [`.claude-plugin/marketplace.json:55-65`]() [`.claude-plugin/marketplace.json:23-37`]()  
The `renames` object records mappings from former names to replacement names; for example, `adlc` maps to `agentforce-adlc`. [`.claude-plugin/marketplace.json:9-20`]()  
Sources: [`plugins/security-guidance/.claude-plugin/plugin.json:1-10`]() [`.claude-plugin/marketplace.json:9-20`]() [`.claude-plugin/marketplace.json:23-37`]() [`.claude-plugin/marketplace.json:55-65`]()

### Skill

The supplied repository contents list skills as a plugin concept, but do not include a `SKILL.md` file or its parsing and activation implementation. Accordingly, this glossary does not define skill frontmatter, progressive disclosure, or skill triggering behavior from the available code.  
Sources: No supplied file contains a `SKILL.md` definition or implementation.

### Model Context Protocol (MCP)

MCP is referenced in the marketplace description as an integration area, and marketplace entries may describe MCP servers as part of a plugin offering. The supplied files do not include `.mcp.json` configuration or server runtime code, so they do not establish the repository’s MCP configuration or execution details. [`.claude-plugin/marketplace.json:1-4`]() [`.claude-plugin/marketplace.json:97-112`]()  
Sources: [`.claude-plugin/marketplace.json:1-4`]() [`.claude-plugin/marketplace.json:97-112`]()

### Hook

A hook is a lifecycle-triggered plugin script in the `security-guidance` implementation. Its entrypoint documentation identifies `UserPromptSubmit`, `PostToolUse`, and `Stop` as hook events used by the plugin. [`plugins/security-guidance/hooks/security_reminder_hook.py:1-6`]()  
The documented flow uses `PostToolUse` for pattern-based checks and `Stop` for a final diff review. [`plugins/security-guidance/hooks/security_reminder_hook.py:8-22`]()  
Sources: [`plugins/security-guidance/hooks/security_reminder_hook.py:1-22`]()

## System Architecture Diagrams

### Plugin terminology mapped to code entities

This diagram bridges user-facing concepts to concrete identifiers present in the supplied files. The marketplace and manifest are directly represented by JSON files; the security review hook is implemented by `security_reminder_hook.py`. [`.claude-plugin/marketplace.json:1-22`]() [`plugins/security-guidance/.claude-plugin/plugin.json:1-10`]() [`plugins/security-guidance/hooks/security_reminder_hook.py:1-22`]()  
Sources: [`.claude-plugin/marketplace.json:1-22`]() [`plugins/security-guidance/.claude-plugin/plugin.json:1-10`]() [`plugins/security-guidance/hooks/security_reminder_hook.py:1-22`]()

```mermaid
flowchart LR
    subgraph "Natural_Language_Space"
        Marketplace["Plugin marketplace"]
        Plugin["Plugin metadata"]
        EditReview["Security checks after edits"]
        FinalReview["Review session changes"]
    end

    subgraph "Code_Entity_Space"
        Registry[".claude-plugin/marketplace.json"]
        Manifest["plugins/security-guidance/.claude-plugin/plugin.json"]
        HookEntrypoint["security_reminder_hook.py"]
        PostToolUse["PostToolUse"]
        Stop["Stop"]
    end

    Marketplace --> Registry
    Plugin --> Manifest
    EditReview --> PostToolUse
    FinalReview --> Stop
    PostToolUse --> HookEntrypoint
    Stop --> HookEntrypoint
```

### Security-guidance review data flow

The `security-guidance` hook documentation describes a prompt-time baseline, edit-time pattern checks, and a Stop-time review of changes since that baseline. The implementation imports `diffstate`, `gitutil`, `session_state`, and `llm` helpers; those module names define the code entities available to the hook entrypoint. [`plugins/security-guidance/hooks/security_reminder_hook.py:8-22`]() [`plugins/security-guidance/hooks/security_reminder_hook.py:101-153`]()  
Sources: [`plugins/security-guidance/hooks/security_reminder_hook.py:8-22`]() [`plugins/security-guidance/hooks/security_reminder_hook.py:101-153`]()

```mermaid
flowchart TD
    UserPromptSubmit["UserPromptSubmit"]
    Baseline["capture_git_baseline"]
    SaveSHA["save_baseline_sha"]
    PostToolUse["PostToolUse"]
    Patterns["SECURITY_PATTERNS"]
    Stop["Stop"]
    Consume["consume_stop_state"]
    Diff["get_git_diff"]
    Review["LLM diff analysis"]
    Continue["Exit code 2 when findings require continuation"]

    UserPromptSubmit --> Baseline
    Baseline --> SaveSHA
    PostToolUse --> Patterns
    Stop --> Consume
    Consume --> Diff
    Diff --> Review
    Review --> Continue
```

## Specialized Terminology

### Ralph Loop

The supplied contents do not include the `ralph-loop` implementation or its state-file format. The repository table of contents identifies Ralph Loop as an iterative-development topic, but that outline alone does not support implementation details here.  
Sources: No supplied implementation file for `ralph-loop` is included.

### Security Guidance Layers

The `security-guidance` hook documents two primary analysis layers: pattern-based rules on `PostToolUse` and an LLM-based review on `Stop`. The module imports additional security-review and state helpers, but the supplied excerpt does not establish the full behavior of every imported subsystem. [`plugins/security-guidance/hooks/security_reminder_hook.py:8-22`]() [`plugins/security-guidance/hooks/security_reminder_hook.py:77-153`]()  

| Term | Meaning in the supplied implementation |
|---|---|
| Pattern-based rules | Fast checks described as running on file writes through `PostToolUse`; warnings are supplied through `additionalContext`. [`plugins/security-guidance/hooks/security_reminder_hook.py:12-16`]() |
| Baseline SHA | A Git snapshot identifier saved at prompt submission and used by the Stop review to identify session changes. [`plugins/security-guidance/hooks/security_reminder_hook.py:17-35`]() |
| Stop review | The final review described as analyzing the diff against the saved baseline; findings can cause the hook to exit with code 2 so Claude continues. [`plugins/security-guidance/hooks/security_reminder_hook.py:17-22`]() |
| `diffstate` | Module imported by the hook for baseline and review-state operations, including `save_baseline_sha`, `load_baseline_sha`, and `capture_git_baseline`. [`plugins/security-guidance/hooks/security_reminder_hook.py:123-137`]() |
| `gitutil` | Module imported by the hook for Git and diff operations, including `get_git_diff` and diff parsing helpers. [`plugins/security-guidance/hooks/security_reminder_hook.py:105-121`]() |
| Session state | State read and written using `load_state`, `save_state`, and `with_locked_state`, imported from `session_state`. [`plugins/security-guidance/hooks/security_reminder_hook.py:101-104`]() |

The hook’s documented baseline sequence is: capture the starting working-tree state at `UserPromptSubmit`, save its SHA, review changes from that baseline at `Stop`, then update the baseline so a later Stop iteration can focus on newer changes. [`plugins/security-guidance/hooks/security_reminder_hook.py:24-35`]()  
Sources: [`plugins/security-guidance/hooks/security_reminder_hook.py:8-35`]() [`plugins/security-guidance/hooks/security_reminder_hook.py:101-137`]()

### Modernization Workflow

The `code-modernization` README describes a command sequence for analyzing, planning, building, and verifying a modernization. Its listed steps include `modernize-preflight`, `modernize-assess`, `modernize-map`, `modernize-extract-rules`, `modernize-brief`, a build method, `modernize-verify`, and `modernize-harden`. [`plugins/code-modernization/README.md:30-49`]()  
Sources: [`plugins/code-modernization/README.md:30-49`]()

#### Modernization terms

| Term | Meaning |
|---|---|
| `legacy/$system` | The source location used by the commands; it may be a directory or a link to the original code. The modernization instructions say not to modify files under it. [`plugins/code-modernization/commands/modernize-preflight.md:17-31`]() |
| `analysis/$system/` | The location for analysis and planning artifacts referenced by the modernization commands. [`plugins/code-modernization/README.md:28-29`]() |
| `modernized/` | The output location for modernized code; the README distinguishes it from the analysis directory and says legacy source is not edited. [`plugins/code-modernization/README.md:28-29`]() |
| COCOMO index | A relative size measure specified as `2.94 × KSLOC^1.10`; the assessment instructions say it is for ranking systems, not estimating schedule or cost. [`plugins/code-modernization/commands/modernize-assess.md:35-48`]() |
| HITL | Human decision points in the workflow. The README identifies human decisions including preflight answers, rule review, brief approval, acceptance of proof differences, proof sign-off, and patch application. [`plugins/code-modernization/README.md:47-49`]() |

#### Modernization methods

The Modernization Brief defines three build methods: `uplift` for a same-stack version change, `transform` for a cross-stack module rewrite, and `reimagine` for a rebuild on a new architecture. [`plugins/code-modernization/commands/modernize-brief.md:86-88`]()  

| Method | Meaning |
|---|---|
| `uplift` | A same-technology modernization that updates versions while retaining the general stack. [`plugins/code-modernization/commands/modernize-brief.md:86-88`]() |
| `transform` | A cross-stack rewrite of a module. [`plugins/code-modernization/commands/modernize-brief.md:86-88`]() |
| `reimagine` | A greenfield rebuild from extracted intent; the legacy system is treated as a specification source rather than a structural template. [`plugins/code-modernization/commands/modernize-brief.md:86-88`]() [`plugins/code-modernization/commands/modernize-reimagine.md:11-13`]() |
| Proof | Verification based on rerun tests and, where available, comparing old and new outputs on the same inputs. The README describes module verdicts as `PROVEN`, `PARTLY PROVEN`, or `NOT PROVEN`. [`plugins/code-modernization/README.md:51-62`]() |

Sources: [`plugins/code-modernization/commands/modernize-brief.md:86-88`]() [`plugins/code-modernization/commands/modernize-reimagine.md:11-13`]() [`plugins/code-modernization/README.md:51-62`]()

### Pairing and Allowlisting

The supplied contents do not include channel-plugin source files or an `access.json` schema. Pairing, allowlisting, and static-mode behavior therefore cannot be defined from the provided implementation evidence.  
Sources: No supplied channel-plugin implementation file is included.

### LSP Plugin

The repository table of contents identifies LSP plugins and marketplace `lspServers` configuration as topics, but the supplied marketplace excerpt does not include an LSP entry or `lspServers` configuration. No implementation details for LSP plugins can be established from the provided file contents.  
Sources: No supplied LSP configuration or plugin implementation excerpt is included.