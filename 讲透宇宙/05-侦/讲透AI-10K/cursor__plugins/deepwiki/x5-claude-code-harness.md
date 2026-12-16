<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · extra page Claude Code Harness · fetched 2026-11-19 -->

# Claude Code Harness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [harness/pstack/claude-code/.claude-plugin/plugin.json](harness/pstack/claude-code/.claude-plugin/plugin.json)
- [harness/pstack/claude-code/README.md](harness/pstack/claude-code/README.md)
- [harness/pstack/claude-code/docs/guide/07-overnight.md](harness/pstack/claude-code/docs/guide/07-overnight.md)
- [harness/pstack/claude-code/docs/guide/10-recipes-and-pitfalls.md](harness/pstack/claude-code/docs/guide/10-recipes-and-pitfalls.md)
- [harness/pstack/claude-code/plugin.json](harness/pstack/claude-code/plugin.json)
- [harness/pstack/claude-code/skills/ketchup-video/SKILL.md](harness/pstack/claude-code/skills/ketchup-video/SKILL.md)
- [harness/pstack/claude-code/skills/ketchup/SKILL.md](harness/pstack/claude-code/skills/ketchup/SKILL.md)
- [harness/pstack/claude-code/skills/make-bot-ui/SKILL.md](harness/pstack/claude-code/skills/make-bot-ui/SKILL.md)
- [harness/pstack/claude-code/skills/poteto-help/SKILL.md](harness/pstack/claude-code/skills/poteto-help/SKILL.md)
- [harness/pstack/claude-code/skills/poteto-help/references/recipes.md](harness/pstack/claude-code/skills/poteto-help/references/recipes.md)
- [harness/pstack/claude-code/skills/poteto-mode/playbooks/orchestrate.md](harness/pstack/claude-code/skills/poteto-mode/playbooks/orchestrate.md)
- [pstack/.cursor-plugin/plugin.json](pstack/.cursor-plugin/plugin.json)
- [pstack/README.md](pstack/README.md)
- [pstack/docs/guide/07-overnight.md](pstack/docs/guide/07-overnight.md)
- [pstack/docs/guide/10-recipes-and-pitfalls.md](pstack/docs/guide/10-recipes-and-pitfalls.md)
- [pstack/plugin.json](pstack/plugin.json)
- [pstack/skills/ketchup-video/SKILL.md](pstack/skills/ketchup-video/SKILL.md)
- [pstack/skills/ketchup/SKILL.md](pstack/skills/ketchup/SKILL.md)
- [pstack/skills/make-bot-ui/SKILL.md](pstack/skills/make-bot-ui/SKILL.md)
- [pstack/skills/poteto-help/SKILL.md](pstack/skills/poteto-help/SKILL.md)
- [pstack/skills/poteto-help/references/recipes.md](pstack/skills/poteto-help/references/recipes.md)
- [pstack/skills/poteto-mode/playbooks/orchestrate.md](pstack/skills/poteto-mode/playbooks/orchestrate.md)
- [pstack/skills/principle-build-the-lever/SKILL.md](pstack/skills/principle-build-the-lever/SKILL.md)
- [pstack/skills/unslop/SKILL.md](pstack/skills/unslop/SKILL.md)
- [scripts/generate-pstack-harness-trees.mjs](scripts/generate-pstack-harness-trees.mjs)

</details>



## Purpose and Scope
This page documents the technical implementation of the Claude Code harness for the `pstack` plugin located under `harness/pstack/claude-code` and managed via `scripts/generate-pstack-harness-trees.mjs`. While `pstack` is natively optimized for Cursor's multi-agent runtime, custom modes, and model-routing controls, the Claude Code harness mirrors the plugin tree to make `pstack` compatible with Anthropic's Claude Code CLI. This documentation covers directory mirroring, manifest variations, namespace prefixing, adapter shims, stubbed Cursor-only features, and the CI synchronization workflow.

---

## 1. Tree Mirroring and Generation Mechanism

To support distribution on Claude Code marketplaces via commands like `/plugin marketplace add cursor/plugins` [pstack/README.md:24](), the repository maintains a dedicated harness tree at `harness/pstack/` (and its sub-variant `harness/pstack/claude-code/`). Rather than maintaining duplicate files by hand, the build system uses the Node.js script `scripts/generate-pstack-harness-trees.mjs` to synchronize the core `pstack` source directory with the Claude Code harness target.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DeveloperEditsPstackSource"]
        B["RunSyncScript"]
    end
    subgraph "CodeEntitySpace"
        C["pstack/"] -->|"SourceFiles"| D["scripts/generate-pstack-harness-trees.mjs"]
        D -->|"MirrorsAndTransforms"| E["harness/pstack/"]
        E -->|"ClaudePluginTarget"| F["harness/pstack/claude-code/"]
    end
    A --> C
    B --> D
    
    classDef default stroke:#000,fill:#fff,color:#000;
```
*Diagram 1: Bridging source maintenance to harness generation via `scripts/generate-pstack-harness-trees.mjs`.*

Sources: [pstack/README.md:32-33](), [scripts/generate-pstack-harness-trees.mjs:1-1]()

---

## 2. Manifest Variations and Plugin Directory Contracts

Claude Code expects specific manifest locations and structure under `.claude-plugin/plugin.json` alongside standard root-level plugin descriptors. The generator ensures that both standard schemas and Claude Code specific placement rules are respected.

| Manifest Path | Role & Schema Target | Key Differences |
| :--- | :--- | :--- |
| `pstack/plugin.json` | Universal Agent Plugin Schema [pstack/plugin.json:2]() | Base metadata, author, and keyword configuration for Cursor marketplace ingestion. |
| `harness/pstack/claude-code/.claude-plugin/plugin.json` | Claude Code Marketplace Manifest [harness/pstack/claude-code/.claude-plugin/plugin.json:2]() | Mirrors root properties while satisfying Claude Code's nested directory convention for local/remote plugins. |
| `harness/pstack/claude-code/plugin.json` | Fallback Plugin Manifest [harness/pstack/claude-code/plugin.json:2]() | Ensures root-level resolution compatibility when loaded directly as a standalone package. |

Sources: [pstack/plugin.json:1-21](), [harness/pstack/claude-code/.claude-plugin/plugin.json:1-21](), [harness/pstack/claude-code/plugin.json:1-21]()

---

## 3. Adapter Shims and Namespace Prefixing

Because Claude Code prefixes all installed plugin commands and agents with the marketplace/plugin namespace, commands native to Cursor must be invoked with a prefix [pstack/README.md:30](). For example, `/poteto-mode` becomes `/pstack:poteto-mode` [pstack/README.md:30]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserInvokesPotetoMode"]
        B["ClaudeCodeRuntimeExecution"]
    end
    subgraph "CodeEntitySpace"
        C["harness/pstack/claude-code/"] -->|"LoadsAdapterDoc"| D["docs/harness/claude-code.md"]
        D -->|"NamespacedMapping"| E["/pstack:poteto-mode"]
        E -->|"WritesModelRules"| F["~/.claude/rules/pstack-models.md"]
    end
    A --> C
    B --> E
    
    classDef default stroke:#000,fill:#fff,color:#000;
```
*Diagram 2: Namespace routing and rule path mapping for Claude Code execution.*

The adapter shims documented in `docs/harness/claude-code.md` instruct sessions to map Cursor-specific concepts (such as `.cursor/rules/pstack-models.mdc`) to Claude Code equivalents (such as `~/.claude/rules/pstack-models.md`) [pstack/README.md:30]().

Sources: [pstack/README.md:30](), [harness/pstack/claude-code/skills/poteto-help/SKILL.md:9-10]()

---

## 4. Stubbed and Unsupported Cursor-Only Features

Certain features utilized by `pstack` rely deeply on proprietary Cursor platform integrations. When running within the Claude Code harness, these features are explicitly stubbed or skipped:

* **Custom Modes & Keybinds**: Features that rely on Option+Enter / Alt+Enter custom mode registration or UI agent window panels are treated as standard chat sessions where the user must invoke `/pstack:poteto-mode` explicitly [pstack/SKILL.md:1-22]().
* **Bugbot & Native Automations**: Steps that invoke Cursor-specific background agents like Bugbot or native IDE automations are bypassed with a descriptive one-line log note rather than failing the execution tree [pstack/README.md:30]().
* **Model Configuration Paths**: Model choices are written to `~/.claude/rules/pstack-models.md` instead of `~/.cursor/rules/pstack-models.mdc` [pstack/README.md:30]().
* **Subagent Runtimes**: While Agent Skills format parsing is fully supported by Claude Code, advanced per-role subagent orchestration models rely on harness text instructions rather than native IDE multi-model worker spawning [pstack/skills/poteto-help/SKILL.md:48-50]().

Sources: [pstack/README.md:30](), [pstack/skills/poteto-help/SKILL.md:46-50]()

---

## 5. Synchronization Workflow and CI Checks

To prevent drift between the primary `pstack` plugin tree and the generated Claude Code harness, repository CI pipelines enforce strict synchronization rules [pstack/README.md:32]().

1. **Source Modification**: Engineers make edits to core skills, rules, or manifests inside `pstack/`.
2. **Generation Execution**: Run the generation script locally from the repository root [pstack/README.md:32]():
   ```bash
   node scripts/generate-pstack-harness-trees.mjs
   ```
3. **Commit Artifacts**: Commit both the source changes and the updated files under `harness/pstack/` [pstack/README.md:32]().
4. **CI Gate**: Continuous integration workflows automatically verify tree parity; CI fails if the generated harness copy is out of date [pstack/README.md:32]().

Sources: [pstack/README.md:32-33](), [scripts/generate-pstack-harness-trees.mjs:1-1]()

---

