<!-- source: DeepWiki mcp.deepwiki.com · repo puppeteer/puppeteer · page 7 CI/CD Pipelines · fetched 2026-11-19 -->

# CI/CD Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bisect.yml](.github/workflows/bisect.yml)
- [.github/workflows/changed-packages.yml](.github/workflows/changed-packages.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/daily.yml](.github/workflows/daily.yml)
- [.github/workflows/deflake.yml](.github/workflows/deflake.yml)
- [.github/workflows/devtools.yml](.github/workflows/devtools.yml)
- [.github/workflows/pre-release.yml](.github/workflows/pre-release.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/scorecards-analysis.yml](.github/workflows/scorecards-analysis.yml)
- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [.github/workflows/update-browser-pins.yml](.github/workflows/update-browser-pins.yml)

</details>



This document covers the comprehensive CI/CD pipeline infrastructure that powers the Puppeteer project's automated testing, building, and release processes. The pipeline system ensures code quality, cross-platform compatibility, and reliable releases across multiple packages in the monorepo using GitHub Actions workflows.

For details on the main pipeline structure and quality gates, see [Main CI Workflow](#7.1). For information about release automation and publishing, see [Release and Publishing](#7.2). For details regarding pre-release browser testing and canary automation, see [Daily and Canary Testing](#7.3).

## Pipeline Architecture Overview

The Puppeteer CI/CD system consists of specialized GitHub Actions workflows that handle different aspects of the development lifecycle, from pull request quality checks to scheduled canary testing and automated releases.

```mermaid
graph TB
    subgraph "Trigger Events"
        PR["Pull Request"]
        Push["Push to main"]
        Tag["Tag Push"]
        Schedule["Scheduled"]
        Manual["Manual Dispatch"]
    end
    
    subgraph "Core Workflows"
        CI[".github/workflows/ci.yml<br/>Main CI Pipeline"]
        Publish[".github/workflows/publish.yml<br/>Release Publishing"]
        PreRelease[".github/workflows/pre-release.yml<br/>Pre-release Preparation"]
        Daily[".github/workflows/daily.yml<br/>Canary Testing"]
    end
    
    subgraph "Support Workflows"
        Changes[".github/workflows/changed-packages.yml<br/>Package Change Detection"]
        Security[".github/workflows/scorecards-analysis.yml<br/>Security Analysis"]
        BrowserUpdate[".github/workflows/update-browser-pins.yml<br/>Browser Version Updates"]
        DevTools[".github/workflows/devtools.yml<br/>DevTools Integration"]
        Deflake[".github/workflows/deflake.yml<br/>Test Deflaking"]
    end
    
    PR --> CI
    Push --> CI
    Push --> PreRelease
    Tag --> Publish
    Schedule --> Daily
    Schedule --> BrowserUpdate
    Schedule --> Security
    Manual --> Deflake
    Manual --> DevTools
    
    CI --> Changes
    Publish --> NPM[NPM Registry]
    Publish --> Docker[GitHub Container Registry]
    
    style CI fill:#e1f5fe
    style Publish fill:#e8f5e8
    style Changes fill:#fff3e0
```

Sources: [.github/workflows/ci.yml:1-520](), [.github/workflows/publish.yml:1-98](), [.github/workflows/pre-release.yml:1-55](), [.github/workflows/daily.yml:1-209](), [.github/workflows/changed-packages.yml:1-90]()

## Main CI Workflow

The primary CI workflow defined in [.github/workflows/ci.yml]() coordinates testing, linting, formatting, and quality gates across the repository. It relies on changed-package detection to optimize execution and avoid redundant work.

For deep technical details on pipeline structure, sharding, and quality gates, see [Main CI Workflow](#7.1).

Sources: [.github/workflows/ci.yml:1-520](), [.github/workflows/changed-packages.yml:1-90]()

## Release and Publishing

The release infrastructure handles npm package publishing with provenance, Docker container image builds and deployments to the GitHub Container Registry, version deprecations, and release-please automation.

For full details on release automation, npm publishing, and provenance, see [Release and Publishing](#7.2).

Sources: [.github/workflows/publish.yml:1-98](), [.github/workflows/pre-release.yml:1-55]()

## Daily and Canary Testing

To catch upstream regressions early, Puppeteer runs scheduled daily workflows against cutting-edge browser versions (Chrome Canary and Firefox Nightly), along with automated browser pin update tools and test deflaking utilities.

For details on pre-release browser testing, bisect/deflake flows, and automated pin updates, see [Daily and Canary Testing](#7.3).

Sources: [.github/workflows/daily.yml:1-209](), [.github/workflows/deflake.yml:1-132](), [.github/workflows/bisect.yml:1-89](), [.github/workflows/update-browser-pins.yml:1-83]()

---

