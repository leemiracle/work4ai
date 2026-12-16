<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/open-code-review · page 4 Configuration System · fetched 2026-11-19 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/preview_test.go](internal/agent/preview_test.go)
- [internal/config/allowlist/allowed_ext_test.go](internal/config/allowlist/allowed_ext_test.go)
- [internal/config/allowlist/default_exclude_patterns.json](internal/config/allowlist/default_exclude_patterns.json)
- [internal/config/allowlist/supported_file_types.json](internal/config/allowlist/supported_file_types.json)
- [internal/config/rules/rule_docs/nushell.md](internal/config/rules/rule_docs/nushell.md)
- [internal/config/rules/system_rules.json](internal/config/rules/system_rules.json)
- [internal/config/rules/system_rules_test.go](internal/config/rules/system_rules_test.go)
- [pages/src/content/docs/en/review-rules.md](pages/src/content/docs/en/review-rules.md)
- [pages/src/content/docs/ja/review-rules.md](pages/src/content/docs/ja/review-rules.md)
- [pages/src/content/docs/ko/review-rules.md](pages/src/content/docs/ko/review-rules.md)
- [pages/src/content/docs/ru/review-rules.md](pages/src/content/docs/ru/review-rules.md)
- [pages/src/content/docs/zh/review-rules.md](pages/src/content/docs/zh/review-rules.md)

</details>



Open Code Review (OCR) employs a layered configuration system that balances global user preferences with project- and task-specific customizations [cmd/opencodereview/config_cmd.go:19-42](). This architecture coordinates low-level provider credentials, review rules, prompt templates, and file filtering allowlists [internal/config/rules/system_rules.json:1-58](). 

The configuration sources are organized by a strict precedence hierarchy, enabling flexible overrides while ensuring sensible defaults [cmd/opencodereview/config_cmd.go:101-129](). At runtime, OCR merges these layers to build the effective configuration for review and scan agents [internal/config/rules/system_rules_test.go:59-63]().

Sources: [cmd/opencodereview/config_cmd.go:19-42](), [cmd/opencodereview/config_cmd.go:101-129](), [internal/config/rules/system_rules.json:1-58](), [internal/config/rules/system_rules_test.go:59-63]()

---

## Configuration Hierarchy Overview

OCR resolves configuration and rules across a multi-tier priority chain [cmd/opencodereview/config_cmd.go:19-42]():

| Priority | Configuration Source | Description |
|----------|---------------------|-------------|
| 1 (Highest) | CLI Override (`--rule` flag, `ocr config set`) | Explicit command-line flags or set values that override all other levels [cmd/opencodereview/config_cmd.go:46-54]() |
| 2 | Project Rule File (`<repo>/.opencodereview/rule.json`) | Repository-local rules intended to be safely committed and shared [internal/config/rules/system_rules_test.go:59-63]() |
| 3 | User Global Config (`~/.opencodereview/config.json`) | User-wide preferences, model selections, and provider credentials [cmd/opencodereview/config_cmd.go:92-99]() |
| 4 (Lowest) | Embedded System Defaults (`system_rules.json`) | Built-in language-specific rules shipped directly inside the binary [internal/config/rules/system_rules.json:1-58]() |

The resolution mechanism falls back gracefully: if a higher-priority file is absent, the system checks the next tier without throwing errors [cmd/opencodereview/config_cmd.go:107-110](). Because the system layer is embedded, a baseline rule set is always present [internal/config/rules/system_rules.json:1-58]().

Title: "OCRConfigurationEntityMap"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PR["ProjectRuleJSON"]
        SR["SystemRulesJSON"]
        RD["RuleDocsMarkdown"]
        TT["TaskTemplateJSON"]
    end

    subgraph "CodeEntitySpace"
        CFG["ConfigStruct"]
        RES["SystemRuleResolver"]
        FF["FileFilterPipeline"]
        PE["ProviderEntry"]
        RE["ResolvedEndpoint"]
    end

    PR -- "Overrides" --> RES
    SR -- "ProvidesDefaults" --> RES
    RD -- "LoadedBy" --> RES
    CFG -- "Contains" --> PE
    CFG -- "ResolvesTo" --> RE
    PR -- "Defines" --> FF
    
    RES -- "DeterminesRuleFor" --> Path["FilePath"]
    FF -- "Filters" --> Path
```
Sources: [cmd/opencodereview/config_cmd.go:19-99](), [internal/config/rules/system_rules.json:1-58](), [internal/config/rules/system_rules_test.go:59-63]()

---

## 4.1 User and Provider Configuration

Global user and provider settings reside in `~/.opencodereview/config.json` [cmd/opencodereview/config_cmd.go:92-99](). This file tracks provider selection, API credentials, target models, and token limits [cmd/opencodereview/config_cmd_test.go:39-48](). Management is handled via CLI subcommands like `ocr config set` and interactive Bubble Tea terminal user interfaces (TUI) [cmd/opencodereview/config_cmd.go:46-83](), [cmd/opencodereview/provider_tui.go:13-18](). The codebase enforces secure file permissions (`0600`) and masks sensitive credentials upon output [cmd/opencodereview/provider_cmd_test.go:43-67](), [cmd/opencodereview/config_cmd.go:131-138]().

For details, see [User and Provider Configuration](#4.1).

Sources: [cmd/opencodereview/config_cmd.go:21-99](), [cmd/opencodereview/config_cmd_test.go:39-48](), [cmd/opencodereview/provider_tui.go:13-18](), [cmd/opencodereview/provider_cmd_test.go:43-67]()

---

## 4.2 Review Rules Engine

The review rules engine dictates model focus areas per file path using a four-tier rule resolution chain [internal/config/rules/system_rules.json:1-58](), [internal/config/rules/system_rules_test.go:19-50](). Configuration files declare `include` glob filters, `exclude` patterns, and ordered rule definitions linking paths to prompt directives [internal/config/rules/system_rules.json:1-58](). Glob pattern matching supports brace expansion alongside system rule merging via `merge_system_rule` flags [internal/config/rules/system_rules_test.go:19-50]().

For details, see [Review Rules Engine](#4.2).

Sources: [internal/config/rules/system_rules.json:1-58](), [internal/config/rules/system_rules_test.go:19-50]()

---

## 4.3 Prompt Templates and Task Configuration

Review operations are divided into structured tasks governed by prompt templates [pages/src/content/docs/en/review-rules.md:150-165](). These templates define task types (`MAIN_TASK`, `PLAN_TASK`), execution timeouts, token budgeting limits, and dynamic markdown prompt resolution based on active rules [pages/src/content/docs/en/review-rules.md:150-165]().

For details, see [Prompt Templates and Task Configuration](#4.3).

Sources: [pages/src/content/docs/en/review-rules.md:150-165]()

---

## 4.4 File Allowlist and Filtering

Files are processed through a filtering pipeline enforcing supported extension allowlists, default exclusion patterns, binary file detection, and secret path protections [internal/config/allowlist/supported_file_types.json:1-117](), [internal/config/allowlist/default_exclude_patterns.json:1-105](). Include and exclude override settings provide user customization while maintaining strict security boundaries [pages/src/content/docs/en/review-rules.md:140-165]().

For details, see [File Allowlist and Filtering](#4.4).

Sources: [internal/config/allowlist/supported_file_types.json:1-117](), [internal/config/allowlist/default_exclude_patterns.json:1-105](), [internal/config/allowlist/allowed_ext_test.go:144-227]()

---

### Rule Resolution and Filtering Architecture

Title: "RuleResolutionArchitectureMap"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SJSON["system_rules.json"]
        DEXT["supported_file_types.json"]
        DEXC["default_exclude_patterns.json"]
        DSEC["default_secret_patterns.json"]
    end

    subgraph "CodeEntitySpace"
        LD["LoadDefault()"]
        EX["expandBraces()"]
        SF["IsAllowedExt()"]
        FP["SelectFiles()"]
    end

    SJSON -- "ParsedBy" --> LD
    DEXT -- "EnforcedBy" --> SF
    DEXC -- "CheckedIn" --> FP
    DSEC -- "CheckedIn" --> FP
    LD -- "Uses" --> EX
    SF -- "CalledBy" --> FP
```
Sources: [internal/config/rules/system_rules_test.go:59-63](), [internal/config/allowlist/allowed_ext_test.go:200-248]()

---

For comprehensive guidance and deeper technical details, consult the child pages below:

- [User and Provider Configuration](#4.1) — Configuration file schema, `ocr config` commands, interactive TUI, and secure persistence.
- [Review Rules Engine](#4.2) — Priority chain, glob pattern matching, rule merging logic, and system rules.
- [Prompt Templates and Task Configuration](#4.3) — Task types, timeouts, token limits, and prompt resolution details.
- [File Allowlist and Filtering](#4.4) — Extension allowlists, exclude patterns, secret path detection, and filter pipeline.

---

