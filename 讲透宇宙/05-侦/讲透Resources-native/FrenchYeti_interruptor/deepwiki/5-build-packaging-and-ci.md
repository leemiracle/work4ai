<!-- source: DeepWiki mcp.deepwiki.com · repo FrenchYeti/interruptor · page 5 Build, Packaging and CI · fetched 2026-11-16 -->

# Build, Packaging and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/codeDoc.yml](.github/workflows/codeDoc.yml)
- [Makefile](Makefile)
- [index.macos.arm64.ts](index.macos.arm64.ts)
- [package.json](package.json)

</details>



## Purpose and Scope
This page provides a high-level overview of the `interruptor` toolchain, including TypeScript compilation, Webpack bundling, Makefile automation workflows, and GitHub Actions CI/CD integrations. Detailed specifications, configuration files, and testing procedures are delegated to dedicated child pages.

Sources: [package.json:1-54](), [Makefile:1-15]()

---

## 5.1 Build Pipeline and Bundling

The build toolchain transforms TypeScript sources into production-ready JavaScript artifacts. Compilation is managed via `tsc` [package.json:14](), while packaging relies on architecture-specific Webpack configurations defined in package scripts [package.json:17-19]() and orchestrated through the `Makefile` [Makefile:9-15]().

```mermaid
graph TD
    A["Makefile"] --> B["compile: clean"]
    B --> C["npx tsc"]
    A --> D["pack: compile"]
    D --> E["webpack.android.arm64.config.js"]
    D --> F["webpack.android.x64.config.js"]
    A --> G["all: pack"]
    G --> H["dist directory"]

    sub: Toolchain Workflow
```
Sources: [package.json:13-20](), [Makefile:1-15]()

For comprehensive details on configuration files, bundler options, and distribution artifacts, see [Build Pipeline and Bundling](#5.1).

---

## 5.2 CI, Publishing and Docs Generation

Automation is anchored in GitHub Actions workflows. The continuous integration pipeline validates code correctness on every push [/.github/workflows/ci.yml:1-6]() by executing test suites [.github/workflows/ci.yml:7-16](), while auxiliary workflows trigger external documentation updates via repository dispatches [/.github/workflows/codeDoc.yml:1-17]().

```mermaid
graph TD
    A["Push to main branch"] --> B["ci.yml"]
    A --> C["codeDoc.yml"]
    B --> D["actions/setup-node@v3"]
    D --> E["npm install"]
    E --> F["npm run test"]
    C --> G["notify_codedoc"]
    G --> H["POST /repos/frenchyeti/interruptor-codedoc/dispatches"]

    sub: CI and Dispatch Workflows
```
Sources: [/.github/workflows/ci.yml:1-16](), [/.github/workflows/codeDoc.yml:1-17]()

For detailed documentation on release pipelines, publishing scripts, and metadata configurations, see [CI, Publishing and Docs Generation](#5.2).

---

## 5.3 Testing

Testing is driven by `mocha` and `ts-node` [package.json:15](), validating core factory behaviors, architecture-specific overrides, and mock syscall scenarios across supported platforms.

For details on test suite organization, environment setup, and execution strategies, see [Testing](#5.3).

---

