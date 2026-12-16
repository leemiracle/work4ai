<!-- source: DeepWiki mcp.deepwiki.com · repo opendevicedb/opendevicedb · page 7 Contribution, CI and Operations · fetched 2026-11-16 -->

# Contribution, CI and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [compositions/ultrasound/convex-replay/composition.json](compositions/ultrasound/convex-replay/composition.json)
- [scripts/build-open-image-wasm.ts](scripts/build-open-image-wasm.ts)
- [site/public/0c9df34c795273eef8636c450d9a3500.txt](site/public/0c9df34c795273eef8636c450d9a3500.txt)
- [site/src/integrations/sitemap.ts](site/src/integrations/sitemap.ts)
- [site/src/pages/contribute.astro](site/src/pages/contribute.astro)
- [site/src/pages/devices/[vendor]/[model].astro](site/src/pages/devices/[vendor]/[model].astro)
- [site/src/pages/devices/index.astro](site/src/pages/devices/index.astro)

</details>



## Purpose and Scope

This page provides an overview of how changes flow through OpenDeviceDB, spanning community contributions, continuous integration (CI) workflows, automated validation scripts, and operational triage. OpenDeviceDB operates as a git-backed registry where all modifications—including curated device records, firmware findings, claims, and build pipelines—are integrated via pull requests or automated agent submissions `[site/src/pages/contribute.astro:60-65]`. 

As a parent page, this section summarizes the operational lifecycle and routes readers to detailed child pages:
- For automated testing, GitHub Actions workflows, deployment pipelines, and operational scripts, see [CI Workflows and Scripts](#7.1).
- For instructions on contributing device YAML files, making claims, handling evidence requirements, and investigative tutorials, see [Contributing Devices and Corrections](#7.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User / AI Agent Contribution"] --> B["GitHub Pull Request"]
        C["Device Request / Wanted Issue"] --> D["Automated Triage"]
    end

    subgraph "Code Entity Space"
        B --> E["GitHub Actions ci.yml workflow [.github/workflows/ci.yml:1-51]()"]
        E --> F["Validation Scripts npm run validate"]
        E --> G["WASM Compilation build-open-image-wasm.ts [scripts/build-open-image-wasm.ts:1-48]()"]
        D --> H["Wanted Triage & Reports scripts/"]
    end

    Sources: [.github/workflows/ci.yml:1-51](), [scripts/build-open-image-wasm.ts:1-48](), [site/src/pages/contribute.astro:60-65]()
```

---

## Change Flow and Operational Lifecycle

The OpenDeviceDB ecosystem ensures data integrity and build reproducibility by enforcing rigorous automated checks before any record or component is merged into the `main` branch. Contributions typically originate from human contributors or AI agents utilizing the Model Context Protocol (MCP) server `[site/src/pages/contribute.astro:60-65]`.

### The Contribution Pipeline

When a contributor updates or adds a device record under `data/devices/<vendor>/<model>.yaml`, standard verification procedures must execute locally and within the CI environment `[site/src/pages/contribute.astro:67-73]`:
1. **Fork and Edit**: Curated files override imported baseline data `[site/src/pages/contribute.astro:69-77]`.
2. **Schema & Rule Validation**: Running `npm run validate` checks every record against `schema/device.schema.json` `[site/src/pages/contribute.astro:71-71]`.
3. **Automated Testing**: CI jobs validate core packages, importers, knowledge specifications, and WASM build integrity `[.github/workflows/ci.yml:7-22]`.

```mermaid
graph TD
    subgraph "Contribution Lifecycle"
        S1["YAML Device Record data/devices/"] --> S2["npm run validate schema/device.schema.json"]
        S2 --> S3["CI Pipeline Workflow [.github/workflows/ci.yml:1-51]()"]
        S3 --> S4["WASM Reproducibility Check [scripts/build-open-image-wasm.ts:1-48]()"]
        S4 --> S5["Deployment & Static Site Generation site/"]
    end

    Sources: [.github/workflows/ci.yml:1-51](), [scripts/build-open-image-wasm.ts:1-48](), [site/src/pages/contribute.astro:69-77]()
```

---

## CI Workflows and Scripts

Continuous integration is orchestrated via GitHub Actions workflows and a suite of validation scripts located in `scripts/`. The primary test workflow executes across Linux environments using Node.js and Rust toolchains to verify TypeScript packages, Python/Node validation utilities, and WASM compilation artifacts `[.github/workflows/ci.yml:7-52]`.

For detailed documentation on workflow configurations (`ci.yml`, `import.yml`, `pages.yml`), issue-driven update mechanisms, and operational scripts (`validate-knowledge`, `wanted-triage`, `pack-probe-resources`), see [CI Workflows and Scripts](#7.1).

Sources: `[.github/workflows/ci.yml:1-51]()`, `[scripts/build-open-image-wasm.ts:1-48]()`

---

## Contributing Devices and Corrections

Contributing to OpenDeviceDB ranges from submitting small protocol findings (`partial` interfaces with honest confidence ratings) to documenting complete installation routes and hardware claims `[site/src/pages/contribute.astro:84-125]`. Contributors can utilize issue templates, the web contribution guide `[site/src/pages/contribute.astro:59-65]`, or device claim mechanisms that register active reverse-engineering efforts to prevent duplicated work `[site/src/pages/contribute.astro:98-105]`.

For detailed guidance on issue templates, device request and claim flows, evidence standards, and investigative walkthroughs, see [Contributing Devices and Corrections](#7.2).

Sources: `[site/src/pages/contribute.astro:59-125]()`, `[site/src/pages/devices/[vendor]/[model].astro:1-132]()`

---

