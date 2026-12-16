<!-- source: DeepWiki mcp.deepwiki.com · repo puppeteer/puppeteer · page 9 Guides, Examples, and Operations · fetched 2026-11-19 -->

# Guides, Examples, and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/test/smoke-test.js](docker/test/smoke-test.js)
- [docs/api/puppeteer.puppeteernode.launch.md](docs/api/puppeteer.puppeteernode.launch.md)
- [docs/examples.md](docs/examples.md)
- [docs/faq.md](docs/faq.md)
- [docs/guides/debugging.md](docs/guides/debugging.md)
- [docs/guides/docker.md](docs/guides/docker.md)
- [docs/guides/getting-started.md](docs/guides/getting-started.md)
- [docs/guides/headless-modes.md](docs/guides/headless-modes.md)
- [docs/guides/ng-schematics.md](docs/guides/ng-schematics.md)
- [examples/README.md](examples/README.md)
- [website/sidebars.js](website/sidebars.js)

</details>



This section serves as the central hub for user-facing documentation, practical examples, operational deployment targets, and the contribution process for Puppeteer. It bridges core architectural abstractions with real-world application, offering guidance on debugging, containerization, scripting samples, and AI/WebMCP integrations. 

As a parent page, this document provides a high-level overview of operational workflows and directs users to detailed child pages for step-by-step instructions.

---

## 9.1 Troubleshooting and Deployment

Operating browser automation in production environments—such as continuous integration pipelines, cloud functions, or container clusters—requires careful handling of system dependencies, process sandboxing, and resource limits. Puppeteer provides pre-configured container images and detailed diagnostics to resolve common failures such as missing shared libraries, protocol timeouts, or crashed browser processes.

For diagnostics, developers can inspect browser stdio via configuration flags or trace pending protocol errors using internal debug interfaces [`docs/guides/debugging.md:155-166`](). For containerized deployments, official Docker images bundle Chrome for Testing alongside required system dependencies [`docs/guides/docker.md:1-7`]().

```mermaid
---
title: "Deployment and Diagnostics Flow"
---
graph TD
    A["User Request / CI Pipeline"] --> B["Docker Container Runtime"]
    B --> C["Puppeteer Launch Handler"]
    C --> D["Browser Process (Chrome/Firefox)"]
    D -- "Dump IO enabled" --> E["Node stdio console.log docs/guides/debugging.md:161-166"]
    C -- "Pending Protocol Calls" --> F["debugInfo.pendingProtocolErrors docs/guides/debugging.md:143-148"]
    
    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
    style F fill:#none,stroke:#333,stroke-width:2px
```

Sources: `docs/guides/debugging.md:143-166`, `docs/guides/docker.md:1-7`

For details on platform-specific issues, sandboxing, and deployment targets like AWS, GCP, and Docker, see [Troubleshooting and Deployment](#9.1).

---

## 9.2 Contributing Guide

Contributing to the Puppeteer codebase involves understanding the monorepo workspace layout, TypeScript build pipelines, linting rules, and the test expectation system. Developers can utilize containerized development environments (`devcontainers`) or local npm workflows to set up, test, and submit patches.

Contributions require adherence to strict code conventions, passing quality gates in CI workflows, and updating test expectations when protocol changes affect cross-browser behavior.

Sources: `website/sidebars.js:94-94`, `docs/faq.md:3-8`

For details on setting up a development environment, code conventions, pull request processes, and review guidelines, see [Contributing Guide](#9.2).

---

## 9.3 Examples

The Puppeteer repository includes a curated set of runnable examples demonstrating core automation capabilities such as capturing screenshots, generating PDFs, configuring network proxies, and executing cross-browser scripts. Additionally, integrations like `@puppeteer/ng-schematics` provide end-to-end testing scaffolding for frameworks like Angular [`docs/guides/ng-schematics.md:1-13`].

```mermaid
---
title: "Example Execution Architecture"
---
graph LR
    A["Repository Root examples/README.md:1-25"] --> B["npm install & npm run build"]
    B --> C["Node Environment setup NODE_PATH=../"]
    C --> D["Execute Script node examples/search.js"]
    D --> E["Browser Automation Workflow"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
```

Sources: `examples/README.md:1-25`, `docs/guides/ng-schematics.md:1-13`

For the complete collection of scripts covering screenshots, PDFs, proxies, and browser/extension demos, see [Examples](#9.3).

---

## 9.4 WebMCP and AI Integrations

Modern automation workflows increasingly intersect with AI assistants and standardized web tool discovery protocols. Puppeteer exposes APIs that enable Large Language Models and agents to discover, inspect, and execute browser-based tools dynamically via WebMCP and Model Context Protocol (MCP) integrations.

These capabilities allow AI agents to safely invoke browser commands, query accessibility trees, and interact with web pages using structured tool interfaces.

```mermaid
---
title: "AI and WebMCP Integration Pipeline"
---
graph TD
    A["AI Model / MCP Client"] --> B["WebMCP Protocol Layer"]
    B --> C["Tool Discovery API website/sidebars.js:61-61"]
    C --> D["Puppeteer Automation Execution"]
    D --> E["Target Browser Page docs/guides/getting-started.md:17-25"]

    style A fill:#none,stroke:#333,stroke-width:2px
    style B fill:#none,stroke:#333,stroke-width:2px
    style C fill:#none,stroke:#333,stroke-width:2px
    style D fill:#none,stroke:#333,stroke-width:2px
    style E fill:#none,stroke:#333,stroke-width:2px
```

Sources: `website/sidebars.js:61-61`, `docs/guides/getting-started.md:17-25`

For implementation guides, tool discovery APIs, and Model Context Protocol details, see [WebMCP and AI Integrations](#9.4).

---

