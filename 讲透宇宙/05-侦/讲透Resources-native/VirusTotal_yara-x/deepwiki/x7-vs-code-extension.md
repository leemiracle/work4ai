<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara-x · extra page VS Code Extension · fetched 2026-11-16 -->

# VS Code Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/code_health.yaml](.github/workflows/code_health.yaml)
- [.github/workflows/coverage.yaml](.github/workflows/coverage.yaml)
- [.github/workflows/golang.yaml](.github/workflows/golang.yaml)
- [.github/workflows/pr_title.yaml](.github/workflows/pr_title.yaml)
- [.github/workflows/publish_vscode_extension.yaml](.github/workflows/publish_vscode_extension.yaml)
- [.github/workflows/python.yaml](.github/workflows/python.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.github/workflows/site.yaml](.github/workflows/site.yaml)
- [.github/workflows/tests.yaml](.github/workflows/tests.yaml)
- [.github/workflows/wasm.yaml](.github/workflows/wasm.yaml)
- [.gitignore](.gitignore)
- [ls/README.md](ls/README.md)
- [ls/editors/code/.gitignore](ls/editors/code/.gitignore)
- [ls/editors/code/README.md](ls/editors/code/README.md)
- [ls/editors/code/images/demo.gif](ls/editors/code/images/demo.gif)
- [ls/editors/code/images/outline.gif](ls/editors/code/images/outline.gif)
- [ls/editors/code/images/quickfix.gif](ls/editors/code/images/quickfix.gif)
- [ls/editors/code/images/settings.gif](ls/editors/code/images/settings.gif)
- [ls/editors/code/package-lock.json](ls/editors/code/package-lock.json)
- [py/pyproject.toml](py/pyproject.toml)

</details>



The YARA-X Visual Studio Code extension provides a rich development environment for YARA rules by integrating the `yr-ls` Language Server directly into the IDE. It enables professional-grade features such as real-time diagnostics, advanced syntax highlighting, and rule refactoring.

## Overview

The extension serves as a thin TypeScript client that manages the lifecycle of the `yr-ls` binary. It is responsible for starting the language server, establishing a Language Server Protocol (LSP) connection, and bridging VS Code configuration settings to the server's runtime behavior.

### Data Flow and Architecture

The following diagram illustrates the relationship between the VS Code environment, the extension client, and the Rust-based language server.

**VS Code Extension Architecture**

```mermaid
graph TD
    subgraph "VS Code Process"
        "VS_Code_UI"["VS Code Editor UI"]
        "Ext_Host"["Extension Host"]
    end

    subgraph "YARA-X Extension (TypeScript)"
        "extension.ts"["extension.ts (Entry Point)"]
        "VS_Client"["vscode-languageclient"]
    end

    subgraph "Language Server Process"
        "yr-ls"["yr-ls Binary (Rust)"]
    end

    "VS_Code_UI" -- "User Input / Settings" --> "Ext_Host"
    "Ext_Host" -- "activate()" --> "extension.ts"
    "extension.ts" -- "Initialize" --> "VS_Client"
    "VS_Client" -- "Spawn / Stdio" --> "yr-ls"
    "yr-ls" -- "LSP Responses/Diagnostics" --> "VS_Client"
    "VS_Client" -- "UI Updates" --> "VS_Code_UI"
```

**Sources:**
* [ls/editors/code/package-lock.json:8-12]()
* [ls/editors/code/README.md:1-5]()

## Implementation Details

### Extension Entry Point
The extension is built using the `vscode-languageclient` Node.js package [ls/editors/code/package-lock.json:10-12](). The primary responsibility of the TypeScript code is to locate the bundled `yr-ls` binary and configure the `LanguageClientOptions`.

Key functions typically handled in the extension entry point include:
1. **Server Discovery**: Identifying the path to the `yr-ls` executable, which is bundled in the `dist` directory during the build process [/.github/workflows/publish_vscode_extension.yaml:69-70]().
2. **Client Configuration**: Setting up document selectors for `yara` and `yar` file extensions [ls/editors/code/README.md:43-44]().
3. **Synchronization**: Managing how configuration changes (under the `YARA.*` namespace) are pushed to the server [ls/editors/code/README.md:48-49]().

### Bundled Binary Distribution
Unlike many extensions that require a separate installation of a language server, the YARA-X extension bundles a pre-compiled `yr-ls` binary for specific platforms. The build pipeline generates binaries for:
* `linux-x64` [/.github/workflows/publish_vscode_extension.yaml:22-25]()
* `win32-x64` [/.github/workflows/publish_vscode_extension.yaml:27-30]()
* `darwin-x64` [/.github/workflows/publish_vscode_extension.yaml:32-35]()
* `darwin-arm64` [/.github/workflows/publish_vscode_extension.yaml:37-41]()

**Sources:**
* [/.github/workflows/publish_vscode_extension.yaml:13-41]()
* [ls/editors/code/README.md:40-45]()

## Configuration Settings

The extension exposes several settings to control the validation logic of the underlying `yr-ls` engine. These are defined in the `package.json` and accessible via the VS Code Settings UI.

| Setting | Type | Description |
| :--- | :--- | :--- |
| `YARA.ruleNameValidation` | `string` | A regex pattern that rule identifiers must match (e.g., `^APT_.+$`) [ls/editors/code/README.md:66-72](). |
| `YARA.metadataValidation` | `array` | A list of objects defining required metadata fields and their expected types [ls/editors/code/README.md:74-91](). |

### Metadata Validation Schema
The `metadataValidation` setting allows users to enforce organizational standards for YARA rules. Each object in the array supports:
* `identifier`: The name of the metadata key (e.g., `author`) [ls/editors/code/README.md:81]().
* `required`: Boolean indicating if the field must exist [ls/editors/code/README.md:83]().
* `type`: Validates the value type (`string`, `integer`, `float`, `bool`, `date`) [ls/editors/code/README.md:84-86]().
* `format`: Specifically for `date` types, using `chrono` format specifiers [ls/editors/code/README.md:87-90]().

**Sources:**
* [ls/editors/code/README.md:50-64]()
* [ls/editors/code/README.md:79-91]()

## Publishing Pipeline

The extension is published to the Visual Studio Marketplace using a dedicated GitHub Actions workflow.

### Build and Publish Workflow
The process involves cross-compiling the Rust language server and packaging it into a `.vsix` file for each target platform.

**Publishing Data Flow**

```mermaid
graph LR
    subgraph "CI Environment"
        "Rust_Build"["cargo build --release"]
        "Sync_Ver"["sync_version.py"]
        "VSCE_Pkg"["vsce package --target"]
        "VSCE_Pub"["vsce publish"]
    end

    subgraph "Artifacts"
        "yr_ls_bin"["yr-ls Binary"]
        "vsix_file"["platform.vsix"]
    end

    "Sync_Ver" -- "Update Manifests" --> "Rust_Build"
    "Rust_Build" -- "Produces" --> "yr_ls_bin"
    "yr_ls_bin" -- "Copy to ls/editors/code/dist/" --> "VSCE_Pkg"
    "VSCE_Pkg" -- "Bundles" --> "vsix_file"
    "vsix_file" -- "Upload" --> "VSCE_Pub"
    "VSCE_Pub" -- "API Call" --> "VS_Marketplace"["Visual Studio Marketplace"]
```

### Key Steps in Pipeline:
1. **Version Syncing**: A Python script `sync_version.py` ensures the Cargo version matches the extension's `package.json` version [/.github/workflows/publish_vscode_extension.yaml:54-55]().
2. **Platform Compilation**: The `yr-ls` binary is built for the specific target architecture defined in the matrix [/.github/workflows/publish_vscode_extension.yaml:63-64]().
3. **Packaging**: The `@vscode/vsce` tool is used to create the platform-specific `.vsix` archive, including the binary in the `dist/` folder [/.github/workflows/publish_vscode_extension.yaml:77-81]().
4. **Marketplace Upload**: The package is published using a Personal Access Token (`VSCE_PAT`) [/.github/workflows/publish_vscode_extension.yaml:83-88]().

**Sources:**
* [/.github/workflows/publish_vscode_extension.yaml:1-89]()
* [ls/editors/code/package-lock.json:18-18]()

---

