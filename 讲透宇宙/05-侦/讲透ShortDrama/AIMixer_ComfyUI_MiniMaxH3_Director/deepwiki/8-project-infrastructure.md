<!-- source: DeepWiki mcp.deepwiki.com · repo AIMixer/ComfyUI_MiniMaxH3_Director · page 8 Project Infrastructure · fetched 2026-11-12 -->

# Project Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .comfyignore
- .github/workflows/publish.yml

</details>



This page provides a high-level overview of the repository tooling, packaging configuration, continuous integration workflows, testing setups, and documentation assets for `ComfyUI_MiniMaxH3_Director`. 

As a PARENT page, this section introduces the core infrastructure components and links to dedicated child pages for deep technical details.

---

## Overview of Repository Tooling

The infrastructure layer coordinates how the extension is packaged for distribution, published to the official Comfy registry, excluded from runtime caches via ignore rules, tested, and documented. 

```mermaid
graph TD
    "PublishWorkflow"["github/workflows/publish.yml"] -->|triggers| "PublishAction"["Comfy-Org/publish-node-action"]
    "IgnoreRules"[" .comfyignore "] -->|filters| "DistributionArchive"["pyproject.toml"]
    "TestSubsystem"["tests/test_audio_io.py"] -->|validates| "AudioIO"["lib/audio_io.py"]
    "Documentation"["docs/r2v-source-audio.md"] -->|informs| "UserGuides"["Wiki/UI"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 8.1: Infrastructure and Tooling Component Mapping.*

Sources:
- [.github/workflows/publish.yml:1-37]()
- [.comfyignore:1-11]()

---

## 8.1 Packaging and CI

Distribution and publishing are managed through standard metadata configurations and automated GitHub Actions workflows. The repository defines packaging rules in `pyproject.toml`, ensures clean archives using `.comfyignore` and `.gitignore`, and automates registry deployments when changes land on the `main` branch.

- **Publish Workflow**: The CI pipeline defined in [.github/workflows/publish.yml:1-37]() checks for a configured `REGISTRY_ACCESS_TOKEN` secret and runs the `Comfy-Org/publish-node-action@main` action to publish the custom node package.
- **Exclusion Filters**: Files and directories such as development scratchpads (`.cursor/`), local segment caches (`.minimax_seg_cache/`), and temporary probe folders are filtered out of distribution archives via [.comfyignore:1-11]().

For deep technical details, configuration parameters, and publishing instructions, see [Packaging and CI](#8.1).

Sources:
- [.github/workflows/publish.yml:1-37]()
- [.comfyignore:1-11]()

---

## 8.2 Tests and Docs

Automated tests and user documentation validate the reliability of underlying helper libraries and provide operational references for advanced task types (such as reference-to-video audio handling).

- **Test Suite**: Automated tests like `tests/test_audio_io.py` verify media processing routines, ensuring robust handling of audio tracks across different sampling rates and formats.
- **Documentation Assets**: The `docs/` directory contains supplementary markdown guides, such as `r2v-source-audio.md`, alongside reference screenshots illustrating workflow layouts and timeline configurations.

For a complete breakdown of test cases, execution commands, and documentation guides, see [Tests and Docs](#8.2).

Sources:
- [.github/workflows/publish.yml:1-37]()
- [.comfyignore:1-11]()

---

