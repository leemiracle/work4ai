<!-- source: DeepWiki mcp.deepwiki.com · repo wux1an/wxapkg · page 5 Build and Release · fetched 2026-11-16 -->

# Build and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



This page provides an overview of packaging, cross-platform distribution, workflow automation, bundle configurations, and project dependencies for the wxapkg desktop GUI application. 

## Overview

The `wxapkg` tool integrates a Go backend with a Vue 3 frontend using the Wails framework. Distributing this cross-platform desktop application requires orchestrating a multi-stage CI/CD pipeline, configuring platform-specific native bundle assets, and managing both Go and Node.js dependencies.

```mermaid
flowchart TB
    subgraph "CI/CD Pipeline"
        tag["Git Tag v*"] --> workflow[".github/workflows/release.yml"]
        workflow --> matrix["OS Matrix: Windows & macOS"]
        matrix --> build["Wails Build"]
        build --> compress["UPX / Ditto Packaging"]
        compress --> publish["GitHub Releases"]
    end
    
    subgraph "Configuration & Dependencies"
        bundle["Platform Bundles (build/)"]
        deps["Go & NPM Dependencies"]
    end
    
    workflow -.-> bundle
    workflow -.-> deps
```
Sources: [.github/workflows/release.yml:1-101]()

## CI/CD Release Workflow

Releases are fully automated via GitHub Actions (`.github/workflows/release.yml`) [.github/workflows/release.yml:1-101](). Pushing a Git tag matching `v*` [.github/workflows/release.yml:3-6]() triggers a matrix build across Windows and macOS [.github/workflows/release.yml:13-22](). The pipeline installs Go and Node.js [.github/workflows/release.yml:29-38](), compiles the application via the Wails CLI [.github/workflows/release.yml:41-61](), applies UPX compression to Windows executables [.github/workflows/release.yml:65-73](), zips macOS app bundles using `ditto` [.github/workflows/release.yml:62](), and publishes the artifacts to GitHub Releases [.github/workflows/release.yml:81-101]().

For details, see [CI/CD Release Workflow](#5.1).
Sources: [.github/workflows/release.yml:1-101]()

## Platform Bundle Configuration

Native application packaging requires platform-specific bundle assets located in the `build/` directory. These assets define application metadata, executable manifests, icons, and platform requirements. For macOS, this includes `Info.plist` and `Info.dev.plist` configurations; for Windows, it includes `info.json`, `wails.exe.manifest`, and binary resource definitions.

For details, see [Platform Bundle Configuration](#5.2).
Sources: [.github/workflows/release.yml:43-64]()

## Dependencies

The project relies on a dual-ecosystem dependency architecture. The Go backend manages core parsing, decryption, and Wails integration via `go.mod` and `go.sum`. Concurrently, the frontend utilizes npm packages defined in `frontend/package-lock.json` to power the Vue 3 and PrimeVue user interface components.

For details, see [Dependencies](#5.3).
Sources: [.github/workflows/release.yml:32-38]()

---

