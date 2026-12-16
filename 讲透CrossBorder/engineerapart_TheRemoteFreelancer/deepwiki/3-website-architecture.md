<!-- source: DeepWiki mcp.deepwiki.com · repo engineerapart/TheRemoteFreelancer · page 3 Website Architecture · fetched 2026-11-17 -->

# Website Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Gemfile](docs/Gemfile)
- [docs/Gemfile.lock](docs/Gemfile.lock)
- [docs/_config.yml](docs/_config.yml)
- [docs/build.sh](docs/build.sh)

</details>



This document provides a comprehensive overview of TheRemoteFreelancer website's architecture, describing how it is structured, built, and deployed. The website serves as the user-facing interface for accessing the curated resources list maintained in the repository. For details about specific components like templates and layouts, see [Templates and Layouts](#3.1). For information about how resources are displayed, see [Content Display System](#3.2).

## Overview

TheRemoteFreelancer website is built using Jekyll, a popular static site generator, and is hosted on GitHub Pages. The site transforms markdown content and templates into a fully functional static website, displaying the curated freelance resources in an organized manner.

```mermaid
flowchart TD
    subgraph "Website Architecture"
        A["Jekyll Static Site Generator"] --> B["Generated Static Site"]
        C["Markdown Content"] --> A
        D["Templates/Layouts"] --> A
        E["CSS/Styling"] --> A
        F["Configuration"] --> A
        B --> G["GitHub Pages Hosting"]
    end
```

Sources: [docs/_config.yml:1-53](), [docs/Gemfile:1-4](), [docs/build.sh:1-5]()

## Jekyll Configuration

The site configuration is defined in `_config.yml`, which specifies metadata, build settings, and plugin requirements. This configuration file is the central control point for Jekyll's behavior when generating the static site.

Key configuration elements include:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| title | The Remote Freelancer | Site title appearing in browser tabs and SEO |
| author | Andy Chase | Site attribution |
| description | List of community-curated resources... | SEO description and metadata |
| url | https://theremotefreelancer.com | Production domain |
| markdown | kramdown | Markdown processor |
| plugins | jekyll-sitemap, jekyll-seo-tag, jekyll-postcss | Site functionality extensions |

Sources: [docs/_config.yml:11-33]()

## Build Process

TheRemoteFreelancer website uses a two-step build process defined in `build.sh`:

1. CSS processing: PostCSS transforms source CSS files into production-ready assets
2. Jekyll build: Converts markdown, templates, and other assets into static HTML

```mermaid
flowchart LR
    subgraph "Build Process"
        A["app.source.css"] --> B["PostCSS Processor"] 
        B --> C["app.css"]
        D["Markdown Files"] --> E["Jekyll Build"]
        F["Templates/Layouts"] --> E
        G["_config.yml"] --> E
        C --> E
        E --> H["_site Directory"]
    end
    
    classDef fileNode fill:#f9f9f9,stroke:#333,stroke-width:1px
    class A,C,D,F,G,H fileNode
```

Sources: [docs/build.sh:1-5]()

## Website Technology Stack

The website is built on a carefully selected technology stack that enables efficient content delivery while maintaining simplicity.

```mermaid
flowchart TD
    subgraph "Technology Stack"
        A["GitHub Pages"] --> B["Jekyll 3.9.0"]
        B --> C["kramdown Markdown Parser"]
        B --> D["Liquid Template Engine"]
        B --> E["PostCSS"]
        E --> F["CSS Processing"]
    end
    
    subgraph "Plugins"
        G["jekyll-sitemap"] -.-> B
        H["jekyll-seo-tag"] -.-> B
        I["jekyll-postcss"] -.-> B
    end
```

Sources: [docs/Gemfile:1-4](), [docs/Gemfile.lock:55-99](), [docs/_config.yml:27-33]()

## Directory Structure

The Jekyll site follows a conventional directory structure which organizes content, templates, and assets.

```mermaid
flowchart TD
    subgraph "Website Directory Structure"
        A["docs/"] --> B["_layouts/"]
        A --> C["_includes/"]
        A --> D["assets/"]
        A --> E["_posts/"]
        A --> F["_site/"]
        A --> G["_config.yml"]
        A --> H["index.md"]
        
        B --> B1["default.html"]
        B --> B2["post.html"]
        B --> B3["home.html"]
        
        C --> C1["board_listing.html"]
        C --> C2["head.html"]
        C --> C3["header.html"]
        
        D --> D1["app.source.css"]
        D --> D2["app.css"]
        D --> D3["favicons/"]
    end
```

Sources: [docs/_config.yml:44-53](), [docs/build.sh:3-4]()

## Dependency Management

The website relies on several key dependencies managed through Ruby's Bundler system for Jekyll and through npm for frontend assets.

### Ruby Dependencies

Ruby dependencies are specified in the Gemfile and locked in Gemfile.lock, with the primary dependency being `github-pages` which includes Jekyll and all compatible plugins for GitHub Pages.

```mermaid
flowchart TD
    subgraph "Ruby Dependency Structure"
        A["github-pages"] --> B["jekyll 3.9.0"]
        B --> C["jekyll-sass-converter"]
        B --> D["jekyll-watch"]
        B --> E["liquid 4.0.3"]
        B --> F["kramdown 2.3.1"]
        A --> G["jekyll-sitemap"]
        A --> H["jekyll-seo-tag"]
        A --> I["Other GitHub Pages Plugins"]
    end
```

Sources: [docs/Gemfile:1-4](), [docs/Gemfile.lock:55-99]()

## Build and Deployment Flow

The website follows an automated build and deployment flow, where content changes trigger the build process which then deploys to GitHub Pages.

```mermaid
flowchart LR
    subgraph "Build and Deployment Flow"
        A["Content Changes"] --> B["GitHub Repository"]
        B --> C["GitHub Actions"]
        C --> D["Execute build.sh"]
        D --> E["Generate _site/"]
        E --> F["Deploy to GitHub Pages"]
        F --> G["Live at theremotefreelancer.com"]
    end
```

Sources: [docs/build.sh:1-5](), [docs/_config.yml:21-22]()

## Jekyll Plugin Integration

The website uses several Jekyll plugins to enhance functionality without requiring custom code:

| Plugin | Purpose |
|--------|---------|
| jekyll-sitemap | Automatically generates a sitemap.xml for search engines |
| jekyll-seo-tag | Adds metadata tags for search engine optimization |
| jekyll-postcss | Integrates PostCSS processing into the Jekyll build process |

Sources: [docs/_config.yml:28-32]()

## Summary

TheRemoteFreelancer website architecture uses Jekyll to deliver a static site hosted on GitHub Pages. The architecture prioritizes simplicity, maintainability, and integration with the GitHub ecosystem. The build process incorporates modern frontend tooling like PostCSS while maintaining compatibility with GitHub Pages' deployment system.

The website takes advantage of Jekyll's templating system to render the resource listings in a structured format, with additional functionality provided by carefully selected plugins. This architecture ensures that the site is fast, secure, and easy to maintain.

---

