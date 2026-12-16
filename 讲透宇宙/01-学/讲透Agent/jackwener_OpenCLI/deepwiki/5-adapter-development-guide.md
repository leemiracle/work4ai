<!-- source: DeepWiki mcp.deepwiki.com · repo jackwener/OpenCLI · page 5 Adapter Development Guide · fetched 2026-11-13 -->

# Adapter Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [TESTING.md](TESTING.md)
- [clis/_shared/auth-regressions.test.js](clis/_shared/auth-regressions.test.js)
- [clis/indeed/indeed.test.js](clis/indeed/indeed.test.js)
- [clis/jd/item.test.js](clis/jd/item.test.js)
- [docs/developer/contributing.md](docs/developer/contributing.md)
- [docs/developer/testing.md](docs/developer/testing.md)
- [docs/developer/ts-adapter.md](docs/developer/ts-adapter.md)
- [docs/developer/yaml-adapter.md](docs/developer/yaml-adapter.md)
- [src/build-manifest.test.ts](src/build-manifest.test.ts)
- [src/build-manifest.ts](src/build-manifest.ts)
- [src/discovery.ts](src/discovery.ts)
- [src/engine.test.ts](src/engine.test.ts)
- [src/execution.test.ts](src/execution.test.ts)
- [src/execution.ts](src/execution.ts)
- [src/main.ts](src/main.ts)
- [src/manifest-types.ts](src/manifest-types.ts)
- [src/registry.ts](src/registry.ts)
- [src/runtime.ts](src/runtime.ts)
- [src/serialization.test.ts](src/serialization.test.ts)
- [src/serialization.ts](src/serialization.ts)
- [src/site-slots.test.ts](src/site-slots.test.ts)
- [src/site-slots.ts](src/site-slots.ts)
- [tests/e2e/auth-contract.test.ts](tests/e2e/auth-contract.test.ts)
- [vitest.config.ts](vitest.config.ts)

</details>



The Adapter Development Guide is the technical reference for building, testing, and maintaining site adapters in OpenCLI. Adapters transform external websites and web applications into robust CLI commands by defining metadata, authentication strategies, request pipelines, and data transformations.

**Scope**: This page provides a high-level overview of adapter architecture, command registration, execution lifecycles, and quality assurance. For detailed implementation guides, see the child pages:
- [Writing JS/TS Adapters](#5.1) — Adapter anatomy, `cli()` options, argument schemas and coercion, columns, access metadata (`read`/`write`), domains, authentication strategies, site sessions, and file locations (`clis/`, `~/.opencli/clis/`, plugins).
- [Pipeline Steps Reference](#5.2) — Declarative pipeline reference (`navigate`, `fetch`, `evaluate`, `tap`, `map`, `filter`, `sort`, `limit`, `click`, `type`, `wait`, `press`, `intercept`, `download`), parameters, examples, and the underlying implementation in `src/pipeline/steps/`.
- [Testing and Debugging Adapters](#5.3) — Testing guides using `opencli adapter check/test`, the Vitest adapter project, fixtures in `clis/*/__fixtures__/`, verbose/diagnostic modes, and the autofix protocol.
- [Advanced Techniques](#5.4) — Advanced adapter patterns including XHR/network interception, Pinia/Store tapping, in-browser authenticated fetches, query ID resolution, signed requests, and auto-pagination.
- [Downloads and Content Extraction](#5.5) — The `src/download` subsystem, article extraction, HTML-to-Markdown conversion, `web read`, and per-adapter download commands.
- [Coding Conventions and Audits](#5.6) — Repository conventions enforced via tooling, including `convention-audit`, typed-error linters, silent-column-drop checks, and listing/detail ID pairing.

---

## Adapter Architecture and Registration

OpenCLI uses a modular JavaScript/TypeScript architecture where adapters register themselves via the `cli()` function defined in `src/registry.ts` [src/registry.ts:131-157](). To optimize startup performance, the build system compiles these definitions into `cli-manifest.json`, allowing the CLI to load commands lazily without parsing every adapter file at launch [src/discovery.ts:96-116](), [src/build-manifest.ts:5-23]().

### Natural Language to Code Entity Mapping: Registration and Execution

The following diagram maps high-level adapter development concepts to their underlying code entities across the registry, discovery, and execution subsystems.

Title: "AdapterRegistrationAndExecutionMapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
        AdapterDef[""Adapter Definition""]
        CommandExec[""Command Execution""]
        ManifestFastPath[""Manifest Fast Path""]
    end

    subgraph "Code Entity Space"
        RegAPI[""cli() in src/registry.ts""]
        Registry["""__opencli_registry__" in src/registry.ts""]
        Discovery[""loadFromManifest() in src/discovery.ts""]
        Executor[""runCommand() in src/execution.ts""]
        Validator[""coerceAndValidateArgs() in src/execution.ts""]
    end

    AdapterDef --> RegAPI
    RegAPI --> Registry
    ManifestFastPath --> Discovery
    Discovery --> Registry
    CommandExec --> Executor
    Executor --> Validator
```
Sources: [src/registry.ts:131-157](), [src/discovery.ts:122-161](), [src/execution.ts:53-98]()

---

## Writing JS/TS Adapters

Adapters are authored as TypeScript modules that export command definitions using `cli({...})`. Each adapter specifies its site namespace, command name, permissions via `access: 'read' | 'write'`, authentication strategy (`Strategy`), arguments schema, and a handler function (`func(page, args)` or a declarative `pipeline`) [docs/developer/ts-adapter.md:11-47]().

For detailed documentation on argument coercion, `Strategy` choices (`PUBLIC`, `COOKIE`, `INTERCEPT`, `UI`, `LOCAL`), default formats, and module locations, see [Writing JS/TS Adapters](#5.1).

Sources: [src/registry.ts:7-13](), [docs/developer/ts-adapter.md:11-47]()

---

## Declarative Pipelines and Template Engine

When commands avoid custom imperative page manipulation, they express workflows through declarative pipelines. Pipeline steps support variable substitution via `${{ args.query }}` and `${{ item.id }}` expressions evaluated by the template engine [docs/developer/ts-adapter.md:60-70]().

For a full reference on available steps (`fetch`, `navigate`, `evaluate`, `intercept`, etc.), parameters, and the underlying step executor implementation, see [Pipeline Steps Reference](#5.2).

Sources: [docs/developer/ts-adapter.md:50-112]()

---

## Testing and Quality Assurance

OpenCLI features dedicated Vitest configurations (`vitest.config.ts`) targeting unit logic, adapter wiring, and end-to-end flows [vitest.config.ts:8-64](). Adapters are validated using `opencli adapter check` and test fixtures stored under `clis/*/__fixtures__/`.

### Natural Language to Code Entity Mapping: Testing and Build Infrastructure

The following diagram maps test suites and build tools to their respective codebase entities.

Title: "TestingAndBuildInfrastructureMapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
        AdapterTests[""Adapter Test Project""]
        ManifestCompiler[""Manifest Compiler""]
        TestRunner[""Vitest Test Runner""]
    end

    subgraph "Code Entity Space"
        VitestProject[""vitest.config.ts""]
        ManifestBuilder[""src/build-manifest.ts""]
        ManifestLoader[""loadManifestEntries() in src/build-manifest.ts""]
        ExecutionTest[""src/execution.test.ts""]
    end

    TestRunner --> VitestProject
    AdapterTests --> VitestProject
    ManifestCompiler --> ManifestBuilder
    ManifestBuilder --> ManifestLoader
    VitestProject --> ExecutionTest
```
Sources: [vitest.config.ts:8-64](), [src/build-manifest.ts:5-47]()

For detailed instructions on running tests, debugging with verbose output, and the autofix protocol, see [Testing and Debugging Adapters](#5.3).

Sources: [vitest.config.ts:25-30](), [docs/developer/testing.md:5-15]()

---

## Advanced Techniques and Content Extraction

Complex adapters often require network interception, store tapping (Pinia/Vuex), signed request generation, or auto-pagination [docs/developer/ts-adapter.md:50-112](). Furthermore, the `src/download` subsystem handles article extraction, HTML-to-Markdown conversion, and streaming progress for media-heavy adapters like Bilibili, Xiaoyuzhou, and Pixiv.

For advanced patterns, anti-detection strategies, and content extraction pipelines, refer to [Advanced Techniques](#5.4) and [Downloads and Content Extraction](#5.5).

Sources: [docs/developer/ts-adapter.md:50-126]()

---

## Conventions and Audits

Repository health is maintained via automated auditing scripts. The `convention-audit` command checks for typed-error adherence, silent column drops, listing-to-detail ID pairing, and documentation coverage.

For details on repository conventions and audit scripts, see [Coding Conventions and Audits](#5.6).

Sources: [src/main.ts:113-124]()

---

