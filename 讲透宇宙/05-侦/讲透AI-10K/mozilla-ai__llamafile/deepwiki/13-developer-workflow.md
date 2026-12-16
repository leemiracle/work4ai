<!-- source: DeepWiki mcp.deepwiki.com · repo mozilla-ai/llamafile · page 13 Developer Workflow · fetched 2026-11-19 -->

# Developer Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/labeler.yml](.github/labeler.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/editorconfig.yml](.github/workflows/editorconfig.yml)
- [.github/workflows/labeler.yml](.github/workflows/labeler.yml)
- [.github/workflows/pages-redirect.yml](.github/workflows/pages-redirect.yml)
- [.github/workflows/update-llama-cpp.yml](.github/workflows/update-llama-cpp.yml)
- [.llamafile_plugin/.claude-plugin/marketplace.json](.llamafile_plugin/.claude-plugin/marketplace.json)
- [.llamafile_plugin/.claude-plugin/plugin.json](.llamafile_plugin/.claude-plugin/plugin.json)
- [docs/commands/verify-clean.md](docs/commands/verify-clean.md)
- [docs/skills/llamafile/development.md](docs/skills/llamafile/development.md)
- [docs/skills/llamafile/update_llamacpp.md](docs/skills/llamafile/update_llamacpp.md)
- [llama.cpp.patches/apply-patches.sh](llama.cpp.patches/apply-patches.sh)

</details>



The llamafile project employs a specialized developer workflow designed to maintain high-performance AI inference engines while ensuring cross-platform compatibility via Cosmopolitan Libc. This workflow centers on a patch-based management system for submodules, a robust CI/CD pipeline, and AI-assisted development tools.

## Submodule and Patch Management

Llamafile does not modify upstream projects like `llama.cpp`, `whisper.cpp`, or `stable-diffusion.cpp` directly in the main tree. Instead, it maintains a **patch-based workflow** where modifications are stored as `.patch` files and applied during the build process.

### The Patch Cycle
1.  **In-place Editing**: Developers make changes directly within the submodule directories, such as `llama.cpp/` [docs/skills/llamafile/development.md:62-70]().
2.  **Verification**: Changes are proven through builds and testing before generating patches [docs/skills/llamafile/update_llamacpp.md:32-33]().
3.  **Generation**: The `tools/generate_patches.sh` script (wrapped by the `llamafile:generate-patches` skill) captures edits into the respective `.patches/` directory [docs/skills/llamafile/development.md:75-82]().
4.  **Round-trip Validation**: The `make reset-repo` and `make setup` targets ensure the repository can be restored and patches applied successfully from a clean slate [docs/commands/verify-clean.md:7-12]().

For a deep dive into this process, see [Patch Management and Submodule Updates](#13.2).

### Component Integration Diagram
This diagram illustrates how the llamafile build system bridges the gap between upstream submodule code and the final "Actually Portable Executable" (APE) via the patch system.

```mermaid
graph TD
    subgraph "Natural Language Space"
        "Feature_Request"["Feature Request"] --> "Edit_Submodule"["Edit Submodule"]
        "Upstream_Update"["Upstream Update"] --> "Reconcile_Patches"["Reconcile Patches"]
    end

    subgraph "Code Entity Space"
        "Edit_Submodule" --> SubCode["llama.cpp/src/"]
        SubCode --> GenPatches["tools/generate_patches.sh"]
        GenPatches --> PatchFiles["llama.cpp.patches/patches/*.patch"]
        
        "make_setup"["make setup"] --> ApplyPatches["llama.cpp.patches/apply-patches.sh"]
        ApplyPatches --> SubCode
        
        SubCode --> CosmoCC["cosmocc (Cosmopolitan Toolchain)"]
        CosmoCC --> APE["o/$(MODE)/llamafile/llamafile (APE Binary)"]
    end
```
Sources: [docs/skills/llamafile/development.md:40-59](), [docs/skills/llamafile/development.md:75-82](), [docs/commands/verify-clean.md:33-38](), [llama.cpp.patches/apply-patches.sh:1-22]()

## CI/CD Pipeline

Llamafile utilizes GitHub Actions to automate testing, submodule synchronization, and documentation deployment.

*   **Continuous Integration**: The `ubuntu-focal-make` job builds the project using the `cosmocc` toolchain and executes smoke tests on a TinyLLaMA model [.github/workflows/ci.yml:10-68]().
*   **Submodule Automation**: A scheduled workflow checks for updates in the upstream `llama.cpp` master branch and automatically creates Pull Requests for version bumps [.github/workflows/update-llama-cpp.yml:1-88]().
*   **Quality Gates**: The pipeline enforces `EditorConfig` compliance and uses a `labeler` to categorize PRs based on modified files [.github/workflows/editorconfig.yml:22-27](), [.github/workflows/labeler.yml:1-17]().
*   **Documentation**: Updates to the `docs/` directory trigger a redirect generation and deployment to GitHub Pages [.github/workflows/pages-redirect.yml:1-79]().

For technical details on these workflows, see [CI/CD Pipeline](#13.1).

## AI-Assisted Development

The project includes a **Claude Plugin** to assist developers with complex workflows like patching and environment setup.

*   **Plugin Configuration**: Defined in `.llamafile_plugin/.claude-plugin/plugin.json` [.llamafile_plugin/.claude-plugin/plugin.json:1-5]().
*   **Development Guidance**: The `update_llamacpp.md` and `development.md` files provide a structured knowledge base for AI models to understand `make setup`, `make reset-repo`, and patch triage procedures [docs/skills/llamafile/update_llamacpp.md:1-20](), [docs/skills/llamafile/development.md:1-22]().

### Developer Skill Mapping
This diagram shows how natural language development intents are mapped to specific scripts and make targets through the AI skill system.

```mermaid
graph LR
    subgraph "Natural Language Intent"
        "Intent_Setup"["'Set up llamafile'"]
        "Intent_Patch"["'Fix patch conflict'"]
        "Intent_Update"["'Bump llama.cpp'"]
    end

    subgraph "Code Entity (Skill Mapping)"
        "Intent_Setup" --> MakeSetup["make setup"]
        "Intent_Patch" --> CheckPatches["tools/check_patches.sh"]
        "Intent_Update" --> UpdateWorkflow[".github/workflows/update-llama-cpp.yml"]
        
        MakeSetup --> SubUpdate["git submodule update"]
        CheckPatches --> PatchDir["llama.cpp.patches/patches/"]
        UpdateWorkflow --> PR["GitHub Pull Request"]
    end
```
Sources: [docs/skills/llamafile/update_llamacpp.md:12-20](), [docs/skills/llamafile/development.md:185-192](), [.github/workflows/update-llama-cpp.yml:51-88]()

## Core Workflow Summary

| Task | Command / Tool | Purpose |
| :--- | :--- | :--- |
| **Initial Setup** | `make setup` | Init submodules and apply patches [docs/skills/llamafile/development.md:55-59]() |
| **Full Build** | `make -j$(nproc)` | Compile all targets using `cosmocc` [.github/workflows/ci.yml:47-50]() |
| **Patch Triage** | `tools/check_patches.sh` | Identify which patches need reconciliation during a bump [docs/skills/llamafile/update_llamacpp.md:16]() |
| **Update Patches** | `llamafile:generate-patches` | Refresh patch files from submodule edits [docs/skills/llamafile/development.md:75-82]() |
| **Reset Environment** | `make reset-repo` | Destructive reset to clean state [docs/commands/verify-clean.md:33]() |
| **Clean Verification** | `llamafile:verify-clean` | Round-trip test: reset, setup, build, check [docs/commands/verify-clean.md:1-12]() |

---
**Child Pages:**
*   [CI/CD Pipeline](#13.1) — GitHub Actions, build automation, and submodule sync.
*   [Patch Management and Submodule Updates](#13.2) — Detailed procedures for the patch-based workflow and `llama.cpp` bumps.

---

