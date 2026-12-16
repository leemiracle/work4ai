<!-- source: DeepWiki mcp.deepwiki.com · repo ShadowSwaps/REA-Reconstruction-Companion · page 3 Installer Architecture · fetched 2026-11-16 -->

# Installer Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [install.mjs](install.mjs)

</details>



The installer architecture is encapsulated in `install.mjs`, a self-contained Node.js script designed to deploy the REA-Reconstruction-Companion agent skill without external dependencies, network calls, or model SDKs [install.mjs:1-6](). It provides a strict plan/apply separation to guarantee transactional safety, performs path traversal checks, resolves target AI clients (`codex`, `claude-code`, or `generic`), and optionally patches existing REA skill installations [install.mjs:82-136]().

For detailed exploration of specific pipeline stages, integration mechanics, and test suites, refer to the child pages:
- [Plan and Apply Pipeline](#3.1)
- [REA Integration & Adapters](#3.2)
- [Installer Test Suite](#3.3)

```mermaid
graph TD
    A["CLIArguments"] --> B["locations()"]
    B --> C["packageFiles()"]
    C --> D["planInstall()"]
    D --> E["applyInstall()"]
    E --> F["patchRea()"]

    sub-topic-sources
    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: High-level installer execution flow mapping CLI inputs to core code functions.*

Sources: `install.mjs:1-136`

## 3.1 Plan and Apply Pipeline

The installer separates execution into two distinct phases: planning and application. The planning phase (`planInstall`) validates the package manifest, computes and verifies SHA-256 file checksums, rejects symbolic links and traversal vectors, and builds an in-memory modification graph. The application phase (`applyInstall`) executes the file writes, manages atomic backups, writes execution receipts, acquires installation locks, and handles rollbacks upon write failures.

For comprehensive details on validation routines, checksum enforcement, symlink rejection, locking mechanisms, and rollback strategies, see [Plan and Apply Pipeline](#3.1).

Sources: `install.mjs:58-80`, `install.mjs:1-38`

## 3.2 REA Integration & Adapters

When enabled via `--integration on`, the installer locates the target `reverse-engineer-anything` skill and injects a managed instruction block using `patchRea()` [install.mjs:122-136](). The block is bounded by `<!-- rea-reconstruction-companion:begin -->` and `<!-- rea-reconstruction-companion:end -->` markers [install.mjs:10-11](). This enables legacy migration paths and integrates client-specific configuration settings defined in `adapters/codex/openai.yaml` and prompt references under `integration/rea-companion.md` [install.mjs:75-77]().

For deeper coverage of block injection rules, legacy migration patterns, client adapters, and prompt templates, see [REA Integration & Adapters](#3.2).

```mermaid
graph LR
    A["UserPrompt"] --> B["patchRea()"]
    B --> C["CheckMarkers"]
    C -->|Valid| D["InjectOrUpdateBlock"]
    C -->|Legacy| E["MigrateLegacyBlock"]
    D --> F["WriteSkillFile"]
    E --> F
```
*Figure 2: REA integration patching flow via `patchRea()`.*

Sources: `install.mjs:9-11`, `install.mjs:75-77`, `install.mjs:122-136`

## 3.3 Installer Test Suite

The installation subsystem is rigorously verified through `tests/install.test.mjs`. This test suite exercises fresh installations, dry-run previews, `--check` validations, replace workflows (`--replace`), simulated write failures, rollback integrity, and concurrency detection under multiple client contexts.

For a complete breakdown of test cases, mock environments, and assertion strategies, see [Installer Test Suite](#3.3).

Sources: `install.mjs:1-310`

---

