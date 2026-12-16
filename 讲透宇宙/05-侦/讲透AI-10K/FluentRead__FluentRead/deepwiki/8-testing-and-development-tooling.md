<!-- source: DeepWiki mcp.deepwiki.com · repo FluentRead/FluentRead · page 8 Testing and Development Tooling · fetched 2026-11-19 -->

# Testing and Development Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/testing.md](docs/testing.md)
- [src/core/i18n/messages/en-US.ts](src/core/i18n/messages/en-US.ts)
- [src/core/i18n/messages/es-ES.ts](src/core/i18n/messages/es-ES.ts)
- [src/core/i18n/messages/fr-FR.ts](src/core/i18n/messages/fr-FR.ts)
- [src/core/i18n/messages/ja-JP.ts](src/core/i18n/messages/ja-JP.ts)
- [src/core/i18n/messages/ko-KR.ts](src/core/i18n/messages/ko-KR.ts)
- [src/core/i18n/messages/ru-RU.ts](src/core/i18n/messages/ru-RU.ts)
- [src/core/i18n/messages/zh-CN.ts](src/core/i18n/messages/zh-CN.ts)
- [src/core/translation/dom.ts](src/core/translation/dom.ts)
- [src/core/translation/engine.ts](src/core/translation/engine.ts)
- [src/core/translation/layout.ts](src/core/translation/layout.ts)
- [src/core/translation/serialization.ts](src/core/translation/serialization.ts)
- [src/core/translation/text.ts](src/core/translation/text.ts)
- [tests/test-matrix.json](tests/test-matrix.json)
- [tests/translationCore.test.ts](tests/translationCore.test.ts)
- [vitest.coverage.config.ts](vitest.coverage.config.ts)

</details>



FluentRead employs a comprehensive verification strategy to ensure the reliability and correctness of its translation engine, WXT extension architecture, and browser integrations [docs/testing.md:1-4](). This strategy is built upon a four-group test matrix (`tests/test-matrix.json`), Vitest-based unit, functional, and architecture suites with strict coverage configurations (`vitest.coverage.config.ts`), and Playwright-driven browser automation scripts (`scripts/`) [docs/testing.md:3-16]().

The purpose of this page is to provide a high-level overview of the testing and development tooling, outlining the verification strategy and linking to child pages for detailed information on each component.

## Testing Philosophy and Matrix

The codebase emphasizes bridging the "Natural Language Space" with the "Code Entity Space," ensuring that DOM structures identified as translatable in `src/core/translation/dom.ts` and `src/core/translation/public.ts` are correctly handled by internal engines and safely rendered back to the page [tests/translationCore.test.ts:4-25](). The test suite is organized into four main groups: `architecture`, `unit`, `functional`, and `regression` [tests/test-matrix.json:4-154](). Each test file must belong to exactly one group, and the system enforces strict rules against miscategorization, duplicates, `.only` usage, unreasoned `.skip`, and coverage exclusion directives [docs/testing.md:3-5]().

### System Verification Flow

The following diagram illustrates how the testing tools interact with the extension components, highlighting the flow from development to code entities and natural language space.

```mermaid
graph TD
    subgraph "Development_Tooling"
        A["VitestRunner"] --> B["UnitAndArchitectureTests"]
        A --> C["CoverageEnforcement"]
        D["PlaywrightAutomation"] --> E["BrowserRegressionScripts"]
    end

    subgraph "Code_Entity_Space"
        E --> F["ExtensionBuildTargets"]
        F --> G["ContentAppRuntime"]
        G --> H["TranslationCore"]
        H --> I["TranslationProviders"]
    end

    subgraph "Natural_Language_Space"
        E --> J["RealWorldWebPages"]
        J --> K["TranslatedContentUI"]
    end

    B --> H
    C --> H
    C --> I
    E --> J
    K --> D
```
**Sources:** [tests/test-matrix.json:4-154](), [docs/testing.md:3-5](), [vitest.coverage.config.ts:1-10](), [src/core/translation/dom.ts:1-7]()

---

## Unit, Architecture and Coverage Tests

FluentRead utilizes Vitest for its unit, architecture, and functional tests. These tests are organized under the `tests/` directory and are designed to verify isolated logic, module boundaries, and the correct functioning of various components without requiring a full browser environment [tests/translationCore.test.ts:1-25]().

The `tests/test-matrix.json` file defines the categorization of all test files into `architecture`, `unit`, and `functional` groups [tests/test-matrix.json:4-290](). The `vitest.coverage.config.ts` enforces strict 100% coverage thresholds for statements, branches, functions, and lines for critical business modules [vitest.coverage.config.ts:1-10](). This ensures that core logic, such as configuration normalization, translation core (`src/core/translation/public.ts`), and provider implementations, is thoroughly tested [vitest.coverage.config.ts:105-140]().

For details on suite organization, specific test categories, and coverage configuration, see [Unit, Architecture and Coverage Tests](#8.1).

**Sources:** [tests/test-matrix.json:4-290](), [vitest.coverage.config.ts:1-10](), [docs/testing.md:3-5]()

---

## Browser Automation and Regression Scripts

Located in the `scripts/` directory, these Node.js scripts leverage Playwright to automate browser instances for end-to-end regression testing. They simulate real user interactions and verify the behavior of the extension in actual browser environments, including Chrome, Firefox, and the Userscript variant [docs/testing.md:52-94]().

These scripts cover critical scenarios such as full-page translation regression, site translation matrix testing, UI audits for the settings center and popup startup, and focus-safe persistent context management [docs/testing.md:52-152](). They are crucial for verifying the visual stability, performance, and functional correctness of the extension across different browsers and configurations.

For details on Playwright configuration, specific regression tests, and how these scripts ensure browser compatibility, see [Browser Automation and Regression Scripts](#8.2).

**Sources:** [docs/testing.md:52-152](), [tests/test-matrix.json:4-32]()

---

## Documentation Site, Reports and Marketing Assets

The `docs/` directory houses the VitePress-powered documentation site, which serves as a central repository for project information, guides, and technical specifications. Beyond static documentation, this system also generates various reports and artifacts that are crucial for development and quality assurance.

These artifacts include harness reading screenshots, selection translation core reports, and other outputs that provide visual and data-driven insights into the extension's behavior. The `public/` directory contains static assets, and the documentation also includes third-party notices, ensuring transparency and compliance.

For details on the VitePress configuration, the inventory of guide pages, and the types of reports generated, see [Documentation Site, Reports and Marketing Assets](#8.3).

**Sources:** [docs/testing.md:1-16]()

---

## Developer Tooling Summary

The following table summarizes key commands for testing and development:

| Command | Purpose | Primary Files |
| :--- | :--- | :--- |
| `pnpm test:audit` | Audits test matrix, duplicates, disabled items | [docs/testing.md:8]() |
| `pnpm test:architecture` | Verifies layering, dependency direction, verification ownership | [docs/testing.md:9]() |
| `pnpm test:unit` | Tests pure functions, state machines, parsers, caches, handlers | [docs/testing.md:10]() |
| `pnpm test:functional` | Verifies multi-module collaboration, mocks external boundaries | [docs/testing.md:11]() |
| `pnpm test:regression` | Tests historical defects with minimal reproduction | [docs/testing.md:12]() |
| `pnpm test:coverage` | Enforces 100% coverage for migrated executable business modules | [docs/testing.md:13]() |
| `pnpm test:document` | Tests document format, export, cancellation, boundaries, and historical regression | [docs/testing.md:14]() |
| `pnpm verify:extension-manifests` | Verifies fresh Chrome/Firefox manifest permissions, Offscreen, runtime markers | [docs/testing.md:15]() |
| `node scripts/verify-userscript-build.mjs` | Verifies userscript metadata and product boundaries | [docs/testing.md:16]() |

**Sources:** [docs/testing.md:7-16]()

---

