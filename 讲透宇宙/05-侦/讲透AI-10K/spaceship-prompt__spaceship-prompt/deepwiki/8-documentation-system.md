<!-- source: DeepWiki mcp.deepwiki.com · repo spaceship-prompt/spaceship-prompt · page 8 Documentation System · fetched 2026-11-19 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [crowdin.yml](crowdin.yml)
- [docs/assets/styles/announce.css](docs/assets/styles/announce.css)
- [docs/assets/styles/companies.css](docs/assets/styles/companies.css)
- [docs/assets/styles/hero.css](docs/assets/styles/hero.css)
- [docs/assets/styles/themes.css](docs/assets/styles/themes.css)
- [docs/config/prompt.md](docs/config/prompt.md)
- [docs/overrides/index.html](docs/overrides/index.html)
- [docs/overrides/main.html](docs/overrides/main.html)
- [docs/registry/internal.json](docs/registry/internal.json)
- [docs/sections/index.md](docs/sections/index.md)
- [docs/sections/uv.md](docs/sections/uv.md)
- [mkdocs.yml](mkdocs.yml)
- [requirements.txt](requirements.txt)

</details>



The Spaceship Prompt documentation system provides comprehensive documentation for users and contributors. This page details how the documentation is structured, built, and translated, focusing on the technical aspects of the documentation infrastructure rather than the content itself.

## Overview

Spaceship Prompt uses [MkDocs](https://www.mkdocs.org/) with the Material theme to generate its documentation website. The system supports multiple languages, has a consistent section format, and provides various navigation features to help users find the information they need.

Sources: [mkdocs.yml:1-129](), [requirements.txt:1-4]()

## Documentation Architecture

```mermaid
flowchart TB
    subgraph "Documentation Source"
        A["Markdown Files"]
        B["Navigation Structure"]
        C["Configuration"]
        D["Assets"]
        E["Overrides"]
    end

    subgraph "Build System"
        F["MkDocs"]
        G["Plugins"]
        H["Theme"]
    end

    subgraph "Output"
        I["Static HTML Site"]
        J["Multi-language Versions"]
        K["Search Index"]
    end

    A --> F
    B --> F
    C --> F
    D --> F
    E --> F
    
    F --> G
    F --> H
    
    G --> I
    H --> I
    
    I --> J
    I --> K
```

Sources: [mkdocs.yml:1-13](), [requirements.txt:1-4]()

The documentation system is centered around MkDocs, a static site generator specifically designed for documentation websites. The core components include:

1. **MkDocs Core**: Processes Markdown files and generates HTML
2. **Material Theme**: Provides the visual styling and components
3. **Configuration**: Defined in `mkdocs.yml`
4. **Content**: Written in Markdown files organized in the `docs/` directory
5. **Custom Overrides**: Templates in `docs/overrides/` to extend the theme

### Key Technologies

| Component | Purpose | File |
|-----------|---------|------|
| MkDocs | Static site generator | `requirements.txt` |
| Material Theme | Modern UI theme | `mkdocs.yml:11-40` |
| mkdocs-static-i18n | Internationalization support | `requirements.txt` |
| mkdocs-redirects | URL redirection | `requirements.txt` |
| Crowdin | Translation management | `crowdin.yml` |

Sources: [mkdocs.yml:11-40](), [requirements.txt:1-4](), [crowdin.yml:1-13]()

## Content Organization

The documentation content follows a hierarchical structure defined in the `nav` section of `mkdocs.yml`:

```mermaid
flowchart TD
    A["Home"] --> B["Getting Started"]
    A --> C["Configuration"]
    A --> D["Built-in Sections"]
    A --> E["Advanced"]
    A --> F["Registry"]
    A --> G["FAQ"]
    A --> H["Blog"]
    A --> I["Contribute"]
    
    C --> C1["Introduction"]
    C --> C2["Prompt Configuration"]
    C --> C3["Loading Custom Sections"]
    
    D --> D1["User Section"]
    D --> D2["Directory Section"]
    D --> D3["Git Section"]
    D --> D4["...Other Sections"]
    
    E --> E1["Creating Custom Sections"]
    E --> E2["Per-directory Configuration"]
    E --> E3["API"]
    
    E3 --> E3A["Environment"]
    E3 --> E3B["Sections"]
    E3 --> E3C["General Utilities"]
    E3 --> E3D["Testing Kit"]
```

Sources: [mkdocs.yml:41-127]()

Each section of documentation corresponds to a specific aspect of the Spaceship Prompt system. The sections are organized into a hierarchy that reflects the structure of the prompt system and user workflow.

### Section Documentation Format

Each built-in section of Spaceship Prompt has its own documentation page following a consistent format:

1. **Title** - The name of the section
2. **Description** - A brief explanation of what the section displays
3. **Configuration Options** - A table of environment variables that control the section's behavior

Example from the UV section:

```
# uv-managed virtualenv (uv)

!!! important "This section is rendered asynchronously by default"

!!! info
    [**uv**](https://docs.astral.sh/uv/) is a workflow tool, written in Rust.

The `uv` section displays the version of the Python inside the `.venv` environment created by `uv` at the root of the project.

...

## Options

| Variable              |              Default               | Meaning                             |
| :-------------------- | :--------------------------------: | ----------------------------------- |
| `SPACESHIP_UV_SHOW`   |               `true`               | Show section                        |
| `SPACESHIP_UV_ASYNC`  |               `true`               | Render section asynchronously       |
...
```

Sources: [docs/sections/uv.md:1-25](), [docs/config/prompt.md:1-32]()

## Internationalization System

Spaceship Prompt's documentation is translated into multiple languages using a combination of MkDocs plugins and Crowdin for translation management.

```mermaid
flowchart LR
    subgraph "English Source"
        A["Markdown Files"]
    end
    
    subgraph "Translation Process"
        B["Crowdin"]
        C["Pull Request"]
    end
    
    subgraph "Build Process"
        D["mkdocs-static-i18n"]
        E["Language Folders"]
    end
    
    subgraph "Output"
        F["Multi-language Site"]
        G["Language Selector"]
    end
    
    A --> B
    B --> C
    C --> E
    
    E --> D
    D --> F
    F --> G
```

Sources: [mkdocs.yml:189-231](), [crowdin.yml:1-13]()

The internationalization system includes:

1. **Supported Languages**:
   - English (default)
   - German
   - French
   - Ukrainian
   - Chinese

2. **Translation Workflow**:
   - Source files are uploaded to Crowdin
   - Translators contribute translations
   - Completed translations are pulled via PRs
   - Files are organized in language-specific folders (`docs/de/`, `docs/fr/`, etc.)

3. **Build Configuration**:
   - The `mkdocs-static-i18n` plugin processes the files
   - Language-specific navigation is generated
   - A language selector is displayed in the UI

### Crowdin Configuration

Crowdin is configured to:
- Pull request title: "docs(i18n): New Crowdin updates"
- Add labels: "docs", "translations"
- Commit message format: "docs(i18n): New translations for %original_file_name% (%language%)"
- Source files: `/docs/**/*.md` (excluding already translated files and blog posts)
- Translation pattern: `/docs/%two_letters_code%/**/%original_file_name%`

Sources: [crowdin.yml:1-13]()

## Theme and Styling

The documentation uses the Material theme for MkDocs with custom styling and overrides.

```mermaid
flowchart TD
    A["mkdocs-material Theme"] --> B["Custom Overrides"]
    A --> C["Custom Styles"]
    
    B --> B1["main.html"]
    B --> B2["index.html"]
    
    C --> C1["themes.css"]
    C --> C2["hero.css"]
    C --> C3["companies.css"]
    C --> C4["announce.css"]
    C --> C5["embed.css"]
    C --> C6["registry.css"]
    
    B1 --> D["Page Layout"]
    B2 --> E["Homepage"]
    
    C1 --> F["Color Schemes"]
    C2 --> G["Hero Section"]
    C3 --> H["Companies Section"]
    C4 --> I["Announcement Bar"]
```

Sources: [mkdocs.yml:11-40](), [mkdocs.yml:164-170](), [docs/overrides/main.html:1-61](), [docs/overrides/index.html:1-63](), [docs/assets/styles/themes.css:1-30](), [docs/assets/styles/hero.css:1-96](), [docs/assets/styles/companies.css:1-49](), [docs/assets/styles/announce.css:1-25]()

### Theme Customizations

1. **Colors and Palette**:
   - Primary color: Dark purple (#221c3e)
   - Accent color: Red (#c34435)
   - Both light and dark modes supported

2. **Navigation Features**:
   - Section navigation
   - Tabbed navigation
   - Table of contents integration
   - Search highlighting

3. **Custom Components**:
   - Hero section on homepage
   - Companies showcase
   - Announcement bar (currently showing support for Ukraine)
   - Section registry with search

Sources: [mkdocs.yml:11-40](), [docs/assets/styles/themes.css:1-30]()

## Registry System

The documentation includes a registry of all available sections, both built-in and external.

```mermaid
flowchart LR
    A["internal.json"] --> B["Registry System"]
    C["External Registry"] --> B
    
    B --> D["Search Functionality"]
    B --> E["Section Listing"]
    
    D --> F["Immediate Filtering"]
    E --> G["Section Categorization"]
    
    F --> H["User Interface"]
    G --> H
```

Sources: [docs/registry/internal.json:1-389](), [docs/sections/index.md:1-14](), [mkdocs.yml:174]()

The registry system consists of:

1. **Internal Registry**: JSON file listing all built-in sections
2. **Section Metadata**:
   - Name
   - URL
   - Description
   - Internal flag

3. **Search Interface**: JavaScript-powered search functionality that filters sections as you type
4. **Section Listings**: Categorized displays of available sections

Sources: [docs/registry/internal.json:1-389](), [docs/sections/index.md:1-14]()

## Build and Deployment Process

```mermaid
flowchart TD
    A["Source Files"] --> B["MkDocs Build"]
    B --> C["Static HTML Site"]
    C --> D["Netlify Deployment"]
    
    E["Markdown Extensions"] --> B
    F["Plugins"] --> B
    G["Theme Configuration"] --> B
    
    B --> H["Multi-language Versions"]
    B --> I["Search Index"]
    B --> J["Redirects"]
```

Sources: [mkdocs.yml:129-188](), [docs/overrides/main.html:35-40]()

The build process involves:

1. **MkDocs Build**: Converting Markdown to HTML
2. **Markdown Extensions**:
   - Code highlighting with PyMdown Extensions
   - Table support
   - Admonitions (notes, warnings)
   - Tabbed content

3. **Plugins**:
   - Search (with multi-language support)
   - Redirects for URL migrations
   - Internationalization

4. **Deployment**: The site is deployed to Netlify as mentioned in the footer

Sources: [mkdocs.yml:129-188](), [mkdocs.yml:176-188]()

## Analytics and Tracking

The documentation uses two analytics solutions:

1. **Google Analytics**: Configured in `mkdocs.yml`
2. **Self-hosted Umami**: Added via custom override in `main.html`

This provides insights into documentation usage while respecting user privacy.

Sources: [mkdocs.yml:152-155](), [docs/overrides/main.html:50-60]()

## Contributing to Documentation

The documentation system is designed to be contributor-friendly:

1. **Markdown Format**: All content is written in Markdown
2. **Consistent Structure**: Section documentation follows a standardized format
3. **Translation System**: Crowdin makes contributing translations accessible
4. **GitHub Integration**: Pull requests for documentation changes follow the same process as code changes

The project welcomes contributions to documentation improvements, translations, and section additions.

Sources: [crowdin.yml:1-13](), [.github/FUNDING.yml:1-10]()

## Summary

The Spaceship Prompt documentation system is a comprehensive solution built on modern documentation tools. It provides multilingual support, consistent section documentation, and an intuitive navigation structure to help users understand and configure the prompt.

The system balances technical depth with accessibility, making it useful for both new users and advanced contributors. The use of MkDocs with the Material theme creates a responsive, searchable, and visually appealing documentation site.

---

