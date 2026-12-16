<!-- source: DeepWiki mcp.deepwiki.com · repo mwaskom/seaborn · page 9 Documentation System · fetched 2026-11-19 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/api.rst](doc/api.rst)
- [doc/conf.py](doc/conf.py)
- [doc/index.rst](doc/index.rst)

</details>



This page documents the system used to generate, structure, and maintain the Seaborn library's documentation. For information about development and testing, see page 8.

## Overview

Seaborn's documentation system is built on Sphinx and uses a combination of standard and custom Sphinx extensions to produce a unified documentation site. The system covers API reference generation, example galleries, tutorials, theming, and build automation.

### Main Components

- Sphinx documentation generator (`doc/conf.py`)
- API reference generation (autodoc, autosummary, numpydoc)
- Example gallery system (`gallery_generator` extension)
- Tutorial builder (`tutorial_builder` extension)
- Custom themes and static assets
- Build automation (Makefile)

### Documentation System Architecture

**Diagram: Documentation System Data Flow**

```mermaid
flowchart TD
    subgraph "DocumentationSources"
        docstrings["API Docstrings [NumpyDoc in Python source]"]
        examples["Example Scripts [.py]"]
        tutorials["Tutorial Sources [Jupyter Notebooks/_tutorial]"]
        static["Static Content [RST files]"]
    end

    subgraph "BuildSystem"
        sphinx["Sphinx Build Process"]
        gallery["gallery_generator [sphinxext/gallery_generator.py]"]
        tutbuilder["tutorial_builder [sphinxext/tutorial_builder.py]"]
        autodoc["autodoc/autosummary/numpydoc"]
    end

    subgraph "Output"
        html["HTML Documentation"]
        api["API Reference"]
        galleryout["Example Gallery"]
        tutout["Tutorials"]
    end

    docstrings --> autodoc
    autodoc --> sphinx
    examples --> gallery
    gallery --> sphinx
    tutorials --> tutbuilder
    tutbuilder --> sphinx
    static --> sphinx

    sphinx --> html
    sphinx --> api
    sphinx --> galleryout
    sphinx --> tutout

    config["doc/conf.py"] --> sphinx
```

Sources: [doc/conf.py:30-49](), [doc/api.rst:1-317]()

## Sphinx Configuration and Build System

Seaborn's documentation is built using Sphinx, configured via `doc/conf.py`. The configuration specifies project metadata, Sphinx extensions, theming, template paths, and intersphinx mappings for cross-referencing external documentation.

### Sphinx Configuration Structure

**Diagram: Sphinx Configuration to Extension Mapping**

```mermaid
flowchart LR
    conf["doc/conf.py"] --> ext["Sphinx Extensions"]
    conf --> theme["Theme Settings"]
    conf --> templates["Template Paths"]
    conf --> intersphinx["Intersphinx Mappings"]

    ext --> autodoc["sphinx.ext.autodoc"]
    ext --> autosummary["sphinx.ext.autosummary"]
    ext --> numpydoc["numpydoc"]
    ext --> gallery["gallery_generator"]
    ext --> tutorial["tutorial_builder"]
    ext --> plotdir["matplotlib.sphinxext.plot_directive"]
    ext --> design["sphinx_design"]
    ext --> copybutton["sphinx_copybutton"]
    ext --> issues["sphinx_issues"]
```

- The PyData Sphinx theme is used and customized with:
  - Custom CSS (`_static/css/custom.css`)
  - Navigation and sidebar configuration
  - Logo and favicon
  - External icon links

Sources: [doc/conf.py:23-27](), [doc/conf.py:35-49](), [doc/conf.py:119-169]()

## API Reference Generation

The API reference is generated automatically from Python docstrings using Sphinx's `autodoc` and `autosummary` extensions, with support from `numpydoc` for parsing docstring format.

### API Documentation Structure

The structure of the API documentation is defined in `doc/api.rst`. It is organized by interface and system:

| Section                | Code Entities Documented                | RST Section |
|------------------------|-----------------------------------------|-------------|
| Objects interface      | `Plot`, `Mark`, `Stat`, `Move`, `Scale`| Objects API |
| Function interface     | `relplot`, `scatterplot`, etc.          | Relational, Distribution, Categorical, Regression, Matrix |
| Multi-plot grids       | `FacetGrid`, `PairGrid`, `JointGrid`    | Grid API    |
| Theming and palettes   | `set_theme`, `set_palette`, etc.        | Style/Palette API |
| Utility functions      | `despine`, `load_dataset`, etc.         | Utility API |

Sources: [doc/api.rst:1-317]()

### Autosummary and Docstring Extraction Process

**Diagram: API Reference Generation Pipeline**

```mermaid
flowchart TD
    pyfiles["Python Source Files"] --> docstrings["Extract NumpyDoc Docstrings"]
    docstrings --> numpydoc["Parse with numpydoc"]
    numpydoc --> autosummary["autosummary Generates RST"]
    autosummary --> sphinx["Sphinx Builds HTML"]
    templates["_templates/ (Custom Templates)"] --> autosummary
```

- Custom templates in `_templates/` are used for different object types (e.g., `plot`, `object`, `scale`).
- The process is controlled by `autosummary_generate = True` in `conf.py`.

Sources: [doc/conf.py:65-67](), [doc/api.rst:16-31]()

## Example Gallery System

The example gallery demonstrates Seaborn's capabilities with executable scripts. It is generated using the custom `gallery_generator` Sphinx extension.

### Example Gallery Build Process

**Diagram: Example Gallery Generation**

```mermaid
flowchart TD
    examples["examples/*.py"] --> gallerygen["gallery_generator"]
    gallerygen --> exec["Execute Scripts"]
    exec --> figs["Generate Figures"]
    figs --> thumbs["Create Thumbnails [example_thumbs/]"]
    gallerygen --> htmlpages["Build Example HTML Pages"]
    htmlpages --> sphinx["Sphinx Build"]
    thumbs --> sphinx
    sphinx --> output["HTML Documentation"]
```

- Thumbnails are stored in `example_thumbs/` and referenced in the gallery index.
- The gallery generator parses scripts, executes them, generates figures and thumbnails, and builds HTML pages.

Sources: [doc/conf.py:42-44](), [doc/index.rst:11-37]()

## Tutorial System

Tutorials are built from Jupyter notebooks or similar sources using the custom `tutorial_builder` Sphinx extension.

### Tutorial Build Pipeline

**Diagram: Tutorial Generation Process**

```mermaid
flowchart TD
    notebooks["_tutorial/*.ipynb"] --> tutbuilder["tutorial_builder"]
    tutbuilder --> convert["Convert to RST"]
    tutbuilder --> exec["Execute Code"]
    exec --> figs["Generate Figures"]
    tutbuilder --> tutpages["Build Tutorial HTML Pages"]
    tutpages --> sphinx["Sphinx Build"]
    sphinx --> output["HTML Documentation"]
```

- Tutorials are sourced from `_tutorial/` as notebooks, converted to RST, executed for figures, and integrated into the documentation.

Sources: [doc/conf.py:44](), [doc/index.rst:48-55]()

## Documentation Build Process

The documentation build is automated using a Makefile, which defines targets for each stage of the process.

### Main Build Targets

| Target      | Description                        |
|-------------|------------------------------------|
| `clean`     | Remove generated files             |
| `tutorials` | Build tutorial content             |
| `docstrings`| Process API docstrings             |
| `notebooks` | Build tutorials and docstrings     |
| `html`      | Build complete HTML documentation  |
| `latexpdf`  | Build PDF documentation            |

Sources: [doc/conf.py:30-49]()

### Build Workflow

**Diagram: Makefile Build Workflow**

```mermaid
flowchart TD
    makefile["Makefile"] --> clean["make clean"]
    makefile --> tutorials["make tutorials"]
    makefile --> docstrings["make docstrings"]
    makefile --> html["make html"]
    clean --> tutorials
    tutorials --> docstrings
    docstrings --> html
    html --> sphinx["sphinx-build"]
```

Sources: [doc/conf.py:30-49]()

## Integration with External Documentation

Seaborn uses Sphinx's intersphinx extension to enable cross-references to external documentation, including:

- NumPy
- SciPy
- Matplotlib
- pandas
- statsmodels

This allows users to navigate seamlessly between Seaborn and related scientific Python libraries.

Sources: [doc/conf.py:173-179]()

## Custom Extensions and Templates

Seaborn's documentation system uses custom Sphinx extensions and templates for specialized documentation needs.

### Directory and Code Entity Mapping

**Diagram: Documentation Directory and Extension Mapping**

```mermaid
flowchart TD
    doc["doc/"] --> sphinxext["sphinxext/ [gallery_generator, tutorial_builder]"]
    doc --> templates["_templates/ [plot, object, scale templates]"]
    doc --> static["_static/ [CSS, images, logo]"]
    doc --> tutorial["_tutorial/ [Tutorial Notebooks]"]
    doc --> api["api.rst [API Structure]"]
```

- `gallery_generator`: Generates the example gallery ([doc/conf.py:42-44]())
- `tutorial_builder`: Processes tutorials ([doc/conf.py:44]())
- Templates in `_templates/` are referenced in `api.rst` for different object types ([doc/api.rst:18](), [doc/api.rst:30](), [doc/api.rst:114]())

Sources: [doc/conf.py:19](), [doc/conf.py:52](), [doc/api.rst:18](), [doc/api.rst:30](), [doc/api.rst:114]()

## Conclusion

Seaborn's documentation system is a comprehensive, automated framework that integrates API references, examples, tutorials, and styling information. It uses Sphinx with several custom extensions to generate thorough, visual, and interactive documentation that serves both new users and experienced developers.

The system is designed to maintain consistency while providing specialized presentation for different types of content, enabling users to effectively learn and utilize the library's capabilities.