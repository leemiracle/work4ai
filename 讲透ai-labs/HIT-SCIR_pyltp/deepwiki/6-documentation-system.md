<!-- source: DeepWiki mcp.deepwiki.com · repo HIT-SCIR/pyltp · page 6 Documentation System · fetched 2026-11-19 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/changelog.rst](doc/changelog.rst)
- [doc/conf.py](doc/conf.py)
- [doc/index.rst](doc/index.rst)

</details>



This document covers the documentation system used by the pyltp project, which is built using Sphinx and configured for Chinese language content. The system generates user-facing documentation from reStructuredText source files and provides installation guides, API references, and changelog information.

For information about the overall project architecture, see [Architecture](#4). For details about the development workflow, see [Development](#5).

## Documentation Architecture Overview

The pyltp documentation system uses Sphinx to generate HTML documentation from reStructuredText source files. The system is configured specifically for Chinese language content and follows a traditional Sphinx project structure.

```mermaid
graph TB
    subgraph "Source Files"
        A["doc/conf.py<br/>Sphinx Configuration"]
        B["doc/index.rst<br/>Master Document"]
        C["doc/intro.rst<br/>Introduction Content"]
        D["doc/install.rst<br/>Installation Guide"]
        E["doc/api.rst<br/>API Reference"]
        F["doc/changelog.rst<br/>Version History"]
    end
    
    subgraph "Sphinx Build System"
        G["sphinx-build<br/>Documentation Generator"]
        H["alabaster<br/>HTML Theme"]
        I["_templates/<br/>Custom Templates"]
        J["_static/<br/>Static Assets"]
    end
    
    subgraph "Generated Output"
        K["HTML Documentation<br/>Chinese Language"]
        L["LaTeX Output<br/>PDF Generation"]
        M["Manual Pages<br/>Unix man pages"]
        N["Texinfo Format<br/>GNU Info"]
    end
    
    A --> G
    B --> G
    C --> G
    D --> G
    E --> G
    F --> G
    
    G --> H
    I --> G
    J --> G
    
    G --> K
    G --> L
    G --> M
    G --> N
    
    B -.-> C
    B --> D
    B --> E
    B --> F
```

**Documentation Build Architecture**

This diagram shows how Sphinx processes the reStructuredText source files through the build system to generate multiple output formats. The `conf.py` file controls all aspects of the build process.

Sources: [doc/conf.py:1-287](), [doc/index.rst:1-18]()

## Sphinx Configuration Details

The documentation system is configured through the `conf.py` file with specific settings tailored for the pyltp project and Chinese language content.

| Configuration Category | Key Settings | Values |
|------------------------|--------------|---------|
| Project Information | `project` | `'pyltp'` |
| | `copyright` | `'2017, HIT-SCIR'` |
| | `author` | `'HIT-SCIR'` |
| | `version` / `release` | `'0.2.0'` |
| Language Settings | `language` | `'zh_CN'` |
| | `source_suffix` | `'.rst'` |
| | `master_doc` | `'index'` |
| Theme Configuration | `html_theme` | `'alabaster'` |
| | `html_static_path` | `['_static']` |
| | `templates_path` | `['_templates']` |
| Build Settings | `extensions` | `[]` (empty) |
| | `exclude_patterns` | `['_build', 'Thumbs.db', '.DS_Store']` |
| | `pygments_style` | `'sphinx'` |

The configuration supports multiple output formats including HTML, LaTeX, manual pages, and Texinfo, each with specific settings for Chinese language processing.

Sources: [doc/conf.py:48-59](), [doc/conf.py:66-66](), [doc/conf.py:111-111]()

## Content Structure and Organization

The documentation follows a hierarchical structure defined in the master `index.rst` file using Sphinx's `toctree` directive.

```mermaid
graph TD
    subgraph "Document Hierarchy"
        A["index.rst<br/>Master Document<br/>maxdepth: 2"]
        B["intro.rst<br/>Introduction Content<br/>Included via include directive"]
        C["install.rst<br/>Installation Instructions"]
        D["api.rst<br/>API Documentation"]
        E["changelog.rst<br/>Version History"]
    end
    
    subgraph "Content Types"
        F["Installation Guide<br/>pip install procedures<br/>Model file setup"]
        G["API Reference<br/>Class documentation<br/>Method signatures"]
        H["Version History<br/>Release notes<br/>Breaking changes"]
        I["Project Introduction<br/>Overview content<br/>Getting started"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    C --> F
    D --> G
    E --> H
    B --> I
    
    subgraph "Navigation Structure"
        J["Chinese Title: 目录<br/>Table of Contents"]
        K["Hierarchical Navigation<br/>Auto-generated from toctree"]
    end
    
    A --> J
    J --> K
```

**Documentation Content Organization**

The content is organized into distinct sections with clear separation of concerns. The `include` directive pulls introduction content directly into the main page, while other sections are referenced through the `toctree`.

Sources: [doc/index.rst:6-16](), [doc/index.rst:8-8]()

## Sphinx Build Process

The documentation build process transforms reStructuredText source files into multiple output formats through Sphinx's processing pipeline.

```mermaid
flowchart LR
    subgraph "Input Processing"
        A["Source .rst Files<br/>reStructuredText Format"]
        B["conf.py<br/>Configuration Loading"]
        C["_static/ Assets<br/>CSS, Images, JS"]
        D["_templates/<br/>Jinja2 Templates"]
    end
    
    subgraph "Sphinx Processing Engine"
        E["Parser<br/>reStructuredText → doctree"]
        F["Builder Selection<br/>HTML, LaTeX, man, texinfo"]
        G["Theme Application<br/>alabaster theme"]
        H["Language Processing<br/>zh_CN localization"]
    end
    
    subgraph "Output Generation"
        I["HTML Files<br/>Chinese documentation"]
        J["PDF via LaTeX<br/>Manual generation"]
        K["Unix Manual Pages<br/>man format"]
        L["GNU Info Files<br/>texinfo format"]
    end
    
    A --> E
    B --> F
    C --> G
    D --> G
    
    E --> F
    F --> G
    G --> H
    H --> I
    H --> J
    H --> K
    H --> L
    
    subgraph "Build Configuration"
        M["htmlhelp_basename: pyltpdoc"]
        N["latex_documents: Manual class"]
        O["man_pages: Section 1"]
        P["texinfo_documents: Miscellaneous"]
    end
    
    F --> M
    F --> N
    F --> O
    F --> P
```

**Sphinx Build Processing Pipeline**

The build system processes multiple output formats simultaneously, with each format having specific configuration parameters defined in `conf.py`.

Sources: [doc/conf.py:205-205](), [doc/conf.py:226-229](), [doc/conf.py:256-259](), [doc/conf.py:270-274]()

## Documentation Maintenance and Updates

The documentation system tracks project changes through a simple changelog format and version management integrated with the Sphinx configuration.

```mermaid
graph TB
    subgraph "Version Management"
        A["conf.py version: 0.2.0<br/>Single source of truth"]
        B["changelog.rst<br/>Manual update log"]
        C["Release Documentation<br/>Synchronized updates"]
    end
    
    subgraph "Update Process"
        D["Code Changes<br/>API modifications"]
        E["Documentation Updates<br/>Manual editing required"]
        F["Version Bumping<br/>conf.py modification"]
        G["Changelog Entry<br/>changelog.rst addition"]
    end
    
    subgraph "Historical Record"
        H["2020年07月30日<br/>Pybind11 migration<br/>Maintenance simplification"]
        I["2017年12月05日<br/>LTP 3.4.0 compatibility<br/>Version upgrade"]
    end
    
    A --> C
    B --> C
    
    D --> E
    E --> F
    F --> G
    G --> C
    
    B --> H
    B --> I
```

**Documentation Maintenance Workflow**

The current changelog shows two major updates: the migration to Pybind11 bindings and the LTP 3.4.0 compatibility update. The documentation version is managed manually in the Sphinx configuration.

Sources: [doc/conf.py:57-59](), [doc/changelog.rst:1-2]()

## Technical Implementation Details

The documentation system uses a minimal Sphinx configuration without additional extensions, relying on core Sphinx functionality for content generation.

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| `master_doc` | `'index'` | Root document entry point |
| `source_suffix` | `'.rst'` | reStructuredText file recognition |
| `extensions` | `[]` | No additional Sphinx extensions |
| `language` | `'zh_CN'` | Chinese language localization |
| `html_theme` | `'alabaster'` | Clean, readable theme |
| `exclude_patterns` | Build artifacts, system files | Prevents processing of temporary files |

The system generates multiple output formats with specific naming conventions:
- HTML help: `pyltpdoc` basename
- LaTeX document: `pyltp.tex` with manual document class
- Manual page: Section 1 (user commands)
- Texinfo: Categorized as "Miscellaneous"

The absence of Sphinx extensions indicates a preference for simplicity and maintainability over advanced features like automatic API documentation generation or enhanced cross-referencing capabilities.

Sources: [doc/conf.py:31-31](), [doc/conf.py:44-45](), [doc/conf.py:39-39](), [doc/conf.py:77-77]()