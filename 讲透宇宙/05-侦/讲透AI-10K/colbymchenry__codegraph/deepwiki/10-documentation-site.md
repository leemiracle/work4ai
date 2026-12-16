<!-- source: DeepWiki mcp.deepwiki.com · repo colbymchenry/codegraph · page 10 Documentation Site · fetched 2026-11-19 -->

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/src/content/docs/core-concepts/how-it-works.md](site/src/content/docs/core-concepts/how-it-works.md)
- [site/src/content/docs/core-concepts/resolution.md](site/src/content/docs/core-concepts/resolution.md)
- [site/src/content/docs/getting-started/installation.md](site/src/content/docs/getting-started/installation.md)
- [site/src/content/docs/getting-started/introduction.md](site/src/content/docs/getting-started/introduction.md)
- [site/src/content/docs/getting-started/quickstart.md](site/src/content/docs/getting-started/quickstart.md)
- [site/src/content/docs/getting-started/your-first-graph.md](site/src/content/docs/getting-started/your-first-graph.md)
- [site/src/content/docs/guides/framework-routes.md](site/src/content/docs/guides/framework-routes.md)
- [site/src/content/docs/guides/indexing.md](site/src/content/docs/guides/indexing.md)
- [site/src/content/docs/reference/api.md](site/src/content/docs/reference/api.md)
- [site/src/content/docs/reference/integrations.md](site/src/content/docs/reference/integrations.md)
- [site/src/content/docs/reference/mcp-server.md](site/src/content/docs/reference/mcp-server.md)
- [site/src/pages/index.astro](site/src/pages/index.astro)

</details>



The documentation site for CodeGraph provides comprehensive user-facing guides, API references, and conceptual overviews built using [Astro](https://astro.build/) and the [Starlight](https://starlight.astro.build/) documentation framework [site/astro.config.mjs:1-96](). Located entirely within the `site/` directory, it compiles structured Markdown and MDX documents into a high-performance static site. 

This page serves as a high-level parent overview of the documentation infrastructure. For detailed information, please refer to the child pages:
- [Site Content and Structure](#10.1)
- [In-Repo Design Notes and Plans](#10.2)

Sources: `site/astro.config.mjs:1-96` [site/astro.config.mjs:1-96]()

---

## 10.1 Site Content and Structure

The user-facing documentation is organized into content collections under `site/src/content/docs/`, mapping natural language topics and guides to specific directories. The sidebar and site configuration are defined in `site/astro.config.mjs` [site/astro.config.mjs:53-93](). 

For full details on content collections, Starlight sidebar configurations, custom theme components, and static build pipelines, see [Site Content and Structure](#10.1).

```mermaid
graph TD
    AstroConfig["site/astro.config.mjs"] --> StarlightInt["starlight() integration"]
    StarlightInt --> SidebarNav["sidebar collections"]
    SidebarNav --> GS["site/src/content/docs/getting-started/"]
    SidebarNav --> CC["site/src/content/docs/core-concepts/"]
    SidebarNav --> Guides["site/src/content/docs/guides/"]
    SidebarNav --> Ref["site/src/content/docs/reference/"]
    StarlightInt --> StaticBuild["Static Build / dist/"]
```
*Diagram 1: Mapping documentation topics (Natural Language Space) to `site/` content collections and configuration code entities.*

Sources: `site/astro.config.mjs:1-96` [site/astro.config.mjs:1-96]()

---

## 10.2 In-Repo Design Notes and Plans

CodeGraph maintains a clear separation between the public documentation portal in `site/` and internal engineering records stored directly in the repository under `docs/`. These in-repo artifacts include architectural design notes, implementation plans, Tree-sitter grammar patches (`docs/grammars`), and benchmark evaluation reports (`docs/benchmarks`).

For details on how port checklists, coverage playbooks, and benchmark reports guide development and track technical debt, see [In-Repo Design Notes and Plans](#10.2).

```mermaid
graph TD
    RepoRoot["CodeGraph Repository"] --> UserSite["site/ (Public Docs)"]
    RepoRoot --> InternalDocs["docs/ (Engineering Records)"]
    InternalDocs --> Design["docs/design/"]
    InternalDocs --> Plans["docs/plans/"]
    InternalDocs --> Grammars["docs/grammars/"]
    InternalDocs --> Benchmarks["docs/benchmarks/"]
```
*Diagram 2: Mapping engineering domain records to in-repo code and document entities under `docs/`.*

Sources: `site/astro.config.mjs:1-96` [site/astro.config.mjs:1-96](), `site/src/content/docs/getting-started/introduction.md:1-35` [site/src/content/docs/getting-started/introduction.md:1-34]()

---

