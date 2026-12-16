<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-Music3 · page 4 Repository Assets & Configuration · fetched 2026-12-14 -->

# Repository Assets & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [assets/minimax_ttm.wav](assets/minimax_ttm.wav)
- [figures/Music3.png](figures/Music3.png)
- [figures/logo.svg](figures/logo.svg)

</details>



This page provides a high-level overview of the non-code assets and configuration files within the MiniMax-Music3 repository. These include visual architecture diagrams, branding assets, reference audio samples, and essential Git configurations that ensure the integrity of binary data.

## Visual & Audio Assets

The repository contains visual documentation and audio samples that represent the system's output and internal logic. These assets are primarily located in the `figures/` and `assets/` directories.

*   **Architecture Diagrams**: High-resolution PNG files illustrating the Hybrid-LM design, including the Global/Local LLM interaction and the Flow-VAE decoder pipeline.
*   **Branding**: The official UNIMAX logo provided in SVG format, utilizing specific geometry and gradient paths.
*   **Audio Reference**: A sample `.wav` file (`minimax_ttm.wav`) that serves as a quality benchmark for the Text-to-Music (TTM) generation capabilities.

For details on file paths, logo geometry, and audio specifications, see [Visual & Audio Assets](#4.1).

### Asset System Mapping
The following diagram bridges the visual assets to their respective roles in the documentation and project identity.

```mermaid
graph TD
    subgraph "Visual & Audio Space"
        A["minimax_ttm.wav"]
        B["Music3.png"]
        C["logo.svg"]
    end

    subgraph "Code & Project Entities"
        D["Reference Audio Sample"]
        E["Architecture Figure"]
        F["UNIMAX Branding"]
    end

    A --- D
    B --- E
    C --- F
```
**Sources:**
- `assets/minimax_ttm.wav:1-5`()
- `figures/Music3.png:1-10`()
- `figures/logo.svg:1-9`()

## Git Configuration

The repository utilizes specific Git configuration files to manage how different file types are handled by version control, ensuring that binary audio files are not corrupted by line-ending conversions and that local system noise is excluded.

*   **Binary Integrity**: The `.gitattributes` file is configured to treat `.wav` files as strictly binary. This disables filters, diffing, and text-based merging, which is critical for maintaining the `RIFF/WAVE` header structure required for playback.
*   **Environment Cleanliness**: The `.gitignore` file manages repository hygiene by excluding platform-specific metadata like `.DS_Store`.

For details on the specific Git flags used, see [Git Configuration](#4.2).

### Configuration Entity Mapping
This diagram associates Git configuration files with the specific behaviors they enforce within the repository environment.

```mermaid
graph LR
    subgraph "Configuration Files"
        G[".gitattributes"]
        H[".gitignore"]
    end

    subgraph "Enforced Behaviors"
        I["-filter -diff -merge -text"]
        J[".DS_Store Exclusion"]
    end

    G --> I
    H --> J
```
**Sources:**
- `.gitattributes:1-1`()
- `.gitignore:1-1`()

## Asset Summary Table

| Asset Category | File Path | Purpose |
| :--- | :--- | :--- |
| **Audio** | `assets/minimax_ttm.wav` | Reference output for TTM generation [assets/minimax_ttm.wav:1-2]() |
| **Diagrams** | `figures/Music3.png` | Architecture visualization [figures/Music3.png:1-3]() |
| **Branding** | `figures/logo.svg` | UNIMAX vector logo [figures/logo.svg:1-2]() |
| **Git Config** | `.gitattributes` | Binary handling for audio [ .gitattributes:1-1]() |
| **Git Config** | `.gitignore` | Exclusion of OS-specific files [ .gitignore:1-1]() |

---
*Next Page: [Visual & Audio Assets](#4.1)*

---

