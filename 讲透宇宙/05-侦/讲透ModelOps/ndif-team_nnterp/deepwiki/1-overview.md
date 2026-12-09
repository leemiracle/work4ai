<!-- source: DeepWiki mcp.deepwiki.com · repo ndif-team/nnterp · page 1 Overview · fetched 2026-11-28 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-docs.yml](.github/workflows/build-docs.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/developing/index.md](docs/developing/index.md)
- [docs/developing/releasing.md](docs/developing/releasing.md)
- [docs/usage/index.md](docs/usage/index.md)
- [docs/usage/vocabulary.md](docs/usage/vocabulary.md)
- [nnterp/__init__.py](nnterp/__init__.py)
- [nnterp_logo.png](nnterp_logo.png)
- [pyproject.toml](pyproject.toml)
- [site/README.md](site/README.md)
- [site/docs/about/index.md](site/docs/about/index.md)
- [site/docs/assets/encyclopedia.svg](site/docs/assets/encyclopedia.svg)
- [site/docs/assets/logo.png](site/docs/assets/logo.png)
- [site/docs/assets/nnsight.svg](site/docs/assets/nnsight.svg)
- [site/docs/getting-started/index.md](site/docs/getting-started/index.md)
- [site/docs/index.md](site/docs/index.md)
- [site/docs/javascripts/extra.js](site/docs/javascripts/extra.js)
- [site/docs/llms.txt](site/docs/llms.txt)
- [site/docs/stylesheets/extra.css](site/docs/stylesheets/extra.css)
- [site/gen_reference.py](site/gen_reference.py)
- [site/hooks/markdown_pages.py](site/hooks/markdown_pages.py)
- [site/mkdocs.yml](site/mkdocs.yml)
- [site/overrides/main.html](site/overrides/main.html)

</details>



`nnterp` serves as a standardization layer built on top of [nnsight](https://github.com/ndif-team/nnsight), providing a unified module vocabulary and standardized tensor values across diverse transformer, mixture-of-experts (MoE), recurrent, and vision-language architectures [README.md:13-17](), [nnterp/__init__.py:1-29](). By mapping native model parameters and forward passes onto a consistent set of abstractions (such as Llama-style naming conventions and standard tensor layouts), `nnterp` allows interpretability experiments and steering code to run unmodified across over 90 distinct model families [README.md:13-17](), [README.md:105-113]().

The following diagram illustrates the bridge between natural language interpretability concepts and their concrete implementations in the codebase:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL1["UnifiedModelVocabulary"]
        NL2["StandardTensorValues"]
        NL3["EngineAbstraction"]
    end
    subgraph "CodeEntitySpace"
        CE1["StandardizedTransformer (nnterp/standardized.py)"]
        CE2["Attention / Mlp / Layer (nnterp/components/)"]
        CE3["StandardizedVLLM (nnterp/standardized_vllm.py)"]
    end
    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```

Sources: [README.md:13-17](), [nnterp/__init__.py:1-29](), [nnterp/standardized.py:1-50](), [nnterp/standardized_vllm.py:1-40]()

---

## High-Level Architecture

The architecture of `nnterp` separates the user-facing standardization interface from family-specific adapter logic and underlying tracing engines. Users interact primarily with `StandardizedTransformer` or `StandardizedVLLM`, which delegate architecture-specific resolution to registries and component descriptors [README.md:14-17](), [nnterp/__init__.py:38-44]().

The core components and subsystems interact during tracing as follows:

```mermaid
graph LR
    subgraph "UserInterface"
        UI["StandardizedTransformer (nnterp/standardized.py)"]
    end
    subgraph "ResolutionLayer"
        FR["Family Registry (nnterp/families/)"]
    end
    subgraph "ComponentLayer"
        CP["Component Descriptors (nnterp/components/)"]
    end
    subgraph "BackendEngine"
        NS["nnsight.TransformersModel"]
    end
    UI --> FR
    FR --> CP
    UI --> NS
```

Sources: [README.md:14-17](), [nnterp/__init__.py:38-44](), [nnterp/standardized.py:1-50]()

The repository is organized into several key directories and modules as defined in `pyproject.toml` and documentation configurations:
- **`nnterp/`**: Core library code, containing standard wrappers, components, families, and execution utilities [pyproject.toml:39-40](), [nnterp/__init__.py:38-44]().
- **`tests/`**: Comprehensive test suites for families, components, and inference backends [pyproject.toml:44-45]().
- **`site/`**: MkDocs documentation site source, tutorials, guides, and API reference generator [site/mkdocs.yml:1-196]().
- **`encyclopedia/`**: Static site generator and dataset for model family catalogs.

Sources: [pyproject.toml:7-34](), [site/mkdocs.yml:1-110]()

---

## 1.1 Getting Started

For details on installation (including optional extras like `models`, `vllm`, `test`, `encyclopedia`, and `docs`), loading checkpoints, executing your first trace, saving tensor values, and migration notes, see [Getting Started](#1.1).

Sources: [README.md:115-128](), [pyproject.toml:24-34](), [site/mkdocs.yml:114]()

---

## 1.2 Standardized Vocabulary and Concepts

For details regarding standard module naming conventions, canonical tensor values (`layer_output`, `attention_output`, `mlp_output`, etc.), envoy wrappers, availability checks, and residual-stream identity equations, see [Standardized Vocabulary and Concepts](#1.2).

Sources: [README.md:33-54](), [nnterp/__init__.py:3-29](), [site/mkdocs.yml:119-124]()

---

