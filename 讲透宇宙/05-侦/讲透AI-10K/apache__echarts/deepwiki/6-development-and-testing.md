<!-- source: DeepWiki mcp.deepwiki.com · repo apache/echarts · page 6 Development and Testing · fetched 2026-11-19 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.asf.yaml](.asf.yaml)
- [.lgtm.yml](.lgtm.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [build/build.js](build/build.js)
- [build/config.js](build/config.js)
- [build/pre-publish.js](build/pre-publish.js)
- [build/transform-dev.js](build/transform-dev.js)
- [licenses/LICENSE-d3](licenses/LICENSE-d3)
- [package.README.md](package.README.md)
- [src/export/all.ts](src/export/all.ts)
- [src/global.d.ts](src/global.d.ts)
- [test/lib/config.js](test/lib/config.js)

</details>



This page provides a high-level overview of ECharts' development infrastructure, build processes, testing frameworks, and extension packages. Detailed technical documentation for specific subsystems is organized into child pages:
- [Build System](#6.1) covers TypeScript compilation, Rollup-based module bundling, and distribution packaging.
- [Testing Framework](#6.2) details the visual regression testing system and unit test execution.
- [Extensions and SSR](#6.3) documents coordinate system extensions like BMap, data utilities, and Server-Side Rendering (SSR).

Sources: [README.md:36-61](), [build/build.js:1-142]()

## Build System

The ECharts build pipeline compiles TypeScript sources into distribution-ready JavaScript bundles and type definitions [build/pre-publish.js:92-134](). It utilizes Rollup for module bundling [build/build.js:192](), Babel for environment-specific code transforms (such as eliminating `__DEV__` blocks) [build/transform-dev.js:40-50](), and custom pre-publish scripts to generate CommonJS, ES Module, and UMD formats [build/pre-publish.js:20-29]().

```mermaid
graph TB
    subgraph "SourceFiles"
        TS["TypeScript Sources<br/>src/**/*.ts"]
    end
    
    subgraph "BuildPipeline"
        TSC["TypeScript Compiler<br/>checktype"]
        Bundle["Rollup Bundler<br/>rollup.rollup()"]
    end
    
    subgraph "OutputArtifacts"
        UMD["UMD Bundles<br/>dist/echarts.js"]
        ESM["ES Modules<br/>lib/"]
    end
    
    TS --> TSC
    TSC --> Bundle
    Bundle --> UMD
    Bundle --> ESM
```
Sources: [build/build.js:1-195](), [build/config.js:91-119](), [build/pre-publish.js:56-134]()

For comprehensive details on TypeScript compilation, Rollup configuration, license injection, and minification pipelines, see [Build System](#6.1).

## Testing Framework

ECharts relies on an automated testing infrastructure combining Puppeteer-based visual regression testing and Jest-based unit tests. The visual testing system captures screenshots from deterministic test runners, compares them against expected baselines using pixel/diff metrics, and manages test suites through a web interface and CLI runners [test/runTest/server.js:1-242](), [test/runTest/cli.js:22-150]().

```mermaid
graph TB
    subgraph "TestExecution"
        CLI["CLI Runner<br/>cli.js"]
        Server["Test Server<br/>server.js"]
        Puppeteer["Browser Automation"]
    end
    
    subgraph "TestData"
        Screenshots["Screenshots Storage<br/>__screenshot__/*.png"]
        Results["Test Results"]
    end
    
    CLI --> Puppeteer
    Server --> CLI
    Puppeteer --> Screenshots
    Screenshots --> Results
```
Sources: [test/runTest/server.js:1-242](), [test/runTest/cli.js:22-150]()

For details on test case execution, action playback, blacklisting, and screenshot comparison logic, see [Testing Framework](#6.2).

## Extensions and SSR

ECharts provides native extension packages and server-side rendering support [build/config.js:121-193](). These include integration wrappers such as Baidu Map (`bmap`) coordinate systems, data manipulation utilities (`dataTool`) [build/config.js:121-161](), and an SSR client architecture enabling server-side layout calculation with client-side hydration [build/config.js:179-193]().

```mermaid
graph LR
    subgraph "Extensions"
        BMap["Baidu Map Extension<br/>extension/bmap"]
        DataTool["Data Utilities<br/>extension/dataTool"]
    end
    
    subgraph "SSR"
        SSRClient["SSR Client Hydration<br/>ssr/client"]
    end
    
    BMap --> Dist["dist/extension/"]
    DataTool --> Dist
    SSRClient --> SSRDist["ssr/client/dist/"]
```
Sources: [build/config.js:121-193](), [build/pre-publish.js:62-86]()

For complete documentation on extension architecture and server-side rendering workflows, see [Extensions and SSR](#6.3).

---

