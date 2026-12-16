<!-- source: DeepWiki mcp.deepwiki.com · repo humanlayer/humanlayer · page 10 User Documentation Site · fetched 2026-11-19 -->

# User Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



The user documentation site (`apps/docs`) provides the centralized portal for HumanLayer users, offering guides, tutorials, reference documentation, and conceptual explanations. Built on top of VitePress, it acts as the primary knowledge base for configuring coding agents, managing daemon hosts, and utilizing the RIPTIDE platform.

Sources: [README.md:20-20]()

## 10.1. Docs Structure and Authoring

The documentation codebase is organized following the Diátaxis framework, separating content into distinct categories: tutorials, how-to guides, reference material, and explanations. The site configuration, custom themes, and markdown assets reside within the VitePress hierarchy under `apps/docs`.

To maintain consistency and clarity across all user-facing materials, the documentation follows strict controlled language principles (such as ASD-STE100 simplified technical English) for clarity, especially when describing complex agent behaviors and local infrastructure setups.

```mermaid
graph TD
    A["UserDocsRoot"] --> B["VitePressConfig apps/docs/.vitepress/config.ts"]
    A --> C["GuidesSection apps/docs/guide/"]
    A --> D["ReferenceSection apps/docs/reference/"]
    A --> E["PublicAssets apps/docs/public/"]
    
    B --> F["RenderEngine vitepress"]
    C --> F
    D --> F
    E --> F

    subgraph "Code Entity Space"
    B
    C
    D
    E
    end
```
Sources: [README.md:20-20]()

For details on configuration parameters, directory layouts, and authoring guidelines, see [Docs Structure and Authoring](#10.1).

## 10.2. Contributing and Project Policies

Project maintenance, code contributions, and security reporting are governed by root-level repository policies. The contribution workflow outlines strict requirements for local setup using Bun and Docker, pull request criteria, and code formatting expectations [CONTRIBUTING.md:5-28]().

Additionally, repository hygiene files (`.gitignore`, `.gitattributes`, `.npmrc`) and licensing documents (`LICENSE`, `NOTICE`) ensure clean package distribution and clear attribution for vendored software modules [README.md:46-46]().

```mermaid
graph TD
    A["PullRequestTrigger"] --> B["ContributionPolicy CONTRIBUTING.md"]
    B --> C["LocalVerification bun run typecheck"]
    B --> D["QualityGate bun run quality"]
    B --> E["TestRunner bun run test"]

    C --> F["CIValidation Pipeline"]
    D --> F
    E --> F

    subgraph "Code Entity Space"
    B
    end
```
Sources: [CONTRIBUTING.md:1-39](), [README.md:45-46]()

For detailed policies, licensing notices, and PR verification steps, see [Contributing and Project Policies](#10.2).

---

