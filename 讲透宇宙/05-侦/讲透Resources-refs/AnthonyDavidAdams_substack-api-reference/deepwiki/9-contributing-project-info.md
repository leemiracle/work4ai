<!-- source: DeepWiki mcp.deepwiki.com · repo AnthonyDavidAdams/substack-api-reference · page 9 Contributing & Project Info · fetched 2026-11-16 -->

# Contributing & Project Info

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This section outlines the standards for expanding the Substack Unofficial API Reference, the methodology used to capture its 129 verified endpoints, and the legal/community context of the project. As an unofficial community effort, this repository relies on empirical observation and collective contributions to maintain accuracy as Substack's internal API evolves.

## Contributing New Endpoints

Contributions are the primary way this reference stays current. When adding a new endpoint, contributors must follow a specific schema to ensure the data is actionable for both human developers and AI agents.

The project uses a verification taxonomy to track the reliability of each entry:
*   ✅ **Verified**: Personally tested against the live API [README.md:118-118]().
*   🟡 **Reported**: Documented by third parties but not yet re-tested in this repo [README.md:119-119]().
*   ❓ **Inferred**: Pattern-matched from existing endpoints; no successful call observed yet [README.md:120-120]().
*   ❌ **Dead**: Confirmed 404/Removed [README.md:121-121]().

For a detailed step-by-step on capturing write-side body shapes and the PR format, see [Contributing New Endpoints](#9.1).

### Capture Methodology
The repository was built using a multi-layered capture stack to overcome the limitations of passive observation:
1.  **Passive Probing**: Using `curl` and empirical-error field discovery (sending invalid payloads to trigger descriptive error messages) [README.md:132-132]().
2.  **Headless Automation**: Using Playwright to drive Chromium through the admin SPA [README.md:133-133]().
3.  **Monkey-patching**: Using a Chrome extension to intercept `window.fetch` and `XMLHttpRequest` to capture write-side bodies that occur during React-driven page reloads [README.md:134-134]().

### Workflow: From Discovery to Specification

The following diagram illustrates how a raw network request discovered in a browser is transformed into a structured entity within this codebase.

**Endpoint Ingestion Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space (Observation)"
        A["Browser DevTools / Network Tab"] -- "Copy as cURL" --> B["Manual Verification"]
        B -- "Identify Required Fields" --> C["Draft Documentation"]
    end

    subgraph "Code Entity Space (Repository)"
        C -- "Add to" --> D["ENDPOINTS.md"]
        D -- "Formalize Schema" --> E["openapi.yaml"]
        E -- "Update Skill" --> F["SKILL.md"]
        E -- "Generate Types" --> G["examples/typescript/client.ts"]
    end

    style A stroke-dasharray: 5 5
    style B stroke-dasharray: 5 5
```
Sources: [README.md:51-59](), [README.md:130-135]()

## License & Project Info

The Substack API Reference is an open-source project maintained by Anthony David Adams and the EarthPilot.ai Lab.

*   **License**: MIT License [LICENSE:1-22]().
*   **Copyright**: © 2026 Anthony David Adams [LICENSE:3-3]().
*   **Status**: Unofficial. Not supported or endorsed by Substack [README.md:12-12]().

### Community Ecosystem
This project serves as the "canonical endpoint reference" intended to support and unify various community-driven clients [README.md:27-27]().

| Project | Language | Focus |
| :--- | :--- | :--- |
| **NHagar/substack_api** | Python | Read-focused access |
| **ma2za/python-substack** | Python | Full CRUD operations |
| **jakub-k-slys/substack-api** | TypeScript | Archived reference |
| **JPres-Projects/Substack-API** | Python | Draft and Publish workflows |

For more details on licensing and links to these projects, see [License & Related Projects](#9.2).

### Project Structure Overview

The repository is organized to serve both documentation and integration needs.

**Repository Architecture**
```mermaid
graph LR
    subgraph "Documentation Root"
        R["README.md"] --> E["ENDPOINTS.md"]
        R --> A["AUTH.md"]
    end

    subgraph "Machine-Readable Specs"
        O["openapi.yaml"] --> S["SKILL.md (AI Agent SDK)"]
    end

    subgraph "Implementation Examples"
        EX["examples/"] --> C["curl/ (Shell Scripts)"]
        EX --> T["typescript/ (Typed Client)"]
    end

    E -. "Informs" .-> O
    T -. "Consumes" .-> O
```
Sources: [README.md:51-59](), [README.md:128-135]()

Sources: [README.md:1-27](), [LICENSE:1-22]()

---

