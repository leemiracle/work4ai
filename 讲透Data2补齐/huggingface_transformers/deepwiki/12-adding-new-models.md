<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/transformers · page 12 Adding New Models · fetched 2026-11-22 -->

# Adding New Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.ai/AGENTS.md](.ai/AGENTS.md)
- [.github/ISSUE_TEMPLATE/new-model-addition.yml](.github/ISSUE_TEMPLATE/new-model-addition.yml)

</details>



## Purpose and scope

This page outlines the contributor workflow for adding model architectures to Transformers. The existing model-addition guide recommends trying a modular approach first; it also describes the library’s preference for readable, self-contained model code and a small number of abstraction layers. [docs/source/en/add_new_model.md:16-20]()[docs/source/en/add_new_model.md:35-48]()

A model contribution connects architecture implementation to documentation, repository consistency checks, and the contribution process. This page introduces those areas and links to detailed guides: [Modular Transformers System](#12.1), [Repository Consistency & Documentation Checks](#12.2), [AI Agent Tooling & Automated PR Review](#12.3), and [Contribution Workflow & Issue Templates](#12.4).

Sources: [docs/source/en/add_new_model.md:16-20](), [docs/source/en/add_new_model.md:35-48]()

## Contribution principles

Start by understanding the architecture and looking for existing models or tokenizers that can serve as references. The contribution guide emphasizes composition over unnecessary abstraction, readability, explicit code, descriptive names, and type annotations. [docs/source/en/add_new_model.md:75-85]()[docs/source/en/add_new_model.md:94-108]()

At a high level, a model contribution connects a configuration to model classes built on `PreTrainedConfig` and `PreTrainedModel`. The guide recommends keeping model-specific behavior in the model implementation and using a base model as a component for task-specific heads. [docs/source/en/add_new_model.md:52-73]()

The repository’s agent operating procedure also calls for coordinating on the matching issue, checking for overlapping work, and running style or repository checks before opening a PR. [`.ai/AGENTS.md:15-28`]() [`.ai/AGENTS.md:1-9`]() See [Contribution Workflow & Issue Templates](#12.4) for the broader contributor process.

Sources: [docs/source/en/add_new_model.md:52-85](), [docs/source/en/add_new_model.md:94-108](), [.ai/AGENTS.md:1-9](), [.ai/AGENTS.md:15-28]()

## Modular Transformers System

The model-addition guide recommends trying the modular approach first. The modular system is the path to investigate when a new architecture can build on existing model components; its child page covers `modular_*.py` inheritance, generated model files, conversion checks, dependency mapping, and examples. [docs/source/en/add_new_model.md:16-20]()

The repository guidance distinguishes modular source files from generated model files and legacy copied code. In particular, it says to edit a modular source rather than its generated output when one exists. [.ai/AGENTS.md:30-40]()

For implementation and conversion details, see [Modular Transformers System](#12.1).

Sources: [docs/source/en/add_new_model.md:16-20](), [.ai/AGENTS.md:30-40]()

## Legacy model implementation

A model that does not fit the modular approach may require a direct implementation. The contributor guide describes a model/configuration relationship based on `PreTrainedModel` and `PreTrainedConfig`, with model behavior in the modeling file and task-specific heads composing the base model. [docs/source/en/add_new_model.md:52-73]()

The guide also highlights serialization: `PreTrainedModel` and `PreTrainedConfig` provide pretrained save/load methods, and saving the model also saves its configuration. [docs/source/en/add_new_model.md:34-40]()[docs/source/en/add_new_model.md:54-73]() For architecture-specific implementation guidance, consult the full [model contribution guide](docs/source/en/add_new_model.md).

Sources: [docs/source/en/add_new_model.md:34-40](), [docs/source/en/add_new_model.md:52-73]()

## Repository Consistency & Documentation Checks

Adding a model also means keeping its documentation and repository integration consistent. The child page covers the `utils/` checker scripts, including checks for repository structure, configuration attributes, package initialization, auto mappings, docstrings, types, and noisy comments, as well as CI enforcement.

The repository’s documented command overview distinguishes `make style`, `make typing`, `make fix-repo`, and `make check-repo`. It recommends running `make style` or `make fix-repo` as a final step before opening a PR. [.ai/AGENTS.md:1-9]()

For the checks and their intended role in the contribution workflow, see [Repository Consistency & Documentation Checks](#12.2).

Sources: [.ai/AGENTS.md:1-9]()

## AI Agent Tooling & Automated PR Review

The repository provides an operating procedure for hosted and local coding agents, including setup guidance and rules for issue coordination, overlapping work, and first-time contributors. [.ai/AGENTS.md:11-28]() The child page covers the `.ai/` directory, agent review guidance, documentation checks, skills, and the workflows that use them.

For details, see [AI Agent Tooling & Automated PR Review](#12.3).

Sources: [.ai/AGENTS.md:11-28]()

## Contribution Workflow & Issue Templates

The new-model issue template asks for a model description, open-source status for the implementation and weights, and useful implementation, weight, and author links. [.github/ISSUE_TEMPLATE/new-model-addition.yml:1-31]() The child page covers this entry point alongside the broader contribution guidance, PR and issue templates, and repository review process.

For details, see [Contribution Workflow & Issue Templates](#12.4).

Sources: [.github/ISSUE_TEMPLATE/new-model-addition.yml:1-31]()

## From architecture concept to code entities

This diagram connects the contributor’s architecture and configuration concepts to the code entities named in the model-addition guide.

**Architecture concepts and model classes**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Architecture["New model architecture"]
        Blueprint["Model configuration blueprint"]
        TaskHead["Task-specific model head"]
        Persistence["Save and load pretrained weights"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Config["PreTrainedConfig"]
        Model["PreTrainedModel"]
        ModelFile["modeling.py"]
        ConfigAttribute["model.config"]
        FromPretrained["from_pretrained"]
        SavePretrained["save_pretrained"]
    end

    Architecture --> ModelFile
    Blueprint --> Config
    Config --> ConfigAttribute
    TaskHead --> Model
    Persistence --> FromPretrained
    Persistence --> SavePretrained
    Model --> Config
```

Sources: [docs/source/en/add_new_model.md:52-73]()

This diagram relates contributor goals to named repository guidance and checks. It gives a high-level map; the child pages cover modular conversion, checker details, and contribution procedures.

**Contributor goals and repository entities**

```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Reuse["Reuse suitable existing model components"]
        Implement["Implement model behavior"]
        Document["Document the model"]
        Validate["Check readability and consistency"]
        Coordinate["Coordinate work before opening a PR"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        ModularGuide["docs/source/en/modular_transformers.md"]
        LegacyGuide["docs/source/en/add_new_model.md"]
        ModelFile["modeling.py"]
        ConfigBase["PreTrainedConfig"]
        ModelBase["PreTrainedModel"]
        StyleCommand["make style"]
        RepoCommand["make check-repo"]
        ModelIssue[".github/ISSUE_TEMPLATE/new-model-addition.yml"]
        AgentGuide[".ai/AGENTS.md"]
    end

    Reuse --> ModularGuide
    Implement --> LegacyGuide
    Implement --> ModelFile
    Implement --> ConfigBase
    Implement --> ModelBase
    Document --> LegacyGuide
    Validate --> StyleCommand
    Validate --> RepoCommand
    Coordinate --> ModelIssue
    Coordinate --> AgentGuide
```

Sources: [docs/source/en/add_new_model.md:16-20](), [docs/source/en/add_new_model.md:52-85](), [.ai/AGENTS.md:1-9](), [.ai/AGENTS.md:15-28](), [.github/ISSUE_TEMPLATE/new-model-addition.yml:1-31]()

## Related child pages

| Page | Focus |
| --- | --- |
| [Modular Transformers System](#12.1) | `modular_*.py` inheritance, `modular_model_converter.py`, `check_modular_conversion.py`, dependency mapping, and `examples/modular-transformers/`. |
| [Repository Consistency & Documentation Checks](#12.2) | Repository checker scripts, documentation and type checks, and CI enforcement. |
| [AI Agent Tooling & Automated PR Review](#12.3) | `.ai/` agent guidance, review and documentation rules, skills, and related GitHub workflows. |
| [Contribution Workflow & Issue Templates](#12.4) | Contributor guidance, issue and PR templates, and the new-model proposal form. |

The modular approach is the recommended starting point; repository checks help maintain consistency as a model is integrated. [docs/source/en/add_new_model.md:16-20]() The issue template and agent guidance add proposal and coordination context to that implementation workflow. [.github/ISSUE_TEMPLATE/new-model-addition.yml:1-31]()[.ai/AGENTS.md:15-28]()

Sources: [docs/source/en/add_new_model.md:16-20](), [.github/ISSUE_TEMPLATE/new-model-addition.yml:1-31](), [.ai/AGENTS.md:15-28]()

---

