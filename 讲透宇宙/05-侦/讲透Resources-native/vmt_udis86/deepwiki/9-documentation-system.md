<!-- source: DeepWiki mcp.deepwiki.com · repo vmt/udis86 · page 9 Documentation System · fetched 2026-11-16 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Makefile.am](docs/Makefile.am)
- [docs/manual/Makefile.am](docs/manual/Makefile.am)
- [docs/manual/static/udis86.css](docs/manual/static/udis86.css)
- [docs/x86/Makefile.am](docs/x86/Makefile.am)

</details>



## Purpose and Scope

The Documentation System manages the generation and presentation of udis86's user documentation using Sphinx. This system converts reStructuredText source files into multiple output formats including HTML and GNU Info pages, with custom styling and integrated build process management.

For information about the instruction definition XML files that serve as reference documentation, see [Instruction Definition System](#5). For details about the testing documentation generation, see [Testing Framework](#8).

## Architecture Overview

The documentation system consists of three main components: source management, build pipeline, and output generation. The system is integrated into the project's autotools build system with conditional Sphinx support.

```mermaid
graph TB
    subgraph "Documentation Sources"
        RST["RST Source Files<br/>docs/manual/*.rst"]
        CONF["conf.py<br/>Sphinx Configuration"]
        CSS["static/udis86.css<br/>Custom Styling"]
        XML["docs/x86/optable.xml<br/>Instruction Reference"]
    end
    
    subgraph "Build System Integration"
        MAKEFILE["docs/manual/Makefile.am<br/>Build Rules"]
        CONFIGURE["configure.ac<br/>Sphinx Detection"]
        SPHINX_BUILD["sphinx-build<br/>Documentation Generator"]
    end
    
    subgraph "Output Formats"
        HTML["HTML Documentation<br/>docs/manual/html/"]
        TEXINFO["TeXinfo Output<br/>docs/manual/texinfo/"]
        INFO["udis86.info<br/>GNU Info Pages"]
    end
    
    RST --> SPHINX_BUILD
    CONF --> SPHINX_BUILD
    CSS --> HTML
    MAKEFILE --> SPHINX_BUILD
    CONFIGURE --> MAKEFILE
    SPHINX_BUILD --> HTML
    SPHINX_BUILD --> TEXINFO
    TEXINFO --> INFO
    XML --> HTML
```

Sources: [docs/manual/Makefile.am:1-57](), [docs/Makefile.am:1-3](), [docs/x86/Makefile.am:1-5]()

## Documentation Build Process

The build process uses Sphinx with conditional availability checking. When Sphinx is available, the system generates both HTML and Info documentation. Without Sphinx, users receive guidance to install it or use online documentation.

```mermaid
flowchart TD
    START["make html-local"]
    CHECK["HAVE_SPHINX_DOC<br/>configure check"]
    BUILD_HTML["sphinx-build -b html<br/>Generate HTML"]
    BUILD_TEXINFO["sphinx-build -b texinfo<br/>Generate TeXinfo"]
    MAKEINFO["makeinfo<br/>Create .info files"]
    ERROR["Display Sphinx<br/>installation message"]
    DONE["Documentation Ready"]
    
    START --> CHECK
    CHECK -->|"Sphinx Available"| BUILD_HTML
    CHECK -->|"No Sphinx"| ERROR
    BUILD_HTML --> BUILD_TEXINFO
    BUILD_TEXINFO --> MAKEINFO
    MAKEINFO --> DONE
    ERROR --> DONE
```

### Build Targets and Rules

The documentation system provides several build targets managed through `Makefile.am`:

| Target | Purpose | Dependency |
|--------|---------|------------|
| `html-local` | Generate HTML documentation | Sphinx available |
| `udis86.info` | Create GNU Info pages | RST sources |
| `check-local` | Validation after HTML build | `html-local` |
| `install-info-local` | Install Info pages | `udis86.info` |
| `clean-local` | Remove generated files | None |

Sources: [docs/manual/Makefile.am:22-56]()

## Documentation Structure

The documentation source files are organized in a hierarchical structure with specific roles:

```mermaid
graph TB
    subgraph "RST Sources"
        INDEX["index.rst<br/>Main Documentation Index"]
        GETSTARTED["getstarted.rst<br/>Getting Started Guide"]
        LIBUDIS86["libudis86.rst<br/>Library API Reference"]
    end
    
    subgraph "Configuration"
        CONF_PY["conf.py<br/>Sphinx Configuration<br/>• Project metadata<br/>• Extension settings<br/>• Theme configuration"]
    end
    
    subgraph "Static Assets"
        CSS_STATIC["static/<br/>• udis86.css<br/>• Custom styling"]
    end
    
    subgraph "Distribution Files"
        EXTRA_DIST["EXTRA_DIST<br/>• All RST sources<br/>• Pre-built udis86.info<br/>• Configuration files<br/>• Static assets"]
    end
    
    INDEX --> CONF_PY
    GETSTARTED --> CONF_PY
    LIBUDIS86 --> CONF_PY
    CONF_PY --> CSS_STATIC
    INDEX --> EXTRA_DIST
    GETSTARTED --> EXTRA_DIST
    LIBUDIS86 --> EXTRA_DIST
    CONF_PY --> EXTRA_DIST
    CSS_STATIC --> EXTRA_DIST
```

Sources: [docs/manual/Makefile.am:3-16]()

## Styling and Presentation

The documentation uses custom CSS styling that overrides the default Sphinx theme. The styling system provides consistent visual presentation across all documentation formats.

### CSS Architecture

The styling system layers custom definitions over the base Pyramid theme:

```mermaid
graph LR
    subgraph "Style Layers"
        PYRAMID["pyramid.css<br/>Base Theme"]
        UDIS86_CSS["udis86.css<br/>Project Overrides"]
    end
    
    subgraph "Style Categories"
        LAYOUT["Layout Styles<br/>• 840px width<br/>• Centered alignment<br/>• Border radius"]
        TYPOGRAPHY["Typography<br/>• Arial font family<br/>• Monospace code<br/>• Font weights"]
        COLORS["Color Scheme<br/>• Background #e8ecef<br/>• Borders #bbb<br/>• Text #000"]
        LINKS["Link Styling<br/>• Subtle underlines<br/>• Hover effects<br/>• Color transitions"]
    end
    
    PYRAMID --> UDIS86_CSS
    UDIS86_CSS --> LAYOUT
    UDIS86_CSS --> TYPOGRAPHY
    UDIS86_CSS --> COLORS
    UDIS86_CSS --> LINKS
```

### Key Styling Features

The custom styling provides several enhancements:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Fixed Width Layout | `width: 840px; margin: auto` | Consistent readability |
| Rounded Borders | `border-radius: 5px` | Modern appearance |
| Monospace Code | `font-family: 'Consolas', 'Deja Vu Sans Mono'` | Code readability |
| Subtle Link Styling | `border-bottom: 1px solid #eee` | Non-intrusive navigation |

Sources: [docs/manual/static/udis86.css:1-116]()

## Dependencies and Configuration

The documentation system integrates with the project's build configuration through autotools detection and conditional compilation.

### Sphinx Detection

The build system detects Sphinx availability during configuration:

```mermaid
graph TB
    CONFIGURE["configure.ac<br/>Sphinx Detection"]
    HAVE_SPHINX["HAVE_SPHINX_DOC<br/>Conditional Variable"]
    BUILD_WITH["Build with Sphinx<br/>Full Documentation"]
    BUILD_WITHOUT["Build without Sphinx<br/>Error Message Only"]
    FALLBACK["Fallback Message<br/>• Installation instructions<br/>• Online documentation URL<br/>• Version requirements"]
    
    CONFIGURE --> HAVE_SPHINX
    HAVE_SPHINX -->|"true"| BUILD_WITH
    HAVE_SPHINX -->|"false"| BUILD_WITHOUT
    BUILD_WITHOUT --> FALLBACK
```

### Error Handling

When Sphinx is unavailable, the system provides helpful guidance:

- Minimum version requirement: Sphinx 1.1.3 or above
- Installation reference: sphinx-doc.org
- Fallback documentation: http://udis86.sourceforge.net/
- Clear installation instructions for users

Sources: [docs/manual/Makefile.am:35-48]()

## Integration with Build System

The documentation system integrates seamlessly with the broader project build infrastructure through makefile hierarchies and distribution management.

```mermaid
graph TB
    subgraph "Top Level"
        TOP_MAKE["docs/Makefile.am<br/>SUBDIRS = x86 manual"]
    end
    
    subgraph "Manual Documentation"
        MANUAL_MAKE["docs/manual/Makefile.am<br/>• RST processing<br/>• Sphinx integration<br/>• Output generation"]
    end
    
    subgraph "Reference Documentation"
        X86_MAKE["docs/x86/Makefile.am<br/>• optable.xml distribution<br/>• XSL transformation"]
    end
    
    subgraph "Maintenance"
        MAINTAINER_CLEAN["MAINTAINERCLEANFILES<br/>• Makefile.in cleanup<br/>• Generated file removal"]
    end
    
    TOP_MAKE --> MANUAL_MAKE
    TOP_MAKE --> X86_MAKE
    MANUAL_MAKE --> MAINTAINER_CLEAN
    X86_MAKE --> MAINTAINER_CLEAN
```

Sources: [docs/Makefile.am:1-3](), [docs/manual/Makefile.am:18-20](), [docs/x86/Makefile.am:4-5]()