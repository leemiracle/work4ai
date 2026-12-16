<!-- source: DeepWiki mcp.deepwiki.com · repo lballabio/QuantLib · page 7 Documentation System · fetched 2026-11-12 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ChangeLog.txt](ChangeLog.txt)
- [Contributors.txt](Contributors.txt)
- [Docs/Makefile.am](Docs/Makefile.am)
- [Docs/pages/authors.docs](Docs/pages/authors.docs)
- [Docs/pages/datetime.docs](Docs/pages/datetime.docs)
- [Docs/pages/findiff.docs](Docs/pages/findiff.docs)
- [Docs/pages/fixedincome.docs](Docs/pages/fixedincome.docs)
- [Docs/pages/history.docs](Docs/pages/history.docs)
- [Docs/pages/index.docs](Docs/pages/index.docs)
- [Docs/pages/instruments.docs](Docs/pages/instruments.docs)
- [Docs/pages/lattices.docs](Docs/pages/lattices.docs)
- [Docs/pages/license.docs](Docs/pages/license.docs)
- [Docs/pages/math.docs](Docs/pages/math.docs)
- [Docs/pages/mcarlo.docs](Docs/pages/mcarlo.docs)
- [Docs/pages/processes.docs](Docs/pages/processes.docs)
- [Docs/pages/resources.docs](Docs/pages/resources.docs)
- [Docs/quantlib.doxy](Docs/quantlib.doxy)
- [Docs/quantlibextra.css](Docs/quantlibextra.css)
- [Docs/quantlibfooter.html](Docs/quantlibfooter.html)
- [Docs/quantlibheader.html](Docs/quantlibheader.html)
- [LICENSE.TXT](LICENSE.TXT)
- [News.md](News.md)
- [QuantLib.spec.in](QuantLib.spec.in)
- [ql/experimental/credit/cdo.hpp](ql/experimental/credit/cdo.hpp)
- [ql/qldefines.hpp](ql/qldefines.hpp)
- [ql/qldefines.hpp.cfg](ql/qldefines.hpp.cfg)

</details>



This document covers QuantLib's comprehensive documentation generation system, which uses Doxygen to create API reference documentation from source code comments and specialized documentation pages. The system includes custom styling, mathematical formula support, and automated build integration.

For information about the testing framework that validates code examples in documentation, see [Testing Framework](#5). For details about the CI/CD system that automates documentation builds, see [CI/CD System](#3.3).

## Architecture Overview

QuantLib's documentation system is built around Doxygen as the core documentation generator, with extensive customization for mathematical finance content and professional presentation.

```mermaid
graph TB
    subgraph "Input Sources"
        HPP["Header Files<br/>*.hpp"]
        DOCS["Documentation Pages<br/>*.docs"]
        EXAMPLES["Example Code<br/>Examples/*.cpp"]
        LICENSE["License Files<br/>LICENSE.TXT, Contributors.txt"]
    end

    subgraph "Configuration System"
        DOXYFILE["quantlib.doxy<br/>Main Doxygen Config"]
        MAKEFILE["Docs/Makefile.am<br/>Build Integration"]
        DEFINES["ql/qldefines.hpp<br/>Documentation Macros"]
    end

    subgraph "Styling & Templates"
        HEADER["quantlibheader.html<br/>Custom Header Template"]
        FOOTER["quantlibfooter.html<br/>Custom Footer Template"]
        CSS["quantlibextra.css<br/>Custom Styling"]
        IMAGES["images/<br/>Favicon, Graphics"]
    end

    subgraph "Processing Engine"
        DOXYGEN["Doxygen Processor<br/>Code Analysis & Generation"]
        MATHJAX["MathJax Integration<br/>Mathematical Formulas"]
        GRAPHVIZ["Graphviz Integration<br/>Class Diagrams"]
    end

    subgraph "Output"
        HTML["HTML Documentation<br/>html/ directory"]
        SEARCH["Search Index<br/>searchdata.xml"]
        DIAGRAMS["Class Diagrams<br/>*.png files"]
    end

    HPP --> DOXYGEN
    DOCS --> DOXYGEN
    EXAMPLES --> DOXYGEN
    LICENSE --> HTML

    DOXYFILE --> DOXYGEN
    DEFINES --> DOXYGEN
    MAKEFILE --> DOXYGEN

    HEADER --> DOXYGEN
    FOOTER --> DOXYGEN
    CSS --> HTML
    IMAGES --> HTML

    DOXYGEN --> HTML
    DOXYGEN --> SEARCH
    DOXYGEN --> DIAGRAMS

    MATHJAX --> HTML
    GRAPHVIZ --> DIAGRAMS
```

Sources: [Docs/quantlib.doxy:1-368](), [Docs/Makefile.am:1-41](), [ql/qldefines.hpp:1-222]()

## Doxygen Configuration System

The documentation system centers around a comprehensive Doxygen configuration that defines input processing, output generation, and customization options.

```mermaid
graph LR
    subgraph "Core Configuration"
        PROJECT["PROJECT_NAME: QuantLib<br/>PROJECT_BRIEF: quantitative finance<br/>PROJECT_NUMBER: ql_version"]
        INPUT["INPUT: ql_basepath/Docs/pages<br/>ql_basepath/ql"]
        PATTERNS["FILE_PATTERNS: *.docs, *.hpp, *.h<br/>EXCLUDE_PATTERNS: */all.hpp"]
    end

    subgraph "Documentation Features"
        ALIASES["ALIASES: warning, test, bug, deprecated"]
        MARKDOWN["MARKDOWN_SUPPORT: YES<br/>AUTOLINK_SUPPORT: YES"]
        MATH["USE_MATHJAX: YES<br/>MATHJAX_VERSION: MathJax_2"]
    end

    subgraph "Output Configuration"
        HTML_OUT["HTML_OUTPUT: html<br/>HTML_FILE_EXTENSION: .html"]
        SEARCH_EN["SEARCHENGINE: YES<br/>SERVER_BASED_SEARCH: NO"]
        DIAGRAMS["HAVE_DOT: YES<br/>CLASS_GRAPH: YES<br/>GRAPHICAL_HIERARCHY: YES"]
    end

    subgraph "Processing Options"
        EXTRACT["EXTRACT_ALL: NO<br/>HIDE_UNDOC_CLASSES: YES"]
        WARNINGS["WARNINGS: YES<br/>WARN_AS_ERROR: YES"]
        PREPROC["ENABLE_PREPROCESSING: YES<br/>PREDEFINED: __DOXYGEN__"]
    end

    PROJECT --> HTML_OUT
    INPUT --> EXTRACT
    PATTERNS --> PREPROC
    ALIASES --> MARKDOWN
    MARKDOWN --> MATH
    MATH --> SEARCH_EN
    SEARCH_EN --> DIAGRAMS
```

Sources: [Docs/quantlib.doxy:7-42](), [Docs/quantlib.doxy:125-141](), [Docs/quantlib.doxy:34-37]()

### Key Configuration Elements

| Configuration Group | Purpose | Key Settings |
|---------------------|---------|--------------|
| Project Settings | Basic project information | `PROJECT_NAME`, `PROJECT_BRIEF`, `PROJECT_NUMBER` |
| Input Processing | Source file handling | `INPUT`, `FILE_PATTERNS`, `RECURSIVE: YES` |
| Documentation Aliases | Special markup commands | `warning`, `test`, `bug`, `deprecated` |
| Mathematical Support | Formula rendering | `USE_MATHJAX: YES`, `MATHJAX_RELPATH` |
| Class Diagrams | Visual documentation | `HAVE_DOT: YES`, `CLASS_GRAPH: YES` |
| Search Integration | Documentation search | `SEARCHENGINE: YES`, `SEARCHDATA_FILE` |

Sources: [Docs/quantlib.doxy:34-37](), [Docs/quantlib.doxy:224-227](), [Docs/quantlib.doxy:329-364]()

## Build Process Integration

The documentation build process integrates with QuantLib's Autotools-based build system through specialized Makefile targets and dependency tracking.

```mermaid
flowchart TD
    START["make docs"] --> TIMESTAMP_CHECK{".time-stamp exists?"}
    
    TIMESTAMP_CHECK -->|No| COPY_FILES["Copy LICENSE.TXT, Contributors.txt"]
    TIMESTAMP_CHECK -->|Yes| CHECK_DEPS["Check Dependencies"]
    
    CHECK_DEPS --> DEPS_CHANGED{{"Dependencies Changed?"}}
    DEPS_CHANGED -->|Yes| COPY_FILES
    DEPS_CHANGED -->|No| DONE["Documentation Up-to-Date"]
    
    COPY_FILES --> PROCESS_CONFIG["sed: Replace ql_basepath, ql_version<br/>in quantlib.doxy"]
    PROCESS_CONFIG --> RUN_DOXYGEN["$(DOXYGEN) .quantlib.doxy"]
    
    RUN_DOXYGEN --> CLEANUP["Remove .quantlib.doxy<br/>Remove html/*.md5, html/*.map"]
    CLEANUP --> TOUCH_TIMESTAMP["touch .time-stamp"]
    TOUCH_TIMESTAMP --> DONE
    
    subgraph "Dependencies"
        CONFIG_DEPS["$(DOXYGEN_CONFIG)<br/>quantlib.doxy"]
        CUSTOM_DEPS["$(DOXYGEN_CUSTOM)<br/>CSS, HTML templates"]
        INPUT_DEPS["$(DOXYGEN_INPUT)<br/>*.hpp files, *.docs files"]
        LICENSE_DEP["../LICENSE.TXT"]
    end
    
    CONFIG_DEPS --> CHECK_DEPS
    CUSTOM_DEPS --> CHECK_DEPS
    INPUT_DEPS --> CHECK_DEPS
    LICENSE_DEP --> CHECK_DEPS
```

Sources: [Docs/Makefile.am:24-40](), [Docs/Makefile.am:8-11](), [Docs/Makefile.am:31-40]()

### Build System Components

The build process relies on several key components defined in the Makefile:

- **DOXYGEN_CONFIG**: `quantlib.doxy` - Main configuration file
- **DOXYGEN_CUSTOM**: Custom styling files (`quantlibextra.css`, `quantlibheader.html`, `quantlibfooter.html`)
- **DOXYGEN_INPUT**: Dynamically found `*.hpp` files and `*.docs` pages
- **BASEPATH**: Absolute path resolution for source file locations

Sources: [Docs/Makefile.am:8-13]()

## Customization and Styling System

QuantLib's documentation uses custom HTML templates and CSS to create a professional, branded appearance that integrates mathematical content effectively.

### HTML Template Structure

```mermaid
graph TB
    subgraph "quantlibheader.html"
        DOCTYPE["DOCTYPE html PUBLIC XHTML 1.0"]
        META["Meta Tags<br/>Content-Type, X-UA-Compatible, viewport"]
        TITLE_AREA["TITLEAREA<br/>Project name, number, brief"]
        BRANDING["QuantLib Branding<br/>Link to quantlib.org"]
        SEARCH_BOX["Search Integration<br/>$searchbox variable"]
    end

    subgraph "Content Area"
        DOXY_CONTENT["Doxygen Generated Content<br/>Classes, functions, documentation"]
    end

    subgraph "quantlibfooter.html"
        NAV_PATH["Navigation Path<br/>$navpath variable"]
        FOOTER_INFO["Generated by Doxygen<br/>$doxygenversion"]
    end

    DOCTYPE --> META
    META --> TITLE_AREA
    TITLE_AREA --> BRANDING
    BRANDING --> SEARCH_BOX
    SEARCH_BOX --> DOXY_CONTENT
    DOXY_CONTENT --> NAV_PATH
    NAV_PATH --> FOOTER_INFO
```

Sources: [Docs/quantlibheader.html:1-56](), [Docs/quantlibfooter.html:1-21]()

### Custom CSS Styling

The `quantlibextra.css` file provides custom styling focused on typography and branding:

| CSS Selector | Purpose | Key Properties |
|-------------|---------|----------------|
| `#projectname` | Main project title | `font-family: "Lato"`, `font-weight: 700`, `font-style: italic` |
| `#projectnumber` | Version information | `font-size: 60%`, `font-weight: 400` |
| `body, table, div, p, dl` | General content | `font: 300 16px/22px Lato,sans-serif` |
| `.title` | Section titles | `font-style: italic` |
| `table.directory` | File listings | `font: 400 16px "Lato",sans-serif` |

Sources: [Docs/quantlibextra.css:1-49]()

## Special Documentation Features

QuantLib's documentation system includes several specialized features for financial and mathematical content.

### Documentation Aliases

The system defines custom Doxygen aliases for common documentation patterns:

```cpp
// From ql/qldefines.hpp and quantlib.doxy
ALIASES = "warning=\xrefitem caveats \"Warning\" \"Caveats\"" \
          "test=\xrefitem test \"Tests\" \"Test Suite\"" \
          "bug=\xrefitem bug \"Bug\" \"Known Bugs\"" \
          "deprecated=\xrefitem deprecated \"Deprecated\" \"Deprecated Features\""
```

These aliases enable consistent documentation markup across the codebase:
- `\warning` - Highlights important caveats and warnings
- `\test` - Links to related test cases  
- `\bug` - Documents known issues
- `\deprecated` - Marks deprecated functionality

Sources: [Docs/quantlib.doxy:34-37]()

### Mathematical Formula Integration

The system integrates MathJax for rendering mathematical formulas directly in the documentation:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `USE_MATHJAX` | `YES` | Enable MathJax rendering |
| `MATHJAX_VERSION` | `MathJax_2` | Specify MathJax version |
| `MATHJAX_FORMAT` | `HTML-CSS` | Output format |
| `MATHJAX_RELPATH` | CDN URL | External MathJax source |
| `HTML_FORMULA_FORMAT` | `png` | Fallback format |

Sources: [Docs/quantlib.doxy:224-229]()

### Class Diagram Generation

The system generates class inheritance and collaboration diagrams using Graphviz:

```mermaid
graph LR
    subgraph "Diagram Configuration"
        HAVE_DOT["HAVE_DOT: YES"]
        CLASS_GRAPH["CLASS_GRAPH: YES"] 
        HIERARCHY["GRAPHICAL_HIERARCHY: YES"]
        COLLABORATION["COLLABORATION_GRAPH: NO"]
    end

    subgraph "Diagram Styling"
        COMMON_ATTR["DOT_COMMON_ATTR<br/>fontname=Helvetica,fontsize=10"]
        NODE_ATTR["DOT_NODE_ATTR<br/>shape=box,height=0.2,width=0.4"]
        EDGE_ATTR["DOT_EDGE_ATTR<br/>labelfontname=Helvetica"]
    end

    subgraph "Output Control"
        IMAGE_FORMAT["DOT_IMAGE_FORMAT: png"]
        MAX_NODES["DOT_GRAPH_MAX_NODES: 150"]
        MAX_DEPTH["MAX_DOT_GRAPH_DEPTH: 2"]
    end

    HAVE_DOT --> CLASS_GRAPH
    CLASS_GRAPH --> HIERARCHY
    HIERARCHY --> COMMON_ATTR
    COMMON_ATTR --> NODE_ATTR
    NODE_ATTR --> EDGE_ATTR
    EDGE_ATTR --> IMAGE_FORMAT
    IMAGE_FORMAT --> MAX_NODES
    MAX_NODES --> MAX_DEPTH
```

Sources: [Docs/quantlib.doxy:329-365]()

## Output Generation and Distribution

The documentation system generates multiple output formats and integrates with distribution mechanisms.

### Generated Output Structure

```mermaid
graph TB
    subgraph "HTML Output Directory"
        INDEX["index.html<br/>Main Documentation Page"]
        CLASSES["Class Documentation<br/>class*.html files"]
        FILES["File Documentation<br/>*.hpp.html files"]
        SEARCH["searchdata.xml<br/>Search Index"]
        ASSETS["CSS, JS, Images<br/>tabs.css, jquery.js, favicon.ico"]
    end

    subgraph "Optional Outputs"
        LATEX["LaTeX Output<br/>GENERATE_LATEX: NO"]
        XML["XML Output<br/>GENERATE_XML: NO"]
        MAN["Man Pages<br/>GENERATE_MAN: NO"]
        RTF["RTF Output<br/>GENERATE_RTF: NO"]
    end

    INDEX --> CLASSES
    CLASSES --> FILES
    FILES --> SEARCH
    SEARCH --> ASSETS

    style LATEX fill:#f9f9f9
    style XML fill:#f9f9f9
    style MAN fill:#f9f9f9
    style RTF fill:#f9f9f9
```

Sources: [Docs/quantlib.doxy:170-178](), [Docs/quantlib.doxy:240-297]()

### Distribution Integration

The documentation system integrates with multiple distribution mechanisms:

| Distribution Method | Configuration | Files Involved |
|-------------------|---------------|----------------|
| RPM Packaging | `QuantLib-docs` package | `QuantLib.spec.in` |
| Source Distribution | `dist-hook` target | `Docs/Makefile.am` |
| Web Deployment | HTML output | Generated `html/` directory |
| Development Builds | Local generation | `.time-stamp` dependency tracking |

The RPM specification includes a dedicated documentation package that installs the generated HTML documentation to the system documentation directory.

Sources: [QuantLib.spec.in:56-71](), [Docs/Makefile.am:17-22]()

---

