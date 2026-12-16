<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/mcode-stack · page 2 Plugin and Marketplace Architecture · fetched 2026-12-14 -->

# Plugin and Marketplace Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [stacks/README.md](stacks/README.md)

</details>



This section provides a high-level overview of how team stacks are packaged, structured, and distributed as plugins across multiple agent runtimes. Stacks encapsulate runnable agent skills, workflows, and plain-text checklists [stacks/README.md:1-11](). 

For comprehensive details, refer to the following child pages:
- [Marketplace Registries](#2.1) — Covers registry files like `.claude-plugin/marketplace.json` and `.agents/plugins/marketplace.json`, plugin entries, categories, and source paths.
- [Per-Stack Plugin Manifests](#2.2) — Covers manifest flavors (`plugin.json`, `.claude-plugin`, `.codex-plugin`, `.minimax-plugin`), required fields, skill registration, and versioning.
- [Stack Template and Authoring a New Stack](#2.3) — Covers `templates/stack-template` scaffolding, directory conventions, naming rules, `WORKFLOW.md`, and example `SKILL.md`.

---

## Architecture Overview

The plugin and marketplace architecture bridges natural language instructions with executable runtime structures. Stacks reside under the `stacks/` directory [stacks/README.md:3-11]() and are registered in marketplace JSON files so that agent runtimes can discover, install, and execute them.

### Diagram: Marketplace Discovery to Stack Resolution

```mermaid
graph TD
    User[""User Agent Runtime""] --> MarketplaceJSON["".claude-plugin/marketplace.json""]
    MarketplaceJSON --> RonnyPlugin[""./stacks/ronny""]
    MarketplaceJSON --> JiachenPlugin[""./stacks/jiachen""]
    MarketplaceJSON --> ReqTpmPlugin[""./stacks/req-tpm""]
    RonnyPlugin --> ManifestRonny[""stacks/ronny/.minimax-plugin/plugin.json""]
    JiachenPlugin --> ManifestJiachen[""stacks/jiachen/.minimax-plugin/plugin.json""]
    ReqTpmPlugin --> ManifestReqTpm[""stacks/req-tpm/.minimax-plugin/plugin.json""]
    Validator[""scripts/check.mjs""] --> MarketplaceJSON
    Validator --> ManifestRonny
```
*Sources: [.claude-plugin/marketplace.json:1-41](), [stacks/README.md:1-35]()*

---

## Marketplace Registries Overview

Marketplace registries act as the central index for discoverable plugins. The repository maintains registry files such as `.claude-plugin/marketplace.json` and `.agents/plugins/marketplace.json` [.claude-plugin/marketplace.json:1-41](). Each entry specifies metadata including the plugin `name`, relative `source` path, `description`, `category`, and `author` information [.claude-plugin/marketplace.json:9-40]().

For detailed schema definitions, plugin entry formats, and category mappings, see [Marketplace Registries](#2.1).

*Sources: [.claude-plugin/marketplace.json:1-41]()*

---

## Per-Stack Plugin Manifests Overview

Every stack functions as an independent plugin package equipped with manifest files that define its interface to the agent runtime. The architecture supports four manifest flavors (`plugin.json`, `.claude-plugin`, `.codex-plugin`, `.minimax-plugin`) to ensure cross-runtime compatibility [stacks/README.md:5-20](). These manifests declare required fields, register underlying skills, and track semantic versioning.

For details on manifest attributes, schema differences, and skill registration rules, see [Per-Stack Plugin Manifests](#2.2).

*Sources: [stacks/README.md:1-35]()*

---

## Stack Authoring and Scaffolding Overview

New team stacks are created by copying the canonical scaffolding template located at `templates/stack-template` into the `stacks/` directory [stacks/README.md:17-19](). Stack names must adhere to strict naming conventions (lowercase letters, digits, and hyphens) which double as the directory name and the plugin identifier [stacks/README.md:17-18](). Authors define execution guides via `WORKFLOW.md` and individual skills via `SKILL.md` files [stacks/README.md:19-20]().

### Diagram: Multi-Runtime Plugin Package Structure

```mermaid
graph TD
    StackDir[""stacks/id (Stack Directory)""] --> MinimaxPlugin["".minimax-plugin/plugin.json""]
    StackDir --> ClaudePlugin["".claude-plugin/plugin.json""]
    StackDir --> CodexPlugin["".codex-plugin/plugin.json""]
    StackDir --> WorkflowFile[""WORKFLOW.md""]
    StackDir --> SkillFile[""SKILL.md""]
    ValidationScript[""scripts/check.mjs""] --> StackDir
```
*Sources: [stacks/README.md:15-28]()*

For step-by-step authoring guidelines, directory conventions, and validation workflows using `scripts/check.mjs`, see [Stack Template and Authoring a New Stack](#2.3).

*Sources: [stacks/README.md:15-35]()*, [.claude-plugin/marketplace.json:1-41]()

---

