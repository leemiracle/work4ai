<!-- source: DeepWiki mcp.deepwiki.com · repo woocommerce/woocommerce · page 7 Testing Framework · fetched 2026-11-17 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/woocommerce/.wp-env.json](plugins/woocommerce/.wp-env.json)
- [plugins/woocommerce/changelog/enable-product-object-caching-new-installs](plugins/woocommerce/changelog/enable-product-object-caching-new-installs)
- [plugins/woocommerce/changelog/fix-rsmapgj-338](plugins/woocommerce/changelog/fix-rsmapgj-338)
- [plugins/woocommerce/changelog/pr-64374](plugins/woocommerce/changelog/pr-64374)
- [plugins/woocommerce/includes/admin/settings/class-wc-settings-products.php](plugins/woocommerce/includes/admin/settings/class-wc-settings-products.php)
- [plugins/woocommerce/includes/class-wc-download-handler.php](plugins/woocommerce/includes/class-wc-download-handler.php)
- [plugins/woocommerce/includes/wc-term-functions.php](plugins/woocommerce/includes/wc-term-functions.php)
- [plugins/woocommerce/src/Internal/Settings/OptionSanitizer.php](plugins/woocommerce/src/Internal/Settings/OptionSanitizer.php)
- [plugins/woocommerce/tests/e2e-pw/bin/test-env-setup.sh](plugins/woocommerce/tests/e2e-pw/bin/test-env-setup.sh)
- [plugins/woocommerce/tests/e2e-pw/fixtures/site.setup.ts](plugins/woocommerce/tests/e2e-pw/fixtures/site.setup.ts)
- [plugins/woocommerce/tests/legacy/bootstrap.php](plugins/woocommerce/tests/legacy/bootstrap.php)
- [plugins/woocommerce/tests/legacy/unit-tests/rest-api/Helpers/OrderHelper.php](plugins/woocommerce/tests/legacy/unit-tests/rest-api/Helpers/OrderHelper.php)
- [plugins/woocommerce/tests/legacy/unit-tests/woocommerce-admin/install.php](plugins/woocommerce/tests/legacy/unit-tests/woocommerce-admin/install.php)
- [plugins/woocommerce/tests/php/helpers/HPOSToggleTrait.php](plugins/woocommerce/tests/php/helpers/HPOSToggleTrait.php)
- [plugins/woocommerce/tests/php/includes/abstracts/class-wc-abstract-product-test.php](plugins/woocommerce/tests/php/includes/abstracts/class-wc-abstract-product-test.php)
- [plugins/woocommerce/tests/php/includes/class-wc-download-handler-tests.php](plugins/woocommerce/tests/php/includes/class-wc-download-handler-tests.php)
- [plugins/woocommerce/tests/php/includes/data-stores/class-wc-product-data-store-cpt-test.php](plugins/woocommerce/tests/php/includes/data-stores/class-wc-product-data-store-cpt-test.php)
- [plugins/woocommerce/tests/php/includes/settings/class-wc-settings-products-test.php](plugins/woocommerce/tests/php/includes/settings/class-wc-settings-products-test.php)
- [plugins/woocommerce/tests/php/includes/wc-term-functions-tests.php](plugins/woocommerce/tests/php/includes/wc-term-functions-tests.php)

</details>



This document provides a high-level overview of the comprehensive testing infrastructure in the WooCommerce monorepo. It encompasses various test types including PHP and JavaScript unit tests, end-to-end (E2E) tests, REST API validation, and performance tests. The framework supports both local development workflows and automated execution in continuous integration (CI) environments, ensuring robustness and quality across the WooCommerce platform.

For detailed information on the related CI/CD pipeline and test execution automation, refer to [CI/CD Pipeline](#8).

---

## Purpose and Scope

The WooCommerce testing framework is designed to cover multiple testing layers and environments:

- **Unit Testing** of PHP and JavaScript codebases using PHPUnit and Jest, respectively.
- **End-to-End Testing**, mimicking real user flows, using Playwright with sharded and parallel execution capabilities.
- **API Testing** focused on comprehensive REST API endpoint validation.
- **Performance Testing** combining load tests with K6 and frontend metrics collection using Playwright.
- **Test Environment Management** through Docker-powered WordPress installations using `wp-env`.

This multi-faceted approach guarantees consistent quality and operational correctness across different layers of the system, from low-level components to full integration scenarios.

---

## Overview of Testing Infrastructure

The testing system is layered and modular, enabling targeted testing on relevant components and integration points while facilitating parallel execution and environment flexibility.

```mermaid
graph TB
    subgraph "Test Types"
        PHP_UNIT["PHPUnit<br/>phpunit.xml"]
        JS_UNIT["Jest<br/>jest.config.js"]
        E2E["Playwright E2E<br/>playwright.config.ts"]
        API["REST API Tests<br/>@woocommerce/api-core-tests"]
        PERF["Performance Testing<br/>K6 & Metrics"]
    end

    subgraph "Test Environment"
        WP_ENV["wp-env Docker Environment<br/>defined in .wp-env.json"]
        DOCKER["Docker Containers with WordPress & MySQL"]
        TEST_CONFIG["Env Configurations<br/>PHP/WP versions, Feature Flags"]
    end

    subgraph "Test Execution"
        LOCAL["Local Runs<br/>npm/pnpm scripts"]
        CI["CI Pipeline<br/>GitHub Actions"]
        SHARDING["Test Sharding & Parallel Workers"]
    end

    subgraph "Test Artifacts"
        RESULTS["Test Results Directory"]
        COVERAGE["Coverage Reports"]
        ALLURE["Allure Test Reports<br/>E2E/API"]
    end

    PHP_UNIT --> WP_ENV
    JS_UNIT --> LOCAL
    E2E --> WP_ENV
    API --> WP_ENV
    PERF --> WP_ENV

    WP_ENV --> DOCKER
    DOCKER --> TEST_CONFIG

    LOCAL --> RESULTS
    CI --> SHARDING
    SHARDING --> RESULTS

    PHP_UNIT --> COVERAGE
    E2E --> ALLURE
    API --> ALLURE
```

**Test Execution Flow**

```mermaid
graph LR
    DEV["Developer"] --> CMD["pnpm test:* commands"]
    CMD --> ENV_CHECK{"Is wp-env running?"}
    ENV_CHECK -->|No| START_ENV["Start wp-env environment"]
    ENV_CHECK -->|Yes| RUN_TESTS["Execute tests"]

    START_ENV --> RUN_TESTS

    RUN_TESTS --> PHP["Run PHPUnit tests"]
    RUN_TESTS --> JS["Run Jest tests"]
    RUN_TESTS --> PW["Run Playwright E2E tests"]

    PHP --> PHP_RESULTS["PHP Test Results"]
    JS --> JS_RESULTS["JS Test Results"]
    PW --> PW_RESULTS["Playwright Test Results"]

    PHP_RESULTS --> REPORT["Test Report"]
    JS_RESULTS --> REPORT
    PW_RESULTS --> REPORT
```

Sources: [plugins/woocommerce/package.json:1-99](), [plugins/woocommerce/tests/legacy/bootstrap.php:1-180](), [plugins/woocommerce/tests/e2e-pw/bin/test-env-setup.sh:1-60]()

---

## Test Scripts and Commands

The WooCommerce monorepo provides a hierarchical set of test scripts:

### Root-Level

At the root, tests can be run across all packages:

```bash
pnpm test      # Run tests in all packages
pnpm lint      # Run linting on all packages
```

### WooCommerce Core Plugin Tests

Key commands include:

| Command                | Description                                   | Notes                                |
|------------------------|-----------------------------------------------|------------------------------------|
| `pnpm test:php`        | Run PHP unit tests locally                     | Uses `phpunit.xml`                  |
| `pnpm test:php:env`    | Run PHP tests inside wp-env (Docker)           | Executes via Docker container       |
| `pnpm test:php:watch`  | Watch PHP tests with auto-rebuild              | Uses `phpunit-watcher`              |
| `pnpm test:e2e`        | Run E2E tests with Playwright                   | Uses default environment config     |
| `pnpm test:api`        | Run REST API tests                              | Executes Playwright API tests       |
| `pnpm test:perf`       | Run K6 performance tests                        | Requires setup                      |
| `pnpm test:metrics`    | Run Playwright-based frontend metrics tests    | Collects performance benchmarks    |

Environment-specific variants can target different WordPress or feature flag states:

```bash
pnpm test:e2e:with-env default-wpcom        # Run E2E tests with WP.COM setup
pnpm test:e2e:with-env gutenberg-stable     # Run E2E tests with Gutenberg Stable
pnpm test:e2e:with-env default-hpos-disabled # Run E2E tests with HPOS off
```

Sources: [plugins/woocommerce/package.json:56-90](), [plugins/woocommerce/.wp-env.json:1-41]()

---

## PHPUnit for PHP Unit Testing

PHP unit tests are implemented using PHPUnit with a well-defined bootstrap and legacy support.

### Structure and Organization

- **Modern tests**: Located under `tests/php/src/` following PSR-4 conventions with namespace `Automattic\WooCommerce\Tests\`.
- **Legacy tests**: Under `tests/legacy/unit-tests/` for backward compatibility.
- Common bootstrap logic is found in `tests/legacy/bootstrap.php`.

### Execution Options

Tests can run:

- Directly via PHPUnit locally with `pnpm test:php`
- Within the WordPress Docker environment using `pnpm test:php:env`
- With HPOS (High-Performance Order Storage) toggled on/off via environment variables

### Configuration

The PHPUnit XML file configures suites and environments.

### Environment Variables Affecting Tests

- `DISABLE_HPOS=1`: disables HPOS for certain test runs
- `USE_WP_ENV=1`: forces execution inside wp-env Docker container

Sources: [plugins/woocommerce/tests/legacy/bootstrap.php:1-180](), [plugins/woocommerce/package.json:78-90]()

---

## JavaScript Unit Testing with Jest

JavaScript and TypeScript code is tested with Jest, focusing on components (including React) and utilities.

### Setup

- Each JS package contains its own `jest.config.js` or configuration keyed in `package.json`.
- The monorepo uses `pnpm` workspaces to run tests per package or globally.

### Libraries for Testing Components

- Testing utilities include `@testing-library/react`, `@testing-library/jest-dom`, and `@testing-library/user-event`.

### Running Tests

You can execute JS tests by:

```bash
pnpm test                        # Run all JS tests in all packages
pnpm --filter @woocommerce/components test    # Run specific package tests
pnpm --filter @woocommerce/components test:watch  # Watch mode
```

### Test Environments

- `jsdom` is the default environment for DOM-based tests.
- `node` environment for pure logic tests.

Sources: [pnpm-lock.yaml:200-280](), [package.json:20-25]()

---

## End-to-End Testing with Playwright

E2E tests simulate real user interactions across browsers and WordPress configurations.

### Organization

E2E tests reside in `plugins/woocommerce/tests/e2e-pw/`:

- `tests/merchant/` - admin scenarios
- `tests/shopper/` - frontend customer flows
- `tests/api-tests/` - REST API validation
- `fixtures/` and `utils/` for test setup

### Configuration and Projects

The main test config is `playwright.config.ts` with projects for:

- `e2e` (default)
- `e2e-hpos-disabled`
- `api`
- `legacy-mini-cart`

### Environment Setup

The test environment is managed by the `run-tests-with-env.sh` script which:

- Boots `wp-env` (Docker-based WordPress + MySQL)
- Installs themes/plugins and runs setup scripts

### Sharding and Parallelism

E2E tests can run sharded with the `--shard=X/Y` and `--workers N` flags enabling spreading tests to parallel runners.

### Dependencies

Playwright and reporting dependencies include:

| Package                    | Purpose                      |
|----------------------------|------------------------------|
| `@playwright/test`          | Core E2E test runner         |
| `@wordpress/e2e-test-utils-playwright` | WP-specific helpers    |
| `@woocommerce/e2e-utils-playwright`  | WooCommerce utilities   |
| `allure-playwright`         | Allure report integration   |
| `playwright-ctrf-json-reporter` | JSON reporting             |

Sources: [plugins/woocommerce/package.json:60-72](), [plugins/woocommerce/package.json:884-909](), [plugins/woocommerce/tests/e2e-pw/bin/test-env-setup.sh:1-59]()

---

## API Testing

REST API tests validate WooCommerce REST API endpoints using Playwright’s API testing features.

### Test Layout

- Located inside the E2E directory under `tests/api-tests/`.
- Cover orders, products, customers, and related endpoints.
- Use helper utilities from `@woocommerce/api-core-tests`.

### Execution

Run via:

```bash
pnpm test:api        # Standard API tests with 4 parallel workers
pnpm test:api:hpos-off  # HPOS disabled
```

The API tests are executed with `--project=api` in Playwright.

### Reporting and Coverage

API tests generate Allure reports and store test artifacts.

Sources: [plugins/woocommerce/package.json:54-59,516-548]()

---

## Test Environment and Tooling with wp-env

`wp-env` manages WordPress test environments inside Docker.

### Configuration

Defined in `.wp-env.json`:

- Core WordPress version to install
- PHP version (e.g., 8.1)
- Active plugins and themes for the test environment
- Scripts to run after environment start/clean (`test-env-setup.sh`)

### Lifecycle Commands

```bash
pnpm env:start        # Start environment
pnpm env:stop         # Stop environment
pnpm env:restart      # Rebuild environment
pnpm env:destroy      # Destroy environment
```

### Docker Components

```mermaid
graph TB
    WP_ENV["wp-env CLI"]

    subgraph Docker Containers
        WP_CONTAINER["WordPress Container<br/>nginx + PHP"]
        DB_CONTAINER["MySQL Container"]
        TESTS_CLI["tests-cli Container<br/>WP-CLI, PHPUnit"]
    end

    subgraph Volumes
        WP_CONTENT["wp-content Plugins & Themes"]
        DB_DATA["MySQL Data Volume"]
    end

    WP_ENV --> WP_CONTAINER
    WP_ENV --> DB_CONTAINER
    WP_ENV --> TESTS_CLI

    WP_CONTAINER --> WP_CONTENT
    DB_CONTAINER --> DB_DATA
```

### Test Execution Inside wp-env

Tests execute in containers ensuring environment consistency:

```bash
wp-env run tests-cli vendor/bin/phpunit -c phpunit.xml
```

Sources: [plugins/woocommerce/.wp-env.json:1-41](), [plugins/woocommerce/package.json:27-37](), [plugins/woocommerce/tests/e2e-pw/bin/test-env-setup.sh:1-59]()

---

## Performance Testing

Combines load testing with K6 and frontend metrics collection with Playwright.

### K6 Load Testing

- Load and stress tests written in JS, run with the K6 tool.
- Located in `tests/performance/`.
- Commands include:

```bash
pnpm test:perf       # Run performance tests
pnpm test:perf:ci-setup  # Prepare CI environment for tests
```

### Metrics Tests

Playwright collects performance and Web Vitals metrics:

```bash
pnpm test:metrics       # Run locally
pnpm test:metrics:ci    # In CI environment
```

### CI Integration

Performance tests are optionally run in the CI matrix with requirements to measure regressions.

Sources: [plugins/woocommerce/package.json:75-82,645-662]()

---

## Test Reporting and Artifacts

### Report Types and Locations

| Test Type         | Output Path(s)                      | Description                     |
|-------------------|-----------------------------------|--------------------------------|
| E2E Core & API    | `tests/e2e-pw/test-results/`      | Screenshots, traces, videos    |
| Blocks E2E        | `client/blocks/tests/e2e/artifacts/test-results/` | Block-related E2E artifacts    |
| Metrics           | `../../tools/compare-perf/artifacts/` | Performance benchmark data      |
| Allure Reports    | `allure-results/`, `allure-report/` | Rich interactive reports        |

### Allure Reporting

- E2E and API tests generate Allure JSON artifacts.
- Use `allure-commandline` to generate and open reports locally.

### Artifact Flow

```mermaid
graph TB
    TESTS["Test Execution"]

    subgraph Artifacts
        SCREENSHOTS["Screenshots (.png)"]
        VIDEOS["Videos (.webm)"]
        TRACES["Traces (.zip)"]
        LOGS["Test Logs"]
        ALLURE["Allure Reports (JSON)"]
        COVERAGE["Code Coverage (.phpunit.result.cache)"]
    end

    subgraph Storage
        LOCAL["Local FileSystem"]
        BLOB["CI Artifact Storage (Azure blob)"]
        DASHBOARD["Allure Server/Dashboard"]
    end

    TESTS --> SCREENSHOTS
    TESTS --> VIDEOS
    TESTS --> TRACES
    TESTS --> LOGS
    TESTS --> ALLURE
    TESTS --> COVERAGE

    SCREENSHOTS --> LOCAL
    VIDEOS --> LOCAL
    TRACES --> LOCAL
    LOGS --> LOCAL
    ALLURE --> LOCAL
    COVERAGE --> LOCAL

    LOCAL --> BLOB
    BLOB --> DASHBOARD
```

Sources: [plugins/woocommerce/package.json:288-293](), [plugins/woocommerce/.gitignore:79-94]()

---

## Test Sharding and Parallel Execution

To accelerate test execution, especially in CI, tests are sharded across multiple workers.

### Sharding Examples

**Core E2E tests** shard into 6 parts:

```json
"shardingArguments": [
  "--shard=1/6",
  "--shard=2/6",
  "--shard=3/6",
  "--shard=4/6",
  "--shard=5/6",
  "--shard=6/6"
]
```

**Blocks E2E tests** shard into 10 parts similarly.

### Worker Counts

| Test Type      | Parallel Workers | Detail                   |
|----------------|------------------|--------------------------|
| API Tests      | 4                | Executes endpoint parallelism |
| E2E Tests      | Variable         | Based on shards           |
| PHP Unit Tests | 1 (sequential)   | Executes in one process   |

### Shard Execution Flow

```mermaid
graph LR
    SUITE["Test Suite"] --> SPLIT["Split into shards"]

    SPLIT --> S1["Shard 1/6"]
    SPLIT --> S2["Shard 2/6"]
    SPLIT --> S3["Shard 3/6"]
    SPLIT --> SN["Shard N/6"]

    S1 --> W1["Worker 1"]
    S2 --> W2["Worker 2"]
    S3 --> W3["Worker 3"]
    SN --> WN["Worker N"]

    W1 --> R1["Results 1"]
    W2 --> R2["Results 2"]
    W3 --> R3["Results 3"]
    WN --> RN["Results N"]

    R1 --> MERGE["Merge Results"]
    R2 --> MERGE
    R3 --> MERGE
    RN --> MERGE

    MERGE --> FINAL["Final Test Report"]
```

Sources: [plugins/woocommerce/package.json:257-263]()

---

## CI Integration and Test Matrix Generation

The testing framework is tightly integrated with GitHub Actions for automated test runs.

```mermaid
graph TB
    PR["Pull Request"] --> FILES["Changed Files"]
    FILES --> FILTER["Path Filters"]

    FILTER --> PHP_CHANGED{"PHP files changed?"}
    FILTER --> JS_CHANGED{"JS files changed?"}
    FILTER --> TEST_CHANGED{"Test files changed?"}

    PHP_CHANGED -->|Yes| PHP_TESTS["Run PHPUnit tests"]
    JS_CHANGED -->|Yes| JS_TESTS["Run Jest tests"]
    TEST_CHANGED -->|Yes| E2E_TESTS["Run E2E tests with sharding"]

    PHP_TESTS & JS_TESTS & E2E_TESTS --> MATRIX["Generate Test Matrix"]
    MATRIX --> RUN["Execute test jobs in parallel"]
    RUN --> AGGREGATE["Aggregate Test Results"]
```

Tests run across multiple versions of PHP and WordPress and different feature flag combinations (HPOS on/off, object cache on/off).

Sources: Diagram from architecture overview, [plugins/woocommerce/package.json:122-644]()

---

## Code Quality Tools

Beyond tests, code quality and static analysis tools are used:

### PHPStan

- Static analysis for PHP with level 8 strictness.
- Baseline configuration to suppress legacy warnings.

```bash
pnpm phpstan            # Run analysis
pnpm phpstan:baseline   # Create baseline suppressions
```

### PHPCS

- WordPress coding standards with WooCommerce-specific rules.
- Supports lint fixing and checking changed files only.

```bash
pnpm lint:php
pnpm lint:php:fix
pnpm lint:php:changes
```

### ESLint for JS/TS

- Lints JavaScript and TypeScript with auto-fixing.

```bash
pnpm lint:lang:js
```

Sources: [plugins/woocommerce/package.json:39-51](), [plugins/woocommerce/composer.json:160-165]()

---

## Test Development Best Practices

- Test files mirror source structure to ease navigation.
- Use consistent naming conventions for test classes, files, and methods.
- Maintain test isolation with setup/teardown hooks (`setUp`/`tearDown` in PHP, `beforeEach`/`afterEach` in JS).
- Mock external dependencies and use fixtures for repeatability.

Example PHP setup:

```php
protected function setUp(): void {
    parent::setUp();
    // Additional setup...
}

protected function tearDown(): void {
    // Cleanup...
    parent::tearDown();
}
```

Example JS setup:

```javascript
beforeEach(() => {
    // Setup before each test
});

afterEach(() => {
    // Cleanup after each test
});
```

---

## Summary

The WooCommerce testing framework integrates multiple layers and tools to provide robust coverage:

- **PHPUnit** covers the PHP backend, including legacy and modern code.
- **Jest** ensures unit testing for JavaScript and React components.
- **Playwright** supports end-to-end integration and API tests with sharded execution.
- **K6 and Playwright Metrics** enable performance and load testing.
- **wp-env** delivers consistent, containerized test environments.
- **GitHub Actions** orchestrate CI execution, test matrix generation, and reporting.
- **Allure** provides rich, visual test reports and result artifacts.

This infrastructure helps WooCommerce maintain a high standard of code quality, stability, and performance across its complex ecosystem.

---

### Child Pages for Details

- [Testing Architecture and Test Types](#7.1) — Organization, test categories, naming conventions  
- [E2E Testing with Playwright](#7.2) — E2E setup, page objects, sharding  
- [Unit Testing (PHP and JavaScript)](#7.3) — PHPUnit and Jest details, mocks, and coverage  
- [API Testing](#7.4) — REST API tests and validation  
- [Test Environment and Tooling](#7.5) — wp-env, Docker, database management, local workflows  

---

Sources:  
`plugins/woocommerce/package.json:1-99`(),  
`plugins/woocommerce/tests/legacy/bootstrap.php:1-180`(),  
`plugins/woocommerce/tests/e2e-pw/bin/test-env-setup.sh:1-59`(),  
`plugins/woocommerce/.wp-env.json:1-41`(),  
`plugins/woocommerce/tests/legacy/unit-tests/rest-api/Helpers/OrderHelper.php:1-200`(),  
`plugins/woocommerce/tests/php/helpers/HPOSToggleTrait.php:1-88`()

---

