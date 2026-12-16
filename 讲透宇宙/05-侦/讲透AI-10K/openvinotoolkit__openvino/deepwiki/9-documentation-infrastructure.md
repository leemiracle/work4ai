<!-- source: DeepWiki mcp.deepwiki.com · repo openvinotoolkit/openvino · page 9 Documentation Infrastructure · fetched 2026-11-19 -->

# Documentation Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/articles_en/about-openvino/additional-resources/glossary.rst](docs/articles_en/about-openvino/additional-resources/glossary.rst)
- [docs/articles_en/about-openvino/additional-resources/telemetry.rst](docs/articles_en/about-openvino/additional-resources/telemetry.rst)
- [docs/articles_en/about-openvino/additional-resources/terms-of-use.rst](docs/articles_en/about-openvino/additional-resources/terms-of-use.rst)
- [docs/articles_en/about-openvino/performance-benchmarks.rst](docs/articles_en/about-openvino/performance-benchmarks.rst)
- [docs/articles_en/about-openvino/performance-benchmarks/generative-ai-performance.rst](docs/articles_en/about-openvino/performance-benchmarks/generative-ai-performance.rst)
- [docs/articles_en/about-openvino/performance-benchmarks/getting-performance-numbers.rst](docs/articles_en/about-openvino/performance-benchmarks/getting-performance-numbers.rst)
- [docs/articles_en/about-openvino/performance-benchmarks/model-accuracy-int8-fp32.rst](docs/articles_en/about-openvino/performance-benchmarks/model-accuracy-int8-fp32.rst)
- [docs/articles_en/about-openvino/performance-benchmarks/performance-benchmarks-faq.rst](docs/articles_en/about-openvino/performance-benchmarks/performance-benchmarks-faq.rst)
- [docs/articles_en/documentation/compatibility-and-support/supported-models.rst](docs/articles_en/documentation/compatibility-and-support/supported-models.rst)
- [docs/openvino_custom_sphinx_sitemap/openvino_custom_sphinx_sitemap/__init__.py](docs/openvino_custom_sphinx_sitemap/openvino_custom_sphinx_sitemap/__init__.py)
- [docs/openvino_sphinx_theme/openvino_sphinx_theme/__init__.py](docs/openvino_sphinx_theme/openvino_sphinx_theme/__init__.py)
- [docs/openvino_sphinx_theme/openvino_sphinx_theme/directives/code.py](docs/openvino_sphinx_theme/openvino_sphinx_theme/directives/code.py)
- [docs/openvino_sphinx_theme/openvino_sphinx_theme/templates/edit-this-page.html](docs/openvino_sphinx_theme/openvino_sphinx_theme/templates/edit-this-page.html)
- [docs/openvino_sphinx_theme/openvino_sphinx_theme/templates/layout.html](docs/openvino_sphinx_theme/openvino_sphinx_theme/templates/layout.html)
- [docs/openvino_sphinx_theme/openvino_sphinx_theme/templates/navbar-nav.html](docs/openvino_sphinx_theme/openvino_sphinx_theme/templates/navbar-nav.html)
- [docs/sphinx_setup/_static/benchmarks_files/data/graph-data-ov.json](docs/sphinx_setup/_static/benchmarks_files/data/graph-data-ov.json)
- [docs/sphinx_setup/_static/benchmarks_files/data/graph-data-ovms-genai.json](docs/sphinx_setup/_static/benchmarks_files/data/graph-data-ovms-genai.json)
- [docs/sphinx_setup/_static/benchmarks_files/data/graph-data-ovms.json](docs/sphinx_setup/_static/benchmarks_files/data/graph-data-ovms.json)
- [docs/sphinx_setup/_static/benchmarks_files/graph-config.json](docs/sphinx_setup/_static/benchmarks_files/graph-config.json)
- [docs/sphinx_setup/_static/benchmarks_files/llm_models_7-255H.csv](docs/sphinx_setup/_static/benchmarks_files/llm_models_7-255H.csv)
- [docs/sphinx_setup/_static/benchmarks_files/llm_models_7-258V.csv](docs/sphinx_setup/_static/benchmarks_files/llm_models_7-258V.csv)
- [docs/sphinx_setup/_static/css/banner.css](docs/sphinx_setup/_static/css/banner.css)
- [docs/sphinx_setup/_static/css/coveo_custom.css](docs/sphinx_setup/_static/css/coveo_custom.css)
- [docs/sphinx_setup/_static/css/custom.css](docs/sphinx_setup/_static/css/custom.css)
- [docs/sphinx_setup/_static/css/media/arrow-back.svg](docs/sphinx_setup/_static/css/media/arrow-back.svg)
- [docs/sphinx_setup/_static/css/media/show-filters.svg](docs/sphinx_setup/_static/css/media/show-filters.svg)
- [docs/sphinx_setup/_static/css/openVinoDataTables.css](docs/sphinx_setup/_static/css/openVinoDataTables.css)
- [docs/sphinx_setup/_static/download/benchmark_genai_platform_list.pdf](docs/sphinx_setup/_static/download/benchmark_genai_platform_list.pdf)
- [docs/sphinx_setup/_static/download/benchmarking_OV_platform_list.pdf](docs/sphinx_setup/_static/download/benchmarking_OV_platform_list.pdf)
- [docs/sphinx_setup/_static/download/benchmarking_OV_system_info_detailed.xlsx](docs/sphinx_setup/_static/download/benchmarking_OV_system_info_detailed.xlsx)
- [docs/sphinx_setup/_static/download/supported_models.csv](docs/sphinx_setup/_static/download/supported_models.csv)
- [docs/sphinx_setup/_static/download/supported_models_253.csv](docs/sphinx_setup/_static/download/supported_models_253.csv)
- [docs/sphinx_setup/_static/download/supported_models_onnx.csv](docs/sphinx_setup/_static/download/supported_models_onnx.csv)
- [docs/sphinx_setup/_static/html/banner_data.json](docs/sphinx_setup/_static/html/banner_data.json)
- [docs/sphinx_setup/_static/html/modal.html](docs/sphinx_setup/_static/html/modal.html)
- [docs/sphinx_setup/_static/html/modalLLM.html](docs/sphinx_setup/_static/html/modalLLM.html)
- [docs/sphinx_setup/_static/js/custom.js](docs/sphinx_setup/_static/js/custom.js)
- [docs/sphinx_setup/_static/js/graphs.js](docs/sphinx_setup/_static/js/graphs.js)
- [docs/sphinx_setup/_static/js/hide_banner.js](docs/sphinx_setup/_static/js/hide_banner.js)
- [docs/sphinx_setup/_static/js/openVinoDataTables.js](docs/sphinx_setup/_static/js/openVinoDataTables.js)
- [docs/sphinx_setup/_static/js/open_sidebar.js](docs/sphinx_setup/_static/js/open_sidebar.js)
- [docs/sphinx_setup/_templates/baner.html](docs/sphinx_setup/_templates/baner.html)
- [docs/sphinx_setup/_templates/layout.html](docs/sphinx_setup/_templates/layout.html)
- [docs/sphinx_setup/_templates/search.html](docs/sphinx_setup/_templates/search.html)
- [docs/sphinx_setup/conf.py](docs/sphinx_setup/conf.py)

</details>



This page documents the Sphinx-based documentation build system used to produce the OpenVINO public documentation at `docs.openvino.ai`. It provides a high-level overview of the Sphinx configuration (`docs/sphinx_setup/conf.py`), the `openvino_sphinx_theme`, the `openvino_custom_sphinx_sitemap` extension, supported models CSV files, release notes, workflow articles, and physical AI documentation.

For information about the CI/CD pipelines that trigger documentation builds, see page [8.2](). For information about Python packaging and distribution, see page [7]().

---

## Directory Layout & Build Architecture

All documentation source files and configuration scripts reside under the `docs/` directory in the repository root. The build integrates C++ source documentation (via Doxygen and Breathe), Python API documentation (via Autodoc), and high-level articles written in reStructuredText (`.rst`) or Markdown (`.md`).

**Diagram: Documentation Generation Architecture bridging Natural Language Space to Code Entity Space**

```mermaid
flowchart TD
    subgraph "NaturalLanguageSpace"
        RST["docs/articles_en/(.rst / .md source files)"]
        Benchmarks["_static/benchmarks_files/(.csv / .json data)"]
    end

    subgraph "CodeEntitySpace"
        DoxyXML["Doxygen XML ../xml/"]
        PythonAPI["openvino Python package"]
        confpy["docs/sphinx_setup/conf.py"]
        sitemap_pkg["openvino_custom_sphinx_sitemap"]
    end

    RST --> Sphinx["Sphinx Builder"]
    confpy --> Sphinx
    DoxyXML --> breathe["breathe extension"]
    breathe --> Sphinx
    PythonAPI --> autodoc["sphinx.ext.autodoc"]
    autodoc --> Sphinx
    Benchmarks -.-> HTML["_build/ HTML output"]
    
    Sphinx --> sitemap_pkg
    sitemap_pkg --> GoogleXML["sitemap_google.xml"]
    sitemap_pkg --> CoveoXML["sitemap_coveo.xml"]
    Sphinx --> HTML
```

Sources: [docs/sphinx_setup/conf.py:29-38](), [docs/sphinx_setup/conf.py:55-57](), [docs/sphinx_setup/conf.py:190-214]()

---

## Sphinx Theme and Build Configuration

The documentation build is governed by `docs/sphinx_setup/conf.py`, which defines project metadata, extensions, and theme options [docs/sphinx_setup/conf.py:1-251](). OpenVINO utilizes `openvino_sphinx_theme` for styling and layout, along with custom JavaScript assets for interactive tables and performance benchmark graphs [docs/sphinx_setup/_static/js/custom.js:90-107](). Additionally, the custom `openvino_custom_sphinx_sitemap` extension generates search engine XML sitemaps tailored for Google and Coveo search integration [docs/openvino_custom_sphinx_sitemap/openvino_custom_sphinx_sitemap/__init__.py:27-78]().

For detailed technical documentation on conf settings, theme templates, sitemap metadata generation, and frontend UI scripts, see [Sphinx Theme and Build Configuration](#9.1).

Sources: [docs/sphinx_setup/conf.py:1-251](), [docs/openvino_custom_sphinx_sitemap/openvino_custom_sphinx_sitemap/__init__.py:27-78](), [docs/sphinx_setup/_static/js/custom.js:90-107]()

---

## Documentation Content and Articles

OpenVINO documentation articles are organized under `docs/articles_en/` and `docs/dev/`. They encompass release notes, cross-platform installation guides (pip, archive, apt, yum, conda, conan, npm), core workflow tutorials (model preparation, `torch.compile`, inference execution, optimization), weight compression and quantization guides, and performance benchmark reports driven by CSV and JSON datasets (`supported_models.csv`, `graph-data-ov.json`) [docs/sphinx_setup/_static/download/supported_models.csv:1-98](), [docs/sphinx_sphinx_setup/_static/benchmarks_files/data/graph-data-ov.json:1-10]().

For detailed breakdowns of article hierarchies, guide structures, and benchmarking assets, see [Documentation Content and Articles](#9.2).

Sources: [docs/articles_en/about-openvino/performance-benchmarks.rst:1-185](), [docs/sphinx_setup/_static/download/supported_models.csv:1-98]()

---

## Physical AI Documentation

The `docs/articles_en/physical-ai` section provides specialized documentation for robotics and physical-AI policy inference workflows. Unlike the rest of `articles_en` which primarily uses reStructuredText, physical AI articles are authored in Markdown and adhere to a strict Diataxis-style structure covering getting-started guides, installation, quickstarts, how-to guides, explanations, and API references.

For a complete guide to physical AI workflows, Diataxis categorization, and integration into the Sphinx build pipeline, see [Physical AI Documentation](#9.3).

Sources: [docs/sphinx_setup/conf.py:66-69]()

---

## Documentation Sub-Topics and Child Pages

- [Sphinx Theme and Build Configuration](#9.1) — Document the Sphinx documentation build configuration: `conf.py` settings, the `openvino_sphinx_theme` package (templates, directives, CSS/JS assets), the `openvino_custom_sphinx_sitemap` extension for Google and Coveo XML sitemap generation, and the custom JavaScript for interactive benchmark graphs and data tables.
- [Documentation Content and Articles](#9.2) — Document the structure of OpenVINO documentation articles: release notes, installation guides (pip, archive, apt, yum, conda, conan, npm), workflow articles (model preparation, torch.compile, inference, optimization), weight compression and quantization guides, performance benchmarks, and generative AI workflow documentation. Covers `docs/articles_en` organization and `docs/dev` developer guides.
- [Physical AI Documentation](#9.3) — Document the `docs/articles_en/physical-ai` section: its Diataxis-style organization (getting-started with installation/quickstart/run-a-policy, how-to guides, explanation, and reference subdirectories), what robotics/physical-AI policy inference workflows it describes, how it differs in format (Markdown rather than reStructuredText) from the rest of `articles_en`, and how it is wired into the Sphinx build.

---

