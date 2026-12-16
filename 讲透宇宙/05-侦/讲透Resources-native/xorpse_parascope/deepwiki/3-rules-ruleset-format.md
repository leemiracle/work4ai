<!-- source: DeepWiki mcp.deepwiki.com · repo xorpse/parascope · page 3 Rules & Ruleset Format · fetched 2026-11-16 -->

# Rules & Ruleset Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rules/call-to-unbound-copy-functions.yml](rules/call-to-unbound-copy-functions.yml)

</details>



This page provides a high-level overview of the `weggli-ruleset` YAML rule model used by `parascope` to structure, manage, and execute vulnerability patterns against both C/C++ source code and binary pseudocode [README.md:13-15, README.md:116-118](). 

As a parent page, this document outlines how rules encapsulate metadata, regex filters, and `weggli` pattern syntax. For deep technical specifications, see the child pages:
- [Rule YAML Schema](#3.1) — Detailed breakdown of rule fields (`id`, `description`, `severity`, `tags`/`CWE`) and `check-patterns` (`name`, `regex`, `pattern`), plus regex-weggli interaction mechanisms.
- [Bundled Rules & External Rule Sources](#3.2) — Comprehensive walkthrough of bundled rules such as `rules/call-to-unbound-copy-functions.yml` and curated external weggli pattern repositories.

---

## Rule Model Architecture & Overview

`parascope` leverages the `weggli-ruleset` ecosystem to abstract raw AST queries into maintainable YAML configurations [README.md:116-118](). Each ruleset bundles related vulnerability patterns under a unified identifier, associating them with severity levels and standard vulnerability classifications (such as CWE tags) [README.md:116-118]().

```mermaid
---
title: "Rule Model to Code Match Pipeline"
---
graph TD
    YAML[""rules/call-to-unbound-copy-functions.yml""] -->|ParsedBy| Loader[""RuleSetLoader""]
    Loader -->|Instantiates| Matcher[""RuleMatcher""]
    Matcher -->|Executes| Query[""weggli QueryPattern""]
    Query -->|Scans| Target[""BinaryDecompiler / SourceFile""]
    Target -->|Produces| Results[""MatchResultGroup""]
```
*Sources: [README.md:116-152](), [rules/call-to-unbound-copy-functions.yml:1-28]()*

The rule evaluation flow bridges abstract natural language descriptions and security categorizations (like CWE-120) down to concrete AST node matching via `weggli` pattern syntax.

```mermaid
---
title: "Rule Metadata Mapping to Target Functions"
---
graph LR
    CWE[""CWE-120 / CWE-242 / CWE-676""] -->|Tags| Rule[""call-to-unbound-copy-functions""]
    Rule -->|CheckPatterns| Pat[""regex: func=^gets$ or st(r|p)(cpy|cat)$""]
    Pat -->|WeggliAST| Code[""gets() / strcpy() / sprintf()""]
```
*Sources: [README.md:124-152](), [rules/call-to-unbound-copy-functions.yml:1-28]()*

---

## Bundled Rules & Rule Management

Rules are distributed as human-readable YAML files. A canonical example bundled within the codebase is `rules/call-to-unbound-copy-functions.yml`, which targets dangerous standard library functions prone to buffer overflows and memory corruption [README.md:123-152, rules/call-to-unbound-copy-functions.yml:1-29]():

```yaml
id: call-to-unbound-copy-functions
description: call to unbounded copy functions
severity: medium
tags:
- CWE-120
- CWE-242
- CWE-676
check-patterns:
- name: gets
  regex: func=^gets$
  pattern: |
    { $func(); }
- name: st(r|p)(cpy|cat)
  regex: func=st(r|p)(cpy|cat)$
  pattern: |
    { $func(); }
```
*Sources: [rules/call-to-unbound-copy-functions.yml:1-16]()*, [README.md:124-139]()*

By decoupling rule definitions from the core binary and source scanning engines (`src/binary.rs` and `src/source.rs`), security analysts can iteratively expand detection capabilities without modifying Rust source code.

For a complete walkthrough of bundled rules and external pattern collections, see [Bundled Rules & External Rule Sources](#3.2).

---

## Child Pages Navigation

- **[Rule YAML Schema](#3.1)**: Explores the schema fields (`id`, `description`, `severity`, `tags`), structure of `check-patterns`, and how regular expressions interact with `weggli` pattern queries during AST traversal.
- **[Bundled Rules & External Rule Sources](#3.2)**: Analyzes `rules/call-to-unbound-copy-functions.yml` [rules/call-to-unbound-copy-functions.yml:1-28]() in detail and catalogs external `weggli` pattern repositories referenced by the project [README.md:156-162]().

*Sources: [README.md:114-162](), [rules/call-to-unbound-copy-functions.yml:1-28]()*

---

