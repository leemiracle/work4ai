<!-- source: DeepWiki mcp.deepwiki.com · repo ananthakumaran/paisa · page 6 Documentation System · fetched 2026-11-12 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [docs/blog/posts/localization.md](docs/blog/posts/localization.md)
- [docs/faq.md](docs/faq.md)
- [docs/getting-started/installation.md](docs/getting-started/installation.md)
- [docs/getting-started/tutorial.md](docs/getting-started/tutorial.md)
- [docs/images/logo.svg](docs/images/logo.svg)
- [docs/index.md](docs/index.md)
- [docs/lexer/hook.py](docs/lexer/hook.py)
- [docs/lexer/ledger.py](docs/lexer/ledger.py)
- [docs/lexer/query.py](docs/lexer/query.py)
- [docs/lexer/sheet.py](docs/lexer/sheet.py)
- [docs/manifesto.md](docs/manifesto.md)
- [docs/reference/accounts.md](docs/reference/accounts.md)
- [docs/reference/allocation-targets.md](docs/reference/allocation-targets.md)
- [docs/reference/analysis.md](docs/reference/analysis.md)
- [docs/reference/budget.md](docs/reference/budget.md)
- [docs/reference/bulk-edit.md](docs/reference/bulk-edit.md)
- [docs/reference/commodities.md](docs/reference/commodities.md)
- [docs/reference/journal.md](docs/reference/journal.md)
- [docs/reference/ledger-cli.md](docs/reference/ledger-cli.md)
- [docs/reference/recurring.md](docs/reference/recurring.md)
- [docs/reference/sheets.md](docs/reference/sheets.md)
- [docs/stylesheets/extra.css](docs/stylesheets/extra.css)
- [internal/scraper/stock/alphavantage.go](internal/scraper/stock/alphavantage.go)
- [mkdocs.yml](mkdocs.yml)
- [overrides/main.html](overrides/main.html)

</details>



The Paisa project uses a documentation framework built on **MkDocs** to create a comprehensive user-facing documentation website. This document describes the architecture, configuration, and processes involved in building and maintaining the Paisa documentation system.

## Documentation Architecture

The documentation system follows a static site generation model where Markdown files are processed through MkDocs to produce HTML documentation.

### Components Flow

```mermaid
flowchart TD
    markdown["Markdown Files\n(docs/*.md)"] --> mkdocs["MkDocs Build Engine"]
    config["Configuration\n(mkdocs.yml)"] --> mkdocs
    assets["Assets\n(CSS/JS/Images)"] --> mkdocs
    extensions["Markdown Extensions\n(pymdownx.*)"] --> mkdocs
    mkdocs --> site["Static HTML Site"]
    site --> deployment["GitHub Pages Deployment"]
    
    subgraph "Content Authors"
        markdown
    end
    
    subgraph "Build Process"
        mkdocs["mkdocs-material"]
        config["mkdocs.yml"]
        extensions["pymdownx extensions"]
        assets["extra.css / extra.js"]
    end
    
    subgraph "Distribution"
        site
        deployment["gh-pages branch"]
    end
```

Sources: [mkdocs.yml:1-168](), [.github/workflows/docs.yml:1-26]()

### File Structure

```mermaid
flowchart TD
    root["Project Root"] --> docs["docs/"]
    root --> config["mkdocs.yml"]
    root --> ci[".github/workflows/docs.yml"]
    
    docs --> index["index.md"]
    docs --> getting["getting-started/"]
    docs --> reference["reference/"]
    docs --> blog["blog/"]
    docs --> styles["stylesheets/extra.css"]
    docs --> images["images/"]
    docs --> lexer["lexer/"]
    
    getting --> installation["installation.md"]
    getting --> tutorial["tutorial.md"]
    
    reference --> accounts["accounts.md"]
    reference --> commodities["commodities.md"]
    reference --> journal["journal.md"]
    reference --> sheets["sheets.md"]
    
    lexer --> hook["hook.py"]
```

Sources: [mkdocs.yml:7-42](), [docs/index.md:1-100](), [docs/stylesheets/extra.css:1-32]()

## MkDocs Configuration

The documentation system is configured through the `mkdocs.yml` file, which defines all aspects of how the site is generated.

### Site Information
The project metadata, including the site name, URL, and repository links, are defined at the root of the configuration.
[mkdocs.yml:1-6]()

### Navigation Structure
The navigation menu is defined hierarchically in the `nav` section. It organizes content into logical sections such as "Getting Started", "Reference", and "Blog".
[mkdocs.yml:7-42]()

For details on the content of these sections, see [User Documentation](#6.1).

### Theme Configuration
Paisa uses the `material` theme with extensive customizations. It supports both light (`default`) and dark (`slate`) palettes, toggled via the UI.
[mkdocs.yml:43-64]()

### Markdown Extensions
To support technical documentation needs, several extensions are enabled:
- **Footnotes**: For citations and references. [mkdocs.yml:83]()
- **Admonition**: For tips, warnings, and examples. [mkdocs.yml:96]()
- **Superfences**: For Mermaid diagram support. [mkdocs.yml:107-110]()
- **Custom Lexer**: A Python hook at `docs/lexer/hook.py` is used to provide syntax highlighting for Ledger-specific files. [mkdocs.yml:168]()

## Document Structure and Authoring

### Front Matter
Documentation pages use YAML front matter to control page-level settings, such as hiding the table of contents or setting SEO descriptions.
[docs/index.md:1-6](), [docs/reference/accounts.md:1-3]()

### Content Formatting Features
- **Tabbed Content**: Used extensively for platform-specific installation steps (Linux, Mac, Windows). [docs/getting-started/installation.md:14-47]()
- **Mermaid Diagrams**: Used to visualize financial data flows, such as account hierarchy. [docs/reference/accounts.md:39-46]()
- **Mathematical Expressions**: Supported via sheets documentation for financial calculations. [docs/reference/sheets.md:27-39]()

## Styling and Custom Components

### CSS Variables
The documentation employs CSS variables in `docs/stylesheets/extra.css` to ensure consistent coloring for different account types (Assets, Expenses, etc.) across the site.
[docs/stylesheets/extra.css:17-32]()

### Feature Highlights
The home page (`index.md`) uses custom HTML classes like `hero` and `feature-card` to create a modern landing page experience.
[docs/index.md:8-12](), [docs/stylesheets/extra.css:56-92]()

## Build and Deployment Process

### Continuous Integration
Documentation is automatically built and deployed using GitHub Actions. The workflow is triggered on pushes to `docs/*` branches or new tags.
[.github/workflows/docs.yml:1-10]()

### Build Pipeline
The pipeline uses **Nix** to ensure a reproducible build environment. The static site is generated via `make publish` and deployed to the `gh-pages` branch.
[.github/workflows/docs.yml:16-26]()

For details on the automation steps, see [Documentation Build Pipeline](#6.2).

## Sub-pages

### [User Documentation](#6.1)
Overview of the user-facing documentation structure, including the Tutorial, Reference guides for Accounts and Commodities, and the FAQ.

### [Documentation Build Pipeline](#6.2)
Detailed explanation of how the MkDocs-based site is built using Nix, customized with Python hooks, and deployed via GitHub Actions.

Sources: [mkdocs.yml:1-168](), [.github/workflows/docs.yml:1-26](), [docs/stylesheets/extra.css:1-32]()

---

