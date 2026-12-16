<!-- source: DeepWiki mcp.deepwiki.com · repo lopopolo/harness-engineering · page 6 Repository Configuration and Tooling · fetched 2026-11-13 -->

# Repository Configuration and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.prettierignore](.prettierignore)
- [.prettierrc.json](.prettierrc.json)
- [COPYING.md](COPYING.md)
- [LICENSE](LICENSE)
- [assets/social-card.jpg](assets/social-card.jpg)

</details>



This page documents the development tooling, formatting standards, and legal framework governing the `harness-engineering` repository. The configuration is designed to ensure data preservation for source materials while enforcing strict formatting for authored prose and metadata.

## Tooling and Formatting

The repository uses [Prettier](https://prettier.io/) for document formatting and standard Git attributes to manage how files are treated by repository linguistic tools.

### Prettier Configuration

The repository enforces specific formatting rules for Markdown and YAML to ensure long-term readability and consistency.

| Feature | Specification | Target Files |
| :--- | :--- | :--- |
| **Prose Wrapping** | `always` (hard wraps at line length) | `*.md`, `*.mdx` |
| **YAML Wrapping** | `preserve` (maintains original line breaks) | `*.yaml`, `*.yml` |

The configuration is defined in `.prettierrc.json`:
[ .prettierrc.json:1-17 ]()

### Data Preservation Policy

A critical constraint of the repository is the byte-for-byte preservation of external source material. To prevent automated formatters from altering third-party data, the `.prettierignore` file implements a "deny-all, allow-specific" strategy with explicit exclusions for raw data directories.

**Preservation Logic:**
1. Ignore all files by default.
2. Allow directories to be traversed.
3. Allow formatting for specific extensions (`.json`, `.md`, `.mdx`, `.yaml`).
4. **Hard Override:** Explicitly ignore `sources/raw/` and specific JSON corpora to ensure they remain identical to their upstream origins.

[ .prettierignore:1-14 ]()

### Repository Linguistics

The `.gitattributes` file uses the `linguist-vendored` attribute to mark external snapshots. This prevents third-party material from inflating the repository's language statistics (e.g., ensuring the project is correctly identified by primary content rather than the size of its data snapshots).

[ .gitattributes:1-4 ]()

**Sources:**
- [ .prettierrc.json:1-17 ]()
- [ .prettierignore:1-14 ]()
- [ .gitattributes:1-4 ]()

---

## Python Environment

The repository includes Python scripts for manifest validation and data retrieval (located in `sources/scripts/`). The `.gitignore` configuration is minimal, focusing on preventing the leakage of Python bytecode and cache artifacts.

**Exclusion Rules:**
- `__pycache__/`: Standard Python execution cache.
- `*.py[cod]`: Compiled Python files (pyc, pyo, pyd).

[ .gitignore:1-3 ]()

**Sources:**
- [ .gitignore:1-3 ]()

---

## Legal and Licensing

The repository operates under a dual-model: original synthesis is licensed under **Creative Commons Attribution 4.0 International (CC BY 4.0)**, while source snapshots retain their original upstream licenses.

### License Implementation Flow

The following diagram illustrates how different entities in the codebase are governed by specific legal grants.

**Code Entity to License Mapping**
```mermaid
graph TD
    subgraph "CC-BY-4.0-Grant" ["CC BY 4.0 (LICENSE)"]
        A["docs/"]
        B["playbooks/"]
        C["evals/"]
        D["sources/raw/hyperbola/"]
        E["sources/twitter/lopopolo-public-x-2026.json"]
    end

    subgraph "Upstream-Licenses" ["Upstream Licenses"]
        F["sources/raw/acp/ (Apache 2.0)"]
        G["sources/raw/images/ (Apache 2.0)"]
        H["OpenAI Materials (Proprietary/Retained)"]
    end

    subgraph "Metadata-Registry" ["Metadata Registry"]
        I["sources/sources.json"]
    end

    A --> I
    D --> I
    F --> I
    I -- "Tracks Provenance" --> G
```
**Sources:**
- [ COPYING.md:1-54 ]()
- [ LICENSE:1-146 ]()
- [ sources/sources.json:1-95 ]() (Implicit reference to provenance tracking)

### Attribution Requirements

Original prose and editorial organization must be attributed to Ryan Lopopolo. The `COPYING.md` file provides a canonical BibTeX entry for academic or technical citations.

[ COPYING.md:21-36 ]()

### Provenance Tracking

The `sources/sources.json` file serves as the technical source of truth for the license status of every external entity. It records:
- Canonical URLs and Archive locations.
- Author/Speaker metadata.
- Specific license information for snapshots.

[ COPYING.md:90-96 ]()

**Sources:**
- [ COPYING.md:1-100 ]()
- [ LICENSE:1-146 ]()

---

## Configuration Summary

The following diagram maps the configuration files to the system behaviors they control.

**Tooling Configuration to System Behavior**
```mermaid
graph LR
    subgraph "Config-Files" ["Configuration Files"]
        GA[".gitattributes"]
        GI[".gitignore"]
        PR[".prettierrc.json"]
        PI[".prettierignore"]
    end

    subgraph "System-Behavior" ["System Behavior"]
        LV["Linguist Statistics (Vendoring)"]
        BC["Bytecode Exclusion"]
        PW["Prose Wrapping (Always)"]
        DP["Data Preservation (No-format)"]
    end

    GA -- "marks sources/raw" --> LV
    GI -- "blocks __pycache__" --> BC
    PR -- "enforces *.md" --> PW
    PI -- "protects sources/raw" --> DP
```
**Sources:**
- [ .gitattributes:1-4 ]()
- [ .gitignore:1-3 ]()
- [ .prettierrc.json:1-17 ]()
- [ .prettierignore:1-14 ]()

---

