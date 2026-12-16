<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/spaCy · page 6 Extension & Community · fetched 2026-11-19 -->

# Extension & Community

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/contributors/bodak.md](.github/contributors/bodak.md)
- [.github/contributors/hlasse.md](.github/contributors/hlasse.md)
- [.github/contributors/mariosasko.md](.github/contributors/mariosasko.md)
- [.github/contributors/meghanabhange.md](.github/contributors/meghanabhange.md)
- [.github/contributors/philipvollet.md](.github/contributors/philipvollet.md)
- [.github/contributors/shigapov.md](.github/contributors/shigapov.md)
- [.github/contributors/zaibacu.md](.github/contributors/zaibacu.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [spacy/__init__.py](spacy/__init__.py)
- [spacy/cli/train.py](spacy/cli/train.py)
- [spacy/errors.py](spacy/errors.py)
- [spacy/language.py](spacy/language.py)
- [spacy/tests/pipeline/test_pipe_methods.py](spacy/tests/pipeline/test_pipe_methods.py)
- [spacy/tests/serialize/test_serialize_pipeline.py](spacy/tests/serialize/test_serialize_pipeline.py)
- [spacy/tests/test_language.py](spacy/tests/test_language.py)
- [spacy/util.py](spacy/util.py)
- [website/UNIVERSE.md](website/UNIVERSE.md)
- [website/docs/api/large-language-models.mdx](website/docs/api/large-language-models.mdx)
- [website/docs/usage/101/_vectors-similarity.mdx](website/docs/usage/101/_vectors-similarity.mdx)
- [website/docs/usage/large-language-models.mdx](website/docs/usage/large-language-models.mdx)
- [website/docs/usage/processing-pipelines.mdx](website/docs/usage/processing-pipelines.mdx)
- [website/docs/usage/spacy-101.mdx](website/docs/usage/spacy-101.mdx)
- [website/meta/universe.json](website/meta/universe.json)
- [website/pages/index.tsx](website/pages/index.tsx)
- [website/src/components/main.js](website/src/components/main.js)
- [website/src/components/title.js](website/src/components/title.js)
- [website/src/styles/title.module.sass](website/src/styles/title.module.sass)
- [website/src/templates/docs.js](website/src/templates/docs.js)
- [website/src/templates/universe.js](website/src/templates/universe.js)

</details>



This page covers spaCy's extensibility mechanisms and community ecosystem. It explains how developers can extend spaCy's functionality through custom components, custom attributes, and the registry system, as well as how to participate in the spaCy community through the Universe catalog and contributions.

For information about building and distributing models, see [Build & Distribution](#5).

## Overview

spaCy provides three primary extension mechanisms to customize behavior without modifying the core library:

1.  **Component Registration**: Register custom pipeline components using `@Language.factory` or `@Language.component` decorators [spacy/language.py:1008-1065]().
2.  **Registry System**: Centralized registration of functions, architectures, and other resources via `spacy.util.registry` [spacy/util.py:181-209]().
3.  **Custom Attributes**: Extend `Doc`, `Span`, and `Token` objects with custom properties via the `Underscore` class [spacy/language.py:57]().

The spaCy Universe serves as a catalog for discovering and sharing these community extensions, plugins, and resources [website/meta/universe.json:1-90]().

## Extension System

The extension system allows users to integrate custom logic into the spaCy pipeline. For details, see [Extension System](#6.1).

### Component Registration
spaCy uses a decorator-based system to register components. The `@Language.factory` decorator is used for stateful components that require configuration, while `@Language.component` is for simple, stateless functions [spacy/language.py:1008-1065](). Registered factories are stored in `Language.factories` [spacy/language.py:153]().

### Custom Attributes
Users can add data to `Doc`, `Token`, and `Span` objects using the `set_extension` method. These attributes are accessed through the `._` property [spacy/language.py:57]().

```python
from spacy.tokens import Doc
# Check if extension exists before setting
if not Doc.has_extension("my_attr"):
    Doc.set_extension("my_attr", default=None)
```
Sources: [spacy/language.py:57](), [spacy/language.py:1008-1065]()

### Large Language Models (LLMs)
The `spacy-llm` package provides a specialized extension for integrating LLMs into pipelines. It uses the `LLMWrapper` class [website/docs/api/large-language-models.mdx:19-26]() and specific factories like `llm_ner` or `llm_textcat` [website/docs/api/large-language-models.mdx:22-24]().

| Entity | Code Identifier | Role |
| :--- | :--- | :--- |
| **LLM Component** | `LLMWrapper` | Main class for LLM integration [website/docs/api/large-language-models.mdx:19]() |
| **NER Factory** | `llm_ner` | Factory for LLM-based Named Entity Recognition [website/docs/api/large-language-models.mdx:22]() |
| **Task Registry** | `@llm_tasks` | Registry for defining LLM prompting/parsing [website/docs/usage/large-language-models.mdx:106]() |

Sources: [website/docs/api/large-language-models.mdx:12-26](), [website/docs/usage/large-language-models.mdx:95-112]()

## spaCy Universe

The spaCy Universe is a curated catalog of community-contributed projects, including standalone packages, plugins, and educational materials. For details, see [spaCy Universe](#6.2).

### universe.json Structure
The catalog is maintained in `website/meta/universe.json`, which defines project metadata such as `id`, `title`, `slogan`, and `github` repository [website/meta/universe.json:1-90]().

**Bridge: Universe Metadata to Code Execution**
This diagram shows how a project listed in the Universe (like `TeNs`) maps to actual code integration via `nlp.add_pipe`.

```mermaid
graph TD
    subgraph "Universe Entry (universe.json)"
        U_ID["id: 'TeNs'"]
        U_PIP["pip: 'temporal-normalization-spacy'"]
        U_CODE["code_example"]
    end

    subgraph "Code Implementation Space"
        ADD_PIPE["nlp.add_pipe('temporal_normalization')"]
        REG_COMP["create_normalized_component"]
        DOC_EXT["doc._.time_series"]
    end

    U_ID --> ADD_PIPE
    U_CODE --> ADD_PIPE
    ADD_PIPE --> REG_COMP
    REG_COMP --> DOC_EXT
```
Sources: [website/meta/universe.json:4-51](), [website/meta/universe.json:73-90]()

## Contribution Guidelines

spaCy is open-source and welcomes contributions. For details, see [Contribution Guidelines](#6.3).

### Getting Started
Contributors are encouraged to search existing issues before reporting new bugs [CONTRIBUTING.md:18-25](). The `help wanted (easy)` label is used for issues suitable for new contributors [CONTRIBUTING.md:79-86]().

### Development Requirements
To contribute code, users must fork the repository and build spaCy from source [CONTRIBUTING.md:130-131](). All pull requests must follow the project's checklist, confirming the right to submit under the MIT license and ensuring tests pass [CONTRIBUTING.md:12-13]().

### Contributor Agreement
Contributors must sign the spaCy Contributor Agreement (SCA). This is done by adding a markdown file to the `.github/contributors/` directory [.github/contributors/shigapov.md:1-14](). 

**Bridge: Contribution Workflow**
This diagram maps the contribution process to specific file-based entities in the repository.

```mermaid
graph LR
    subgraph "Issue Tracking"
        ISSUE["GitHub Issue"]
        LABEL["'help wanted (easy)'"]
    end

    subgraph "Submission Files"
        SCA[".github/contributors/username.md"]
        PR_TEMP[".github/PULL_REQUEST_TEMPLATE.md"]
    end

    subgraph "CI/CD & Review"
        TEST["pytest"]
        CONV["Code Conventions"]
    end

    ISSUE --> LABEL
    LABEL --> SCA
    SCA --> PR_TEMP
    PR_TEMP --> TEST
    TEST --> CONV
```
Sources: [CONTRIBUTING.md:79-86](), [.github/contributors/shigapov.md:1-14](), [CONTRIBUTING.md:12-13]()

---

