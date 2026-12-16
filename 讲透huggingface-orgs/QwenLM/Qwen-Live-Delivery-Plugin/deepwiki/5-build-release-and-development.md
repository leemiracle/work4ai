<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Live-Delivery-Plugin · page 5 Build, Release and Development · fetched 2026-11-18 -->

# Build, Release and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/development.md](docs/development.md)
- [live-delivery/package.json](live-delivery/package.json)

</details>



The purpose of this page is to provide a high-level overview of the toolchain, build scripts, packaging processes, testing strategies, and contributor workflows for the Qwen Live Delivery Plugin (`live-delivery/`) [docs/development.md:1-40](), [live-delivery/package.json:1-42]().

This page serves as a parent overview. For detailed technical information regarding specific sub-topics, please refer to the child pages:
- [Build and Packaging Scripts](#5.1) — Covers `scripts/build.mjs`, `package.mjs`, `check-release.mjs`, `licenses.mjs`, `dist/` outputs, and generated code [docs/development.md:34-42]().
- [Testing Strategy](#5.2) — Covers Node unit tests, native Codex tests, Playwright browser checks, test helpers, and CI workflows [docs/development.md:34-36]().
- [Contributing, Style and Governance](#5.3) — Covers `CONTRIBUTING` rules, PR/issue templates, Prettier configuration, `.gitignore` hygiene, and licensing [docs/development.md:39-45]().
- [Security and Sandboxing](#5.4) — Covers `workspace-write` vs `danger-full-access`, workbench link secrecy, and vulnerability reporting.

---

## 5.1. Build and Packaging Scripts
The build toolchain compiles TypeScript sources, bundles UI assets, embeds license files, and creates self-contained tarballs (`.tgz`) via custom scripts in `scripts/` [docs/development.md:34-36](). The main entry points include `npm run build`, `npm run verify`, and `npm run package` [live-delivery/package.json:10-17](). 

For full details on packaging rules, outputs under `dist/`, and release validation, see [Build and Packaging Scripts](#5.1).

## 5.2. Testing Strategy
The testing harness combines offline Node.js unit tests (`node --test`), native Codex integration checks, and Playwright-based browser evaluations [docs/development.md:34](). Continuous integration workflows run these checks across macOS and Linux environments using local test fixtures without requiring live model credentials [docs/development.md:11-15]().

For detailed instructions on setting up native compatibility tests and running browser automation, see [Testing Strategy](#5.2).

## 5.3. Contributing, Style and Governance
Contributor workflows are governed by explicit style guides, formatting configurations via Prettier (`.prettierrc.json`), and strict git hygiene standards [docs/development.md:39-46](), [live-delivery/package.json:18-19](). Documentation changes must be synchronized in both English and Chinese (`.zh-CN.md`), ensuring that configuration keys and JSON field structures remain consistent [docs/development.md:45]().

For rules on pull requests, issue templates, and formatting commands, see [Contributing, Style and Governance](#5.3).

## 5.4. Security and Sandboxing
The plugin executes tasks under distinct sandbox boundaries such as `workspace-write` and `danger-full-access`, utilizing local HTTP tokens and bind-host policies to secure the workbench control plane. 

For detailed information on access control, workspace isolation, and vulnerability reporting, see [Security and Sandboxing](#5.4).

---

## Build, Release, and Development Workflow Architecture

The following diagram illustrates how source inputs, build and packaging scripts, and validation mechanisms flow into the generated runtime output and release artifacts.

```mermaid
graph TD
    sub5["Source Inputs"] -->|scripts/build.mjs| build[("Build Engine")]
    sub5_1["live-delivery/src/"] --> build
    sub5_2["live-delivery/ui/"] --> build
    
    build -->|Generates| dist["live-delivery/dist/"]
    dist -->|Verified By| check["scripts/check-release.mjs"]
    check -->|Packaged By| pkg["scripts/package.mjs"]
    
    pkg -->|Outputs Tarball| tgz["release/qwen-live-delivery-codex-0.1.0.tgz"]
    
    style build fill:none,stroke:#000,stroke-width:2px
    style dist fill:none,stroke:#000,stroke-width:2px
    style pkg fill:none,stroke:#000,stroke-width:2px
    style tgz fill:none,stroke:#000,stroke-width:2px
```
*Figure 5.1: High-level build, check, and packaging pipeline.*

Sources: [docs/development.md:24-42](), [live-delivery/package.json:10-17]()

---

