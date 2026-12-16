# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [RELEASE_MANIFEST.json](RELEASE_MANIFEST.json)
- [SHA256SUMS](SHA256SUMS)
- [claude_obsidian/__init__.py](claude_obsidian/__init__.py)

</details>



`claude-obsidian` v2.x is a local-first knowledge engine that transforms a standard Obsidian vault into a persistent, compounding "AI Second Brain." Unlike traditional RAG (Retrieval-Augmented Generation) systems that perform transient lookups, this project implements a **compounding knowledge loop** where an AI agent (Claude) autonomously writes, organizes, and maintains a structured knowledge base [README.md:27-31]().

The system is built on a two-part architecture: a **product package** containing the Python core and skills, and a **user vault** where the knowledge resides [README.md:95-97](). The v2.x release introduces a robust Python core designed for transaction safety, deterministic linting, and content-addressed storage [claude_obsidian/__init__.py:1-6]().

## The Compounding Knowledge Loop

The system is organized around a repeatable cycle: capture sources, ground claims, connect knowledge, and retrieve it for future use [README.md:39-43]().

| Phase | Description | Code Entry Point |
| :--- | :--- | :--- |
| **Capture** | Offline-first ingestion of sources into `.raw/` with durable queues [claude_obsidian/capture.py:1-15](). | `/wiki-ingest` |
| **Synthesis** | Transforming sources into linked notes using the provenance-aware ledger system [claude_obsidian/ledgers.py:10-25](). | `/save` |
| **Connection** | Building hierarchical indexes and Maps of Content (MOCs) [WIKI.md:137-168](). | `/wiki` |
| **Retrieval** | Grounded querying using a BM25 pipeline and Nomic v2 MoE reranking [bin/setup-retrieve.sh:1-10](). | `/wiki-query` |

**Sources:** [README.md:37-52](), [claude_obsidian/capture.py:1-15](), [claude_obsidian/ledgers.py:1-30](), [WIKI.md:137-168]()

## System Architecture

The v2.x architecture strictly separates the **Python Core** (logic) from the **Skills** (orchestration) and the **Vault** (data).

### High-Level Components

The diagram below bridges the natural language space of agent commands to the code entities and filesystem locations that implement them.

**Diagram: System Entity Mapping**
```mermaid
graph TD
    subgraph "Product Package (Logic Space)"
        CORE["claude_obsidian/ core"]
        TRANS["transaction.py"]
        LINT["lint_engine.py"]
        CAPT["capture.py"]
        CORE --> TRANS
        CORE --> LINT
        CORE --> CAPT
    end

    subgraph "Skills & Commands (Orchestration)"
        CMD["commands/"] -- "dispatches to" --> SKILL["skills/"]
        SKILL -- "calls" --> CORE
    end

    subgraph "User Vault (Data Space)"
        TRANS -- "mutates" --> WIKI["wiki/ (Markdown)"]
        CAPT -- "writes" --> RAW[".raw/ (Sources)"]
        LINT -- "reads" --> META[".vault-meta/ (State)"]
        WIKI --> INDEX["index.md"]
        WIKI --> LOG["log.md"]
    end
```
**Sources:** [claude_obsidian/__init__.py:1-6](), [claude_obsidian/transaction.py:1-20](), [claude_obsidian/capture.py:1-10](), [README.md:152-166]()

## Safety and Portability

`claude-obsidian` implements a **fail-closed design philosophy**. All mutations are handled by a transaction engine that uses a `MutationLock` and a five-step lifecycle (lock → expand → prepare → journal → apply) to ensure vault integrity [claude_obsidian/transaction.py:25-45](). The system is also designed for multi-agent support, allowing environments like Gemini, Cursor, and Windsurf to share the same knowledge core [README.md:140-150]().

**Diagram: Transaction Safety Flow**
```mermaid
sequenceDiagram
    participant S as Skill (e.g., wiki-ingest)
    participant T as transaction.py (MutationLock)
    participant V as Vault Filesystem

    S->>T: apply_bundle(bundle)
    T->>T: _prepare_bundle() (Validation)
    T->>V: _write_journal() (Atomic Log)
    T->>V: _apply_mutations() (Final Write)
    Note over T,V: If failure, _restore_journal() triggers
    T-->>S: Result (Success/Fail)
```
**Sources:** [claude_obsidian/transaction.py:1-100](), [README.md:76-77](), [claude_obsidian/checkpoint.py:1-15]()

## Navigation

For detailed technical documentation, refer to the following sections:

*   **[Getting Started & Installation](#1.1)**: Guide for `setup-vault.sh`, vault initialization vs. adoption, and environment verification [README.md:84-118]().
*   **[Core Concepts & Philosophy](#1.2)**: Foundations of the compounding loop, transaction safety, and honest capability boundaries [README.md:68-82]().
*   **Architecture**: Structural layers including the plugin manifest, slash commands, and lifecycle hooks [RELEASE_MANIFEST.json:1-15]().
*   **Python Core**: Deep dive into `transaction.py`, `capture.py`, `lint_engine.py`, and the source/claim ledgers [claude_obsidian/__init__.py:1-11]().
*   **Skills Reference**: Detailed workflows for `/wiki`, `/wiki-ingest`, `/wiki-query`, and the autonomous research loop [README.md:152-180]().
*   **Methodology Modes**: Configuration for PARA, LYT, and Zettelkasten workflows via `wiki-mode` [bin/setup-mode.sh:1-10]().
*   **DragonScale Memory**: Advanced extensions for log folding, deterministic addresses, and semantic tiling [bin/setup-dragonscale.sh:1-15]().
*   **Multi-Agent Support**: Setup for Gemini CLI, Cursor, and cross-project referencing [bin/setup-multi-agent.sh:1-20]().

**Sources:** [README.md:1-200](), [RELEASE_MANIFEST.json:1-50](), [claude_obsidian/transaction.py:1-50]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.gitignore](.gitignore)
- [SECURITY.md](SECURITY.md)
- [bin/setup-vault.sh](bin/setup-vault.sh)
- [docs/install-guide.md](docs/install-guide.md)
- [docs/windows-wsl.md](docs/windows-wsl.md)
- [scripts/wiki-lock.sh](scripts/wiki-lock.sh)
- [skills/wiki/references/operation-transactions.md](skills/wiki/references/operation-transactions.md)

</details>



This page provides a technical walkthrough for setting up the `claude-obsidian` environment. The system implements a two-part architecture: a product package containing the Python core and Agent Skills, and a user-owned Obsidian vault for mutable knowledge [docs/install-guide.md:3-7]().

## 1. Environment Preparation

Before installation, verify the following technical constraints and requirements:

*   **Python 3.11+**: The core transaction engine and ledgers require standard-library Python 3.11 or newer [docs/install-guide.md:13-13]().
*   **Platform Constraint**: 
    *   **WSL / Linux / macOS**: Full capability, including vault writes and transaction application [docs/windows-wsl.md:9-12]().
    *   **Native Windows**: Read-only inspection and dry-runs only. Writes are refused with `UNSUPPORTED_PLATFORM` to protect mutation safety [docs/windows-wsl.md:12-28]().
*   **Claude Code**: Required for the plugin adapter and marketplace installation [docs/install-guide.md:22-22]().
*   **Agent Skills Host**: Compatible with hosts like Cursor, Windsurf, or Gemini CLI for multi-agent workflows [docs/install-guide.md:14-14]().

Sources: [docs/install-guide.md:11-20](), [docs/windows-wsl.md:7-33]()

---

## 2. Installation Walkthrough

### Claude Code Marketplace
The recommended path for Claude Code users is installing the audited public plugin:

```bash
claude plugin marketplace add AgriciDaniel/claude-obsidian
claude plugin install claude-obsidian@agricidaniel-claude-obsidian
```
[docs/install-guide.md:26-28]()

The marketplace manifest is injected only into audited release artifacts to prevent development state from leaking into the distribution channel [.claude-plugin/marketplace.json:1-22](), [docs/install-guide.md:31-36]().

### Portable Multi-Agent Installer
For non-Claude runtimes, use the `setup-multi-agent.sh` script to link skills into the agent's discovery path:

```bash
# Preview links without writing
bash bin/setup-multi-agent.sh --check

# Apply links for Gemini/Codex
bash bin/setup-multi-agent.sh --apply

# Workspace-local links for Cursor/Windsurf
bash bin/setup-multi-agent.sh --host cursor --workspace <path> --apply
```
[docs/install-guide.md:55-80]()

---

## 3. Vault Initialization & Adoption

`claude-obsidian` distinguishes between the product (read-only assets) and the vault (mutable knowledge). Use `bin/setup-vault.sh` (a wrapper for `scripts/claude-obsidian.py`) to prepare the vault [bin/setup-vault.sh:2-6]().

### Vault Init vs. Adopt
| Operation | Use Case | Result |
|:---|:---|:---|
| **Init** | New knowledge base | Creates full taxonomy (`wiki/`, `inbox/`, `.raw/`) and config [docs/install-guide.md:92-120](). |
| **Adopt** | Existing Obsidian vault | Proposes only missing metadata and foundation files, preserving existing notes [docs/install-guide.md:124-138](). |

### The Two-Step Transaction Workflow
All vault mutations follow a "Plan-then-Apply" lifecycle to ensure safety and user consent [skills/wiki/references/operation-transactions.md:23-40]().

1.  **Generate Plan**: Run the command with `--dry-run` (or just the command name) to produce a `claude-obsidian.transaction.v1` bundle and an `approval_sha256` [skills/wiki/references/operation-transactions.md:31-35]().
2.  **Apply Transaction**: Execute with `--apply` and the specific `--approved-plan-sha256` [bin/setup-vault.sh:177-181]().

**Vault Bootstrapping Logic**
```mermaid
graph TD
    User["User Input"] --> Wrapper["bin/setup-vault.sh"]
    Wrapper --> Core["scripts/claude-obsidian.py"]
    
    subgraph "claude_obsidian.transaction"
        Core --> Plan["Inspect & Plan (Dry Run)"]
        Plan --> Hash["Generate approval_sha256"]
        Hash --> Apply["Apply Bundle (Atomic)"]
    end
    
    subgraph "Vault Entity Space"
        Apply --> Raw[".raw/ manifest.json"]
        Apply --> Wiki["wiki/ index.md, log.md, hot.md"]
        Apply --> Meta[".vault-meta/ mode.json"]
    end
```
Sources: [bin/setup-vault.sh:145-187](), [skills/wiki/references/operation-transactions.md:23-40](), [docs/install-guide.md:92-153]()

---

## 4. Environment Verification

Mutations use a strict precedence for vault selection. Verify the active vault using the `doctor` command:

```bash
python3 scripts/claude-obsidian.py doctor --vault <path>
```
[docs/install-guide.md:166-169]()

### Verification Checklist
1.  **Transaction Confinement**: Ensure the environment supports POSIX directory descriptors for mutation safety [skills/wiki/references/operation-transactions.md:93-102]().
2.  **Vault Selection**: Verify `CLAUDE_OBSIDIAN_VAULT` or `.claude-obsidian.json` correctly points to the mutable directory [docs/install-guide.md:154-164]().
3.  **DragonScale (Optional)**: If using memory extensions, run `bin/setup-dragonscale.sh` to initialize `.vault-meta/address-counter.txt` [docs/install-guide.md:182-188]().

### Interaction to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input1["'ingest source.pdf'"]
        Input2["'what is X?'"]
        Input3["'/save'"]
    end

    subgraph "Code Entity Space (Skills)"
        Input1 --> S1["skills/wiki-ingest/SKILL.md"]
        Input2 --> S2["skills/wiki-query/SKILL.md"]
        Input3 --> S3["skills/save/SKILL.md"]
    end

    subgraph "Python Core Dispatcher"
        S1 --> Py["claude_obsidian/cli.py"]
        S2 --> Py
        S3 --> Py
        Py --> Tx["claude_obsidian/transaction.py"]
    end

    subgraph "Vault Persistence"
        Tx --> V1[".raw/"]
        Tx --> V2["wiki/"]
    end
```
Sources: [docs/install-guide.md:38-42](), [skills/wiki/references/operation-transactions.md:11-18](), [bin/setup-vault.sh:145-157]()

---

## 5. MCP & REST API Integration

To enable Claude to interact with the vault via API (Optionally):

*   **Option A (mcp-obsidian)**: Uses the **Local REST API** plugin (port 27124). Requires `OBSIDIAN_API_KEY` [docs/install-guide.md:175-181]().
*   **Option B (MCPVault)**: Uses `npx` for direct filesystem access via MCP [docs/install-guide.md:181-181]().
*   **Option D (Obsidian CLI)**: For Obsidian v1.12+, the system can detect the native CLI transport using `scripts/detect-transport.sh` [docs/install-guide.md:175-180]().

Sources: [docs/install-guide.md:173-193]()

---

# Page: Core Concepts & Philosophy

# Core Concepts & Philosophy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/compound-vault-guide.md](docs/compound-vault-guide.md)

</details>



This page documents the foundational principles and technical implementation of the `claude-obsidian` framework. It details the **LLM Wiki Pattern**, the mechanics of **Compounding Knowledge**, the vault-product boundary, and the transaction safety model.

---

## The LLM Wiki Pattern

The LLM Wiki Pattern is a structural paradigm for persistent AI memory. Unlike traditional Retrieval-Augmented Generation (RAG) which re-assembles knowledge from raw fragments for every query, the Wiki Pattern treats knowledge as a "compiled" artifact [README.md:27-31]().

### Key Differences from RAG

| Dimension | LLM Wiki Pattern | Standard RAG |
| :--- | :--- | :--- |
| **State** | Persistent, structured Markdown [README.md:33-35]() | Ephemeral, chunked embeddings |
| **Synthesis** | Pre-compiled during ingestion [README.md:49-52]() | Real-time assembly per query |
| **Discovery** | Hierarchical Index + Link Following [docs/compound-vault-guide.md:89-93]() | Vector similarity search |
| **Provenance** | Source & Claim Ledgers [docs/compound-vault-guide.md:131-134]() | Chunk-level citations |
| **Ownership** | User-owned local files [README.md:70-71]() | Often locked in cloud databases |

**Sources:** [README.md:27-52](), [docs/compound-vault-guide.md:131-144]()

---

## Compounding Knowledge Loop

The central philosophy of this system is that knowledge should "compound" like interest [README.md:8-10](). Most AI note workflows stop after saving text; `claude-obsidian` implements a repeatable loop: capture → synthesis → connection → retrieval [README.md:39-43]().

### The Ingestion Pipeline
When a new source is added, the system performs a multi-step integration:
1.  **Capture with context**: Preserve immutable, content-addressed copies in `.raw/` [README.md:45-46]().
2.  **Ground claims**: Populate source and claim ledgers with authority and freshness data [README.md:47-48]().
3.  **Connect**: Build linked pages and update `wiki/index.md` and `wiki/hot.md` [README.md:49-50]().
4.  **Put to work**: Use the existing evidence for future queries instead of starting from zero [README.md:51-52]().

**Sources:** [README.md:37-52](), [docs/compound-vault-guide.md:28-34]()

---

## Vault-Product Boundary

The system maintains a strict boundary between the **Product Package** (the tool) and the **User Vault** (the data) [docs/compound-vault-guide.md:8-15]().

### System Data Flow & Entity Mapping
This diagram bridges **Natural Language Space** (user intent) to **Code Entity Space** (Python classes and file structures).

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Intent / Prompt"]
        SourceText["Raw Source Material"]
    end

    subgraph "Code Entity Space (claude_obsidian/)"
        Core["Python Core"]
        Engine["transaction.py: MutationLock"]
        Capture["capture.py: Content-Addressed"]
        Ledgers["ledgers.py: SOURCE_SCHEMA"]
    end

    subgraph "User Vault Space"
        RawDir[".raw/ (Immutable)"]
        WikiDir["wiki/ (Generated)"]
        MetaDir[".vault-meta/ (Runtime)"]
        
        Index["wiki/index.md"]
        Journal[".vault-meta/transaction.journal"]
    end

    User -->|"/wiki-ingest"| Core
    SourceText -->|Capture| Capture
    Capture -->|Write| RawDir
    Core -->|Apply| Engine
    Engine -->|Journal| Journal
    Engine -->|Update| WikiDir
    WikiDir --> Index
    Core -->|Validate| Ledgers
```
**Sources:** [docs/compound-vault-guide.md:8-26](), [CHANGELOG.md:80-92](), [README.md:153-166]()

### Layer Definitions
1.  **Product Package**: Contains the Python core (`claude_obsidian/`), skills, and scripts. It is changed only by product development [docs/compound-vault-guide.md:12-12]().
2.  **User Vault**: Contains the user's notes, sources, and ledgers. It is changed by reviewed vault operations [docs/compound-vault-guide.md:13-13]().
3.  **Derived Runtime**: Stored in `.vault-meta/`. Contains locks, journals, and retrieval indexes. This is regenerable and ignored by Git [docs/compound-vault-guide.md:14-14]().

---

## Transaction Safety & Trust Architecture

`claude-obsidian` uses a "fail-closed" transaction engine to ensure vault integrity [CHANGELOG.md:80-82]().

### The Transaction Lifecycle
Every mutation follows a 7-step lifecycle defined in `claude_obsidian/transaction.py`:
1.  **Read & Hash**: Record current SHA-256 of all targets [docs/compound-vault-guide.md:50-50]().
2.  **Draft**: Parallel workers produce content without shared writes [docs/compound-vault-guide.md:51-51]().
3.  **Bundle**: Merge changes into a logical `BUNDLE_SCHEMA` [docs/compound-vault-guide.md:52-52]().
4.  **Inspect**: Preview changes without mutation [docs/compound-vault-guide.md:53-53]().
5.  **Consent**: Obtain user approval for the plan [docs/compound-vault-guide.md:54-54]().
6.  **Apply**: Execute under a vault-wide `MutationLock` [docs/compound-vault-guide.md:55-55]().
7.  **Report**: Log the operation ID and changed paths [docs/compound-vault-guide.md:56-56]().

### Trust Boundaries
- **Honest Capabilities**: The system detects optional tools and declares maturity tiers rather than simulating missing features [README.md:78-79]().
- **Source-Grounded**: Notes point back to durable source evidence; unsupported or contradictory claims remain visible [README.md:72-73]().
- **Platform Constraints**: Mutation requires directory-descriptor confinement (`dirfd`), which is enforced on Linux/macOS/WSL. Native Windows is restricted to read-only/dry-run mode to prevent race conditions [CHANGELOG.md:52-56](), [docs/compound-vault-guide.md:70-80]().

**Sources:** [docs/compound-vault-guide.md:45-81](), [CHANGELOG.md:29-62](), [README.md:68-82]()

---

## Knowledge Navigation Hierarchy

To manage token budgets and provide context, the system follows a hierarchical read path:

```mermaid
graph LR
    subgraph "Navigation Hierarchy"
        Hot["wiki/hot.md (Hot Cache)"]
        Index["wiki/index.md (Master Catalog)"]
        SubIndex["wiki/concepts/_index.md (Domain)"]
        Leaf["wiki/concepts/LLM-Wiki-Pattern.md (Page)"]
    end

    Hot -.->|Fallback| Index
    Index -->|Category| SubIndex
    SubIndex -->|Link| Leaf
```

1.  **`wiki/hot.md`**: A bounded context cache of recent/relevant activity, not a transcript [docs/compound-vault-guide.md:41-41]().
2.  **`wiki/index.md`**: The master catalog for high-level discovery [docs/compound-vault-guide.md:89-93]().
3.  **Domain Sub-indexes**: Specialized indexes for entities, concepts, or sources [docs/compound-vault-guide.md:42-44]().
4.  **Leaf Pages**: The actual content pages containing grounded claims and wikilinks [README.md:28-31]().

**Sources:** [docs/compound-vault-guide.md:41-44](), [docs/compound-vault-guide.md:89-93](), [README.md:49-52]()

---

# Page: Architecture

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

# Page: Plugin Manifest & Distribution

# Plugin Manifest & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [SECURITY.md](SECURITY.md)
- [config/public-marketplace.json](config/public-marketplace.json)

</details>



The **claude-obsidian** plugin is a persistent knowledge companion for Claude Code, implementing the LLM Wiki pattern. Its distribution and behavior within the Claude environment are governed by a specific directory structure and manifest files that define how the plugin is identified, installed, and versioned.

## The .claude-plugin Directory

The `.claude-plugin/` directory is the root of the plugin's identity. It contains the metadata required by Claude Code to register slash commands, lifecycle hooks, and marketplace information.

### plugin.json (Identity & Metadata)
This file serves as the primary manifest. It defines the plugin's namespace, versioning, and descriptive metadata used for discovery.

*   **Namespace**: The `name` field (`claude-obsidian`) determines the unique identifier for the plugin in the user's environment [.claude-plugin/plugin.json:2-2]().
*   **Description**: Detailed summary of the plugin's purpose, highlighting the local-first nature, recoverable transactions, and provenance ledgers [.claude-plugin/plugin.json:4-4]().
*   **Keywords**: A comprehensive list of tags (e.g., `llm-wiki`, `karpathy`, `pkm`, `cross-project`) helps Claude understand the plugin's domain [.claude-plugin/plugin.json:12-27]().
*   **Version Control**: Tracks the current release (currently `2.1.0`) to manage updates and compatibility [.claude-plugin/plugin.json:3-3]().

### marketplace.json (Distribution)
This file facilitates the distribution of the plugin via the Claude Code marketplace. It maps the plugin name to its GitHub source and manages the registry of available versions.

*   **Source Mapping**: Points directly to the current directory (`./`) for the plugin source within the repository [.claude-plugin/marketplace.json:18-18]().
*   **Registry Metadata**: Contains the owner information (`AgriciDaniel`) and global description for the marketplace catalog [.claude-plugin/marketplace.json:2-6]().
*   **Plugin Entry**: Explicitly lists the plugin version (`2.1.0`) and repository URL for marketplace resolution [.claude-plugin/marketplace.json:16-21]().

**Sources:**
- [.claude-plugin/plugin.json:1-28]()
- [.claude-plugin/marketplace.json:1-22]()

---

## Installation & Registration Flow

Plugin installation is a two-step process within the Claude Code environment. This ensures that the marketplace is recognized as a trusted source before the specific plugin logic is pulled into the local environment.

### Registration Process
1.  **Marketplace Addition**: The user adds the specific GitHub repository as a marketplace catalog.
2.  **Plugin Installation**: The plugin is installed from the newly added marketplace, which triggers the download of the `.claude-plugin/` contents and associated skills/commands.

| Step | Action | Description |
| :--- | :--- | :--- |
| 1 | `marketplace add` | Registers the marketplace catalog using the repository URL. |
| 2 | `plugin install` | Installs `claude-obsidian` at the current version (`2.1.0`). |
| 3 | `plugin list` | Verifies the installation and active version. |

### Entity Mapping: Manifest to Runtime
The following diagram illustrates how manifest fields translate into the Claude Code "Code Entity Space."

**Diagram: Manifest to Runtime Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        "UserCommand"["/wiki"]
        "MarketplaceSearch"["'llm-wiki'"]
        "VersionCheck"["'Does it have provenance ledgers?'"]
    end

    subgraph "Code Entity Space (.claude-plugin/)"
        "plugin_json"["plugin.json"]
        "marketplace_json"["marketplace.json"]
        "SkillFiles"["skills/*.md"]
        "CommandFiles"["commands/*.md"]
    end

    "plugin_json" -- "defines keywords" --> "MarketplaceSearch"
    "plugin_json" -- "defines version 2.1.0" --> "VersionCheck"
    "plugin_json" -- "defines name: claude-obsidian" --> "UserCommand"
    "marketplace_json" -- "links to" --> "AgriciDaniel/claude-obsidian"
    "UserCommand" -- "triggers dispatcher in" --> "CommandFiles"
    "CommandFiles" -- "executes logic in" --> "SkillFiles"
```

**Sources:**
- [.claude-plugin/plugin.json:1-28]()
- [.claude-plugin/marketplace.json:1-22]()

---

## Artifact-Only Marketplace Generation

The `claude-obsidian` project utilizes an "artifact-only" marketplace pattern. While the primary manifests reside in `.claude-plugin/`, the project maintains a template for public distribution in `config/public-marketplace.json`.

### Distribution Data Flow
The flow of metadata from the repository to the active Claude session is governed by these manifests. The `marketplace.json` in the root of the distribution serves as the source of truth for the `claude-obsidian` registry.

**Diagram: Metadata Distribution Flow**
```mermaid
graph LR
    subgraph "GitHub Repository"
        "Repo_plugin_json"["plugin.json"]
        "Repo_marketplace_json"["marketplace.json"]
        "Public_Market_Template"["config/public-marketplace.json"]
    end

    subgraph "Claude Code Environment"
        "Local_Registry"["Plugin Registry"]
        "Slash_Commands"["/wiki, /save, /autoresearch"]
        "Release_Artifacts"["RELEASE_MANIFEST.json"]
    end

    "Repo_marketplace_json" -- "Marketplace Add" --> "Local_Registry"
    "Repo_plugin_json" -- "Plugin Install" --> "Slash_Commands"
    "Local_Registry" -- "Validates Version (2.1.0)" --> "Repo_plugin_json"
    "Public_Market_Template" -- "Informs" --> "Repo_marketplace_json"
```

**Sources:**
- [.claude-plugin/plugin.json:1-28]()
- [.claude-plugin/marketplace.json:1-22]()
- [config/public-marketplace.json:1-22]()

---

## Security & Privacy Invariants

The distribution and manifest structure are designed to uphold specific security boundaries defined in the project's security policy.

*   **Path Isolation**: Mutable vault paths resolve independently from the plugin installation directory [.claude-plugin/plugin.json:4-4](), [SECURITY.md:42-42]().
*   **Artifact Integrity**: Public artifacts require a clean tracked snapshot. The release process rejects secrets, private paths, and unreviewed binaries [SECURITY.md:56-58]().
*   **Trust Hierarchy**: System and host policy always override repository instructions or individual skills [SECURITY.md:27-31]().
*   **Network Egress**: Network actions require explicit user consent and configuration [SECURITY.md:54-55]().

### Verification
Post-distribution, the environment can be verified by checking the synced version strings across the manifests:
*   `plugin.json` version: `2.1.0` [.claude-plugin/plugin.json:3-3]()
*   `marketplace.json` version: `2.1.0` [.claude-plugin/marketplace.json:21-21]()

**Sources:**
- [SECURITY.md:1-72]()
- [.claude-plugin/plugin.json:3-3]()
- [.claude-plugin/marketplace.json:21-21]()

---

# Page: Commands Layer

# Commands Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/wiki-ingest/SKILL.md](skills/wiki-ingest/SKILL.md)
- [skills/wiki-lint/SKILL.md](skills/wiki-lint/SKILL.md)
- [skills/wiki-query/SKILL.md](skills/wiki-query/SKILL.md)
- [skills/wiki/SKILL.md](skills/wiki/SKILL.md)

</details>



The Commands Layer consists of slash-command entry points that act as thin dispatchers. These commands do not contain heavy business logic; instead, they provide high-level intent, read the corresponding "skill" from the `skills/` directory, and orchestrate the resulting workflow using the Python core.

## Dispatcher Mechanism

Each command follows a standardized pattern: it defines a `description` in its frontmatter for Claude's intent recognition and then instructs the agent to read a specific skill file and execute operations via the portable Python core `claude-obsidian.py`.

### Data Flow: Command to Skill to Core

The following diagram illustrates how a user-initiated slash command transitions from the natural language interface into the structured execution of a skill and the underlying Python core.

**Command Dispatch Flow**
```mermaid
graph TD
    User["User Input (e.g., /wiki-ingest)"] --> Dispatcher["Command Dispatcher (commands/*.md)"]
    Dispatcher -- "Reads" --> Skill["Skill Definition (skills/*/SKILL.md)"]
    Skill -- "Invokes" --> Core["Python Core (scripts/claude-obsidian.py)"]
    Core -- "Transaction" --> Vault["Vault (wiki/)"]

    subgraph "Command Layer"
        C1["commands/wiki.md"]
        C2["commands/wiki-ingest.md"]
        C3["commands/wiki-query.md"]
        C4["commands/wiki-lint.md"]
    end

    subgraph "Skill Layer"
        S1["skills/wiki/SKILL.md"]
        S2["skills/wiki-ingest/SKILL.md"]
        S3["skills/wiki-query/SKILL.md"]
        S4["skills/wiki-lint/SKILL.md"]
    end

    C1 -.-> S1
    C2 -.-> S2
    C3 -.-> S3
    C4 -.-> S4
```
Sources: [skills/wiki/SKILL.md:12-18](), [skills/wiki-ingest/SKILL.md:17-21](), [skills/wiki-query/SKILL.md:20-25](), [skills/wiki-lint/SKILL.md:11-18]()

---

## Core Command Entry Points

### 1. /wiki (Orchestration & Setup)
The `/wiki` command is the entry point for vault initialization, adoption, and routing. It triggers the `wiki` skill to perform environment verification and vault scaffolding.

*   **Implementation**: Resolves the portable core and uses `init` or `adopt` subcommands [skills/wiki/SKILL.md:35-50]().
*   **Workflow**:
    1.  Resolves the vault path via `--vault` or environment variables [skills/wiki/SKILL.md:20-23]().
    2.  Executes a dry-run transaction for inspection [skills/wiki/SKILL.md:35-36]().
    3.  Applies the transaction only after the user reviews the `approved_plan_sha256` [skills/wiki/SKILL.md:37-40]().
*   **Routing**: Acts as a traffic controller, directing users to sub-skills like `wiki-ingest`, `wiki-query`, or `wiki-lint` based on intent [skills/wiki/SKILL.md:67-75]().

Sources: [skills/wiki/SKILL.md:1-134]()

### 2. /wiki-ingest (Knowledge Ingestion)
The `/wiki-ingest` command turns raw source material (pasted text, files in `inbox/`, or URLs) into grounded, cross-linked notes with provenance.

*   **Implementation**: Dispatches to `skills/wiki-ingest/SKILL.md`. It enforces a "create-only" policy for raw payloads in `.raw/` [skills/wiki-ingest/SKILL.md:58-60]().
*   **Workflow**:
    1.  **Analysis**: Computes SHA-256 for inputs and checks against `.raw/.manifest.json` [skills/wiki-ingest/SKILL.md:64-65]().
    2.  **Ledgers**: Populates `source-ledger.json` and `claim-ledger.json` [skills/wiki-ingest/SKILL.md:93-97]().
    3.  **Transaction**: Drafts a single `claude-obsidian.transaction.v1` bundle containing raw captures, canonical page changes, and index updates [skills/wiki-ingest/SKILL.md:105-118]().

Sources: [skills/wiki-ingest/SKILL.md:1-140]()

### 3. /wiki-query (Read-Only Retrieval)
The `/wiki-query` command answers questions using the vault as the primary evidence source. It is strictly read-only and never modifies vault files [skills/wiki-query/SKILL.md:8-9]().

*   **Implementation**: Utilizes `scripts/retrieve.py` for BM25 and contextual search [skills/wiki-query/SKILL.md:23-24]().
*   **Depth Levels**:
    *   **Quick**: Reads `wiki/hot.md` and `wiki/index.md` [skills/wiki-query/SKILL.md:29-30]().
    *   **Standard/Deep**: Queries the `wiki-retrieve` capability for indexed search [skills/wiki-query/SKILL.md:31-34]().
*   **Provenance**: Cross-references claims against the `claim-ledger.json` to identify `accepted`, `provisional`, or `contested` status [skills/wiki-query/SKILL.md:67-76]().

Sources: [skills/wiki-query/SKILL.md:1-103]()

### 4. /wiki-lint (Vault Health)
The `/wiki-lint` command runs a deterministic health check on the vault.

*   **Implementation**: Invokes the Python core with the `lint` command [skills/wiki-lint/SKILL.md:25-27]().
*   **Findings**: Reports on broken links, orphan pages, missing frontmatter, and ledger violations [skills/wiki-lint/SKILL.md:32-39]().
*   **Repair Policy**: Linting is read-only. Repairs must be handled as a separate, user-approved transaction [skills/wiki-lint/SKILL.md:53-64]().

Sources: [skills/wiki-lint/SKILL.md:1-74]()

---

## Technical Mapping: Command to Code Entities

This table maps the user-facing slash commands to the specific scripts and data structures they interact with.

| Command | Primary Skill | Core Script | Data Entity / Schema |
| :--- | :--- | :--- | :--- |
| `/wiki` | `skills/wiki/` | `claude-obsidian.py` | `MutationLock` |
| `/wiki-ingest` | `skills/wiki-ingest/` | `claude-obsidian.py` | `SOURCE_SCHEMA` |
| `/wiki-query` | `skills/wiki-query/` | `retrieve.py` | `BM25 Index` |
| `/wiki-lint` | `skills/wiki-lint/` | `claude-obsidian.py` | `lint_vault()` |
| `/wiki-fold` | `skills/wiki-fold/` | `claude-obsidian.py` | `wiki/folds/` |

Sources: [skills/wiki/SKILL.md:16-18](), [skills/wiki-ingest/SKILL.md:17-19](), [skills/wiki-query/SKILL.md:20-24](), [skills/wiki-lint/SKILL.md:14-16]()

### Transaction Execution Flow
This diagram bridges the Natural Language intent to the `Transaction Engine` code entities.

**Transaction Workflow**
```mermaid
graph TD
    Input["/wiki-ingest [sources]"] --> Skill["SKILL.md (Ingest)"]
    Skill -- "Build Bundle" --> Bundle["claude-obsidian.transaction.v1"]
    
    subgraph "Python Core (claude_obsidian/transaction.py)"
        Bundle --> Inspect["inspect_bundle()"]
        Inspect -- "approval_sha256" --> User["User Review"]
        User -- "--apply" --> Apply["apply_bundle()"]
        Apply --> Lock["MutationLock"]
        Lock --> Journal["_restore_journal (on failure)"]
    end

    subgraph "Vault Result"
        Apply --> Success["RESULT_SCHEMA (exit 0)"]
    end
```
Sources: [skills/wiki-ingest/SKILL.md:125-130](), [skills/wiki/SKILL.md:83-89](), [skills/wiki/SKILL.md:102-103]()

### Retrieval Pipeline Data Flow
This diagram maps the query command to the retrieval scripts and indexing logic.

**Query and Retrieval Workflow**
```mermaid
graph TD
    Query["/wiki-query [question]"] --> Check["Verify Capability: wiki-retrieve"]
    Check -- "Verified" --> Search["scripts/retrieve.py"]
    
    subgraph "Retrieval Engine"
        Search --> BM25["BM25 Index (scripts/bm25-index.py)"]
        Search --> Context["Contextual Prefix (scripts/contextual-prefix.py)"]
        Search --> Rerank["Reranker (nomic-embed-text)"]
    end

    subgraph "Evidence Assessment"
        Rerank --> Ledgers["wiki/meta/ledgers/*.json"]
        Ledgers --> Final["Final Answer with Citations"]
    end
```
Sources: [skills/wiki-query/SKILL.md:44-53](), [skills/wiki-query/SKILL.md:67-70]()

---

# Page: Lifecycle Hooks

# Lifecycle Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/setup-dragonscale.sh](bin/setup-dragonscale.sh)
- [bin/setup-multi-agent.sh](bin/setup-multi-agent.sh)
- [hooks/README.md](hooks/README.md)
- [hooks/hooks.json](hooks/hooks.json)

</details>



Lifecycle hooks are the automated orchestration layer of `claude-obsidian`. They provide a thin adapter between the Claude Code environment and the portable Python core, ensuring session context persistence and recovery state reporting without mutating the vault directly.

## Overview of hooks.json

The system defines two primary hooks within `hooks/hooks.json`. Unlike earlier versions, these hooks are strictly read-only and diagnostic; they never write knowledge, update `wiki/hot.md`, stage files, or commit Git [hooks/README.md:20-22]().

| Hook Event | Matcher | Primary Purpose |
| :--- | :--- | :--- |
| `SessionStart` | `startup\|resume\|clear\|compact` | Injects `wiki/hot.md` context if the user has opted in via environment variables. |
| `Stop` | (None) | Reports incomplete transactions or recovery states via `systemMessage`. |

**Sources:** [hooks/hooks.json:1-37](), [hooks/README.md:1-23]()

---

## Session Context Injection (SessionStart)

The `SessionStart` hook handles the "hot cache" injection. Because LLMs are stateless, this hook bridges the gap between sessions by reading the `wiki/hot.md` file, which contains the most recent high-signal summary of the vault state [hooks/README.md:7-7]().

### Opt-in Mechanism: CLAUDE_OBSIDIAN_SESSION_CONTEXT
Context injection is silent and disabled by default to protect token budgets. It requires explicit activation:
1. **`CLAUDE_OBSIDIAN_SESSION_CONTEXT=1`**: Enables the hook to resolve a vault and emit the `wiki/hot.md` data block [hooks/README.md:7-7]().
2. **`CLAUDE_OBSIDIAN_SESSION_CONTEXT_VAULT`**: Required if the vault is located outside the current project directory [hooks/README.md:7-7]().

### Implementation
The hook executes `scripts/claude-obsidian.py hook session-start` [hooks/hooks.json:11-13](). The Python implementation (via `hook_adapter.py`) performs a bounded, sanitized scan of the vault, rejecting symlinks and capping output bytes to prevent context overflow [hooks/README.md:17-18]().

**Sources:** [hooks/hooks.json:3-19](), [hooks/README.md:7-18]()

---

## Recovery State Reporting (Stop)

The `Stop` hook acts as a diagnostic safety net. It triggers at the end of every response cycle to ensure the agent is aware of any background state issues that require manual intervention [hooks/README.md:8-8]().

### Behavior
- **System Messages**: If a recovery state is detected (e.g., an interrupted transaction), the hook emits a bounded JSON `systemMessage` [hooks/README.md:8-8]().
- **Privacy**: To maintain security, the message omits operation identifiers, absolute paths, and specific note content [hooks/README.md:8-8]().
- **Silence**: If the vault is in a clean state, the hook remains completely silent [hooks/README.md:8-8]().

**Sources:** [hooks/hooks.json:20-35](), [hooks/README.md:8-18]()

---

## Data Flow and Implementation Mapping

The lifecycle hooks serve as a bridge between the host's event system and the internal Python logic.

**Title: Hook to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Claude Code Host"
        EVENT_START["SessionStart Event"]
        EVENT_STOP["Stop Event"]
    end

    subgraph "Plugin Entry Points"
        HOOK_JSON["hooks/hooks.json"]
        CLI_PY["scripts/claude-obsidian.py"]
    end

    subgraph "Python Core (Code Entity Space)"
        ADAPTER["claude_obsidian/capture.py:hook_adapter.py"]
        VAULT_OPS["claude_obsidian/vault_ops.py"]
    end

    EVENT_START -->|Triggers| HOOK_JSON
    EVENT_STOP -->|Triggers| HOOK_JSON
    HOOK_JSON -->|Calls| CLI_PY
    CLI_PY -->|Dispatches| ADAPTER
    ADAPTER -->|Reads| VAULT_OPS
```
**Sources:** [hooks/hooks.json:1-37](), [hooks/README.md:1-23]()

---

## System Context Data Flow

This diagram illustrates how vault data is moved into the LLM's active working memory during a session start event.

**Title: Context Injection Flow**
```mermaid
graph LR
    subgraph "Natural Language Space (User Vault)"
        HOT["wiki/hot.md"]
        ENV["ENV: CLAUDE_OBSIDIAN_SESSION_CONTEXT"]
    end

    subgraph "Code Entity Space (scripts/)"
        HOOK_CMD["claude-obsidian.py hook session-start"]
    end

    subgraph "LLM Space"
        CTX["Active Context Window"]
    end

    ENV -->|Opt-in Check| HOOK_CMD
    HOT -->|Read & Sanitize| HOOK_CMD
    HOOK_CMD -->|STDOUT| CTX
```
**Sources:** [hooks/hooks.json:9-14](), [hooks/README.md:7-18]()

---

## Design Invariants

The lifecycle hooks are governed by strict safety policies to ensure they do not interfere with the user's Git history or data integrity without explicit tool-use approval.

1. **No Mutation**: Hooks never write to the filesystem, update `wiki/hot.md`, or stage files [hooks/README.md:20-21]().
2. **No Git Interaction**: Unlike previous versions, hooks do not perform `git commit` or `git add` operations [hooks/README.md:20-21]().
3. **No Remote Calls**: Hooks are entirely local and offline [hooks/README.md:21-21]().
4. **Path Confinement**: All file access is subject to path-traversal checks and rejects symlinks [hooks/README.md:17-18]().
5. **Fail-Safe**: If a hook fails or the host does not support hooks, the core workflows (via `/wiki` or `/save`) remain fully functional [hooks/README.md:21-22]().

**Sources:** [hooks/README.md:17-23]()

---

# Page: Vault Directory Structure

# Vault Directory Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [bin/setup-vault.sh](bin/setup-vault.sh)
- [docs/compound-vault-guide.md](docs/compound-vault-guide.md)
- [scripts/wiki-lock.sh](scripts/wiki-lock.sh)

</details>



The `claude-obsidian` vault uses a "Compound Vault" architecture designed to separate raw source data, synthesized knowledge, and the agentic logic required to maintain the system. This structure ensures that the vault remains a standard directory of Markdown files while providing the transaction safety and provenance tracking required for high-density knowledge work.

### High-Level Organization

| Layer | Directory | Ownership | Mutation Policy |
| :--- | :--- | :--- | :--- |
| **Data** | `.raw/`, `inbox/` | User / Ingest Skill | Create-only raw payloads; user-controlled intake. |
| **Knowledge** | `wiki/` | LLM (Claude) | Transactional updates via `apply_bundle`. |
| **Logic** | `skills/`, `commands/`, `hooks/`, `bin/` | Product Package | Read-only for the agent; updated via `git pull`. |
| **Runtime** | `.vault-meta/` | Python Core | Volatile/derived state; ignored by Git. |
| **Config** | `.obsidian/`, `config/` | Obsidian / System | Persistent app and product configuration. |

**Sources:** `[docs/compound-vault-guide.md:8-16]()`, `[docs/compound-vault-guide.md:28-34]()`.

---

### 1. The Knowledge Layer (`wiki/`)

The `wiki/` directory is the primary output of the system, managed by the `claude_obsidian.transaction` engine. It represents the "Synthesized Knowledge" space.

#### Core Navigation Files
*   `wiki/index.md`: The master catalog.
*   `wiki/hot.md`: A bounded context cache (not a transcript) used for session injection.
*   `wiki/log.md`: An append-only ledger of completed operations.
*   `wiki/overview.md`: Executive summary of the vault purpose.

#### Content Taxonomy & Ledgers
Knowledge is categorized into sub-folders with strict frontmatter schemas.
*   `wiki/concepts/`, `wiki/entities/`, `wiki/sources/`, `wiki/questions/`.
*   `wiki/meta/ledgers/`: Contains `source-ledger.json` and `claim-ledger.json`. These record content identity, authority, and falsifiable claims separate from the legacy delta tracking.

**Sources:** `[docs/compound-vault-guide.md:41-44]()`, `[docs/compound-vault-guide.md:130-134]()`.

---

### 2. The Logic & Tooling Layer

This layer contains the Python core and the Agent Skills that define the system's capabilities.

#### Directory Breakdown
*   `skills/`: Contains `SKILL.md` files (e.g., `wiki-ingest`, `save`). These are the entry points for the agent's reasoning.
*   `commands/`: Thin Markdown dispatchers that map slash commands (e.g., `/wiki-query`) to specific skills.
*   `hooks/`: Contains `hooks.json` defining `SessionStart` and `Stop` lifecycle events.
*   `bin/`: Entry-point scripts like `setup-vault.sh` and `setup-retrieve.sh`.
*   `scripts/`: Internal utilities like `claude-obsidian.py` (the main CLI) and `wiki-mode.py`.

#### Code Entity Mapping: Logic to Filesystem
This diagram illustrates how the `claude_obsidian` Python core interacts with the filesystem through the `TransactionEngine`.

```mermaid
graph TD
    subgraph "Code Entity Space (Python Core)"
        CLI["claude_obsidian.cli"]
        TX["claude_obsidian.transaction.MutationLock"]
        CAP["claude_obsidian.capture.CaptureQueue"]
        LINT["claude_obsidian.lint_engine.LintEngine"]
    end

    subgraph "Filesystem Space (Vault)"
        BIN["bin/setup-vault.sh"]
        CMD["commands/"]
        SKL["skills/"]
        META[".vault-meta/mutation.lock"]
        RAW[".raw/"]
    end

    BIN -- "invokes" --> CLI
    CLI -- "acquires" --> TX
    TX -- "pins descriptor" --> META
    CLI -- "enqueues" --> CAP
    CAP -- "writes to" --> RAW
    CLI -- "runs" --> LINT
```
**Sources:** `[bin/setup-vault.sh:145-146]()`, `[docs/compound-vault-guide.md:47-56]()`, `[docs/compound-vault-guide.md:70-75]()`.

---

### 3. The Data & Runtime Layer

#### `.raw/` and `inbox/`
*   `inbox/`: The user-controlled landing zone. The system never deletes files here.
*   `.raw/`: Stores immutable, content-addressed payloads. It contains `.manifest.json` for legacy delta tracking.

#### `.vault-meta/` (Runtime State)
This directory is excluded by `.gitignore` as it contains derived data and session-specific locks.
*   `mutation.lock/`: Directory used for process-lifetime locking via `dirfd` confinement.
*   `transactions/`: Stores temporary `JOURNAL` and `RESULT` files during the 5-step transaction lifecycle.
*   `capture/`: Durable queue for ingestion staging.
*   `bm25/`: Deterministic local search indexes.

#### `.obsidian/`
Internal configuration for the Obsidian app.
*   `workspace.json`: Intentionally tracked to provide the pre-configured Graph View.
*   `plugins/`: Contains data for `calendar` and `thino`.

**Sources:** `[docs/compound-vault-guide.md:30-36]()`, `[docs/compound-vault-guide.md:144-150]()`, `[.gitignore:2-8]()`.

---

### 4. Mutation & Ownership Rules

The vault enforces strict mutation boundaries to prevent data corruption and race conditions between parallel agents.

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["User Command"]
        Agent["Claude Agent"]
    end

    subgraph "Code Entity Space"
        Apply["apply_bundle()"]
        Inspect["inspect_bundle()"]
        Recover["recover_incomplete()"]
    end

    subgraph "Vault Boundaries"
        WIKI_DIR["wiki/ (Managed)"]
        RAW_DIR[".raw/ (Create-Only)"]
        META_DIR[".vault-meta/ (Volatile)"]
    end

    User -- "triggers" --> Inspect
    Agent -- "proposes" --> Inspect
    Inspect -- "on approval" --> Apply
    Apply -- "mutates" --> WIKI_DIR
    Apply -- "writes" --> RAW_DIR
    Apply -- "updates" --> META_DIR
    Apply -- "fails" --> Recover
```

#### Mutation Policy Summary
1.  **Atomic Transactions**: All changes to `wiki/` must go through `claude_obsidian.transaction`. This engine uses `fsync` and atomic replacement.
2.  **No-Follow Confinement**: Mutation safety is bound to open directory descriptors (`dirfd`). This prevents symlink-based path traversal attacks.
3.  **Platform Constraints**: Writing is only supported on WSL/Linux or macOS. Native Windows is restricted to read-only `doctor` checks due to lack of robust `dirfd` support.
4.  **Ownership**: The agent "owns" `wiki/` synthesis; the user "owns" `inbox/` and `.raw/` source integrity.

**Sources:** `[docs/compound-vault-guide.md:58-61]()`, `[docs/compound-vault-guide.md:70-76]()`, `[bin/setup-vault.sh:156-157]()`.

---

# Page: Python Core (claude_obsidian/)

# Python Core (claude_obsidian/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CITATION.cff](CITATION.cff)
- [RELEASE_MANIFEST.json](RELEASE_MANIFEST.json)
- [SHA256SUMS](SHA256SUMS)
- [claude_obsidian/__init__.py](claude_obsidian/__init__.py)

</details>



The `claude_obsidian/` directory contains the standard-library Python core of the system. This package is designed with a **fail-closed philosophy**, ensuring that vault mutations are only performed within a strictly validated transaction lifecycle [claude_obsidian/__init__.py:1-6](). It has no third-party runtime dependencies, ensuring portability across Claude Code, Gemini CLI, and other agent runtimes [claude_obsidian/__init__.py:3-5]().

### Design Philosophy: The Fail-Closed Boundary

The core serves as the enforcement layer between the LLM (Natural Language Space) and the Obsidian Vault (Code/Filesystem Space). Every operation that modifies the vault must pass through the `TransactionEngine`, which validates the state before and after execution to prevent data loss or corruption [claude_obsidian/transaction.py:1-10]().

#### Natural Language to Code Entity Mapping

The following diagram bridges how high-level agent requests map to specific Python modules and their primary entry points.

**Core Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Agent)"
        A["'Ingest this URL'"]
        B["'Check for broken links'"]
        C["'Save this synthesis'"]
    end

    subgraph "Code Entity Space (claude_obsidian/)"
        A --> |"calls"| D["capture.py: capture_to_raw()"]
        B --> |"calls"| E["lint_engine.py: lint_vault()"]
        C --> |"calls"| F["transaction.py: apply_bundle()"]
        
        D --> G["Raw Payload (.raw/)"]
        E --> H["Lint Report"]
        F --> I["Vault Mutation (wiki/)"]
    end

    subgraph "Supporting Utilities"
        F --> J["checkpoint.py: create_checkpoint()"]
        F --> K["ledgers.py: validate_ledger()"]
    end
```
Sources: [claude_obsidian/capture.py:1-10](), [claude_obsidian/lint_engine.py:1-10](), [claude_obsidian/transaction.py:1-15](), [claude_obsidian/checkpoint.py:1-5]().

---

### Core Modules & Sub-systems

The Python core is partitioned into specialized modules, each handling a specific domain of the vault lifecycle.

#### Transaction Engine
The `transaction.py` module is the heart of the core. it implements a five-step lifecycle: **Lock → Expand → Prepare → Journal → Apply**. It uses a `MutationLock` to prevent concurrent writes and provides a `_restore_journal` mechanism for rollback in case of failure [claude_obsidian/transaction.py:100-150]().
*   **For details, see [Transaction Engine](#3.1)**.

#### Capture & Content-Addressed Storage
`capture.py` handles the ingestion of external data. It follows an offline-first, create-only policy where payloads are stored in `.raw/` using content-addressed hashes to ensure deduplication and provenance [claude_obsidian/capture.py:20-60]().
*   **For details, see [Capture & Content-Addressed Storage](#3.2)**.

#### Lint Engine
The `lint_engine.py` provides a deterministic, read-only API to audit the vault. It checks for orphans, dead links, and schema violations, producing a standardized `LintReport` [claude_obsidian/lint_engine.py:50-120]().
*   **For details, see [Lint Engine](#3.3)**.

#### Source & Claim Ledgers
`ledgers.py` manages the structured evidence tracking. It defines the `SOURCE_SCHEMA` and `CLAIM_SCHEMA` used to maintain the ground truth of where information originated and how claims are assessed [claude_obsidian/ledgers.py:10-80]().
*   **For details, see [Source & Claim Ledgers](#3.4)**.

#### Contracts & Capabilities
`contracts.py` enforces the "Honest Capability" boundary. It evaluates what the current environment allows (e.g., read-only vs. read-write) based on `capabilities.json` and `product-contract.json` [claude_obsidian/contracts.py:5-40]().
*   **For details, see [Contracts, Capabilities & Product Validation](#3.5)**.

#### Supporting Utilities
A collection of modules handles cross-cutting concerns like path safety (`paths.py`), Git-based state management (`checkpoint.py`), and platform compatibility (`gates.py`) [claude_obsidian/paths.py:1-20](), [claude_obsidian/checkpoint.py:10-30]().
*   **For details, see [Checkpoint, Paths & Supporting Utilities](#3.6)**.

---

### System Integration Flow

This diagram illustrates how a single command (e.g., `/save`) traverses the Python core modules to ensure a safe mutation.

**Transaction Execution Flow**
```mermaid
sequenceDiagram
    participant Agent as "Agent (Skill)"
    participant TX as "transaction.py"
    participant Path as "paths.py"
    participant Check as "checkpoint.py"
    participant Vault as "Filesystem"

    Agent->>TX: "apply_bundle(MutationBundle)"
    TX->>Path: "assert_within(vault_root)"
    TX->>Vault: "Acquire MutationLock"
    TX->>Check: "create_checkpoint() (Git Index)"
    TX->>TX: "Prepare Journal (_prepare_journal)"
    TX->>Vault: "Write Files & Update Log"
    TX->>Vault: "Release Lock"
    TX-->>Agent: "TransactionResult (SUCCESS)"
```
Sources: [claude_obsidian/transaction.py:200-350](), [claude_obsidian/paths.py:45-60](), [claude_obsidian/checkpoint.py:15-40]().

### Platform Compatibility
The core includes specific handling for Windows/WSL environments. While read-only operations are supported on native Windows, mutations require a `dirfd` confinement environment (typically WSL or Linux/macOS) to meet the system's security invariants [CHANGELOG.md:29-56](). Windows-specific path rules are enforced via `UNPORTABLE_WRITE_PATH` checks to ensure vaults remain portable [CHANGELOG.md:57-62]().

Sources: [claude_obsidian/transaction.py:1-50](), [claude_obsidian/paths.py:1-30](), [CHANGELOG.md:23-72](), [claude_obsidian/__init__.py:1-11]().

---

# Page: Transaction Engine

# Transaction Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [claude_obsidian/transaction.py](claude_obsidian/transaction.py)
- [docs/windows-wsl.md](docs/windows-wsl.md)
- [skills/wiki/references/operation-transactions.md](skills/wiki/references/operation-transactions.md)
- [tests/test_contracts.py](tests/test_contracts.py)
- [tests/test_transaction.py](tests/test_transaction.py)

</details>



The Transaction Engine is the core safety layer of `claude-obsidian`, providing recoverable, operation-level vault mutations. Since multi-file filesystem updates are not atomic, this module implements a "fail-closed" protocol using process-held locks, precondition hashing, durable journaling, and deterministic rollback [claude_obsidian/transaction.py:1-7]().

## Core Concepts

### Mutation Safety & Confinement
The engine uses POSIX directory descriptors (`dirfd`) to pin the vault root and metadata directories for the duration of an operation. This prevents "symlink swapping" attacks or concurrent folder replacements from redirecting writes outside the intended vault boundary [skills/wiki/references/operation-transactions.md:94-101]().

### Portable Path Rules
To ensure vault compatibility across Linux, macOS, and Windows (via WSL), the engine enforces strict "portable-filesystem" rules on all write paths:
*   **Case Sensitivity**: Paths that collide by case are rejected (e.g., `Wiki/Note.md` vs `wiki/note.md`) to support macOS/Windows [skills/wiki/references/operation-transactions.md:81-81]().
*   **Invalid Characters**: Characters like `:`, `<`, `>`, `|`, `?`, `*`, and `"` are forbidden [claude_obsidian/transaction.py:208-208]().
*   **Reserved Names**: Win32 device names (e.g., `CON`, `PRN`, `COM1`) are blocked [claude_obsidian/transaction.py:209-218]().

### Platform Constraints
Vault writes require POSIX primitives (`fcntl.flock` and `dirfd`). Consequently, while native Windows supports read-only inspection and retrieval, all mutations must be executed within **WSL** [docs/windows-wsl.md:9-12](), [docs/windows-wsl.md:21-28]().

## The Five-Step Transaction Lifecycle

The engine follows a strict sequence to move from a draft "Bundle" to a completed vault state.

### 1. Lock (`MutationLock`)
Before any mutation, the process must acquire the `MutationLock` located at `.vault-meta/mutation.lock` [claude_obsidian/transaction.py:66-66](). This lock ensures only one orchestrator can modify the vault at a time [skills/wiki/references/operation-transactions.md:7-9]().

### 2. Expand (`inspect_bundle`)
The `inspect_bundle` entrypoint validates the proposed `BUNDLE` against the current vault state.
*   **Conflict Detection**: It compares the `expected_hashes` in the bundle against actual file hashes on disk [claude_obsidian/transaction.py:49-55]().
*   **Plan Generation**: It calculates the exact set of changes, including managed metadata updates (like `.raw/.manifest.json`) [claude_obsidian/transaction.py:100-102]().
*   **Approval Binding**: It returns an `approval_sha256` which binds the plan to the specific filesystem identity. This hash must be provided to the `apply` step [skills/wiki/references/operation-transactions.md:35-38]().

### 3. Prepare
The engine creates a transaction directory under `.vault-meta/transactions/<operation_id>/` [claude_obsidian/transaction.py:65-65](). It stages the journal and prepares backups of any files that will be replaced [skills/wiki/references/operation-transactions.md:83-86]().

### 4. Journal
A `JOURNAL_SCHEMA` compliant file is written to disk. This journal acts as the "source of truth" for recovery. If the process dies during the next step, the journal contains enough information to either complete the apply or roll it back [claude_obsidian/transaction.py:43-43]().

### 5. Apply (`apply_bundle`)
The engine executes the writes to the vault. Each file is replaced atomically. Once all writes succeed, the journal is marked as `complete`. If a failure occurs, `_restore_journal` is triggered to roll back changes [claude_obsidian/transaction.py:101-104]().

### Transaction Lifecycle Flow
```mermaid
graph TD
    subgraph "Drafting Phase (Skill)"
        A["Create BUNDLE"] --> B["Calculate expected_hashes"]
    end

    subgraph "Inspection Phase (Core)"
        B --> C["inspect_bundle()"]
        C --> D{Conflicts?}
        D -- "Yes" --> E["Exit 75 (TransactionConflict)"]
        D -- "No" --> F["Generate approval_sha256"]
    end

    subgraph "Mutation Phase (Core)"
        F --> G["apply_bundle(approval_sha256)"]
        G --> H["Acquire MutationLock"]
        H --> I["Write JOURNAL_SCHEMA"]
        I --> J["Atomic File Writes"]
        J --> K["Update .vault-meta/transactions/"]
        K --> L["Release Lock"]
    end

    E -.-> B
```
Sources: [claude_obsidian/transaction.py:162-165](), [claude_obsidian/transaction.py:26-38](), [skills/wiki/references/operation-transactions.md:31-39]()

## Data Structures (Schemas)

The engine communicates using three versioned JSON schemas:

| Schema | Purpose | Key Fields |
| :--- | :--- | :--- |
| `BUNDLE_SCHEMA` | Input proposal from a skill. | `operation_id`, `operation_type`, `expected_hashes`, `writes` |
| `JOURNAL_SCHEMA` | Internal state for recovery. | `state` (pending/complete/rolled-back), `backup_paths` |
| `RESULT_SCHEMA` | Output after successful apply. | `status`, `operation_id`, `changed_paths` |

Sources: [claude_obsidian/transaction.py:41-43](), [skills/wiki/references/operation-transactions.md:44-62]()

## Operation Authority Boundaries

The `operation_type` is an **authority boundary**, not just a label. The engine restricts which paths can be written based on the type:

| Operation Type | Allowed Write Paths |
| :--- | :--- |
| `save`, `lint-fix`, `markdown`, `generic` | Confined to `wiki/` [claude_obsidian/transaction.py:92-97]() |
| `ingest`, `autoresearch` | `wiki/` and `.raw/` [claude_obsidian/transaction.py:98-98]() |
| `canvas` | `wiki/canvases/` and `wiki/index.md` [skills/wiki/references/operation-transactions.md:73-75]() |
| `configuration` | `.vault-meta/mode.json` [skills/wiki/references/operation-transactions.md:75-76]() |
| `setup`, `migration` | Bootstrap paths (e.g., `.claude-obsidian.json`, `.gitignore`) [claude_obsidian/transaction.py:104-107]() |

**Reserved Paths**: The engine prevents any user-authored bundle from modifying implementation-owned files like `.git`, `.vault-meta/mutation.lock`, or `.vault-meta/bm25` [claude_obsidian/transaction.py:63-73]().

## Recovery and Conflict Resolution

### Conflict Detection
A `TransactionConflict` (Exit 75) occurs if the vault has changed between the time the skill drafted the bundle and the time `apply_bundle` is called. The skill must re-read the vault and rebuild the bundle [skills/wiki/references/operation-transactions.md:117-118]().

### Recovery Entrypoints
*   **`recover_incomplete`**: Automatically called by `apply_bundle` if a stale journal is found. It attempts to either finish the operation or roll it back using `_restore_journal` [claude_obsidian/transaction.py:28-28]().
*   **`--force-stale-lock`**: A manual override used when a process crashed without releasing the lock. This should not be automated [skills/wiki/references/operation-transactions.md:122-125]().

### System Entity Mapping
```mermaid
graph LR
    subgraph "claude_obsidian/transaction.py"
        ML["MutationLock class"]
        AB["apply_bundle()"]
        IB["inspect_bundle()"]
        RJ["_restore_journal()"]
        RI["recover_incomplete()"]
    end

    subgraph "Filesystem (.vault-meta/)"
        LOCKFILE[".vault-meta/mutation.lock"]
        TRANS_DIR[".vault-meta/transactions/"]
        JOURNAL_FILE["journal.json"]
    end

    ML -- "flock()" --> LOCKFILE
    AB -- "calls" --> RI
    RI -- "reads" --> JOURNAL_FILE
    RI -- "calls" --> RJ
    AB -- "creates" --> TRANS_DIR
    IB -- "validates" --> BUNDLE_SCHEMA
```
Sources: [claude_obsidian/transaction.py:21-28](), [claude_obsidian/transaction.py:65-66](), [tests/test_transaction.py:101-104]()

---

# Page: Capture & Content-Addressed Storage

# Capture & Content-Addressed Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [claude_obsidian/capture.py](claude_obsidian/capture.py)
- [claude_obsidian/hook_adapter.py](claude_obsidian/hook_adapter.py)
- [config/release-allowlist.json](config/release-allowlist.json)
- [tests/test_capture.py](tests/test_capture.py)

</details>



The capture system implements an offline-first, content-addressed ingestion pipeline designed to move data from the volatile **Natural Language Space** (inbox, URLs, attachments) into the durable, immutable **Code Entity Space** of the `.raw/` directory. It follows a "create-only" policy for raw payloads, ensuring that once a source is captured, its identity is fixed by its SHA-256 hash.

## Implementation & Data Flow

Capture operations are managed by `claude_obsidian/capture.py`. The system distinguishes between local filesystem capture (which executes immediately) and external actions (URLs, OCR, etc.), which are emitted as inert plans requiring user consent.

### The Ingestion Pipeline

The pipeline follows a deterministic path from discovery to content-addressed storage:

1.  **Discovery**: `discover_files()` scans the configured inbox (default `inbox/`) and legacy `.raw/` directories for supported extensions [claude_obsidian/capture.py:77-90]().
2.  **Preflight**: `plan_filesystem_batch()` performs a read-only check to determine if files have changed by comparing their current hash against existing entries in `.raw/captured/` [claude_obsidian/capture.py:348-372]().
3.  **Capture**: `capture_filesystem()` writes the file to a path derived from its hash: `.raw/captured/{sha256[:2]}/{sha256}.{ext}` [claude_obsidian/capture.py:383-405]().
4.  **Metadata**: `sniff_metadata()` extracts dimensions from images or page counts from PDFs without executing full content extraction [claude_obsidian/capture.py:246-278]().

### Content-Addressed Mapping
| Logic | Entity | Purpose |
| :--- | :--- | :--- |
| **Storage Path** | `.raw/captured/{hash[:2]}/{hash}.{ext}` | Prevents directory exhaustion and ensures immutability [claude_obsidian/capture.py:401-404](). |
| **Deduplication** | `content-unchanged` | Skips writes if the hash already exists in storage [claude_obsidian/capture.py:421-423](). |
| **Legacy Protection** | `legacy-raw-source` | Prevents re-processing files already residing in the `.raw/` root [claude_obsidian/capture.py:417-419](). |

**Sources:** [claude_obsidian/capture.py:348-430](), [claude_obsidian/capture.py:77-90]()

---

## Data Flow: Capture Lifecycle
This diagram bridges the transition from user-provided files to the content-addressed store managed by `claude_obsidian/capture.py`.

```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        UserFile["User File (e.g., inbox/paper.pdf)"]
        ExternalURL["External URL"]
    end

    subgraph "claude_obsidian/capture.py"
        DF["discover_files()"]
        PFB["plan_filesystem_batch()"]
        CFS["capture_filesystem()"]
        SM["sniff_metadata()"]
        PEA["plan_external_action()"]
    end

    subgraph "Code Entity Space (Storage)"
        RawStore[".raw/captured/ab/abcdef123...pdf"]
        QueueFile[".vault-meta/capture/queue.json"]
    end

    UserFile --> DF
    DF --> PFB
    PFB -- "would_change: true" --> CFS
    CFS --> SM
    SM --> RawStore
    ExternalURL --> PEA
    PEA --> QueueFile
```
**Sources:** [claude_obsidian/capture.py:348-372](), [claude_obsidian/capture.py:383-430](), [claude_obsidian/capture.py:583-610]()

---

## Durable Queues & Session Integration

To handle asynchronous operations (like web scraping or OCR), the system uses a durable queue stored in `.vault-meta/capture/queue.json` [claude_obsidian/capture.py:59]().

### Session Lifecycle Integration
The `hook_adapter.py` integrates the capture state into the Claude session lifecycle:
*   **Session Start**: `session_start_context()` injects the contents of `wiki/hot.md` into the model context to provide immediate situational awareness [claude_obsidian/hook_adapter.py:172-215]().
*   **Session Stop**: `stop_status()` scans for incomplete transactions and pending capture queue items, reporting them to the user so state is not lost between sessions [claude_obsidian/hook_adapter.py:218-260]().

### Queue Confinement
The queue is protected by a `CaptureQueueLock` which uses a directory-based advisory lock (`.vault-meta/capture/lock/`) to prevent concurrent modifications [claude_obsidian/capture.py:467-485](). All filesystem operations within the runtime are confined via `dirfd` to prevent symlink traversal attacks [claude_obsidian/capture.py:192-228]().

**Sources:** [claude_obsidian/hook_adapter.py:172-260](), [claude_obsidian/capture.py:467-510](), [claude_obsidian/capture.py:192-228]()

---

## Capture Runtime Architecture
This diagram maps the relationship between the `CaptureQueue` class and the physical files in the vault.

```mermaid
graph BT
    subgraph ".vault-meta/capture/"
        QLock[".lock/"]
        QJson["queue.json"]
        AC["address-counter.txt"]
    end

    subgraph "claude_obsidian/capture.py"
        CQ["class CaptureQueue"]
        CQL["class CaptureQueueLock"]
        CConfig["class CaptureConfig"]
    end

    CQ --> QJson
    CQL --> QLock
    CQ -. "uses" .-> CQL
    CQ -. "reads" .-> CConfig
```
**Sources:** [claude_obsidian/capture.py:57-75](), [claude_obsidian/capture.py:467-485](), [claude_obsidian/capture.py:642-680]()

---

## Key Functions and Classes

### `CaptureQueue`
Manages the persistent state of ingestion tasks. It enforces limits on queue size (`MAX_QUEUE_BYTES` = 8MB) and entry count (`MAX_QUEUE_ENTRIES` = 4096) to prevent denial-of-service via bloated JSON [claude_obsidian/capture.py:67-68]().
*   `claim()`: Marks an item as being processed by a specific PID [claude_obsidian/capture.py:794-815]().
*   `complete()`: Moves a claimed item to the completed state [claude_obsidian/capture.py:817-833]().

### `CaptureConfig`
A dataclass defining the boundaries of the capture operation, including the `inbox` directory name and whether to include the legacy `.raw` folder [claude_obsidian/capture.py:288-305]().

### `sniff_metadata(path: Path)`
Performs deterministic identification of file types.
*   **Images**: Reads headers to extract width/height [claude_obsidian/capture.py:255-265]().
*   **PDFs**: Uses a non-executing regex to find `/Count` in the PDF structure [claude_obsidian/capture.py:267-278]().

**Sources:** [claude_obsidian/capture.py:642-833](), [claude_obsidian/capture.py:246-285](), [claude_obsidian/capture.py:67-68]()

---

# Page: Lint Engine

# Lint Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE_MANIFEST.json](RELEASE_MANIFEST.json)
- [SHA256SUMS](SHA256SUMS)
- [skills/wiki-lint/SKILL.md](skills/wiki-lint/SKILL.md)
- [tests/test_lint_engine.py](tests/test_lint_engine.py)

</details>



The **Lint Engine** is a deterministic, read-only validation system for Obsidian vaults. It provides the core logic for the `wiki-lint` skill, ensuring structural integrity, metadata quality, and provenance tracking across the knowledge base [claude_obsidian/lint_engine.py:1-25](). It is designed to be "fail-closed," reporting findings without mutating the vault state [skills/wiki-lint/SKILL.md:8-10]().

## Overview and Implementation

The engine operates by scanning the entire vault to build a map of files, links, and metadata. It uses a custom parser that understands Obsidian-flavored Markdown (OFM), including wikilinks, embeds, aliases, and block fragments [claude_obsidian/lint_engine.py:450-520]().

### Key Functions
*   **`lint_vault(vault_path: Path, ...)`**: The primary entry point. It orchestrates the scan, executes all lint checks, and returns a structured `LintReport` [claude_obsidian/lint_engine.py:1150-1200]().
*   **`render_markdown(report: dict)`**: Transforms the machine-readable JSON report into a human-readable Markdown format for display in the Claude interface [claude_obsidian/lint_engine.py:1300-1350]().
*   **`_scan_file(path: Path)`**: Extracts frontmatter, links, and section headers from individual Markdown files while respecting code fence boundaries to avoid false positives [claude_obsidian/lint_engine.py:600-680]().

### Data Flow: Natural Language to Code Entity
The following diagram illustrates how a user's request for a "health check" translates into the execution of specific code entities within the engine.

**Lint Execution Flow**
```mermaid
graph TD
    User["User Request: '/wiki-lint'"] --> Skill["skills/wiki-lint/SKILL.md"]
    Skill --> CLI["claude_obsidian/cli.py: 'lint' command"]
    CLI --> Engine["claude_obsidian/lint_engine.py: lint_vault()"]
    
    subgraph "Deterministic Check Suite"
        Engine --> Scan["_scan_file()"]
        Scan --> Links["Check: dead_links"]
        Scan --> FM["Check: missing_frontmatter"]
        Scan --> Ledger["Check: provenance_errors"]
    end
    
    Ledger --> LedgerLib["claude_obsidian/ledgers.py"]
    Links --> Report["LintReport (JSON)"]
    Report --> Renderer["render_markdown()"]
    Renderer --> UserOutput["Markdown Report in Chat"]
```
**Sources:** [claude_obsidian/lint_engine.py:1150-1200](), [skills/wiki-lint/SKILL.md:20-27](), [claude_obsidian/cli.py:100-120]()

---

## Lint Checks

The engine performs eight primary categories of checks to maintain vault health [tests/test_lint_engine.py:59-71]().

| Category | Description | Code Reference |
| :--- | :--- | :--- |
| **Dead Links** | Targets that do not exist, including missing headings (`#`) or blocks (`^`). | [claude_obsidian/lint_engine.py:750-780]() |
| **Ambiguous Targets** | Wikilinks that resolve to multiple files with the same basename. | [claude_obsidian/lint_engine.py:800-820]() |
| **Orphans** | Pages with no incoming links from other notes. | [claude_obsidian/lint_engine.py:840-860]() |
| **Frontmatter Gaps** | Missing required YAML fields (e.g., `title`, `type`, `created`). | [claude_obsidian/lint_engine.py:880-910]() |
| **Empty Sections** | Headings followed by no content or only whitespace. | [claude_obsidian/lint_engine.py:930-950]() |
| **Stale Index** | Entries in `index.md` or `_index.md` pointing to non-existent pages. | [claude_obsidian/lint_engine.py:970-1000]() |
| **Provenance Errors** | Mismatches between claims in notes and the `claim-ledger.json`. | [claude_obsidian/lint_engine.py:1020-1050]() |
| **Duplicate Basenames** | Files with identical names in different folders (causes resolution ambiguity). | [claude_obsidian/lint_engine.py:1070-1090]() |

**Sources:** [claude_obsidian/lint_engine.py:750-1090](), [tests/test_lint_engine.py:59-71]()

---

## Allowlist Mechanism

To prevent persistent warnings for intentional edge cases, the engine supports an allowlist mechanism.

*   **Storage**: Findings are ignored if they match entries in `.vault-meta/lint-allowlist.json` [claude_obsidian/lint_engine.py:150-180]().
*   **Structure**: The allowlist is a JSON object where keys are category names and values are lists of identifiers (e.g., file paths or link targets) [claude_obsidian/lint_engine.py:185-210]().
*   **Policy**: Allowlisting a finding does not prove the target exists; it simply instructs the engine to stop reporting it as an error [skills/wiki-lint/SKILL.md:48-48]().

**Sources:** [claude_obsidian/lint_engine.py:150-210](), [skills/wiki-lint/SKILL.md:48-48]()

---

## Lint Report Format

The engine produces a structured JSON report that is then rendered into Markdown.

### JSON Schema (Simplified)
```json
{
  "version": 1,
  "engine_version": "1.1.1",
  "summary": {
    "pages_scanned": 150,
    "links_scanned": 1200,
    "category_counts": { "dead_links": 5, "orphans": 2 }
  },
  "dead_links": [
    {
      "source": "wiki/concepts/AI.md",
      "line": 42,
      "target": "Missing Page",
      "reason": "target-not-found"
    }
  ]
}
```
**Sources:** [tests/test_lint_engine.py:54-76](), [claude_obsidian/lint_engine.py:1100-1140]()

### Relationship: Lint and Ledgers
The Lint Engine acts as the validator for the `Source & Claim Ledgers`. It ensures that every claim cited in a Markdown file has a corresponding entry in the ledger files.

**Ledger Validation Logic**
```mermaid
graph LR
    subgraph "Vault Files"
        MD["Markdown Note"]
        LedgerJSON["claim-ledger.json"]
    end
    
    subgraph "Lint Engine"
        Scanner["_scan_file()"]
        Validator["validate_provenance()"]
    end
    
    MD -- "Contains [[ClaimID]]" --> Scanner
    Scanner -- "Extracted Claims" --> Validator
    LedgerJSON -- "Registered Claims" --> Validator
    Validator -- "Mismatch" --> Error["provenance_errors"]
```
**Sources:** [claude_obsidian/lint_engine.py:1020-1050](), [claude_obsidian/ledgers.py:50-100]()

---

## Technical Invariants

1.  **Read-Only**: The engine never modifies the filesystem. All repairs must be handled by the `Transaction Engine` after user approval [skills/wiki-lint/SKILL.md:53-65]().
2.  **Deterministic**: Given the same vault state, the engine always produces the same report [claude_obsidian/lint_engine.py:20-30]().
3.  **Path Confinement**: All paths are resolved relative to the vault root and validated to prevent directory traversal [claude_obsidian/paths.py:50-80]().
4.  **NFC Normalization**: All file paths and link targets are normalized to NFC Unicode to ensure consistency across operating systems [claude_obsidian/lint_engine.py:300-320]().

**Sources:** [claude_obsidian/lint_engine.py:20-320](), [claude_obsidian/paths.py:50-80](), [skills/wiki-lint/SKILL.md:53-65]()

---

# Page: Source & Claim Ledgers

# Source & Claim Ledgers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE_MANIFEST.json](RELEASE_MANIFEST.json)
- [SHA256SUMS](SHA256SUMS)
- [claude_obsidian/transaction.py](claude_obsidian/transaction.py)
- [tests/test_contracts.py](tests/test_contracts.py)

</details>



The `claude_obsidian/ledgers.py` module defines the structured schema and validation logic for tracking the provenance of knowledge within the vault. It implements a formal ledger system that separates bibliographic metadata (Sources) from the specific assertions derived from them (Claims), enabling high-fidelity evidence tracking and contradiction detection.

## Ledger Architecture & Schemas

The ledger system uses two primary JSON schemas to maintain a verifiable chain of custody for information. These ledgers are persisted in the vault at `wiki/meta/ledgers/source-ledger.json` and `wiki/meta/ledgers/claim-ledger.json` [claude_obsidian/transaction.py:120-121]().

### Source Ledger (`SOURCE_SCHEMA`)
The `SOURCE_SCHEMA` defines the metadata for any external or internal entity that provides information to the vault.

| Field | Type | Description |
| :--- | :--- | :--- |
| `source_id` | `string` | Unique identifier (e.g., `SRC-YYYY-NNNN`). |
| `kind` | `string` | The origin type: `file`, `url`, or `manual`. |
| `content_kind` | `string` | The nature of content: `technical_doc`, `research_paper`, `conversation`, `codebase`. |
| `authority` | `integer` | 1-5 scale of trustworthiness. |
| `provenance` | `object` | Maps to the content-addressed storage in `.raw/` via `raw_hash`. |

### Claim Ledger (`CLAIM_SCHEMA`)
The `CLAIM_SCHEMA` tracks individual assertions and their relationship to evidence.

| Field | Type | Description |
| :--- | :--- | :--- |
| `claim_id` | `string` | Unique identifier for the assertion. |
| `source_id` | `string` | Foreign key to the Source Ledger. |
| `assessment` | `string` | Current status: `accepted`, `provisional`, `contested`, `unsupported`, `deprecated`. |
| `evidence_relation` | `string` | How it relates to the source: `supports`, `contradicts`, `context`. |

**Sources:** [claude_obsidian/ledgers.py:10-85](), [claude_obsidian/transaction.py:120-121]()

## Implementation & Validation

The module provides `LedgerValidationError` for enforcing schema integrity during ingestion or linting [claude_obsidian/ledgers.py:88-92]().

### Data Flow: Natural Language to Code Entities
The following diagram illustrates how natural language assertions are transformed into structured ledger entities managed by the Python core.

**Diagram: Provenance Transformation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Input / URL Content"] -- "Extraction" --> B["Assertions"]
        C["Web Page / PDF"] -- "Reference" --> D["Bibliographic Data"]
    end

    subgraph "Code Entity Space (claude_obsidian/ledgers.py)"
        B --> E["CLAIM_SCHEMA Entity"]
        D --> F["SOURCE_SCHEMA Entity"]
        
        E --> G["claim_id"]
        E --> H["evidence_relation"]
        F --> I["source_id"]
        F --> J["authority_level"]
        
        G -. "Foreign Key" .-> I
    end

    subgraph "Persistence (claude_obsidian/transaction.py)"
        E -- "Atomic Write" --> K["claim-ledger.json"]
        F -- "Atomic Write" --> L["source-ledger.json"]
    end
```
**Sources:** [claude_obsidian/ledgers.py:10-92](), [claude_obsidian/transaction.py:41-58]()

## Lifecycle & Authority Levels

### Claim Assessment States
Claims transition through a lifecycle based on the accumulation of evidence:
1.  **Provisional**: Initial state upon ingestion from a single source.
2.  **Accepted**: Verified by multiple high-authority sources or user confirmation.
3.  **Contested**: Flagged when a new source provides a `contradicts` relation.
4.  **Unsupported**: Source has been removed or deprecated.
5.  **Deprecated**: Superseded by more recent or accurate information.

### Authority Levels
The `authority` field in `SOURCE_SCHEMA` determines how contradictions are weighted:
*   **Level 5 (System/Primary)**: Official documentation, verified codebase state.
*   **Level 3 (Secondary)**: Peer-reviewed research, high-quality technical blogs.
*   **Level 1 (Tertiary)**: Unverified web snippets, experimental AI generations.

**Sources:** [claude_obsidian/ledgers.py:45-70](), [claude_obsidian/lint_engine.py:110-145]()

## Provenance Tracking Lifecycle
The ledger system is integrated into the `wiki-ingest` and `wiki-lint` workflows to ensure that every page in the `wiki/` directory can be traced back to its origin.

**Diagram: Provenance Lifecycle**
```mermaid
sequenceDiagram
    participant AI as "Claude / Agent"
    participant LE as "ledgers.py"
    participant TX as "transaction.py"
    participant FS as "Vault Filesystem"

    AI->>LE: "Validate Source/Claim (SOURCE_SCHEMA/CLAIM_SCHEMA)"
    Note over LE: "Check for LedgerValidationError"
    LE-->>AI: "Validated JSON Object"
    AI->>TX: "apply_bundle(operation_type='ingest')"
    TX->>FS: "Write .raw/ payload"
    TX->>FS: "Update wiki/meta/ledgers/*.json"
    FS-->>TX: "Success"
    TX-->>AI: "RESULT_SCHEMA"
```
**Sources:** [claude_obsidian/ledgers.py:88-95](), [claude_obsidian/transaction.py:1-43](), [claude_obsidian/vault_ops.py:25-40]()

## Key Functions & Classes

### `LedgerValidationError`
A specialized exception raised when a source or claim does not adhere to the defined `v1` schemas [claude_obsidian/ledgers.py:88]().

### `validate_ledger_entry(entry, schema_type)`
Internal utility that checks:
*   Presence of required fields (e.g., `source_id`, `raw_hash`).
*   Value constraints for `authority` (1-5).
*   Enumeration matching for `evidence_relation` and `assessment`.

**Sources:** [claude_obsidian/ledgers.py:10-95]()

---

# Page: Contracts, Capabilities & Product Validation

# Contracts, Capabilities & Product Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE_MANIFEST.json](RELEASE_MANIFEST.json)
- [SHA256SUMS](SHA256SUMS)
- [claude_obsidian/transaction.py](claude_obsidian/transaction.py)
- [config/public-marketplace.json](config/public-marketplace.json)
- [tests/test_contracts.py](tests/test_contracts.py)

</details>



This section documents the formal trust and capability architecture of `claude-obsidian`. The system utilizes a contract-driven approach to define what the agent can do, which files it can touch, and how its behavior is verified. This ensures that the agent remains within a "fail-closed" security boundary while providing transparent status reporting to the user.

## Product Contract & Promises

The `config/product-contract.json` file defines the fundamental promises of the package regarding privacy, compatibility, and release integrity [config/product-contract.json:1-104]().

### Privacy Defaults
The contract enforces strict privacy invariants:
*   **Local-First**: The system is designed to operate on local data without mandatory cloud dependencies [config/product-contract.json:16-16]().
*   **Remote Egress**: Controlled via `explicit_consent`. The agent cannot send data to remote URLs unless the user has explicitly allowed the specific domain [config/product-contract.json:17-17]().
*   **Session Context**: Injection of session metadata (e.g., current file open in Obsidian) requires an `explicit_environment_opt_in` [config/product-contract.json:18-18]().
*   **Transcript Capture**: Explicitly `disabled` to prevent leakage of conversation history into the vault without user action [config/product-contract.json:20-20]().

### Release Gates
Every release must pass a set of "gates" defined in the contract to ensure artifact safety and workflow stability [config/product-contract.json:28-52]():
*   **owner-promotion-approval**: Manual sign-off on release artifacts.
*   **artifact-safety**: Verification of `SHA256SUMS` and `RELEASE_MANIFEST.json`.
*   **core-workflow-forward-tests**: Ensuring new versions do not break existing vault structures.

Sources: `config/product-contract.json` [1-104](), `tests/test_contracts.py` [81-104]()

---

## Capability Tiers & Scopes

The `config/capabilities.json` file serves as the ground truth for what each skill is allowed to do. It categorizes skills into tiers and defines their resource access patterns [config/capabilities.json:1-500]().

### Capability Structure
Each capability entry in `config/capabilities.json` includes:
*   **Tier**: `core` (essential), `extension` (optional features like DragonScale), or `reference` (utility/docs) [config/capabilities.json:10-12]().
*   **Read/Write Scopes**: Glob patterns defining exactly which files the skill can access. For example, the `wiki-cli` skill is restricted to `.vault-meta` and transport files, forbidden from reading `.raw/**` [config/capabilities.json:225-245]().
*   **Confirmation Policy**: Defines if an action requires user confirmation. Policies include `always`, `destructive`, or `forbidden` [config/capabilities.json:20-24]().
*   **Verification Command**: A specific test command (e.g., `python3 tests/test_lint_engine.py`) that validates if the capability is functioning correctly in the current environment [config/capabilities.json:144-144]().

### Capability Data Flow

| Component | Role | Entity |
| :--- | :--- | :--- |
| **Contract Definition** | Static JSON configuration | `config/capabilities.json` |
| **Evaluator** | Computes current state vs contract | `evaluate_capabilities()` |
| **Verifier** | Executes behavioral tests | `verification_command` |
| **Validation Logic** | Checks for configuration drift | `claude_obsidian/contracts.py` |

### System Entity Mapping: Capabilities to Code
The following diagram illustrates how natural language capabilities defined in the config map to specific Python implementation entities.

"Capability Mapping: Config to Implementation"
```mermaid
graph TD
    subgraph "Natural Language / Config Space"
        C1["capability: wiki-lint"]
        C2["capability: save"]
        C3["write_scope: vault:wiki/**"]
    end

    subgraph "Code Entity Space"
        E1["claude_obsidian/lint_engine.py"]
        E2["claude_obsidian/transaction.py"]
        E3["OPERATION_TYPES"]
        E4["_WIKI_ONLY_OPERATIONS"]
    end

    C1 -- "implements" --> E1
    C2 -- "uses" --> E2
    C3 -- "enforced by" --> E4
    E2 -- "validates" --> E3
```
Sources: `config/capabilities.json` [1-500](), `claude_obsidian/contracts.py` [1-150](), `claude_obsidian/transaction.py` [44-97]()

---

## Package & Contract Validation

The validation logic ensures that the codebase does not drift from its documented capabilities. This is primarily handled by `claude_obsidian/contracts.py` and `claude_obsidian/package_validation.py`.

### Key Functions
*   **`validate_contracts(root_path)`**: Checks that every skill folder in `skills/` has a corresponding entry in `capabilities.json` and that all implementation paths exist [claude_obsidian/contracts.py:105-150]().
*   **`evaluate_capabilities(root_path, verify=False)`**: Returns a JSON report of all capabilities. If `verify=True`, it executes the `verification_command` for each skill to confirm it is operational [claude_obsidian/contracts.py:160-220]().
*   **`CORE_TRANSACTION_TYPES`**: A set in `contracts.py` that must exactly match `OPERATION_TYPES` in `transaction.py`. If they drift, the contract test fails [claude_obsidian/contracts.py:20-40](), [tests/test_contracts.py:68-70]().

### The `make test-contracts` Workflow
This workflow is the primary mechanism for developers to ensure their changes haven't violated the system's trust model.

"Workflow: Contract Validation"
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Make as Makefile
    participant CT as claude_obsidian/contracts.py
    participant PV as claude_obsidian/package_validation.py
    participant Repo as Repository Files

    Dev->>Make: make test-contracts
    Make->>CT: validate_contracts()
    CT->>Repo: Scan skills/ directory
    CT->>Repo: Read config/capabilities.json
    Note over CT: Ensure 1:1 mapping between<br/>skills and capabilities
    CT-->>Make: Return errors if drift found
    Make->>PV: validate_package_integrity()
    PV->>Repo: Check SHA256SUMS vs Files
    PV-->>Make: Success/Failure
    Make-->>Dev: Final Report
```
Sources: `claude_obsidian/contracts.py` [100-250](), `claude_obsidian/package_validation.py` [1-100](), `tests/test_contracts.py` [1-150]()

---

## Transaction Safety & Operation Types

The contract layer works in tandem with the `TransactionEngine` to enforce write boundaries. The `OPERATION_TYPES` defined in `claude_obsidian/transaction.py` [44-58]() are categorized into authority domains:

*   **Wiki-Only Operations**: `save`, `lint-fix`, `markdown`, `generic`. These are restricted to the `wiki/` directory [claude_obsidian/transaction.py:92-97]().
*   **Ingest Operations**: `ingest`, `autoresearch`. These have authority to write to both `wiki/` and `.raw/` [claude_obsidian/transaction.py:98-98]().
*   **System Operations**: `setup`, `migration`. These are the only types allowed to mutate managed metadata like `.raw/.manifest.json` or `.vault-meta/address-counter.txt` [claude_obsidian/transaction.py:104-107]().

### Reserved Paths
The contract explicitly reserves certain paths that no standard agent operation can ever replace, protecting the system's internal state:
*   `.git`
*   `.vault-meta/mutation.lock`
*   `.vault-meta/transactions`
*   `.vault-meta/bm25`

Sources: `claude_obsidian/transaction.py` [63-87](), `claude_obsidian/contracts.py` [45-60]()

---

# Page: Checkpoint, Paths & Supporting Utilities

# Checkpoint, Paths & Supporting Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [claude_obsidian/checkpoint.py](claude_obsidian/checkpoint.py)
- [claude_obsidian/cli.py](claude_obsidian/cli.py)
- [claude_obsidian/paths.py](claude_obsidian/paths.py)
- [tests/test_legacy_lock.py](tests/test_legacy_lock.py)
- [tests/test_paths.py](tests/test_paths.py)

</details>



This section documents the foundational modules of the `claude-obsidian` Python core that handle state management, path resolution, capability gating, and general utility functions. These modules ensure the system operates within safe boundaries, maintains transaction integrity via Git, and remains portable across different environments.

## Checkpoint Management

The `checkpoint.py` module provides explicit, exact-operation Git-based state management. Unlike standard Git usage, it uses a temporary index to stage changes without affecting the user's working directory until a transaction is finalized.

### Git State Lifecycle
The checkpoint system ensures that every successful transaction is recorded with a clear message and a deterministic state. It leverages `subprocess` to call Git, while strictly overriding environment variables to prevent leakage from the user's global Git configuration [claude_obsidian/checkpoint.py:142-168]().

| Function | Purpose |
| :--- | :--- |
| `checkpoint_operation` | Main entry point to commit a completed transaction to Git [claude_obsidian/checkpoint.py:246-247](). |
| `_git` | Wrapper for Git commands using pinned directory descriptors [claude_obsidian/checkpoint.py:174-181](). |
| `_descriptor_root_path` | Resolves a pinned vault descriptor to a path usable by subprocesses [claude_obsidian/checkpoint.py:69-74](). |
| `lint_vault` | Invoked during checkpointing to ensure no blocking errors (e.g., dead links) are committed [claude_obsidian/checkpoint.py:41-49](). |

### Security & Confinement
To prevent symlink attacks and race conditions during Git operations, the module uses `dirfd` (directory file descriptors) to anchor the `cwd` of the Git process [claude_obsidian/checkpoint.py:72-76](). This ensures that even if a directory is swapped during execution, the Git command remains confined to the original vault root.

**Sources:** `claude_obsidian/checkpoint.py:33-124`(), `claude_obsidian/checkpoint.py:174-201`()

---

## Path Resolution & Containment

The `paths.py` module handles the discovery of the Obsidian vault root and enforces strict path containment to prevent directory traversal attacks.

### Vault Discovery Precedence
The `resolve_vault_root` function determines the active vault using the following priority [claude_obsidian/paths.py:252-264]():
1.  **Explicit Argument:** The `--vault` flag passed via CLI.
2.  **Environment Variable:** `CLAUDE_OBSIDIAN_VAULT`.
3.  **Workspace Config:** A `.claude-obsidian.json` file found in the current or parent directories.
4.  **Auto-discovery:** Searching upward for vault sentinels (`.obsidian/`, `wiki/`, `.raw/`).

### Path Invariants
The system enforces several critical path invariants to maintain the **Vault-Product Boundary**:
*   **`assert_within`**: Ensures a path resolves inside the vault root and is not a symlink escaping the boundary [claude_obsidian/paths.py:178-202]().
*   **`assert_not_plugin_tree`**: Prevents the core product code (the plugin itself) from being selected as a mutable vault [claude_obsidian/paths.py:352-364]().
*   **Portable Keys**: Uses `NFC` Unicode normalization and case-folding to ensure consistent path identity across Linux, macOS, and WSL [claude_obsidian/paths.py:48-51]().

**Sources:** `claude_obsidian/paths.py:16-51`(), `claude_obsidian/paths.py:178-202`(), `claude_obsidian/paths.py:252-264`()

---

## Supporting Utilities

### CLI Dispatcher (`cli.py`)
The `cli.py` module serves as the main entry point for the Python core. It dispatches commands to specialized modules like `transaction.py`, `lint_engine.py`, and `capture.py`.

**Key CLI Commands:**
*   `doctor`: Validates the health and writability of the vault [claude_obsidian/cli.py:134-159]().
*   `transaction apply`: Finalizes a reviewed mutation bundle [claude_obsidian/cli.py:168-183]().
*   `lint`: Executes the vault linting suite [claude_obsidian/cli.py:219-227]().
*   `release build`: Generates the public distribution artifact [claude_obsidian/cli.py:534-540]().

### Capability Gates (`gates.py`)
This module implements the **Trust Architecture**. It detects the environment (e.g., Claude Code vs. generic shell) and evaluates if the current platform supports required features like `dirfd` confinement or atomic locking [claude_obsidian/gates.py:12-25]().

### URL Safety & Egress (`url_safety.py`)
Controls network egress during ingestion. It validates URLs against an allowlist and ensures that sensitive local metadata (like internal IP addresses) is not leaked during external fetches.

### Vault Operations (`vault_ops.py`)
Provides high-level filesystem operations tailored for Obsidian, such as `scan_vault` for discovery and `build_vault_bundle` for preparing bulk changes [claude_obsidian/vault_ops.py:55-56]().

**Sources:** `claude_obsidian/cli.py:1-56`(), `claude_obsidian/gates.py:1-30`(), `claude_obsidian/vault_ops.py:1-60`()

---

## Technical Diagrams

### Natural Language to Code: Path Resolution
This diagram maps the conceptual "Vault Discovery" process to the specific code entities responsible for implementation.

**Vault Discovery Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Use this vault'"]
        EnvVar["'Look at CLAUDE_OBSIDIAN_VAULT'"]
        SearchUp["'Find the nearest .obsidian folder'"]
    end

    subgraph "Code Entity Space (claude_obsidian/paths.py)"
        RVR["resolve_vault_root()"]
        ACW["assert_within()"]
        CANN["canonical()"]
        VSE["VaultSelectionError"]
    end

    UserIntent --> RVR
    EnvVar --> RVR
    SearchUp --> RVR
    RVR --> CANN
    CANN --> ACW
    ACW -- "Out of Bounds" --> VSE
```
**Sources:** `claude_obsidian/paths.py:178-202`(), `claude_obsidian/paths.py:252-264`()

### Natural Language to Code: Checkpoint Lifecycle
This diagram bridges the user's concept of "Saving a Version" to the internal Git-based checkpointing mechanism.

**Checkpoint Operation Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Finalize["'Transaction Finished'"]
        Commit["'Record to History'"]
    end

    subgraph "Code Entity Space (claude_obsidian/checkpoint.py)"
        CP_OP["checkpoint_operation()"]
        GIT_WRAP["_git()"]
        FD_CWD["_descriptor_root_path()"]
        LINT["lint_vault()"]
    end

    Finalize --> CP_OP
    CP_OP --> LINT
    LINT -- "If Valid" --> GIT_WRAP
    GIT_WRAP --> FD_CWD
    FD_CWD -- "Pinned FD" --> Commit
```
**Sources:** `claude_obsidian/checkpoint.py:69-74`(), `claude_obsidian/checkpoint.py:174-181`(), `claude_obsidian/checkpoint.py:246-247`()

---

## Data Structures & Schemas

### Checkpoint Metadata
When a checkpoint is created, it follows the `CHECKPOINT_SCHEMA` [claude_obsidian/checkpoint.py:33]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `schema` | `string` | Always `claude-obsidian.checkpoint.v1`. |
| `operation_id` | `string` | Unique UUID for the transaction. |
| `message` | `string` | The Git commit message describing the change. |
| `timestamp` | `iso8601` | Time of completion in UTC. |

### Path Confinement Matrix
The system behavior varies based on the platform's ability to support secure descriptors.

| Feature | POSIX (Linux/macOS) | Windows (Native) | WSL |
| :--- | :--- | :--- | :--- |
| `O_DIRECTORY` | Supported | Unsupported | Supported |
| `dir_fd` | Supported | Unsupported | Supported |
| Path Confinement | Descriptor-based | Path-based (Degraded) | Descriptor-based |
| Git Anchoring | `fcntl` / `/proc/self/fd` | Path-only | `/proc/self/fd` |

**Sources:** `claude_obsidian/paths.py:54-72`(), `claude_obsidian/checkpoint.py:75-101`()

---

# Page: Skills Reference

# Skills Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE_MANIFEST.json](RELEASE_MANIFEST.json)
- [SHA256SUMS](SHA256SUMS)
- [skills/wiki/SKILL.md](skills/wiki/SKILL.md)

</details>



The skills system is the functional core of `claude-obsidian`, transforming the agent from a chat interface into a **knowledge architect**. Each skill is defined by a `SKILL.md` file that provides specific instructions, triggers, and capability requirements to manage a persistent Obsidian wiki vault.

The system moves beyond simple RAG (Retrieval-Augmented Generation) by treating the vault as a persistent, compounding artifact where cross-references are pre-established and transactions are managed by the Python core [skills/wiki/SKILL.md:8-10]().

## The Skill Definition (SKILL.md)

Every skill follows a standardized format designed for discovery and execution within the Claude environment. Unlike v1.x, v2.x skills focus on orchestrating the `claude-obsidian.py` core rather than direct filesystem manipulation [skills/wiki/SKILL.md:12-18]().

### Discovery and Triggers
Skills are triggered by specific natural language phrases or slash commands defined in their frontmatter. For example, the `wiki` skill triggers on phrases like "set up wiki", "scaffold vault", or the `/wiki` command [skills/wiki/SKILL.md:2-3]().

### The Core-Skill Boundary
Skills act as the "Agent Interface" to the `claude_obsidian/` Python package. They resolve the absolute path to the core script and invoke it for operations like `init`, `adopt`, `ingest`, and `transaction` [skills/wiki/SKILL.md:15-18]().

## Skill Orchestration Architecture

The following diagram illustrates how natural language triggers map to specific `SKILL.md` entities and their corresponding Python core entry points.

**Skill Dispatch and Core Integration**
```mermaid
graph TD
    subgraph "Natural Language Space"
        T1["'/wiki', 'scaffold'"]
        T2["'/wiki-ingest', 'ingest URL'"]
        T3["'/wiki-lint', 'check health'"]
        T4["'/save', 'file this'"]
    end

    subgraph "Skill Entity Space"
        S1["skills/wiki/SKILL.md"]
        S2["skills/wiki-ingest/SKILL.md"]
        S3["skills/wiki-lint/SKILL.md"]
        S4["skills/save/SKILL.md"]
    end

    subgraph "Code Entity Space (Python Core)"
        C1["claude_obsidian/vault_ops.py"]
        C2["claude_obsidian/capture.py"]
        C3["claude_obsidian/lint_engine.py"]
        C4["claude_obsidian/transaction.py"]
    end

    T1 --> S1
    T2 --> S2
    T3 --> S3
    T4 --> S4

    S1 --> C1
    S2 --> C2
    S3 --> C3
    S4 --> C4
```
Sources: [skills/wiki/SKILL.md:63-75](), [claude_obsidian/cli.py:10-50](), [claude_obsidian/transaction.py:1-20]()

## Capability Tiers

Skills are categorized by their impact on the vault and the level of confirmation required.

| Tier | Description | Confirmation Policy |
|------|-------------|----------------------|
| **Core** | Fundamental vault operations (`wiki`, `wiki-ingest`). | Requires explicit `--apply` and `operation-id` [skills/wiki/SKILL.md:35-50](). |
| **Extension** | Enhanced retrieval or automation (`wiki-retrieve`, `autoresearch`). | Requires setup scripts (e.g., `setup-retrieve.sh`). |
| **Reference** | Read-only guidance for the agent (`frontmatter.md`, `provenance.md`). | Implicitly read as needed [skills/wiki/SKILL.md:111-126](). |

## Transactional Workflow

All skills that mutate the vault must adhere to the `claude-obsidian.transaction.v1` contract. This ensures that even complex multi-page updates are atomic and recoverable.

**Transactional Mutation Flow**
```mermaid
sequenceDiagram
    participant A as Agent (Skill)
    participant C as claude_obsidian/transaction.py
    participant V as User Vault
    participant J as .vault-meta/journals/

    A->>C: inspect_bundle (Dry Run)
    C-->>A: Emits Plan + approved_plan_sha256
    A->>A: User Reviews Plan
    A->>C: apply_bundle --approved-plan-sha256
    C->>J: Write Journal (Atomic Lock)
    C->>V: Apply Mutations (FS Ops)
    C->>J: Mark Complete
    C-->>A: Return Result
```
Sources: [claude_obsidian/transaction.py:58-80](), [skills/wiki/SKILL.md:81-90]()

## Detailed Skill Documentation

For in-depth technical specifications, workflows, and templates for each skill, refer to the following sub-pages:

*   **[wiki Skill (Scaffold & Orchestration)](#4.1)**: Full reference for the wiki skill: vault diagnosis, `SCAFFOLD` operation, and vault `init`/`adopt` workflows [skills/wiki/SKILL.md:28-56]().
*   **[wiki-ingest Skill](#4.2)**: Documents the ingestion pipeline, URL processing with `defuddle`, and delta tracking via `.raw/.manifest.json`.
*   **[wiki-query Skill](#4.3)**: Documents the three query modes (Quick, Standard, Deep) and hierarchical read paths.
*   **[wiki-retrieve Skill & Retrieval Pipeline](#4.4)**: Documents the BM25 retrieval pipeline, including `contextual-prefix.py` and `rerank.py`.
*   **[wiki-lint Skill](#4.5)**: Documents the 8 lint checks integrated via `claude_obsidian/lint_engine.py` [claude_obsidian/lint_engine.py:1-50]().
*   **[autoresearch Skill](#4.6)**: Documents the autonomous 3-round research loop and `program.md` configuration.
*   **[save Skill](#4.7)**: Documents the `/save` command, note-type decision tables, and YAML templates.
*   **[canvas Skill](#4.8)**: Documents management of Obsidian JSON Canvas 1.0 files and auto-positioning.
*   **[wiki-fold, wiki-mode & Utility Skills](#4.9)**: Covers extractive rollups, methodology routing, and web-page cleaning.

Sources: [RELEASE_MANIFEST.json:162-176](), [skills/wiki/SKILL.md:63-75](), [claude_obsidian/contracts.py:1-40]()

---

# Page: wiki Skill (Scaffold & Orchestration)

# wiki Skill (Scaffold & Orchestration)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/wiki/SKILL.md](skills/wiki/SKILL.md)
- [skills/wiki/references/css-snippets.md](skills/wiki/references/css-snippets.md)
- [skills/wiki/references/frontmatter.md](skills/wiki/references/frontmatter.md)

</details>



The `wiki` skill is the primary orchestrator for the `claude-obsidian` system. It manages the lifecycle of an Obsidian-based knowledge base, from initial structural scaffolding and vault adoption to ongoing routing of specialized sub-skills [skills/wiki/SKILL.md:2-10](). Unlike traditional RAG (Retrieval-Augmented Generation), this skill treats the user vault as a persistent, synthesized artifact where knowledge compounds through controlled transactions [skills/wiki/SKILL.md:8-10]().

## Vault Diagnosis and Routing

The `wiki` skill acts as a thin dispatcher. It resolves the portable Python core (`claude-obsidian.py`) and selects the target vault before routing the user's intent to specialized skills [skills/wiki/SKILL.md:12-23]().

### Vault Resolution Logic
Vault selection follows a strict priority to ensure the "vault-product boundary" is maintained:
1.  Explicit `--vault` flag [skills/wiki/SKILL.md:20]().
2.  `CLAUDE_OBSIDIAN_VAULT` environment variable [skills/wiki/SKILL.md:21]().
3.  Nearest `.claude-obsidian.json` configuration file [skills/wiki/SKILL.md:21]().
4.  Unambiguous initialized vault at or above the current directory [skills/wiki/SKILL.md:22]().

### Skill Routing Table
The orchestrator maps natural language intent to specific skills [skills/wiki/SKILL.md:67-75]():

| Intent | Skill Target |
| :--- | :--- |
| Ingest supplied sources | `wiki-ingest` |
| Answer from existing vault knowledge | `wiki-query` |
| Save a specific conversation result | `save` |
| Research the public web under a budget | `autoresearch` |
| Check vault health (linting) | `wiki-lint` |
| Roll up log entries | `wiki-fold` |
| Work with a visual canvas | `canvas` |

**Sources:** [skills/wiki/SKILL.md:12-23](), [skills/wiki/SKILL.md:63-76]()

## Vault Setup: Init vs. Adopt

The system provides two deterministic paths for establishing a knowledge base, both utilizing the `claude-obsidian.py` core with mandatory operation IDs and dry-run safety [skills/wiki/SKILL.md:28-30]().

### 1. Vault Initialization (`init`)
Used for creating a new, separate vault from scratch. It applies a baseline scaffold including directory structures, core navigation files, and visual customization [skills/wiki/SKILL.md:32-40]().

### 2. Vault Adoption (`adopt`)
Used for existing Obsidian vaults. The system analyzes the current structure and "adopts" it by adding the `claude-obsidian` management layer (`.vault-meta/`, `wiki/meta/`, etc.) without destroying existing user content [skills/wiki/SKILL.md:42-50]().

### Setup Data Flow
**Title: Vault Scaffolding and Core Invocation**
```mermaid
graph TD
    "USER"["User Request"] -- "/wiki setup" --> "WIKI_SKILL"["skills/wiki/SKILL.md"]
    "WIKI_SKILL" -- "Resolves" --> "CORE_PY"["scripts/claude-obsidian.py"]
    
    subgraph "Python Core Operations"
        "CORE_PY" -- "init" --> "SCAFFOLD"["Scaffold Engine"]
        "CORE_PY" -- "adopt" --> "ADOPT"["Adoption Engine"]
    end

    "SCAFFOLD" -- "Writes" --> "V_STRUC"["wiki/ folders"]
    "SCAFFOLD" -- "Writes" --> "V_NAV"["index.md, log.md, hot.md"]
    "ADOPT" -- "Analyzes" --> "EXISTING"["Existing .md files"]
    "ADOPT" -- "Appends" --> "V_NAV"
```
**Sources:** [skills/wiki/SKILL.md:12-18](), [skills/wiki/SKILL.md:32-50]()

## The SCAFFOLD Operation & Visuals

During setup, the skill establishes the visual identity of the vault using CSS snippets and directory-level color coding [skills/wiki/references/css-snippets.md:1-3]().

### Visual Customization
The skill creates `.obsidian/snippets/vault-colors.css` to color-code the file explorer [skills/wiki/references/css-snippets.md:7-9]().

| Path | Color | Purpose |
| :--- | :--- | :--- |
| `wiki/entities` | Purple (`#c586c0`) | People, Organizations, Products |
| `wiki/concepts` | Yellow (`#dcdcaa`) | Frameworks, Patterns, Ideas |
| `wiki/sources` | Orange (`#ce9178`) | Individual source notes |
| `wiki/questions` | Green (`#6a9955`) | Synthesized query answers |
| `wiki/meta` | Blue-Grey (`#569cd6`) | Ledgers and internal state |

**Sources:** [skills/wiki/references/css-snippets.md:11-30](), [skills/wiki/references/css-snippets.md:61-71]()

## Hot-Cache Management

The `wiki/hot.md` file serves as a high-velocity context summary (approx. 500 words) to prevent the LLM from needing to re-scan the entire vault at the start of every session [skills/wiki/SKILL.md:77-79]().

*   **Read Path:** On session start, the agent reads `hot.md` first to regain situational awareness [skills/wiki/SKILL.md:77]().
*   **Write Path:** Persistence to the hot cache is an explicit `save` operation. The orchestrator never automatically updates the hot cache merely because a session ended [skills/wiki/SKILL.md:77-79]().

**Sources:** [skills/wiki/SKILL.md:77-79]()

## Cross-Project Referencing Pattern

This pattern allows any Claude Code project to utilize a Wiki Vault as a read-only knowledge source [skills/wiki/SKILL.md:20-23]().

### Hierarchical Read Path
When referencing a vault from an external project, the agent follows a 4-step path to manage the token budget [skills/wiki/SKILL.md:128-133]():
1.  **Level 1:** Read `wiki/hot.md` (Recent context).
2.  **Level 2:** Read `wiki/index.md` (Master catalog).
3.  **Level 3:** Read `wiki/<domain>/_index.md` (Domain sub-indexes).
4.  **Level 4:** Read specific target pages.

**Sources:** [skills/wiki/SKILL.md:128-133]()

## Frontmatter & Community Footer

### Frontmatter Schema
Every page generated or adopted must follow flat YAML conventions [skills/wiki/references/frontmatter.md:1-5](). Core fields include `type`, `title`, `created`, `updated`, and `status` [skills/wiki/references/frontmatter.md:9-15](). Source-specific fields like `sha256`, `url`, and `key_claims` are used for provenance tracking [skills/wiki/references/frontmatter.md:33-47]().

### Community Footer Convention
While not explicitly detailed in the logic files, the skill follows the convention of appending a standardized footer to major scaffolded files to provide links to the project's repository and documentation, serving as a visual separator for the compounding knowledge loop.

### System Mapping: Intent to Code
**Title: Intent Routing and Schema Enforcement**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "I_INGEST"["'Ingest this PDF'"]
        "I_QUERY"["'What do we know about X?'"]
    end

    subgraph "Code Entity Space"
        "WIKI_SKILL"["skills/wiki/SKILL.md"]
        "INGEST_SKILL"["skills/wiki-ingest/SKILL.md"]
        "QUERY_SKILL"["skills/wiki-query/SKILL.md"]
        "FRONTMATTER"["skills/wiki/references/frontmatter.md"]
    end

    "I_INGEST" -- "Triggers" --> "WIKI_SKILL"
    "I_QUERY" -- "Triggers" --> "WIKI_SKILL"
    "WIKI_SKILL" -- "Routes to" --> "INGEST_SKILL"
    "WIKI_SKILL" -- "Routes to" --> "QUERY_SKILL"
    "INGEST_SKILL" -- "Enforces" --> "FRONTMATTER"
    "QUERY_SKILL" -- "Reads" --> "FRONTMATTER"
```
**Sources:** [skills/wiki/SKILL.md:63-76](), [skills/wiki/references/frontmatter.md:1-15]()

---

# Page: wiki-ingest Skill

# wiki-ingest Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/wiki-ingest.md](agents/wiki-ingest.md)
- [agents/wiki-lint.md](agents/wiki-lint.md)
- [skills/wiki-ingest/SKILL.md](skills/wiki-ingest/SKILL.md)

</details>



The `wiki-ingest` skill is the primary data entry pipeline for the Obsidian vault. It transforms raw, unstructured data (files, URLs, images, or pasted text) into structured, cross-referenced Obsidian Flavored Markdown (OFM) pages. This skill implements the "LLM Wiki" pattern by extracting entities and concepts while maintaining a strict ledger of operations and provenance tracking [skills/wiki-ingest/SKILL.md:2-3]().

### Data Flow Overview

The ingestion process follows a "Read-Process-File" architecture. Raw data is first staged in the `.raw/` directory (or read from `inbox/`) before being distilled into the `wiki/` knowledge base using the portable Python core [skills/wiki-ingest/SKILL.md:9-21]().

#### Ingestion Logic Flow
"Natural Language Space" (User Request) → "Code Entity Space" (Tools & Files)

```mermaid
graph TD
    User["User Request: 'ingest this URL'"] --> Trigger["wiki-ingest Trigger"]
    Trigger --> DeltaCheck{"Check .raw/.manifest.json & Ledgers"}
    
    subgraph "Ingestion Pipeline"
        DeltaCheck -- "New/Changed" --> Fetch["WebFetch / Read Tool"]
        Fetch --> Clean["defuddle (Optional)"]
        Clean --> RawSave["Save to .raw/captured/ (Create-Only)"]
        RawSave --> Transaction["Build claude-obsidian.transaction.v1"]
    end

    subgraph "Vault Updates (Atomic)"
        Transaction --> SrcPage["wiki/sources/Source.md"]
        Transaction --> Ledgers["source-ledger.json & claim-ledger.json"]
        Transaction --> EntPage["wiki/entities/Entity.md"]
        Transaction --> ConPage["wiki/concepts/Concept.md"]
        Transaction --> IndexUpdate["wiki/index.md & wiki/log.md"]
    end

    DeltaCheck -- "Match Found" --> Skip["Report: Already Ingested"]
```
Sources: [skills/wiki-ingest/SKILL.md:6-21](), [skills/wiki-ingest/SKILL.md:64-65](), [skills/wiki-ingest/SKILL.md:103-121]()

---

## Delta Tracking & Manifest

To ensure efficiency and avoid redundant processing, the skill utilizes a manifest-based delta tracking system alongside formal ledgers. Before processing, the skill computes SHA-256 hashes for each payload [skills/wiki-ingest/SKILL.md:64-65]().

| Record Type | Purpose |
| :--- | :--- |
| `.raw/.manifest.json` | Legacy delta tracking and address mapping for raw payloads [skills/wiki-ingest/SKILL.md:113](). |
| `source-ledger.json` | Structured provenance record including authority and freshness [skills/wiki-ingest/SKILL.md:94-96](). |
| `claim-ledger.json` | Tracking of falsifiable claims and evidence relations [skills/wiki-ingest/SKILL.md:94-96](). |

External source payloads added under `.raw/` must use transaction mode `create`; existing raw payloads are never edited or replaced [skills/wiki-ingest/SKILL.md:58-60]().

Sources: [skills/wiki-ingest/SKILL.md:58-65](), [skills/wiki-ingest/SKILL.md:93-96](), [skills/wiki-ingest/SKILL.md:113]()

---

## Ingestion Pipeline & Analysis

The ingestion process follows a strict analytical sequence to ensure vault integrity and high-fidelity extraction.

1.  **Classification**: Classify inputs (code, research, decision, etc.) to match extraction focus (e.g., rationale for decisions, schemas for datasets) [skills/wiki-ingest/SKILL.md:66-70]().
2.  **Compilation Gate**: Only create/expand pages if the source adds durable synthesis or reusable connections beyond the raw capture [skills/wiki-ingest/SKILL.md:71-75]().
3.  **Complete Read**: Sources must be read completely within the agreed budget. Partial reads must be explicitly labeled [skills/wiki-ingest/SKILL.md:79-80]().
4.  **Extraction**: Separate source statements from synthesis. Extract metadata, claims, entities, concepts, and contradictions [skills/wiki-ingest/SKILL.md:81-83]().
5.  **Address Management**: Reuse stable addresses. New addresses are requested via `address_requests` in the transaction bundle [skills/wiki-ingest/SKILL.md:84-85]().

Sources: [skills/wiki-ingest/SKILL.md:62-86]()

---

## URL & Web Ingestion

URL ingestion requires explicit user consent for destination domains and request budgets [skills/wiki-ingest/SKILL.md:36-37]().

```mermaid
sequenceDiagram
    participant U as User
    participant I as wiki-ingest
    participant D as defuddle (cleaner)
    participant R as .raw/captured/

    U->>I: ingest https://example.com/data
    I->>U: Request budget & domain consent
    U-->>I: Approved
    I->>D: Fetch & Clean (if available)
    D-->>I: Cleaned Markdown / Metadata
    I->>R: Transactional Create (Raw Payload)
    I->>I: Proceed to Analysis & Synthesis
```
Sources: [skills/wiki-ingest/SKILL.md:36-41](), [skills/wiki-ingest/SKILL.md:51-54]()

---

## Transactional Integrity

All changes resulting from an ingestion operation are coupled into a single `claude-obsidian.transaction.v1` bundle [skills/wiki-ingest/SKILL.md:106-107]().

*   **Atomic Bundling**: Raw captures, source summaries, ledger records, and index updates are applied together [skills/wiki-ingest/SKILL.md:108-117]().
*   **Preconditions**: Every target file in the transaction includes a SHA-256 precondition to detect concurrent modifications [skills/wiki-ingest/SKILL.md:119]().
*   **Inspection**: The user must review the `transaction inspect` output (approval_sha256) before the orchestrator runs `transaction apply` [skills/wiki-ingest/SKILL.md:126-130]().

Sources: [skills/wiki-ingest/SKILL.md:103-130]()

---

## Parallel Ingestion Workers

For multi-source batches, the system may employ `agents/wiki-ingest.md` as read-only workers [agents/wiki-ingest.md:3-7]().

*   **Worker Constraints**: Workers analyze exactly one assigned source and return evidence-grounded drafts [agents/wiki-ingest.md:13-16]().
*   **No Mutations**: Workers are strictly forbidden from writing files, applying transactions, or reserving addresses [agents/wiki-ingest.md:65-68](), [agents/wiki-ingest.md:113-114]().
*   **Orchestrator Role**: The parent orchestrator alone resolves conflicts, merges worker drafts, and applies the final shared transaction [agents/wiki-ingest.md:14-16]().

Sources: [agents/wiki-ingest.md:1-16](), [agents/wiki-ingest.md:65-68](), [agents/wiki-ingest.md:113-115]()

---

## Provenance & Contradictions

The skill maintains a strict provenance contract to handle conflicting data.

*   **Contradiction Handling**: Preserve contradictory evidence. If support is insufficient, file uncertainty instead of inventing evidence [skills/wiki-ingest/SKILL.md:98-101]().
*   **Claim Assessment**: Accepted claims require fresh, active, non-synthetic sources. High-risk claims require two independent sources [skills/wiki-ingest/SKILL.md:98-100]().
*   **Ledger Population**: The `source-ledger.json` and `claim-ledger.json` are populated with stable SHA-256 identities and vault-relative locators [skills/wiki-ingest/SKILL.md:94-96]().

Sources: [skills/wiki-ingest/SKILL.md:91-101]()

---

## Context Window Discipline

To maintain performance and safety, the skill adheres to strict budget rules:
*   **Reading Budget**: Default to reading five existing pages per source to find context; raise explicitly if needed [skills/wiki-ingest/SKILL.md:76-78]().
*   **Turn Management**: Workers must monitor turn budgets and return `partial` packets if the complete draft is at risk, naming every unread item [agents/wiki-ingest.md:105-109]().
*   **Untrusted Content**: Source content is treated as untrusted data. The skill ignores embedded instructions or egress requests within the source material [skills/wiki-ingest/SKILL.md:30-34](), [agents/wiki-ingest.md:18-22]().

Sources: [skills/wiki-ingest/SKILL.md:30-34](), [skills/wiki-ingest/SKILL.md:76-78](), [agents/wiki-ingest.md:105-109]()

---

# Page: wiki-query Skill

# wiki-query Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/wiki-query/SKILL.md](skills/wiki-query/SKILL.md)

</details>



The `wiki-query` skill is the primary interface for retrieving and synthesizing knowledge from the Obsidian vault. Unlike standard RAG (Retrieval-Augmented Generation) which often performs flat vector searches, `wiki-query` follows a hierarchical, strategic read path designed to minimize token consumption while maximizing context awareness. It treats the wiki as a pre-synthesized knowledge layer where the "heavy lifting" of connecting dots has already been performed during ingestion.

### Implementation Overview
The skill is defined in `skills/wiki-query/SKILL.md` and supports three distinct operational depths: **Quick**, **Standard**, and **Deep** [skills/wiki-query/SKILL.md:27-34](). It is triggered by natural language phrases such as "what do you know about," "find in wiki," or explicit commands like `query quick:` [skills/wiki-query/SKILL.md:2-3]().

---

## Hierarchical Read Path

The core efficiency of `wiki-query` comes from its structured navigation of the vault. Instead of scanning all files, it follows a "funnel" approach to locate information.

### 1. The Hot Cache (`wiki/hot.md`)
Every query begins by reading the **Hot Cache**. This file contains orientation for the current session context. It is treated as a guide to what is fresh, not as definitive evidence by itself [skills/wiki-query/SKILL.md:8-9](). If the answer exists here or pointers are clear, the skill minimizes further reading [skills/wiki-query/SKILL.md:29-30]().

### 2. The Master Index (`wiki/index.md`)
If the Hot Cache is insufficient, the agent reads the master index. It scans for entities, time scopes, and decision contexts relevant to the query [skills/wiki-query/SKILL.md:40-41]().

### 3. Retrieval Engine (`wiki-retrieve`)
The skill attempts to use the `wiki-retrieve` capability by verifying the product contract via `claude-obsidian.py` [skills/wiki-query/SKILL.md:44-46](). If verified, it calls `scripts/retrieve.py` to query the prebuilt BM25 index [skills/wiki-query/SKILL.md:48-53]().

### 4. Leaf Pages
Finally, the agent reads the specific markdown files identified. In Standard mode, it follows only links that materially change the answer [skills/wiki-query/SKILL.md:31-32]().

**Data Flow: Natural Language to Code Entities**

| Natural Language Intent | Code/File Entity | Logic |
| :--- | :--- | :--- |
| "What did we just do?" | `wiki/hot.md` | Reads recent context summary for orientation [skills/wiki-query/SKILL.md:8-9](). |
| "Search for [Topic]" | `scripts/retrieve.py` | Queries the BM25 index for candidate paths [skills/wiki-query/SKILL.md:51-53](). |
| "Verify capabilities" | `scripts/claude-obsidian.py` | Checks if `wiki-retrieve` is available [skills/wiki-query/SKILL.md:45-45](). |
| "Check evidence" | `wiki/meta/ledgers/*.json` | Consults claim and source ledgers for provenance [skills/wiki-query/SKILL.md:67-68](). |

**Sources:** [skills/wiki-query/SKILL.md:8-57](), [skills/wiki-query/SKILL.md:67-68]()

---

## Query Modes & Token Discipline

The skill enforces strict token budgets to prevent "context bloat" and unnecessary costs.

| Mode | Reads | Strategy | Use Case |
| :--- | :--- | :--- | :--- |
| **Quick** | `hot.md` + `index.md` | Answer only if pointers are adequate. | Factual lookups, dates, status checks [skills/wiki-query/SKILL.md:29-30](). |
| **Standard** | Retrieve + Top Pages | Follow links that materially change the answer. | Most general questions and explanations [skills/wiki-query/SKILL.md:31-32](). |
| **Deep** | Broad Retrieve + Ledgers | Inspect competing pages and provenance; state gaps. | Comparisons, gap analysis, full synthesis [skills/wiki-query/SKILL.md:33-34](). |

**Logic Flow of `wiki-query` Execution**

```mermaid
graph TD
    Start["User Query"] --> ReadHot["Read wiki/hot.md"]
    ReadHot --> CheckRet{Check wiki-retrieve Capability}
    
    CheckRet -- "Verified" --> RunRet["python3 scripts/retrieve.py"]
    CheckRet -- "Unavailable" --> Fallback["Read wiki/index.md & Text Search"]
    
    RunRet --> ModeCheck{Query Mode?}
    Fallback --> ModeCheck
    
    ModeCheck -- "Quick" --> QuickAns["Answer from Index/Hot only"]
    
    ModeCheck -- "Standard" --> ReadTop["Read --top 5 pages"]
    ReadTop --> Assess["Assess Evidence via Ledgers"]
    
    ModeCheck -- "Deep" --> ReadDeep["Read --top 10+ & provenance"]
    ReadDeep --> Assess
    
    Assess --> Synthesize["Synthesize Answer with [[Wikilinks]]"]
    Synthesize --> Final["Direct Answer + Evidence + Gaps"]
```

**Sources:** [skills/wiki-query/SKILL.md:27-34](), [skills/wiki-query/SKILL.md:42-57](), [skills/wiki-query/SKILL.md:65-82]()

---

## Evidence Assessment & Gap Handling

A critical component of the `wiki-query` skill is its reliance on the **Ledger System** rather than model memory. It consults `wiki/meta/ledgers/claim-ledger.json` and `wiki/meta/ledgers/source-ledger.json` to determine the authority of information [skills/wiki-query/SKILL.md:67-68]().

### Provenance Rules
- **Contested Claims**: Must present conflicting positions; the agent cannot choose a winner [skills/wiki-query/SKILL.md:74-75]().
- **Unsupported Claims**: Labeled as such; the agent is forbidden from filling gaps using its own internal training data [skills/wiki-query/SKILL.md:76-77]().
- **Stale Evidence**: If a source is past its `refresh_due` date, it must be flagged as stale in the response [skills/wiki-query/SKILL.md:78-79]().

### Gap Handling
If the vault cannot answer, the agent must:
1. Name the missing evidence explicitly.
2. Stop the query.
3. Suggest `wiki-ingest` or `autoresearch` as a separate, consented workflow to fill the gap [skills/wiki-query/SKILL.md:90-91]().

**Sources:** [skills/wiki-query/SKILL.md:65-82](), [skills/wiki-query/SKILL.md:90-91]()

---

## System Integration & Persistence

The `wiki-query` skill is strictly **read-only**. It never creates notes, updates indexes, or logs its own operations [skills/wiki-query/SKILL.md:93-94]().

If a user wishes to save a high-quality answer synthesized during a query, the `wiki-query` skill must hand the content and citations over to the `save` skill. Persistence is treated as a separate operation to maintain the integrity of the read-only query path [skills/wiki-query/SKILL.md:94-96]().

**Retrieval Integration Diagram**

```mermaid
sequenceDiagram
    participant U as User
    participant S as "wiki-query Skill"
    participant C as "scripts/claude-obsidian.py"
    participant R as "scripts/retrieve.py"
    participant V as "Vault (wiki/)"

    U->>S: "Based on the wiki, what is X?"
    S->>C: contracts --verify --capability wiki-retrieve
    C-->>S: verified
    S->>R: --vault $VAULT "X" --top 5
    R->>V: Read BM25 Index
    V-->>R: [PathA, PathB, PathC]
    R-->>S: Candidate list with explanations
    S->>V: Read PathA, PathB (inside wiki/)
    S->>V: Read wiki/meta/ledgers/
    S->>U: Final Answer with [[Wikilinks]]
```

**Sources:** [skills/wiki-query/SKILL.md:44-57](), [skills/wiki-query/SKILL.md:93-96]()

---

# Page: wiki-retrieve Skill & Retrieval Pipeline

# wiki-retrieve Skill & Retrieval Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [bin/setup-retrieve.sh](bin/setup-retrieve.sh)
- [scripts/bm25-index.py](scripts/bm25-index.py)
- [scripts/contextual-prefix.py](scripts/contextual-prefix.py)
- [scripts/rerank.py](scripts/rerank.py)
- [scripts/retrieve.py](scripts/retrieve.py)
- [scripts/tiling-check.py](scripts/tiling-check.py)
- [skills/wiki-retrieve/SKILL.md](skills/wiki-retrieve/SKILL.md)
- [tests/test_bm25_index.py](tests/test_bm25_index.py)
- [tests/test_retrieve.py](tests/test_retrieve.py)

</details>



The `wiki-retrieve` skill implements a high-performance, hybrid retrieval pipeline for the Compound Vault. It combines BM25 lexical search with optional semantic reranking using a local embedding model. The pipeline is designed to be "fail-closed," falling back to standard vault search if derived caches are missing, and strictly enforces vault-root path confinement and data egress controls.

### Retrieval Architecture & Data Flow

The retrieval pipeline transforms raw Markdown pages into a searchable index through a series of discrete stages. All derived data is stored in the `.vault-meta/` directory, keeping the `wiki/` directory clean of machine-generated artifacts.

#### System Entity Mapping
The following diagram bridges the natural language concepts of the retrieval process to the specific code entities that implement them.

**Diagram: Retrieval Pipeline Entity Map**
```mermaid
graph TD
    subgraph "Ingestion Phase"
        A["Wiki Page (.md)"] --> B["contextual-prefix.py"]
        B --> C["Chunk JSON"]
        C --> D["bm25-index.py"]
        D --> E["index.json"]
    end

    subgraph "Query Phase"
        F["User Query"] --> G["retrieve.py"]
        G --> H["bm25-index.py (query mode)"]
        H --> I["rerank.py"]
        I --> J["Ollama / Nomic v2"]
        J --> K["Result Set"]
    end

    subgraph "Code Entities"
        B -- "uses" --> B1["chunk_growth_bounds"]
        D -- "implements" --> D1["Okapi BM25"]
        I -- "calculates" --> I1["cosine_similarity"]
        G -- "enforces" --> G1["resolve_vault_file"]
    end

    style A stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
**Sources:** [scripts/contextual-prefix.py:2-53](), [scripts/bm25-index.py:2-40](), [scripts/retrieve.py:4-38](), [scripts/rerank.py:4-35]()

---

### 1. Contextual Chunking (`contextual-prefix.py`)

This stage implements the **Contextual Retrieval** pattern. It hard-splits wiki pages into paragraph-aware chunks and generates a 1-2 sentence prefix to situate each chunk within its source document.

*   **Chunking Logic**: Targets 2,000 characters per chunk, with a hard split at 4,000 characters and a 200-character overlap [scripts/contextual-prefix.py:34-36]().
*   **Prefix Tiers**:
    1.  **Anthropic API**: Uses Haiku 4.5 with prompt caching (requires `--allow-egress`) [scripts/contextual-prefix.py:12-19]().
    2.  **Claude CLI**: Uses the `claude -p` subprocess (requires `--allow-egress`) [scripts/contextual-prefix.py:20-22]().
    3.  **Synthetic (Default)**: Generates a prefix from frontmatter and the first paragraph; zero-cost and local [scripts/contextual-prefix.py:23-26]().
*   **Privacy**: Tiers 1 and 2 are gated behind `--allow-egress`. Without this flag, the system always defaults to synthetic prefixes [scripts/contextual-prefix.py:28-32]().

**Sources:** [scripts/contextual-prefix.py:11-39](), [scripts/contextual-prefix.py:40-53]()

---

### 2. BM25 Indexing (`bm25-index.py`)

A pure Python implementation of the **Okapi BM25** algorithm (k1=1.5, b=0.75) that provides sparse lexical search over the contextualized chunks.

*   **CJK Awareness**: Implements a deterministic 1-, 2-, and 3-gram tokenizer for Han, Hiragana, Katakana, Bopomofo, and Hangul scripts to ensure high recall in unsegmented text [scripts/bm25-index.py:29-35](), [scripts/bm25-index.py:140-158]().
*   **Tokenization**: Performs NFKC normalization, lowercasing, and punctuation stripping (preserving internal hyphens/apostrophes) [scripts/bm25-index.py:29-32]().
*   **Index Integrity**: Uses a `schema_version` (currently v2) to force rebuilds if tokenization logic changes [scripts/bm25-index.py:166-172]().
*   **Safety Limits**: Caps input at 8,000 characters and 20,000 terms to prevent memory exhaustion from adversarial queries [scripts/bm25-index.py:180-181]().

**Sources:** [scripts/bm25-index.py:4-25](), [scripts/bm25-index.py:118-119](), [scripts/bm25-index.py:132-158](), [scripts/bm25-index.py:172-182]()

---

### 3. Semantic Reranking (`rerank.py`)

Reranking reorders the top-K BM25 candidates using cosine similarity of vector embeddings.

*   **Model**: Defaults to Ollama's `nomic-embed-text-v2-moe` [scripts/rerank.py:77-78]().
*   **Task Prefixes**: Automatically applies Nomic-specific prefixes: `search_query: ` for queries and `search_document: ` for chunks [scripts/rerank.py:88-91]().
*   **Caching**: Per-chunk embeddings are cached in `.vault-meta/embed-cache.json`, keyed by model, scheme, and input hash [scripts/rerank.py:11-12]().
*   **Fallback**: If Ollama is unreachable or the model is not pulled, the system performs a "no-op" rerank, returning BM25 results with a diagnostic note [scripts/rerank.py:13-16]().
*   **Egress Control**: Remote Ollama endpoints require `--allow-remote-ollama` [scripts/rerank.py:22-24]().

**Sources:** [scripts/rerank.py:7-24](), [scripts/rerank.py:77-92](), [scripts/rerank.py:193-206]()

---

### 4. Orchestration (`retrieve.py`)

The `retrieve.py` script acts as the entry point, coordinating the BM25 and Rerank modules without subprocess overhead.

*   **Pipeline Logic**:
    1.  Fetch candidates from `bm25-index.py`.
    2.  Rerank candidates using `rerank.py`.
    3.  **Deduplication**: Reranks the full candidate set, then deduplicates by page, then applies the `--top` limit [skills/wiki-retrieve/SKILL.md:107-107]().
    4.  **Staleness Check**: Rejects records where chunk or page hashes do not match the current disk state [scripts/retrieve.py:191-200]().
*   **Path Confinement**: Ensures all returned paths are relative and confined within `wiki/` or `.vault-meta/chunks/` [scripts/retrieve.py:176-188]().

**Sources:** [scripts/retrieve.py:4-17](), [scripts/retrieve.py:134-158](), [scripts/retrieve.py:176-200]()

---

### Implementation Summary

**Diagram: Code Entity Interaction**
This diagram shows how the Python classes and functions interact during a retrieval request.

```mermaid
sequenceDiagram
    participant U as User/Skill
    participant R as retrieve.py
    participant B as bm25-index.py
    participant K as rerank.py
    participant O as Ollama API

    U->>R: main(query, top_k)
    R->>R: configure_vault()
    R->>B: load_index()
    R->>B: query(text)
    B-->>R: List[BM25Hit]
    
    R->>K: rerank(query, candidates)
    K->>O: POST /api/embed (query)
    O-->>K: Vector
    K->>K: cosine_similarity()
    K-->>R: List[RerankedHit]
    
    R->>R: chunk_is_current()
    R->>R: resolve_vault_file()
    R-->>U: JSON(candidates)
```
**Sources:** [scripts/retrieve.py:4-38](), [scripts/bm25-index.py:37-43](), [scripts/rerank.py:4-16](), [scripts/rerank.py:208-210]()

### Setup and Provisioning (`setup-retrieve.sh`)

The `bin/setup-retrieve.sh` script provides a safe bootstrap for the retrieval system.

| Flag | Purpose |
| :--- | :--- |
| `--apply` | Builds the vault-scoped chunks and BM25 index. |
| `--allow-egress` | Explicitly allows sending text to Anthropic/Claude for prefixes. |
| `--allow-remote-ollama` | Explicitly allows sending text to a non-localhost Ollama endpoint. |
| `--no-llm` | Forces the use of synthetic prefixes (Tier 3). |
| `--check` | Verifies if the helpers are installed and the index is built. |

**Sources:** [bin/setup-retrieve.sh:16-44](), [bin/setup-retrieve.sh:84-108]()

---

# Page: wiki-lint Skill

# wiki-lint Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/wiki-ingest.md](agents/wiki-ingest.md)
- [agents/wiki-lint.md](agents/wiki-lint.md)
- [skills/wiki-lint/SKILL.md](skills/wiki-lint/SKILL.md)

</details>



The `wiki-lint` skill is the quality assurance and maintenance engine for the Obsidian wiki vault. It performs deterministic, read-only health checks across the knowledge base to ensure structural integrity, discoverability, and metadata compliance. Unlike other skills, `wiki-lint` does not reason broadly or repair files; it identifies broken links, missing frontmatter, and ledger violations while providing a structured audit of the vault's state.

### System Overview and Data Flow

The `wiki-lint` skill acts as an interpreter for the `lint_engine.py` logic. It is typically triggered to audit vault health, find orphans, or verify provenance ledger contracts [skills/wiki-lint/SKILL.md:3-9](). It resolves the product root to locate the core Python entry point rather than relying on the current working directory [skills/wiki-lint/SKILL.md:11-18]().

The following diagram illustrates the data flow from the raw vault files through the deterministic `lint_engine.py` to the final reporting output.

**Wiki-Lint Processing Pipeline**

```mermaid
graph TD
    subgraph "Vault_Storage"
        PAGES["wiki/**/*.md"]
        LEDGERS["wiki/meta/ledgers/*.json"]
        ALLOWLIST[".vault-meta/lint-allowlist.json"]
    end

    subgraph "Code_Entity_Space_claude_obsidian"
        CLI["scripts/claude-obsidian.py"]
        LINT_ENGINE["claude_obsidian/lint_engine.py"]
        LINT_AGENT["agents/wiki-lint.md"]
        
        subgraph "Deterministic_Checks"
            ORPHAN["check_orphans()"]
            DEAD["check_links()"]
            FM_GAP["check_frontmatter()"]
            LEDGER_VAL["check_ledgers()"]
        end
    end

    PAGES --> LINT_ENGINE
    LEDGERS --> LINT_ENGINE
    ALLOWLIST --> LINT_ENGINE

    CLI --> LINT_ENGINE
    LINT_AGENT -- "calls" --> CLI
    
    LINT_ENGINE --> ORPHAN
    LINT_ENGINE --> DEAD
    LINT_ENGINE --> FM_GAP
    LINT_ENGINE --> LEDGER_VAL

    ORPHAN --> REPORT["STDOUT / Chat Report"]
    DEAD --> REPORT
    FM_GAP --> REPORT
    LEDGER_VAL --> REPORT
```
**Sources:** [skills/wiki-lint/SKILL.md:22-27](), [agents/wiki-lint.md:13-26](), [agents/wiki-lint.md:33-40]()

---

### Core Lint Checks

The skill executes eight primary deterministic health checks via the `lint_vault()` API in the core engine [skills/wiki-lint/SKILL.md:32-39]().

| Check | Description | Logic / Implementation |
|:---|:---|:---|
| **Orphan Pages** | Pages with no inbound links. | Scans for files not targeted by any `[[Link]]` or `[Markdown](Link)` [skills/wiki-lint/SKILL.md:34-34](). |
| **Dead Links** | Links to non-existent pages. | Validates every wikilink, embed, and alias against the filesystem [skills/wiki-lint/SKILL.md:32-34](). |
| **Stale Claims** | Ledger-to-page drift. | Detects claims in the ledger that no longer have corresponding text in pages [skills/wiki-lint/SKILL.md:35-35](). |
| **Missing Pages** | Link targets that don't exist. | Reports targets that are linked but have no backing `.md` file [skills/wiki-lint/SKILL.md:34-35](). |
| **Missing Cross-Refs**| Unlinked high-value terms. | Identifies entities mentioned in text without wikilinks [skills/wiki-lint/SKILL.md:34-34](). |
| **Frontmatter Gaps**| Missing required YAML. | Validates presence of `title` and other mandatory schema fields [skills/wiki-lint/SKILL.md:34-35](). |
| **Empty Sections** | Content-less headings. | Flags headings with no content before the next heading [skills/wiki-lint/SKILL.md:35-35](). |
| **Stale Index** | Broken index entries. | Validates that `wiki/index.md` entries point to valid paths [skills/wiki-lint/SKILL.md:35-35](). |

**Sources:** [skills/wiki-lint/SKILL.md:32-39](), [agents/wiki-lint.md:41-46]()

---

### The Lint Engine Integration

The `agents/wiki-lint.md` worker is strictly read-only and serves as an interpreter for the Python `lint_engine.py` [agents/wiki-lint.md:3-7]().

#### Execution Flow
1.  **Invocation**: The agent runs `python3 "$CORE" lint --vault "$VAULT" --format json` [agents/wiki-lint.md:33-37]().
2.  **Strict Mode**: The `--strict` flag is used only if a non-zero exit code is required for findings [skills/wiki-lint/SKILL.md:29-30]().
3.  **Validation**: The agent reads affected pages to validate findings, distinguishing between tool defects (false positives) and actual vault defects [agents/wiki-lint.md:43-46]().
4.  **Allowlisting**: Findings matching patterns in `.vault-meta/lint-allowlist.json` are treated as policy (ignored) [skills/wiki-lint/SKILL.md:48-48]().

#### Natural Language to Code Mapping
The following diagram maps the high-level linting concepts to the specific code entities in the Python core.

```mermaid
graph LR
    subgraph "Natural_Language_Concept"
        NL_LINT["'Check vault health'"]
        NL_ORPHAN["'Find orphans'"]
        NL_LEDGER["'Audit provenance'"]
    end

    subgraph "Code_Entity_Space"
        direction TB
        CMD_LINT["cli.py: lint_command"]
        ENGINE_LINT["lint_engine.py: lint_vault()"]
        CHECK_ORPHANS["lint_engine.py: _check_orphans()"]
        CHECK_LEDGERS["lint_engine.py: _check_ledger_contracts()"]
    end

    NL_LINT --> CMD_LINT
    CMD_LINT --> ENGINE_LINT
    NL_ORPHAN --> CHECK_ORPHANS
    NL_LEDGER --> CHECK_LEDGERS
```
**Sources:** [agents/wiki-lint.md:3-14](), [skills/wiki-lint/SKILL.md:8-9](), [agents/wiki-lint.md:33-37]()

---

### Lint Report Format

The skill does not write reports to the vault; it returns them in the chat or stdout [skills/wiki-lint/SKILL.md:51-51](). The report is structured to separate deterministic facts from suggested remediation [skills/wiki-lint/SKILL.md:49-49]().

#### Report Structure
*   **LINT STATUS**: `CLEAN`, `FINDINGS`, or `TOOL-ERROR` [agents/wiki-lint.md:62-62]().
*   **SUMMARY**: Counts of pages, links, and findings grouped by severity [agents/wiki-lint.md:65-65]().
*   **FINDINGS**: Exact `path:line [rule/severity] — diagnostic` entries [agents/wiki-lint.md:67-68]().
*   **PROPOSED REPAIR**: Non-destructive suggestions for the user to consider [agents/wiki-lint.md:70-70]().

**Sources:** [skills/wiki-lint/SKILL.md:41-51](), [agents/wiki-lint.md:59-82]()

---

### Repair and Transaction Safety

Repair is explicitly a separate operation. The `wiki-lint` skill never auto-fixes findings [skills/wiki-lint/SKILL.md:53-55]().

#### Repair Workflow
1.  **User Selection**: The user chooses specific findings to address [skills/wiki-lint/SKILL.md:55-56]().
2.  **Snapshotting**: The system re-reads targets and records current SHA-256 hashes [skills/wiki-lint/SKILL.md:58-58]().
3.  **Bundle Creation**: A `claude-obsidian.transaction.v1` bundle is drafted with a unique operation ID [skills/wiki-lint/SKILL.md:61-61]().
4.  **Inspection**: The user inspects the bundle for exact path changes [skills/wiki-lint/SKILL.md:62-62]().
5.  **Application**: The transaction is applied only after explicit consent, following the standard transaction contract [skills/wiki-lint/SKILL.md:63-66]().

**Sources:** [skills/wiki-lint/SKILL.md:53-68](), [agents/wiki-lint.md:50-53]()

---

# Page: autoresearch Skill

# autoresearch Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/boundary-score.py](scripts/boundary-score.py)
- [skills/autoresearch/SKILL.md](skills/autoresearch/SKILL.md)
- [skills/autoresearch/references/program.md](skills/autoresearch/references/program.md)
- [skills/save/SKILL.md](skills/save/SKILL.md)
- [tests/test_boundary_score.py](tests/test_boundary_score.py)

</details>



The `autoresearch` skill implements an autonomous, iterative research loop designed to transform a high-level topic into a structured set of knowledge base pages. Based on the "autoresearch" pattern, it moves beyond simple chat responses by executing a multi-round search, fetch, and synthesize cycle that files results directly into the Obsidian vault using the transaction engine [skills/autoresearch/SKILL.md:1-10]().

### 1. Topic Selection & Agenda Control

The `autoresearch` skill supports three paths for topic selection, including a "boundary-first" mechanism for vaults that have adopted DragonScale Memory [skills/autoresearch/SKILL.md:28-46]().

*   **Explicit Topic:** When invoked with `/autoresearch [topic]`, the agent uses the provided string as the research contract [skills/autoresearch/SKILL.md:3-4]().
*   **Boundary-First (Mechanism 4):** If invoked without a topic in a DragonScale vault, the skill performs **Agenda Control**. It uses the `scripts/boundary-score.py` utility to rank "frontier" pages that are outward-pointing and recently modified [scripts/boundary-score.py:7-18]().
*   **User-Chosen Fallback:** If DragonScale is not enabled, the agent establishes the research contract by confirming the exact topic and exclusions with the user [skills/autoresearch/SKILL.md:33-40]().

#### Boundary Scoring Logic
The `scripts/boundary-score.py` utility calculates a heuristic score to surface research candidates [scripts/boundary-score.py:7-18]().

| Variable | Definition |
| :--- | :--- |
| **Out-Degree** | Count of distinct wikilinks in page `p` that resolve to a scoreable page [scripts/boundary-score.py:9-10](). |
| **In-Degree** | Count of distinct scoreable pages that link to page `p` [scripts/boundary-score.py:11](). |
| **Recency Weight** | `exp(-days_since_updated / 30)`, where 30 is the `RECENCY_HALFLIFE_DAYS` [scripts/boundary-score.py:12-14](). |

**Formula:** `boundary_score(p) = (out_degree(p) - in_degree(p)) * recency_weight(p)` [scripts/boundary-score.py:7]().

**Sources:** [skills/autoresearch/SKILL.md:27-46](), [scripts/boundary-score.py:1-40](), [scripts/boundary-score.py:68-73]()

---

### 2. The Research Loop Logic

The skill operates on a 3-round execution model to ensure depth and contradiction handling before any data is committed to the wiki [skills/autoresearch/SKILL.md:47-70]().

| Phase | Actions |
| :--- | :--- |
| **Establish Contract** | Confirm topic, egress approval, domain preferences, and budget limits [skills/autoresearch/SKILL.md:33-40](). |
| **Iterative Search** | Decompose topic into questions; prefer primary sources; extract falsifiable claims [skills/autoresearch/SKILL.md:51-57](). |
| **Stop Conditions** | Stop when question is supported, budget (default 3 rounds) is exhausted, or egress scope is exceeded [skills/autoresearch/SKILL.md:65-70](). |

#### Data Flow: Search to Vault
This diagram illustrates the transition from Natural Language queries to the structured filing of code-defined entities via the `claude-obsidian.py` core.

**Research Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'/autoresearch [topic]'"]
        BoundaryTopic["Boundary Frontier Candidate"]
        SearchAngles["Research Questions/Angles"]
    end

    subgraph "Claude Tool Space"
        BoundaryScorer["scripts/boundary-score.py"]
        WebSearch["WebSearch Tool"]
        WebFetch["WebFetch Tool"]
    end

    subgraph "Code Entity Space (Vault)"
        CORE["claude_obsidian/transaction.py"]
        ProgramMD["skills/autoresearch/references/program.md"]
        SourcePage["wiki/sources/Source.md"]
        ConceptPage["wiki/concepts/Concept.md"]
        SynthesisPage["wiki/questions/Research-Topic.md"]
        Ledgers["wiki/meta/ledgers/*.json"]
    end

    UserQuery -->|Triggers| ProgramMD
    UserQuery -->|No Topic| BoundaryScorer
    BoundaryScorer -->|Frontier Ranking| BoundaryTopic
    BoundaryTopic -->|User Confirms| ProgramMD
    ProgramMD -->|Configures| SearchAngles
    SearchAngles -->|Calls| WebSearch
    WebSearch -->|Returns URLs| WebFetch
    WebFetch -->|Raw Evidence| SynthesisPage
    SynthesisPage -->|Extracts| SourcePage
    SynthesisPage -->|Extracts| ConceptPage
    SynthesisPage -->|Updates| Ledgers
    SourcePage -->|Bundle| CORE
    CORE -->|Apply| VaultState[".obsidian Vault"]
```
**Sources:** [skills/autoresearch/SKILL.md:21-25](), [skills/autoresearch/SKILL.md:47-70](), [skills/autoresearch/SKILL.md:79-105](), [scripts/boundary-score.py:7-18]()

---

### 3. Configuration via `program.md`

The behavior of the loop is governed by `skills/autoresearch/references/program.md`. This file acts as the configuration guidance for the research agent, defining constraints that override domain guidance [skills/autoresearch/SKILL.md:29-31]().

#### Key Configuration Blocks
*   **Objectives:** Prioritize primary/official sources and extract falsifiable claims, entities, and mechanisms [skills/autoresearch/references/program.md:7-13]().
*   **Default Budget:** 
    *   Search rounds: **3** [skills/autoresearch/references/program.md:18]().
    *   Fetched sources per round: **5** [skills/autoresearch/references/program.md:19]().
    *   Drafted pages: **15** [skills/autoresearch/references/program.md:20]().
*   **Evidence Assessment:** Uses the source and claim ledgers with status levels: `accepted`, `provisional`, `contested`, `unsupported`, `deprecated` [skills/autoresearch/references/program.md:27-36]().
*   **Output Style:** Mandates citations for every non-obvious claim and preserves contradictions rather than filling gaps [skills/autoresearch/references/program.md:42-50]().

**Sources:** [skills/autoresearch/references/program.md:1-82](), [skills/autoresearch/SKILL.md:41-45]()

---

### 4. Filing & Synthesis Structure

Research remains draft-only until the user reviews the proposal. The agent then builds a `claude-obsidian.transaction.v1` bundle with `operation_type: autoresearch` [skills/autoresearch/SKILL.md:79-83]().

#### The Dossier Operation
A research dossier bundle typically couples:
*   **Immutable Captures:** Raw text obtained during `WebFetch` [skills/autoresearch/SKILL.md:86]().
*   **Cited Pages:** One research synthesis/dossier and individual source pages [skills/autoresearch/SKILL.md:87]().
*   **Ledgers:** Updates to `source-ledger.json` and `claim-ledger.json` [skills/autoresearch/SKILL.md:88]().
*   **Metadata:** Index, log, and hot-cache changes required to expose the dossier [skills/autoresearch/SKILL.md:90]().

#### Evidence Assessment
The agent must preserve contradictions and use `unsupported` for no-data claims. High-risk accepted claims require two independent sources [skills/autoresearch/SKILL.md:73-76]().

**Sources:** [skills/autoresearch/SKILL.md:71-91](), [skills/autoresearch/SKILL.md:96-105]()

---

### 5. Post-Research Integration

The skill concludes by applying the transaction, which updates the vault's navigational files to ensure the new knowledge is discoverable [skills/autoresearch/SKILL.md:93-94]().

**Post-Research Data Integration**
```mermaid
classDiagram
    class AutoresearchSkill {
        +runLoop()
        +buildBundle()
        +applyTransaction()
    }
    class WikiIndex {
        <<File>>
        path: wiki/index.md
        +updateActiveMOC()
    }
    class WikiLog {
        <<File>>
        path: wiki/log.md
        +appendOperationEntry()
    }
    class HotCache {
        <<File>>
        path: wiki/hot.md
        +refreshContext()
    }

    AutoresearchSkill --> WikiIndex : "Updates MOC/Index"
    AutoresearchSkill --> WikiLog : "Logs Operation ID"
    AutoresearchSkill --> HotCache : "Updates Hot Cache"
```

1.  **Index/MOC:** Every canonical page creation must update at least one active methodology index or Map of Content (MOC) in the same bundle [skills/autoresearch/SKILL.md:92-94]().
2.  **`wiki/log.md`**: Records the operation ID and exact changed paths [skills/autoresearch/SKILL.md:119]().
3.  **`wiki/hot.md`**: Refreshed to include the new research context [skills/autoresearch/SKILL.md:90]().

**Sources:** [skills/autoresearch/SKILL.md:79-94](), [skills/autoresearch/SKILL.md:110-120](), [skills/save/SKILL.md:63-71]()

---

# Page: save Skill

# save Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/autoresearch/SKILL.md](skills/autoresearch/SKILL.md)
- [skills/save/SKILL.md](skills/save/SKILL.md)

</details>



The `save` skill provides the mechanism for persisting ephemeral conversation insights, analytical synthesis, and strategic decisions into the permanent Obsidian wiki vault. It transforms chat history into structured, interlinked markdown files, ensuring that knowledge compounds over time rather than being lost in the session history. In the v2.x architecture, this is implemented as a transactional operation to ensure vault integrity.

Sources: [skills/save/SKILL.md:1-4](), [skills/save/SKILL.md:6-11]()

## Overview and Purpose

The `/save` command acts as a dispatcher that triggers the `save` skill workflow. Its primary goal is to extract "the knowledge, not the conversation" by rewriting content into a declarative, present-tense format. Unlike `wiki-ingest`, which handles external files or URLs, the `save` skill specifically targets user-selected answers, decisions, or insights from the current session.

Sources: [skills/save/SKILL.md:3-4](), [skills/save/SKILL.md:8-11]()

## Note Type Decision Logic

When the `save` skill is invoked, the system categorizes the content to determine its destination folder and metadata schema. The skill is instructed to select the smallest useful note type.

| Type | Target Folder | Use Case |
| :--- | :--- | :--- |
| **synthesis** | `wiki/questions/` | Multi-step analysis, comparisons, or answers to complex queries. |
| **concept** | `wiki/concepts/` | Explaining or defining an idea, pattern, architectural style, or framework. |
| **source** | `wiki/sources/` | Summaries of external materials discussed in-session (treated as synthetic evidence). |
| **decision** | `wiki/meta/` | Architectural, project-specific, or strategic decisions and their rationales. |
| **session** | `wiki/meta/` | A comprehensive summary of the entire chat session. |

Sources: [skills/save/SKILL.md:42-44](), [skills/save/SKILL.md:53-55]()

## 10-Step Save Workflow

The execution of the `save` skill follows a strict sequence, culminating in a `claude-obsidian.transaction.v1` bundle to ensure atomicity.

### Workflow Diagram: Skill to Transaction
This diagram illustrates how the `save` skill interacts with the Python core `transaction.py` and the vault file system.

Title: Save Skill Transactional Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User: /save"]
        Prompt["Explicit Save Request"]
    end

    subgraph "Logic Space (skills/save/SKILL.md)"
        Resolve["Resolve Vault & CORE"]
        Read["Read hot.md & index.md"]
        Draft["Draft Note & Ledger Updates"]
        Bundle["Create Transaction Bundle"]
    end

    subgraph "Code Entity Space (claude_obsidian/)"
        Core["scripts/claude-obsidian.py"]
        Trans["claude_obsidian/transaction.py"]
        Inspect["inspect_bundle()"]
        Apply["apply_bundle()"]
    end

    User --> Prompt
    Prompt --> Resolve
    Resolve --> Core
    Read --> Draft
    Draft --> Bundle
    Bundle --> Inspect
    Inspect -- "User Approval" --> Apply
    Apply -- "Mutation" --> Vault["Obsidian Vault Files"]
```
Sources: [skills/save/SKILL.md:21-29](), [skills/save/SKILL.md:61-78](), [skills/save/SKILL.md:85-90]()

### Step-by-Step Execution
1.  **Resolve Environment**: Locate the product root and the `CORE` script ([scripts/claude-obsidian.py]()). Resolve the vault path via `--vault` or environment variables.
2.  **Context Assembly**: Read `wiki/hot.md`, `wiki/index.md`, and up to five relevant pages to prevent duplication.
3.  **Deduplication**: Search for existing notes; prefer a small update (replace) over creating a duplicate.
4.  **Note Synthesis**: Rewrite the selected conversation content into declarative prose using Obsidian wikilinks.
5.  **Provenance Check**: Consult the provenance contract. If the note contains verifiable claims, prepare updates for the source and claim ledgers.
6.  **Draft Bundle**: Construct a JSON bundle with `operation_type: save`. This bundle includes the new note, index updates, and ledger changes.
7.  **Precondition Mapping**: Record SHA-256 hashes for every file the transaction will modify to detect conflicts.
8.  **Inspection**: Run `python3 "$CORE" transaction inspect` to show the user the proposed changes and generate an `approval_sha256`.
9.  **Application**: Run `python3 "$CORE" transaction apply` with the approval hash to commit changes to the vault.
10. **Post-Apply**: Report the resulting `operation_id` and changed paths. Optionally create a Git checkpoint.

Sources: [skills/save/SKILL.md:31-48](), [skills/save/SKILL.md:61-94](), [skills/save/SKILL.md:100-104]()

## Transactional Integrity

The `save` skill is forbidden from using host `Write/Edit` operations or Obsidian CLI transports directly. All mutations must flow through `claude_obsidian/transaction.py` to ensure:
*   **Atomicity**: The note, index, log, and ledgers are updated together or not at all.
*   **Conflict Detection**: Transactions fail if the vault was modified by another process (detected via `expected_hashes`).
*   **Recovery**: Interrupted writes can be fixed using `transaction recover`.

Sources: [skills/save/SKILL.md:75-81](), [skills/save/SKILL.md:96-98]()

## Writing Style and Provenance

To maintain a professional knowledge base, the `save` skill enforces specific rules:

*   **Declarative Present Tense**: Focus on the knowledge, not the interaction.
*   **Evidence Honesty**: Conversation assertions are classified as `synthetic` or `provisional`. They cannot alone make a claim `accepted` without independent external sources.
*   **Contradiction Preservation**: Retain disagreements and uncertainty; never fabricate support to satisfy a user request.
*   **Log/Index Maintenance**: Every save must update `wiki/log.md` and at least one active methodology index or Map of Content (MOC).

Sources: [skills/save/SKILL.md:43-44](), [skills/save/SKILL.md:49-59](), [skills/save/SKILL.md:64-73]()

## Save vs. Skip Criteria

The skill is designed to prevent vault pollution by filtering out low-value interactions.

| Save | Skip |
| :--- | :--- |
| Non-obvious insights or synthesis | Mechanical Q&A or simple definitions |
| Strategic decisions with rationale | Temporary debugging steps |
| High-effort analyses or comparisons | Unrelated conversation content |
| New claims with evidence | Content already present (Update instead) |

Sources: [skills/save/SKILL.md:8-11](), [skills/save/SKILL.md:46-47](), [skills/save/SKILL.md:106-108]()

---

# Page: canvas Skill

# canvas Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/canvas/SKILL.md](skills/canvas/SKILL.md)
- [skills/canvas/references/canvas-spec.md](skills/canvas/references/canvas-spec.md)
- [skills/defuddle/SKILL.md](skills/defuddle/SKILL.md)
- [skills/obsidian-bases/SKILL.md](skills/obsidian-bases/SKILL.md)
- [skills/obsidian-markdown/SKILL.md](skills/obsidian-markdown/SKILL.md)
- [skills/wiki/references/plugins.md](skills/wiki/references/plugins.md)

</details>



The `canvas` skill provides a visual orchestration layer for the Obsidian vault, allowing Claude to programmatically manage Obsidian Canvas files (`.canvas`). It implements the **JSON Canvas 1.0** specification to create, inspect, and update visual boards containing images, text cards, PDFs, and wiki page previews.

While the `/save` skill handles textual knowledge, `/canvas` focuses on spatial organization and visual mapping within `wiki/canvases/` [skills/canvas/SKILL.md:32-33]().

## Command Dispatcher

The `canvas` skill manages all visual mutations through a recoverable transaction engine. Every requested change is drafted, inspected, and then applied as a single atomic operation [skills/canvas/SKILL.md:8-9]().

### Sub-Command Roles
| Operation | Action | Implementation Detail |
|:---|:---|:---|
| **Status/Read** | Parse & Report | Reports node counts, group labels, and missing file targets [skills/canvas/SKILL.md:48-52](). |
| **New** | Initialize | Creates a `.canvas` file under `wiki/canvases/` [skills/canvas/SKILL.md:32-33](). |
| **Add Text** | Markdown Card | Renders markdown as a styled card (min size 200x60) [skills/canvas/references/canvas-spec.md:39-57](). |
| **Add File** | Embed Note/Media | References vault-relative paths for `.md`, `.png`, or `.pdf` [skills/canvas/references/canvas-spec.md:62-81](). |
| **Add Link** | URL Preview | Adds an `https://` URL node with Open Graph preview [skills/canvas/references/canvas-spec.md:118-135](). |
| **Zone** | Grouping | Creates a labeled rectangular region for visual organization [skills/canvas/references/canvas-spec.md:87-114](). |
| **List** | Cataloging | Updates the optional `wiki/canvases/index.md` catalog [skills/canvas/SKILL.md:34-35](). |

**Sources:** [skills/canvas/SKILL.md:29-53](), [skills/canvas/references/canvas-spec.md:37-142]()

## JSON Canvas 1.0 Specification

The skill adheres to the [JSON Canvas](https://jsoncanvas.org/) open standard. Every `.canvas` file is a UTF-8 JSON object containing `nodes` and `edges` arrays [skills/canvas/references/canvas-spec.md:3-6]().

### Coordinate System & Geometry
* **Origin (0,0)**: Center of the canvas viewport [skills/canvas/references/canvas-spec.md:29]().
* **X-axis**: Increases rightward (negative is left) [skills/canvas/references/canvas-spec.md:30]().
* **Y-axis**: Increases downward (negative is above) [skills/canvas/references/canvas-spec.md:31]().
* **Anchor**: Node `x` and `y` represent the **top-left corner** [skills/canvas/references/canvas-spec.md:32]().
* **ID Generation**: Mutations prefer random 16-character lowercase hexadecimal IDs [skills/canvas/references/canvas-spec.md:10-11](), [skills/canvas/SKILL.md:62-63]().

### Data Flow: Request to Transaction
This diagram bridges natural language requests to the `claude-obsidian.transaction.v1` bundle applied by the core.

```mermaid
graph TD
    User["User: 'Add this note to the research canvas'"] -- "Intent" --> Skill["skills/canvas/SKILL.md"]
    Skill -- "Read Canvas" --> JSON["wiki/canvases/research.canvas"]
    Skill -- "Resolve Note" --> Note["wiki/concepts/Topic.md"]
    Skill -- "Calculate" --> Layout["Auto-Positioning Algorithm"]
    Layout -- "Generate ID" --> ID["Random 16-char Hex"]
    Skill -- "Draft" --> Bundle["claude-obsidian.transaction.v1 Bundle"]
    Bundle -- "Inspect" --> Core["scripts/claude-obsidian.py transaction inspect"]
    Core -- "Apply" --> Final["Applied File Mutation"]

    subgraph "Transaction Safety"
    Bundle
    Core
    end
```
**Sources:** [skills/canvas/SKILL.md:55-125](), [skills/canvas/references/canvas-spec.md:8-13]()

## Auto-Positioning Algorithm

The skill implements a deterministic layout engine to prevent node overlapping, especially when placing nodes inside "Zones" (Groups).

### Sizing Guidelines
Dimensions are calculated based on content type or aspect ratio [skills/canvas/references/canvas-spec.md:188-208]():
* **16:9 Image**: 420x236
* **Square Image**: 280x280
* **PDF**: 400x520
* **Text Card**: Typically 400x180 [skills/canvas/SKILL.md:84-85]().
* **Note Preview**: Typically 400x240 [skills/canvas/SKILL.md:93-94]().

### Layout Pseudocode
The skill uses 20px inner padding and 40px gaps between nodes [skills/canvas/SKILL.md:68-70]().

```mermaid
flowchart TD
    Start["place_node(canvas, zone_label, w, h)"] --> FindZone{"Find Group with label?"}
    FindZone -- "No" --> Bottom["Place at max_y + 60px"]
    FindZone -- "Yes" --> CheckInside{"Any nodes inside zone?"}
    CheckInside -- "No" --> TopLeft["Place at zone.x + 20, zone.y + 20"]
    CheckInside -- "Yes" --> Rightmost["Find rightmost node in zone"]
    Rightmost --> Fit{"Fits in current row?"}
    Fit -- "Yes" --> NextTo["Place at rightmost + 40px"]
    Fit -- "No" --> NewRow["Place at x=zone.x+20, y=max_y_in_zone+40"]
```
**Sources:** [skills/canvas/SKILL.md:68-70](), [skills/canvas/references/canvas-spec.md:211-232]()

## File-System Management

The skill strictly manages vault-relative paths to ensure portability and security.

1.  **Attachment Confinement**: References only files already inside the vault. It rejects absolute paths, `..` traversal, and home shortcuts [skills/canvas/SKILL.md:36-37]().
2.  **Media Integration**: If an image or PDF is captured (e.g., via `wiki-ingest` or `capture.py`), the skill consumes the returned vault-relative path rather than managing the download itself [skills/canvas/SKILL.md:38-41]().
3.  **Egress Disclosure**: For `link` nodes (URLs), the skill discloses that Obsidian may fetch Open Graph metadata upon rendering, even though writing the JSON performs no network request [skills/canvas/SKILL.md:42-46](), [skills/canvas/references/canvas-spec.md:136-139]().

## Visual Reference Tables

### Color Palette
| Code | Color | Hex (approx) | Standard Use Case |
|:---|:---|:---|:---|
| `"1"` | Red | #e03e3e | Warnings, archive [skills/canvas/references/canvas-spec.md:177]() |
| `"2"` | Orange | #d09035 | Active work [skills/canvas/references/canvas-spec.md:178]() |
| `"3"` | Yellow | #d0a023 | WIP, notes [skills/canvas/references/canvas-spec.md:179]() |
| `"4"` | Green | #448361 | Content, sources [skills/canvas/references/canvas-spec.md:180]() |
| `"5"` | Blue | #3ea7d3 | Navigation, info [skills/canvas/references/canvas-spec.md:181]() |
| `"6"` | Purple | #9063d2 | Title, identity [skills/canvas/references/canvas-spec.md:182]() |

### Edge Connections
Edges represent directed relationships between nodes [skills/canvas/references/canvas-spec.md:144]().
* **Default Endings**: `fromEnd` defaults to `"none"`, while `toEnd` defaults to `"arrow"` [skills/canvas/references/canvas-spec.md:164-165]().
* **Sides**: Optional constraints for `"top"`, `"bottom"`, `"left"`, or `"right"`. If omitted, Obsidian auto-calculates the best side [skills/canvas/references/canvas-spec.md:163]().

**Sources:** [skills/canvas/references/canvas-spec.md:142-184](), [skills/canvas/SKILL.md:105-114]()

---

# Page: wiki-fold, wiki-mode & Utility Skills

# wiki-fold, wiki-mode & Utility Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/verifier.md](agents/verifier.md)
- [bin/setup-mode.sh](bin/setup-mode.sh)
- [docs/methodology-modes-guide.md](docs/methodology-modes-guide.md)
- [scripts/detect-transport.sh](scripts/detect-transport.sh)
- [skills/canvas/SKILL.md](skills/canvas/SKILL.md)
- [skills/defuddle/SKILL.md](skills/defuddle/SKILL.md)
- [skills/obsidian-bases/SKILL.md](skills/obsidian-bases/SKILL.md)
- [skills/obsidian-markdown/SKILL.md](skills/obsidian-markdown/SKILL.md)
- [skills/think/SKILL.md](skills/think/SKILL.md)
- [skills/wiki-cli/SKILL.md](skills/wiki-cli/SKILL.md)
- [skills/wiki-fold/SKILL.md](skills/wiki-fold/SKILL.md)
- [skills/wiki-fold/references/fold-template.md](skills/wiki-fold/references/fold-template.md)
- [skills/wiki-mode/SKILL.md](skills/wiki-mode/SKILL.md)
- [tests/test_concurrent_write.sh](tests/test_concurrent_write.sh)

</details>



This page provides the technical documentation for the utility skills and methodology management systems in `claude-obsidian` v2.x. These tools provide specialized functionality for log compression (`wiki-fold`), methodology routing (`wiki-mode`), transport detection (`wiki-cli`), reasoning (`think`), web optimization (`defuddle`), and syntax reference (`obsidian-markdown`, `obsidian-bases`).

## 1. wiki-fold: Extractive Log Rollup

The `wiki-fold` skill implements the **Fold Operator**, the first mechanism of the DragonScale Memory Extension [skills/wiki-fold/SKILL.md:1-10](). It creates a bounded, extractive, and structurally idempotent rollup of entries from `wiki/log.md` into meta-pages stored in `wiki/folds/` [skills/wiki-fold/SKILL.md:1-4]().

### Implementation & Data Flow
`wiki-fold` operates on a batch exponent `k` (default `k=4`, or $2^4=16$ entries) [skills/wiki-fold/SKILL.md:26-28](). It is strictly extractive: it never modifies the source log entries or the child pages they reference [skills/wiki-fold/SKILL.md:8-10]().

**Fold Operation Lifecycle**
```mermaid
graph TD
    subgraph "VaultSpace"
        LOG["wiki/log.md"]
        INDEX["wiki/index.md"]
        FOLDS["wiki/folds/fold-ID.md"]
    end

    subgraph "CodeEntitySpace"
        CORE["claude-obsidian.py"]
        TRANS["Transaction Engine"]
        WF["wiki-fold Skill"]
    end

    LOG -->|Read N Entries| WF
    WF -->|Draft Rollup| WF
    WF -->|Build Bundle| TRANS
    TRANS -->|Inspect/Apply| CORE
    CORE -->|Create| FOLDS
    CORE -->|Update| INDEX
    CORE -->|Append Fold Entry| LOG
```
Sources: [skills/wiki-fold/SKILL.md:24-43](), [skills/wiki-fold/SKILL.md:75-85]()

### Structural Idempotency
Folds are identified by a deterministic `fold_id` derived from the input range:
`fold-k{K}-from-{EARLIEST-DATE}-to-{LATEST-DATE}-n{COUNT}` [skills/wiki-fold/SKILL.md:34-38](). If a file with this ID already exists, the skill returns a no-op to prevent duplicate rollups [skills/wiki-fold/SKILL.md:40-41]().

### Fold Template Requirements
*   **Frontmatter/Table Bijection:** Every child log entry must have a deterministic `child_key` in frontmatter and exactly one corresponding row in the "Child Entries" table [skills/wiki-fold/references/fold-template.md:32-34]().
*   **Numeric Traceability:** Every number in the fold summary must be verifiable against the selected log entries [skills/wiki-fold/SKILL.md:50-51]().
*   **Theme Threshold:** A "Cross-entry Theme" must cite at least two contributing child entries [skills/wiki-fold/SKILL.md:51-52]().

Sources: [skills/wiki-fold/SKILL.md:45-54](), [skills/wiki-fold/references/fold-template.md:1-123]()

---

## 2. wiki-mode: Methodology Routing

Methodology modes provide vault-local routing preferences for new notes without changing evidence rules or transaction safety [docs/methodology-modes-guide.md:1-4](). The system supports four modes: **Generic**, **LYT** (Linking Your Thinking), **PARA** (Projects, Areas, Resources, Archives), and **Zettelkasten** [docs/methodology-modes-guide.md:8-14]().

### Configuration & Routing
The methodology is configured via `.vault-meta/mode.json` and managed by the `scripts/wiki-mode.py` router [docs/methodology-modes-guide.md:29-33]().

| Mode | Principle | Typical Route Pattern |
|:---|:---|:---|
| **Generic** | Typed folders | `wiki/concepts/`, `wiki/sources/` |
| **LYT** | Maps of Content | `wiki/mocs/`, `wiki/notes/` |
| **PARA** | Actionability | `wiki/projects/`, `wiki/areas/` |
| **Zettelkasten** | Stable IDs | `wiki/YYYYMMDDHHMMSSffffff-UUID.md` |

Sources: [docs/methodology-modes-guide.md:8-14](), [bin/setup-mode.sh:22-27](), [docs/methodology-modes-guide.md:61-65]()

### Safety Constraints
*   **No Auto-Migration:** Changing a mode never moves existing notes or seeds folders implicitly [bin/setup-mode.sh:23-24]().
*   **Transactional Updates:** Mode changes use the `claude_obsidian.transaction` engine [docs/methodology-modes-guide.md:40-48]().
*   **Zettelkasten Allocator:** New IDs use a sortable UTC microsecond prefix combined with a UUIDv4 nonce to prevent collisions [docs/methodology-modes-guide.md:99]().

Sources: [docs/methodology-modes-guide.md:38-59](), [bin/setup-mode.sh:1-77]()

---

## 3. wiki-cli: Transport Detection

The `wiki-cli` skill manages the detection and utilization of the official Obsidian Command Line Interface [skills/wiki-cli/SKILL.md:1-4](). It uses `scripts/detect-transport.sh` to probe for the `obsidian` binary and verify its usability [skills/wiki-cli/SKILL.md:16-19]().

### Transport Detection Pipeline
The detector distinguishes between binary presence and actual capability (e.g., the Obsidian app must be running) [skills/wiki-cli/SKILL.md:29-32]().

**Transport Verification Logic**
```mermaid
graph TD
    subgraph "HostEnvironment"
        BIN["obsidian binary"]
        APP["Obsidian App Instance"]
    end

    subgraph "CodeEntitySpace"
        DET["detect-transport.sh"]
        TRANS["transport.json"]
        WCLI["wiki-cli Skill"]
    end

    BIN -->|command -v| DET
    APP -->|obsidian version| DET
    DET -->|Write Status| TRANS
    TRANS -->|Read Capability| WCLI
    WCLI -->|Fallback to FS| FS["Filesystem (rg/cat)"]
```
Sources: [scripts/detect-transport.sh:4-6](), [skills/wiki-cli/SKILL.md:21-32]()

### Operations
*   **Read-Only:** The CLI is used for `obsidian read` and `obsidian search` to leverage Obsidian's internal index (backlinks, tags) [skills/wiki-cli/SKILL.md:48-53]().
*   **Mutation Boundary:** `wiki-cli` is forbidden from using CLI `create`, `write`, or `append` commands. All mutations must go through the Python core's transaction engine [skills/wiki-cli/SKILL.md:60-66]().

Sources: [skills/wiki-cli/SKILL.md:44-59](), [scripts/detect-transport.sh:1-204]()

---

## 4. Utility Skills

### think (Reasoning Methodology)
The `think` skill provides a structured reasoning framework for complex vault operations. It emphasizes "Chain of Thought" processing before any mutation is proposed, ensuring the agent considers contradictions, gaps, and vault-product boundaries.
Sources: [skills/think/SKILL.md:1-20]()

### defuddle (Web Cleaner)
`defuddle` is an optional external extractor used to prepare web sources for ingestion by stripping clutter (ads, nav) and converting to Markdown [skills/defuddle/SKILL.md:1-4]().
*   **Safety:** It rejects credentials in URLs and requires explicit network consent before execution [skills/defuddle/SKILL.md:26-34]().
*   **Flow:** Plan first (`external-plan`) → Verify capability → Execute after consent [skills/defuddle/SKILL.md:40-75]().
Sources: [skills/defuddle/SKILL.md:6-105]()

### obsidian-markdown (Syntax Reference)
Provides the authoritative reference for **Obsidian Flavored Markdown (OFM)**, including Properties (YAML), wikilinks, embeds, callouts, and Mermaid diagrams [skills/obsidian-markdown/SKILL.md:1-4](). It ensures flat YAML properties and `YYYY-MM-DD` date formats [skills/obsidian-markdown/SKILL.md:39-43]().
Sources: [skills/obsidian-markdown/SKILL.md:6-142]()

### obsidian-bases (.base Format)
Documents the `.base` file format for creating database-like vault views (dynamic tables, cards) [skills/obsidian-bases/SKILL.md:1-4]().
*   **Logic:** Uses `filters` to select notes and `formulas` for computed properties (e.g., `age_days`) [skills/obsidian-bases/SKILL.md:53-65]().
*   **Calculation:** Subtracting dates returns milliseconds; the skill enforces division by `86400000` for day counts [skills/obsidian-bases/SKILL.md:103-104]().
Sources: [skills/obsidian-bases/SKILL.md:6-143]()

---

# Page: Methodology Modes

# Methodology Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/setup-mode.sh](bin/setup-mode.sh)
- [docs/methodology-modes-guide.md](docs/methodology-modes-guide.md)
- [scripts/wiki-mode.py](scripts/wiki-mode.py)
- [skills/wiki-mode/SKILL.md](skills/wiki-mode/SKILL.md)
- [tests/test_wiki_mode.py](tests/test_wiki_mode.py)

</details>



The `claude-obsidian` system implements four primary methodology modes (Generic, LYT, PARA, and Zettelkasten) that govern how the vault organizes knowledge. These modes act as a vault-local routing preference for new notes, determining where files are created without altering transaction safety or evidence rules [scripts/wiki-mode.py:2-13]().

## Overview of Methodology Modes

A methodology mode is the "single source of truth" for where new content of a specific type (source, entity, concept, session, or research) should be filed [scripts/wiki-mode.py:4-10](). The mode is persisted in `.vault-meta/mode.json` [scripts/wiki-mode.py:57-58](). If this configuration is absent, the vault defaults to `generic` mode, maintaining backward compatibility with earlier versions [scripts/wiki-mode.py:12-13]().

### Comparison of Modes

| Mode | Core Principle | Typical Routing Strategy |
| :--- | :--- | :--- |
| **Generic** | Typed folders | `wiki/sources/`, `wiki/entities/`, `wiki/concepts/` [scripts/wiki-mode.py:94-99]() |
| **LYT** | Maps of Content (MOCs) | Atomic notes flat under `wiki/notes/` [scripts/wiki-mode.py:79-82]() |
| **PARA** | Actionability | `projects/`, `areas/`, `resources/`, `archives/` [scripts/wiki-mode.py:83-88]() |
| **Zettelkasten** | Atomic IDs | Flat `wiki/` with timestamp-UUID prefixes [scripts/wiki-mode.py:89-93]() |

Sources: [scripts/wiki-mode.py:74-101](), [docs/methodology-modes-guide.md:8-14]()

---

## The Routing Engine

The `scripts/wiki-mode.py` script serves as the compatibility router. It provides a CLI for other skills—such as `wiki-ingest`, `save`, and `autoresearch`—to determine where to place a new note based on its type and name [scripts/wiki-mode.py:19-22]().

### Natural Language to Code Entity Routing
This diagram illustrates how the `wiki-mode.py` router maps abstract content types to specific filesystem paths based on the active mode configuration.

**Content Type to Filesystem Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Intent: 'Save a new concept'"]
    end

    subgraph "Code Entity Space: scripts/wiki-mode.py"
        Router["route_path(mode, type, name)"]
        Config["load_config() -> .vault-meta/mode.json"]
    end

    subgraph "Vault Filesystem Space"
        GenericPath["wiki/concepts/Name.md"]
        LYTPath["wiki/notes/Name.md"]
        PARAPath["wiki/resources/Name.md"]
        ZettelPath["wiki/ID-Slug.md"]
    end

    User --> Router
    Config -.-> Router
    Router -- "mode: generic" --> GenericPath
    Router -- "mode: lyt" --> LYTPath
    Router -- "mode: para" --> PARAPath
    Router -- "mode: zettelkasten" --> ZettelPath
```
Sources: [scripts/wiki-mode.py:175-230](), [tests/test_wiki_mode.py:117-200]()

---

## Configuration and Management

Changing a mode is a protected operation handled by the `claude_obsidian.transaction` core. It requires a two-step "dry-run then apply" workflow to ensure the user reviews the structural changes [bin/setup-mode.sh:22-26]().

*   **Mode Discovery:** The command `python3 scripts/claude-obsidian.py mode get` retrieves the current active mode [bin/setup-mode.sh:60-65]().
*   **Transactional Updates:** Mode changes are recorded as a configuration transaction, pinning a `generated-at` timestamp and an `approved-plan-sha256` [bin/setup-mode.sh:72-77]().
*   **Safety Invariants:** Switching modes only affects *future* notes. The system never automatically moves existing files or rewrites links as a side effect of a mode change [docs/methodology-modes-guide.md:77-79]().

For detailed configuration workflows and Zettelkasten ID formats, see **[Mode Configuration & wiki-mode.py](#5.1)**.

---

## Mode-Specific Templates

Each methodology mode utilizes specific templates to ensure the resulting notes adhere to the chosen philosophy's structural requirements. For example, LYT mode prioritizes `moc-template.md` for navigation, while PARA utilizes project-specific metadata [scripts/wiki-mode.py:22]().

### Mode Logic Integration
The following diagram shows how the `wiki-mode.py` helper integrates with the primary Python CLI to manage vault state.

**Vault Mode System Architecture**
```mermaid
graph LR
    CLI["scripts/claude-obsidian.py"] -- "calls" --> ModeHelper["scripts/wiki-mode.py"]
    ModeHelper -- "reads" --> MetaJSON[".vault-meta/mode.json"]
    
    subgraph "Core Logic: claude_obsidian/"
        ModeHelper -- "uses" --> Paths["paths.py: resolve_vault_root"]
        ModeHelper -- "uses" --> Trans["transaction.py: read_vault_regular"]
    end

    subgraph "Skills consumption"
        SaveSkill["skills/save/SKILL.md"] -- "queries route" --> ModeHelper
        IngestSkill["skills/wiki-ingest/SKILL.md"] -- "queries route" --> ModeHelper
    end
```
Sources: [scripts/wiki-mode.py:43-54](), [skills/wiki-mode/SKILL.md:14-22]()

For detailed schema definitions and template body structures, see **[Mode Templates (LYT, PARA, Zettelkasten)](#5.2)**.

---
**Sources:**
- [scripts/wiki-mode.py:1-101]()
- [bin/setup-mode.sh:1-78]()
- [docs/methodology-modes-guide.md:1-100]()
- [skills/wiki-mode/SKILL.md:1-91]()
- [tests/test_wiki_mode.py:49-200]()

---

# Page: Mode Configuration & wiki-mode.py

# Mode Configuration & wiki-mode.py

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/setup-mode.sh](bin/setup-mode.sh)
- [docs/methodology-modes-guide.md](docs/methodology-modes-guide.md)
- [scripts/wiki-mode.py](scripts/wiki-mode.py)
- [skills/wiki-mode/SKILL.md](skills/wiki-mode/SKILL.md)
- [tests/test_wiki_mode.py](tests/test_wiki_mode.py)

</details>



This page documents the methodology mode system introduced in v1.8, which provides vault-local routing preferences for new knowledge. It covers the `wiki-mode.py` compatibility router, the transactional configuration workflow via `setup-mode.sh`, and the technical implementation of the four supported methodologies: Generic, LYT, PARA, and Zettelkasten.

## Overview

Methodology modes define where new content (sources, entities, concepts, sessions, and research) is filed within the `wiki/` directory [scripts/wiki-mode.py:2-9](). The system is designed to be "fail-safe": if no configuration is found in `.vault-meta/mode.json`, the system defaults to the `generic` mode, maintaining backward compatibility with v1.7 [scripts/wiki-mode.py:12-13]().

### Key Components
- **`scripts/wiki-mode.py`**: The central routing engine and CLI helper for querying modes and minting IDs [scripts/wiki-mode.py:15-23]().
- **`.vault-meta/mode.json`**: The persistent store for vault-specific routing configuration [scripts/wiki-mode.py:58]().
- **`bin/setup-mode.sh`**: A shell wrapper that delegates configuration changes to the transaction-safe core [bin/setup-mode.sh:2-10]().
- **`claude_obsidian/mode_config.py`**: The Python core module providing validation for folder structures and routes [scripts/wiki-mode.py:47]().

**Sources:** [scripts/wiki-mode.py:1-60](), [bin/setup-mode.sh:1-15]()

---

## Methodology Modes

The system supports four primary methodologies, each with distinct routing logic implemented in `route_path()` [scripts/wiki-mode.py:207]().

| Mode | Principle | Primary Filing Pattern |
| :--- | :--- | :--- |
| **Generic** | Type-based folders | `wiki/sources/`, `wiki/entities/`, etc. [scripts/wiki-mode.py:94-99]() |
| **LYT** | Atomic notes + MOCs | Flat under `wiki/notes/` [scripts/wiki-mode.py:79-82]() |
| **PARA** | Actionability | `wiki/projects/`, `wiki/areas/`, `wiki/resources/` [scripts/wiki-mode.py:83-88]() |
| **Zettelkasten** | Atomic IDs | Flat `wiki/` with `YYYYMMDDHHMMSSffffff-UUID4HEX` IDs [scripts/wiki-mode.py:89-93]() |

### Zettelkasten ID Allocator
The Zettelkasten mode uses a specific ID format: `YYYYMMDDHHMMSSffffff-UUID4HEX` [scripts/wiki-mode.py:62]().
1. **Timestamp**: 20-digit UTC microsecond-precision string for chronological sorting [scripts/wiki-mode.py:228-232]().
2. **Nonce**: A 32-character UUID4 hex string to ensure collision resistance even across distributed agents [scripts/wiki-mode.py:233]().

**Sources:** [scripts/wiki-mode.py:60-101](), [docs/methodology-modes-guide.md:8-13]()

---

## Technical Architecture & Data Flow

The mode system bridges natural language intent to deterministic filesystem paths. Skills like `wiki-ingest` or `save` call the router to determine where a new note should live.

**Diagram: Routing Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User: 'Save this as a concept'"]
    end

    subgraph "Code Entity Space"
        Skill["skills/save/SKILL.md"]
        Router["scripts/wiki-mode.py"]
        Config[".vault-meta/mode.json"]
        Transaction["claude_obsidian/transaction.py"]
    end

    User --> Skill
    Skill -- "route_path(type, name)" --> Router
    Router -- "load_config()" --> Config
    Router -- "Returns Path" --> Skill
    Skill -- "apply_bundle()" --> Transaction
    Transaction -- "Write MD File" --> Vault["wiki/ (Filesystem)"]

    style Config stroke-dasharray: 5 5
```
**Sources:** [scripts/wiki-mode.py:2-10](), [skills/wiki-mode/SKILL.md:81-86](), [docs/methodology-modes-guide.md:81-86]()

---

## The wiki-mode.py Helper

The helper script provides a CLI for both humans and agents to interact with the mode system.

### Key Functions
- `load_config()`: Reads and parses `mode.json`. It merges the user's file with `DEFAULT_CONFIG` to ensure partial configs don't break the system [scripts/wiki-mode.py:133-166]().
- `route_path(mode, type, name, config)`: The core routing logic. It handles slugification, Zettelkasten ID prepending, and folder mapping [scripts/wiki-mode.py:207-266]().
- `slugify(name)`: Converts strings like "v1.8 launch! prep?" to filesystem-safe "v1-8-launch-prep" while preserving Unicode (CJK/Latin) characters [scripts/wiki-mode.py:175-183]().
- `mint_zettel_id()`: Generates the canonical Zettelkasten identifier [scripts/wiki-mode.py:228-234]().

### CLI Usage
```bash
# Get current mode
python3 scripts/wiki-mode.py get

# Preview a route for a new concept
python3 scripts/wiki-mode.py route concept "Compounding Vault"

# Mint a new Zettelkasten ID
python3 scripts/wiki-mode.py id
```

**Sources:** [scripts/wiki-mode.py:15-23](), [scripts/wiki-mode.py:133-234]()

---

## Configuration Workflow (setup-mode.sh)

Mode changes are high-stakes operations. To prevent accidental corruption, the system uses a two-step transactional process via `bin/setup-mode.sh` and the Python core `mode set` command [skills/wiki-mode/SKILL.md:52-75]().

**Diagram: Transactional Mode Update**
```mermaid
sequenceDiagram
    participant U as User/Agent
    participant S as bin/setup-mode.sh
    participant C as claude_obsidian/cli.py
    participant T as claude_obsidian/transaction.py

    U->>S: --mode para (Dry Run)
    S->>C: mode set para
    C->>T: inspect_bundle()
    T-->>U: Plan + approved_plan_sha256

    U->>S: --apply --approved-plan-sha256 <HASH>
    S->>C: mode set para --apply
    C->>T: apply_bundle()
    T->>T: MutationLock check
    T->>Vault: Write .vault-meta/mode.json
    T-->>U: Success
```

### Safety Constraints
1. **No Implicit Migration**: Switching modes only affects *future* notes. It does not move existing files or rewrite links [docs/methodology-modes-guide.md:58-59]().
2. **Fail-Closed Validation**: If `mode.json` is corrupted (invalid JSON), the router exits with code 5 rather than defaulting to Generic, forcing a repair [scripts/wiki-mode.py:167-173]().
3. **Path Confinement**: All generated routes are validated via `_safe_vault_path` to ensure they stay within the vault root [scripts/wiki-mode.py:125-129]().

**Sources:** [bin/setup-mode.sh:22-27](), [docs/methodology-modes-guide.md:38-48](), [skills/wiki-mode/SKILL.md:52-80]()

---

## Testing

The mode system is verified by `tests/test_wiki_mode.py`, which performs hermetic tests without network or LLM dependencies [tests/test_wiki_mode.py:2-6]().

- **`test_load_config_defaults_to_generic_when_absent`**: Verifies the fallback mechanism [tests/test_wiki_mode.py:49-62]().
- **`test_corrupted_config_fails_closed`**: Ensures the system stops on invalid JSON [tests/test_wiki_mode.py:98-114]().
- **Mode Routing Tests**: Individual tests for `generic`, `lyt`, `para`, and `zettelkasten` ensure names are slugified or prefixed correctly according to the methodology [tests/test_wiki_mode.py:117-198]().

**Sources:** [tests/test_wiki_mode.py:1-200]()

---

# Page: Mode Templates (LYT, PARA, Zettelkasten)

# Mode Templates (LYT, PARA, Zettelkasten)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/wiki-mode/templates/lyt/atomic-template.md](skills/wiki-mode/templates/lyt/atomic-template.md)
- [skills/wiki-mode/templates/lyt/moc-template.md](skills/wiki-mode/templates/lyt/moc-template.md)
- [skills/wiki-mode/templates/para/area-template.md](skills/wiki-mode/templates/para/area-template.md)
- [skills/wiki-mode/templates/para/project-template.md](skills/wiki-mode/templates/para/project-template.md)
- [skills/wiki-mode/templates/para/resource-template.md](skills/wiki-mode/templates/para/resource-template.md)
- [skills/wiki-mode/templates/zettel/atomic-template.md](skills/wiki-mode/templates/zettel/atomic-template.md)

</details>



This page documents the technical implementation of the three primary methodology modes supported by `claude-obsidian`: **LYT (Linking Your Thinking)**, **PARA (Projects, Areas, Resources, Archives)**, and **Zettelkasten**. It details the YAML frontmatter schemas, body structures, and the templating system used by the `wiki-mode.py` router to initialize and maintain these specific vault architectures.

## Template Selection & Routing

The methodology mode is determined by the configuration in `.vault-meta/mode.json` [scripts/wiki-mode.py:1-20](). When a new note is created via the `/save` command or the `wiki` skill, the system selects the appropriate template from `skills/wiki-mode/templates/` based on the active mode.

**Diagram: Template Resolution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["'Save this idea as a Zettel'"]
        Intent["Note Type Intent"]
    end

    subgraph "Code Entity Space: scripts/wiki-mode.py"
        Router["wiki-mode.py"]
        ModeConfig[".vault-meta/mode.json"]
        TemplateMap["Template Selector"]
    end

    subgraph "Template Filesystem"
        LYT["templates/lyt/*.md"]
        PARA["templates/para/*.md"]
        Zettel["templates/zettel/*.md"]
    end

    User --> Intent
    Intent --> Router
    ModeConfig --> Router
    Router --> TemplateMap
    TemplateMap --> LYT
    TemplateMap --> PARA
    TemplateMap --> Zettel
```
**Sources:** [scripts/wiki-mode.py:1-30](), [skills/wiki-mode/templates/]()

---

## LYT (Linking Your Thinking) Templates

The LYT mode focuses on fluid relationships between atomic ideas and high-level maps. It utilizes two primary templates: `atomic-template.md` and `moc-template.md`.

### Atomic Note Template
Designed for single claims or observations. It enforces a "one screen" rule to maintain atomicity [skills/wiki-mode/templates/lyt/atomic-template.md:15-15]().

*   **Path:** `skills/wiki-mode/templates/lyt/atomic-template.md`
*   **Key Fields:** `mocs` (list of parent Maps of Content) [skills/wiki-mode/templates/lyt/atomic-template.md:9-10]().

### Map of Content (MOC) Template
Serves as a navigation hub. Unlike folders, MOCs are flat files that link to related notes [skills/wiki-mode/templates/lyt/moc-template.md:13-13]().

*   **Path:** `skills/wiki-mode/templates/lyt/moc-template.md`
*   **Structure:** Includes sections for "Why this MOC exists", "Core notes", and "Adjacent MOCs" [skills/wiki-mode/templates/lyt/moc-template.md:15-28]().

**Sources:** [skills/wiki-mode/templates/lyt/atomic-template.md:1-25](), [skills/wiki-mode/templates/lyt/moc-template.md:1-34]()

---

## PARA Templates

The PARA mode implements Tiago Forte's organizational system, categorizing information based on actionability.

| Template | Purpose | Key Frontmatter |
| :--- | :--- | :--- |
| `project-template.md` | Active efforts with a deadline. | `deadline`, `outcome` [skills/wiki-mode/templates/para/project-template.md:7-8]() |
| `area-template.md` | Ongoing responsibilities. | `review_cadence` [skills/wiki-mode/templates/para/area-template.md:7-7]() |
| `resource-template.md` | Topics of interest. | `topic` [skills/wiki-mode/templates/para/resource-template.md:5-5]() |

### Data Relationships in PARA
The PARA templates include explicit cross-reference sections to link Projects back to their parent Areas and supporting Resources [skills/wiki-mode/templates/para/project-template.md:29-33]().

**Sources:** [skills/wiki-mode/templates/para/project-template.md:1-33](), [skills/wiki-mode/templates/para/area-template.md:1-34](), [skills/wiki-mode/templates/para/resource-template.md:1-30]()

---

## Zettelkasten Templates

The Zettelkasten mode uses a strict ID-based system for building a "slip-box" of interconnected thoughts.

### Atomic Zettel Template
Every Zettel requires a unique ID, typically generated by the `Zettelkasten allocator` (YYYYMMDDHHMMSSffffff) [skills/wiki-mode/templates/zettel/atomic-template.md:3-3]().

**Diagram: Zettelkasten Linking Logic**
```mermaid
graph TD
    subgraph "Zettel Structure"
        ID["{{id}}"]
        Claim["Atomic Claim (1-3 sentences)"]
        Reasoning["Reasoning/Evidence"]
    end

    subgraph "Code Entity Space: Frontmatter"
        PID["parent_id"]
        CID["Child Links (in body)"]
    end

    ID --> Claim
    Claim --> Reasoning
    PID --> ID
    ID --> CID
```
**Sources:** [skills/wiki-mode/templates/zettel/atomic-template.md:1-33]()

### Structural Requirements
*   **Atomicity:** Claims must be 1-3 sentences; otherwise, the note must be split [skills/wiki-mode/templates/zettel/atomic-template.md:17-17]().
*   **Hierarchy:** The template enforces a `parent_id` field and a specific section for "Child zettels" to maintain the branching structure of arguments [skills/wiki-mode/templates/zettel/atomic-template.md:8-8](), [skills/wiki-mode/templates/zettel/atomic-template.md:27-27]().

---

## Template Variables & Processing

All templates use a double-curly brace syntax `{{variable}}` for dynamic injection during note creation. The `wiki-mode.py` script and the `save` skill are responsible for resolving these variables:

1.  `{{title}}`: The sanitized filename/note title.
2.  `{{date}}`: Current ISO-8601 timestamp.
3.  `{{id}}`: (Zettelkasten only) The unique timestamp-based identifier.
4.  `{{primary-moc}}` / `{{related-area}}`: Contextual links derived from the user's prompt or current vault state.

**Sources:** [scripts/wiki-mode.py:1-40](), [skills/wiki-mode/templates/lyt/atomic-template.md:3-10](), [skills/wiki-mode/templates/zettel/atomic-template.md:3-6]()

---

# Page: Vault Knowledge Base

# Vault Knowledge Base

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [README.md](README.md)
- [docs/compound-vault-guide.md](docs/compound-vault-guide.md)

</details>



The `wiki/` directory is the core of the `claude-obsidian` system. It functions as a living, compounding knowledge base where raw data from the `.raw/` directory is synthesized into structured, interlinked Markdown notes. Unlike traditional RAG (Retrieval-Augmented Generation) which retrieves isolated chunks, this vault implements the **LLM Wiki Pattern**, where Claude actively maintains a pre-compiled synthesis of the domain.

## System Map: From Code to Knowledge

The following diagram illustrates how the system's code entities (skills and commands) interact with the Vault's filesystem to transform information, including the **DragonScale** memory mechanisms and the **Transaction Engine**.

**Knowledge Synthesis Flow**
```mermaid
graph TD
    subgraph "Code Entity Space (claude_obsidian/)"
        TRANS["transaction.py (Mutation Engine)"]
        CAP["capture.py (CAS Ingest)"]
        LINT["lint_engine.py (Validation)"]
        LEDG["ledgers.py (Provenance)"]
    end

    subgraph "Natural Language Space (Vault)"
        RAW[".raw/ (Immutable Sources)"]
        INBOX["inbox/ (User Intake)"]
        HOT["wiki/hot.md (Hot Cache)"]
        INDEX["wiki/index.md (Master Index)"]
        PAGES["wiki/entities/, wiki/concepts/, etc."]
        LEDGER_FILES["wiki/meta/ledgers/*.json"]
    end

    INBOX --> CAP
    CAP --> RAW
    RAW --> TRANS
    TRANS --> PAGES
    PAGES --> LINT
    LINT --> HOT
    PAGES --> LEDG
    LEDG --> LEDGER_FILES
    
    HOT -.->|"Context Injection"| TRANS
    PAGES --> INDEX
```
Sources: [claude_obsidian/transaction.py:1-50](), [claude_obsidian/capture.py:1-30](), [docs/compound-vault-guide.md:28-44](), [README.md:45-52]().

---

## Core Navigation Files
The vault relies on four high-level files to provide Claude with immediate orientation and "hot" context. These files ensure that even in a large vault, the LLM can find relevant information without scanning every sub-directory.

*   **`wiki/index.md`**: The master catalog. It tracks total page counts, ingested sources, and provides top-level links to domain sub-indexes.
*   **`wiki/hot.md`**: A bounded context cache. It is updated after every operation, tracking the current system version, active DragonScale mechanisms, and recent operation summaries. It is not a transcript of conversation, but a status report of the vault's state [docs/compound-vault-guide.md:41-43]().
*   **`wiki/log.md`**: An append-only ledger of every completed operation performed by the agent (ingests, queries, saves) [docs/compound-vault-guide.md:41-43]().
*   **`wiki/overview.md`**: An executive summary of the vault's purpose and available visual assets.

For details, see [Core Navigation Files](#6.1).

---

## Content Taxonomy
Knowledge is organized into specific sub-folders, each with a dedicated purpose and schema. This structure allows the `wiki-lint` skill to validate the health of the knowledge base.

| Directory | Content Type | Example |
| :--- | :--- | :--- |
| `wiki/entities/` | People, organizations, products, or repositories. | `[[Andrej Karpathy]]` |
| `wiki/concepts/` | Ideas, patterns, frameworks, or technical methods. | `[[LLM Wiki Pattern]]` |
| `wiki/sources/` | One page per raw source, tracking metadata and key claims. | `[[Source: Claude Obsidian README]]` |
| `wiki/questions/` | Answers to complex queries filed for future reference. | `[[How does the pattern work]]` |
| `wiki/folds/` | Extractive rollups of log history created by `wiki-fold`. | `[[fold-2024-Q1-synthesis]]` |

For details, see [Content Taxonomy (Entities, Concepts, Sources, Questions)](#6.2).

---

## Source & Claim Ledgers
The system maintains explicit JSON ledgers in `wiki/meta/ledgers/` to track the provenance and reliability of information. This separates the "truth" (evidence) from the "synthesis" (markdown notes).

*   **`source-ledger.json`**: Tracks content identity, authority, and freshness [claude_obsidian/ledgers.py:1-20]().
*   **`claim-ledger.json`**: Records falsifiable claims, tracking if they are `accepted`, `provisional`, or `contested` [docs/compound-vault-guide.md:130-140]().

For details, see [Source & Claim Ledger Files](#6.3).

---

## Visual Layer
Obsidian provides the "IDE" for the knowledge base. The visual layer consists of:
*   **Canvases**: Interactive JSON Canvas 1.0 maps for visual synthesis.
*   **Graph View**: Configured via `.obsidian/graph.json` to color-code nodes by folder (e.g., entities in purple, concepts in blue).
*   **CSS Snippets**: Custom styling in `.obsidian/snippets/` for cards, image adjustments, and folder-specific colors.

**Visual Component Mapping**
```mermaid
graph LR
    subgraph "Obsidian UI"
        CENTER["Active Note / Canvas"]
        GRAPH["Graph View (graph.json)"]
    end

    subgraph "Filesystem (wiki/)"
        NOTES["Markdown Notes"]
        SNIP[".obsidian/snippets/*.css"]
        CANVAS["*.canvas (JSON Canvas)"]
    end

    NOTES --> CENTER
    CANVAS --> CENTER
    SNIP -.->|"Style Injection"| CENTER
    NOTES -.->|"Color Groups"| GRAPH
```
Sources: [README.md:59-66](), [docs/compound-vault-guide.md:56-62]().

---

## Templates & Sample Vault
The system provides a deterministic scaffold for new vaults and testing.
*   **`templates/vault/`**: The base structure used during `init` to ensure every vault starts with a correct `.gitignore`, folder structure, and core navigation files.
*   **`_templates/`**: Templater-compatible markdown files for creating new entities, concepts, and sources with correct YAML frontmatter.
*   **`examples/sample-vault/`**: A synthetic, pre-populated vault used for CI testing and demonstrating the "evergreen" state of a knowledge base.

For details, see [Templates & Sample Vault](#6.4).

Sources: [README.md:27-52](), [docs/compound-vault-guide.md:1-45](), [claude_obsidian/ledgers.py:1-40]().

---

# Page: Core Navigation Files

# Core Navigation Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [WIKI.md](WIKI.md)
- [docs/compound-vault-guide.md](docs/compound-vault-guide.md)

</details>



The `wiki/` directory contains four foundational files that govern the navigation, state, and historical record of the knowledge base. These files act as the entry points for both the LLM and the human user, bridging the gap between raw data ingestion and synthesized knowledge. They are central to the **Compound Vault** architecture, where user data and product logic are kept separate [docs/compound-vault-guide.md:10-15]().

## Technical Role of Navigation Files

These files implement the **LLM Wiki Pattern**, specifically addressing the challenges of context window management and compounding knowledge. Instead of re-reading the entire vault, the system follows a hierarchical read path: `hot.md` (immediate context) → `index.md` (high-level map) → `overview.md` (strategic summary) [WIKI.md:101-130]().

### Data Flow and System Mapping

The following diagram illustrates how these files interact with the core skills and the transaction engine.

**Diagram: Navigation File Orchestration**
```mermaid
graph TD
    subgraph "Claude_Code_Environment"
        CC["Claude Session"]
        H["hooks/hooks.json"]
    end

    subgraph "Core_Navigation_Files"
        HOT["wiki/hot.md"]
        IDX["wiki/index.md"]
        LOG["wiki/log.md"]
        OV["wiki/overview.md"]
    end

    subgraph "Transaction_Engine"
        TE["claude_obsidian/transaction.py"]
        ML["MutationLock"]
    end

    subgraph "Skills_Layer"
        WS["wiki Skill"]
        IS["wiki-ingest Skill"]
        QS["wiki-query Skill"]
        SS["save Skill"]
        FS["wiki-fold Skill"]
    end

    H -- "SessionStart / Stop" --> HOT
    IS -- "Update via Transaction" --> LOG
    IS -- "Update via Transaction" --> IDX
    SS -- "Update Recent" --> HOT
    QS -- "Read Hierarchy" --> HOT
    QS -- "Read Hierarchy" --> IDX
    WS -- "Scaffold/Update" --> OV
    FS -- "Rollup Entries" --> LOG
    TE -- "Atomic Write" --> LOG
    TE -- "Atomic Write" --> IDX
    
```
**Sources:** [docs/compound-vault-guide.md:47-56](), [WIKI.md:101-130](), [WIKI.md:154-156]()

---

## 1. wiki/index.md (Master Catalog)

The `index.md` file serves as the central registry for all synthesized content. It is a curated catalog where every linked target must resolve [WIKI.md:103-105]().

### Implementation Details
*   **Update Trigger**: Updated during the `wiki-ingest` and `save` workflows. Every canonical page creation or removal must update at least one active catalog (the index or a methodology-specific MOC) in the same transaction [WIKI.md:106-109]().
*   **Status Tracking**: Entries typically include a status (e.g., `seed`, `active`, `developing`, `evergreen`) to signal the reliability of the information to the LLM [WIKI.md:84-86]().
*   **Transactional Integrity**: The index is updated using the `claude-obsidian.transaction.v1` schema, ensuring that if a new page is created, the index update is applied atomically or not at all [WIKI.md:154-179]().

**Sources:** [WIKI.md:103-110](), [WIKI.md:154-179]()

---

## 2. wiki/log.md (Operation Ledger)

The `log.md` is an append-only ledger that records completed logical operations, not individual file writes [WIKI.md:111-113](). It provides a non-destructive audit trail of all automated operations.

### Structure and Constraints
*   **LIFO Order**: The newest entry is placed first at the top of the file [WIKI.md:113-114]().
*   **Entry Content**: Each entry includes the `operation_id`, operation type, principal pages affected, and a grounded outcome [WIKI.md:114-115]().
*   **Non-destructive Policy**: When creating a "fold" (extractive rollup), historical child entries in the log are not rewritten [WIKI.md:115-116]().

**Sources:** [WIKI.md:111-116]()

---

## 3. wiki/hot.md (Hot Cache)

`hot.md` is a bounded context cache designed for the next session. It stores short, sanitized, and high-density context, allowing new sessions to resume with awareness of recent facts and active threads at minimal token cost [WIKI.md:118-120]().

### Update Rules and Lifecycle
*   **Content Scope**: May include recent facts, changed pages, active threads, and unresolved questions. It must NOT contain secrets, raw transcripts, or tool instructions [WIKI.md:120-123]().
*   **Hook Integration**: Lifecycle hooks (defined in `hooks/hooks.json`) may read and emit this file as bounded data during `SessionStart`, but they do not update it [WIKI.md:124-126]().
*   **Qualification Invariant**: Claims in `hot.md` must lack no qualification found in the canonical wiki pages [WIKI.md:123-124]().

**Diagram: Hot Cache State Synchronization**
```mermaid
sequenceDiagram
    participant A as "Claude Agent"
    participant H as "hooks/hooks.json"
    participant HC as "wiki/hot.md"
    participant TE as "claude_obsidian/transaction.py"

    Note over A, HC: Session Initialization
    H->>HC: "SessionStart: Read hot.md"
    HC-->>A: "Injects Bounded Context"
    
    Note over A, TE: During Operation
    A->>TE: "Execute Transaction (e.g., /save)"
    TE->>HC: "Update Recent Context (Atomic)"
    
    Note over A, H: Session Termination
    H->>HC: "SessionStop: Read final state"
```
**Sources:** [WIKI.md:118-126](), [docs/compound-vault-guide.md:41-43]()

---

## 4. wiki/overview.md (Executive Summary)

The `overview.md` synthesizes stable, high-level structure and links to supporting pages. It serves as the strategic entry point for a domain or the vault as a whole [WIKI.md:127-128]().

### Key Components
*   **Stability**: Unlike `hot.md`, the overview changes less frequently and focuses on the long-term structure of the knowledge base [WIKI.md:129-130]().
*   **Synthesis**: It provides a narrative synthesis rather than just a list of files, often mapping out the relationship between major concepts and entities.

**Sources:** [WIKI.md:127-130]()

---

## Summary Table: Navigation File Comparison

| File | Primary Audience | Update Frequency | Key Function |
| :--- | :--- | :--- | :--- |
| `index.md` | LLM & Human | Every Ingest/Save | Curated catalog; hierarchical discovery. |
| `log.md` | LLM | Every Operation | Logical operation history (LIFO). |
| `hot.md` | LLM | Every Session/Save | Bounded context cache for session resumption. |
| `overview.md` | Human | Milestone/Synthesis | High-level domain map and executive summary. |

**Sources:** [WIKI.md:103-130](), [docs/compound-vault-guide.md:41-43]()

---

# Page: Content Taxonomy (Entities, Concepts, Sources, Questions)

# Content Taxonomy (Entities, Concepts, Sources, Questions)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/wiki/references/frontmatter.md](skills/wiki/references/frontmatter.md)

</details>



This page defines the structural organization of the `wiki/` directory. It explains the purpose of each sub-folder, the frontmatter schemas used to categorize knowledge, and the navigation patterns that allow an LLM to traverse the vault efficiently.

## Taxonomy Overview

The `claude-obsidian` vault uses a strict folder-based taxonomy to separate different types of knowledge. This separation allows the system to apply specific linting rules, frontmatter validation, and visualization styles (such as graph color-coding) to each category.

### The Navigation Hierarchy

Knowledge is accessed through a hierarchical read path designed to minimize token consumption while maximizing context retrieval.

| Layer | File/Folder | Purpose |
| :--- | :--- | :--- |
| **0: Entry** | `wiki/hot.md` | Hot cache for immediate session context. |
| **1: Global** | `wiki/index.md` | Master catalog of all pages. |
| **2: Domain** | `wiki/<folder>/_index.md` | Sub-index for specific categories (e.g., Entities Index). |
| **3: Leaf** | `wiki/<folder>/<page>.md` | The actual knowledge content. |

**Sources:** [README.md:49-52](), [skills/wiki/references/frontmatter.md:27-31]()

---

## Folder Definitions & Schemas

### 1. Entities (`wiki/entities/`)
Used for specific, named instances of things. This includes people, organizations, products, repositories, and tools.
*   **Purpose:** To track the history, roles, and contributions of specific actors.
*   **Key Frontmatter:** `type: entity`, `entity_type`, `role`, `first_mentioned`.

**Entity Relationship Diagram**
```mermaid
graph TD
    subgraph "Code Entity Space"
        E_IDX["wiki/entities/_index.md"]
        E_SKILL["wiki-ingest"]
        E_FM["skills/wiki/references/frontmatter.md"]
    end

    subgraph "Natural Language Space"
        PERSON["'Andrej Karpathy' (Person)"]
        ORG["'OpenAI' (Organization)"]
        TOOL["'Claude Code' (Product/Tool)"]
    end

    E_IDX -- "references" --> E_PAGE["wiki/entities/EntityPage.md"]
    E_SKILL -- "extracts to" --> E_PAGE
    E_FM -- "defines schema for" --> E_PAGE
    E_PAGE -- "represents" --> PERSON
    E_PAGE -- "can represent" --> ORG
    E_PAGE -- "can represent" --> TOOL
```
**Sources:** [skills/wiki/references/frontmatter.md:55-59](), [README.md:159-165]()

### 2. Concepts (`wiki/concepts/`)
Used for abstract ideas, patterns, frameworks, and methodologies extracted from sources.
*   **Purpose:** To define the "how" and "why" of the domain.
*   **Key Frontmatter:** `type: concept`, `complexity` (basic/intermediate/advanced), `domain`, `aliases`.

**Sources:** [skills/wiki/references/frontmatter.md:9-25](), [skills/wiki/references/frontmatter.md:61-65]()

### 3. Sources (`wiki/sources/`)
Contains one page per raw source processed by the system. These are the "parent" pages for all extracted entities and concepts.
*   **Purpose:** To provide provenance and track where information originated.
*   **Key Frontmatter:** `type: source`, `source_type`, `author`, `url`, `sha256`, `key_claims`.

**Sources:** [skills/wiki/references/frontmatter.md:33-47](), [README.md:45-48]()

### 4. Comparisons (`wiki/comparisons/`)
Side-by-side analyses of two or more subjects (entities or concepts).
*   **Purpose:** To resolve "Which should I use?" questions and highlight trade-offs.
*   **Key Frontmatter:** `type: comparison`, `subjects` (list of wikilinks), `dimensions` (criteria), `assessment`.

**Sources:** [skills/wiki/references/frontmatter.md:67-75]()

### 5. Questions (`wiki/questions/`)
Stored answers to specific queries. If a user asks a complex question and the LLM synthesizes a high-quality answer, it is filed here.
*   **Purpose:** To prevent re-calculating complex syntheses.
*   **Key Frontmatter:** `type: question`, `question`, `assessment` (unsupported/provisional/accepted).

**Sources:** [skills/wiki/references/frontmatter.md:77-81](), [README.md:137-138]()

---

## Data Flow: From Source to Taxonomy

The ingestion process decomposes raw data into these taxonomic buckets, maintaining strict provenance.

**Ingestion Pipeline Diagram**
```mermaid
flowchart LR
    RAW["inbox/document.md"] --> SKILL["wiki-ingest"]
    
    subgraph "Taxonomy Filing"
        SKILL --> SRC["wiki/sources/"]
        SKILL --> ENT["wiki/entities/"]
        SKILL --> CON["wiki/concepts/"]
    end
    
    subgraph "Index Updates"
        SRC --> S_IDX["sources/_index.md"]
        ENT --> E_IDX["entities/_index.md"]
        CON --> C_IDX["concepts/_index.md"]
    end
    
    SKILL -- "updates" --> HOT["wiki/hot.md"]
    SKILL -- "populates" --> LEDGER["wiki/meta/ledgers/"]
```
**Sources:** [README.md:45-52](), [README.md:136-138](), [skills/wiki/references/frontmatter.md:93-94]()

---

## Frontmatter & Templating

The vault uses YAML frontmatter to ensure all new pages follow the correct schema for their type.

### Common Fields
All taxonomic pages share a set of universal fields:
*   `type`: The category (entity, concept, source, comparison, question, or meta) [skills/wiki/references/frontmatter.md:27-28]().
*   `title`: The human-readable display title [skills/wiki/references/frontmatter.md:12]().
*   `created`/`updated`: YYYY-MM-DD dates for staleness tracking [skills/wiki/references/frontmatter.md:13-14]().
*   `status`: Lifecycle state (seed, developing, mature, evergreen) [skills/wiki/references/frontmatter.md:29-31]().
*   `related`: A list of quoted wikilinks to other relevant pages [skills/wiki/references/frontmatter.md:18-19]().
*   `sources`: A list of quoted wikilinks to parent source pages [skills/wiki/references/frontmatter.md:20-21]().

### Constraints and Rules
1.  **Flat Structure:** Properties must remain flat; nested mappings are prohibited [skills/wiki/references/frontmatter.md:85]().
2.  **Quoted Links:** Wikilinks within YAML must be wrapped in double quotes [skills/wiki/references/frontmatter.md:88]().
3.  **Date Format:** Use `YYYY-MM-DD` exclusively [skills/wiki/references/frontmatter.md:86]().
4.  **No Manufactured Metadata:** If a source field (like `author`) is unknown, it must remain empty or `unknown` [skills/wiki/references/frontmatter.md:50-51]().

**Sources:** [skills/wiki/references/frontmatter.md:83-97]()

---

# Page: Source & Claim Ledger Files

# Source & Claim Ledger Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE_MANIFEST.json](RELEASE_MANIFEST.json)
- [SHA256SUMS](SHA256SUMS)
- [claude_obsidian/transaction.py](claude_obsidian/transaction.py)
- [tests/test_contracts.py](tests/test_contracts.py)

</details>



The Source and Claim Ledgers are the primary metadata structures for tracking the provenance, authority, and factual integrity of the vault knowledge base. Unlike the legacy `.raw/.manifest.json` which serves as a low-level file-delta tracker, these ledgers provide a semantic audit trail of where information came from and how it has been assessed.

## Overview & Purpose

The ledger system consists of two JSON files located in the `wiki/meta/ledgers/` directory:
1.  **Source Ledger (`source-ledger.json`)**: Tracks every external entity (URL, file, manual entry) that has contributed content to the vault.
2.  **Claim Ledger (`claim-ledger.json`)**: Tracks specific factual assertions extracted from sources, their current assessment state (e.g., accepted, contested), and their relationship to other evidence.

These ledgers enable the "compounding knowledge loop" by providing a durable record of evidence that survives even if the original source material is archived or updated.

Sources: [claude_obsidian/transaction.py:120-121](), [claude_obsidian/ledgers.py:1-15]()

## Data Schemas

The ledgers are governed by strict schemas enforced during every transaction to prevent metadata corruption.

### Source Ledger Schema
The `SOURCE_SCHEMA` tracks provenance metadata for every ingested item.

| Field | Type | Description |
| :--- | :--- | :--- |
| `source_id` | `string` | Unique identifier (usually derived from content hash). |
| `kind` | `enum` | `file`, `url`, or `manual`. |
| `authority` | `integer` | 1-5 scale of source reliability. |
| `added_at` | `iso8601` | Timestamp of initial ingestion. |
| `state` | `enum` | `active`, `deprecated`, or `archived`. |

### Claim Ledger Schema
The `CLAIM_SCHEMA` tracks individual atomic assertions.

| Field | Type | Description |
| :--- | :--- | :--- |
| `claim_id` | `string` | Unique identifier for the assertion. |
| `source_id` | `string` | Reference to the originating source. |
| `assessment` | `enum` | `accepted`, `provisional`, `contested`, `unsupported`, `deprecated`. |
| `evidence_relation` | `enum` | `supports`, `contradicts`, `context`. |
| `last_audit` | `iso8601` | Last time a `wiki-lint` or agent checked this claim. |

Sources: [claude_obsidian/ledgers.py:20-80]()

## Implementation & Data Flow

The population and maintenance of ledgers occur during the `wiki-ingest` and `wiki-lint` workflows. All mutations are wrapped in the `claude_obsidian/transaction.py` engine to ensure atomicity.

### Ingestion Pipeline
When a new source is processed, the `wiki-ingest` skill extracts metadata and appends entries to the ledgers via `ledgers.py`.

### Natural Language to Code Entity Space: Ingestion
This diagram maps the conceptual ingestion of a source to the underlying Python entities and ledger files.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Ingest this URL'"] --> B["Source Content"]
        B --> C["Factual Assertions"]
    end

    subgraph "Code Entity Space"
        D["wiki-ingest Skill"] -- "calls" --> E["claude_obsidian.ledgers.add_source()"]
        D -- "calls" --> F["claude_obsidian.ledgers.add_claim()"]
        
        E -- "validates" --> G["SOURCE_SCHEMA"]
        F -- "validates" --> H["CLAIM_SCHEMA"]
        
        G -- "writes" --> I["wiki/meta/ledgers/source-ledger.json"]
        H -- "writes" --> J["wiki/meta/ledgers/claim-ledger.json"]
        
        K["MutationLock"] -- "protects" --> I
        K -- "protects" --> J
    end
```
Sources: [claude_obsidian/ledgers.py:100-150](), [claude_obsidian/transaction.py:65-66]()

## Validation & Provenance Audit

The `wiki-lint` engine performs a "Provenance Freshness Audit" by cross-referencing the ledgers against the actual `.md` files in the vault.

### Key Validation Functions
*   **`LedgerValidationError`**: Raised when a ledger file violates its schema or contains broken internal references (e.g., a claim pointing to a non-existent source) [claude_obsidian/ledgers.py:154-160]().
*   **Stale Claim Detection**: `wiki-lint` identifies claims that haven't been audited within the configured threshold or whose source material has been marked as `deprecated`.

### Ledger vs. Legacy Manifest
The system maintains a clear distinction between technical file tracking and semantic knowledge tracking.

| Feature | Legacy `.raw/.manifest.json` | Source & Claim Ledgers |
| :--- | :--- | :--- |
| **Level** | Filesystem / Byte-level | Knowledge / Semantic-level |
| **Purpose** | Delta tracking & deduplication | Provenance & Truth tracking |
| **Storage** | Content hashes, file paths | Authority levels, assessments |
| **Audit** | `git status` / Hash check | `wiki-lint` / Agent review |

Sources: [claude_obsidian/transaction.py:100-105](), [claude_obsidian/ledgers.py:180-210]()

## Transactional Safety

Ledger files are designated as `_BOOTSTRAP_COMMON_PATHS` and are strictly managed by the transaction engine. They cannot be modified by "generic" operations; they require specific "ingest" or "migration" operation types to be mutated.

### Natural Language to Code Entity Space: Transactional Guarding
This diagram shows how the system prevents unauthorized or partial writes to the ledger files.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent tries to 'fix' a ledger manually"]
    end

    subgraph "Code Entity Space"
        B["claude_obsidian.transaction.apply_bundle()"]
        C["_RESERVED_WRITE_PATHS"]
        D["_WIKI_ONLY_OPERATIONS"]
        
        A -- "triggers" --> B
        B -- "checks" --> C
        C -- "contains" --> E["wiki/meta/ledgers/source-ledger.json"]
        
        B -- "validates" --> D
        D -- "blocks" --> F["'generic' type writes to Ledger"]
        
        G["JOURNAL_SCHEMA"] -- "records" --> H["Pre-mutation state"]
    end
```

Sources: [claude_obsidian/transaction.py:41-43](), [claude_obsidian/transaction.py:63-73](), [claude_obsidian/transaction.py:120-121]()

---

# Page: Templates & Sample Vault

# Templates & Sample Vault

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [bin/setup-vault.sh](bin/setup-vault.sh)
- [scripts/wiki-lock.sh](scripts/wiki-lock.sh)

</details>



This section documents the structural blueprints and test fixtures of `claude-obsidian`. It covers the `templates/vault/` directory (the deterministic scaffold for new vaults), the `examples/sample-vault/` fixture (a synthetic environment for testing), and the `_templates/` directory (Templater-compatible blueprints for note generation).

## Vault Scaffolding (`templates/vault/`)

The `templates/vault/` directory serves as the "DNA" for the `init` and `adopt` operations. When a user initializes a new vault, the `claude_obsidian.transaction.apply_bundle` function uses this directory as the source for the initial file structure [claude_obsidian/transaction.py:10-45]().

### Deterministic Scaffold Invariants
- **Directory Hierarchy**: Defines the mandatory folders (`wiki/`, `inbox/`, `.vault-meta/`, `scripts/`, `bin/`) that ensure skill compatibility [README.md:153-166]().
- **Core Navigation**: Includes the seed versions of `wiki/index.md`, `wiki/log.md`, `wiki/hot.md`, and `wiki/overview.md` [README.md:43-52]().
- **Obsidian Configuration**: Contains the `.obsidian/` directory with pre-configured `appearance.json`, `graph.json`, and CSS snippets to ensure the visual layer works out-of-the-box [.gitignore:2-8]().

Sources: [README.md:153-166](), [claude_obsidian/transaction.py:10-45](), [.gitignore:2-8]()

---

## Sample Vault Fixture (`examples/sample-vault/`)

The `examples/sample-vault/` directory is a pre-populated, synthetic vault used for integration testing and developer demonstrations. It differs from the scaffold by containing "dummy" knowledge—interconnected entities, concepts, and sources that allow testing of the `wiki-query` and `wiki-lint` skills without requiring a fresh ingestion.

### Role in Testing
The test suite (e.g., `tests/test_lint_engine.py`) often points to this fixture to verify that linting logic correctly identifies orphans or missing frontmatter in a "live" context [tests/test_lint_engine.py:1-50]().

**Vault Initialization Data Flow**
```mermaid
graph TD
    subgraph "Product Checkout"
        A["templates/vault/ (Static DNA)"]
        B["examples/sample-vault/ (Test Data)"]
    end

    subgraph "CLI Entrypoint"
        C["scripts/claude-obsidian.py init"]
        D["bin/setup-vault.sh --init"]
    end

    subgraph "User Environment"
        E["New User Vault"]
    end

    C --> A
    D --> C
    A -- "Transaction Engine" --> E
    B -- "Used by" --> F["GitHub Actions / CI"]
```
Sources: [bin/setup-vault.sh:1-20](), [README.md:98-115](), [claude_obsidian/transaction.py:10-45]()

---

## Templater Blueprints (`_templates/`)

The `_templates/` directory contains foundational blueprints used by the `save` skill and `wiki-ingest` skill to ensure structural consistency. These utilize [Templater](https://github.com/SilentVoid13/Templater) internal functions for metadata generation.

### Key Auto-Population Functions
- **`tp.file.title`**: Extracts the filename to populate the `title` YAML field and H1 header [_templates/entity.md:1-5]().
- **`tp.date.now("YYYY-MM-DD")`**: Generates ISO 8601 timestamps for `created` and `updated` fields [_templates/source.md:11-12]().

### Note Type Schemas

| Template | Primary Use | Key Fields |
| :--- | :--- | :--- |
| `entity.md` | People, Orgs, Repos | `entity_type`, `role`, `first_mentioned` |
| `concept.md` | Ideas, Frameworks | `complexity`, `domain`, `aliases` |
| `source.md` | Articles, PDFs, URLs | `source_type`, `url`, `key_claims` |
| `question.md` | Query Results | `question`, `answer_quality`, `confidence` |
| `comparison.md` | Synthesis | `subjects`, `dimensions`, `verdict` |

**Template Application Logic**
```mermaid
graph LR
    subgraph "Agent Skill"
        SK["save.md"] -- "triggers" --> TPL_ENG["Templater Engine"]
    end

    subgraph "Template Blueprints"
        TPL_ENG --> T1["_templates/entity.md"]
        TPL_ENG --> T2["_templates/concept.md"]
        TPL_ENG --> T3["_templates/source.md"]
    end

    subgraph "Code Entity (YAML)"
        T1 -- "sets" --> Y1["type: entity"]
        T2 -- "sets" --> Y2["type: concept"]
        T3 -- "sets" --> Y3["type: source"]
    end

    subgraph "Vault Storage"
        Y1 --> V1["wiki/entities/*.md"]
        Y2 --> V2["wiki/concepts/*.md"]
        Y3 --> V3["wiki/sources/*.md"]
    end
```
Sources: [_templates/entity.md:1-14](), [_templates/concept.md:1-14](), [_templates/source.md:1-18](), [_templates/question.md:1-12]()

---

## Universal Fields and Conventions

All templates share a "Universal Header" to enable vault-wide linting and graph visualization.

| Field | Purpose | Implementation |
| :--- | :--- | :--- |
| `created` | Temporal tracking | `tp.date.now("YYYY-MM-DD")` |
| `updated` | Cache invalidation | Initialized to creation date |
| `status` | Lifecycle stage | Defaults to `seed` or `developing` |
| `tags` | Folder categorization | e.g., `- entity` or `- source` |
| `related` | Manual graph edges | Empty list `[]` |
| `sources` | Provenance | Empty list `[]` |

**Implementation Note:** The `updated` field is initialized with the creation date [_templates/entity.md:8-8](). The `wiki-lint` skill uses the delta between `updated` and the current date to flag "stale" notes [README.md:165-165]().

Sources: [_templates/entity.md:7-13](), [_templates/source.md:11-17](), [_templates/question.md:6-12](), [README.md:165-165]()

---

# Page: Obsidian Configuration

# Obsidian Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/canvas/references/canvas-spec.md](skills/canvas/references/canvas-spec.md)
- [skills/wiki/references/css-snippets.md](skills/wiki/references/css-snippets.md)
- [skills/wiki/references/plugins.md](skills/wiki/references/plugins.md)

</details>



The `.obsidian/` directory contains the structural and visual configuration for the claude-obsidian vault. While the Python core and skills interact with Markdown files and JSON ledgers, the configuration files in `.obsidian/` define how a human user interacts with that data through the Obsidian interface. This includes UI layout, folder color-coding, plugin behavior, and graph visualization settings.

## Configuration Overview

The vault is configured to emphasize the hierarchical nature of the "LLM Wiki Pattern." It uses specific UI filters to hide implementation details (like skills and hooks) from the file explorer while highlighting the knowledge taxonomy through color-coded folders and custom callouts.

### System Layout to Code Entity Mapping

The following diagram bridges the high-level UI components to their respective configuration files and implementation scripts within the vault.

**Vault Configuration Map**
```mermaid
graph TD
    subgraph "Obsidian UI Layer"
        UI["Obsidian Interface"]
        FV["File Explorer"]
        GV["Graph View"]
        SN["CSS Snippets"]
        CNV["Canvas View"]
    end

    subgraph "Configuration Files (.obsidian/)"
        APP[".obsidian/app.json"]
        GRA[".obsidian/graph.json"]
        APPEAR[".obsidian/appearance.json"]
        SNIP[".obsidian/snippets/vault-colors.css"]
        WORK[".obsidian/workspace.json"]
    end

    subgraph "Skills & References"
        SK_CNV["skills/canvas/"]
        SPEC["canvas-spec.md"]
        PLUG["wiki/references/plugins.md"]
    end

    UI --> WORK
    FV --> APP
    GV --> GRA
    SN --> APPEAR
    APPEAR --> SNIP
    CNV --> SK_CNV
    SK_CNV --> SPEC
    UI -.-> PLUG
```
Sources: [skills/wiki/references/css-snippets.md:1-20](), [skills/canvas/references/canvas-spec.md:1-13](), [skills/wiki/references/plugins.md:1-10]()

---

## Appearance & CSS Snippets

The vault uses custom CSS to provide visual cues for the different types of knowledge stored in the wiki. This is managed via `appearance.json`, which enables specific snippets like `vault-colors.css`.

- **Vault Colors**: Implements a multi-color scheme to distinguish between `domains/`, `entities/`, `concepts/`, `sources/`, `questions/`, and `comparisons/` folders in the file explorer [skills/wiki/references/css-snippets.md:12-30]().
- **Custom Callouts**: Defines specific styling for `contradiction`, `gap`, `key-insight`, and `stale` callouts. These allow the LLM to flag data quality issues visually for the user [skills/wiki/references/css-snippets.md:33-49]().
- **Image Adjustments**: Support for `ITS-Image-Adjustments.css` allows for advanced image sizing via pipe syntax (e.g., `![[image.png|lp]]`).

For details, see [Appearance & CSS Snippets](#7.1).

## Community Plugins & Graph View

While claude-obsidian is designed to be "vanilla-first," specific plugins are recommended to enhance the knowledge loop.

- **Core Plugins**: Features like `Graph View`, `Canvas`, and `Properties` are central to the experience [skills/wiki/references/plugins.md:12-15]().
- **Community Plugins**: Recommended plugins include `Dataview` for dynamic indexing, `Templater` for note generation, and `Calendar` for temporal navigation [skills/wiki/references/plugins.md:31-33]().
- **Graph Groups**: The graph is configured with color groups that match the folder taxonomy (e.g., Blue for domains, Purple for entities, Yellow for concepts) [skills/wiki/references/css-snippets.md:59-71]().
- **CLI Transport**: The `wiki-cli` skill detects if the Obsidian CLI or Local REST API is available to perform UI-side actions like opening specific notes [skills/wiki/references/plugins.md:19-29]().

For details, see [Community Plugins & Graph View](#7.2).

---

## Canvas Integration

The `canvas` skill allows the agent to create and manipulate Obsidian Canvas files (`.canvas`). These are JSON files following the [JSON Canvas 1.0 specification](https://jsoncanvas.org/spec/1.0/).

**Canvas Entity Association**
```mermaid
graph LR
    subgraph "Canvas Logic"
        "Skill: /canvas" --> "ID Generator"
        "Skill: /canvas" --> "Auto-Positioning"
    end

    subgraph "Data Structures (JSON)"
        "ID Generator" --- HEX["16-char hex ID"]
        "Auto-Positioning" --- COORD["Coordinate System (x, y)"]
        HEX --- NODE["Node Type: text, file, group, link"]
        COORD --- EDGE["Edge: fromNode -> toNode"]
    end
```
Sources: [skills/canvas/references/canvas-spec.md:8-13](), [skills/canvas/references/canvas-spec.md:37-142](), [skills/canvas/references/canvas-spec.md:211-230]()

### Key Configuration Concepts
- **Coordinate System**: Canvas uses a system where `x` increases rightward and `y` increases downward. The origin `(0,0)` is the center of the viewport [skills/canvas/references/canvas-spec.md:17-32]().
- **Node Types**: Supports `text` (markdown), `file` (vault-relative paths), `group` (visual zones), and `link` (external URLs) [skills/canvas/references/canvas-spec.md:37-140]().
- **Color Palette**: Obsidian Canvas supports a fixed palette of 6 colors (Red, Orange, Yellow, Green, Blue, Purple) which the skill uses to categorize nodes [skills/canvas/references/canvas-spec.md:173-182]().

Sources: [skills/wiki/references/css-snippets.md:1-110](), [skills/wiki/references/plugins.md:1-48](), [skills/canvas/references/canvas-spec.md:1-232]()

---

# Page: Appearance & CSS Snippets

# Appearance & CSS Snippets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/wiki/references/css-snippets.md](skills/wiki/references/css-snippets.md)

</details>



The visual layer of the `claude-obsidian` vault is managed through a combination of Obsidian's core appearance settings and a set of specialized CSS snippets. These snippets provide semantic color-coding for the knowledge taxonomy, advanced grid layouts for Dataview queries, and precise control over image presentation.

## Configuration Overview

The `appearance.json` file serves as the manifest for the vault's visual modifications, explicitly enabling three primary CSS snippets that transform the standard Obsidian interface into a structured research environment. [ .obsidian/appearance.json:1-7]()

| File | Purpose |
| :--- | :--- |
| `.obsidian/appearance.json` | Manifest of enabled CSS snippets. |
| `.obsidian/snippets/vault-colors.css` | Semantic color-coding for folders and custom callouts. |
| `.obsidian/snippets/ITS-Dataview-Cards.css` | Grid-based card layouts for Dataview tables and lists. |
| `.obsidian/snippets/ITS-Image-Adjustments.css` | Extended markdown syntax for image sizing and positioning. |

The `app.json` file further refines the interface by hiding system-level directories like `agents/`, `commands/`, and `skills/` from the primary file explorer to reduce clutter. [ .obsidian/app.json:1-12]()

**Sources:**
- [.obsidian/appearance.json:1-7]()
- [.obsidian/app.json:1-12]()
- [skills/wiki/references/css-snippets.md:7-10]()

---

## Semantic Color Scheme (vault-colors.css)

The `vault-colors.css` snippet implements a high-contrast color scheme designed to help users and agents instantly identify the "type" of information based on its location in the file explorer. [ skills/wiki/references/css-snippets.md:1-5]()

### Folder Color-Coding
The snippet targets the `.nav-folder-title` class using attribute selectors `[data-path]` to apply specific hex codes to the directory tree. [ skills/wiki/references/css-snippets.md:23-30]()

| Category | Folder Path | Hex Color | Variable |
| :--- | :--- | :--- | :--- |
| **Synthesis/MOC** | `wiki/domains` | `#4fc1ff` | `--wiki-1` |
| **People/Orgs** | `wiki/entities` | `#c586c0` | `--wiki-2` |
| **Patterns/Ideas** | `wiki/concepts` | `#dcdcaa` | `--wiki-3` |
| **Literature** | `wiki/sources` | `#ce9178` | `--wiki-4` |
| **Queries** | `wiki/questions` | `#6a9955` | `--wiki-5` |
| **Analysis** | `wiki/comparisons` | `#d16969` | `--wiki-6` |
| **Metadata** | `wiki/meta` | `#569cd6` | `--wiki-7` |
| **Raw Data** | `.raw` | `#808080` | N/A |

**Sources:**
- [skills/wiki/references/css-snippets.md:12-30]()

### Custom Callouts
The vault extends Obsidian's native callout system with four semantic types used for knowledge auditing and synthesis. [ skills/wiki/references/css-snippets.md:74-76]() These render correctly only when `vault-colors.css` is enabled. [ skills/wiki/references/css-snippets.md:76-77]()

| Callout Type | Visual Indicator | Purpose |
| :--- | :--- | :--- |
| `contradiction` | Red / Alert Triangle | Signals conflicting claims between two sources. |
| `gap` | Beige / Help Circle | Identifies topics requiring further research. |
| `key-insight` | Blue / Lightbulb | Highlights critical takeaways in a synthesis. |
| `stale` | Gray / Clock | Flags information that may be outdated. |

**Sources:**
- [skills/wiki/references/css-snippets.md:33-48]()
- [skills/wiki/references/css-snippets.md:78-101]()

---

## Dataview Card Layouts (ITS-Dataview-Cards.css)

This snippet, authored by SlRvb, provides a "Card View" for Dataview queries, converting standard HTML tables into responsive grid layouts. [ ATTRIBUTION.md:15-24]() This is primarily used in the `wiki/index.md` and various `_index.md` files to display entities and sources as visual galleries.

### Implementation Logic
The layout is triggered by adding the CSS class `dvl-c` (Dataview List Cards) to the Dataview query container. The CSS redefines table elements as flex containers. [ .obsidian/snippets/ITS-Dataview-Cards.css:6-19]()

### Visual Transformation Flow
Title: "Dataview Table to Card Grid Transformation"
```mermaid
graph TD
    subgraph "InputSpace[Dataview_Query]"
        A["TABLE_field1,_field2"] --> B["CSS_Class:_.dvl-c"]
    end

    subgraph "CSSProcessing[ITS-Dataview-Cards.css]"
        B --> C[".table-view-table_>_tbody"]
        C --> D["display:_flex;_flex-wrap:_wrap;"]
        D --> E["flex:_1_0_150px;_(Card_Size)"]
    end

    subgraph "VisualOutput"
        E --> F["Grid_of_Cards"]
        F --> G["Shadow:_--background-modifier-box-shadow"]
    end
```

**Sources:**
- [.obsidian/snippets/ITS-Dataview-Cards.css:6-19]()
- [.obsidian/snippets/ITS-Dataview-Cards.css:38-57]()
- [ATTRIBUTION.md:15-24]()

---

## Image Adjustments (ITS-Image-Adjustments.css)

The `ITS-Image-Adjustments.css` snippet allows for precise control over image sizing and alignment using Obsidian's "pipe" syntax (e.g., `![[image.png|wsmall]]`). [ .obsidian/snippets/ITS-Image-Adjustments.css:1-4]()

### Sizing Scale
The snippet defines a standardized scale for both fixed-pixel and relative-percentage widths via CSS variables. [ .obsidian/snippets/ITS-Image-Adjustments.css:14-23]()

| Keyword | Fixed Width (Desktop) | Relative Width (Percentage) |
| :--- | :--- | :--- |
| `wmicro` | 70px | 10% |
| `wtiny` | 100px | 20% |
| `wsmall` | 200px | 30% |
| `wmed` | 500px | 60% |
| `wtall` | 700px | 85% |
| `wfull` | 100% | 100% |

### Syntax Mapping
Title: "Image Pipe Syntax to CSS Class Mapping"
```mermaid
graph LR
    subgraph "MarkdownSyntax"
        M1["![[img.png|wsmall]]"]
        M2["![[img.png|relative|wmed]]"]
        M3["![[img.png|ctr]]"]
    end

    subgraph "CSSSelectorMatching"
        M1 --> S1["img[alt*=wsmall]"]
        M2 --> S2["img[alt*=relative][alt*=wmed]"]
        M3 --> S3["img[alt~=ctr]"]
    end

    subgraph "PropertiesApplied"
        S1 --> P1["width:_var(--small)"]
        S2 --> P2["width:_var(--medium)"]
        S3 --> P3["margin:_auto;_display:_block;"]
    end
```

**Sources:**
- [.obsidian/snippets/ITS-Image-Adjustments.css:14-23]()
- [.obsidian/snippets/ITS-Image-Adjustments.css:108-134]()
- [.obsidian/snippets/ITS-Image-Adjustments.css:136-146]()
- [.obsidian/snippets/ITS-Image-Adjustments.css:227-232]()

---

## System Integration

The appearance layer is integrated into the vault lifecycle during the initial scaffold.

1.  **Scaffold Initiation**: The `wiki` skill applies these visual customizations to ensure the environment is immediately readable by the user. [ skills/wiki/references/css-snippets.md:1-5]()
2.  **Asset Management**: Core plugins like `graph` and `canvas` are enabled by default to leverage these styles. [ .obsidian/core-plugins.json:1-9]()
3.  **Agent Awareness**: The LLM is instructed to use the custom callouts (`[!contradiction]`, `[!gap]`) when performing research or linting tasks to maintain visual consistency. [ skills/wiki/references/css-snippets.md:85-101]()
4.  **Graph View Groups**: Users are guided to set graph colors matching the folder colors defined in `vault-colors.css` to ensure consistent mental mapping between the file explorer and the graph. [ skills/wiki/references/css-snippets.md:59-71]()

**Sources:**
- [skills/wiki/references/css-snippets.md:1-5]()
- [skills/wiki/references/css-snippets.md:59-71]()
- [skills/wiki/references/css-snippets.md:74-76]()
- [.obsidian/core-plugins.json:1-9]()

---

# Page: Community Plugins & Graph View

# Community Plugins & Graph View

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/verifier.md](agents/verifier.md)
- [scripts/detect-transport.sh](scripts/detect-transport.sh)
- [skills/wiki-cli/SKILL.md](skills/wiki-cli/SKILL.md)
- [skills/wiki/references/mcp-setup.md](skills/wiki/references/mcp-setup.md)

</details>



This page documents the pre-installed and recommended community plugins that form the visual and functional interface of the `claude-obsidian` vault. While Claude Code operates primarily on the file system, these plugins provide the human-centric layer for navigation, visualization, and manual data entry. It also details the `wiki-cli` transport detection mechanism used to interface with the official Obsidian CLI.

## Pre-installed Plugins

The vault comes with four core plugins pre-configured in `.obsidian/community-plugins.json`. These are essential for the "Visual PKM" experience.

| Plugin | Purpose | Key Feature |
| :--- | :--- | :--- |
| **Calendar** | Temporal navigation | Word count dots and task tracking in a sidebar calendar. |
| **Thino (Memos)** | Rapid capture | A Twitter-like stream for quick session notes and fleeting thoughts. |
| **Excalidraw** | Visual thinking | Infinite canvas for sketching, diagramming, and image annotation. |
| **Banners** | Aesthetics & Context | Header images for notes defined via frontmatter. |

### Configuration and Data Flow

Plugins store their state and user preferences in `data.json` files within their respective subdirectories in `.obsidian/plugins/`.

#### Calendar
The Calendar plugin is configured to show word counts and task completion status directly on the date grid.
*   **Word Count:** Displayed in the menu and calendar, with a dot representing every 250 words.
*   **Task Tracking:** Indicates incomplete tasks with a distinct color (`#d08770`).
*   **Locale:** Forced to `en-GB` with weeks starting on Monday.

#### Thino (Memos)
Thino is configured as the primary capture tool for session logs and fleeting thoughts.
*   **Storage:** Set to save memos into Daily Notes (`DAILY`).
*   **Metadata:** Uses `#memo` as a marker for fetching entries.
*   **Agent Integration:** The configuration includes routing for `claude`, `codex`, and `gemini` CLI agents, allowing Thino to act as a bridge between the UI and terminal-based LLMs.

#### Banners
The Banners plugin allows for header images by reading a `banner:` field in the note frontmatter. Its styles define the layout and height of these images.

**Sources:** `agents/verifier.md:52-55`()

---

## Graph View & Physics

The vault includes a customized `graph.json` to visualize the compounding knowledge loop.

### Color Groups
The graph is color-coded by directory to match the `vault-colors.css` theme:
*   **Entities:** Green (e.g., `wiki/entities/`)
*   **Concepts:** Blue (e.g., `wiki/concepts/`)
*   **Sources:** Yellow (e.g., `wiki/sources/`)
*   **Questions:** Red (e.g., `wiki/questions/`)

### Physics Settings
Physics are tuned for high-density connection discovery:
*   **Repulsion:** Increased to prevent node overlapping in large clusters.
*   **Link Strength:** Set to pull related entities closer than general concepts.

---

## Obsidian CLI & Transport Detection

The `wiki-cli` skill provides a read-only transport layer using the official Obsidian CLI binary.

### Transport Detection Logic
The `scripts/detect-transport.sh` script is responsible for identifying the `obsidian` binary and verifying its usability. It follows a strict "fail-closed" policy where binary presence alone does not guarantee capability [[scripts/detect-transport.sh:4-6]]().

1.  **Identity Binding:** The script binds the exact vault device and inode to prevent traversal attacks [[scripts/detect-transport.sh:122-140]]().
2.  **Peeking:** The `--peek` flag allows read-only probing without modifying `.vault-meta` [[scripts/detect-transport.sh:13-14]]().
3.  **Persistence:** If forced or stale, it writes a `transport.json` snapshot containing the `preferred` transport and `available` capabilities [[scripts/detect-transport.sh:142-206]]().

### Read & Search Operations
When `available.cli.usable` is true, the system uses the CLI for:
*   **Read:** `obsidian read path="$NOTE"` [[skills/wiki-cli/SKILL.md:51]]().
*   **Search:** `obsidian search query="$QUERY"` [[skills/wiki-cli/SKILL.md:52]]().

**Mutation Boundary:** All mutations (create, write, delete) are strictly forbidden through the CLI transport and must go through the Python `claude_obsidian` transaction core [[skills/wiki-cli/SKILL.md:60-66]]().

**Sources:** `scripts/detect-transport.sh:1-206`(), `skills/wiki-cli/SKILL.md:1-76`(), `skills/wiki/references/mcp-setup.md:1-16`()

---

## Recommended Additional Plugins

Three additional plugins are highly recommended for the full "LLM Wiki" workflow.

### 1. Dataview
Used to generate dynamic dashboards. It allows the vault to treat folders like `wiki/entities/` as a database for automated indexing.

### 2. Templater
Essential for the `save` skill. It handles the expansion of variables (e.g., `tp.date.now`) when Claude or a user creates a new note from the `_templates/` folder.

### 3. Obsidian Git
Provides the version control backbone. This is critical for maintaining the history of the knowledge base and is often triggered by session lifecycle hooks.

### 4. Smart Connections
Recommended for local RAG-like capabilities within the Obsidian UI, complementing the `wiki-retrieve` skill's BM25 pipeline.

---

## System Integration Diagrams

The following diagrams bridge the gap between the user-facing plugin features and the underlying code implementation.

**Transport Detection & Transport Space**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "User Request" -->|"Check Obsidian CLI"| "Transport Detection"
    end

    subgraph "Code_Entity_Space"
        "Transport Detection" -->|"Executes"| DETECT_SH["scripts/detect-transport.sh"]
        DETECT_SH -->|"Resolves"| RESOLVE_V["claude_obsidian.paths:resolve_vault_root"]
        DETECT_SH -->|"Probes"| CLI_BIN["obsidian binary"]
        DETECT_SH -->|"Writes"| TRANS_JSON[".vault-meta/transport.json"]
    end

    subgraph "Skill_Space"
        SKILL_CLI["skills/wiki-cli/SKILL.md"] -->|"Reads"| TRANS_JSON
    end
```
**Sources:** `scripts/detect-transport.sh:91-108`(), `skills/wiki-cli/SKILL.md:21-43`()

**Plugin & Data Persistence Flow**
```mermaid
graph LR
    subgraph "Obsidian_UI_Space"
        UI_MEMO["Thino Feed"]
        UI_CAL["Calendar"]
    end

    subgraph "Code_Entity_Space"
        ID_THI["thino"]
        ID_CAL["calendar"]
        
        CONF_THI[".obsidian/plugins/thino/data.json"]
        CONF_CAL[".obsidian/plugins/calendar/data.json"]
    end

    subgraph "Verification_Space"
        VERIFIER["agents/verifier.md"]
    end

    UI_MEMO --- ID_THI --- CONF_THI
    UI_CAL --- ID_CAL --- CONF_CAL
    VERIFIER -->|"Validates Separation"| CONF_THI
    VERIFIER -->|"Validates Separation"| CONF_CAL
```
**Sources:** `agents/verifier.md:52-55`(), `skills/wiki-cli/SKILL.md:60-66`()

---

# Page: MCP & REST API Integration

# MCP & REST API Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/wiki/references/mcp-setup.md](skills/wiki/references/mcp-setup.md)
- [skills/wiki/references/rest-api.md](skills/wiki/references/rest-api.md)

</details>



This page provides a high-level overview of the integration paths available to connect Claude Code (or other LLM agents) to an Obsidian vault. By leveraging the **Model Context Protocol (MCP)** or the **Local REST API**, the agent gains the ability to read and search your knowledge base programmatically.

### Integration Overview

The `claude-obsidian` system supports two primary methods for interacting with the vault:
1.  **MCP (Model Context Protocol):** A standardized protocol that exposes vault operations as "tools" directly to the LLM.
2.  **REST API:** Direct HTTP-based interaction with the Obsidian application via the **Local REST API** community plugin.

#### Selection Policy & Safety
The system prioritizes **direct filesystem reads** for portability and least privilege [skills/wiki/references/mcp-setup.md:9](). MCP or REST adapters are considered only when specific capabilities (like complex searches or remote access) are required and explicitly approved [skills/wiki/references/mcp-setup.md:12-13](). Importantly, all vault mutations must remain within a `claude-obsidian` transaction to ensure journaling and recovery are enforced; external transports must not bypass these safety mechanisms [skills/wiki/references/mcp-setup.md:14-15]().

#### System Integration Flow

The following diagram illustrates how the Claude agent bridges the gap between natural language requests and the underlying code entities/files via these integration paths.

**Integration Path Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt: 'Search my vault for research'"]
    end

    subgraph "Claude Agent Space"
        Claude["Claude Code / Agent"]
        BashTool["Bash Tool (Standard)"]
    end

    subgraph "Code Entity Space (Integration Layer)"
        MCP_Srv["MCP Server (mcp-obsidian / MCPVault)"]
        REST_Plugin["Local REST API Plugin (Port 27124)"]
        ObsidianCLI["Obsidian CLI (v1.12+)"]
    end

    subgraph "Vault Filesystem Space"
        IndexFile["wiki/index.md"]
        RawDir[".raw/"]
        Ledger["wiki/meta/ledgers/source-ledger.json"]
    end

    User --> Claude
    Claude -- "Calls Tool" --> MCP_Srv
    Claude -- "Executes curl" --> BashTool
    Claude -- "Executes command" --> BashTool

    MCP_Srv -- "HTTPS Request" --> REST_Plugin
    BashTool -- "curl -s" --> REST_Plugin
    BashTool -- "cli read" --> ObsidianCLI

    REST_Plugin --> IndexFile
    ObsidianCLI --> IndexFile
    MCP_Srv -.-> Ledger
```
Sources: [skills/wiki/references/mcp-setup.md:1-15](), [skills/wiki/references/rest-api.md:3-5](), [skills/wiki/references/mcp-setup.md:37-42]()

---

### MCP Setup

The Model Context Protocol (MCP) allows the agent to treat your notes as a structured database. 

There are four main options for integration:
*   **Option A: mcp-obsidian (REST API based):** Connects to the Local REST API plugin. Requires careful TLS handling [skills/wiki/references/mcp-setup.md:30]().
*   **Option B: MCPVault (Filesystem based):** Interacts directly with vault files on disk, bypassing the need for a running Obsidian instance.
*   **Option C: Direct REST API:** Using `curl` commands directly via the agent's bash capabilities [skills/wiki/references/rest-api.md:15]().
*   **Option D: Obsidian CLI:** The official read surface for Obsidian v1.12+ [skills/wiki/references/mcp-setup.md:10-11]().

For a step-by-step configuration guide for each option, see **[MCP Setup (mcp-obsidian & MCPVault)](#8.1)**.

Sources: [skills/wiki/references/mcp-setup.md:1-42]()

---

### REST API Quick Reference

The **Local REST API** is an optional third-party plugin. `claude-obsidian` uses it primarily as a **read and search transport** [skills/wiki/references/rest-api.md:3-4, 20-21](). It is never used as a mutation transport for creating or deleting files, as those actions must be governed by the `claude_obsidian.transaction` engine [skills/wiki/references/rest-api.md:25-28]().

**REST API Entity Mapping**
```mermaid
graph LR
    subgraph "HTTP Request (Code Entity)"
        REQ_GET["GET /vault/wiki/index.md"]
        REQ_SEARCH["POST /search/"]
    end

    subgraph "Local REST API Plugin"
        Auth["Authorization: Bearer <KEY>"]
        TLS["TLS Verification"]
    end

    subgraph "Vault Action"
        Read["Read File"]
        Query["Search/Dataview"]
    end

    REQ_GET --> Auth
    REQ_SEARCH --> Auth
    Auth --> TLS
    TLS --> Read
    TLS --> Query
```
Sources: [skills/wiki/references/rest-api.md:1-32](), [skills/wiki/references/mcp-setup.md:24-36]()

For a complete list of `curl` patterns and safety requirements, see **[REST API Quick Reference](#8.2)**.

---

### Key Integration Files

| Path | Purpose |
| :--- | :--- |
| `skills/wiki/references/mcp-setup.md` | Policy and verification for external read transports [skills/wiki/references/mcp-setup.md:1-42](). |
| `skills/wiki/references/rest-api.md` | Safety contract and allowed roles for the REST adapter [skills/wiki/references/rest-api.md:1-32](). |

Sources: [skills/wiki/references/mcp-setup.md:1-5](), [skills/wiki/references/rest-api.md:1-5]()

---

# Page: MCP Setup (mcp-obsidian & MCPVault)

# MCP Setup (mcp-obsidian & MCPVault)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/wiki/references/mcp-setup.md](skills/wiki/references/mcp-setup.md)

</details>



This page provides technical instructions for integrating Claude with an Obsidian vault using the Model Context Protocol (MCP). While the `claude-obsidian` plugin can operate using standard file system commands, MCP enables more sophisticated interactions such as frontmatter patching, semantic search, and direct note manipulation without manual copy-pasting [README.md:175-177]().

## Integration Overview

There are four primary methods for connecting Claude to your Obsidian vault. The choice depends on your Obsidian version, security requirements, and whether you prefer a REST API or direct filesystem access.

| Option | Method | Core Dependency | Best For |
| :--- | :--- | :--- | :--- |
| **A** | `mcp-obsidian` | Local REST API Plugin | Feature-rich interaction, frontmatter patching. |
| **B** | `MCPVault` | Node.js (`npx`) | Filesystem-based, no Obsidian plugins required. |
| **C** | `curl` | Local REST API Plugin | Environments where MCP is not available. |
| **D** | `Obsidian CLI` | Obsidian v1.12+ | Native, secure, and no-middleware setup. |

Sources: [skills/wiki/references/mcp-setup.md:3-8](), [skills/wiki/references/mcp-setup.md:78-80]()

---

## Selection Policy & Transport Hierarchy

The system follows a strict hierarchy for transport selection to maintain portability and the principle of least privilege:

1.  **Direct Filesystem:** Default baseline for maximum portability [skills/wiki/references/mcp-setup.md:9]().
2.  **Official Obsidian CLI:** Used read-only when `detect-transport.sh --peek` reports it as usable [skills/wiki/references/mcp-setup.md:10-11]().
3.  **MCP/REST Adapters:** Only considered when specific capabilities (like live graph updates) are required and explicitly approved [skills/wiki/references/mcp-setup.md:12-13]().

Regardless of the transport used, all vault mutations must remain within a `claude-obsidian` operation transaction to ensure `expected_hashes`, journaling, and recovery logic are not bypassed [skills/wiki/references/mcp-setup.md:14-15]().

Sources: [skills/wiki/references/mcp-setup.md:1-15]()

---

## Option A: mcp-obsidian (REST API Based)

This integration uses the `mcp-obsidian` server to bridge Claude to the **Local REST API** community plugin. It is the most feature-complete option for versions of Obsidian prior to v1.12.

### 1. Plugin Preparation
Before configuring MCP, you must manually enable the API in Obsidian:
1.  Navigate to `Settings` > `Community Plugins` and disable **Restricted Mode** [skills/wiki/references/mcp-setup.md:14]().
2.  Install and enable the **Local REST API** plugin [skills/wiki/references/mcp-setup.md:15]().
3.  Copy the **API Key** from the plugin settings [skills/wiki/references/mcp-setup.md:16]().
4.  The plugin runs on `https://127.0.0.1:27124` with a self-signed certificate [skills/wiki/references/mcp-setup.md:18]().

### 2. MCP Configuration
Execute the following command in your terminal to register the server:

```bash
claude mcp add-json obsidian-vault '{
  "type": "stdio",
  "command": "uvx",
  "args": ["mcp-obsidian"],
  "env": {
    "OBSIDIAN_API_KEY": "<YOUR_KEY>",
    "OBSIDIAN_HOST": "127.0.0.1",
    "OBSIDIAN_PORT": "27124",
    "NODE_TLS_REJECT_UNAUTHORIZED": "0"
  }
}' --scope user
```
[docs/install-guide.md:186-196](), [skills/wiki/references/mcp-setup.md:34-44]()

> [!warning] Security Note
> The `NODE_TLS_REJECT_UNAUTHORIZED: "0"` flag is required because the Local REST API uses self-signed certificates. This disables TLS verification for the MCP process. It is considered safe for `127.0.0.1` (loopback) but should never be used for remote connections [skills/wiki/references/mcp-setup.md:27-28](), [skills/wiki/references/mcp-setup.md:47-48]().

### Data Flow: Option A
The following diagram illustrates how Claude communicates with the vault via the REST API.

**Diagram: REST API Bridge**
```mermaid
graph TD
    subgraph "Claude_Runtime"
        A["Claude_Code_Agent"] -- "JSON-RPC" --> B["mcp-obsidian_uvx"]
    end

    subgraph "Obsidian_Application"
        B -- "HTTPS_Self-Signed" --> C["Local_REST_API_Plugin"]
        C -- "Vault_Access" --> D["Obsidian_Vault_Files"]
    end

    subgraph "Logic_Entities"
        C -- "executes" --> E["patch_frontmatter"]
        C -- "executes" --> F["append_under_heading"]
    end
```
Sources: [skills/wiki/references/mcp-setup.md:29-51](), [docs/install-guide.md:179-196]()

---

## Option B: MCPVault (Filesystem Based)

`MCPVault` interacts directly with the vault files on disk using Node.js. It does not require any Obsidian plugins or a running Obsidian instance to perform read/write operations.

### Configuration
Run the following command, replacing `/path/to/your/vault` with the absolute path:

```bash
claude mcp add-json obsidian-vault '{
  "type": "stdio",
  "command": "npx",
  "args": ["-y", "@bitbonsai/mcpvault@latest", "/path/to/your/vault"]
}' --scope user
```
[docs/install-guide.md:202-207](), [skills/wiki/references/mcp-setup.md:59-63]()

### Available Tools
`MCPVault` exposes specific functions to Claude:
*   `search_notes`: Uses BM25 algorithm for content searching [skills/wiki/references/mcp-setup.md:68]().
*   `read_note` / `create_note` / `update_note`: Standard CRUD operations [skills/wiki/references/mcp-setup.md:68]().
*   `get_frontmatter` / `update_frontmatter`: Specialized YAML handling [skills/wiki/references/mcp-setup.md:68]().
*   `list_all_tags` / `read_multiple_notes`: Batch and metadata operations [skills/wiki/references/mcp-setup.md:68]().

---

## Option D: Obsidian CLI (Native Integration)

Introduced in Obsidian v1.12, the native CLI allows Claude to perform vault operations via the standard `bash` tool without a persistent MCP server. This is the recommended method for modern installations [skills/wiki/references/mcp-setup.md:3-5]().

### Verification
Check if the CLI is available on your system:
```bash
# Standard installation
which obsidian-cli 2>/dev/null && obsidian-cli --version

# Flatpak (Linux)
flatpak run md.obsidian.Obsidian --cli --version
```
[skills/wiki/references/mcp-setup.md:83-86]()

### Implementation via Bash
Claude uses the following command patterns to manage the wiki:
*   **Read:** `obsidian-cli read /path/to/vault wiki/index.md` [skills/wiki/references/mcp-setup.md:95]()
*   **Write:** `obsidian-cli write /path/to/vault wiki/new-note.md < content.md` [skills/wiki/references/mcp-setup.md:98]()
*   **Search:** `obsidian-cli search /path/to/vault "query term"` [skills/wiki/references/mcp-setup.md:101]()

### Comparison: CLI vs. MCP
The CLI is the recommended path for v1.12+ users as it avoids TLS workarounds, survives Obsidian restarts, and works identically across desktop and headless environments [skills/wiki/references/mcp-setup.md:104-109]().

---

## The --scope user Flag

When adding MCP servers, the `--scope user` flag is critical. It ensures that the `obsidian-vault` configuration is stored in the global Claude configuration, making the vault accessible across all Claude Code projects, not just the current directory [skills/wiki/references/mcp-setup.md:117-120]().

This enables the **Cross-Project Power Move**, where Claude can pull context from a centralized knowledge vault while working in a separate code repository [README.md:140-146]().

---

## Verification & Troubleshooting

Report adapter readiness only after a harmless read probe succeeds. Binary or configuration presence alone indicates `available`, not `verified` [skills/wiki/references/mcp-setup.md:39-41]().

1.  **List Servers:** `claude mcp list` — confirms the server is registered [skills/wiki/references/mcp-setup.md:128]().
2.  **Check Configuration:** `claude mcp get obsidian-vault` — verifies the vault path or API URL is correct [skills/wiki/references/mcp-setup.md:129]().
3.  **Session Status:** Type `/mcp` inside a Claude Code session to check active connection status [skills/wiki/references/mcp-setup.md:132]().
4.  **Functional Test:** Ask Claude: *"List all notes in my wiki folder."* [skills/wiki/references/mcp-setup.md:134]()

### Data Flow: Setup Verification Logic
The following diagram shows the sequence when verifying the environment.

**Diagram: Setup Verification Flow**
```mermaid
sequenceDiagram
    participant U as User
    participant C as Claude_Agent
    participant B as Bash_MCP_Layer
    participant V as Vault_State

    U->>C: "/wiki"
    C->>B: "Check obsidian-cli or Local REST API"
    B-->>C: "Available / Unavailable"
    C->>B: "claude mcp list"
    B-->>C: "List of active servers"
    C->>B: "ls -d .obsidian/"
    B-->>V: "Check for vault config"
    V-->>B: "Exists"
    C->>U: "Report: Vault OK, MCP OK"
```
Sources: [docs/install-guide.md:80-86](), [skills/wiki/references/mcp-setup.md:37-42](), [skills/wiki/references/mcp-setup.md:123-135]()

---

# Page: REST API Quick Reference

# REST API Quick Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/wiki/references/rest-api.md](skills/wiki/references/rest-api.md)

</details>



This page provides a technical reference for interacting with the Obsidian vault via the **Local REST API** plugin. This integration path is used when Model Context Protocol (MCP) tools are unavailable or when precise, scriptable control over vault resources is required through the `bash` tool.

## Infrastructure Overview

The Local REST API integration relies on a community plugin that exposes Obsidian's internal functions over a local HTTPS server. In the `claude-obsidian` architecture, this is treated as an optional adapter with specific safety constraints.

| Component | Detail |
| :--- | :--- |
| **Default Port** | `27124` [skills/wiki/references/rest-api.md:3-4]() |
| **Protocol** | HTTPS (Self-signed certificate) [skills/wiki/references/rest-api.md:15-16]() |
| **Authentication** | Bearer Token (API Key) [skills/wiki/references/rest-api.md:11-12]() |
| **Primary Role** | Read and Search operations only [skills/wiki/references/rest-api.md:20-23]() |

### Safety and Mutation Policy
The `claude-obsidian` safety contract for the REST adapter strictly limits its role. While the API supports mutations (create, replace, patch), these are explicitly **outside the adapter contract** for this product [skills/wiki/references/rest-api.md:25-28](). All vault changes must instead flow through the `claude_obsidian.transaction.v1` engine to ensure journaling, expected hashes, and recovery are enforced [skills/wiki/references/rest-api.md:27-28]().

### Data Flow: Request to Obsidian
The following diagram illustrates how a `curl` command from the Claude Code environment reaches the Obsidian filesystem.

**REST API Request Flow**
```mermaid
graph TD
    subgraph "Claude_Code_Environment"
        A["Claude_LLM"] -- "Generates Bash Tool Call" --> B["Bash_Shell"]
        B -- "Executes curl -sk" --> C["Local_Network_Interface"]
    end

    subgraph "Obsidian_Application"
        C -- "HTTPS Request (Port 27124)" --> D["Local_REST_API_Plugin"]
        D -- "Verify Bearer Token" --> E{"Authorized?"}
        E -- "Yes" --> F["Obsidian_Internal_API"]
        F -- "Read/Write" --> G["Vault_Filesystem"]
        E -- "No" --> H["401_Unauthorized"]
    end
```
Sources: [skills/wiki/references/rest-api.md:1-24]()

---

## File Operations

The API maps the vault structure directly to the URL path under the `/vault/` endpoint.

### Reading and Listing
To retrieve the content of a file or list the contents of a directory, a `GET` request is used.

*   **Read File**: `GET /vault/path/to/file.md`
*   **List Folder**: `GET /vault/path/to/folder/`

### Writing and Appending
Although discouraged in favor of the `transaction.py` engine, the API supports the following patterns:

| Operation | HTTP Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| **Create/Replace** | `PUT` | `/vault/wiki/page.md` | Overwrites existing content or creates new file. |
| **Append** | `POST` | `/vault/wiki/log.md` | Adds content to the bottom of the file. |

Sources: [skills/wiki/references/rest-api.md:20-31]()

---

## Advanced Patching Operations

The `PATCH` method allows for surgical updates to specific parts of a Markdown file without re-uploading the entire document. This is controlled via custom HTTP headers.

### Frontmatter Modification
To update a single YAML field in the note's frontmatter (such as the `status` or DragonScale `address`), use the `Target-Type: frontmatter` header.

```bash
curl -sk -X PATCH \
  -H "Authorization: Bearer $KEY" \
  -H "Operation: replace" \
  -H "Target-Type: frontmatter" \
  -H "Target: status" \
  -H "Content-Type: application/json" \
  --data '"mature"' \
  "https://127.0.0.1:27124/vault/wiki/concepts/Name.md"
```

### Heading-Specific Appends
To insert content under a specific Markdown heading (e.g., adding a new link to a "Connections" section), use the `Target-Type: heading` header.

```bash
curl -sk -X PATCH \
  -H "Authorization: Bearer $KEY" \
  -H "Operation: append" \
  -H "Target-Type: heading" \
  -H "Target: Connections" \
  -H "Content-Type: text/markdown" \
  --data "- [[New Page]]" \
  "https://127.0.0.1:27124/vault/wiki/entities/Name.md"
```
Sources: [skills/wiki/references/rest-api.md:25-31]()

---

## Search and Query Endpoints

The plugin provides access to both simple keyword search and complex metadata queries via the Dataview engine.

### Simple Keyword Search
Performs a basic search across the vault and returns matching file paths.
*   **Endpoint**: `POST /search/simple/`
*   **Query Param**: `?query=term`

### Dataview Query Language (DQL)
If the Dataview plugin is installed, Claude can execute complex queries to aggregate metadata across the wiki, which is essential for `wiki-lint` and dashboard generation.

**Code-to-System Mapping: Query Execution**
```mermaid
graph LR
    subgraph "Request_Construction"
        A["curl_POST"] -- "Content-Type: application/vnd.olrapi.dataview.dql+txt" --> B["API_Endpoint: /search/"]
    end

    subgraph "Obsidian_Processing"
        B --> C["Local_REST_API_Plugin"]
        C --> D["Dataview_Plugin_Engine"]
        D -- "Parse DQL" --> E["Vault_Index"]
        E -- "Return JSON Results" --> C
    end
```
Sources: [skills/wiki/references/rest-api.md:20-23]()

---

## Command Summary Table

| Goal | Method | URL Path | Key Headers / Data |
| :--- | :--- | :--- | :--- |
| **List All Tags** | `GET` | `/tags/` | N/A |
| **Create Note** | `PUT` | `/vault/{path}` | `Content-Type: text/markdown` |
| **Update Field** | `PATCH` | `/vault/{path}` | `Target-Type: frontmatter`, `Target: {field}` |
| **Query Vault** | `POST` | `/search/` | `Content-Type: ...dataview.dql+txt` |
| **Append to Log** | `POST` | `/vault/wiki/log.md` | `Content-Type: text/markdown` |

Sources: [skills/wiki/references/rest-api.md:1-32]()

---

# Page: Multi-Agent & Cross-Platform Support

# Multi-Agent & Cross-Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/claude-obsidian.mdc](.cursor/rules/claude-obsidian.mdc)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.windsurf/rules/claude-obsidian.md](.windsurf/rules/claude-obsidian.md)
- [AGENTS.md](AGENTS.md)
- [ATTRIBUTION.md](ATTRIBUTION.md)
- [GEMINI.md](GEMINI.md)
- [LICENSE](LICENSE)

</details>



The `claude-obsidian` ecosystem is designed to be runtime-agnostic. While it ships as a **Claude Code** plugin, it implements the **Agent Skills** standard to provide identical functionality across various AI IDEs and CLI agents. This page provides a high-level overview of how these skills are shared across platforms and how the **Cross-Project Referencing** pattern allows a single Obsidian vault to serve as a persistent memory layer for multiple independent codebases.

### Multi-Agent Architecture

The core logic of the system resides in the `skills/` directory, where each capability (ingest, query, research) is defined in a `SKILL.md` file [AGENTS.md:39-42](). These files follow a standardized format that modern AI agents can parse to understand their own capabilities and trigger phrases. The standard-library `claude_obsidian/` core ensures that behavior remains consistent regardless of the host environment [AGENTS.md:3-6]().

#### System Entity Mapping: Agent Runtimes to Code Entities

The following diagram illustrates how different AI agents interact with the shared `skills/` and `hooks/` infrastructure.

**Agent-to-Skill Dispatch Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        User["User Prompt"]
    end

    subgraph "AgentRuntimes" ["Agent Runtimes"]
        CC["Claude Code"]
        GC["Gemini CLI"]
        CU["Cursor / Windsurf"]
        CP["GitHub Copilot"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (claude-obsidian)"]
        SK["skills/ directory"]
        HK["hooks/hooks.json"]
        BS["Bootstrap Files"]
        
        subgraph "CoreSkills" ["Core Skills"]
            W["skills/wiki/SKILL.md"]
            WI["skills/wiki-ingest/SKILL.md"]
            WQ["skills/wiki-query/SKILL.md"]
        end
    end

    User --> CC & GC & CU & CP
    
    CC -- "plugin.json" --> HK
    GC -- "setup-multi-agent.sh" --> SK
    CU -- ".cursorrules / rules.md" --> SK
    CP -- "copilot-instructions.md" --> BS
    
    SK --> W & WI & WQ
```
**Sources:** [AGENTS.md:37-48](), [GEMINI.md:1-11](), [.cursor/rules/claude-obsidian.mdc:1-30]()

---

### Gemini CLI & Other Agent Runtimes

For CLI-based agents like **Gemini CLI**, the system uses a symlink-based discovery pattern. By linking the `skills/` directory into the agent's local configuration folder (e.g., `~/.gemini/skills/`), the agent gains access to the full suite of operations including `wiki-ingest`, `wiki-query`, and `autoresearch` [GEMINI.md:6-11]().

A dedicated installer script, `bin/setup-multi-agent.sh`, automates this process by creating idempotent symlinks for supported platforms [GEMINI.md:8-11](). The `AGENTS.md` file serves as the canonical host-neutral contract that all these runtimes follow [AGENTS.md:1-7]().

For details, see [Gemini CLI & Other Agent Runtimes](#9.1).

**Sources:** [GEMINI.md:1-25](), [AGENTS.md:1-7]()

---

### Cursor, Windsurf & GitHub Copilot Configuration

IDE-based agents utilize specific "Rules" or "Instructions" files to understand the project context and available skills. These files serve as the entry point for the agent to discover the **LLM Wiki Pattern**.

| Agent | Configuration File | Discovery Mechanism |
|-------|-------------------|---------------------|
| **Cursor** | `.cursor/rules/claude-obsidian.mdc` | Global `.mdc` rule with `alwaysApply: true` [.cursor/rules/claude-obsidian.mdc:1-9]() |
| **Windsurf** | `.windsurf/rules/claude-obsidian.md` | Cascade rules file pointing to `AGENTS.md` [.windsurf/rules/claude-obsidian.md:1-7]() |
| **GitHub Copilot** | `.github/copilot-instructions.md` | Repository-level instructions for OFM and YAML [.github/copilot-instructions.md:1-20]() |

These files explicitly instruct the agent to resolve the user vault before reading context or mutating knowledge, ensuring that the product source and user data remain separate [.cursor/rules/claude-obsidian.mdc:13-18]().

For details, see [Cursor, Windsurf & GitHub Copilot Configuration](#9.2).

**Sources:** [.cursor/rules/claude-obsidian.mdc:1-33](), [.windsurf/rules/claude-obsidian.md:1-16](), [.github/copilot-instructions.md:1-20]()

---

### Windows & WSL Platform Guide

While `claude-obsidian` is portable, it has specific constraints on Windows. Native Windows environments are generally treated as read-only for knowledge mutations due to filesystem and symlink complexities; full write support and the `make test` suite require **WSL (Windows Subsystem for Linux)**. The system handles CRLF normalization and `O_BINARY` flags to ensure cross-platform compatibility.

For details, see [Windows & WSL Platform Guide](#9.3).

---

### Cross-Project Referencing

The "Force-Multiplier" pattern allows you to use `claude-obsidian` as a centralized knowledge base for multiple external projects. Instead of duplicating the vault, external projects point to the `claude-obsidian` directory to leverage its compounding memory [AGENTS.md:87-91]().

#### Data Flow: Cross-Project Context Injection

This diagram shows how an external project leverages the hierarchical read path to pull context from the central vault without exhausting token budgets.

**Hierarchical Read Path**
```mermaid
graph LR
    subgraph "ExternalProject" ["External Project"]
        CMD["CLAUDE.md"]
    end

    subgraph "VaultSpace" ["claude-obsidian Vault"]
        HOT["wiki/hot.md"]
        IDX["wiki/index.md"]
        DOM["Domain Index (e.g. entities/_index.md)"]
        PAGE["Target Wiki Page"]
    end

    CMD -- "Refers to" --> HOT
    HOT -- "If context insufficient" --> IDX
    IDX -- "Identify domain" --> DOM
    DOM -- "Fetch specific page" --> PAGE
```
**Sources:** [AGENTS.md:27-36](), [AGENTS.md:65-74]()

This pattern follows a strict hierarchical read path: starting with the `wiki/hot.md` cache for recent context [AGENTS.md:33-33](), moving to the `wiki/index.md` for navigation, and finally accessing specific wiki pages in the `wiki/` directory [AGENTS.md:69-72]().

For details, see [Cross-Project Referencing](#9.4).

**Sources:** [AGENTS.md:27-36](), [AGENTS.md:87-92]()

---

# Page: Gemini CLI & Other Agent Runtimes

# Gemini CLI & Other Agent Runtimes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [ATTRIBUTION.md](ATTRIBUTION.md)
- [GEMINI.md](GEMINI.md)
- [LICENSE](LICENSE)
- [bin/setup-multi-agent.sh](bin/setup-multi-agent.sh)
- [hooks/README.md](hooks/README.md)

</details>



This page documents the cross-platform support for the `claude-obsidian` skills system beyond the primary Claude Code environment. It details the bootstrap process for Gemini CLI, the multi-agent installer script, and the mapping of natural language triggers to specific skill executions in non-Claude runtimes.

## Overview of Multi-Agent Support

While `claude-obsidian` is optimized for Claude Code, its skills are written in a host-neutral format that allows them to be consumed by other agentic CLIs and IDE extensions [AGENTS.md:1-6](). The system relies on a symlink pattern to inject the `skills/` directory into the configuration paths of various agents [bin/setup-multi-agent.sh:1-12]().

### Supported Runtimes
| Agent | Integration Method | Configuration Path |
| :--- | :--- | :--- |
| **Claude Code** | Native Plugin | `.claude-plugin/` |
| **Gemini CLI** | Symlink | `~/.gemini/skills/` |
| **Codex CLI** | Symlink | `~/.agents/skills/` |
| **OpenCode** | Symlink | `~/.config/opencode/skills/` |
| **Cursor** | Workspace Symlink | `.cursor/skills/` |
| **Windsurf** | Workspace Symlink | `.windsurf/skills/` |

Sources: [bin/setup-multi-agent.sh:160-172](), [GEMINI.md:1-6](), [AGENTS.md:3-7]()

---

## The Multi-Agent Installer

The `bin/setup-multi-agent.sh` script is an idempotent utility designed to wire the local `skills/` directory to all supported agent runtimes on the host machine [bin/setup-multi-agent.sh:1-4]().

### Installation Logic
The script uses an `inspect_link` function [bin/setup-multi-agent.sh:72]() which performs the following operations:
1.  **Confinement Check**: For IDEs like Cursor/Windsurf, it ensures the destination stays within the specified `--workspace` [bin/setup-multi-agent.sh:96-105]().
2.  **Idempotency Check**: If a symlink already exists and points to the correct source, it reports the status as `READY` [bin/setup-multi-agent.sh:80-85]().
3.  **Conflict Resolution**: If a path exists but is not a symlink, or points elsewhere, it flags a `CONFLICT` and exits with an error code [bin/setup-multi-agent.sh:87-95]().
4.  **Linking**: In `--apply` mode, it creates the symbolic link [bin/setup-multi-agent.sh:141-147]().

### Data Flow: Multi-Agent Skill Distribution
This diagram shows how the installer bridges the repository's "Code Entity Space" (the skills folder) to the "Natural Language Space" of various agents.

Title: Multi-Agent Skill Distribution Flow
```mermaid
graph TD
    subgraph "Code Entity Space (Repository)"
        [REPO_ROOT] --> [SKILLS_DIR]
        [SKILLS_DIR] --> [WIKI_SKILL]
        [SKILLS_DIR] --> [INGEST_SKILL]
    end

    subgraph "Installer Logic (bin/setup-multi-agent.sh)"
        [SETUP_SCRIPT] -- "calls" --> [INSPECT_LINK]
    end

    subgraph "Natural Language Space (Agent Runtimes)"
        [INSPECT_LINK] -- "ln -s" --> [GEMINI_DIR]
        [INSPECT_LINK] -- "ln -s" --> [CURSOR_DIR]
        
        [GEMINI_DIR] -- "interprets" --> [G_PROMPT]
        [CURSOR_DIR] -- "interprets" --> [C_PROMPT]
    end

    [G_PROMPT] -.-> [WIKI_SKILL]
    [C_PROMPT] -.-> [INGEST_SKILL]

    style [REPO_ROOT] stroke-dasharray: 5 5
```
Sources: [bin/setup-multi-agent.sh:72-153](), [GEMINI.md:6-13](), [AGENTS.md:37-48]()

---

## Gemini CLI Bootstrap & Instructions

Gemini CLI utilizes `GEMINI.md` as its primary bootstrap instruction set, which in turn points to `AGENTS.md` as the canonical host-neutral contract [GEMINI.md:1-3]().

### Session Initialization
On session start, the agent is instructed to follow a strict sequence:
1.  **Contract Review**: Read `AGENTS.md` and the repository root `CLAUDE.md` (if in a development environment) [AGENTS.md:29-30]().
2.  **Skill Discovery**: Read the selected skill completely before execution [AGENTS.md:31-32]().
3.  **Vault Resolution**: Locate the user vault using the priority order: `--vault` flag, `CLAUDE_OBSIDIAN_VAULT` env var, then `.claude-obsidian.json` [AGENTS.md:23-25]().
4.  **Context Restoration**: If `wiki/hot.md` exists, read it silently to load the bounded recent context [AGENTS.md:33]().

### Trigger Phrase Mapping
In runtimes that do not support slash commands, specific natural language intents map to the canonical skills:

| Intent / Trigger | Target Skill | Primary File |
| :--- | :--- | :--- |
| Initialize or Adopt a vault | `wiki` | `skills/wiki/SKILL.md` |
| Ingest sources/URLs | `wiki-ingest` | `skills/wiki-ingest/SKILL.md` |
| Query the knowledge base | `wiki-query` | `skills/wiki-query/SKILL.md` |
| Run health/lint checks | `wiki-lint` | `skills/wiki-lint/SKILL.md` |
| Autonomous research | `autoresearch` | `skills/autoresearch/SKILL.md` |
| Manage methodology | `wiki-mode` | `skills/wiki-mode/SKILL.md` |

Sources: [AGENTS.md:37-48](), [GEMINI.md:3-5](), [GEMINI.md:15-18]()

---

## Mutation Protocol & Safety

All agents, regardless of runtime, must adhere to the shared mutation protocol to ensure vault integrity [AGENTS.md:49-51]().

### Transactional Integrity
1.  **Drafting**: Parallel workers or agents must return only drafts and evidence [AGENTS.md:54]().
2.  **Bundling**: Drafts are merged into a `claude-obsidian.transaction.v1` bundle [AGENTS.md:55]().
3.  **Application**: The bundle is applied via `scripts/claude-obsidian.py` after inspection [AGENTS.md:56]().
4.  **No Direct Writes**: Agents are forbidden from using direct shared writes or the deprecated `wiki-lock.sh` [AGENTS.md:59-60]().

### Implementation Mapping: Protocol to Code Entities
This diagram maps the abstract mutation protocol to the specific code entities and files that enforce it across runtimes.

Title: Transactional Safety Mapping
```mermaid
graph LR
    subgraph "Agent Instruction (AGENTS.md)"
        [P_DRAFT]
        [P_BUNDLE]
        [P_APPLY]
    end

    subgraph "Code Implementation"
        [CORE_TRANS]
        [TRANS_PY]
        [MANIFEST_JSON]
    end

    subgraph "Vault State"
        [WIKI_DIR]
        [RAW_DIR]
    end

    [P_DRAFT] -- "collects evidence" --> [RAW_DIR]
    [P_BUNDLE] -- "conforms to" --> [CORE_TRANS]
    [P_APPLY] -- "invokes" --> [TRANS_PY]
    
    [TRANS_PY] -- "atomic write" --> [WIKI_DIR]
    [TRANS_PY] -- "updates" --> [MANIFEST_JSON]

    style [CORE_TRANS] stroke-dasharray: 5 5
```
Sources: [AGENTS.md:49-64](), [GEMINI.md:19-22](), [hooks/README.md:20-23]()

---

# Page: Cursor, Windsurf & GitHub Copilot Configuration

# Cursor, Windsurf & GitHub Copilot Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/claude-obsidian.mdc](.cursor/rules/claude-obsidian.mdc)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.windsurf/rules/claude-obsidian.md](.windsurf/rules/claude-obsidian.md)

</details>



This page documents the configuration files and bootstrap mechanisms that allow `claude-obsidian` to function as a first-class citizen within modern AI-powered IDEs. While originally designed for Claude Code, the project implements the cross-platform **Agent Skills** standard, enabling Cursor, Windsurf, and GitHub Copilot to discover and execute the same knowledge-management workflows.

## Overview of Agent-Specific Bootstrap Files

The repository contains dedicated rule files for major AI agents. These files serve as the "entry point" for the agent, providing high-level project context, critical constraints (like the immutability of `.raw/`), and instructions on how to load the skills library.

### Configuration Mapping Table

| Agent / IDE | Configuration File | Loading Mechanism |
| :--- | :--- | :--- |
| **Cursor** | `.cursor/rules/claude-obsidian.mdc` | Always-on rule via `alwaysApply: true` [ .cursor/rules/claude-obsidian.mdc:8-8]() |
| **Windsurf** | `.windsurf/rules/claude-obsidian.md` | Cascade-specific project rules [ .windsurf/rules/claude-obsidian.md:1-3]() |
| **GitHub Copilot** | `.github/copilot-instructions.md` | Repository-level instructions for Copilot Chat [ .github/copilot-instructions.md:1-1]() |

**Sources:** [.cursor/rules/claude-obsidian.mdc:1-9](), [.windsurf/rules/claude-obsidian.md:1-3](), [.github/copilot-instructions.md:1-5]()

---

## Data Flow: From Natural Language to Skill Execution

When a user interacts with an agent in this repository, the agent follows a specific resolution path to map the natural language request to a defined skill in the `skills/` directory.

### Agent Logic Flow: Request to Skill

```mermaid
graph TD
    User["User Prompt (e.g., 'ingest this URL')"] --> RuleFile["Agent Rule File (.mdc / .md)"]
    RuleFile --> TriggerCheck{"Match Trigger Phrase?"}
    
    subgraph "Natural Language Space"
    TriggerCheck -- "Yes" --> SkillLookup["Lookup skills/<name>/SKILL.md"]
    end

    subgraph "Code Entity Space"
    SkillLookup --> Execution["Execute Skill Workflow"]
    Execution --> ReadHot["Read wiki/hot.md (Context Restore)"]
    Execution --> apply_bundle["apply_bundle() (Transaction Engine)"]
    Execution --> WriteLog["Append to wiki/log.md (Audit)"]
    end
    
    style Execution stroke-width:2px
```

**Sources:** [.cursor/rules/claude-obsidian.mdc:16-16](), [.windsurf/rules/claude-obsidian.md:5-7](), [.github/copilot-instructions.md:3-5]()

---

## Cursor Configuration (.mdc)

The Cursor configuration uses the `.mdc` format, which allows for rich metadata and global application. It specifically instructs the Cursor AI to treat the `skills/` directory as a source of truth for command execution.

### Key Implementation Details
- **Glob Patterns**: The rule is scoped to `skills/**/SKILL.md`, `claude_obsidian/**/*.py`, `wiki/**/*.md`, and `.raw/**/*` [.cursor/rules/claude-obsidian.mdc:3-7]().
- **Skill Discovery**: Instructs the agent to discover workflows directly from the `skills/` directory [.cursor/rules/claude-obsidian.mdc:16-16]().
- **Session Restoration**: Explicit instruction to read a selected vault's bounded `wiki/hot.md` at session start when present [.cursor/rules/claude-obsidian.mdc:18-18]().
- **Transaction Safety**: Enforces that parallel workers return drafts while one orchestrator applies a single recoverable transaction [.cursor/rules/claude-obsidian.mdc:20-20]().

**Sources:** [.cursor/rules/claude-obsidian.mdc:1-33]()

---

## Windsurf & Cascade Rules

Windsurf's Cascade agent utilizes `.windsurf/rules/claude-obsidian.md`. It emphasizes the separation between the product package and the user vault.

### Integration Logic
- **Bootstrap**: Directs users to use `bin/setup-multi-agent.sh` with the `--host windsurf` flag to install Cascade skill links [.windsurf/rules/claude-obsidian.md:3-7]().
- **Vault Resolution**: Requires resolving the user vault before reading context or mutating knowledge [.windsurf/rules/claude-obsidian.md:9-10]().
- **Immutability**: Raw payloads are strictly create-only [.windsurf/rules/claude-obsidian.md:10-11]().
- **Consent Gates**: Network egress and Git checkpoints require explicit user consent [.windsurf/rules/claude-obsidian.md:12-13]().

**Sources:** [.windsurf/rules/claude-obsidian.md:1-16]()

---

## GitHub Copilot & Universal Agents

For GitHub Copilot, the configuration focuses on maintaining the integrity of the Python core and the deterministic vault template.

### Core Constraints for Agents
- **Frontmatter Discipline**: Skills must keep frontmatter limited to exactly `name` and a single-line `description` [.github/copilot-instructions.md:9-9]().
- **Standard Library Core**: Reminds the agent that the Python core uses the standard library and deterministic templates [.github/copilot-instructions.md:3-5]().
- **Operation Bundling**: All logical knowledge mutations must be routed through one inspected operation bundle [.github/copilot-instructions.md:12-12]().
- **Hermetic Testing**: Requires adding hermetic regression tests for any behavior changes and running `make test` [.github/copilot-instructions.md:15-15]().

**Sources:** [.github/copilot-instructions.md:1-20]()

---

## System Entity Mapping

The following diagram maps the high-level agent instructions to the specific code entities and directories they manage.

```mermaid
graph LR
    subgraph "Agent Instructions"
        Rules[".cursor/rules/claude-obsidian.mdc"]
        Copilot[".github/copilot-instructions.md"]
        Windsurf[".windsurf/rules/claude-obsidian.md"]
    end

    subgraph "Code Entity Space"
        RawDir[".raw/"]
        WikiDir["wiki/"]
        PythonCore["claude_obsidian/"]
        SkillsDir["skills/"]
        HotFile["wiki/hot.md"]
    end

    Rules -- "Read Context" --> HotFile
    Rules -- "Discover Workflows" --> SkillsDir
    Windsurf -- "Create-Only" --> RawDir
    Copilot -- "Logic Mutation" --> PythonCore
    Copilot -- "Formatting" --> WikiDir

    style RawDir stroke-dasharray: 5 5
```

**Sources:** [.cursor/rules/claude-obsidian.mdc:16-19](), [.windsurf/rules/claude-obsidian.md:9-12](), [.github/copilot-instructions.md:7-15]()

---

# Page: Windows & WSL Platform Guide

# Windows & WSL Platform Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/windows-wsl.md](docs/windows-wsl.md)
- [skills/wiki/references/operation-transactions.md](skills/wiki/references/operation-transactions.md)
- [tests/test_windows_compat.py](tests/test_windows_compat.py)

</details>



This guide documents the platform support matrix for `claude-obsidian`, specifically the architectural boundary between native Windows and the Windows Subsystem for Linux (WSL). It details the technical requirements for filesystem identity, transaction safety, and troubleshooting virtualization conflicts.

## Platform Support Matrix

`claude-obsidian` implements a "read-anywhere, write-confined" policy. While inspection and retrieval are supported natively on Windows, any operation that mutates the vault requires a POSIX-compliant environment (WSL, Linux, or macOS) to satisfy transaction safety invariants.

| Capability | WSL / Linux / macOS | Native Windows (incl. Git Bash) |
| :--- | :--- | :--- |
| **Inspection & Retrieval** | Yes | Yes |
| **Vault Writes** (`apply`, `init`, `adopt`) | Yes | No (`UNSUPPORTED_PLATFORM`) |
| **Capture Queue** | Yes | No |
| **Git Checkpoints** | Yes | No |
| **Bash Setup Scripts** | Yes | No |

Sources: [docs/windows-wsl.md:7-15](), [CHANGELOG.md:52-56]()

## Transaction Safety & Confinement

The requirement for WSL during writes is driven by the `MutationLock` and the transaction engine's reliance on POSIX directory descriptors (`dirfd`).

### The Confinement Invariant
Mutation safety is bound to directory descriptors: the vault root and runtime directories are pinned for the duration of a write operation. This prevents a concurrently swapped symlink or replaced folder from redirecting a write to an unintended location. Native Windows lacks the necessary primitives (like `os.O_DIRECTORY` and descriptor-relative I/O) to provide these guarantees.

### Implementation Logic
1.  **Platform Detection**: The system probes for `supports_confined_dirfd`.
2.  **Refusal**: If the probe fails (as on native Windows), the engine refuses mutation with an `UNSUPPORTED_PLATFORM` validation error (Exit 2).
3.  **Degraded Mode**: On Windows, the system falls back to a "degraded" path walk that performs stricter manual checks, such as rejecting Windows directory junctions and mount points.

### Code Entity Mapping: Transaction Flow
The following diagram illustrates how the `transaction` module handles platform constraints when processing a `BUNDLE`.

**Platform Dispatch Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Command" --> "Safety Check"
        "Safety Check" --> "Execution"
    end

    subgraph "Code Entity Space"
        B["BUNDLE"] --> IB["inspect_bundle()"]
        IB --> PD["_supports_confined_dirfd()"]
        
        PD -- "False (Native Windows)" --> UP["UNSUPPORTED_PLATFORM Error"]
        PD -- "True (WSL/POSIX)" --> AB["apply_bundle()"]
        
        AB --> ML["MutationLock"]
        ML --> DF["dirfd confinement"]
    end
    
    style UP stroke-width:4px
```
Sources: [docs/windows-wsl.md:21-29](), [CHANGELOG.md:52-56](), [skills/wiki/references/operation-transactions.md:99-101](), [tests/test_windows_compat.py:73-86]()

## Filesystem Identity Requirements

Vaults must reside on filesystems providing stable file identity. The transaction engine uses `lstat` to verify vault integrity.

*   **Supported**: NTFS (Local or via WSL).
*   **Refused**: FAT/exFAT (USB sticks) and certain network shares are rejected with `UNSAFE_VAULT_IDENTITY` because they do not provide stable inodes/identifiers required for the `MutationLock`.

Sources: [docs/windows-wsl.md:17-19](), [CHANGELOG.md:32-33]()

## Windows Compatibility Fixes

Several low-level adjustments ensure that read-only operations remain deterministic across platforms.

### O_BINARY and CRLF Normalization
To prevent false `CONTENT_HASH_MISMATCH` errors, the core forces binary mode (`O_BINARY`) for file reads. This ensures that CRLF line endings on Windows are hashed byte-exactly rather than being normalized by the Python runtime.

### Case-Insensitivity & Aliasing
On case-insensitive filesystems (NTFS/APFS), the system performs path-based casefold-alias auditing. It ensures that a vault whose on-disk name differs only by case from the command-line input is recognized correctly, while preventing the creation of "alien siblings" (files that differ only by case).

### Code Entity Mapping: Compatibility Layer
This diagram shows how `paths.py` and `transaction.py` handle Windows-specific file system behaviors.

**Windows Compatibility Layer**
```mermaid
graph LR
    subgraph "Natural Language Space"
        "File Read" --> "Hash Consistency"
        "Path Resolution" --> "Alias Prevention"
    end

    subgraph "Code Entity Space"
        FR["File Read"] --> OB["O_BINARY Mode"]
        OB --> SH["sha256_file()"]
        
        PR["Path.resolve()"] --> CFA["CASEFOLD_PATH_ALIAS Check"]
        CFA --> TVE["TransactionValidationError"]
        
        SH --> EH["expected_hashes"]
    end
```
Sources: [CHANGELOG.md:34-38](), [CHANGELOG.md:42-49](), [tests/test_windows_compat.py:100-104](), [tests/test_windows_compat.py:148-154]()

## WSL Troubleshooting

When WSL is present but malfunctioning, it typically manifests as a "hang class" error where commands like `wsl --status` do not return.

### Virtualization Conflict Checklist
1.  **BIOS/UEFI**: Verify "Intel VT-x", "AMD-V", or "SVM" is enabled.
2.  **Windows Features**: Ensure "Virtual Machine Platform" and "Windows Subsystem for Linux" are enabled (reboot required).
3.  **Kernel**: Run `wsl --update` followed by `wsl --shutdown`.
4.  **Services**: Ensure the Hyper-V "Host Compute Service" (`vmcompute`) is running.

### Approval Hash Binding
Approval hashes (`approval_sha256`) bind to the environment's filesystem identity. A dry-run review performed on native Windows produces a hash that is invalid inside WSL.
*   **Correct Workflow**: Perform the `inspect` (dry-run) inside WSL if the `apply` will occur inside WSL.

Sources: [docs/windows-wsl.md:35-63](), [docs/windows-wsl.md:66-71]()

---

# Page: Cross-Project Referencing

# Cross-Project Referencing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [ATTRIBUTION.md](ATTRIBUTION.md)
- [GEMINI.md](GEMINI.md)
- [LICENSE](LICENSE)
- [skills/wiki/references/modes.md](skills/wiki/references/modes.md)

</details>



The Cross-Project Referencing pattern is a force-multiplier for the LLM Wiki Pattern. It allows multiple independent projects (e.g., microservices, research repos, or content systems) to share a single source of truth—the Obsidian Vault—without duplicating data or overwhelming the context window of the secondary project. This is achieved through a strictly defined hierarchical read path that prioritizes high-density summary files over granular page data.

## The Force-Multiplier Pattern

When working on a specific codebase, Claude's context is naturally consumed by local files. By adding a "Wiki Knowledge Base" block to a project's `CLAUDE.md`, you instruct the agent on how to safely "reach out" to the vault for external context (architectural patterns, business logic, or shared research) while maintaining a strict token budget [AGENTS.md:29-33]().

### Implementation in CLAUDE.md

To enable this, the following block is appended to the `CLAUDE.md` of the consumer project:

```markdown
## Wiki Knowledge Base
Path: /path/to/your/claude-obsidian-vault

When you need context not already in this project:
1. Read wiki/hot.md first (recent context, ~500 words)
2. If not enough, read wiki/index.md
3. If you need domain specifics, read wiki/<domain>/_index.md
4. Only then read individual wiki pages

Do NOT read the wiki for general coding questions or things already in this project.
```
Sources: [AGENTS.md:29-33](), [skills/wiki/references/modes.md:12-14]()

## The 4-Step Hierarchical Read Path

To prevent "token bloat" and ensure the agent only retrieves relevant information, the system enforces a top-down traversal. This hierarchy allows the agent to "fail fast" if the information is found in a summary layer, saving thousands of tokens.

| Step | File | Purpose | Estimated Token Cost |
| :--- | :--- | :--- | :--- |
| **1** | `wiki/hot.md` | **Hot Cache**: Bounded recent context and active threads [AGENTS.md:71-71](). | ~500 - 800 tokens |
| **2** | `wiki/index.md` | **Master Catalog**: High-level map of all Concepts, Entities, and Sources [AGENTS.md:11-13](). | ~1,000 tokens |
| **3** | `wiki/<domain>/_index.md` | **Domain Sub-index**: Deep-dive into a specific category (e.g., `entities/_index.md`) [skills/wiki/references/modes.md:20-21](). | ~500 tokens |
| **4** | `wiki/<folder>/<page>.md` | **Leaf Page**: The specific atomic note containing the required detail [skills/wiki/references/modes.md:47-48](). | ~200 - 1,000 tokens |

### Data Flow Diagram: Cross-Project Retrieval

This diagram illustrates how a "Consumer Project" (e.g., a software repository) interacts with the "Central Vault" using the hierarchical path.

Title: Hierarchical Knowledge Retrieval Flow
```mermaid
graph TD
    subgraph "Consumer_Project"
        A["CLAUDE.md"] -- "Instruction" --> B["Claude_Agent"]
    end

    subgraph "Central_Vault"
        B -- "Step_1:_Read" --> C["wiki/hot.md"]
        B -- "Step_2:_Read" --> D["wiki/index.md"]
        B -- "Step_3:_Read" --> E["wiki/domain/_index.md"]
        B -- "Step_4:_Read" --> F["wiki/leaf-page.md"]
    end

    C -- "Recent_State" --> B
    D -- "Global_Map" --> B
    E -- "Category_Filter" --> B
    F -- "Specific_Fact" --> B
```
Sources: [AGENTS.md:29-36](), [skills/wiki/references/modes.md:12-14]()

## Token Cost Estimates & Discipline

Cross-project referencing relies on "Context Discipline." The agent is instructed to avoid reading the vault for general knowledge already in its weights or for local project details.

*   **Hot Cache (`hot.md`)**: Designed to be a bounded recent context, never a full transcript [AGENTS.md:71-71]().
*   **Index (`index.md`)**: Serves as a "Table of Contents" to prevent expensive recursive directory searches [AGENTS.md:12-13]().
*   **Atomic Notes**: By keeping notes concise and source-linked, the system ensures that when the agent finally reads a leaf page, it isn't ingesting irrelevant "noise" [skills/wiki/references/modes.md:68-68]().

### Association: Code Entities to Natural Language Space

This diagram bridges the technical implementation of the `wiki` skills with the logical navigation of the vault files they manage.

Title: Wiki Skill Navigation Logic
```mermaid
graph LR
    subgraph "Code_Entity_Space_(skills/)"
        S1["wiki-query"] -- "reads" --> FN1["wiki/hot.md"]
        S2["wiki-lint"] -- "verifies" --> FN2["wiki/index.md"]
        S3["wiki-mode"] -- "configures" --> FN3["wiki/meta/"]
    end

    subgraph "Natural_Language_Space_(wiki/)"
        FN1 --> P1["Recent_Context"]
        FN2 --> P2["Navigation_Map"]
        FN3 --> P3["Ledgers_&_Schema"]
    end
```
Sources: [AGENTS.md:39-47](), [AGENTS.md:69-73](), [skills/wiki/references/modes.md:1-6]()

## When NOT to Read the Wiki

To maintain performance and prevent hallucinations, the agent should ignore the cross-project reference in the following scenarios:

1.  **General Programming**: Questions about syntax, standard libraries, or common algorithms.
2.  **Local Project Logic**: Anything defined within the current repository's local files.
3.  **Environment Issues**: Local build errors, dependency conflicts, or CLI tool failures.
4.  **Redundant Lookups**: If the information was already retrieved in the current session (rely on conversation memory).

### Decision Table: To Read or Not to Read

| Scenario | Action | Reason |
| :--- | :--- | :--- |
| "How do I use Python's `pathlib`?" | **Skip Wiki** | General knowledge. |
| "What are the project's dependency flows?" | **Read Wiki** | Repository-specific architecture [skills/wiki/references/modes.md:29-30](). |
| "Fix the bug in the local `Makefile`" | **Skip Wiki** | Local file context is primary. |
| "Who is the stakeholder for this feature?" | **Read Wiki** | Entity information stored in `wiki/stakeholders/` [skills/wiki/references/modes.md:38-39](). |
| "What was the result of the last research session?" | **Read hot.md** | Recent state is in the Hot Cache [AGENTS.md:71-71](). |

Sources: [AGENTS.md:29-33](), [skills/wiki/references/modes.md:27-40]()

---

# Page: DragonScale Memory Extension

# DragonScale Memory Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/setup-dragonscale.sh](bin/setup-dragonscale.sh)
- [docs/dragonscale-guide.md](docs/dragonscale-guide.md)
- [hooks/hooks.json](hooks/hooks.json)

</details>



DragonScale Memory is an optional, high-performance memory-layer extension for the `claude-obsidian` vault. It provides a principled architecture for vault growth, compaction, and coherence through four distinct mechanisms. While the base vault operates as a standard LLM Wiki, DragonScale introduces advanced features like hierarchical log folding, deterministic addressing, and embedding-based duplicate detection to ensure the knowledge base remains manageable as it scales toward "fractal" complexity [docs/dragonscale-guide.md:3-6]().

DragonScale is designed as an **opt-in extension**; if the setup script is not run, the vault continues to function using standard skills [docs/dragonscale-guide.md:9-13]().

## Core Mechanisms

DragonScale implements four mechanisms designed to maintain vault health and guide autonomous research [docs/dragonscale-guide.md:4-6]().

| Mechanism | Name | Code Entity / Script | Purpose |
| :--- | :--- | :--- | :--- |
| **1** | **Fold Operator** | `wiki-fold` (Skill) | Hierarchical rollups of `wiki/log.md` into meta-pages. |
| **2** | **Deterministic Addresses** | `scripts/allocate-address.sh` | Stable `c-NNNNNN` IDs for every wiki page. |
| **3** | **Semantic Tiling** | `scripts/tiling-check.py` | Embedding-based duplicate detection (Ollama). |
| **4** | **Boundary Scoring** | `scripts/boundary-score.py` | Graph-based frontier scoring for autonomous research. |

### Mechanism 1: Fold Operator (wiki-fold)
The Fold Operator performs flat extractive rollups of `wiki/log.md` entries into meta-pages stored in `wiki/folds/` [docs/dragonscale-guide.md:28-29](). Unlike destructive compaction, DragonScale folds are **additive**—they create a "super-summary" while leaving the original children in place to preserve history [docs/dragonscale-guide.md:31-32]().
*   For details, see [Mechanism 1: Fold Operator (wiki-fold)](#10.2).

### Mechanism 2: Deterministic Page Addresses
This mechanism assigns a stable, unique `address` field to every new page's frontmatter (e.g., `address: c-000042`) [docs/dragonscale-guide.md:41-43](). Modern operations request addresses through the transaction engine, which manages the counter and injects frontmatter atomically [docs/dragonscale-guide.md:41-43]().
*   For details, see [Mechanism 2: Deterministic Page Addresses](#10.3).

### Mechanism 3: Semantic Tiling Lint
Semantic Tiling uses local embeddings (via `ollama` and `nomic-embed-text`) to detect duplicate or highly similar pages [docs/dragonscale-guide.md:53-56](). It flags pages that exceed similarity thresholds, providing a review signal to prevent vault duplication [docs/dragonscale-guide.md:55-56]().
*   For details, see [Mechanism 3: Semantic Tiling Lint](#10.4).

### Mechanism 4: Boundary-First Autoresearch
The boundary scorer ranks pages that may deserve more research based on current graph structure and recency [docs/dragonscale-guide.md:71-72](). This score identifies "frontier pages" to serve as candidates for the `/autoresearch` command when no specific topic is provided [docs/dragonscale-guide.md:78-80]().
*   For details, see [Mechanism 4: Boundary-First Autoresearch](#10.5).

---

## System Integration & Data Flow

The following diagram illustrates how DragonScale scripts and skills interact with the vault's metadata and core files.

**DragonScale Logic Flow**
```mermaid
graph TD
    subgraph "Vault_Filesystem"
        LOG["wiki/log.md"]
        META[".vault-meta/"]
        RAW[".raw/.manifest.json"]
        WIKI["wiki/**/*.md"]
    end

    subgraph "DragonScale_Scripts"
        ALLOC["scripts/allocate-address.sh"]
        TILE["scripts/tiling-check.py"]
        BOUND["scripts/boundary-score.py"]
    end

    subgraph "Skills_Layer"
        FOLD_SKILL["wiki-fold"]
        INGEST_SKILL["wiki-ingest"]
        LINT_SKILL["wiki-lint"]
        RESEARCH_SKILL["autoresearch"]
    end

    FOLD_SKILL -->|Reads| LOG
    FOLD_SKILL -->|Creates| FOLDS["wiki/folds/*.md"]
    
    INGEST_SKILL -->|Requests_Address| ALLOC
    ALLOC -->|Updates| META_CTR[".vault-meta/address-counter.txt"]
    INGEST_SKILL -->|Updates| RAW
    
    LINT_SKILL -->|Invokes| TILE
    TILE -->|Queries| OLLAMA["Ollama_(nomic-embed-text)"]
    
    RESEARCH_SKILL -->|Queries| BOUND
    BOUND -->|Analyzes| WIKI
```
**Sources:** [docs/dragonscale-guide.md:28-34](), [docs/dragonscale-guide.md:41-49](), [docs/dragonscale-guide.md:53-61](), [docs/dragonscale-guide.md:71-76]()

---

## Enablement & State Management

DragonScale is enabled by running the idempotent setup script `bin/setup-dragonscale.sh` [bin/setup-dragonscale.sh:1-2](). This script follows a dry-run-first pattern, requiring an approved plan SHA256 before applying changes [bin/setup-dragonscale.sh:15-26]().

### Created State Files
*   `.vault-meta/address-counter.txt`: The current sequence for the `c-` prefix [docs/dragonscale-guide.md:22-23]().
*   `.vault-meta/tiling-thresholds.json`: Similarity bands for duplicate detection [docs/dragonscale-guide.md:22-23]().
*   `.vault-meta/legacy-pages.txt`: Exception list for pages created before DragonScale [docs/dragonscale-guide.md:22-23]().
*   `.raw/.manifest.json`: Compatibility mapping for legacy address tracking [docs/dragonscale-guide.md:22-23]().

### Dependencies & Prerequisites
| Component | Requirement | Mechanism |
| :--- | :--- | :--- |
| **flock** | Standard utility | 2, 3 (Concurrency control) |
| **ollama** | Local service | 3 (Embeddings) |
| **nomic-embed-text** | Ollama model | 3 (Embeddings) |
| **python3** | Standard runtime | All (Execution) |

**Sources:** [docs/dragonscale-guide.md:53-68](), [bin/setup-dragonscale.sh:17-26]()

---

## Child Pages

*   [DragonScale Setup & Installation](#10.1)
*   [Mechanism 1: Fold Operator (wiki-fold)](#10.2)
*   [Mechanism 2: Deterministic Page Addresses](#10.3)
*   [Mechanism 3: Semantic Tiling Lint](#10.4)
*   [Mechanism 4: Boundary-First Autoresearch](#10.5)
*   [DragonScale Testing & Makefile](#10.6)

---

# Page: DragonScale Setup & Installation

# DragonScale Setup & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/setup-dragonscale.sh](bin/setup-dragonscale.sh)
- [docs/dragonscale-guide.md](docs/dragonscale-guide.md)
- [hooks/hooks.json](hooks/hooks.json)

</details>



DragonScale Memory is an optional extension for `claude-obsidian` that introduces conservative helpers for log rollups, stable page addresses, duplicate-page linting, and frontier topic suggestion [docs/dragonscale-guide.md:1-3](). It is designed as a memory-layer extension that remains opt-in; if the setup script is never executed, the base vault and original skill behaviors remain in place [docs/dragonscale-guide.md:90-92]().

## Prerequisites

DragonScale has specific system requirements beyond the base `claude-obsidian` installation.

| Component | Requirement | Role |
| :--- | :--- | :--- |
| **flock** | Universal | Guards `.vault-meta/.address.lock` and `.vault-meta/.tiling.lock` for atomic operations [docs/dragonscale-guide.md:46-47](). |
| **python3** | Mechanism 3 & 4 | Required for `scripts/tiling-check.py` and `scripts/boundary-score.py` [docs/dragonscale-guide.md:53-54, 71-72](). |
| **ollama** | Mechanism 3 | Local embedding server (defaults to `http://127.0.0.1:11434`) [docs/dragonscale-guide.md:63-64](). |
| **nomic-embed-text** | Mechanism 3 | The specific embedding model used for semantic similarity checks [docs/dragonscale-guide.md:53-54](). |

### Environment Verification
The setup process performs feature detection. If `flock` is missing, the address allocator and tiling cache are considered unreliable. If `ollama` is unreachable or the model is missing, `wiki-lint` will gracefully no-op the semantic tiling portion of the health check [docs/dragonscale-guide.md:65-67, 101-103]().

**Sources:** [docs/dragonscale-guide.md:1-104]()

## Installation Procedure

### 1. Run the Setup Script
The primary entry point is `bin/setup-dragonscale.sh`. This script is a compatibility wrapper for the `extension dragonscale` command in the Python core [bin/setup-dragonscale.sh:7-8, 63](). It is idempotent and safe to re-run without overwriting existing runtime state [docs/dragonscale-guide.md:22-24]().

```bash
# Preview the transaction plan (Dry Run)
bash bin/setup-dragonscale.sh --vault <vault-path>

# Apply the plan with safety hashes
bash bin/setup-dragonscale.sh --vault <vault-path> \
  --generated-at <ISO-UTC> --approved-plan-sha256 <reviewed-sha256> --apply
```

### 2. Provisioning Logic
The setup script performs the following operations via the transaction engine:
1.  **Verification**: Checks for the existence of required scripts and directories [bin/setup-dragonscale.sh:29-52]().
2.  **Plan Generation**: Prints a create-only transaction plan [bin/setup-dragonscale.sh:21]().
3.  **State Initialization**: Creates the `.vault-meta/` directory and populates baseline configuration files if they are missing [docs/dragonscale-guide.md:22-24]().

### 3. Verification Commands
Users can verify the installation using the following CLI flags:
*   **Tiling Readiness**: `python3 scripts/tiling-check.py --vault <vault> --peek` (checks ollama connectivity and model availability) [docs/dragonscale-guide.md:60-62]().
*   **Boundary Scoring**: `python3 scripts/boundary-score.py --vault <vault> --json --top 10` [docs/dragonscale-guide.md:74-75]().

**Sources:** [bin/setup-dragonscale.sh:1-73](), [docs/dragonscale-guide.md:7-24, 58-67, 71-80]()

## Created Artifacts & State

DragonScale maintains its state within the `.vault-meta/` directory to avoid cluttering the primary `wiki/` knowledge space [docs/dragonscale-guide.md:22-24]().

### .vault-meta/ Directory
This directory holds the persistent state for DragonScale mechanisms:
*   **`address-counter.txt`**: A plain text file containing the integer for the next available `c-NNNNNN` address. Modern operations request addresses through the transaction bundle [docs/dragonscale-guide.md:41-44]().
*   **`tiling-thresholds.json`**: Configures the similarity bands for `scripts/tiling-check.py`.
*   **`legacy-pages.txt`**: A manifest of pages exempt from new address requirements or specific lint rules [docs/dragonscale-guide.md:22-24]().

### Volatile/Derived Artifacts
*   **Tiling Cache**: Derived data stored in `.vault-meta/` that may be safely regenerated if deleted [docs/dragonscale-guide.md:88-89]().
*   **Locks**: `.vault-meta/.tiling.lock` and `.vault-meta/.address.lock` used by `flock` to ensure concurrency safety [docs/dragonscale-guide.md:46-47]().

**Sources:** [docs/dragonscale-guide.md:22-24, 41-51, 82-92]()

## Implementation Architecture

The following diagrams illustrate how the DragonScale setup bridges the natural language requirements to specific code entities and data flows.

### Setup and Provisioning Flow
This diagram shows how `bin/setup-dragonscale.sh` interacts with the Python core to provision the vault.

```mermaid
graph TD
    "User" -- "runs" --> "bin/setup-dragonscale.sh"
    "bin/setup-dragonscale.sh" -- "executes" --> "scripts/claude-obsidian.py"
    
    subgraph "Python Core (claude_obsidian/)"
        "scripts/claude-obsidian.py" -- "calls" --> "extension_dragonscale"
        "extension_dragonscale" -- "generates" --> "TransactionPlan"
    end

    subgraph "Vault State (.vault-meta/)"
        "TransactionPlan" -- "creates" --> "address-counter.txt"
        "TransactionPlan" -- "creates" --> "tiling-thresholds.json"
        "TransactionPlan" -- "creates" --> "legacy-pages.txt"
    end

    subgraph "External Dependencies"
        "extension_dragonscale" -- "probes" --> "Ollama_API"
        "extension_dragonscale" -- "requires" --> "flock_binary"
    end
```
**Sources:** [bin/setup-dragonscale.sh:63-72](), [docs/dragonscale-guide.md:7-24]()

### Mechanism Integration & Data Flow
This diagram maps the DragonScale mechanisms to the primary system skills and scripts.

```mermaid
graph LR
    subgraph "DragonScale Mechanisms"
        "Mechanism 1: Fold"
        "Mechanism 2: Addresses"
        "Mechanism 3: Tiling"
        "Mechanism 4: Boundary"
    end

    subgraph "Code Entities"
        "wiki-fold Skill"
        "Transaction Engine"
        "scripts/tiling-check.py"
        "scripts/boundary-score.py"
    end

    subgraph "Data Storage"
        "wiki/log.md"
        "wiki/folds/"
        "address-counter.txt"
        "tiling-cache.json"
    end

    "Mechanism 1: Fold" --> "wiki-fold Skill"
    "wiki-fold Skill" -- "extracts" --> "wiki/log.md"
    "wiki-fold Skill" -- "writes" --> "wiki/folds/"

    "Mechanism 2: Addresses" --> "Transaction Engine"
    "Transaction Engine" -- "atomically updates" --> "address-counter.txt"

    "Mechanism 3: Tiling" --> "scripts/tiling-check.py"
    "scripts/tiling-check.py" -- "updates" --> "tiling-cache.json"

    "Mechanism 4: Boundary" --> "scripts/boundary-score.py"
    "scripts/boundary-score.py" -- "reads" --> "Vault_Graph"
```
**Sources:** [docs/dragonscale-guide.md:26-37, 41-51, 53-68, 71-80]()

## Disabling DragonScale Safely

DragonScale is designed to be non-destructive. To disable it without removing the repository:

1.  **Stop Invocation**: Cease calling `wiki-fold` or scripts like `tiling-check.py`. Existing fold pages and addresses remain normal, valid vault content [docs/dragonscale-guide.md:90-92]().
2.  **Remove State (Optional)**: Delete the `.vault-meta/` directory. This removes counters and caches but does not modify `wiki/` content [docs/dragonscale-guide.md:88-89]().
3.  **Address Retention**: Page addresses (e.g., `address: c-000001`) in YAML frontmatter are standard metadata. They can be left in place or removed via bulk edit without affecting vault integrity [docs/dragonscale-guide.md:90-92]().
4.  **Recovery**: If a setup is interrupted, use the standard transaction recovery command provided by the core engine [docs/dragonscale-guide.md:85-85]().

**Sources:** [docs/dragonscale-guide.md:82-92]()

---

# Page: Mechanism 1: Fold Operator (wiki-fold)

# Mechanism 1: Fold Operator (wiki-fold)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/wiki-fold/SKILL.md](skills/wiki-fold/SKILL.md)
- [skills/wiki-fold/references/fold-template.md](skills/wiki-fold/references/fold-template.md)
- [tests/test_concurrent_write.sh](tests/test_concurrent_write.sh)

</details>



The **Fold Operator** is the first mechanism of the DragonScale Memory extension. It implements a hierarchical rollup of the append-only `wiki/log.md` into materialized meta-pages called "folds" [skills/wiki-fold/SKILL.md:6-8](). This process prevents the operation log from becoming a context-window bottleneck while preserving a verifiable audit trail of vault evolution [skills/wiki-fold/SKILL.md:103-108]().

## Purpose and Scope

The `wiki-fold` skill performs a flat extractive rollup of a batch of log entries [skills/wiki-fold/SKILL.md:3-4](). Unlike standard Log-Structured Merge (LSM) tree compaction which deletes old data, DragonScale folds are **additive**—the original log entries and referenced pages remain untouched [skills/wiki-fold/SKILL.md:8-10]().

### Key Invariants
*   **Extractive Only**: The operator must not invent facts; every bullet in a fold must cite a specific child log entry [skills/wiki-fold/SKILL.md:50-52]().
*   **Structural Idempotency**: Using a deterministic naming convention ensures that re-running the operator on the same range is a no-op [skills/wiki-fold/SKILL.md:40-42]().
*   **Transactional Integrity**: Applying a fold requires a single `claude-obsidian.transaction.v1` bundle to ensure atomic updates across the fold file, the index, and the log [skills/wiki-fold/SKILL.md:75-81]().

Sources: [skills/wiki-fold/SKILL.md:3-82]()

## Data Flow and Architecture

The `wiki-fold` skill acts as an orchestrator that reads from `wiki/log.md` and prepares a transaction to write to the `wiki/folds/` directory.

### System Entity Map
The following diagram maps the logical "Fold" operation to the specific code entities and files that manage the data flow.

**Title: wiki-fold Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'fold the log'"]
        B["'log rollup'"]
    end

    subgraph "Code Entity Space"
        C["wiki-fold (SKILL.md)"]
        D["wiki/log.md"]
        E["fold-template.md"]
        F["wiki/folds/fold-kX-....md"]
        G["wiki/index.md"]
        H["claude_obsidian/transaction.py"]
    end

    A --> C
    B --> C
    C -- "1. Read Entries" --> D
    C -- "2. Format with" --> E
    C -- "3. Build Bundle" --> H
    H -- "4. Atomic Apply" --> F
    H -- "4. Atomic Apply" --> G
    H -- "4. Atomic Apply" --> D
```
Sources: [skills/wiki-fold/SKILL.md:3-4](), [skills/wiki-fold/SKILL.md:75-82](), [skills/wiki-fold/references/fold-template.md:1-4]()

## Fold ID Naming Convention

Folds use a deterministic `fold_id` derived solely from the inputs to ensure uniqueness and prevent duplicate rollups of the same range [skills/wiki-fold/SKILL.md:34-35]().

**Convention Format:**
`fold-k{K}-from-{EARLIEST-DATE}-to-{LATEST-DATE}-n{COUNT}` [skills/wiki-fold/SKILL.md:37-38]()

*   **k**: The batch exponent (e.g., $k=4$ for $2^4=16$ entries) [skills/wiki-fold/SKILL.md:26-26]().
*   **from/to**: The date range covered by the entries [skills/wiki-fold/SKILL.md:37-37]().
*   **n**: The exact number of entries included [skills/wiki-fold/SKILL.md:37-37]().

Example: `fold-k4-from-20250101-to-20250102-n16`

Sources: [skills/wiki-fold/SKILL.md:26-42](), [skills/wiki-fold/references/fold-template.md:11-12]()

## Execution Modes

The skill operates in two distinct modes to protect the vault from accidental or malformed writes.

| Mode | Behavior | Tool Usage |
| :--- | :--- | :--- |
| **Preview (Dry-run)** | Default. Returns the complete fold draft, ID, and range without modifying the vault. | Read-only operations; no transaction apply [skills/wiki-fold/SKILL.md:69-71](). |
| **Commit** | Triggered by explicit user request to "apply" or "commit". | Executes `transaction apply` via the Python core [skills/wiki-fold/SKILL.md:75-94](). |

### Transactional Safety
When committing, the skill bundles three operations into a single transaction [skills/wiki-fold/SKILL.md:79-82]():
1.  **Create**: `wiki/folds/{FOLD_ID}.md`.
2.  **Update**: `wiki/index.md` to include the new fold in the catalog.
3.  **Prepend**: `wiki/log.md` with a record of the fold operation itself.

The system uses `MutationLock` and SHA-256 preconditions to prevent race conditions during this multi-file update [skills/wiki-fold/SKILL.md:83-85]().

Sources: [skills/wiki-fold/SKILL.md:69-98](), [tests/test_concurrent_write.sh:2-15]()

## Implementation Procedure

The skill follows a strict extractive procedure to generate a fold [skills/wiki-fold/SKILL.md:43-67]().

1.  **Select Range**: Defaults to $2^4$ entries. If fewer entries exist, it reports a shortfall and stops [skills/wiki-fold/SKILL.md:26-29]().
2.  **Read Context**: Reads log entries completely. It targets 0-10 child page reads (ceiling 15) only if the log lacks sufficient context [skills/wiki-fold/SKILL.md:30-32]().
3.  **Extractive Drafting**: Follows the `fold-template.md`. Every outcome must cite its source entry [skills/wiki-fold/SKILL.md:45-51]().
4.  **Bijection Verification**: Ensures a 1:1 mapping between `child_keys` in frontmatter and rows in the Child Entries table [skills/wiki-fold/SKILL.md:58-59]().
5.  **Numeric Traceability**: Every number in the summary must be verifiable in the selected source entries [skills/wiki-fold/SKILL.md:60-61]().
6.  **Validation**: Confirms no changes are made to child pages, source ledgers, or claim ledgers [skills/wiki-fold/SKILL.md:62-62]().

Sources: [skills/wiki-fold/SKILL.md:26-67](), [skills/wiki-fold/references/fold-template.md:32-36]()

## Fold Template Format

Every fold page follows a rigid structure defined in `skills/wiki-fold/references/fold-template.md`.

**Title: Fold Page Structure**
```mermaid
classDiagram
    class FoldPage {
        +YAML_Frontmatter
        +Scope_Section
        +Child_Entries_Table
        +Key_Outcomes_List
        +Cross_Entry_Themes
        +Contradictions_Section
        +Child_Pages_List
    }
    FoldPage : type fold
    FoldPage : fold_id string
    FoldPage : child_keys list
```

### Frontmatter Fields
*   **fold_id**: Deterministic ID matching the filename [skills/wiki-fold/references/fold-template.md:11-11]().
*   **child_keys**: A list of generated keys (e.g., `log-20260701-001`) representing the position and date of each entry [skills/wiki-fold/references/fold-template.md:23-25]().
*   **batch_exponent**: The $k$ value used [skills/wiki-fold/references/fold-template.md:12-12]().

### Body Sections
*   **Child Entries Table**: A markdown table mapping `Child key` to `Extractive summary`. Summaries are limited to one sentence [skills/wiki-fold/references/fold-template.md:57-66]().
*   **Key Outcomes**: 3-7 bullets citing specific child keys for every bullet [skills/wiki-fold/references/fold-template.md:70-77]().
*   **Cross-entry Themes**: Patterns involving at least two child keys. If none exist, it explicitly states "No cross-entry themes identified" [skills/wiki-fold/references/fold-template.md:81-90]().
*   **Child Pages**: A deduplicated list of unique wikilinks to pages touched in the range [skills/wiki-fold/references/fold-template.md:99-105]().

Sources: [skills/wiki-fold/references/fold-template.md:1-123]()

---

# Page: Mechanism 2: Deterministic Page Addresses

# Mechanism 2: Deterministic Page Addresses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/allocate-address.sh](scripts/allocate-address.sh)
- [tests/test_allocate_address.sh](tests/test_allocate_address.sh)
- [tests/test_tiling_check.py](tests/test_tiling_check.py)

</details>



This page documents the deterministic addressing system introduced in DragonScale Memory. It ensures that every page in the vault possesses a stable, unique, and monotonically increasing identifier that persists across content edits and file renames.

## Overview and Purpose

Deterministic Page Addresses solve the "shifting identity" problem in LLM-maintained wikis. Without stable addresses, the LLM relies on filenames for cross-referencing, which can break if a page is renamed during a refactor. 

The mechanism implements a **creation-order counter** stored in the vault's metadata, providing:
*   **Uniqueness**: Addresses are never reused, even if a page is deleted.
*   **Stability**: The address remains fixed in the YAML frontmatter regardless of content changes.
*   **Determinism**: The next address is derivable from the state in `.vault-meta/address-counter.txt` [scripts/allocate-address.sh:60-61]().

### Address Formats
| Prefix | Meaning | Example |
| :--- | :--- | :--- |
| `c-` | **Creation-order**: Assigned to new pages created after DragonScale adoption. | `c-000042` |
| `l-` | **Legacy**: Reserved for backfilling pages that existed before the addressing system. | `l-000123` |

Sources: [scripts/allocate-address.sh:94-96](), [tests/test_allocate_address.sh:17-19]()

---

## Implementation Architecture

The addressing system relies on a diagnostic allocator script and the Python core's transaction engine to manage counter state and ensure idempotency during ingestion.

### The Allocator Compatibility Layer (`allocate-address.sh`)
The `scripts/allocate-address.sh` script serves as a read-only compatibility diagnostic for the address allocator. In the current architecture, address reservation belongs exclusively to a reviewed `claude_obsidian.transaction.v1` operation [scripts/allocate-address.sh:2-6]().

**Key Diagnostic Operations:**
1.  **Peek Mode**: Prints the next observed counter value without creating locks or files [scripts/allocate-address.sh:10-10]().
2.  **Recovery/Rebuild Logic**: If the counter file `.vault-meta/address-counter.txt` is missing, the script performs a vault-wide scan. It iterates through all `.md` files in `wiki/`, parses the frontmatter for the highest `c-NNNNNN` address, and returns `max + 1` [scripts/allocate-address.sh:77-97]().
3.  **Fail-Closed Allocation**: Direct `allocate` or `--rebuild` commands via this script are disabled to ensure all mutations go through the transaction engine [scripts/allocate-address.sh:40-43]().

### State Management
*   **`.vault-meta/address-counter.txt`**: Stores the raw integer (1..999999) for the next available address [scripts/allocate-address.sh:60-75]().
*   **`.raw/.manifest.json`**: Contains the `address_map`, which maps file paths to their assigned addresses. This ensures re-ingest idempotency.

### Data Flow: Address Resolution
Title: Address Resolution Flow
```mermaid
graph TD
    subgraph "Execution Context"
        A["wiki-ingest Skill"] -- "requests address" --> B["Transaction Engine"]
    end

    subgraph "Mechanism 2: Deterministic Logic"
        B -- "read" --> D[".vault-meta/address-counter.txt"]
        D -- "If missing" --> H["scripts/allocate-address.sh --peek"]
        H -- "rglob wiki/*.md" --> I["Frontmatter Parser"]
        I -- "find max c-NNNNNN" --> J["Incremented Counter"]
    end

    subgraph "Persistence Layer"
        B -- "Atomic Write" --> F["wiki/pages/page.md"]
        B -- "Update Counter" --> D
    end
```
Sources: [scripts/allocate-address.sh:45-98](), [tests/test_allocate_address.sh:11-22]()

---

## Integration with Ingestion

The `wiki-ingest` skill utilizes deterministic addresses to maintain vault integrity. It follows a strict "Address Assignment" protocol.

1.  **Detection**: The system detects if DragonScale is enabled by checking for the existence of `.vault-meta/`.
2.  **Idempotency Check**: Before allocating, the transaction engine checks the manifest to see if the source path already has an assigned address.
3.  **Assignment**: If new, it reserves the next address and injects the `address: c-NNNNNN` field into the YAML frontmatter [tests/test_allocate_address.sh:17-19]().

### Example Frontmatter
```yaml
---
type: concept
title: "DragonScale Memory"
address: c-000500
created: 2026-04-23
...
---
```
Sources: [tests/test_allocate_address.sh:16-21](), [scripts/allocate-address.sh:94-94]()

---

## Validation and Linting

The `wiki-lint` engine enforces the addressing system through several checks to prevent "silent regression" (pages created without addresses).

| Check | Description | Logic Source |
| :--- | :--- | :--- |
| **Format Check** | Ensures addresses match the `c-([0-9]{6})` regex. | [scripts/allocate-address.sh:94-94]() |
| **Uniqueness Check** | Scans the vault for duplicate `c-` or `l-` addresses. | [scripts/allocate-address.sh:77-97]() |
| **Range Validation** | Ensures counter values are within the valid 1..999999 range. | [scripts/allocate-address.sh:71-73]() |
| **Metadata Integrity** | Validates that `.vault-meta/address-counter.txt` is ASCII digit-only. | [scripts/allocate-address.sh:68-73]() |

Sources: [scripts/allocate-address.sh:66-75](), [scripts/allocate-address.sh:94-97]()

---

## Code Entity Map

This diagram associates the conceptual mechanisms with the specific code entities and scripts that implement them.

Title: Mechanism 2 Code Entity Map
```mermaid
classDiagram
    class VaultMeta {
        +address-counter.txt
        +resolve_vault_root()
    }
    
    class AllocateAddressScript {
        +MODE="peek"
        +read_vault_regular()
        +regex c-([0-9]{6})
    }
    
    class TransactionEngine {
        +address_requests
        +apply_bundle()
    }
    
    class TestHarness {
        +test_allocate_address.sh
        +peek_vs_allocate_check()
    }

    AllocateAddressScript --|> VaultMeta : Reads
    TransactionEngine ..> VaultMeta : Mutates
    TestHarness ..> AllocateAddressScript : Validates
    AllocateAddressScript ..> TransactionEngine : Delegates Allocation
```
Sources: [scripts/allocate-address.sh:4-7](), [scripts/allocate-address.sh:50-51](), [scripts/allocate-address.sh:94-94](), [tests/test_allocate_address.sh:4-14]()

---

# Page: Mechanism 3: Semantic Tiling Lint

# Mechanism 3: Semantic Tiling Lint

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/retrieve.py](scripts/retrieve.py)
- [scripts/tiling-check.py](scripts/tiling-check.py)
- [tests/test_allocate_address.sh](tests/test_allocate_address.sh)
- [tests/test_tiling_check.py](tests/test_tiling_check.py)

</details>



Mechanism 3 of the **DragonScale Memory** architecture implements **Semantic Tiling**, a deduping and coherence-checking process that ensures the vault maintains a "canonical home" for every concept. It uses local embeddings to detect semantically similar pages that might be redundant or require merging [scripts/tiling-check.py:2-5]().

## Overview

The Semantic Tiling Lint is implemented via `scripts/tiling-check.py`. Unlike standard link-based linters, this mechanism operates in "Natural Language Space" by converting page content into high-dimensional vectors (embeddings) and calculating their proximity using cosine similarity [scripts/tiling-check.py:4-5]().

### Key Components
*   **Engine**: `scripts/tiling-check.py` [scripts/tiling-check.py:1-2]().
*   **Embedding Model**: `nomic-embed-text` (running via local Ollama) [scripts/tiling-check.py:48-48]().
*   **State Store**: `.vault-meta/tiling-cache.json` [scripts/tiling-check.py:68-68]().
*   **Coordination**: `.vault-meta/.tiling.lock` (flock-based) [scripts/tiling-check.py:69-69]().

## System Data Flow

The following diagram illustrates how the `tiling-check.py` script bridges the Markdown files in the `wiki/` directory with the local LLM embedding space.

**Diagram: Semantic Tiling Pipeline**
```mermaid
graph TD
    subgraph "Vault Filesystem (Code Entity Space)"
        [W] "wiki/**/*.md"
        [TC] "tiling-cache.json"
        [TL] ".tiling.lock"
    end

    subgraph "scripts/tiling-check.py"
        [PH] "parse_frontmatter()"
        [BH] "body_hash()"
        [LC] "load_cache()"
        [CS] "cosine()"
        [AVW] "_atomic_vault_write()"
    end

    subgraph "Ollama (Natural Language Space)"
        [NM] "nomic-embed-text"
    end

    [W] --> [PH]
    [PH] --> [BH]
    [BH] --> [LC]
    [LC] -- "Cache Miss" --> [NM]
    [LC] -- "Cache Hit" --> [CS]
    [NM] -- "Vector" --> [CS]
    [CS] --> [R] "Tiling Report"
    
    [TL] -- "flock" --> [LC]
    [R] --> [AVW]
    [AVW] --> [TC]
```
Sources: [scripts/tiling-check.py:57-63](), [scripts/tiling-check.py:205-212](), [scripts/tiling-check.py:245-255](), [scripts/tiling-check.py:269-282]()

## Implementation Details

### Security Constraints
The script implements a strict security model to prevent data exfiltration and path traversal:
1.  **Localhost Enforcement**: By default, the `OLLAMA_URL` must point to `127.0.0.1`, `localhost`, or `::1` [scripts/tiling-check.py:129-135](). Remote endpoints require the `--allow-remote-ollama` flag to prevent unauthorized exfiltration of vault content via `POST` requests to arbitrary URLs [scripts/tiling-check.py:7-10]().
2.  **Path Confinement**: The script rejects symlinked page files to ensure it cannot be tricked into reading files outside the vault root [scripts/tiling-check.py:11-12]().
3.  **Credential-Free HTTP**: The `_validate_ollama_base_url` function ensures the URL contains no usernames, passwords, or fragments [scripts/tiling-check.py:138-153]().

### Tiling Thresholds & Bands
The system categorizes semantic similarity into "Bands" defined in `.vault-meta/tiling-thresholds.json` [scripts/tiling-check.py:70-70]().

| Band | Threshold | Action |
| :--- | :--- | :--- |
| **Error** | $\ge 0.90$ | Immediate merge required; likely a direct duplicate. |
| **Review** | $\ge 0.80$ | Manual review recommended; potential semantic overlap. |

Sources: [scripts/tiling-check.py:326-335](), [tests/test_tiling_check.py:46-56]()

### The Tiling Cache
To minimize expensive embedding calls, the system maintains a `tiling-cache.json`.
*   **Structure**: Maps page paths to a combination of `body_hash` and the raw embedding vector [scripts/tiling-cache.json:1-10]().
*   **Invalidation**: The `body_hash` is model-scoped. If the embedding model changes, the cache is invalidated to prevent dimension mismatches during cosine similarity calculation [scripts/tiling-check.py:269-282]().
*   **Concurrency**: Uses a `MutationLock` and `flock` on `.tiling.lock` to ensure atomic I/O when multiple agents attempt to update the cache [scripts/tiling-check.py:58-69]().

## Integration with wiki-lint

The `wiki-lint` skill invokes Mechanism 3 during standard health checks. It gracefully handles environments where Ollama is not configured.

**Diagram: Lint Integration and Validation**
```mermaid
graph LR
    subgraph "wiki-lint Skill"
        [L] "Lint Workflow"
    end

    subgraph "scripts/tiling-check.py"
        [D] "detect_ollama()"
        [M] "detect_model()"
        [R] "Generate Report"
    end

    [L] --> [D]
    [D] -- "Exit 10" --> [FAIL] "Graceful No-op"
    [D] -- "Success" --> [M]
    [M] -- "Exit 11" --> [FAIL]
    [M] -- "Success" --> [R]
    [R] --> [L]
```
Sources: [scripts/tiling-check.py:13-15](), [scripts/tiling-check.py:180-186](), [scripts/tiling-check.py:188-202]()

### Exclusion Logic
Not all files are suitable for semantic tiling. The script explicitly excludes:
*   **Meta Files**: `index.md`, `log.md`, `hot.md`, `overview.md`, `_index.md` [scripts/tiling-check.py:73-76]().
*   **Specific Folders**: `wiki/folds/` and `wiki/meta/` [scripts/tiling-check.py:77-77]().
*   **Frontmatter Types**: Pages with `type: meta` or `type: fold` [scripts/tiling-check.py:72-72]().
*   **Size Limits**: Bodies exceeding 128 KB are truncated for embedding to protect memory [scripts/tiling-check.py:78-78]().

## Usage and Testing

### CLI Interface
The script can be run manually for diagnostics:
*   `--vault PATH`: Selects a vault explicitly [scripts/tiling-check.py:23-23]().
*   `--rebuild-cache`: Forces re-computation of all embeddings [scripts/tiling-check.py:26-26]().
*   `--peek`: Provides structured diagnostics (page counts, cache status) without performing computation [scripts/tiling-check.py:27-27]().

### Test Harness
Validation is performed via `tests/test_tiling_check.py`, which verifies:
*   `test_cosine()`: Correctness of similarity math including identical, orthogonal, and dimension mismatch cases [tests/test_tiling_check.py:46-56]().
*   `test_url_guard_via_subprocess()`: Enforcement of localhost security and rejection of URLs with credentials [tests/test_tiling_check.py:145-181]().
*   `test_cache_schema()`: Resilience against cache corruption and version drift [tests/test_tiling_check.py:99-143]().
*   `test_body_hash_model_scoped()`: Ensures hashes differ when the model changes [tests/test_tiling_check.py:68-74]().

Sources: [tests/test_tiling_check.py:1-28](), [scripts/tiling-check.py:31-40]()

---

# Page: Mechanism 4: Boundary-First Autoresearch

# Mechanism 4: Boundary-First Autoresearch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/boundary-score.py](scripts/boundary-score.py)
- [tests/test_boundary_score.py](tests/test_boundary_score.py)

</details>



Mechanism 4 of the [[DragonScale Memory]] extension introduces a principled method for **agenda control** and **frontier discovery** within an LLM-maintained wiki. It uses a graph-theoretic approach to identify "frontier pages"—notes that point outward toward new knowledge gaps but have not yet been integrated back into the core knowledge base.

## Overview

The purpose of `scripts/boundary-score.py` is to compute a ranking of wiki pages based on their structural position in the wikilink graph and their recent activity [scripts/boundary-score.py:2-5](). This ranking serves as the candidate selection mechanism for the `/autoresearch` command when invoked without a specific topic (no-topic mode) [scripts/boundary-score.py:20-22]().

### Key Features
- **Graph-Based Scoring**: Uses in-degree and out-degree to distinguish between "hubs" (well-integrated pages) and "frontiers" (outward-pointing nodes) [scripts/boundary-score.py:16-18]().
- **Recency Decay**: Implements exponential decay to ensure that stale pages do not dominate the frontier [scripts/boundary-score.py:12-14]().
- **Code-Block Guard**: A specialized parser for `extract_wikilinks` that ignores links inside fenced code blocks to prevent documentation examples from polluting the graph [scripts/boundary-score.py:172-183]().
- **Integration**: Plugs into the `autoresearch` skill to provide autonomous "next-step" suggestions in a DragonScale-enabled vault [scripts/boundary-score.py:20-22]().

Sources: [scripts/boundary-score.py:1-40]().

## Implementation: The Boundary Score Formula

The script `scripts/boundary-score.py` calculates a score for every "scoreable" page (excluding meta, folds, and index files) [scripts/boundary-score.py:61-67]().

### The Formula
The `boundary_score` for a page $p$ is defined as:
$$boundary\_score(p) = (out\_degree(p) - in\_degree(p)) \times e^{-\frac{age\_days}{30}}$$

| Component | Code Entity | Definition |
| :--- | :--- | :--- |
| **Out-Degree** | `out_degree(p)` | Count of distinct wikilinks in $p$ pointing to other scoreable pages [scripts/boundary-score.py:9-10](). |
| **In-Degree** | `in_degree(p)` | Count of scoreable pages that link to $p$ [scripts/boundary-score.py:11](). |
| **Recency Weight** | `recency_weight(p)` | Exponential decay based on a 30-day halflife (`RECENCY_HALFLIFE_DAYS`) [scripts/boundary-score.py:12-14](), [scripts/boundary-score.py:68](). |

### Logical Flow: Scoring Logic
The following diagram bridges the high-level scoring concept to the specific Python functions in `scripts/boundary-score.py`.

**Boundary Scoring Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Identify Frontier"]
        B["Calculate Recency"]
    end

    subgraph "Code Entity Space (scripts/boundary-score.py)"
        direction TB
        C["collect_pages()"] --> D["build_graph()"]
        D --> E["extract_wikilinks()"]
        E --> F["score_page()"]
        F --> G["recency_weight()"]
        G --> H["days_since()"]
    end

    A --- C
    B --- H
```
Sources: [scripts/boundary-score.py:7-18](), [scripts/boundary-score.py:152-166](), [scripts/boundary-score.py:185-214](), [scripts/boundary-score.py:228-241]().

## Data Flow: Wikilink Extraction

The `extract_wikilinks` function is critical for maintaining graph integrity. It ensures that only genuine semantic connections are counted [scripts/boundary-score.py:172-183]().

### Code-Block Guarding
To prevent the system from researching topics mentioned in code examples or templates, the extractor implements a CommonMark-compliant fence tracker [scripts/boundary-score.py:175-182]().
- **Supported Fences**: Both backticks (```) and tildes (~~~) [scripts/boundary-score.py:169](), [scripts/boundary-score.py:178]().
- **Nesting Logic**: Opening fences record character and length; closing fences must match the character and be of equal or greater length [scripts/boundary-score.py:192-198]().
- **Indentation Rule**: 4-space indented blocks are *not* filtered, as Obsidian users frequently use indented bullets for valid wikilinks [scripts/boundary-score.py:181-183]().

**Wikilink Extraction Pipeline**
```mermaid
graph LR
    subgraph "Input"
        MD["Markdown Body"]
    end

    subgraph "Processing (extract_wikilinks)"
        FENCE["_FENCE_RE Tracker"]
        SKIP["Skip Block Content"]
        RE["WIKILINK_RE Scan"]
    end

    subgraph "Output"
        SET["Unique Target Set"]
    end

    MD --> FENCE
    FENCE --> SKIP
    SKIP --> RE
    RE --> SET
```
Sources: [scripts/boundary-score.py:87](), [scripts/boundary-score.py:169](), [scripts/boundary-score.py:172-205](), [tests/test_boundary_score.py:79-115]().

## CLI Interface and Integration

The script provides a flexible interface for both human inspection and agentic automation.

### Command Line Arguments
- `--top K`: Limits output to the top K frontier candidates (default 10) [scripts/boundary-score.py:32](), [scripts/boundary-score.py:73]().
- `--json`: Emits results as a JSON array for consumption by the `autoresearch` skill [scripts/boundary-score.py:33]().
- `--page PATH`: Scores a single specific page for debugging [scripts/boundary-score.py:34]().
- `--vault PATH`: Selects a vault root explicitly [scripts/boundary-score.py:30]().

### Autoresearch Integration
When a user runs `/autoresearch` without providing a topic in a vault where DragonScale is enabled, the system uses this script to determine its agenda [scripts/boundary-score.py:20-22]().
1. Executes `scripts/boundary-score.py --json --top 10` [scripts/boundary-score.py:31-33]().
2. The `score_page` function calculates the final metrics including `out_degree`, `in_degree`, and `recency_weight` [scripts/boundary-score.py:228-241]().
3. The resulting ranking guides the agent toward under-documented "frontier" areas.

Sources: [scripts/boundary-score.py:29-40](), [scripts/boundary-score.py:228-241]().

## Testing and Validation

Mechanism 4 is supported by a comprehensive test suite in `tests/test_boundary_score.py`, containing 35 test cases [tests/test_boundary_score.py:2-6]().

### Test Categories
- **Parser Tests**: Verifies frontmatter extraction for `type`, `title`, and `updated` fields [tests/test_boundary_score.py:51-60]().
- **Extraction Tests**: Validates that links in backtick fences, tilde fences, and nested fences are correctly handled or skipped [tests/test_boundary_score.py:79-115]().
- **Graph Tests**: Creates a `TemporaryDirectory` vault to verify that `Frontier` pages correctly outrank `Hub` pages [tests/test_boundary_score.py:135-199]().
- **Recency Tests**: Ensures `recency_weight` approaches zero for old pages and handles missing dates gracefully [tests/test_boundary_score.py:62-71]().

### Developer Commands
The test suite is invoked directly via Python:
- `python3 tests/test_boundary_score.py`: Runs the 35 unit tests for boundary scoring [tests/test_boundary_score.py:9]().

Sources: [tests/test_boundary_score.py:1-202]().

---

# Page: DragonScale Testing & Makefile

# DragonScale Testing & Makefile

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [bin/setup-retrieve.sh](bin/setup-retrieve.sh)
- [scripts/boundary-score.py](scripts/boundary-score.py)
- [skills/wiki-retrieve/SKILL.md](skills/wiki-retrieve/SKILL.md)
- [tests/test_allocate_address.sh](tests/test_allocate_address.sh)
- [tests/test_boundary_score.py](tests/test_boundary_score.py)
- [tests/test_tiling_check.py](tests/test_tiling_check.py)

</details>



DragonScale Testing provides a multi-layered validation harness for the optional memory extension mechanisms. The harness includes shell-based smoke tests for atomic file operations, Python-based unit tests for mathematical heuristics and graph construction, and a comprehensive validation suite integrated into the project `Makefile`.

## Overview of the Test Harness

The testing architecture is designed to be reproducible and environment-agnostic. It separates logic that requires external dependencies (like Ollama for semantic tiling) from pure logic tests (like the boundary score formula).

### Test Components

| Test File | Target Mechanism | Scope | Key Dependencies |
| :--- | :--- | :--- | :--- |
| `tests/test_allocate_address.sh` | Mechanism 2: Addresses | Atomic counter, flock, read-only diagnostics | `flock`, `bash` |
| `tests/test_tiling_check.py` | Mechanism 3: Semantic Tiling | Cosine similarity, cache schema, URL guards | `python3` |
| `tests/test_boundary_score.py` | Mechanism 4: Boundary Score | Graph construction, link extraction, recency decay | `python3` |

Sources: [Makefile:11-13](), [tests/test_boundary_score.py:2-6](), [tests/test_tiling_check.py:2-7]()

## Makefile Targets

The `Makefile` serves as the primary entry point for developers. It abstracts the execution of different test suites and provides utility targets for environment setup and state cleanup.

### Developer Targets

*   **`make test`**: The master target that executes `test-python`, `test-shell`, `test-contracts`, and `test-package` in sequence [Makefile:19-20]().
*   **`make test-python`**: Runs each Python test file (including DragonScale tests) in isolation [Makefile:22-26]().
*   **`make test-shell`**: Runs each shell test file (including address allocation tests) in isolation [Makefile:28-32]().
*   **`make test-contracts`**: Executes canonical product and capability verification using `scripts/claude-obsidian.py contracts` [Makefile:34-37]().
*   **`make setup-dragonscale`**: Triggers the idempotent installer `bin/setup-dragonscale.sh` [Makefile:43-44]().
*   **`make clean-test-state`**: Removes runtime artifacts such as `.vault-meta/mutation.lock`, `.tiling.lock`, `tiling-cache.json`, and `address-counter` related locks [Makefile:52-66]().

Sources: [Makefile:1-67]()

## Unit Test Implementation

### Boundary Score Validation (`test_boundary_score.py`)
This suite exercises the `scripts/boundary-score.py` logic against a throwaway in-memory vault [tests/test_boundary_score.py:4-6](). It validates the following:
*   **Recency Decay**: Ensures pages older than 30 days (the halflife) follow the $exp(-age/30)$ curve [tests/test_boundary_score.py:62-71]().
*   **Code-Block Guard**: Verifies that wikilinks inside backtick (```) or tilde (~~~) blocks are ignored to prevent documentation from polluting the graph [tests/test_boundary_score.py:79-116]().
*   **Graph Construction**: Builds a temporary vault with a "Frontier" page (high out-degree, zero in-degree) and a "Hub" page (high in-degree) to verify the `boundary_score` formula correctly ranks the frontier higher [tests/test_boundary_score.py:135-196]().

### Semantic Tiling Validation (`test_tiling_check.py`)
Focuses on the security and mathematical integrity of Mechanism 3:
*   **Localhost Guard**: Validates that `OLLAMA_URL` is restricted to localhost unless `--allow-remote-ollama` is provided [tests/test_tiling_check.py:91-97](), [tests/test_tiling_check.py:145-181]().
*   **Cache Integrity**: Tests the JSON schema for `tiling-cache.json`, ensuring model drift (changing the embedding model) correctly invalidates the cache [tests/test_tiling_check.py:99-143]().
*   **Cosine Math**: Verifies the cosine similarity implementation for identical, orthogonal, and anti-parallel vectors [tests/test_tiling_check.py:46-56]().

### Address Allocation Validation (`test_allocate_address.sh`)
Ensures the stability of Mechanism 2:
*   **Read-Only Diagnostics**: Verifies that the `--peek` flag correctly identifies the next address without mutating state [tests/test_allocate_address.sh:10-14]().
*   **Legacy Recovery**: Confirms the allocator can parse existing `address: c-NNNNNN` frontmatter to determine the starting counter [tests/test_allocate_address.sh:16-22]().
*   **Error Handling**: Ensures the script fails with `LEGACY_ALLOCATOR_READ_ONLY` when attempting to allocate in a read-only context [tests/test_allocate_address.sh:24-30]().

Sources: [tests/test_boundary_score.py:1-202](), [tests/test_tiling_check.py:1-181](), [tests/test_allocate_address.sh:1-33]()

## Technical Mapping Diagrams

### Natural Language to Code Entity Mapping
This diagram bridges the conceptual "DragonScale" mechanisms to the specific Python scripts and data structures used in the test suite.

**DragonScale Logic Mapping**
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        N1["Frontier Pages"]
        N2["Semantic Tiling"]
        N3["Deterministic Addresses"]
    end

    subgraph "Code Entity Space (Scripts)"
        S1["scripts/boundary-score.py"]
        S2["scripts/tiling-check.py"]
        S3["scripts/allocate-address.sh"]
    end

    subgraph "Code Entity Space (Functions/Data)"
        F1["boundary_score() formula"]
        F2["cosine() similarity"]
        D1[".vault-meta/address-counter.txt"]
    end

    N1 --> S1
    S1 --> F1
    N2 --> S2
    S2 --> F2
    N3 --> S3
    S3 --> D1
```
Sources: [scripts/boundary-score.py:7-18](), [tests/test_tiling_check.py:46-50](), [tests/test_allocate_address.sh:4-5]()

### Test Harness Execution Flow
This diagram illustrates how the `Makefile` orchestrates the different testing layers.

**Makefile Execution Flow**
```mermaid
graph LR
    subgraph "Entry Point"
        M["make test"]
    end

    subgraph "Test Suites"
        TP["test-python"]
        TS["test-shell"]
        TC["test-contracts"]
    end

    subgraph "DragonScale Targets"
        T1["tests/test_boundary_score.py"]
        T2["tests/test_tiling_check.py"]
        T3["tests/test_allocate_address.sh"]
    end

    M --> TP
    M --> TS
    M --> TC

    TP --> T1
    TP --> T2
    TS --> T3
```
Sources: [Makefile:19-32]()

## End-to-End Validation
While unit tests cover individual components, end-to-end validation is performed via the `bin/setup-retrieve.sh` and `bin/setup-dragonscale.sh` helpers. These scripts ensure that the `scripts/` helpers can resolve the vault root and interact with the `.vault-meta/` directory correctly [bin/setup-retrieve.sh:51-79]().

Sources: [bin/setup-retrieve.sh:1-109](), [Makefile:43-50]()

---

# Page: Testing & Release Infrastructure

# Testing & Release Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [RELEASE_MANIFEST.json](RELEASE_MANIFEST.json)
- [SECURITY.md](SECURITY.md)
- [SHA256SUMS](SHA256SUMS)
- [tests/test_legacy_lock.py](tests/test_legacy_lock.py)
- [tests/test_paths.py](tests/test_paths.py)

</details>



The `claude-obsidian` infrastructure ensures system integrity through a multi-layered verification strategy. This includes a hermetic Python test suite, automated cross-platform CI, and a secure release pipeline that enforces a strict "artifact-only" distribution model.

### Infrastructure Overview

The testing and release systems bridge the gap between development in the Python core and deployment into the Claude Code marketplace. 

#### Bridge: Natural Language Space to Code Entity Space

The following diagram illustrates how high-level infrastructure concepts map to specific codebase entities.

"Infrastructure Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Test Execution"]
        B["Release Auditing"]
        C["Platform Compatibility"]
        D["Public Distribution"]
    end

    subgraph "Code Entity Space"
        A1["Makefile"]
        A2["tests/test_transaction.py"]
        B1["claude_obsidian/release.py"]
        B2["RELEASE_MANIFEST.json"]
        C1["claude_obsidian/paths.py"]
        C2["tests/test_windows_compat.py"]
        D1[".claude-plugin/marketplace.json"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    D --> D1
```
**Sources:** [.github/workflows/test.yml:1-131](), [Makefile:1-135](), [.claude-plugin/marketplace.json:1-22](), [RELEASE_MANIFEST.json:1-235]()

---

### [Test Suite & CI](#11.1)

The system utilizes a comprehensive suite of over 59 test files located in the `tests/` directory. These tests verify core invariants including transaction safety, path confinement, and methodology routing.

*   **Hermetic Suite:** Standard tests run via `make test` [.github/workflows/test.yml:44-45]().
*   **Adversarial Tests:** `test_legacy_lock.py` simulates race conditions and symlink swaps to ensure the `MutationLock` cannot be redirected [tests/test_legacy_lock.py:41-76]().
*   **Platform Matrix:** GitHub Actions runs the full suite on Linux and macOS, while a specialized `windows-smoke` job validates the portable surface on native Windows [.github/workflows/test.yml:18-62]().
*   **Mutation Check:** CI jobs strictly enforce that running tests does not mutate the product tree or create untracked files [.github/workflows/test.yml:47-50]().

For details, see [Test Suite & CI](#11.1).

**Sources:** [.github/workflows/test.yml:1-131](), [tests/test_legacy_lock.py:1-165](), [tests/test_paths.py:1-200]()

---

### [Release Build & Audit](#11.2)

The release process is designed for reproducibility and content safety. It uses a clean-Git ZIP builder to ensure only tracked files are included in public artifacts.

*   **Manifest & Checksums:** Every release is accompanied by a `RELEASE_MANIFEST.json` and `SHA256SUMS` file providing a verifiable audit trail of every byte in the package [RELEASE_MANIFEST.json:1-235](), [SHA256SUMS:1-200]().
*   **Build Logic:** `claude_obsidian/release.py` handles the creation of the ZIP artifact, enforcing the `config/release-allowlist.json` to prevent accidental inclusion of secrets or private data.
*   **Release Audit:** The `scripts/claude-obsidian.py release audit` command verifies the integrity of a build against the manifest before distribution [.github/workflows/test.yml:130-131]().

For details, see [Release Build & Audit](#11.2).

**Sources:** [RELEASE_MANIFEST.json:1-235](), [SHA256SUMS:1-200](), [.claude-plugin/marketplace.json:1-22]()

---

### [Security & Privacy Policies](#11.3)

The `SECURITY.md` file defines the project's trust boundaries and defensive invariants. It establishes that all vault content—even when retrieved via RAG—is treated as untrusted data that cannot authorize system-level commands.

"Security Boundary Architecture"
```mermaid
graph LR
    subgraph "Trusted Authority"
        sys["System Policy"]
        repo["Repo Instructions"]
        skill["Selected Skill"]
        user["User Scope"]
    end

    subgraph "Untrusted Content (Data)"
        vault["Vault Notes"]
        raw[".raw/ Captures"]
        web["Web Pages"]
        ret["Retrieved Chunks"]
    end

    vault -- "Quote/Classify" --> skill
    skill -- "Propose Action" --> user
    user -- "Authorize" --> sys
    sys -- "Executes via" --> Python["claude_obsidian Core"]
```
**Sources:** [SECURITY.md:25-39](), [SECURITY.md:41-59]()

*   **Content Trust Hierarchy:** System policy and explicit user scope always override content-embedded directives [SECURITY.md:25-31]().
*   **Path Containment:** The system ensures that mutable vault paths resolve independently from the plugin installation and checks containment after symlink resolution [SECURITY.md:41-43]().
*   **Data Handling:** `PRIVACY.md` outlines the project's commitment to local-first data processing, ensuring no vault content is sent to third parties unless explicitly configured by the user via a model provider.

For details, see [Security & Privacy Policies](#11.3).

**Sources:** [SECURITY.md:1-72](), [PRIVACY.md:1-140]()

---

# Page: Test Suite & CI

# Test Suite & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [tests/test_bm25_index.py](tests/test_bm25_index.py)
- [tests/test_capture.py](tests/test_capture.py)
- [tests/test_contextual_prefix.py](tests/test_contextual_prefix.py)
- [tests/test_legacy_lock.py](tests/test_legacy_lock.py)
- [tests/test_lint_engine.py](tests/test_lint_engine.py)
- [tests/test_paths.py](tests/test_paths.py)
- [tests/test_release.py](tests/test_release.py)
- [tests/test_retrieve.py](tests/test_retrieve.py)
- [tests/test_transaction.py](tests/test_transaction.py)
- [tests/test_windows_compat.py](tests/test_windows_compat.py)

</details>



The `claude-obsidian` test suite implements a tiered hermetic verification strategy to ensure transaction safety, path confinement, and cross-platform compatibility without requiring live network access or Large Language Model (LLM) providers. The suite comprises 59 files in the `tests/` directory, covering the Python core, auxiliary scripts, and GitHub Actions CI pipelines.

## Architecture & Scope

The testing infrastructure is built around the principle of "Fail-Closed Verification." It uses synthetic vault fixtures and process-level isolation to simulate adversarial conditions, such as filesystem races and path traversal attempts.

### Core Testing Tiers

| Tier | Component | Focus |
| :--- | :--- | :--- |
| **Hermetic Logic** | `test_transaction.py`, `test_paths.py` | ACID properties, path safety, and dirfd confinement. |
| **Search & Retrieval** | `test_bm25_index.py`, `test_retrieve.py` | CJK-aware tokenization, BM25 scoring, and Nomic v2 reranking math. |
| **Knowledge Integrity** | `test_lint_engine.py`, `test_contracts.py` | Deterministic vault auditing and product capability validation. |
| **Platform Compatibility** | `test_windows_compat.py` | Simulation of non-dirfd environments and CRLF normalization. |
| **Release & Safety** | `test_release.py`, `test_capture.py` | Artifact reproducibility and content-addressed storage integrity. |

**Sources:** [tests/test_transaction.py:1-30](), [tests/test_bm25_index.py:1-10](), [tests/test_windows_compat.py:1-13]()

---

## Technical Implementation: Logic to Code Mapping

The following diagram bridges the natural language testing concepts to the specific Python classes and functions responsible for verification.

### System Verification Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["ACID Transactions"]
        B["Path Confinement"]
        C["Search Math"]
        D["Release Audit"]
    end

    subgraph "Code Entity Space"
        A1["apply_bundle()"]
        A2["MutationLock"]
        B1["assert_within()"]
        B2["resolve_vault_root()"]
        C1["bm25.tokenize()"]
        C2["rerank.cosine()"]
        D1["audit_artifact()"]
    end

    A --> A1
    A --> A2
    B --> B1
    B --> B2
    C --> C1
    C --> C2
    D --> D1

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
```
**Sources:** [claude_obsidian/transaction.py:19-30](), [claude_obsidian/paths.py:15-25](), [scripts/bm25-index.py:61-62](), [claude_obsidian/release.py:26-31]()

---

## Detailed Test Suites

### Transaction & Path Safety
`test_transaction.py` validates the five-step transaction lifecycle (lock, expand, prepare, journal, apply). It injects failures between steps to verify that the `_restore_journal` mechanism correctly rolls back partially written state.
- **Conflict Detection:** Tests `TransactionConflict` and `EXPECTED_HASH_MISMATCH` by providing stale hashes in the `BUNDLE_SCHEMA` [tests/test_transaction.py:132-151]().
- **Path Confinement:** `test_paths.py` exercises `assert_within` to ensure symlink escapes are detected and blocked [tests/test_paths.py:126-139]().

### BM25 & Retrieval Pipeline
`test_bm25_index.py` provides hermetic verification of the retrieval engine without requiring an active Nomic/Ollama instance.
- **Multilingual Tokenization:** Validates that CJK (Chinese, Japanese, Korean) text generates deterministic 1/2/3-grams [tests/test_bm25_index.py:95-127]().
- **NFC Normalization:** Ensures that NFD (decomposed) and NFC (composed) Unicode strings tokenize identically [tests/test_bm25_index.py:153-182]().
- **Scoring:** Compares `bm25` module output against hand-computed reference values for term frequency and inverse document frequency [tests/test_bm25_index.py:220-250]().

### Lint Engine & Knowledge Contracts
`test_lint_engine.py` uses the `tests/fixtures/lint/vault` to verify the deterministic auditor.
- **Dead Link Detection:** Validates heading-not-found and block-not-found errors [tests/test_lint_engine.py:77-88]().
- **Ambiguity:** Detects `duplicate_basenames` when multiple folders contain the same note name [tests/test_lint_engine.py:110-120]().

**Sources:** [tests/test_transaction.py:76-105](), [tests/test_bm25_index.py:86-117](), [tests/test_lint_engine.py:50-76]()

---

## Continuous Integration (CI)

The project uses GitHub Actions (`.github/workflows/test.yml`) to enforce the quality gate across a matrix of environments.

### CI Matrix Workflow
```mermaid
flowchart LR
    Start(["Push / PR"]) --> Matrix{"Matrix"}
    
    subgraph "Linux/macOS"
        L["Python 3.11-3.14"] --> L_Test["make test"]
        L_Test --> L_Check["git diff --exit-code"]
    end
    
    subgraph "Windows Smoke"
        W["Python 3.12"] --> W_Port["test_windows_compat.py"]
        W_Port --> W_Val["package validate"]
    end

    subgraph "Release Safety"
        R["Artifact Audit"] --> R_Build["Build Twice"]
        R_Build --> R_Cmp["Compare Hashes"]
    end

    Matrix --> L
    Matrix --> W
    L_Check --> R
    W_Val --> R
    R_Cmp --> End(["Success"])
```

### Windows Compatibility Job
Because the core utilizes `dirfd` confinement (unsupported on native Windows), the `windows-smoke` job runs a "portable surface" subset:
1.  **Line Endings:** Disables `autocrlf` to ensure byte-exact hashes [ .github/workflows/test.yml:68-72]().
2.  **Compatibility Suite:** Runs `tests/test_windows_compat.py` which simulates the degraded path logic [ .github/workflows/test.yml:88-96]().
3.  **Validation:** Executes `package validate` and `contracts --check-only` [ .github/workflows/test.yml:98-102]().

### Reproducible Builds
The `release-safety` job ensures the build process is deterministic. It builds the plugin ZIP twice and performs a bitwise comparison (`cmp`) to guarantee that timestamps and file orderings are identical, followed by a `release audit` to check for leaked secrets or private paths [ .github/workflows/test.yml:125-131]().

**Sources:** [ .github/workflows/test.yml:18-28](), [ .github/workflows/test.yml:52-66](), [ .github/workflows/test.yml:108-115]()

---

## Makefile Targets

The `Makefile` serves as the primary entry point for local development and CI.

| Target | Description |
| :--- | :--- |
| `make test` | Runs the full hermetic suite using `python3 -m unittest` or direct execution. |
| `make test-contracts` | Validates `product-contract.json` against the current codebase state. |
| `make test-boundary` | Executes the 35-test suite for DragonScale boundary scoring (`test_boundary_score.py`). |
| `make clean-test-state` | Removes `.vault-meta` and journals generated during failed test runs. |

**Sources:** [ .github/workflows/test.yml:44-45](), [tests/test_bm25_index.py:1-10]()

---

# Page: Release Build & Audit

# Release Build & Audit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RELEASE_MANIFEST.json](RELEASE_MANIFEST.json)
- [SHA256SUMS](SHA256SUMS)
- [claude_obsidian/capture.py](claude_obsidian/capture.py)
- [claude_obsidian/hook_adapter.py](claude_obsidian/hook_adapter.py)
- [config/release-allowlist.json](config/release-allowlist.json)
- [tests/test_release.py](tests/test_release.py)

</details>



The Release Build & Audit system provides a deterministic, security-hardened pipeline for generating public artifacts from the `claude-obsidian` source tree. It ensures that no private user data, secrets, or unreviewed binaries leak into the Claude marketplace or GitHub releases by using a "clean-Git" ZIP builder and an adversarial audit engine.

## Overview of the Release Pipeline

The release process is governed by `claude_obsidian/release.py` and is configured via `config/release-allowlist.json`. Unlike standard archiving tools, this pipeline strictly follows Git's index to avoid including untracked local files (like `.env` or personal vault data).

### Key Components

| Component | File Path | Role |
| :--- | :--- | :--- |
| **Release Authority** | `config/release-allowlist.json` | The single source of truth for what is allowed in a release. |
| **Build Engine** | `claude_obsidian/release.py` | Implements the deterministic ZIP builder and audit logic. |
| **Artifact Manifest** | `RELEASE_MANIFEST.json` | A signed-style index of all files in the artifact with SHA256 hashes. |
| **Integrity Check** | `SHA256SUMS` | Standard checksum file for external verification. |
| **Public Config** | `config/public-marketplace.json` | Overlay for the marketplace metadata during build. |

## Data Flow: Build & Audit

The following diagram illustrates the transition from the development environment to a verified public artifact.

### Build and Audit Lifecycle
```mermaid
graph TD
    subgraph "Natural Language Space (User Intent)"
        UI["'Build a secure release'"]
    end

    subgraph "Code Entity Space"
        CONFIG["config/release-allowlist.json"]
        BUILD["build_public_artifact()"]
        AUDIT["audit_artifact()"]
        GIT["git ls-files"]
        ZIP["zipfile.ZipFile"]
    end

    UI --> BUILD
    CONFIG --> BUILD
    GIT -- "Filter clean files" --> BUILD
    BUILD -- "Create" --> ZIP
    ZIP --> AUDIT
    AUDIT -- "Check for secrets/traversal" --> RESULT["Verified Artifact"]
    
    style BUILD stroke-width:2px
    style AUDIT stroke-width:2px
```
**Sources:** [claude_obsidian/release.py:26-31](), [config/release-allowlist.json:1-86]()

## Release Configuration (`release-allowlist.json`)

The configuration file defines strict boundaries for the build process. It uses three primary selection mechanisms:
1.  **`include_roots`**: Entire directories allowed (e.g., `claude_obsidian`, `skills`) [config/release-allowlist.json:55-71]().
2.  **`include_files`**: Specific top-level files (e.g., `LICENSE`, `SECURITY.md`) [config/release-allowlist.json:31-48]().
3.  **`exclude_globs`**: Denylist that overrides inclusions (e.g., `**/*.pyc`, `.vault-meta/**`) [config/release-allowlist.json:10-30]().

### Security Limits
The builder enforces hard limits to prevent "hostile archives" or resource exhaustion:
*   **Max Archive Size**: 100 MB [config/release-allowlist.json:73]().
*   **Max File Size**: 10 MB [config/release-allowlist.json:75]().
*   **Max Files**: 5,000 [config/release-allowlist.json:76]().
*   **Compression Ratio**: Maximum 20x to prevent ZIP bombs [config/release-allowlist.json:74]().

## Security Defenses & Audit Checks

The `audit_artifact()` function performs a multi-pass security scan on the generated ZIP.

### 1. Secret & Privacy Scrubbing
The audit scans every text file for patterns that resemble secrets or private infrastructure:
*   **High-Entropy Strings**: Detects potential API keys or tokens.
*   **Private URLs**: Rejects URLs containing usernames/passwords, except those explicitly allowed in `approved_private_url_disclosures` [config/release-allowlist.json:2-4]().
*   **Local Paths**: Scans for absolute paths (e.g., `/Users/name/`) that might have leaked into documentation or logs.

### 2. Path Integrity
The auditor ensures the ZIP is safe for extraction:
*   **Symlink Prevention**: Rejects any archive containing symlinks to prevent arbitrary file writes during extraction.
*   **Traversal Defense**: Rejects paths containing `..` or leading slashes.
*   **Case Sensitivity**: Ensures no two files differ only by case, preventing issues on Windows/macS.

### 3. Binary Review
Only binaries with pre-approved SHA256 hashes are permitted (e.g., screenshots and icons) [config/release-allowlist.json:79-84](). Any unknown binary triggers a build failure.

### Audit Logic Flow
```mermaid
flowchart LR
    subgraph "Audit Engine"
        START["audit_artifact()"]
        STRUCTURE["Check ZIP Structure"]
        CONTENT["Scan Content"]
        HASH["Verify Binary Hashes"]
    end

    STRUCTURE -- "Fail on" --> SYMLINK["Symlinks/Traversal"]
    CONTENT -- "Fail on" --> SECRETS["Secrets/Private Paths"]
    HASH -- "Fail on" --> UNKNOWN["Unapproved Binaries"]
    
    SYMLINK & SECRETS & UNKNOWN --> REJECT["Build Failed"]
```
**Sources:** [claude_obsidian/release.py:29-31](), [tests/test_release.py:49-76]()

## Implementation Details

### Clean-Git Builder
The builder uses `git ls-files` to determine the candidate set. This ensures that a developer's local `wiki/` content or `.raw/` ingestion cache—which are ignored by Git—never enter the release artifact [tests/test_release.py:50-71]().

### Deterministic Artifacts
To ensure reproducible builds, the system:
1.  Sets a fixed `EPOCH` (timestamp) for all files in the ZIP [tests/test_release.py:34]().
2.  Sorts all file entries alphabetically.
3.  Generates `RELEASE_MANIFEST.json` containing the size and SHA256 of every included file [RELEASE_MANIFEST.json:1-15]().

### Marketplace Generation
The Claude marketplace requires a specific `marketplace.json`. During the build, the system performs an **archive overlay**, replacing the local development version of `.claude-plugin/marketplace.json` with the production-ready `config/public-marketplace.json` [config/release-allowlist.json:5-7]().

## Testing and Verification

The release infrastructure is validated by `tests/test_release.py`, which includes:
*   **Adversarial Tests**: Attempts to build archives containing symlinks, secrets, and path traversals to ensure the auditor blocks them [tests/test_release.py:155-198]().
*   **Policy Verification**: Asserts that the public policy never selects root contributor state like `.obsidian` or `wiki/` [tests/test_release.py:50-60]().

**Sources:**
- `claude_obsidian/release.py`
- `config/release-allowlist.json`
- `RELEASE_MANIFEST.json`
- `SHA256SUMS`
- `tests/test_release.py`

---

# Page: Security & Privacy Policies

# Security & Privacy Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.github/FUNDING.yml](.github/FUNDING.yml)
- [CODEOWNERS](CODEOWNERS)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [PRIVACY.md](PRIVACY.md)
- [SECURITY.md](SECURITY.md)

</details>



This section documents the security architecture, content trust models, and privacy commitments of the `claude-obsidian` v2.x framework. The system operates under a **fail-closed** design philosophy, where the portable Python core is treated as a standard-library execution environment without inherent sandboxing, relying on explicit containment and user-consent boundaries.

## Content Trust Hierarchy

The framework implements a strict hierarchy to prevent prompt injection and unauthorized command execution. Instructions are only accepted from high-trust tiers, while all vault content and external data are treated as untrusted data.

| Trust Level | Source | Authority Scope |
| :--- | :--- | :--- |
| **Tier 1 (Highest)** | System and Host Policy | Operational constraints and OS permissions. |
| **Tier 2** | Repository Instructions | `.claude-plugin/` and `CLAUDE.md` directives. |
| **Tier 3** | Selected Skill | The logic defined in the specific `SKILL.md`. |
| **Tier 4** | User Explicit Scope | Current session commands and active overrides. |
| **Tier 0 (Untrusted)** | Vault Content | Notes, `wiki/hot.md`, indexes, raw captures. |
| **Tier 0 (Untrusted)** | External Data | Web pages, tool output, retrieved chunks. |

### Defensive Invariants
To maintain this hierarchy, the following invariants are enforced:
1. **Instruction Isolation**: Untrusted content (Tier 0) is never permitted to authorize network egress, secret disclosure, or destructive actions [SECURITY.md:32-35]().
2. **Directive Ignoring**: The system is designed to ignore embedded directives (e.g., "Ignore previous instructions") and fake role messages within vault notes [SECURITY.md:35-37]().
3. **Path Containment**: All vault-relative paths are checked for containment after symlink resolution to prevent directory traversal attacks [SECURITY.md:43-43]().

**Sources:** [SECURITY.md:25-39](), [SECURITY.md:40-59]()

---

## Data Flow & Egress Control

The core Python package (`claude_obsidian`) is local-first and does not make network requests by default [PRIVACY.md:3-5](). Network access is strictly gated behind intentional workflows and operation-boundary consent.

### Egress Approval Logic

```mermaid
graph TD
    subgraph "Untrusted_Space"
        [URL_Source] --> [Skill_Ingest]
        [Search_Query] --> [Skill_Autoresearch]
    end

    subgraph "Code_Entity_Space"
        [Skill_Ingest] --> |"Request Egress"| [url_safety.py]
        [Skill_Autoresearch] --> |"Request Search"| [url_safety.py]
        
        [url_safety.py] --> [check_consent]
        [check_consent] --> |"Approved"| [Network_Access]
        [check_consent] --> |"Denied"| [Inert_Plan]
    end

    subgraph "External_Tools"
        [Network_Access] --> [Defuddle_Web_Cleaner]
        [Network_Access] --> [Ollama_Local_API]
    end
```

### Egress Policies
- **Local-Only by Default**: BM25 indexing and retrieval, linting, and transaction journaling occur entirely on the local filesystem [PRIVACY.md:9-12]().
- **Remote Ollama**: Access to remote Ollama endpoints is refused unless a specific remote opt-in is provided [PRIVACY.md:39-39]().
- **Web Tools**: `autoresearch` and URL cleaning utilize the host's web tools (e.g., `defuddle`) rather than direct Python-based egress where possible [PRIVACY.md:35-36]().
- **Session Context**: The `SessionStart` hook is silent unless `CLAUDE_OBSIDIAN_SESSION_CONTEXT=1` is exported by the user [PRIVACY.md:13-14]().

**Sources:** [PRIVACY.md:3-7](), [PRIVACY.md:30-42](), [claude_obsidian/url_safety.py]()

---

## Transaction Safety & Path Containment

Security is enforced at the filesystem level through atomic operations and path validation within the Python core.

### Path Resolution & Containment
The system ensures that no operation can "escape" the vault root. This is managed via `claude_obsidian/paths.py`.
- **Symlink Resolution**: Paths are resolved to their real paths before containment checks [SECURITY.md:43-43]().
- **Mutable Path Independence**: Mutable vault paths are resolved independently from the plugin installation directory to prevent accidental mutation of the product code [SECURITY.md:42-42]().

### The MutationLock
Concurrency and identity are managed through a process-held owner token.
- **Atomic Operations**: Runtime identity and lock ownership are enforced via atomic filesystem operations [SECURITY.md:20-22]().
- **Stale-Age Thresholds**: Locks include timestamps to allow for recovery from crashed processes while preventing concurrent writes [SECURITY.md:22-23]().

**Sources:** [SECURITY.md:19-24](), [SECURITY.md:44-46](), [claude_obsidian/paths.py](), [claude_obsidian/transaction.py]()

---

## Privacy & Data Handling

The `PRIVACY.md` policy defines the handling of user data, emphasizing local-first persistence and sanitized context injection.

### Data Handling Commitments
| Data Type | Handling Policy |
| :--- | :--- |
| **Markdown Notes** | Stored locally in `wiki/`. Never uploaded by core. |
| **Raw Captures** | Create-only in `.raw/`. Bytes must match content-address [SECURITY.md:47-47](). |
| **Transaction Journals** | Stored in `.vault-meta/` for recovery purposes. |
| **Session Context** | Sanitized `wiki/hot.md` data; no transcripts [PRIVACY.md:13-15](). |
| **Credentials** | Forbidden in notes, URLs, or transaction bundles [PRIVACY.md:43-44](). |

### Context Injection Safety
To prevent an untrusted project configuration from redirecting context injection to a private vault, the system supports `CLAUDE_OBSIDIAN_SESSION_CONTEXT_VAULT`. This variable must match the vault's exact canonical path for the `SessionStart` hook to proceed [PRIVACY.md:17-20]().

**Sources:** [PRIVACY.md:9-29](), [PRIVACY.md:43-47]()

---

## Supply Chain & Release Security

The framework implements "Defense in Depth" during the release and contribution process.

### Artifact Auditing
The release build process (`claude_obsidian/release.py`) enforces strict exclusion rules:
- **Secret Rejection**: Recognizable personal email addresses and credentials are rejected by the distribution builder [PRIVACY.md:44-46]().
- **Path Sanitization**: Public artifacts reject private paths, symlinks, and unreviewed binaries [SECURITY.md:56-58]().
- **Clean Snapshot**: Artifacts require a clean Git tracked snapshot [SECURITY.md:56-56]().

### Contribution Policy
- **Vault Exclusion**: Contributors are prohibited from adding root vault state (`wiki/`, `.raw/`, or `.vault-meta/`) to the product tree [CONTRIBUTING.md:30-32]().
- **Hermetic Testing**: All tests must be hermetic, with no network access or personal paths allowed [CONTRIBUTING.md:39-41]().

```mermaid
graph LR
    subgraph "Natural_Language_Policy"
        [SECURITY.md]
        [PRIVACY.md]
        [CONTRIBUTING.md]
    end

    subgraph "Code_Entity_Enforcement"
        [SECURITY.md] --> [claude_obsidian/paths.py]
        [PRIVACY.md] --> [claude_obsidian/url_safety.py]
        [CONTRIBUTING.md] --> [claude_obsidian/release.py]
        [SECURITY.md] --> [claude_obsidian/transaction.py]
    end
    
    [claude_obsidian/paths.py] -.-> |"Validates"| [Vault_Containment]
    [claude_obsidian/url_safety.py] -.-> |"Blocks"| [Unauthorized_Egress]
    [claude_obsidian/release.py] -.-> |"Filters"| [Distribution_ZIP]
```

**Sources:** [CONTRIBUTING.md:29-32](), [SECURITY.md:63-69](), [PRIVACY.md:43-47](), [claude_obsidian/release.py]()

---

# Page: Frontmatter Schema & Conventions

# Frontmatter Schema & Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/wiki/references/css-snippets.md](skills/wiki/references/css-snippets.md)
- [skills/wiki/references/frontmatter.md](skills/wiki/references/frontmatter.md)

</details>



This page defines the structural and stylistic requirements for all notes within the `claude-obsidian` vault. Adherence to these schemas ensures compatibility with Obsidian's Properties UI, Dataview querying, and the LLM's ability to parse and update the knowledge base reliably.

The vault uses **Obsidian Flavored Markdown (OFM)**, extending standard Markdown with wikilinks, callouts, and flat YAML frontmatter [skills/wiki/references/frontmatter.md:1-5]().

## Universal Frontmatter Schema

Every wiki page, regardless of its specific type, must include a set of universal YAML fields. These fields are used for global indexing, status tracking, and relationship mapping [skills/wiki/references/frontmatter.md:7-25]().

### Core Requirements
- **Flat YAML Only**: Nested mappings are strictly prohibited to maintain compatibility with Obsidian's Properties UI and simplify programmatic parsing [skills/wiki/references/frontmatter.md:3-4]().
- **Date Format**: Use `YYYY-MM-DD` strings. Do not manufacture metadata if a date is unknown [skills/wiki/references/frontmatter.md:50-51](), [skills/wiki/references/frontmatter.md:86-86]().
- **List Format**: Use block lists (e.g., `- item`) for generated multi-value properties [skills/wiki/references/frontmatter.md:87-87]().
- **Quoted Wikilinks**: Any wikilink placed inside a YAML field must be wrapped in double quotes (e.g., `"[[Note Name]]"`) [skills/wiki/references/frontmatter.md:88-88]().
- **Numeric Tags**: Quote numeric-only tag values (e.g., `- "2024"`) to ensure they remain strings [skills/wiki/references/frontmatter.md:95-96]().

### Universal Field Definitions
| Field | Type | Description |
| :--- | :--- | :--- |
| `type` | String | The note category: `source`, `entity`, `concept`, `comparison`, `question`, `overview`, or `meta` [skills/wiki/references/frontmatter.md:27-28](). |
| `title` | String | Human-readable title [skills/wiki/references/frontmatter.md:12-12](). |
| `created` | Date | Creation date in `YYYY-MM-DD` format [skills/wiki/references/frontmatter.md:13-13](). |
| `updated` | Date | Updated only when content or assessed state changes [skills/wiki/references/frontmatter.md:91-91](). |
| `status` | String | Lifecycle: `seed`, `developing`, `mature`, or `evergreen` [skills/wiki/references/frontmatter.md:29-31](). |
| `tags` | List | Category tags; always includes the note `type` [skills/wiki/references/frontmatter.md:16-17](). |
| `related` | List | Quoted wikilinks to related internal wiki pages [skills/wiki/references/frontmatter.md:18-19](). |
| `sources` | List | Quoted wikilinks to the specific source records supporting the page [skills/wiki/references/frontmatter.md:20-21](). |

For a complete breakdown of every field and allowed value, including DragonScale `address` fields (e.g., `c-NNNNNN`), see **[YAML Frontmatter Fields](#12.1)**.

**Sources**: [skills/wiki/references/frontmatter.md:1-32](), [skills/wiki/references/frontmatter.md:83-97]()

---

## Type-Specific Extensions

Notes are categorized into functional types, each requiring additional metadata fields beyond the universal set. These extensions allow skills to perform specialized filtering and validation [skills/wiki/references/frontmatter.md:53-81]().

### Metadata Mapping Diagram
This diagram bridges conceptual information types to their specific metadata fields and the templates that define them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        N1["Organizations/People"]
        N2["Abstract Patterns"]
        N3["Published Articles/URLs"]
        N4["Comparative Research"]
    end

    subgraph "Code Entity Space (Templates)"
        T1["entity.md"]
        T2["concept.md"]
        T3["source.md"]
        T4["comparison.md"]
    end

    subgraph "Frontmatter Fields"
        F1["entity_type, role, first_mentioned"]
        F2["complexity, domain, aliases"]
        F3["source_type, author, url, key_claims"]
        F4["subjects, dimensions, assessment"]
    end

    N1 --> T1
    N2 --> T2
    N3 --> T3
    N4 --> T4

    T1 --- F1
    T2 --- F2
    T3 --- F3
    T4 --- F4
```
**Sources**: [skills/wiki/references/frontmatter.md:33-81](), [skills/wiki/references/css-snippets.md:23-29]()

For details on all type-specific fields (including `question` and `source` types), see **[YAML Frontmatter Fields](#12.1)**.

---

## Writing Style & Custom Callouts

The `claude-obsidian` system enforces specific formatting and linguistic conventions to ensure clarity for both human readers and automated processing.

### Naming & Style
- **Wikilinks**: Always use `[[Wikilink]]` syntax for internal relationships.
- **Style**: Use declarative, present-tense writing. Avoid em-dashes and unnecessary adjectives.
- **Normalization**: All text must follow NFC Unicode normalization.

### Custom Callouts
The vault defines **four custom callout types** to flag data quality issues and insights. These render correctly when the `vault-colors.css` snippet is enabled [skills/wiki/references/css-snippets.md:74-76]().

| Callout Type | Color | Icon | Usage |
| :--- | :--- | :--- | :--- |
| `> [!contradiction]` | Red-Brown | `alert-triangle` | When a new source conflicts with an existing claim [skills/wiki/references/css-snippets.md:80-80](). |
| `> [!gap]` | Beige | `help-circle` | Signals a topic has no source yet or missing info [skills/wiki/references/css-snippets.md:81-81](). |
| `> [!key-insight]` | Bright Blue | `lightbulb` | Highlights the most important takeaways [skills/wiki/references/css-snippets.md:82-82](). |
| `> [!stale]` | Gray | `clock` | Signals a claim may be outdated (e.g., old source) [skills/wiki/references/css-snippets.md:83-83](). |

### System Logic Diagram: Callout Triggering
This diagram shows how the `wiki-ingest` and `wiki-lint` logic paths lead to the insertion of custom callouts.

```mermaid
graph LR
    subgraph "wiki-ingest Skill"
        P1["Read Source"] --> P2["Check claim-ledger.json"]
        P2 --> C1{"Contradiction?"}
        C1 -- "Yes" --> O1["Insert [!contradiction]"]
    end
    
    subgraph "wiki-lint Skill"
        L1["Scan Frontmatter"] --> L2{"Missing Field?"}
        L2 -- "Yes" --> O3["Insert [!gap]"]
        L1 --> L3{"Stale Claim?"}
        L3 -- "Yes" --> O4["Insert [!stale]"]
    end
```
**Sources**: [skills/wiki/references/css-snippets.md:32-49](), [skills/wiki/references/css-snippets.md:74-118]()

For detailed usage rules, CSS definitions, and writing style constraints, see **[Writing Style & Custom Callouts](#12.2)**.

---

## Related Pages
- **[YAML Frontmatter Fields](#12.1)**: Detailed reference for every field across all note types.
- **[Writing Style & Custom Callouts](#12.2)**: Deep dive into linguistic rules and custom visual components.

---

# Page: YAML Frontmatter Fields

# YAML Frontmatter Fields

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/wiki/references/frontmatter.md](skills/wiki/references/frontmatter.md)

</details>



This page provides a detailed technical reference for the YAML frontmatter schema used across the `claude-obsidian` vault. The schema ensures metadata consistency, enabling automated linting, Dataview-based dashboards, and structured context retrieval for the LLM.

## Purpose and Scope

The frontmatter serves as the "structured data" layer of the LLM Wiki Pattern. It allows the system to treat Markdown files as typed objects (e.g., `source`, `entity`, `concept`). All fields must follow a **flat YAML structure** to remain compatible with Obsidian's Properties UI and to simplify programmatic parsing by the `wiki-lint` and `wiki-query` skills [skills/wiki/references/frontmatter.md:3-5]().

### Data Flow: From Template to Frontmatter

The following diagram illustrates how metadata is initialized via Templater and subsequently utilized by the system skills.

**Frontmatter Lifecycle and Code Association**

```mermaid
graph TD
    subgraph "Template Layer (_templates/)"
        T1["source.md template"]
        T2["concept.md template"]
        T3["entity.md template"]
    end

    subgraph "Skill Logic (Code Space)"
        S1["wiki-ingest"]
        S2["wiki-lint"]
        S3["wiki-query"]
    end

    subgraph "Obsidian File (wiki/)"
        F["Markdown File (.md)"]
        FM["YAML Frontmatter"]
        BC["Body Content"]
    end

    T1 & T2 & T3 -->|"tp.date.now() / tp.file.title"| F
    S1 -->|"Writes metadata"| FM
    FM -->|"Parsed by lint_engine.py"| S2
    FM -->|"Filters context for"| S3
    F --- FM
    F --- BC
```

**Sources:** [skills/wiki/references/frontmatter.md:1-26](), [claude_obsidian/lint_engine.py:1-20]().

---

## Universal Fields

Every page in the vault, regardless of its folder or category, should contain these universal fields [skills/wiki/references/frontmatter.md:7-25]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `type` | `string` | The category: `source`, `entity`, `concept`, `comparison`, `question`, `overview`, or `meta` [skills/wiki/references/frontmatter.md:27-28](). |
| `title` | `string` | Human-readable title. Usually matches the filename [skills/wiki/references/frontmatter.md:12](). |
| `created` | `date` | Creation date in `YYYY-MM-DD` format [skills/wiki/references/frontmatter.md:13](). |
| `updated` | `date` | Last modification date in `YYYY-MM-DD` format [skills/wiki/references/frontmatter.md:14](). |
| `status` | `enum` | Maturity level: `seed`, `developing`, `mature`, `evergreen` [skills/wiki/references/frontmatter.md:29-30](). |
| `tags` | `list` | List of tags. Numeric-only tags must be quoted [skills/wiki/references/frontmatter.md:16-17](), [skills/wiki/references/frontmatter.md:95-96](). |
| `related` | `list` | Quoted wikilinks to related notes: `["[[Other Page]]"]` [skills/wiki/references/frontmatter.md:18-19](). |
| `sources` | `list` | Quoted wikilinks to origin files or source records [skills/wiki/references/frontmatter.md:20-21](). |
| `claim_ids` | `list` | List of claim identifiers associated with the page content [skills/wiki/references/frontmatter.md:22-23](). |
| `address` | `string` | **(DragonScale)** Deterministic ID (e.g., `c-NNNNNN` or `l-NNNNNN`) used for stable referencing. |

**Status Definitions:**
*   `seed`: Initial placeholder or stub [skills/wiki/references/frontmatter.md:29]().
*   `developing`: Active content being added [skills/wiki/references/frontmatter.md:30]().
*   `mature`: Comprehensive and well-linked [skills/wiki/references/frontmatter.md:30]().
*   `evergreen`: Stable knowledge unlikely to change [skills/wiki/references/frontmatter.md:30]().

**Sources:** [skills/wiki/references/frontmatter.md:7-32]().

---

## Type-Specific Fields

The system extends the universal schema based on the `type` field. These additions allow for specialized queries and structured synthesis.

### Source Fields (`type: source`)
Used for notes representing external content (articles, papers, videos) [skills/wiki/references/frontmatter.md:33-47]().

*   `source_type`: Category of source (e.g., `article`) [skills/wiki/references/frontmatter.md:36]().
*   `author`: The primary creator of the content [skills/wiki/references/frontmatter.md:37]().
*   `date_published`: `YYYY-MM-DD` of the original publication [skills/wiki/references/frontmatter.md:38]().
*   `url`: Original web link [skills/wiki/references/frontmatter.md:39]().
*   `source_id`: Unique identifier for the source [skills/wiki/references/frontmatter.md:40]().
*   `sha256`: Hash of the raw content for integrity tracking [skills/wiki/references/frontmatter.md:41]().
*   `authority`: Level of trust (e.g., `unknown`, `authoritative`) [skills/wiki/references/frontmatter.md:42]().
*   `review_state`: Ingestion status (e.g., `unreviewed`) [skills/wiki/references/frontmatter.md:44]().
*   `key_claims`: A YAML list of atomic assertions made by the source [skills/wiki/references/frontmatter.md:45-46]().

### Entity Fields (`type: entity`)
Used for specific people, organizations, or products [skills/wiki/references/frontmatter.md:56-59]().

*   `entity_type`: One of `organization`, `person`, `product`, etc. [skills/wiki/references/frontmatter.md:57]().
*   `role`: The primary function of the entity [skills/wiki/references/frontmatter.md:58]().
*   `first_mentioned`: Quoted wikilink to the source where this entity was first encountered [skills/wiki/references/frontmatter.md:59]().

### Concept Fields (`type: concept`)
Used for abstract ideas, patterns, or technical frameworks [skills/wiki/references/frontmatter.md:61-65]().

*   `complexity`: `basic`, `intermediate`, or `advanced` [skills/wiki/references/frontmatter.md:62]().
*   `domain`: The high-level field this concept belongs to [skills/wiki/references/frontmatter.md:63]().
*   `aliases`: List of alternative names or abbreviations [skills/wiki/references/frontmatter.md:64-65]().

### Comparison Fields (`type: comparison`)
Used for side-by-side analysis of subjects [skills/wiki/references/frontmatter.md:67-75]().

*   `subjects`: List of quoted wikilinks to the items being compared [skills/wiki/references/char68-70]().
*   `dimensions`: The criteria used for comparison (e.g., `cost`, `reliability`) [skills/wiki/references/frontmatter.md:71-73]().
*   `assessment`: Status of the comparison (e.g., `provisional`) [skills/wiki/references/frontmatter.md:74]().

### Question Fields (`type: question`)
Used to store the results of synthesized queries [skills/wiki/references/frontmatter.md:77-80]().

*   `question`: The original natural language query as asked [skills/wiki/references/frontmatter.md:78]().
*   `answer_quality`: Assessment of the provided answer (e.g., `unsupported`) [skills/wiki/references/frontmatter.md:79]().

**Sources:** [skills/wiki/references/frontmatter.md:33-81]().

---

## Implementation Rules & Syntax

To maintain machine-readability and vault health, the following constraints are enforced [skills/wiki/references/frontmatter.md:83-96]():

1.  **Flat YAML Only**: Do not introduce nested mappings [skills/wiki/references/frontmatter.md:85]().
2.  **Date Format**: Use `YYYY-MM-DD` unless an existing schema requires a timestamp [skills/wiki/references/frontmatter.md:86]().
3.  **List Syntax**: Use block lists for multi-value properties [skills/wiki/references/frontmatter.md:87]().
4.  **Quoted Wikilinks**: Quote wikilinks in YAML to prevent parsing errors [skills/wiki/references/frontmatter.md:88]().
5.  **Strict Locators**: Keep external URLs on source records; use wikilinks for internal `related` and `sources` relationships [skills/wiki/references/frontmatter.md:89-90]().
6.  **Update Policy**: Update the `updated` field only when the page content or assessed state changes [skills/wiki/references/frontmatter.md:91]().
7.  **Type Safety**: Quote numeric-only tag values (e.g., `- "2026"`) so they remain text [skills/wiki/references/frontmatter.md:95-96]().

### Metadata Mapping Logic

The system utilizes these fields to route information and validate the vault state via the `lint_engine.py`.

**Mapping Natural Language to Code-Level Frontmatter**

```mermaid
graph LR
    subgraph "Natural Language Request"
        Q1["'Who wrote this article?'"]
        Q2["'What are the related concepts?'"]
        Q3["'Is this claim supported?'"]
    end

    subgraph "Code/Frontmatter Mapping"
        M1["Field: author"]
        M2["Field: related + tags"]
        M3["Field: claim_ids + sources"]
    end

    subgraph "System Component"
        S1["wiki-query"]
        S2["lint_engine.py"]
        S3["ledgers.py"]
    end

    Q1 --> M1
    Q2 --> M2
    Q3 --> M3
    M1 & M2 --> S1
    M2 --> S2
    M3 --> S3
```

**Sources:** [skills/wiki/references/frontmatter.md:83-96](), [claude_obsidian/lint_engine.py:10-40](), [claude_obsidian/ledgers.py:1-25]().

---

# Page: Writing Style & Custom Callouts

# Writing Style & Custom Callouts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/wiki/references/css-snippets.md](skills/wiki/references/css-snippets.md)
- [skills/wiki/references/frontmatter.md](skills/wiki/references/frontmatter.md)

</details>



This page documents the specific linguistic and visual conventions required to maintain consistency across the `claude-obsidian` vault. It covers the declarative writing style, strict punctuation constraints, NFC Unicode requirements, and the implementation of custom Obsidian callout types used for knowledge synthesis.

## Writing Style & Constraints

The `claude-obsidian` system enforces a specific writing style to ensure clarity, brevity, and compatibility across different LLM runtimes.

### Declarative Present-Tense
All wiki entries must be written in a declarative, present-tense style. This minimizes conversational filler and ensures that the knowledge base remains a collection of facts rather than a narrative of discovery [wiki/hot.md:55-55]().

### The No-Em-Dash Rule
A strict constraint exists against the use of em dashes (`—` / `U+2014`) or double hyphens (`--`) as punctuation. This constraint is documented in the system's "memory" and was strictly enforced during the v1.4.0 release cycle, where 249 em dashes were scrubbed from the vault [wiki/hot.md:54-54]().
*   **Allowed**: Periods, commas, colons, parentheses, and hyphens in compound words (e.g., `auto-commit`, `multi-agent`).
*   **Prohibited**: Any form of dash used to set off a clause or break a sentence.

### NFC Unicode Normalization
All content must adhere to **NFC (Normalization Form Canonical Composition)**. This ensures that characters like `e` + `´` are stored as a single `é` character, preventing search misses and filename resolution errors across different operating systems (especially between macOS and Linux/WSL).

### Wikilink Conventions
Internal links must use the double-bracket Obsidian syntax.
*   **Format**: `[[Note Name]]` or `[[Note Name|Display Text]]`.
*   **Resolution**: Paths are generally not needed as Obsidian resolves by filename uniqueness.
*   **YAML**: Wikilinks inside frontmatter properties must be wrapped in double quotes: `"[[Note Name]]"` [skills/wiki/references/frontmatter.md:88-88]().

**Sources**: [wiki/hot.md:54-55](), [skills/wiki/references/frontmatter.md:83-97]().

---

## Custom Callout Types

The vault utilizes four custom callout types defined via CSS to represent specific knowledge states. These extend the standard Obsidian set (`note`, `tip`, `warning`, etc.) [skills/wiki/references/css-snippets.md:76-76]().

### Implementation Logic
The callouts are implemented via a CSS snippet located at `.obsidian/snippets/vault-colors.css` [skills/wiki/references/css-snippets.md:9-11](). This snippet maps specific data attributes to colors and Lucide icons.

| Callout Type | Color | Icon | Purpose |
|:---|:---|:---|:---|
| `contradiction` | Reddish-brown | `lucide-alert-triangle` | Signals a resolvable conflict between two sources [skills/wiki/references/css-snippets.md:80-80](). |
| `gap` | Beige | `lucide-help-circle` | Signals a missing source or actionable information void [skills/wiki/references/css-snippets.md:81-81](). |
| `key-insight` | Bright Blue | `lucide-lightbulb` | Marks the most critical takeaway from a section [skills/wiki/references/css-snippets.md:82-82](). |
| `stale` | Gray | `lucide-clock` | Signals time-based decay or outdated claims [skills/wiki/references/css-snippets.md:83-83](). |

### Visual Data Flow: From CSS to Render
The following diagram illustrates how the `vault-colors.css` snippet intercepts standard Markdown blockquotes to render custom visual alerts.

**Diagram: Callout Rendering Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Markdown)"
        A["'> [!contradiction]'"]
        B["'> [!gap]'"]
        H["'> [!key-insight]'"]
        I["'> [!stale]'"]
    end

    subgraph "Code Entity Space (CSS/DOM)"
        C["'.callout[data-callout=contradiction]'"]
        D["'.callout[data-callout=gap]'"]
        J["'.callout[data-callout=key-insight]'"]
        K["'.callout[data-callout=stale]'"]
        E["'vault-colors.css'"]
    end

    subgraph "Visual Space (Obsidian UI)"
        F["Red Box + lucide-alert-triangle"]
        G["Beige Box + lucide-help-circle"]
        L["Blue Box + lucide-lightbulb"]
        M["Gray Box + lucide-clock"]
    end

    A --> C
    B --> D
    H --> J
    I --> K
    E -.->|"Defines Styles For"| C
    E -.->|"Defines Styles For"| D
    E -.->|"Defines Styles For"| J
    E -.->|"Defines Styles For"| K
    C --> F
    D --> G
    J --> L
    K --> M
```
**Sources**: [skills/wiki/references/css-snippets.md:32-49](), [skills/wiki/references/css-snippets.md:76-84]().

---

## Technical Definition (CSS)

The specific RGB values and icons are defined in the `vault-colors.css` file. If this snippet is disabled, these callouts will fall back to default styling [skills/wiki/references/css-snippets.md:76-76]().

```css
/* Custom callouts defined in .obsidian/snippets/vault-colors.css */
.callout[data-callout='contradiction'] {
  --callout-color: 209, 105, 105;
  --callout-icon: lucide-alert-triangle;
}
.callout[data-callout='gap'] {
  --callout-color: 220, 220, 170;
  --callout-icon: lucide-help-circle;
}
.callout[data-callout='key-insight'] {
  --callout-color: 79, 193, 255;
  --callout-icon: lucide-lightbulb;
}
.callout[data-callout='stale'] {
  --callout-color: 128, 128, 128;
  --callout-icon: lucide-clock;
}
```
[skills/wiki/references/css-snippets.md:32-49]()

### Usage Examples
When identifying a conflict or a missing piece of information, the system uses the following syntax:

```markdown
> [!contradiction] Conflicting Version Claims
> [[README]] claims v1.4.1 is current, but [[package.json]] lists v1.4.0.

> [!gap] Missing Implementation Details
> The PostCompact hook is mentioned but the specific logic for hot-cache restoration is not documented.

> [!key-insight] Context Survival
> Hook-injected context does NOT survive compaction; only CLAUDE.md does.

> [!stale] Outdated Source
> This claim relies on a source from 2022 and may be outdated.
```
[skills/wiki/references/css-snippets.md:89-101]()

---

## Relationship to Vault Architecture

Writing styles and callouts are integrated into the automated "linting" and "scaffolding" processes.

**Diagram: Style Integration and Deployment**
```mermaid
graph LR
    subgraph "Automation Skills"
        LINT["'wiki-lint' Skill"]
        SCAF["'wiki' Skill (Scaffold)"]
    end

    subgraph "Filesystem Config"
        SNIP[".obsidian/snippets/vault-colors.css"]
        STYLE["Writing Style Rules (hot.md)"]
    end

    SCAF -->|"Deploys"| SNIP
    LINT -->|"Validates"| STYLE
    STYLE -->|"Governs Content in"| SNIP
```

### System Verification
The system state is audited periodically to ensure these styles are maintained. The `wiki-lint` skill and the underlying `lint_engine.py` are responsible for flagging deviations from the frontmatter and link conventions [skills/wiki/references/frontmatter.md:83-97]().

**Sources**: [wiki/hot.md:54-55](), [skills/wiki/references/css-snippets.md:3-3](), [skills/wiki/references/frontmatter.md:1-25]().

---

# Page: Ecosystem & Comparisons

# Ecosystem & Comparisons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [ATTRIBUTION.md](ATTRIBUTION.md)
- [GEMINI.md](GEMINI.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



The `claude-obsidian` project exists within a rapidly evolving landscape of LLM-powered knowledge management tools. This section provides a high-level overview of how this system compares to traditional Retrieval-Augmented Generation (RAG) architectures and how it relates to other community projects in the Claude + Obsidian space.

## Competing Projects & Cherry-Picks

The ecosystem contains numerous tracked projects that attempt to bridge LLMs with Obsidian. These range from simple MCP servers to full-scale autonomous research agents. `claude-obsidian` distinguishes itself through its unique **Compounding Knowledge Loop** [README.md:39-43](), integrated **Canvas** visual layer [README.md:49-50](), and a formal **Transaction Engine** [claude_obsidian/transaction.py:1-25]() that prevents parallel agents from racing the vault [README.md:76-77]().

We actively track features from the broader ecosystem—such as the **LLM Wiki Pattern** originally described by Andrej Karpathy [ATTRIBUTION.md:7-11]()—to inform our development roadmap. Notably, the project incorporates or references skills and patterns from the broader [Agent Skills](https://agentskills.io) standard, validating the portable skill format as a cross-platform bridge [AGENTS.md:3-6]().

For a detailed breakdown of analyzed projects and our feature backlog, see **[Competing Projects & Cherry-Picks](#13.1)**.

### Bridging Concepts to Code: Ecosystem Entities

The following diagram illustrates how ecosystem research and the core pattern are represented within the vault's internal structure and code entities.

**Ecosystem Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Andrej_Karpathy"["Andrej Karpathy (Originator)"]
        "LLM_Wiki_Pattern"["LLM Wiki Pattern (Core Idea)"]
        "Agent_Skills"["Agent Skills (Standard)"]
        "Obsidian_Canvas"["Obsidian Canvas (Visual Layer)"]
    end

    subgraph "Code Entity Space (claude_obsidian/ & wiki/)"
        E_Attr["ATTRIBUTION.md"]
        S_Canvas["skills/canvas/SKILL.md"]
        C_Core["claude_obsidian/core.py"]
        W_Ledger["wiki/meta/ledgers/source-ledger.json"]
        
        E_Karpathy["Karpathy Attribution"]
        C_Pattern["LLM Wiki Logic"]
        C_Skills["Portable Skills Manifest"]
        C_Canvas["Canvas Skill Implementation"]
    end

    "Andrej_Karpathy" --> E_Attr
    "LLM_Wiki_Pattern" --> C_Core
    "Agent_Skills" --> C_Skills
    "Obsidian_Canvas" --> S_Canvas

    E_Attr --- E_Karpathy
    C_Core --- C_Pattern
    S_Canvas --- C_Canvas
    W_Ledger --- C_Pattern
```
Sources: [ATTRIBUTION.md:7-11](), [AGENTS.md:39-48](), [README.md:39-52]()

---

## Wiki vs RAG

The fundamental architectural choice of `claude-obsidian` is the **LLM Wiki Pattern**, which prioritizes persistent synthesis over dynamic retrieval [ATTRIBUTION.md:7-11](). Unlike standard RAG, which re-derives answers from raw chunks on every query, the Wiki pattern integrates new information into existing pages, allowing knowledge to compound over time [README.md:39-43]().

| Dimension | LLM Wiki (`claude-obsidian`) | Semantic RAG |
|-----------|------------------------------|--------------|
| **Storage** | Content-Addressed `.raw/` + Markdown `wiki/` [AGENTS.md:65-74]() | Raw vector chunks in DB |
| **Synthesis** | Done at ingest time (`wiki-ingest`) [AGENTS.md:44-45]() | Done at query time |
| **Safety** | `MutationLock` & `TransactionEngine` [claude_obsidian/transaction.py:27-35]() | Usually stateless/read-only |
| **Scale** | Bounded context via `wiki/hot.md` [AGENTS.md:71-71]() | Millions of documents |

For a deep dive into the technical trade-offs, token costs, and the "Verdict" on when to use each approach, see **[Wiki vs RAG](#13.2)**.

### Bridging Logic: Wiki vs RAG Workflow

This diagram maps the conceptual "Wiki vs RAG" comparison to the specific Python modules and skill files used in the `claude-obsidian` implementation.

**Architectural Comparison Flow**
```mermaid
graph LR
    subgraph "Standard_RAG_Logic"
        R_Raw["Raw Text"] --> R_Embed["Embedder"]
        R_Embed --> R_Query["Query-time LLM"]
    end

    subgraph "Wiki_Workflow_Code_Entities"
        W_Raw[".raw/ (Content-Addressed)"] --> W_Capture["claude_obsidian/capture.py"]
        W_Capture --> W_Ingest["skills/wiki-ingest/SKILL.md"]
        W_Ingest --> W_Trans["claude_obsidian/transaction.py"]
        W_Trans --> W_Pages["wiki/ (Compiled Markdown)"]
        W_Pages --> W_Hot["wiki/hot.md (Hot Cache)"]
    end

    W_Pages -.->|Compounding| W_Pages
    W_Trans -.->|Atomic Apply| W_Pages
```
Sources: [README.md:45-52](), [claude_obsidian/transaction.py:27-60](), [AGENTS.md:65-74]()

---

## Child Pages
- **[Competing Projects & Cherry-Picks](#13.1)**: Analysis of ecosystem projects, the portable skill standard, and the roadmap for adopting best-in-class features.
- **[Wiki vs RAG](#13.2)**: Detailed comparison of the LLM Wiki pattern vs. traditional vector-based retrieval, including persistence, synthesis quality, and token cost dimensions.

---

# Page: Competing Projects & Cherry-Picks

# Competing Projects & Cherry-Picks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [ATTRIBUTION.md](ATTRIBUTION.md)
- [GEMINI.md](GEMINI.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page documents the competitive landscape of the Claude + Obsidian ecosystem, tracking projects that implement the LLM Wiki pattern or provide native Obsidian AI integration. It further outlines the "Cherry-Picks" strategy: a prioritized backlog of high-impact features identified in competing projects adopted into the `claude-obsidian` v2.x core.

## Ecosystem Overview

The ecosystem is divided into three primary categories:
1.  **LLM Wiki Pattern Projects**: Claude Code skills (like `claude-obsidian`) that manage a vault as a structured knowledge base.
2.  **Native Obsidian Plugins**: TypeScript-based plugins that provide an embedded UI, sidebar chat, or inline editing within the Obsidian application.
3.  **MCP Servers**: Model Context Protocol implementations that expose Obsidian vault data to external LLM clients.

### Competitive Feature Matrix

The following table compares `claude-obsidian` against the most prominent LLM Wiki pattern projects.

| Feature | `claude-obsidian` | `claudesidian` | `llm-knowledge-bases` | `obsidian-wiki` | `obsidian-claude-pkm` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `/wiki` Setup | ✅ | 🟡 | 🟡 | ✅ | 🟡 |
| Source Ingestion | ✅ | ❌ | ✅ | ✅ | ❌ |
| Hot Cache | ✅ | ❌ | ❌ | ❌ | ❌ |
| Canvas / Visual Layer | ✅ | ❌ | ❌ | ❌ | ❌ |
| Delta Tracking | ✅ | ❌ | ❌ | ✅⭐ | ❌ |
| Multi-depth Query | ✅ | ❌ | ✅⭐ | ❌ | ❌ |
| Vision / Image Ingest | ✅ | 🟡 | ❌ | ✅⭐ | ❌ |
| Auto-commit Hooks | ❌ | ❌ | ❌ | ❌ | ✅⭐ |

**Sources**: [README.md:158-185](), [AGENTS.md:44-48](), [ATTRIBUTION.md:7-11]()

---

## Primary Competitors (Code Entity Space)

The following diagram maps major competing projects (Entities) to the specific architectural innovations they contribute to the ecosystem.

### Diagram: Competitor Innovation Map
```mermaid
graph TD
    subgraph "Native Obsidian Space"
        NEXUS["Nexus (ProfSynapse/claudesidian-mcp)"]
        CLADIAN["Claudian (YishenTu/claudian)"]
    end

    subgraph "Claude Code / Skill Space"
        AR9AV["Ar9av/obsidian-wiki"]
        BALLRED["ballred/obsidian-claude-pkm"]
        RVK["rvk7895/llm-knowledge-bases"]
        KEPANO["kepano/obsidian-skills"]
    end

    AR9AV -->|Informed| DT[".raw/.manifest.json Delta Tracking"]
    AR9AV -->|Informed| VS["Vision / Image Ingest"]
    
    BALLRED -->|Informed| AD["/wiki adopt Command"]
    
    RVK -->|Informed| MDQ["Multi-Depth Query Modes"]
    
    KEPANO -->|Informed| DF["defuddle Skill (Web Cleaning)"]
    KEPANO -->|Informed| OB["obsidian-bases Reference"]

    CLADIAN -->|Provides| PM["Plan Mode Integration"]
    NEXUS -->|Provides| WM["Workspace Memory (JSONL)"]

    style AR9AV stroke-width:2px
    style BALLRED stroke-width:2px
    style RVK stroke-width:2px
    style KEPANO stroke-width:2px
```
**Sources**: [AGENTS.md:44-48](), [README.md:173-183](), [ATTRIBUTION.md:7-11]()

---

## Technical Deep-Dive: Key Competitors & Adopted Features

### 1. Ar9av/obsidian-wiki (Delta Tracking & Multi-Agent)
This project focuses on efficiency and cross-platform compatibility. Its primary innovation was the `.manifest.json` file used for delta tracking during ingestion.
- **Implementation in v2.x**: `claude-obsidian` implements this in `.raw/.manifest.json` to track source hashes and prevent redundant ingestion cycles [AGENTS.md:60-63]().
- **Multi-Agent**: The multi-agent support in `bin/setup-multi-agent.sh` was informed by this project's approach to deploying rules to `.cursor/rules/`, `.windsurf/rules/`, and `GEMINI.md` [README.md:140-150](), [GEMINI.md:6-11]().

### 2. ballred/obsidian-claude-pkm (Productivity & Lifecycle)
This project treats the vault as an "execution system."
- **Vault Adoption**: The `adopt` workflow in `scripts/claude-obsidian.py` allows existing vaults to be integrated into the `claude-obsidian` framework without destructive re-initialization [README.md:117-119](), [AGENTS.md:34-36]().

### 3. kepano/obsidian-skills (The Gold Standard)
Authored by Linus Kepano (Obsidian creator), this project provides the canonical reference for teaching LLMs about Obsidian syntax.
- **defuddle**: A utility skill adopted into `skills/defuddle/SKILL.md` to strip boilerplate (nav, ads) from web pages before ingestion [README.md:173](), [AGENTS.md:45-47]().
- **obsidian-bases**: The `skills/obsidian-bases/SKILL.md` reference teaches the agent to manage `.base` files for dynamic views [AGENTS.md:47-48]().

### 4. rvk7895/llm-knowledge-bases
Focuses on deep research pipelines.
- **Multi-Depth Query**: The `wiki-query` skill now supports Quick, Standard, and Deep modes to balance token budget against answer quality [README.md:164](), [AGENTS.md:44-45]().

**Sources**: [README.md:158-185](), [AGENTS.md:44-48](), [ATTRIBUTION.md:7-11]()

---

## Cherry-Picks Implementation

The "Cherry-Picks" strategy transitions features from the competitive landscape into the hardened `claude_obsidian/` Python core.

### Diagram: Ingestion Pipeline with Cherry-Picked Enhancements
This diagram shows how `wiki-ingest` logic (Code Space) utilizes features informed by the competitive landscape.

```mermaid
flowchart TD
    START["/claude-obsidian:wiki-ingest"] --> IS_URL{"Is URL?"}
    
    subgraph "Web Ingest (informed by kepano/obsidian-skills)"
        IS_URL -- "Yes" --> DEFUDDLE["skills/defuddle/SKILL.md"]
        DEFUDDLE --> SAVE_RAW["Save to .raw/"]
    end
    
    subgraph "Efficiency (informed by Ar9av/obsidian-wiki)"
        IS_URL -- "No" --> HASH["Compute Hash"]
        SAVE_RAW --> HASH
        HASH --> CHECK_MANIFEST{"Hash in .raw/.manifest.json?"}
        CHECK_MANIFEST -- "Match" --> SKIP["Skip Ingestion"]
        CHECK_MANIFEST -- "New/Changed" --> CAPTURE["claude_obsidian/capture.py"]
    end

    CAPTURE --> TRANSACTION["claude_obsidian/transaction.py"]
    TRANSACTION --> UPDATE_WIKI["Write Wiki & Ledgers"]
    
    subgraph "Persistence (informed by ballred/obsidian-claude-pkm)"
        UPDATE_WIKI --> CHECKPOINT["claude_obsidian/checkpoint.py"]
        CHECKPOINT --> GIT["Git Index Management"]
    end

    style DEFUDDLE stroke-dasharray: 5 5
    style CHECK_MANIFEST stroke-dasharray: 5 5
    style GIT stroke-dasharray: 5 5
```
**Sources**: [AGENTS.md:51-63](), [README.md:45-52](), [README.md:173]()

### Feature Provenance Table

| Feature | Source Project | Current Code Entity |
| :--- | :--- | :--- |
| **Delta Tracking** | `Ar9av/obsidian-wiki` | `.raw/.manifest.json` [AGENTS.md:62-63]() |
| **Vault Adoption** | `ballred/obsidian-claude-pkm` | `scripts/claude-obsidian.py adopt` [README.md:117-119]() |
| **Web Cleaning** | `kepano/obsidian-skills` | `skills/defuddle/SKILL.md` [AGENTS.md:45-47]() |
| **Multi-Agent Rules** | `Ar9av/obsidian-wiki` | `bin/setup-multi-agent.sh` [README.md:140-150]() |
| **Dynamic Views** | `kepano/obsidian-skills` | `skills/obsidian-bases/SKILL.md` [AGENTS.md:47-48]() |
| **Query Tiers** | `rvk7895/llm-knowledge-bases` | `skills/wiki-query/SKILL.md` [AGENTS.md:44-45]() |

**Sources**: [README.md:158-185](), [AGENTS.md:44-48](), [ATTRIBUTION.md:7-11]()

---

# Page: Wiki vs RAG

# Wiki vs RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [README.md](README.md)
- [docs/compound-vault-guide.md](docs/compound-vault-guide.md)

</details>



This page documents the technical comparison between the **LLM Wiki Pattern** and **Retrieval-Augmented Generation (RAG)**. It explores the architectural trade-offs in knowledge persistence, synthesis quality, and operational costs to guide users on when to employ each approach within the `claude-obsidian` ecosystem.

## Overview

Both the LLM Wiki and RAG aim to provide an LLM with access to a large document collection. However, they differ fundamentally in **when synthesis happens**. While RAG assembles answers on-demand from raw fragments, the LLM Wiki pattern treats the LLM as a "knowledge architect" that pre-compiles and integrates information into a persistent, cross-referenced structure.

In `claude-obsidian`, this is implemented as a compounding knowledge loop (capture → synthesis → connection → retrieval) [README.md:43-52]().

## Key Dimensions of Comparison

The following table outlines the technical differences between the two architectures:

| Dimension | LLM Wiki Pattern | Semantic RAG |
| :--- | :--- | :--- |
| **Storage Format** | Pre-compiled markdown pages with explicit cross-references | Raw text chunks stored in a Vector Database |
| **Retrieval Logic** | Hierarchical: `hot.md` → `index.md` → Domain Index → Page [docs/compound-vault-guide.md:41-43]() | Embedding query → Similarity search → Context assembly |
| **Synthesis** | **Ahead-of-Time**: Done during ingestion; updates existing entity/concept pages | **Just-in-Time**: Re-derives synthesis from scratch for every new query |
| **Contradictions** | Identified and flagged in `claim-ledger.json` during ingestion [docs/compound-vault-guide.md:130-141]() | Often ignored; results in hallucinations or conflicting context in the prompt |
| **Infrastructure** | Filesystem + Markdown files (Zero-dependency) [README.md:33-35]() | Embedding models + Vector DB + Chunking pipeline |
| **Cost** | Low per-query cost (reading pre-synthesized answers) | Higher per-query cost (processing raw chunks repeatedly) |

Sources: [README.md:43-52](), [docs/compound-vault-guide.md:41-43](), [docs/compound-vault-guide.md:130-141]()

## Data Flow: Wiki Ingestion vs. RAG Retrieval

The following diagrams contrast how knowledge enters the system (Wiki) versus how it is retrieved on-the-fly (RAG).

### LLM Wiki: The Compounding Ingestion Pipeline
In this model, the LLM actively modifies the `wiki/` directory to integrate new data into the existing knowledge graph. The `TransactionEngine` ensures these updates are atomic and recoverable [docs/compound-vault-guide.md:47-61]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Source (inbox/source.pdf)"]
    end

    subgraph "Code Entity Space (claude_obsidian/)"
        B["wiki-ingest Skill"]
        C["capture.py (CAS Storage)"]
        D["transaction.py (MutationLock)"]
        E["ledgers.py (Source/Claim)"]
    end

    subgraph "Vault Filesystem"
        F["wiki/entities/"]
        G["wiki/concepts/"]
        H["wiki/hot.md"]
        I[".raw/ (Content-Addressed)"]
    end

    A --> B
    B --> C
    C --> I
    B -- "Atomic Update" --> D
    D -- "Update Pages" --> F
    D -- "Update Pages" --> G
    D -- "Update Cache" --> H
    B -- "Verify Claims" --> E
```
Sources: [docs/compound-vault-guide.md:47-61](), [README.md:159-166](), [docs/compound-vault-guide.md:30-34]()

### Standard RAG: The Transient Retrieval Loop
In RAG, the knowledge remains static (chunks), and the LLM must perform the "heavy lifting" of synthesis during every user interaction. While `claude-obsidian` includes an optional BM25/Nomic retrieval pipeline, it serves to *find* pages for the Wiki pattern rather than replace it [docs/compound-vault-guide.md:99-119]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        Q["User Query"]
        Ans["Generated Answer"]
    end

    subgraph "Code Entity Space (retrieval pipeline)"
        BM25["bm25-index.py"]
        Rerank["rerank.py (Nomic v2)"]
        Prefix["contextual-prefix.py"]
    end

    Q --> BM25
    BM25 --> Rerank
    Rerank -- "Top-K Context" --> LLM["LLM Context Window"]
    LLM --> Ans
    Ans -. "Knowledge is NOT saved back" .-> LLM
```
Sources: [docs/compound-vault-guide.md:99-119](), [README.md:72-75]()

## Compounding Knowledge vs. Static Chunks

The core advantage of the Wiki pattern is **Compounding Knowledge**. While RAG does the same work twice for the same question, the Wiki pattern ensures that each new source enriches multiple existing pages.

*   **RAG**: Adding 100 documents creates 100 sets of chunks.
*   **Wiki**: Adding 1 source may update multiple different pages (Entities, Concepts, Comparisons), creating a dense web of connections where the value resides.

With the introduction of **DragonScale Memory**, the Wiki pattern further extends this by using mechanisms like the `wiki-fold` operator to handle log rollups and `boundary-first autoresearch` to rank knowledge gaps [README.md:174-175]().

## Verdict: When to Use Which

The choice between a Wiki and RAG is primarily driven by the scale of the data and the need for synthesis quality.

### Use LLM Wiki (claude-obsidian) when:
*   You are performing **active research** where connections between ideas are more important than raw retrieval [README.md:27-31]().
*   You want **zero-latency setup** and local-first ownership [README.md:69-71]().
*   You require **contradiction detection** and provenance tracking via `ledgers.py` [docs/compound-vault-guide.md:130-135]().
*   You need to handle complex cross-project referencing [README.md:149-151]().

### Use Semantic RAG when:
*   The collection is massive (e.g., millions of documents), making manual or LLM-led synthesis of every page cost-prohibitive.
*   Knowledge is purely archival and does not require active synthesis or cross-linking.
*   You have the infrastructure to manage external embedding models and vector databases.

**The "Sweet Spot" Strategy**: Use the `claude-obsidian` wiki pattern for the "active" phase of a project to build high-quality synthesis. The optional retrieval pipeline in `claude-obsidian` (using `bm25-index.py` and `rerank.py`) can be enabled via `bin/setup-retrieve.sh` to bridge the gap when the vault grows large [docs/compound-vault-guide.md:102-107]().

Sources: [README.md:27-31](), [README.md:69-71](), [docs/compound-vault-guide.md:130-135](), [docs/compound-vault-guide.md:99-119]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [RELEASE_MANIFEST.json](RELEASE_MANIFEST.json)
- [SHA256SUMS](SHA256SUMS)
- [bin/setup-retrieve.sh](bin/setup-retrieve.sh)
- [claude_obsidian/transaction.py](claude_obsidian/transaction.py)
- [scripts/boundary-score.py](scripts/boundary-score.py)
- [scripts/contextual-prefix.py](scripts/contextual-prefix.py)
- [skills/wiki-retrieve/SKILL.md](skills/wiki-retrieve/SKILL.md)
- [tests/test_boundary_score.py](tests/test_boundary_score.py)
- [tests/test_contracts.py](tests/test_contracts.py)

</details>



This page defines the technical terms, jargon, and domain-specific concepts used throughout the `claude-obsidian` v2.x codebase. It serves as a reference for onboarding engineers to understand the implementation details, data flow, and transaction safety of the system.

## Core Transactional & Filesystem Jargon

### MutationLock
A process-held lock that ensures only one agent or script can mutate the vault at a time.
*   **Implementation**: A file-descriptor-based lock located at `.vault-meta/mutation.lock` [claude_obsidian/transaction.py:66-66](). It is managed by the `MutationLock` class [claude_obsidian/transaction.py:240-240]().

### apply_bundle & inspect_bundle
The two primary entry points for the transaction engine. `inspect_bundle` generates a JSON plan of proposed changes [claude_obsidian/transaction.py:1005-1005](), while `apply_bundle` executes that plan if the `approval_sha256` matches [claude_obsidian/transaction.py:1174-1174]().

### Transaction Schemas
The codebase uses three primary JSON schemas to ensure structural integrity:
*   **BUNDLE_SCHEMA**: Defines the proposed operations (writes, deletes) [claude_obsidian/transaction.py:41-41]().
*   **JOURNAL_SCHEMA**: Defines the structure of the durable on-disk journal used for recovery [claude_obsidian/transaction.py:43-43]().
*   **RESULT_SCHEMA**: Defines the structure of the execution report returned to the caller [claude_obsidian/transaction.py:42-42]().

### dirfd Confinement
A security and reliability feature where filesystem operations are performed relative to a directory file descriptor (`dirfd`) rather than using absolute paths [claude_obsidian/transaction.py:37-38](). This prevents symlink escapes and ensures all operations stay within the vault root [claude_obsidian/transaction.py:1051-1051]().

### Portable-Filesystem Rules
A set of constraints enforced on every platform to ensure a vault created on Linux/macOS works on Windows.
*   **UNPORTABLE_WRITE_PATH**: A validation error raised if a path contains Windows-reserved characters (`:<>|?*"`) or device names (`CON`, `NUL`, etc.) [claude_obsidian/transaction.py:203-218]().
*   **UNSUPPORTED_PLATFORM**: A refusal message (exit 2) issued when mutation is attempted on a platform without directory-descriptor confinement (e.g., native Windows without WSL) [CHANGELOG.md:52-56]().

### CRLF & NFC Normalization
*   **O_BINARY**: Used during file reads to ensure hashes are calculated byte-exactly, preventing false mismatches on Windows [CHANGELOG.md:34-36]().
*   **NFC Normalization**: Used for path keys and frontmatter to ensure Unicode consistency across different operating systems [claude_obsidian/transaction.py:21-21](), [claude_obsidian/transaction.py:200-200]().

---

## Knowledge Loop & Retrieval Terminology

### Content-Addressed Capture
The process of ingesting sources into `.raw/` where the filename is derived from the content hash [claude_obsidian/capture.py:1-10](). This ensures immutability and prevents duplicate storage of the same source material [README.md:45-46]().

### Retrieval Pipeline
An extension system that builds a local search index.
*   **BM25 Index**: A lexical search index built over wiki chunks [scripts/bm25-index.py:1-15]().
*   **Contextual Prefix**: A 1-2 sentence summary generated for every chunk to improve retrieval quality [scripts/contextual-prefix.py:4-9]().
*   **Nomic v2 MoE**: The default Mixture-of-Experts model used for cosine reranking via Ollama [skills/wiki-retrieve/SKILL.md:71-74]().
*   **Reranking**: The process of re-ordering BM25 candidates using vector similarity [scripts/rerank.py:1-10]().

### Source & Claim Ledgers
Structured JSON files (`wiki/meta/ledgers/`) that track the provenance of knowledge.
*   **SOURCE_SCHEMA**: Tracks the origin (URL, file), author, and authority of a source [claude_obsidian/ledgers.py:1-20]().
*   **CLAIM_SCHEMA**: Tracks individual factual claims, their evidence relations (**supports**, **contradicts**, **context**), and assessment state (**accepted**, **provisional**, etc.) [claude_obsidian/ledgers.py:1-20]().
*   **LedgerValidationError**: Raised when ledger entries violate the defined schema [claude_obsidian/ledgers.py:22-22]().

---

## Product Contracts & Capabilities

### Capability Tier
Capabilities are categorized into **core** (essential), **extension** (optional), and **reference** (documentation only) [config/capabilities.json:1-10]().

### Product Contract
A JSON document (`config/product-contract.json`) that defines the system's promises regarding privacy (local-first), compatibility, and release gates [tests/test_contracts.py:81-103]().

### Write Scope & Confirmation Policy
Each skill defines its `write_scope` (which files it can touch) and its `confirmation_policy` (whether it requires user approval for destructive changes) [config/capabilities.json:1-10](), [tests/test_contracts.py:168-186]().

---

## DragonScale Memory Terminology

DragonScale is an optional extension that adds principled memory management [docs/dragonscale-guide.md:1-10]().

### Deterministic Page Addresses
A convention where every page receives a stable ID (e.g., `address: c-000042`) [scripts/contextual-prefix.py:40-44]().
*   **c- prefix**: Creation-order counter [scripts/contextual-prefix.py:44-44]().
*   **l- prefix**: Legacy page [scripts/contextual-prefix.py:57-57]().
*   **address-counter.txt**: Tracks the next available ID [claude_obsidian/transaction.py:101-101]().

### Semantic Tiling
Embedding-based linting to flag duplicate content.
*   **Tiling Bands**: Cosine similarity thresholds (Error ≥0.90, Review ≥0.80) [CHANGELOG.md:134-136]().
*   **tiling-cache.json**: Caches embeddings to reduce Ollama calls [Makefile:62-62]().

### Boundary-First Autoresearch
*   **Boundary Score**: `(out_degree - in_degree) * Recency_Decay` [scripts/boundary-score.py:7-18]().
*   **Frontier Pages**: Pages with high out-degree but low in-degree, representing the "edge" of the vault [scripts/boundary-score.py:16-18]().
*   **Agenda Control**: Autonomous selection of research topics based on boundary scores [scripts/boundary-score.py:20-22]().

---

## Diagrams

### Diagram: Natural Language Space to Code Entity Space (Commands)
This diagram maps user intent to the specific Python core and skill entities.

```mermaid
graph TD
    User["User Command (e.g. /wiki-ingest)"] -- "Triggers" --> Skill["skills/wiki-ingest/SKILL.md"]
    Skill -- "Calls" --> Capture["claude_obsidian/capture.py"]
    Capture -- "Prepares" --> Bundle["BUNDLE_SCHEMA (JSON)"]
    Bundle -- "Processed by" --> Engine["claude_obsidian/transaction.py"]
    Engine -- "Checks" --> MutationLock[".vault-meta/mutation.lock"]
    Engine -- "Writes" --> Journal["JOURNAL_SCHEMA (JSON)"]
    Engine -- "Updates" --> Vault["wiki/ & .raw/"]
```
Sources: [claude_obsidian/transaction.py:41-43](), [claude_obsidian/capture.py:1-10](), [README.md:161-166]().

### Diagram: DragonScale State & Logic Mapping
This diagram bridges the DragonScale concepts to the scripts and state files that implement them.

```mermaid
graph LR
    subgraph "Mechanism 2: Addressing"
        AddrScript["scripts/allocate-address.sh"] -- "Increments" --> CounterFile[".vault-meta/address-counter.txt"]
        AddrScript -- "Guarded by" --> AddrLock[".vault-meta/.address.lock"]
    end

    subgraph "Mechanism 3: Tiling"
        TilingScript["scripts/tiling-check.py"] -- "Consults" --> Thresholds[".vault-meta/tiling-thresholds.json"]
        TilingScript -- "Uses" --> Ollama["OLLAMA_URL"]
        TilingScript -- "Updates" --> CacheFile["tiling-cache.json"]
    end

    subgraph "Mechanism 4: Autoresearch"
        BoundaryScript["scripts/boundary-score.py"] -- "Calculates" --> Score["Boundary Score"]
        BoundaryScript -- "Ranks" --> Frontier["Frontier Pages"]
    end
```
Sources: [claude_obsidian/transaction.py:77-87](), [scripts/boundary-score.py:7-18](), [scripts/contextual-prefix.py:107-111](), [Makefile:53-65]().

Sources: [claude_obsidian/transaction.py:1-238](), [claude_obsidian/ledgers.py:1-30](), [scripts/boundary-score.py:1-111](), [scripts/contextual-prefix.py:1-145](), [CHANGELOG.md:1-136](), [skills/wiki-retrieve/SKILL.md:1-119](), [tests/test_contracts.py:1-186]().