<!-- source: DeepWiki mcp.deepwiki.com · repo linshenkx/prompt-optimizer · page 6 Testing Infrastructure · fetched 2026-11-19 -->

# 6. Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [packages/desktop/package.json](packages/desktop/package.json)
- [packages/extension/public/html-preview.html](packages/extension/public/html-preview.html)
- [packages/extension/public/manifest.json](packages/extension/public/manifest.json)
- [packages/extension/src/main.ts](packages/extension/src/main.ts)
- [packages/ui/src/stores/session/sessionPersistence.ts](packages/ui/src/stores/session/sessionPersistence.ts)
- [packages/ui/tests/e2e/pro-multi-context-actions.e2e.spec.ts](packages/ui/tests/e2e/pro-multi-context-actions.e2e.spec.ts)
- [packages/ui/tests/unit/components/HtmlPreview.spec.ts](packages/ui/tests/unit/components/HtmlPreview.spec.ts)
- [packages/ui/tests/unit/e2e/vcrAutoReplay.spec.ts](packages/ui/tests/unit/e2e/vcrAutoReplay.spec.ts)
- [playwright.config.ts](playwright.config.ts)
- [playwright.extension.config.ts](playwright.extension.config.ts)
- [releases/v2.10.1.en.md](releases/v2.10.1.en.md)
- [releases/v2.10.1.zh-CN.md](releases/v2.10.1.zh-CN.md)
- [releases/v2.11.10.en.md](releases/v2.11.10.en.md)
- [releases/v2.11.10.zh-CN.md](releases/v2.11.10.zh-CN.md)
- [releases/v2.12.0.en.md](releases/v2.12.0.en.md)
- [releases/v2.12.0.zh-CN.md](releases/v2.12.0.zh-CN.md)
- [releases/v2.13.0.en.md](releases/v2.13.0.en.md)
- [releases/v2.13.0.zh-CN.md](releases/v2.13.0.zh-CN.md)
- [scripts/package-scripts.test.mjs](scripts/package-scripts.test.mjs)
- [scripts/run-e2e-group.js](scripts/run-e2e-group.js)
- [scripts/run-e2e-record.js](scripts/run-e2e-record.js)
- [tests/e2e/fixtures/vcr/analysis-basic-user-spec-ts/对比评估在工作区内容变更后应保留并标记为过期.json](tests/e2e/fixtures/vcr/analysis-basic-user-spec-ts/对比评估在工作区内容变更后应保留并标记为过期.json)
- [tests/e2e/fixtures/vcr/optimize-pro-multi-spec-ts/自动选择最新消息并优化-生成优化结果.json](tests/e2e/fixtures/vcr/optimize-pro-multi-spec-ts/自动选择最新消息并优化-生成优化结果.json)
- [tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/先优化-再在对比模式下测试-原始-优化结果都非空.json](tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/先优化-再在对比模式下测试-原始-优化结果都非空.json)
- [tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/对比评估详情会显示-structured-compare-产物-并可通过智能改写生成新版本.json](tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/对比评估详情会显示-structured-compare-产物-并可通过智能改写生成新版本.json)
- [tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/测试后可触发单结果评估与对比评估.json](tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/测试后可触发单结果评估与对比评估.json)
- [tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/测试文本清空后旧评估仍可查看且-result-compare-都不能重跑.json](tests/e2e/fixtures/vcr/test-basic-system-compare-test-spec-ts/测试文本清空后旧评估仍可查看且-result-compare-都不能重跑.json)
- [tests/e2e/fixtures/vcr/test-basic-user-test-spec-ts/优化后直接测试-原始-优化结果都非空.json](tests/e2e/fixtures/vcr/test-basic-user-test-spec-ts/优化后直接测试-原始-优化结果都非空.json)
- [tests/e2e/helpers/evaluation.ts](tests/e2e/helpers/evaluation.ts)
- [tests/e2e/helpers/optimize.ts](tests/e2e/helpers/optimize.ts)
- [tests/e2e/helpers/vcr.ts](tests/e2e/helpers/vcr.ts)
- [tests/e2e/test/basic-system-compare-test.spec.ts](tests/e2e/test/basic-system-compare-test.spec.ts)
- [tests/e2e/test/basic-user-test.spec.ts](tests/e2e/test/basic-user-test.spec.ts)
- [tests/e2e/test/image-image2image-generate.spec.ts](tests/e2e/test/image-image2image-generate.spec.ts)

</details>





The testing infrastructure provides automated quality gates that intercept UI errors, enable deterministic LLM testing through VCR (Video Cassette Recorder) fixtures [packages/core/tests/utils/vcr.ts:1-12](), and enforce pre-commit/CI validation. The primary goal is to prevent UI errors and LLM integration regressions—which would otherwise only be discoverable through manual browser testing—from reaching production.

As a parent page, this document provides a high-level overview of the testing strategy. For detailed specifications, refer to the following child pages:
- For complete documentation on test suite structure, test commands (`test:gate`, `test:record`, `test:replay`, `test:real`), pre-commit hooks, and E2E categories (optimize, analysis/evaluation, session persistence, regression, route smoke), see [Testing Strategy and Tools](#6.1).
- For detailed information on fixture structures, MSW integration, stream simulation, UI/E2E error detection, and per-test IndexedDB isolation, see [VCR Testing System](#6.2).
- For detailed documentation on GitHub Actions workflows (`test.yml`, `release.yml`, `docker.yml`), version synchronization scripts, and CI skip rules, see [CI/CD Pipeline](#6.3).

---

## Testing Philosophy and Quality Gates

The testing system enforces a strict "fail-fast" philosophy where any unhandled exception, console error, console warning (excluding known harmless patterns), or page error automatically fails tests [tests/e2e/fixtures.ts:51-124]().

Title: Error Detection and Test Gate Architecture
```mermaid
graph TD
    subgraph CodeEntitySpace ["Code Entity Space"]
        PLAYWRIGHT_CONFIG["playwright.config.ts"]
        E2E_FIXTURES["tests/e2e/fixtures.ts"]
        TEST_GATE_CORE["pnpm test:gate:core"]
        TEST_GATE_E2E["pnpm test:gate:e2e"]
    end

    subgraph NaturalLanguageSpace ["Natural Language Space"]
        FAIL_FAST["Fail-Fast Policy"]
        ATTACHMENT["Test Failure Attachment and Logging"]
        VCR_FAILURE_DETECTION["VCR Mismatch Detection"]
        CONSOLE_ERROR_DETECTION["Console/Page Error Detection"]
    end

    E2E_FIXTURES -- "Monitors console/page errors" --> CONSOLE_ERROR_DETECTION
    E2E_FIXTURES -- "Checks VCR status" --> VCR_FAILURE_DETECTION
    CONSOLE_ERROR_DETECTION --> FAIL_FAST
    VCR_FAILURE_DETECTION --> FAIL_FAST
    FAIL_FAST --> ATTACHMENT
    TEST_GATE_CORE -- "Includes core VCR tests" --> VCR_FAILURE_DETECTION
    TEST_GATE_E2E -- "Includes E2E VCR tests" --> VCR_FAILURE_DETECTION
    PLAYWRIGHT_CONFIG -- "Configures E2E environment" --> E2E_FIXTURES
```
Sources: [tests/e2e/fixtures.ts:51-124](), [playwright.config.ts:39-134](), [package.json:45](), [package.json:48]()

This approach ensures that errors manifesting in the browser console during development are automatically caught, preventing silent failures in the UI. In E2E tests, the infrastructure uses a VCR system to ensure that any network mismatch or unexpected API response immediately halts execution [tests/e2e/fixtures.ts:90-95]().

Sources: [tests/e2e/fixtures.ts:90-95](), [packages/core/tests/utils/vcr.ts:1-12]()

---

## 6.1 Testing Strategy and Tools

The testing suite is organized into core unit/integration tests (`packages/core/tests`), component tests (`packages/ui/tests`), and end-to-end user flow tests (`tests/e2e`) [playwright.config.ts:41](). Tools like Vitest, Playwright, and MSW (Mock Service Worker) are coordinated via test scripts and pre-commit hooks. Test execution is grouped into fast feedback gates (`pnpm test:gate`) and extended verification suites [scripts/e2e-groups.js:5-36](). The `test:gate` command orchestrates various checks including repository-level scripts, core unit tests, UI component tests, web unit tests, and a subset of E2E tests in replay mode [package.json:49](). Specific E2E groups like `uiSmoke`, `workspaceRegression`, and `gate` are defined to categorize tests based on their scope and execution mode [scripts/e2e-groups.js:2-19]().

For details, see [Testing Strategy and Tools](#6.1).

Sources: [playwright.config.ts:41](), [scripts/e2e-groups.js:5-36](), [package.json:49](), [scripts/e2e-groups.js:2-19]()

---

## 6.2 VCR Testing System

The VCR system acts as a deterministic bridge for LLM interactions, allowing test suites to run offline without incurring API costs or network latency [packages/core/tests/utils/vcr.ts:1-10](). It supports modes such as `record`, `replay`, `auto`, and `off`, manages fixture persistence under test directories [tests/e2e/helpers/vcr.ts:1-35](), and provides stream simulation for Server-Sent Events (SSE) responses. Each E2E test runs in an isolated browser context with a unique IndexedDB name to prevent state leakage between tests [tests/e2e/fixtures.ts:38-70]().

Title: VCR Testing System Architecture
```mermaid
graph TD
    subgraph CodeEntitySpace ["Code Entity Space"]
        VCR_HELPER["tests/e2e/helpers/vcr.ts"]
        CORE_VCR["packages/core/tests/utils/vcr.ts"]
        FIXTURE_STORE["tests/e2e/fixtures/vcr/"]
        PW_CONFIG["playwright.config.ts"]
    end

    subgraph NaturalLanguageSpace ["Natural Language Space"]
        RECORD_MODE["Record Mode"]
        REPLAY_MODE["Replay Mode"]
        STREAM_SIM["SSE Stream Simulation"]
        DB_ISOLATION["Per-Test IndexedDB Isolation"]
    end

    PW_CONFIG -- "Configures VCR mode" --> REPLAY_MODE
    VCR_HELPER -- "Manages request hashing and fallback" --> REPLAY_MODE
    VCR_HELPER -- "Captures live traffic" --> RECORD_MODE
    CORE_VCR -- "Provides core deterministic stubs" --> STREAM_SIM
    FIXTURE_STORE -- "Stores JSON interaction snapshots" --> REPLAY_MODE
    PW_CONFIG -- "Injects DB name per worker/test" --> DB_ISOLATION
```
Sources: [tests/e2e/helpers/vcr.ts:1-35](), [packages/core/tests/utils/vcr.ts:1-12](), [playwright.config.ts:10-15]()

For details, see [VCR Testing System](#6.2).

Sources: [packages/core/tests/utils/vcr.ts:1-35](), [playwright.config.ts:10-15]()

---

## 6.3 CI/CD Pipeline

The CI/CD pipeline automates verification, artifact building, and publishing through GitHub Actions workflows. It handles dependency graphing between unit tests, integration gates, and release packaging, while incorporating optimizations such as documentation-only change detection to skip redundant builds [playwright.config.ts:48-49](). The `test.yml` workflow runs the `pnpm test:gate` and `pnpm test:gate:e2e` commands, ensuring that all critical tests pass before further steps [scripts/package-scripts.test.mjs:104-106](). The `release.yml` and `docker.yml` workflows manage version synchronization, artifact generation for desktop and extension platforms, and Docker image publishing, with strict rules for prerelease and stable channels [docs/project/release-channels.md:1-50]().

For details, see [CI/CD Pipeline](#6.3).

Sources: [playwright.config.ts:48-49](), [scripts/package-scripts.test.mjs:104-106](), [docs/project/release-channels.md:1-50]()

---

