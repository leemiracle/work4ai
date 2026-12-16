<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/playwright-mcp · page 6 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [playwright.config.ts](playwright.config.ts)
- [tests/fixtures.ts](tests/fixtures.ts)

</details>



The testing framework provides comprehensive infrastructure for validating both the MCP server and browser automation tools. Built on top of Playwright Test, it defines reusable fixtures for client instantiation, server management, browser context configuration, and response parsing. The framework supports multiple execution modes including local testing and Docker container testing across Chromium-based browsers.

For details on test execution strategies, `playwright.config.ts` project setups, and CI/CD integration, see [Test Execution and CI Integration](#6.2).

## Test Fixture Architecture

The testing framework extends Playwright Test's fixture system to provide MCP-specific test utilities via `tests/fixtures.ts`. The fixture hierarchy manages client lifecycle, server connections, and browser contexts across different test scenarios.

### Fixture Type System

```mermaid
graph TB
    subgraph "Code Entity Space: Type Definitions"
        TestOptions["TestOptions<br/>mcpArgs, mcpBrowser, mcpMode"]
        TestFixtures["TestFixtures<br/>client, startClient, wsEndpoint, cdpServer, server, httpsServer, mcpHeadless"]
        WorkerFixtures["WorkerFixtures<br/>_workerServers"]
        StartClient["StartClient Function<br/>(options?) => Promise<{client, stderr}>"]
    end
    
    subgraph "Code Entity Space: Runtime Fixtures"
        client["client: Client"]
        startClient["startClient: StartClient"]
        server["server: TestServer"]
        httpsServer["httpsServer: TestServer"]
        wsEndpoint["wsEndpoint: string"]
        cdpServer["cdpServer: CDPServer"]
    end
    
    TestOptions --> mcpArgs["mcpArgs"]
    TestOptions --> mcpBrowser["mcpBrowser"]
    TestOptions --> mcpMode["mcpMode"]
    
    TestFixtures --> client
    TestFixtures --> startClient
    TestFixtures --> server
    TestFixtures --> httpsServer
    TestFixtures --> wsEndpoint
    TestFixtures --> cdpServer
    
    WorkerFixtures --> workerServers["_workerServers"]
    workerServers --> server
    workerServers --> httpsServer
    
    StartClient --> startClient
```
Sources: [tests/fixtures.ts:32-65]()

### Fixture Implementation Summary

For a detailed breakdown of custom fixtures (`startClient`, `client`, `server`, `httpsServer`, `cdpServer`, `wsEndpoint`), the `TestServer` HTTP/HTTPS utility, the `toHaveResponse` matcher, and the response parsing pipeline, see [Test Infrastructure and Fixtures](#6.1).

| Fixture | Type | Scope | Code Reference |
|---------|------|-------|----------------|
| `mcpArgs` | Option | Test | [tests/fixtures.ts:70]() |
| `mcpBrowser` | Option | Test | [tests/fixtures.ts:154]() |
| `mcpMode` | Option | Test | [tests/fixtures.ts:156]() |
| `client` | Auto | Test | [tests/fixtures.ts:72-75]() |
| `startClient` | Factory | Test | [tests/fixtures.ts:77-119]() |
| `wsEndpoint` | Auto | Test | [tests/fixtures.ts:121-125]() |
| `cdpServer` | Manual | Test | [tests/fixtures.ts:127-148]() |
| `server` | Auto | Test | [tests/fixtures.ts:173-176]() |
| `httpsServer` | Auto | Test | [tests/fixtures.ts:178-181]() |

Sources: [tests/fixtures.ts:68-182]()

## Client Lifecycle Management

The `startClient` fixture provides a factory function for creating MCP client instances using `StdioClientTransport`.

### Client Creation Flow

```mermaid
sequenceDiagram
    participant Test as "Test Case"
    participant startClient as "tests/fixtures.ts:startClient"
    participant Client as "@modelcontextprotocol/sdk:Client"
    participant Transport as "@modelcontextprotocol/sdk:StdioClientTransport"
    participant Server as "cli.js Server Process"
    
    Test->>startClient: "Call startClient(options)"
    startClient->>startClient: "Build CLI args & config.json"
    startClient->>Client: "new Client({name, version})"
    startClient->>Transport: "new StdioClientTransport({command, args})"
    Transport->>Server: "Spawn node/docker process"
    startClient->>Client: "client.connect(transport)"
    startClient->>Client: "client.ping()"
    startClient-->>Test: "Return {client, stderr}"
```
Sources: [tests/fixtures.ts:77-119](), [tests/fixtures.ts:184-221]()

For details on Docker container transport modes (`mcpMode === 'docker'`), see [Test Infrastructure and Fixtures](#6.1).

## Test Execution and Projects

The test suite runs via Playwright Test (`playwright.config.ts`), supporting local execution across multiple operating systems as defined in GitHub Actions workflows (`.github/workflows/ci.yml`), as well as containerized testing via the `chromium-docker` project configuration.

```mermaid
graph TD
    subgraph "Code Entity Space: Configuration & Execution"
        Config["playwright.config.ts<br/>defineConfig"]
        Projects["projects: chrome, chromium-docker"]
        CI["ci.yml<br/>ubuntu-latest, macos-15, windows-latest"]
        DockerTest["test_mcp_docker job<br/>MCP_IN_DOCKER=1"]
    end
    
    Config --> Projects
    CI --> DockerTest
```
Sources: [playwright.config.ts:21-38](), [.github/workflows/ci.yml:24-75]()

For complete instructions on running tests locally (`npm test`, `ctest`, `ftest`, `wtest`, `dtest`), configuring projects, and reviewing the CI matrix, see [Test Execution and CI Integration](#6.2).
Sources: [playwright.config.ts:1-38](), [.github/workflows/ci.yml:1-75]()

---

