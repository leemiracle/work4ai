<!-- source: DeepWiki mcp.deepwiki.com · repo orhun/binsider · page 5 Website · fetched 2026-11-16 -->

# Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/astro.config.mjs](website/astro.config.mjs)
- [website/public/apple-touch-icon.png](website/public/apple-touch-icon.png)
- [website/src/content/docs/index.mdx](website/src/content/docs/index.mdx)

</details>



The Binsider website (https://binsider.dev) serves as the primary technical documentation hub and landing page for the project. Built using the **Astro** framework with the **Starlight** documentation engine, it provides a centralized location for installation guides, usage manuals, and project updates.

## Website Architecture

The site architecture leverages a modern static site generator (SSG) approach. It integrates **Tailwind CSS** for styling and uses custom Astro components to override default Starlight behaviors.

```mermaid
graph TD
    subgraph "Astro Framework [astro.config.mjs]"
        ST["starlight() Integration"] --> COMP["Custom Components"]
        ST --> SIDE["Sidebar Configuration"]
        TW["@astrojs/tailwind"] --> CSS["Tailwind Styles"]
    end

    subgraph "Component Mapping [src/components/]"
        COMP --> H1["Head.astro"]
        COMP --> H2["Header.astro"]
        COMP --> H3["Hero.astro"]
        COMP --> H4["Footer.astro"]
    end

    subgraph "Styling [src/styles/]"
        CSS --> C1["custom.css"]
        CSS --> C2["tailwind.css"]
    end
```

For a detailed breakdown of the framework setup and component hierarchy, see [Website Structure](#5.1).

Sources: [website/astro.config.mjs:1-43](), [website/astro.config.mjs:83-86]()

## Content Management

Content is managed via Markdown and MDX files located in the `website/src/content/docs/` directory. The project utilizes Astro's content collections to maintain a structured documentation hierarchy.

| Collection | Purpose | Autogenerate Directory |
| :--- | :--- | :--- |
| **Getting Started** | Onboarding and quickstart | `getting-started` |
| **Installation** | Platform-specific guides | `installation` |
| **Usage** | Detailed analysis mode docs | `usage` |
| **Blog** | Project updates and news | `blog` |
| **Extras** | Supplemental information | `extras` |

The homepage (`index.mdx`) utilizes a `splash` template and defines primary actions for users to start hacking or view source code.

```mermaid
graph LR
    subgraph "Content Config [astro.config.mjs]"
        direction TB
        C1["'Getting Started'"] -- "directory" --> D1["getting-started/"]
        C2["'Installation'"] -- "directory" --> D2["installation/"]
        C3["'Usage'"] -- "directory" --> D3["usage/"]
        C4["'Blog'"] -- "directory" --> D4["blog/"]
    end
```

For details on updating documentation or adding blog posts, see [Content Management](#5.2).

Sources: [website/astro.config.mjs:44-79](), [website/src/content/docs/index.mdx:1-22]()

## Website Deployment

The website is deployed via a CI/CD pipeline hosted on GitHub Actions. The process ensures that documentation remains up-to-date with the main branch and that all internal/external links remain valid.

*   **Automation**: Triggered by pushes to the `main` branch or manual dispatch.
*   **Validation**: Uses the `lychee` tool to check for broken links before deployment.
*   **Hosting**: Deployed to GitHub Pages using the `withastro/action`.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub Actions [.github/workflows/website.yml]
    participant GP as GitHub Pages [binsider.dev]

    Dev->>GH: Push to main
    activate GH
    GH->>GH: Run Lychee Link Checker
    GH->>GH: Build Astro Site
    GH->>GP: Deploy Assets
    deactivate GH
    Note over GP: Site live at binsider.dev
```

For details on the deployment workflow and environment configuration, see [Website Deployment](#5.3).

Sources: [website/astro.config.mjs:7-8](), [website/astro.config.mjs:80-82]()

## Branding and Assets

The website maintains visual consistency through specific brand assets and social integrations:
*   **Logos**: Responsive dark and light mode logos (`binsider-logo-dark.png`, `binsider-logo-light.png`).
*   **Icons**: Apple touch icon and site-wide metadata configured in the `Head` component.
*   **Social**: Direct links to GitHub, Mastodon, Discord, and LinkedIn are integrated into the `starlight` configuration.

Sources: [website/astro.config.mjs:11-22](), [website/astro.config.mjs:23-31](), [website/public/apple-touch-icon.png:1-10]()

---

