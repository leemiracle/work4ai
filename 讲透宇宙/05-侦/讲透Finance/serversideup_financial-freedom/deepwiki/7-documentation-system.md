<!-- source: DeepWiki mcp.deepwiki.com · repo serversideup/financial-freedom · page 7 Documentation System · fetched 2026-11-12 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/components/Global/ServerSideUp.vue](docs/components/Global/ServerSideUp.vue)
- [docs/components/content/About.vue](docs/components/content/About.vue)
- [docs/components/content/LandingSignup.vue](docs/components/content/LandingSignup.vue)
- [docs/content/docs/1.index.md](docs/content/docs/1.index.md)
- [docs/layouts/docs.vue](docs/layouts/docs.vue)
- [docs/layouts/marketing.vue](docs/layouts/marketing.vue)
- [docs/public/images/logos/github-white.svg](docs/public/images/logos/github-white.svg)
- [docs/public/images/logos/x-logo.svg](docs/public/images/logos/x-logo.svg)
- [docs/public/images/ui/dan.png](docs/public/images/ui/dan.png)
- [docs/public/images/ui/jay.png](docs/public/images/ui/jay.png)

</details>



## Purpose and Scope

The Documentation System for Financial Freedom provides a structured approach to creating, maintaining, and delivering technical documentation for the application. This page explains the architecture, workflows, and components of the documentation system, which is built using Nuxt Content. The system enables developers and contributors to write and organize documentation efficiently while providing users with an easy-to-navigate interface.

This page covers the documentation infrastructure only. For information about the application's architecture, see [Architecture Overview](#3).

## Documentation Architecture Overview

### Documentation System Architecture

```mermaid
graph TD
    subgraph "Content Creation"
        MDFiles["Markdown Files"]
        FrontMatter["YAML Front Matter"]
        ContentComponents["Content Components"]
    end

    subgraph "Documentation Engine"
        NuxtContent["Nuxt Content Module"]
        Layouts["Documentation Layouts"]
        Navigation["Navigation System"]
        GlobalComponents["Global Components"]
    end

    subgraph "Output"
        StaticSite["Static HTML Site"]
        InteractiveComponents["Interactive Components"]
    end

    MDFiles --> NuxtContent
    FrontMatter --> NuxtContent
    ContentComponents --> NuxtContent
    NuxtContent --> Layouts
    Layouts --> StaticSite
    GlobalComponents --> StaticSite
    Navigation --> StaticSite
    StaticSite --> InteractiveComponents

    classDef default stroke:#333,stroke-width:1px;
```

Sources: [docs/content/docs/1.index.md:1-56](), [docs/layouts/docs.vue:1-72]()

The documentation for Financial Freedom is built as a static site using Nuxt Content, allowing for a fast, searchable, and well-structured documentation system. Content files are written in Markdown with YAML front matter for metadata, which are then processed and rendered into HTML pages with interactive components.

## Content Structure and Organization

Documentation content is organized in a hierarchical structure with numeric prefixes determining the order and nesting of pages.

```mermaid
graph TD
    subgraph "Content Structure"
        root["Root (/)"]
        root --> section1["1. Financial Freedom Overview"]
        root --> section2["2. Installation Guide"]
        root --> section3["3. Architecture Overview"]
        root --> section4["4. Development Guide"]
        root --> section5["5. Core Features"]
        root --> section6["6. API Reference"]
        root --> section7["7. Documentation System"]
        
        section2 --> section2_1["2.1 Docker Compose Installation"]
        section2 --> section2_2["2.2 Gitpod Development Environment"]
        section2 --> section2_3["2.3 Synology NAS Installation"]
        
        section3 --> section3_1["3.1 Frontend Architecture"]
        section3 --> section3_2["3.2 Backend Architecture"]
        section3 --> section3_3["3.3 Docker Infrastructure"]
    end

    classDef default stroke:#333,stroke-width:1px;
```

Sources: JSON TOC structure provided in the task

Each documentation page is stored as a markdown file with a numeric prefix that determines its position in the navigation hierarchy. For example, `1.index.md` is the main overview page, while nested pages like `2.1.docker-compose.md` would represent section 2.1.

## Technical Stack Components

### Documentation Technology Stack

```mermaid
graph TD
    subgraph "Documentation Stack"
        markdown["Markdown Files"]
        nuxt["Nuxt Framework"]
        nuxtContent["Nuxt Content Module"]
        vue["Vue.js Components"]
        tailwind["Tailwind CSS"]
        staticGen["Static Site Generation"]
    end

    markdown --> nuxtContent
    nuxtContent --> nuxt
    vue --> nuxt
    tailwind --> nuxt
    nuxt --> staticGen
    
    subgraph "Runtime Components"
        contentDoc["ContentDoc Component"]
        layoutSystem["Layout System"]
        componentSystem["Vue Component System"]
    end
    
    nuxt --> contentDoc
    nuxt --> layoutSystem
    nuxt --> componentSystem

    classDef default stroke:#333,stroke-width:1px;
```

Sources: [docs/layouts/docs.vue:1-72](), [docs/layouts/marketing.vue:1-69]()

The Financial Freedom documentation is built using:

1. **Nuxt Framework**: Provides the underlying infrastructure for the documentation site
2. **Nuxt Content**: A file-based CMS that reads markdown files and converts them to HTML
3. **Vue.js**: For interactive components within the documentation
4. **Tailwind CSS**: For styling the documentation UI

## Content Authoring

### Markdown Format and Front Matter

Documentation pages are authored in Markdown with YAML front matter for page metadata. Here's an example structure from the index page:

```
---
description: 'An open source alternative to Mint, YNAB, and more. Built on Laravel.'
head.title: 'Introduction - Financial Freedom'
layout: docs
---

# Introduction
::lead-p
The days of owning your financial data are near. Goodbye data harvesting, hello Financial Freedom.👋
::
```

Sources: [docs/content/docs/1.index.md:1-10]()

The front matter (between the `---` markers) defines:
- `description`: Meta description for SEO
- `head.title`: Page title displayed in the browser tab
- `layout`: Which layout template to use (docs or marketing)

After the front matter, standard Markdown syntax is used for content. Special directives like `::lead-p` and `::note` provide custom styling for specific content blocks.

## Layout System

The documentation uses two primary layouts:

### Documentation Layout (`docs.vue`)

```mermaid
flowchart TD
    subgraph "Docs Layout Structure"
        docsLayout["Docs Layout"]
        serverSideUp["ServerSideUp Component"]
        marketingHeader["Marketing Header"]
        sidebar["Sidebar Navigation"]
        mainContent["Main Content Area"]
        contentDoc["ContentDoc Component"]
        docsFooter["Docs Footer"]
    end
    
    docsLayout --> serverSideUp
    docsLayout --> marketingHeader
    docsLayout --> sidebar
    docsLayout --> mainContent
    mainContent --> contentDoc
    mainContent --> docsFooter
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [docs/layouts/docs.vue:1-72]()

The docs layout provides the structure for documentation pages with:
- Global header component
- Navigation sidebar
- Main content area that renders markdown content
- Documentation footer

### Marketing Layout (`marketing.vue`)

Used for landing pages and promotional content with a different structure focused on marketing rather than documentation.

Sources: [docs/layouts/marketing.vue:1-69]()

## Component System

### Component Hierarchy

```mermaid
graph TD
    subgraph "Component Structure"
        GlobalComponents["Global Components"]
        ContentComponents["Content Components"]
        LayoutComponents["Layout Components"]
    end
    
    GlobalComponents --> ServerSideUp["ServerSideUp.vue"]
    GlobalComponents --> MarketingHeader["MarketingHeader.vue"]
    
    ContentComponents --> AboutComponent["About.vue"]
    ContentComponents --> LandingSignup["LandingSignup.vue"]
    
    LayoutComponents --> DocsLayout["docs.vue"]
    LayoutComponents --> MarketingLayout["marketing.vue"]
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [docs/components/Global/ServerSideUp.vue:1-232](), [docs/components/content/About.vue:1-26](), [docs/components/content/LandingSignup.vue:1-75]()

The documentation system uses several types of Vue components:

1. **Global Components**: Used across multiple layouts (headers, footers, navigation)
2. **Content Components**: Embedded in markdown content for rich interactive elements
3. **Layout Components**: Define the structure of different page types

### Special Content Components

Components like `About.vue` and `LandingSignup.vue` can be embedded directly in markdown using custom directives:

```markdown
::about
::
```

This renders the About component showing the Financial Freedom team members and their social links.

Sources: [docs/content/docs/1.index.md:29-30](), [docs/components/content/About.vue:1-26]()

## Workflow for Documentation Updates

### Documentation Update Process

```mermaid
sequenceDiagram
    participant Author as "Documentation Author"
    participant Repo as "GitHub Repository"
    participant Build as "Build System"
    participant Site as "Documentation Site"
    
    Author->>Author: Create/Edit Markdown File
    Author->>Repo: Submit Pull Request
    Repo->>Build: Trigger Build Process
    Build->>Build: Process Markdown
    Build->>Build: Generate Static Site
    Build->>Site: Deploy Documentation
    Site->>Author: View Updated Documentation
    
    classDef default stroke:#333,stroke-width:1px;
```

The general workflow for updating documentation:

1. **Create or Edit**: Author creates or edits a markdown file in the `docs/content/docs/` directory
2. **Submit**: Changes are submitted via pull request to the repository
3. **Build**: The documentation site is automatically built, processing all markdown files
4. **Deploy**: The updated documentation is deployed to the documentation site

## SEO and Metadata

The documentation system includes comprehensive SEO metadata handling through the Nuxt head management:

```javascript
useSeoMeta({
    ogLocale: 'en_US',
    ogUrl: domain+basePath+route.path,
    ogType: 'website',
    ogSiteName: 'Financial Freedom - An open source alternative to Mint, YNAB, and more.',
    ogImage: domain+basePath+'/images/social-image.png',
    ogImageWidth: 1200,
    ogImageHeight: 627,
    ogImageType: 'image/png',
    // ogTitle: () => page.value?.head.title,
    twitterCard: 'summary_large_image',
    // twitterDescription: () => page.value?.description,
    twitterImage: domain+basePath+'/images/social-image.png',
    twitterSite: '@serversideup'
})
```

Sources: [docs/layouts/docs.vue:56-71](), [docs/layouts/marketing.vue:51-67]()

## Technical Implementation Details

### Content Rendering Process

```mermaid
flowchart LR
    subgraph "Content Rendering"
        MDFile["Markdown File"] --> FrontMatterProcessing["Front Matter Processing"]
        FrontMatterProcessing --> MarkdownParsing["Markdown Parsing"]
        MarkdownParsing --> ComponentRendering["Component Rendering"]
        ComponentRendering --> HTMLOutput["HTML Output"]
    end
    
    subgraph "Runtime Features"
        HTMLOutput --> Navigation["Navigation System"]
        HTMLOutput --> SEOMetadata["SEO Metadata"]
        HTMLOutput --> Interactivity["Interactive Elements"]
    end
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [docs/layouts/docs.vue:29-33]()

When a user accesses a documentation page:

1. The Nuxt Content module loads the corresponding markdown file
2. Front matter is extracted and processed for page metadata
3. Markdown content is parsed into HTML
4. Any embedded components are rendered
5. The final HTML is inserted into the layout template
6. Navigation, SEO metadata, and interactive elements are added

The core rendering occurs in the docs layout with the `ContentDoc` component:

```html
<ContentDoc
    class="prose prose-invert" 
    tag="article" />
```

Sources: [docs/layouts/docs.vue:30-32]()

## Conclusion

The Financial Freedom Documentation System provides a robust framework for creating, organizing, and delivering comprehensive technical documentation. Built on modern web technologies, it enables a seamless documentation experience for both authors and users.

The system balances technical accuracy with usability, providing interactive elements while maintaining the simplicity of markdown-based content authoring. This ensures that documentation remains up-to-date and valuable for users at all technical levels.