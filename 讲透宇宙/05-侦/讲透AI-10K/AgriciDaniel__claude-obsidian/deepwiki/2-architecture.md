<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-obsidian · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [RELEASE_MANIFEST.json](RELEASE_MANIFEST.json)
- [SHA256SUMS](SHA256SUMS)

</details>



The `claude-obsidian` system is organized into distinct structural layers that separate the Claude Code plugin environment, the autonomous agent logic (skills), and the persistent storage (the Obsidian vault). Version 2.x introduces a robust **Python Core** that acts as a secure, transactional bridge between agentic intent and filesystem reality, enforcing a "fail-closed" design philosophy.

### System Overview

The following diagram illustrates how user commands flow through the plugin's entry points into the skill-based logic, mediated by the Python core for safe vault interaction.

**Diagram: System Flow and Layer Interaction**
```mermaid
graph TD
    subgraph "Claude-Code-Environment"
        User["User Input"] -- "Slash Command" --> Commands["commands/ Layer"]
        Hooks["hooks/hooks.json"] -- "SessionStart/Stop" --> Logic["Skill Execution"]
    end

    subgraph "Logic-Layer-Skills"
        Logic --> WikiSkill["skills/wiki/SKILL.md"]
        Logic --> IngestSkill["skills/wiki-ingest/SKILL.md"]
        Logic --> ResearchSkill["skills/autoresearch/SKILL.md"]
    end

    subgraph "Python-Core-claude_obsidian/"
        WikiSkill -- "inspect_bundle()" --> Core["transaction.py"]
        Core -- "apply_bundle()" --> VaultRoot["Vault Root"]
        IngestSkill -- "capture_source()" --> Capture["capture.py"]
    end

    subgraph "Storage-Layer-Vault"
        VaultRoot -- "Write" --> WikiDir["wiki/"]
        Capture -- "Store" --> RawDir[".raw/"]
        Core -- "Ledgers" --> Ledgers["wiki/meta/ledgers/"]
        Core -- "Meta" --> VaultMeta[".vault-meta/"]
    end
```
**Sources:** [README.md:152-175](), [claude_obsidian/transaction.py:1-60](), [claude_obsidian/capture.py:1-40]()

---

### 2.1 Plugin Manifest & Distribution
The plugin is defined by a manifest in the `.claude-plugin/` directory. `plugin.json` contains metadata like the version (`2.1.0`) and keywords that allow Claude Code to recognize the repository as a functional extension. Distribution is handled via `marketplace.json`, which defines the `claude-obsidian-marketplace` and allows users to install the tool globally. The v2.x architecture uses an **artifact-only marketplace generation** pattern to ensure development sources remain clean.

For details, see [Plugin Manifest & Distribution](#2.1).

**Sources:** [.claude-plugin/plugin.json:1-28](), [.claude-plugin/marketplace.json:1-31](), [CHANGELOG.md:93-95]()

---

### 2.2 Commands Layer
The Commands layer serves as the primary interface for the user. Located in the `commands/` directory, these Markdown files act as thin dispatchers. When a user types a slash command like `/wiki`, `/save`, or `/wiki-ingest`, Claude reads the corresponding command file, which instructs it to load the relevant skill and execute a specific workflow. These commands are now unified under canonical two-field Agent Skills frontmatter.

For details, see [Commands Layer](#2.2).

**Sources:** [README.md:152-175](), [CHANGELOG.md:111-112]()

---

### 2.3 Lifecycle Hooks
Lifecycle hooks, defined in `hooks/hooks.json`, ensure the system remains consistent across sessions. In v2.x, these are bounded `SessionStart` and `Stop` adapters. `SessionStart` handles context injection (requiring an explicit `CLAUDE_OBSIDIAN_SESSION_CONTEXT=1` opt-in), while `Stop` reports recovery state. Crucially, these hooks are read-only and do not mutate knowledge or Git state directly.

For details, see [Lifecycle Hooks](#2.3).

**Sources:** [CHANGELOG.md:117-119](), [claude_obsidian/hook_adapter.py:1-50]()

---

### 2.4 Vault Directory Structure
The vault is the physical manifestation of the knowledge base. It follows a strict hierarchical layout designed for both human readability in Obsidian and machine readability for Claude. The v2.x architecture enforces a clear **product-vault boundary**, where the vault contains user knowledge (`wiki/`, `.raw/`) and the product core remains external.

**Diagram: Vault Entity Mapping**
```mermaid
graph LR
    subgraph "Input-Space"
        "Source Documents" --> RawDir[".raw/"]
        "Ledgers" --> Ledgers["wiki/meta/ledgers/"]
    end

    subgraph "Processing-Space"
        "Python Core" --> CoreDir["claude_obsidian/"]
        "Logic & Prompts" --> SkillsDir["skills/"]
        "Entry Points" --> CmdDir["commands/"]
    end

    subgraph "Knowledge-Space-wiki/"
        "Master List" --> Index["index.md"]
        "Recent Context" --> Hot["hot.md"]
        "History" --> Log["log.md"]
        "Domain Data" --> SubFolders["entities/, concepts/, sources/"]
    end

    subgraph "Meta-&-Config"
        "Transaction Locks" --> MutLock[".vault-meta/mutation.lock"]
        "Stable IDs" --> AddressCounter[".vault-meta/address-counter.txt"]
        "App Settings" --> ObsDir[".obsidian/"]
    end
```

For details, see [Vault Directory Structure](#2.4).

**Sources:** [README.md:37-52](), [CHANGELOG.md:80-92](), [claude_obsidian/transaction.py:100-150]()

---

