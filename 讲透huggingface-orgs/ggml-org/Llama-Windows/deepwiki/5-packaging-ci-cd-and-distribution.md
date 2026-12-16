<!-- source: DeepWiki mcp.deepwiki.com · repo ggml-org/Llama-Windows · page 5 Packaging, CI/CD and Distribution · fetched 2026-11-18 -->

# Packaging, CI/CD and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Assets/llama-white.ico](Assets/llama-white.ico)
- [GlobalHotkey.cs](GlobalHotkey.cs)
- [LlamaApp.LlamaCpp.Tests/LlamaManagerPidFileTests.cs](LlamaApp.LlamaCpp.Tests/LlamaManagerPidFileTests.cs)
- [LlamaApp.csproj](LlamaApp.csproj)
- [LlamaApp.sln](LlamaApp.sln)
- [Package.appxmanifest](Package.appxmanifest)
- [TrayIconManager.cs](TrayIconManager.cs)
- [docs/store-publishing.md](docs/store-publishing.md)

</details>



## Purpose and Scope

This page provides a high-level overview of how the Llama for Windows desktop application is packaged, tested, signed, and distributed across channels like GitHub Releases, the Microsoft Store, and `winget`. The distribution pipeline relies on MSIX packaging, self-contained Windows App SDK publishing, Azure Trusted Signing, and automated GitHub Actions workflows.

As a PARENT page, this section summarizes the architecture and links to dedicated child pages for deep technical dives:
- [MSIX Packaging and Shell Integration](#5.1)
- [Release Pipeline and Signing](#5.2)
- [Microsoft Store and winget Distribution](#5.3)

Sources: [Package.appxmanifest:1-102](), [LlamaApp.csproj:1-112](), [.github/workflows/release.yml:1-162]()

---

## 5.1 MSIX Packaging and Shell Integration

The application packages its release artifacts as an MSIX deployment unit. This encapsulates the self-contained .NET 10 runtime, Windows App SDK binaries, local assets, and shell integration declarations. 

In [Package.appxmanifest](), the app declares `runFullTrust` capabilities and registers system-level extension points:
- **File Type Association:** Registers `.gguf` file associations so users can launch or set Llama as the default handler via Windows Explorer [Package.appxmanifest:54-62]().
- **Share Target:** Enables users to share text, images (`.jpg`, `.jpeg`, `.png`), or model files into Llama via the Windows share flyout [Package.appxmanifest:72-84]().
- **Protocol Activation:** Handles custom `llama://` deep links (e.g., `llama://chat?prompt=...` or model loading URIs) [Package.appxmanifest:90-94]().

Project configuration in [LlamaApp.csproj]() defines self-contained deployment (`<WindowsAppSDKSelfContained>true</WindowsAppSDKSelfContained>`), disables automatic app bundles to preserve per-architecture flat MSIX files (`<AppxBundle>Never</AppxBundle>`), and targets x64, x86, and ARM64 platforms [LlamaApp.csproj:22-70]().

For detailed analysis of manifest extensions, entry points, and publish profiles, see [MSIX Packaging and Shell Integration](#5.1).

Diagram: MSIX Configuration and Manifest Mapping (Code Entity Space)
```mermaid
graph TD
    Proj["LlamaApp.csproj"] -->|"Defines Properties"| SelfContained["<WindowsAppSDKSelfContained>true</WindowsAppSDKSelfContained>"]
    Proj -->|"Configures App Bundles"| NoBundle["<AppxBundle>Never</AppxBundle>"]
    Manifest["Package.appxmanifest"] -->|"Declares Extensions"| FTA["uap:FileTypeAssociation (.gguf)"]
    Manifest -->|"Declares Extensions"| Share["uap:ShareTarget (Text/Image/Storage)"]
    Manifest -->|"Declares Extensions"| Proto["uap:Protocol (llama://)"]
    Manifest -->|"Declares Capabilities"| Trust["rescap:Capability runFullTrust"]
```
Sources: [Package.appxmanifest:1-102](), [LlamaApp.csproj:1-112]()

---

## 5.2 Release Pipeline and Signing

Automated continuous integration and deployment are driven by GitHub Actions workflows. The pipeline decouples fast test evaluation from expensive packaging and signing jobs.

The build architecture shares a centralized reusable workflow [_build.yml]() that executes unit tests and compilation across architectures, followed by MSBuild MSIX compilation [.github/workflows/release.yml:35-42](). The [release.yml]() workflow consumes these unsigned build outputs, signs them using Azure Trusted Signing (`azure/trusted-signing-action`), bundles per-architecture outputs into an `.msixbundle` via `MakeAppx.exe`, and publishes GitHub Releases [.github/workflows/release.yml:43-145]().

Diagram: Release Pipeline and Execution Flow (Code Entity Space)
```mermaid
graph TD
    Workflow["release.yml"] -->|"Calls Reusable Workflow"| BuildWorkflow["_build.yml"]
    BuildWorkflow -->|"Compiles & Tests"| Unsigned["unsigned MSIX Artifacts"]
    Unsigned -->|"Processed by azure/trusted-signing-action"| SignJob["sign Job (Azure Trusted Signing)"]
    SignJob -->|"Bundled via MakeAppx.exe"| BundleJob["bundle Job (Create .msixbundle)"]
    BundleJob -->|"Publishes Artifacts"| Release["GitHub Release Asset"]
```
Sources: [.github/workflows/release.yml:1-162]()

For comprehensive details on reusable workflows, lock-file validation, and signing secrets, see [Release Pipeline and Signing](#5.2).

---

## 5.3 Microsoft Store and winget Distribution

In addition to GitHub Releases, Llama is distributed through the official Microsoft Store and `winget` package manager. 

The [release.yml]() workflow includes a dedicated `store_bundle` job that transforms unsigned build outputs by rewriting publisher identities to match Partner Center requirements [.github/workflows/release.yml:148-162](). Submissions are managed via the `msstore` CLI tool following procedures documented in [docs/store-publishing.md]() [docs/store-publishing.md:1-116](). Automation handles draft creation and certification pipeline triggers depending on repository variables (`STORE_NO_COMMIT`) [docs/store-publishing.md:61-70]().

Diagram: Microsoft Store Publishing Pipeline (Code Entity Space)
```mermaid
graph TD
    Unsigned["Unsigned Build Artifacts"] -->|"Repackaged via store_bundle job"| StoreBundle["release.yml (store_bundle)"]
    StoreBundle -->|"Uploaded via msstore CLI"| PartnerCenter["Microsoft Partner Center"]
    PartnerCenter -->|"Automated Certification"| MicrosoftStore["Microsoft Store"]
    MicrosoftStore -->|"Manifest Update"| Winget["winget Package Repository"]
```
Sources: [.github/workflows/release.yml:148-162](), [docs/store-publishing.md:1-116]()

For step-by-step instructions on publisher ID mapping, Partner Center authentication, and package manifest generation, see [Microsoft Store and winget Distribution](#5.3).

---

