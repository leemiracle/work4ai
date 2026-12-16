<!-- source: DeepWiki mcp.deepwiki.com · repo herdrdev/herdr · page 14 Website and Documentation · fetched 2026-11-16 -->

# Website and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.zh-CN.md](README.zh-CN.md)
- [SPONSORS.md](SPONSORS.md)
- [assets/sponsors/terminal-trove.png](assets/sponsors/terminal-trove.png)
- [assets/sponsors/terminal-trove.svg](assets/sponsors/terminal-trove.svg)
- [docs/next/README.zh-CN.md](docs/next/README.zh-CN.md)
- [docs/next/website/src/content/docs/agent-skill.mdx](docs/next/website/src/content/docs/agent-skill.mdx)
- [docs/next/website/src/content/docs/index.mdx](docs/next/website/src/content/docs/index.mdx)
- [docs/next/website/src/content/docs/ja/agent-skill.mdx](docs/next/website/src/content/docs/ja/agent-skill.mdx)
- [docs/next/website/src/content/docs/ja/index.mdx](docs/next/website/src/content/docs/ja/index.mdx)
- [docs/next/website/src/content/docs/zh-cn/agent-skill.mdx](docs/next/website/src/content/docs/zh-cn/agent-skill.mdx)
- [docs/next/website/src/content/docs/zh-cn/index.mdx](docs/next/website/src/content/docs/zh-cn/index.mdx)
- [tests/cli/surface.rs](tests/cli/surface.rs)

</details>



The `herdr` project maintains a public presence through a marketing website and a comprehensive documentation system, both hosted at [herdr.dev](https://herdr.dev). These systems are implemented with modern web frameworks that mirror the terminal-native aesthetics of `herdr` and provide users and developers with accessible onboarding and in-depth resources.

This page offers a high-level overview of these two key components—the marketing site and the documentation pipeline—and links to dedicated child pages for detailed information on their architecture and implementation.

---

## Marketing Website

The marketing website at [herdr.dev](https://herdr.dev) serves as the primary entry point for users unfamiliar with or interested in `herdr`. It is built using **Astro**, a static site generator that integrates React-like components, and is styled with custom CSS that simulates terminal UI elements. This design choice aligns the website’s look and feel with the actual `herdr` TUI, creating an immediate visual connection for visitors [docs/next/website/src/content/docs/index.mdx:1-82]().

### Highlights

- **Terminal UI Simulation**: Through CSS and layout tricks, the site replicates terminal panes and UI elements such as colored status dots that represent the states of AI agents inside `herdr` [README.zh-CN.md:28-36]().
- **Sponsors Integration**: Backers and gold sponsors are explicitly recognized via structured markdown listings and asset references [SPONSORS.md:1-67]().
- **Comparison and Guides**: Provides clear paths for users transitioning from other multiplexers or discovering terminal-based workflows for the first time [docs/next/website/src/content/docs/index.mdx:19-32]().

### Marketing Website Overview Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["MarketingSite"]
        B["ThemeAndSponsors"]
        C["AgentSkills"]
    end

    subgraph "Code Entity Space"
        A --> D1["docs/next/website/src/content/docs/index.mdx"]
        B --> D2["SPONSORS.md"]
        C --> D3["docs/next/website/src/content/docs/agent-skill.mdx"]
    end
```
Sources: `[docs/next/website/src/content/docs/index.mdx:1-82](), [SPONSORS.md:1-67](), [docs/next/website/src/content/docs/agent-skill.mdx:1-65]()`

For implementation details, component breakdown, and theming internals, see the child page [Marketing Website](#14.1).

Sources: `[docs/next/website/src/content/docs/index.mdx:1-82](), [SPONSORS.md:1-67](), [README.zh-CN.md:1-85]()`

---

## Documentation System

`herdr`'s documentation is built on **Starlight**, an Astro-based Markdown/MDX framework designed for modern static documentation sites. This system supports versioning, localization, and structured navigation across multiple locales [docs/next/website/src/content/docs/ja/agent-skill.mdx:1-65](), [docs/next/website/src/content/docs/zh-cn/agent-skill.mdx:1-65]().

### Highlights

- **Starlight Core Features**: Provides rich navigation components, search indexing, and responsive page layouts through Astro components [docs/next/website/src/content/docs/index.mdx:1-82]().
- **Localization Support**: Documentation is localized into English (default), Japanese (`ja`), and Simplified Chinese (`zh-cn`) [docs/next/website/src/content/docs/ja/agent-skill.mdx:1-65](), [docs/next/website/src/content/docs/zh-cn/agent-skill.mdx:1-65]().
- **Agent Skill & Guides**: Bundles reusable agent instructions such as `SKILL.md` integrations for coding agents operating inside `herdr` panes [docs/next/website/src/content/docs/agent-skill.mdx:1-65]().

### Documentation Architecture Diagram

```mermaid
graph LR
    subgraph "Docs Pipeline"
        MD["MarkdownSource"] --> ASTRO["AstroStarlightBuild"]
        ASTRO --> HTML["StaticHtmlOutput"]
    end

    subgraph "Code Entities"
        MD --- D1["docs/next/website/src/content/docs/index.mdx"]
        ASTRO --- D2["docs/next/website/src/content/docs/agent-skill.mdx"]
        HTML --- D3["docs/next/website/src/content/docs/ja/agent-skill.mdx"]
    end
```
Sources: `[docs/next/website/src/content/docs/index.mdx:1-82](), [docs/next/website/src/content/docs/agent-skill.mdx:1-65](), [docs/next/website/src/content/docs/ja/agent-skill.mdx:1-65]()`

For a detailed explanation of the staging scripts, localization mechanisms, versioning, and troubleshooting, consult the child page [Documentation Pipeline](#14.2).

Sources: `[docs/next/website/src/content/docs/ja/agent-skill.mdx:1-65](), [docs/next/website/src/content/docs/zh-cn/agent-skill.mdx:1-65](), [docs/next/website/src/content/docs/agent-skill.mdx:1-65]()`

---

By keeping the marketing website and documentation system distinct but aligned in design and content, `herdr` ensures that:

- New users encounter an engaging, thematically familiar UI on the homepage that clearly demonstrates the product’s value.
- Power users and developers gain access to comprehensive, versioned, and localized documentation with advanced tooling for multi-language support.

For full technical details and implementation specifics, please refer to the child pages:

- **Marketing Website:** [Marketing Website](#14.1)  
- **Documentation Pipeline:** [Documentation Pipeline](#14.2)

---

