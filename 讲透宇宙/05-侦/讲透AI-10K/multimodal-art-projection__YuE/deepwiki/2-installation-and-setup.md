<!-- source: DeepWiki mcp.deepwiki.com · repo multimodal-art-projection/YuE · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [assets/wechat-yue2-group.png](assets/wechat-yue2-group.png)
- [docs/sheetsage2_technical_report.pdf](docs/sheetsage2_technical_report.pdf)
- [docs/technical_report.pdf](docs/technical_report.pdf)
- [pyproject.toml](pyproject.toml)

</details>



This page covers the installation and environment setup for `yue2-infer`, obtaining model weights, and verifying your installation. YuE2 is packaged via `pyproject.toml` and requires Python 3.10+ along with a CUDA-enabled GPU [pyproject.toml:1-41](). For detailed system requirements, PyTorch version pins, optional extras (`fast` and `test`), and packaging specifications, see [System Requirements and Packaging](#2.1). For details on obtaining and resolving model weights (YuE2-3B, YuE2-Vae, SheetSage2, MERT-v2) and revision pinning, see [Available Models and Weight Resolution](#2.2).

Sources: [pyproject.toml:1-41](), [skills/yue2-music/references/models-and-setup.md:1-152]()

## Installation Overview

The YuE2 inference system can be installed using standard Python packaging tools from the repository or via editable local installs [skills/yue2-music/references/models-and-setup.md:46-63](). The package defines its core dependencies, optional acceleration extras (`fast`), and console scripts (`yue2 = "yue2.cli:main"`) in `pyproject.toml` [pyproject.toml:1-41]().

Diagrammatic mapping from natural language installation concepts to code entities:

```mermaid
flowchart TD
    subgraph "Natural_Language_Space"
        A["Environment Setup"] --> B["Package Installation"]
        B --> C["CLI Script Registration"]
        C --> D["Weight Download & Storage"]
    end

    subgraph "Code_Entity_Space"
        E["pyproject.toml"]
        F["yue2.cli:main"]
        G["storage.py"]
    end

    A -.-> E
    B -.-> E
    C -.-> F
    D -.-> G
```
Sources: [pyproject.toml:1-41](), [skills/yue2-music/references/models-and-setup.md:46-63]()

## Environment Verification and Weight Resolution Mapping

To ensure correct execution of the inference pipeline, the environment must satisfy version constraints for PyTorch, Transformers, and Hub utilities, while weights are resolved through centralized storage utilities.

```mermaid
flowchart TD
    subgraph "Verification_Components"
        H["Doctor Command"] --> I["Check CUDA Availability"]
        H --> J["Verify Model Checkpoints"]
    end

    subgraph "Code_Entity_Space"
        K["yue2.cli:main"]
        L["storage.py"]
    end

    H -.-> K
    J -.-> L
```
Sources: [pyproject.toml:1-41](), [skills/yue2-music/references/models-and-setup.md:1-44]()

## Child Pages Summary

- **[System Requirements and Packaging](#2.1)**: Details Python version constraints, PyTorch version pins (`torch==2.10.0`), optional dependency groups (`fast` and `test`), GPU VRAM budgets, and packaging metadata (`pyproject.toml`) [pyproject.toml:1-41]().
- **[Available Models and Weight Resolution](#2.2)**: Covers model distribution IDs (`m-a-p/YuE2-3B`, `m-a-p/YuE2-Vae`, `m-a-p/SheetSage2`, `m-a-p/MERT-v2-FullSong`), offline modes, revision pinning, and local directory resolution in `storage.py` and `cli.py` [skills/yue2-music/references/models-and-setup.md:1-44]().

Sources: [pyproject.toml:1-41](), [skills/yue2-music/references/models-and-setup.md:1-44]()

---

