<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/open-computer-use · page 8 Reference Documentation and Research · fetched 2026-11-18 -->

# Reference Documentation and Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [docs/histories/2026-04/20260417-1639-document-codex-local-runtime-logs.md](docs/histories/2026-04/20260417-1639-document-codex-local-runtime-logs.md)
- [docs/histories/2026-04/20260421-1659-archive-official-computer-use-bundles.md](docs/histories/2026-04/20260421-1659-archive-official-computer-use-bundles.md)
- [docs/histories/2026-04/20260422-1737-add-bgclick-free-research.md](docs/histories/2026-04/20260422-1737-add-bgclick-free-research.md)
- [docs/references/README.md](docs/references/README.md)
- [docs/references/codex-computer-use-reverse-engineering/assets/README.md](docs/references/codex-computer-use-reverse-engineering/assets/README.md)
- [docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/1.0.750.zip](docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/1.0.750.zip)
- [docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/1.0.755.zip](docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/1.0.755.zip)
- [docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/README.md](docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/README.md)
- [docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/SHA256SUMS](docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/SHA256SUMS)

</details>



This section provides an overview of the external reference materials, reverse-engineering artifacts, and historical logs that inform the development of Open Computer Use. These resources serve as the "ground truth" for the system's design, particularly the cursor motion model and background automation capabilities derived from the official Codex implementation.

## Research and Reference Overview

The `docs/references/` directory contains curated materials that the engineering team and AI Agents rely on for framework dependencies, API conventions, and reverse-engineering conclusions [docs/references/README.md:1-12](). This repository intentionally avoids bloating the codebase with raw vendor documentation, focusing instead on processed findings and reproducible methodologies.

### Reverse-Engineering Artifacts
A significant portion of the research focuses on the official `Codex Computer Use.app`. This includes:
*   **Binary Archives**: Official bundles (versions 1.0.750 and 1.0.755) are stored via Git LFS for version comparison and asset extraction [docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/README.md:1-10]().
*   **Visual Assets**: Extracted PNGs such as the `official-software-cursor-window-252.png` which is a direct dependency for the software cursor rendering [docs/references/README.md:16-17]().
*   **Methodology**: Documentation on using free toolchains (Ghidra, radare2) to investigate Mach-O binaries for private APIs like `CGEventSetWindowLocation` and `postToPid` [docs/histories/2026-04/20260422-1737-add-bgclick-free-research.md:9-12]().

### Execution Monitoring and History
The system maintains a rigorous history of changes and execution contexts. This allows developers to trace the "Design Intent" behind specific architectural decisions, such as the prioritization of LLM call dumps over local SQLite logs when debugging MCP issues [docs/histories/2026-04/20260417-1639-document-codex-local-runtime-logs.md:19-20]().

### Relationship: Research to Implementation
The following diagram illustrates how reverse-engineered artifacts and research methodologies bridge the gap between the official binary space and the Open Computer Use code entities.

**Figure 1: Research to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Official Binary Space (Reverse Engineering)"
        A["official-bundles/1.0.755.zip"] -- "Extracted" --> B["software-cursor-computeruse.png"]
        C["Ghidra / radare2 Analysis"] -- "Discovers" --> D["postToPid / CGEventSetWindowLocation"]
    end

    subgraph "Open Computer Use (Code Entity Space)"
        E["SoftwareCursorGlyphRenderer"] -- "Uses" --> B
        F["ComputerUseService"] -- "Implements" --> D
        G["docs/references/README.md"] -- "Catalogs" --> E
    end

    A -.-> G
    C -.-> F
```
**Sources:** [docs/references/README.md:14-18](), [docs/references/codex-computer-use-reverse-engineering/assets/README.md:1-15](), [docs/histories/2026-04/20260422-1737-add-bgclick-free-research.md:12-13]()

---

## 8.1 Reverse Engineering Reference
The reverse engineering documentation provides the technical foundation for mimicking the official "Computer Use" behavior. This includes the reconstruction of the cursor motion model and the extraction of high-fidelity assets.

*   **Official Bundles**: Archives of the `computer-use` plugin used for version diffing [docs/references/codex-computer-use-reverse-engineering/assets/official-bundles/computer-use/README.md:1-10]().
*   **Extracted Assets**: Direct exports of `HintArrow` and `SoftwareCursor` from `Package_SlimCore.bundle` and `Assets.car` [docs/references/codex-computer-use-reverse-engineering/assets/README.md:9-20]().
*   **Local Research**: Large analysis files (Ghidra projects, etc.) are excluded via `.gitignore` [/.gitignore:7-8](), but the methodologies for recreating them are documented in the `background-click-free-tooling.md` [docs/histories/2026-04/20260422-1737-add-bgclick-free-research.md:20-24]().

For details, see [Reverse Engineering Reference](#8.1).

**Sources:** [docs/references/codex-computer-use-reverse-engineering/assets/README.md:1-28](), [docs/histories/2026-04/20260422-1737-add-bgclick-free-research.md:1-16]()

---

## 8.2 Execution Plans and History
This section covers the "why" behind the code. The `docs/histories/` directory contains structured logs that capture the user query, the agent's design intent, and the specific files modified during a task.

*   **Task Logs**: Every major change is recorded with an `Agent ID`, `Base Model`, and `Runtime` context [docs/histories/2026-04/20260417-1639-document-codex-local-runtime-logs.md:1-7]().
*   **Observability Runbooks**: Documentation on how to query local `logs_2.sqlite` and monitor `stdio` MCP parameters [docs/histories/2026-04/20260417-1639-document-codex-local-runtime-logs.md:15-18]().
*   **Collaboration Rules**: The `REPO_COLLAB_GUIDE` (referenced in histories) ensures that all contributors follow the same pattern for documenting design motivations.

**Figure 2: History and Log Lifecycle**
```mermaid
graph LR
    subgraph "Execution Context"
        H["User Query"] --> I["Agent Design Intent"]
        I --> J["Files Modified"]
    end

    subgraph "Persistence"
        J --> K["docs/histories/YYYY-MM/"]
        L["logs_2.sqlite"] -- "Observation" --> K
    end

    subgraph "Code Entity Space"
        K -- "References" --> M["ComputerUseService"]
        K -- "References" --> N["MCP Server"]
    end
```
**Sources:** [docs/histories/2026-04/20260417-1639-document-codex-local-runtime-logs.md:1-27](), [docs/histories/2026-04/20260421-1659-archive-official-computer-use-bundles.md:1-29]()

For details, see [Execution Plans and History](#8.2).

---

