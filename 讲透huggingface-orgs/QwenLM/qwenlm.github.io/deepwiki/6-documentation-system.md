<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwenlm.github.io · page 6 Documentation System · fetched 2026-11-18 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/js/custom.js](assets/js/custom.js)
- [config.yml](config.yml)
- [content/_index.md](content/_index.md)
- [layouts/shortcodes/example.html](layouts/shortcodes/example.html)
- [themes/PaperMod/assets/css/common/404.css](themes/PaperMod/assets/css/common/404.css)
- [themes/PaperMod/assets/css/common/header.css](themes/PaperMod/assets/css/common/header.css)
- [themes/PaperMod/assets/css/common/post-single.css](themes/PaperMod/assets/css/common/post-single.css)
- [themes/PaperMod/layouts/404.html](themes/PaperMod/layouts/404.html)
- [themes/PaperMod/layouts/partials/footer.html](themes/PaperMod/layouts/partials/footer.html)
- [themes/PaperMod/layouts/partials/head.html](themes/PaperMod/layouts/partials/head.html)
- [themes/PaperMod/layouts/partials/hero.html](themes/PaperMod/layouts/partials/hero.html)

</details>



This document covers the technical architecture and implementation of the Hugo-based documentation website that serves as the primary information hub for the Qwen model family. The system combines static site generation with interactive components to provide comprehensive model documentation, examples, and resources.

For information about the actual content structure and model documentation, see [Core Model Families](#2) and [Specialized Model Variants](#3).

## Site Architecture Overview

The documentation system is built on Hugo static site generator with the PaperMod theme as its foundation, enhanced with custom styling and interactive components.

### Core Technology Stack

```mermaid
graph TB
    subgraph "Content Sources"
        ContentMD["content/*.md files"]
        ConfigYML["config.yml"]
        ExampleJSON["JSON Example Data"]
    end
    
    subgraph "Hugo Processing"
        HugoEngine["Hugo Static Site Generator"]
        PaperModTheme["PaperMod Theme"]
        CustomShortcodes["Custom Shortcodes"]
    end
    
    subgraph "Asset Pipeline"
        CustomCSS["Custom CSS Extensions"]
        CustomJS["Interactive JavaScript"]
        StaticAssets["Images and Resources"]
    end
    
    subgraph "Output"
        StaticSite["Generated Static Site"]
        GitHubPages["GitHub Pages Deployment"]
    end
    
    ContentMD --> HugoEngine
    ConfigYML --> HugoEngine
    ExampleJSON --> CustomShortcodes
    
    HugoEngine --> PaperModTheme
    CustomShortcodes --> HugoEngine
    
    CustomCSS --> HugoEngine
    CustomJS --> HugoEngine
    StaticAssets --> HugoEngine
    
    HugoEngine --> StaticSite
    StaticSite --> GitHubPages
```

Sources: [config.yml:1-207](), [layouts/shortcodes/example.html:1-44](), [assets/js/custom.js:1-46]()

## Configuration System

The site configuration is centralized in the Hugo configuration file, which defines site metadata, navigation structure, and theme parameters.

### Site Configuration Structure

| Configuration Category | Purpose | Key Parameters |
|------------------------|---------|----------------|
| Site Metadata | Basic site information | `baseURL`, `title`, `description` |
| Multilingual Support | Language-specific settings | `defaultContentLanguage`, `languages` |
| Navigation | Menu structure and links | `menu.main` |
| Theme Parameters | PaperMod customization | `params.*` |
| Build Settings | Hugo build configuration | `minify`, `markup`, `outputs` |

The configuration enables bilingual support with English as the primary language and simplified Chinese as secondary:

```yaml
languages:
  en:
    languageName: English
    weight: 1
  zh:
    languageName: 简体中文
    weight: 2
```

Sources: [config.yml:16-28]()

### Navigation Menu Configuration

The main navigation is defined in the configuration file with weighted menu items:

```yaml
menu:
  main:
    - identifier: blog
      name: Blog
      url: /blog/
      weight: 20
    - identifier: publication
      name: Publication
      url: /publication
      weight: 30
```

Sources: [config.yml:153-186]()

## Theme System and Customization

The documentation system extends the PaperMod theme with custom styling and layout modifications to create a unique visual identity for the Qwen project.

### Theme Extension Architecture

```mermaid
graph TB
    subgraph "Base Theme"
        PaperModCore["PaperMod Core Theme"]
        PaperModLayouts["PaperMod Layouts"]
        PaperModCSS["PaperMod Base CSS"]
    end
    
    subgraph "Custom Extensions"
        CustomLayouts["Custom Layout Overrides"]
        PostSingleCSS["themes/PaperMod/assets/css/common/post-single.css"]
        HeaderCSS["themes/PaperMod/assets/css/common/header.css"]
        NotFoundCSS["themes/PaperMod/assets/css/common/404.css"]
    end
    
    subgraph "Interactive Components"
        ExampleShortcode["layouts/shortcodes/example.html"]
        CustomJS["assets/js/custom.js"]
        HeroPartial["themes/PaperMod/layouts/partials/hero.html"]
    end
    
    PaperModCore --> CustomLayouts
    PaperModCSS --> PostSingleCSS
    PaperModCSS --> HeaderCSS
    PaperModCSS --> NotFoundCSS
    
    CustomLayouts --> ExampleShortcode
    ExampleShortcode --> CustomJS
    PaperModLayouts --> HeroPartial
```

Sources: [themes/PaperMod/assets/css/common/post-single.css:1-598](), [themes/PaperMod/assets/css/common/header.css:1-304](), [themes/PaperMod/layouts/partials/hero.html:1-90]()

### Post Content Styling

The post styling system provides extensive customization for content presentation, including special handling for wide content, code blocks, and interactive elements.

Key styling features include:
- **Wide Content Support**: Special `.wide` class for full-width content sections
- **Example Containers**: Custom styling for interactive example galleries
- **Button Components**: Styled action buttons with external link indicators
- **Typography Hierarchy**: Custom font families and sizing for headers

```css
.post-content .wide {
    position: relative;
    max-width: var(--wide-width);
    width: 93.3333333333vw;
    margin-left: calc(50% - 46.6666666667vw);
}
```

Sources: [themes/PaperMod/assets/css/common/post-single.css:41-52]()

### Hero Section Customization

The hero section provides dynamic background support and responsive design for landing pages:

```mermaid
graph LR
    subgraph "Hero Components"
        HeroContainer["hero-container"]
        HeroBackground["hero-background"]
        HeroContent["hero-content"]
    end
    
    subgraph "Background Options"
        GradientBG["Gradient Background"]
        ImageBG["Background Image"]
        BlurEffect["Backdrop Blur"]
    end
    
    subgraph "Content Types"
        HomeContent["Home Page Title/Description"]
        PageContent["Single Page Headers"]
        SectionContent["Section/Taxonomy Headers"]
    end
    
    HeroContainer --> HeroBackground
    HeroContainer --> HeroContent
    
    HeroBackground --> GradientBG
    HeroBackground --> ImageBG
    HeroBackground --> BlurEffect
    
    HeroContent --> HomeContent
    HeroContent --> PageContent
    HeroContent --> SectionContent
```

Sources: [themes/PaperMod/layouts/partials/hero.html:1-90](), [content/_index.md:1-19]()

## Interactive Components System

The documentation system includes custom interactive components for enhanced user experience, particularly for showcasing model examples and capabilities.

### Example Gallery Component

The example shortcode system enables dynamic content presentation with navigation controls:

```html
{{< example data="example-data.json" next="true" scroll="true" >}}
```

The shortcode processes JSON data files to create interactive example galleries with the following features:

| Parameter | Purpose | Behavior |
|-----------|---------|----------|
| `data` | JSON data file path | Loads example content from page resources |
| `next` | Navigation controls | Adds next/previous buttons for multi-example sets |
| `scroll` | Scrollable content | Enables vertical scrolling for long examples |
| `hide` | Initial visibility | Controls whether examples are initially hidden |

Sources: [layouts/shortcodes/example.html:1-44]()

### Interactive JavaScript Features

The custom JavaScript system provides enhanced navigation and example gallery functionality:

```mermaid
graph TB
    subgraph "Navigation Effects"
        ScrollDetection["Scroll Detection"]
        NavbarStyling["Dynamic Navbar Styling"]
        ShadowEffect["Shadow Application"]
    end
    
    subgraph "Example Gallery System"
        ExampleDetection["Example Container Detection"]
        NavigationSetup["Next/Previous Button Setup"]
        ContentSwitching["Dynamic Content Switching"]
    end
    
    subgraph "User Interactions"
        ScrollEvents["document.addEventListener('scroll')"]
        ClickEvents["button.addEventListener('click')"]
        DOMReady["DOMContentLoaded events"]
    end
    
    ScrollEvents --> ScrollDetection
    ScrollDetection --> NavbarStyling
    NavbarStyling --> ShadowEffect
    
    DOMReady --> ExampleDetection
    ExampleDetection --> NavigationSetup
    ClickEvents --> ContentSwitching
```

Sources: [assets/js/custom.js:1-46]()

The gallery system automatically detects multiple example containers and sets up navigation:

```javascript
const examples = document.querySelectorAll(".example-container");
examples.forEach((example) => {
    const elements = example.querySelectorAll(".example-content");
    // Setup navigation for multi-example sets
});
```

Sources: [assets/js/custom.js:20-30]()

## Content Processing Pipeline

The system processes various content types through Hugo's pipeline, with special handling for multilingual content and interactive examples.

### Content Type Processing

```mermaid
graph LR
    subgraph "Content Sources"
        MarkdownPages["Markdown Content Pages"]
        JSONExamples["JSON Example Data"]
        StaticResources["Static Assets"]
    end
    
    subgraph "Hugo Processing"
        FrontmatterParsing["Frontmatter Parsing"]
        MarkdownRendering["Markdown Rendering"]
        ShortcodeProcessing["Shortcode Processing"]
        AssetPipeline["Asset Pipeline"]
    end
    
    subgraph "Output Generation"
        HTMLPages["Generated HTML Pages"]
        ProcessedAssets["Processed Assets"]
        JSONIndex["Search Index"]
    end
    
    MarkdownPages --> FrontmatterParsing
    MarkdownPages --> MarkdownRendering
    JSONExamples --> ShortcodeProcessing
    StaticResources --> AssetPipeline
    
    FrontmatterParsing --> HTMLPages
    MarkdownRendering --> HTMLPages
    ShortcodeProcessing --> HTMLPages
    AssetPipeline --> ProcessedAssets
    
    HTMLPages --> JSONIndex
```

Sources: [config.yml:189-207](), [themes/PaperMod/layouts/partials/head.html:1-172]()

### Asset Pipeline Configuration

The Hugo asset pipeline is configured to optimize CSS and JavaScript delivery:

```yaml
minify:
  disableXML: true
  minifyOutput: true

assets:
  disable_hljs: true
  disable_fingerprinting: false
  disable_scroll_bar_style: false
```

Sources: [config.yml:30-76]()

## Deployment Architecture

The system uses GitHub Actions for continuous deployment to GitHub Pages, with automatic building and publishing when content changes are pushed to the repository.

### Build and Deployment Flow

```mermaid
graph TB
    subgraph "Source Control"
        GitHubRepo["GitHub Repository"]
        ContentChanges["Content Updates"]
        ConfigChanges["Configuration Changes"]
    end
    
    subgraph "CI/CD Pipeline"
        GitHubActions["GitHub Actions Workflow"]
        HugoBuild["Hugo Site Build"]
        AssetProcessing["Asset Optimization"]
    end
    
    subgraph "Hosting"
        GitHubPages["GitHub Pages"]
        CDNDelivery["Content Delivery"]
        DomainServing["qwenlm.github.io"]
    end
    
    ContentChanges --> GitHubActions
    ConfigChanges --> GitHubActions
    
    GitHubActions --> HugoBuild
    HugoBuild --> AssetProcessing
    
    AssetProcessing --> GitHubPages
    GitHubPages --> CDNDelivery
    CDNDelivery --> DomainServing
```

Sources: [config.yml:1](), [themes/PaperMod/layouts/partials/footer.html:1-151]()

The site configuration specifies the base URL and production settings:

```yaml
baseURL: "https://qwenlm.github.io/"
env: production
googleAnalytics: G-NMEMBZ8R90
```

Sources: [config.yml:1](), [config.yml:35](), [config.yml:14]()

---

