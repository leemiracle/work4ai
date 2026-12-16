<!-- source: DeepWiki mcp.deepwiki.com · repo google-labs-code/design.md · page 8 Testing & CI · fetched 2026-11-19 -->

# Testing & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [bun.lock](bun.lock)
- [package.json](package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/linter/dtcg/conformance.test.ts](packages/cli/src/linter/dtcg/conformance.test.ts)
- [packages/cli/src/linter/fixture.test.ts](packages/cli/src/linter/fixture.test.ts)
- [packages/cli/src/linter/index.test.ts](packages/cli/src/linter/index.test.ts)

</details>



This page provides an overview of the quality assurance strategy for the `design.md` project. The codebase employs a multi-layered testing approach, ranging from granular unit tests for internal handlers to high-level smoke tests that verify the integrity of the published NPM package. All tests are executed via a unified CI pipeline powered by GitHub Actions and the Bun runtime.

## Test Strategy Overview

The testing architecture is designed to ensure that the linter correctly parses the `DESIGN.md` format, resolves design tokens accurately, and generates valid output for downstream consumers like Tailwind CSS.

| Test Level | Scope | Tools |
| :--- | :--- | :--- |
| **Unit Tests** | Individual modules (Parser, Model, Rules, Emitters) | `bun:test` |
| **Integration Tests** | Full pipeline execution using real-world Markdown fixtures | `bun:test` |
| **CLI Smoke Tests** | Verification of the compiled binary and `dist` output | `node`, `npm pack` |
| **CI Pipeline** | Automated execution on every push and PR | GitHub Actions |

Sources: [.github/workflows/test.yml:15-21](), [packages/cli/src/linter/index.test.ts:18-132]()

## Test Runner & Framework

The project uses the **Bun test runner** (`bun test`) for its speed and native support for TypeScript and ESM [packages/cli/package.json:46](). Tests are co-located with the source code, typically using the `.test.ts` suffix.

### Integration Pipeline
The primary integration test is found in `packages/cli/src/linter/index.test.ts`. It exercises the `lint()` function, which orchestrates the entire lifecycle:
1.  **Parsing**: Extracting YAML from frontmatter or code blocks [packages/cli/src/linter/index.test.ts:83-100]().
2.  **Resolution**: Mapping raw YAML to a `DesignSystemState` with resolved token references [packages/cli/src/linter/index.test.ts:102-113]().
3.  **Validation**: Running the rule engine to identify errors like broken references or invalid colors [packages/cli/src/linter/index.test.ts:115-131](). It also validates new rules like `unknown-key` using Levenshtein distance [packages/cli/src/linter/index.test.ts:133-148]().
4.  **Emission**: Verifying the generated Tailwind configuration [packages/cli/src/linter/index.test.ts:72-80]().

### Emitter Conformance
The project includes specialized tests to ensure generated outputs conform to external standards. For example, `packages/cli/src/linter/dtcg/conformance.test.ts` contains a suite (currently skipped due to upstream dependency issues) that verifies if the `DtcgEmitterHandler` output can be parsed by the Terrazzo CLI [packages/cli/src/linter/dtcg/conformance.test.ts:23-53]().

Sources: [packages/cli/src/linter/index.test.ts:18-166](), [packages/cli/src/linter/dtcg/conformance.test.ts:23-53]()

## Test Fixtures

Integration tests rely on a suite of "fixtures"—canonical and edge-case `DESIGN.md` files—to ensure consistent behavior across different design system structures. These fixtures are stored in `packages/cli/src/linter/fixtures/`.

The `fixture.test.ts` file specifically validates the linter against `DESIGN-test.md`, checking for:
*   Correct parsing of complex typography scales (e.g., `display-lg` with `px` units and numeric `fontWeight`) [packages/cli/src/linter/fixture.test.ts:39-50]().
*   Resolution of color roles like `surface` [packages/cli/src/linter/fixture.test.ts:33-37]().
*   Absence of false-positive errors for valid units like `em` [packages/cli/src/linter/fixture.test.ts:52-56]().

For a detailed catalog of available fixtures and the scenarios they cover, see **[Test Fixtures](#8.1)**.

Sources: [packages/cli/src/linter/fixture.test.ts:20-61]()

## CI Pipeline & Smoke Testing

The GitHub Actions workflow ensures that the codebase remains stable and that the distribution package is functional across environments.

### The `test.yml` Workflow
The workflow performs the following sequence:
1.  **Environment Setup**: Installs Bun (version 1.3.9) and project dependencies [.github/workflows/test.yml:29-34]().
2.  **Lint & Test**: Runs `bun run lint` (TSC check) and `bun run test` [.github/workflows/test.yml:36-40]().
3.  **Build**: Compiles the CLI to the `dist/` directory using the `build` script [.github/workflows/test.yml:42-43]().
4.  **Smoke Tests**:
    *   **Node.js Check**: Verifies the compiled `dist/index.js` can lint a real example using standard Node.js [.github/workflows/test.yml:45-46]().
    *   **Tarball Check**: Simulates an NPM installation. It runs `npm pack`, installs the resulting `.tgz` in a temporary directory, and verifies both the `design.md` binary and the programmatic `@google/design.md/linter` export [.github/workflows/test.yml:48-57]().
    *   **Windows Registry Smoke**: A separate job verifies that the `@latest` version of the package can be installed and run on `windows-latest` using standard Node.js [.github/workflows/test.yml:59-76]().

### Package Verification
The `check-package.ts` script (invoked via `bun run check-package`) is used to audit the package structure before publication [packages/cli/package.json:49](). It verifies that the `exports` map for `@google/design.md` and `@google/design.md/linter` correctly points to the built artifacts [packages/cli/package.json:29-38]().

For details on the specific CI steps and environment variables, see **[CI Pipeline](#8.2)**.

Sources: [.github/workflows/test.yml:23-76](), [packages/cli/package.json:29-50]()

## System Testing Map

The following diagrams illustrate how testing entities relate to the codebase structure.

### Integration Test Flow
This diagram shows how the `lint()` function bridges the gap between raw Markdown and the internal state used for assertions.

```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        MD["DESIGN.md Fixture"]
    end

    subgraph "Code Entity Space (packages/cli/src/linter/)"
        LT["lint() function"]
        PH["ParserHandler"]
        MH["ModelHandler"]
        RR["RuleRunner"]
        DS["DesignSystemState"]
    end

    MD -->|content string| LT
    LT --> PH
    PH -->|ParsedDesignSystem| MH
    MH -->|DesignSystemState| RR
    RR -->|Findings| LT
    MH --> DS
    
    subgraph "Test Assertions (fixture.test.ts)"
        A1["expect(DS.colors.get('surface'))"]
        A2["expect(DS.typography.get('display-lg'))"]
    end

    DS --> A1
    DS --> A2
```
Sources: [packages/cli/src/linter/fixture.test.ts:21-50](), [packages/cli/src/linter/index.test.ts:58-81]()

### CI Smoke Test Pipeline
This diagram maps the CI workflow steps to the physical files and artifacts they validate.

```mermaid
graph LR
    subgraph "Source"
        SRC["packages/cli/src/"]
    end

    subgraph "Build Artifacts"
        DIST["packages/cli/dist/index.js"]
        TGZ["google-design.md-x.y.z.tgz"]
    end

    subgraph "Verification Commands"
        NODE["node index.js lint"]
        NPX["npx design.md lint"]
        API["import('@google/design.md/linter')"]
    end

    SRC -->|"bun run build"| DIST
    DIST -->|"npm pack"| TGZ
    DIST --> NODE
    TGZ --> NPX
    TGZ --> API
```
Sources: [.github/workflows/test.yml:39-57](), [packages/cli/package.json:25-38]()

---

