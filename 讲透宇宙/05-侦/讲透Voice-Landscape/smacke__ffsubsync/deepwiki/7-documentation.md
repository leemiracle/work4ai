<!-- source: DeepWiki mcp.deepwiki.com · repo smacke/ffsubsync · page 7 Documentation · fetched 2026-12-09 -->

# Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yml](.readthedocs.yml)
- [docs/.gitignore](docs/.gitignore)
- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/requirements-docs.txt](docs/requirements-docs.txt)
- [web/package.json](web/package.json)

</details>



This page provides a high-level overview of the documentation system for the `ffsubsync` project. It covers the structure of the Sphinx documentation site, how it is built, and the standards followed for documentation. Detailed information on specific documentation topics can be found in the linked child pages.

## Documentation Structure and Purpose

The `ffsubsync` project uses Sphinx to generate its official documentation, which is hosted on Read the Docs. This documentation serves as the primary source of truth for users and developers, covering installation, usage, advanced features, and internal workings of the project.

The documentation is organized into several key sections, each addressing a specific aspect of `ffsubsync`. The main entry point for the Sphinx documentation is `docs/index.rst` [docs/index.rst:1-4](), which includes a table of contents (`toctree`) linking to all other documentation pages [docs/index.rst:43-55]().

### Documentation Content Map

The documentation is structured to guide users from initial setup to advanced topics and internal details. Each `.rst` file in the `docs/` directory corresponds to a specific section of the documentation.

For a detailed guide to each documentation page and its content, see [Docs Content Map](#7.1).

Sources: [docs/index.rst:43-55]()

## Building the Documentation

The `ffsubsync` documentation is built using Sphinx. The build process is configured to generate HTML documentation, which is then hosted on Read the Docs.

### Build Dependencies

Building the documentation requires specific Python packages, which are listed in `docs/requirements-docs.txt` [docs/requirements-docs.txt:1-4](). These include:
*   `sphinx`: The core documentation generator.
*   `sphinx-argparse`: An extension to automatically document command-line arguments.
*   `sphinx-rtd-theme`: The Read the Docs theme for Sphinx.

### Read the Docs Configuration

The `.readthedocs.yml` file [.readthedocs.yml:1-29]() specifies how Read the Docs should build the documentation. Key configurations include:
*   `version: 2` [.readthedocs.yml:6](): Specifies the configuration file version.
*   `build`: Defines the operating system and tools (e.g., Python version) used for the build environment [.readthedocs.yml:9-12]().
*   `sphinx`: Points to the Sphinx configuration file `docs/conf.py` [.readthedocs.yml:16]().
*   `python.install`: Specifies how to install project dependencies, including the `ffsubsync` package itself and the documentation-specific requirements from `docs/requirements-docs.txt` [.readthedocs.yml:23-26]().

### Sphinx Configuration

The `docs/conf.py` file [docs/conf.py:1-58]() contains the main configuration for Sphinx. It defines project metadata, enables Sphinx extensions, and sets the HTML theme.
*   `project`, `copyright`, `author`: Basic project information [docs/conf.py:19-21]().
*   `extensions`: Lists the Sphinx extensions used, such as `sphinx.ext.autodoc` for documenting Python code, `sphinxarg.ext` for CLI documentation, and `sphinx_rtd_theme` for the theme [docs/conf.py:33-37]().
*   `html_theme`: Sets the documentation theme to `sphinx_rtd_theme` [docs/conf.py:52]().

### Build Process

The documentation can be built locally using `make` commands defined in `docs/Makefile` [docs/Makefile:1-20](). The `Makefile` provides targets for various output formats, such as HTML.

For detailed instructions on building the documentation locally and the Read the Docs configuration, see [Docs Build and Hosting](#7.2).

Sources: [docs/requirements-docs.txt:1-4](), [.readthedocs.yml:1-29](), [docs/conf.py:1-58](), [docs/Makefile:1-20]()

## Documentation Standards

The `ffsubsync` project adheres to several documentation standards to ensure consistency, clarity, and maintainability.

### Sphinx and reStructuredText

All documentation pages are written in reStructuredText (`.rst`) format, which is processed by Sphinx. This allows for rich formatting, cross-referencing, and integration with Python docstrings.

### Command-Line Interface Documentation

The `sphinxarg.ext` extension [docs/conf.py:35]() is used to automatically generate documentation for the command-line interface (CLI) from the `argparse` definitions in the `ffsubsync` codebase. This ensures that the CLI documentation is always up-to-date with the available options.

### Python Docstrings

Python modules, classes, functions, and methods are expected to have comprehensive docstrings. While `sphinx.ext.autodoc` [docs/conf.py:34]() is enabled, explicit `.. automodule::`, `.. autoclass::`, and `.. autofunction::` directives are used in the `.rst` files to pull in these docstrings.

### Read the Docs Theme

The `sphinx_rtd_theme` [docs/conf.py:36]() is used to provide a consistent and user-friendly visual style for the documentation, matching the standard Read the Docs appearance.

### Documentation Workflow

```mermaid
graph TD
    A["Source Code (.py)"] --> B["Python Docstrings"]
    C["CLI Argument Parsing (argparse)"] --> D["sphinxarg.ext"]
    E["reStructuredText (.rst) Files"] --> F["Sphinx Directives (e.g., .. automodule::)"]
    B --> F
    D --> F
    F --> G["Sphinx Build (sphinx-build)"]
    G --> H["HTML Output (_build/html)"]
    H --> I["Read the Docs Hosting"]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style E fill:#ace,stroke:#333,stroke-width:2px
    style I fill:#ace,stroke:#333,stroke-width:2px
```
**Diagram: Documentation Generation Workflow**

Sources: [docs/conf.py:34-36]()

---

