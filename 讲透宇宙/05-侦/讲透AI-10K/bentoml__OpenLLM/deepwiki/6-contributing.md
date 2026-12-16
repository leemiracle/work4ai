<!-- source: DeepWiki mcp.deepwiki.com · repo bentoml/OpenLLM · page 6 Contributing · fetched 2026-11-19 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.python-version-default](.python-version-default)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [README.md.tpl](README.md.tpl)
- [gen_readme.py](gen_readme.py)
- [release.sh](release.sh)
- [uv.lock](uv.lock)

</details>



This document provides a comprehensive guide for contributing to the OpenLLM project. It covers everything from setting up a development environment to adding new models and submitting pull requests. For information about using OpenLLM to deploy models, see [Deployment](#4).

## Overview of Contribution Process

OpenLLM welcomes contributions of all kinds, including new features, bug fixes, and documentation improvements. The most common contributions include:

1. Adding support for new LLMs to the project
2. Fixing bugs or improving existing functionality  
3. Enhancing documentation
4. Creating custom model repositories

The contribution workflow involves forking the repository, setting up a development environment, making changes, and submitting a pull request.

### Contribution Workflow Diagram

```mermaid
flowchart TD
    Dev["Developer"] --> Fork["1. Fork Repository"]
    Fork --> Clone["2. Clone Repository"]
    Clone --> Setup["3. Set Up Environment"]
    Setup --> Branch["4. Create Feature Branch"]
    Branch --> Code["5. Make Changes"]
    Code --> Test["6. Test Changes"]
    Test --> PR["7. Submit Pull Request"]
    PR --> Review["8. Code Review"]
    Review -- "Approved" --> Merge["9. Merge to Main"]
    Review -- "Changes Requested" --> Code
```

Sources: [README.md:274-281](), [DEVELOPMENT.md:1-9]()

## Setting Up Your Development Environment

Before contributing to OpenLLM, you need to set up your development environment:

1. Ensure you have Git and Python 3.8+ installed
2. Fork the OpenLLM repository from GitHub
3. Clone your forked repository:
   ```bash
   git clone git@github.com:username/OpenLLM.git && cd openllm
   ```
4. Add the OpenLLM upstream remote:
   ```bash
   git remote add upstream git@github.com:bentoml/OpenLLM.git
   ```
5. Configure git to pull from the upstream remote:
   ```bash
   git switch main # ensure you're on the main branch
   git fetch upstream --tags
   git branch --set-upstream-to=upstream/main
   ```
6. (Optional) Link Python version files:
   ```bash
   ln .python-version-default .python-version
   ```

Sources: [DEVELOPMENT.md:20-51](), [.python-version-default:1-2]()

## Adding New Models

One of the most valuable contributions you can make to OpenLLM is adding support for new LLMs.

### Model Definition Process

```mermaid
flowchart LR
    Developer --> RecipeFile["recipe.yaml"]
    RecipeFile --> ModelDefinition["Define Model Configuration"]
    ModelDefinition --> GenerateBento["Generate Bento"]
    GenerateBento --> TestModel["Test Model"]
    TestModel --> PRSubmission["Submit Pull Request"]
    
    subgraph "Model Definition"
        ModelName["model_name:tag"]
        Project["project: vllm-chat"]
        ServiceConfig["service_config"]
        EngineConfig["engine_config"]
        Template["chat_template"]
        
        ModelName --> Project
        ModelName --> ServiceConfig
        ModelName --> EngineConfig
        ModelName --> Template
    end
```

To add a new model to OpenLLM:

1. Edit the `recipe.yaml` file with the metadata for the new model. Follow this structure:

```yaml
"<model_name>:<model_tag>":
  project: vllm-chat
  service_config:
    name: phi3
    traffic:
      timeout: 300
    resources:
      gpu: 1
      gpu_type: nvidia-tesla-l4
  engine_config:
    model: microsoft/Phi-3-mini-4k-instruct
    max_model_len: 4096
    dtype: half
  chat_template: phi-3
```

Key components:
- `<model_name>`: Type of model (e.g., phi3, llama3)
- `<model_tag>`: Version using format `<model_size>-<model_type>-<precision>[-<quantization>]`
- `project`: Usually "vllm-chat" for most models
- `service_config`: BentoML-related configuration
- `engine_config`: vLLM engine parameters
- `chat_template`: Template for chat models

2. Generate the required bentos:
```bash
BENTOML_HOME=$(openllm repo default)/bentoml/bentos python make.py <model_name>:<model_tag>
```

3. Submit a pull request with your changes

Sources: [DEVELOPMENT.md:57-104]()

## Contributing Bentos and Repositories

### Bentos

OpenLLM manages a [generated bento repository](https://github.com/bentoml/openllm-models). When updating or modifying generated bentos:

1. Update the recipe as described in the previous section
2. Add the generated bentos under `bentoml/bentos`
3. Submit your changes as a pull request

### Custom Repositories

You can create your own managed repository for OpenLLM models:

1. Follow the structure of [bentoml/openllm-models](https://github.com/bentoml/openllm-models)
2. Include a `bentos` directory to store custom LLMs
3. Add your custom repository to OpenLLM:
```bash
openllm repo add <repo_alias> <git_url>
```

Note: Currently, OpenLLM only supports adding public repositories.

Sources: [DEVELOPMENT.md:105-113](), [README.md:234-251]()

## Repository Structure

The following diagram shows the key components of OpenLLM that contributors might work with:

```mermaid
graph TD
    subgraph "OpenLLM Architecture"
        CLI["OpenLLM CLI"]
        ModelMgmt["Model Management"]
        DeploySys["Deployment System"]
        RepoMgmt["Repository Management"]
        
        CLI --> ModelMgmt
        CLI --> DeploySys
        CLI --> RepoMgmt
        
        ModelMgmt --> Models["LLM Models"]
        Models --> vLLM["vLLM Engine"]
        Models --> Transformers["HuggingFace Transformers"]
        
        DeploySys --> LocalDeploy["Local Deployment"]
        DeploySys --> CloudDeploy["BentoCloud Deployment"]
        
        RepoMgmt --> DefaultRepo["Default Repository"]
        RepoMgmt --> CustomRepo["Custom Repositories"]
        
        BentoInfo["BentoInfo"]
        ModelMgmt --> BentoInfo
    end
```

Sources: High-level system diagrams provided

## Release Process

OpenLLM follows semantic versioning for releases. The release process is automated using the `release.sh` script:

```bash
./release.sh --release <major|minor|patch|alpha>
```

This script will:
1. Calculate the new version number based on the specified release type
2. Create a git tag for the new version
3. Push the tag to the repository, triggering the release workflow

The script supports different release types:
- `major`: Increment major version (x.0.0)
- `minor`: Increment minor version (0.x.0)
- `patch`: Increment patch version (0.0.x)
- `alpha`: Create an alpha release (0.0.0-alpha.x)

Sources: [release.sh:1-114]()

## Pull Request Guidelines

When submitting a pull request:

1. Ensure your code follows the project's style and conventions
2. Include tests for new features or bug fixes
3. Update documentation as necessary
4. Provide a clear description of the changes
5. Reference any related issues

The most common pull request types include:

| PR Type | Description | Example |
|---------|-------------|---------|
| Feature | Adding new functionality | Support for a new LLM |
| Bug Fix | Correcting issues | Fix incorrect model loading |
| Documentation | Improving docs | Update model addition guide |
| Performance | Optimizing code | Reduce memory usage |

Sources: [README.md:276-280]()

## Model Integration Process

This diagram shows how new models are integrated into the OpenLLM ecosystem:

```mermaid
flowchart TD
    Developer["Contributor"] --> RecipeUpdate["Update recipe.yaml"]
    RecipeUpdate --> Generate["Generate Bento"]
    Generate --> Test["Test Local Deployment"]
    Test --> Submit["Submit PR to openllm-models"]
    Submit --> Release["Model Released"]
    Release --> ModelRegistry["OpenLLM Model Registry"]
    ModelRegistry --> UserAccess["Users can access via 'openllm model list'"]
    
    subgraph "Model Definition Structure"
        ModelMetadata["Model Metadata"]
        ServiceConfig["Service Configuration"]
        EngineConfig["Engine Configuration"]
        ChatTemplate["Chat Template"]
    end
    
    RecipeUpdate --> ModelMetadata
    RecipeUpdate --> ServiceConfig
    RecipeUpdate --> EngineConfig
    RecipeUpdate --> ChatTemplate
```

Sources: [DEVELOPMENT.md:57-104](), [README.md:234-238]()

## Community Resources

OpenLLM is actively maintained by the BentoML team. To get help with your contributions or connect with other contributors:

- Join the [Slack community](https://l.bentoml.com/join-slack)
- Report bugs by [creating GitHub issues](https://github.com/bentoml/OpenLLM/issues/new/choose)
- Review open [pull requests](https://github.com/bentoml/OpenLLM/pulls)
- Check the [default model repository](https://github.com/bentoml/openllm-models) for examples

Sources: [README.md:270-281]()

---

