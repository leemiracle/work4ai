<!-- source: DeepWiki mcp.deepwiki.com · repo lightpanda-io/browser · page 9 Testing · fetched 2026-11-19 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [src/agent/Trace.zig](src/agent/Trace.zig)
- [src/sys/net.zig](src/sys/net.zig)
- [src/test_runner.zig](src/test_runner.zig)

</details>



This page provides a high-level overview of the testing infrastructure and test suites for the Lightpanda browser. It outlines the major testing categories, execution flows, and coordination with CI/CD pipelines, and links to detailed child pages covering the test runner internals, Web Platform Tests (WPT), and unit/integration tests.

For detailed system-specific testing details, see the child pages:  
- [Test Infrastructure](#9.1) — Test runner (`src/test_runner.zig`), `testing.zig` harness, `TestHTTPServer` / `TestWSServer`, and HTML fixture organization under `src/browser/tests`.  
- [Web Platform Tests](#9.2) — WPT integration, the `wpt_extensions` build flag, test execution and results reporting workflow.  
- [Unit and Integration Tests](#9.3) — Zig unit tests, HTML page tests, end-to-end tests using Puppeteer and Playwright, agent regression suites, and performance benchmarks.

## Test Suite Overview

The Lightpanda browser testing is organized into four main categories, each serving distinct validation goals:

| Test Category           | Purpose                       | Technology                        | Execution Frequency          |
|------------------------|------------------------------|---------------------------------|-----------------------------|
| Zig Unit Tests          | Core component validation     | Zig built-in test framework      | Every commit (PR/main)       |
| Web Platform Tests (WPT)| Web standards compliance      | WPT suite + custom runner        | Nightly schedule            |
| End-to-End Tests        | Protocol and automation APIs  | Puppeteer, Playwright, Go        | Every commit (PR/main)       |
| Performance Benchmarks  | Memory and duration regressions| hyperfine, cgroup v2             | Every commit to main         |

```mermaid
%% Test Suite Categories and Validation Targets
graph TB
    subgraph "Test Categories"
        UnitTests["Zig Unit Tests\n`zig build test`"]
        WPT["Web Platform Tests\nWPT runner + Lightpanda"]
        E2E["End-to-End Tests\nPuppeteer/Playwright"]
        PerfBench["Performance Benchmarks\nhyperfine + cgroup"]
        Formatting["Code Formatting\n`zig fmt --check`"]
    end

    subgraph "Validation Targets"
        CoreLogic["Core Browser Logic\nDOM, Events, JS Bridge"]
        Standards["W3C Standards\nCompliance"]
        CDPProtocol["CDP Protocol\nAutomation API"]
        Performance["Memory & Duration\nRegression"]
        CodeStyle["Code Style\nConsistency"]
    end

    UnitTests --> CoreLogic
    WPT --> Standards
    E2E --> CDPProtocol
    PerfBench --> Performance
    Formatting --> CodeStyle
```

**Test Suite Organization and Targets**

Sources: [src/test_runner.zig:1-61](), [AGENTS.md:7-23](), [.github/workflows/zig-test.yml:1-50]()

## CI/CD Integration Overview

Testing is tightly integrated into GitHub Actions workflows with different triggers and execution environments, enabling parallel and coordinated test runs across multiple platforms and configurations.

```mermaid
%% CI/CD Workflow Triggers and Runners
graph LR
    subgraph "Trigger Events"
        Push["git push\n(main branch)"]
        PR["Pull Request\nopened/sync"]
        Schedule["Cron Schedule\nNightly"]
        Manual["Manual Trigger\n`workflow_dispatch`"]
    end

    subgraph "GitHub Actions Workflows"
        ZigTest["`zig-test.yml`\nUbuntu 15min max"]
        E2ETest["`e2e-test.yml`\nUbuntu + Self-hosted"]
        WPTTest["`wpt.yml`\nSelf-hosted 600min max"]
        Nightly["`nightly.yml`\nMulti-platform 20min"]
        E2EIntegration["`e2e-integration-test.yml`\nUbuntu 15min"]
    end

    subgraph "Execution Environments"
        UbuntuRunners["GitHub Ubuntu Runners\n`ubuntu-latest`"]
        SelfHosted["Self-Hosted Runner\n`lpd-wpt-aws`"]
        MultiPlatform["Multi-Platform Runners\nLinux/macOS x64/ARM"]
    end

    Push --> ZigTest
    Push --> E2ETest
    PR --> ZigTest
    PR --> E2ETest
    Schedule --> WPTTest
    Schedule --> Nightly
    Schedule --> E2EIntegration
    Manual --> ZigTest
    Manual --> E2ETest
    Manual --> WPTTest
    Manual --> Nightly

    ZigTest --> UbuntuRunners
    E2ETest --> UbuntuRunners
    WPTTest --> SelfHosted
    Nightly --> MultiPlatform
    E2EIntegration --> UbuntuRunners
```

**CI/CD Testing Workflows and Execution Environments**

Sources: [.github/workflows/zig-test.yml:10-34](), [.github/workflows/wpt.yml:11-16](), [.github/workflows/e2e-test.yml:10-35](), [.github/workflows/nightly.yml:12-20]()

### Workflow Coordination Examples

- The **Web Platform Tests** workflow downloads compiled release binaries and Go runner artifacts to execute the suite against the Lightpanda browser, then formats and sends detailed reports to Slack for regression tracking.  
- The **End-to-End Tests** workflow uses Puppeteer/Playwright against a running `lightpanda serve` server, testing CDP API coverage, proxy auth scenarios, and Web Bot Auth.

Sources: [.github/workflows/wpt.yml:19-136,159-198](), [.github/workflows/e2e-test.yml:88-148]()

## Test Execution Architecture

Different test categories execute through distinct interfaces and test drivers that interact with the Lightpanda browser in specialized ways.

```mermaid
%% Test Execution Interfaces and Runners
graph TB
    subgraph "Test Executors"
        ZigRunner["Zig Test Runner\n`src/test_runner.zig`"]
        WPTRunner["Web Platform Test Runner\nGo binary (`wptrunner`)"]
        PuppeteerRunner["Puppeteer/Playwright\nNode.js scripts"]
        HyperfineRunner["hyperfine Benchmark Runner\nCLI Tool"]
    end

    subgraph "Browser Interfaces"
        DirectExec["Direct Execution\nZig Test Framework"]
        CDPInterface["CDP Protocol Interface\nWebSocket on `lightpanda serve`"]
        FetchMode["Fetch Mode\n`lightpanda fetch --dump` command"]
    end

    subgraph "Browser Binary"
        LightpandaBin["Lightpanda Browser\nCompiled binary"]
    end

    ZigRunner --> DirectExec
    WPTRunner --> CDPInterface
    PuppeteerRunner --> CDPInterface
    HyperfineRunner --> FetchMode

    DirectExec --> LightpandaBin
    CDPInterface --> LightpandaBin
    FetchMode --> LightpandaBin
```

**Test Execution Interfaces and Components**

Sources: [src/test_runner.zig:33-61](), [.github/workflows/wpt.yml:118-122](), [.github/workflows/e2e-test.yml:89-92]()

## Testing Categories Detail

### Zig Unit Tests

- Implemented using Zig's native test framework with a custom test runner (`src/test_runner.zig`) that handles filtering, subtests, memory leak detection via a `TrackingAllocator`, and output formatting.  
- Supports per-test arena allocation to isolate test state and enable memory leak detection on debug builds.  
- Tests run individually or in parallel shards to minimize test execution time and avoid cross-test state pollution.

Sources: [src/test_runner.zig:19-189](), [AGENTS.md:11-23]()

### Web Platform Tests (WPT)

- Integrates WPT, the authoritative web standards compatibility test suite, with Lightpanda through a Go-based `wptrunner`.  
- Extended with a `wpt_extensions` flag enabling browser-specific features.  
- Runs as a separate workflow with results collection, JSON reporting, and regression alerts.  
- Uses self-hosted runners due to test suite scale and runtime requirements.

Sources: [.github/workflows/wpt.yml:1-136]()

### End-to-End Tests

- Employ Puppeteer and Playwright to automate the CDP protocol server exposed by `lightpanda serve`.  
- Validate user input simulation, navigation, proxy authorization, and web bot auth mechanisms.  
- Tests run on Ubuntu GitHub runners and self-hosted machines for speed and isolation.  
- Includes stress and edge-case scenarios on authentication and input handling.

Sources: [.github/workflows/e2e-test.yml:87-148]()

### Performance Benchmarks

- Measures memory usage (peak and resident set size) and test duration using tools like `hyperfine` and Linux cgroup v2 statistics.  
- Enforces hard upper bounds on these metrics in CI to catch regressions early.  
- Benchmarks run on stable, self-hosted infrastructure to avoid flakiness.

Sources: [.github/workflows/e2e-test.yml:220-230]()

## Test Infrastructure Components

### Custom Test Runner

- Located in `src/test_runner.zig`, it initializes allocators, manages environment variables, and selects which tests to run based on filters and claims files.  
- Tracks memory leaks aggressively by resetting test arenas and using a monitoring allocator.  
- Supports running subtests and integrates setup/teardown hooks.  
- Prints formatted results and summarizes passes, fails, skips, leaks, and duration.

### HTTP/WS Test Servers

- The `TestHTTPServer` and `TestWSServer` are lightweight Zig servers used by internal tests requiring HTTP and WebSocket interactions, including WPT-style path handling and content serving with correct MIME types.  
- These servers support ephemeral ports and preserve the tests’ isolation.

### Telemetry Considerations

- All test workflows explicitly disable telemetry submission to avoid polluting analytics with transient CI activity.

Sources: [src/test_runner.zig:22-69](), [src/TestHTTPServer.zig:22-128](), [.github/workflows/wpt.yml:1-10](), [.github/workflows/e2e-test.yml:1-10]()

---

This page introduces the core testing concepts and infrastructure of Lightpanda. For deep dives into each testing aspect, refer to the respective child pages linked at the top.

Sources:  
[src/test_runner.zig:1-189](), [src/TestHTTPServer.zig:22-128](), [.github/workflows/wpt.yml:1-160](), [.github/workflows/e2e-test.yml:1-230](), [AGENTS.md:7-23]()

---

