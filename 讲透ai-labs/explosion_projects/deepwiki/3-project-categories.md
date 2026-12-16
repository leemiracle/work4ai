<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/projects · page 3 Project Categories · fetched 2026-11-19 -->

# Project Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/README.md](benchmarks/README.md)
- [benchmarks/ner_conll03/README.md](benchmarks/ner_conll03/README.md)
- [benchmarks/parsing_penn_treebank/README.md](benchmarks/parsing_penn_treebank/README.md)
- [benchmarks/speed/README.md](benchmarks/speed/README.md)
- [benchmarks/textcat_architectures/README.md](benchmarks/textcat_architectures/README.md)
- [experimental/README.md](experimental/README.md)
- [integrations/fastapi/README.md](integrations/fastapi/README.md)
- [integrations/huggingface_hub/.gitignore](integrations/huggingface_hub/.gitignore)
- [integrations/huggingface_hub/README.md](integrations/huggingface_hub/README.md)
- [integrations/huggingface_hub/assets/.gitattributes](integrations/huggingface_hub/assets/.gitattributes)
- [integrations/huggingface_hub/assets/fashion_brands_eval.jsonl](integrations/huggingface_hub/assets/fashion_brands_eval.jsonl)
- [integrations/huggingface_hub/assets/fashion_brands_training.jsonl](integrations/huggingface_hub/assets/fashion_brands_training.jsonl)
- [integrations/huggingface_hub/project.yml](integrations/huggingface_hub/project.yml)
- [integrations/huggingface_hub/requirements.txt](integrations/huggingface_hub/requirements.txt)
- [integrations/huggingface_hub/scripts/preprocess.py](integrations/huggingface_hub/scripts/preprocess.py)
- [integrations/ray/README.md](integrations/ray/README.md)
- [integrations/streamlit/README.md](integrations/streamlit/README.md)
- [integrations/wandb/README.md](integrations/wandb/README.md)
- [pipelines/README.md](pipelines/README.md)
- [pipelines/edit_tree_lemmatizer/.gitignore](pipelines/edit_tree_lemmatizer/.gitignore)
- [pipelines/edit_tree_lemmatizer/README.md](pipelines/edit_tree_lemmatizer/README.md)
- [pipelines/edit_tree_lemmatizer/__init__.py](pipelines/edit_tree_lemmatizer/__init__.py)
- [pipelines/edit_tree_lemmatizer/project.yml](pipelines/edit_tree_lemmatizer/project.yml)
- [pipelines/edit_tree_lemmatizer/test_project_etl.py](pipelines/edit_tree_lemmatizer/test_project_etl.py)
- [tutorials/README.md](tutorials/README.md)
- [tutorials/nel_emerson/README.md](tutorials/nel_emerson/README.md)
- [tutorials/ner_drugs/README.md](tutorials/ner_drugs/README.md)
- [tutorials/ner_multiple_trials/README.md](tutorials/ner_multiple_trials/README.md)
- [tutorials/ner_pytorch_medical/README.md](tutorials/ner_pytorch_medical/README.md)
- [tutorials/parser_low_resource/project.yml](tutorials/parser_low_resource/project.yml)

</details>



This document provides an overview of the template categorization system used to organize the spaCy project templates. It covers the five main categories of templates available in the repository: benchmarks, tutorials, integrations, pipelines, and experimental projects. Each category serves different purposes and target audiences, from educational examples to production-ready implementations and performance evaluation frameworks.

For detailed information about individual category implementations, see [Benchmarks](#3.1), [Tutorials](#3.2), [Integrations](#3.3), and [Pipelines](#3.4). For coverage of specific notable projects within these categories, see [Notable Projects](#5).

## Repository Category Structure

The template repository is organized into distinct category directories, each containing multiple project templates with standardized `project.yml` configurations:

```mermaid
graph TB
    subgraph "Repository Root"
        benchmarks["benchmarks/"]
        tutorials["tutorials/"]
        integrations["integrations/"]
        pipelines["pipelines/"]
        experimental["experimental/"]
    end
    
    subgraph "Category Contents"
        benchmarks --> bench_projects["10 Performance Evaluation Projects"]
        tutorials --> tut_projects["14 Educational Examples"]
        integrations --> int_projects["5 Third-Party Tool Integrations"]
        pipelines --> pipe_projects["17 Production-Ready Templates"]
        experimental --> exp_projects["4 Research & Experimental Features"]
    end
    
    subgraph "Standard Structure Per Project"
        project_yml["project.yml"]
        readme_md["README.md"]
        assets_dir["assets/"]
        scripts_dir["scripts/"]
        configs_dir["configs/"]
    end
    
    bench_projects --> project_yml
    tut_projects --> project_yml
    int_projects --> project_yml
    pipe_projects --> project_yml
    exp_projects --> project_yml
```

Sources: [benchmarks/README.md:1-16](), [tutorials/README.md:1-20](), [pipelines/README.md:1-23](), [experimental/README.md:1-10](), [integrations/wandb/README.md:1-49](), [integrations/huggingface_hub/README.md:1-57]()

## Category Classification Matrix

| Category | Count | Primary Purpose | Target Audience | Complexity Level |
|----------|-------|----------------|-----------------|------------------|
| **Benchmarks** | 10 | Performance evaluation and comparison | Researchers, ML engineers | Advanced |
| **Tutorials** | 14 | Educational demonstrations | Learners, practitioners | Beginner to Intermediate |
| **Integrations** | 5 | Third-party tool connectivity | Production teams | Intermediate |
| **Pipelines** | 17 | Production-ready implementations | Production teams, developers | Intermediate to Advanced |
| **Experimental** | 4 | Cutting-edge research features | Researchers, early adopters | Advanced |

Sources: [benchmarks/README.md:3-16](), [tutorials/README.md:3-20](), [pipelines/README.md:3-23](), [experimental/README.md:3-10]()

## Template Lifecycle and Categorization

The categorization system reflects the maturity and intended use case of each template:

```mermaid
flowchart LR
    research["Research Ideas"] --> experimental["experimental/"]
    experimental --> tutorials["tutorials/"]
    tutorials --> pipelines["pipelines/"]
    
    subgraph "Cross-Category"
        benchmarks["benchmarks/"]
        integrations["integrations/"]
    end
    
    research --> benchmarks
    tutorials --> integrations
    pipelines --> integrations
    
    subgraph "Template Characteristics"
        experimental --> exp_char["Unstable API<br/>Latest Features<br/>Research Focus"]
        tutorials --> tut_char["Educational Content<br/>Step-by-Step Guides<br/>Documented Examples"]
        pipelines --> pipe_char["Production Ready<br/>Stable API<br/>Performance Optimized"]
        benchmarks --> bench_char["Evaluation Focus<br/>Comparative Analysis<br/>Metrics Collection"]
        integrations --> int_char["External Dependencies<br/>Service Integration<br/>Deployment Focus"]
    end
```

Sources: [experimental/README.md:1-10](), [tutorials/README.md:1-20](), [pipelines/README.md:1-23]()

## Category-Specific File Patterns

Each category follows specific file organization patterns that reflect their intended use:

### Benchmarks Pattern
- Focus on `results.csv`, `metrics/` directories
- Emphasis on comparative analysis scripts
- Multiple dataset configurations

### Tutorials Pattern  
- Extensive `README.md` documentation
- Step-by-step `assets/` with example data
- Educational `scripts/` with comments

### Integrations Pattern
- External service `requirements.txt` files
- Authentication configuration templates
- Service-specific `scripts/` for API integration

### Pipelines Pattern
- Production-optimized `configs/` 
- Minimal documentation, maximum efficiency
- Standardized `project.yml` workflows

```mermaid
graph TD
    subgraph "benchmarks/ Projects"
        speed["speed/"]
        nel_bench["nel/"]
        textcat_arch["textcat_architectures/"]
        
        speed --> speed_results["output/results.csv"]
        nel_bench --> nel_metrics["metrics/nel_scores.json"]
        textcat_arch --> arch_comparison["comparative_analysis.py"]
    end
    
    subgraph "tutorials/ Projects"
        nel_emerson["nel_emerson/"]
        ner_drugs["ner_drugs/"]
        
        nel_emerson --> emerson_readme["README.md (extensive)"]
        ner_drugs --> drugs_assets["assets/drugs_training.jsonl"]
    end
    
    subgraph "integrations/ Projects"
        wandb_int["wandb/"]
        hf_hub["huggingface_hub/"]
        
        wandb_int --> wandb_req["requirements.txt"]
        hf_hub --> hf_scripts["scripts/preprocess.py"]
    end
    
    subgraph "pipelines/ Projects"
        ner_demo["ner_demo/"]
        parser_demo["parser_demo/"]
        
        ner_demo --> ner_config["configs/config.cfg"]
        parser_demo --> parser_yml["project.yml"]
    end
```

Sources: [benchmarks/speed/README.md:1-48](), [tutorials/nel_emerson/README.md:1-80](), [integrations/huggingface_hub/requirements.txt:1-1](), [pipelines/edit_tree_lemmatizer/project.yml:1-67]()

## Integration with Weasel Framework

All categories utilize the Weasel framework through standardized `project.yml` configurations, but with category-specific patterns:

| Category | Typical Workflows | Asset Types | Command Patterns |
|----------|------------------|-------------|------------------|
| Benchmarks | `setup` → `benchmark` → `analyze` | Large datasets, models | `timing_cpu`, `timing_gpu`, `summarize` |
| Tutorials | `all` → `download` → `train` → `evaluate` | Sample data, examples | `preprocess`, `train`, `visualize` |
| Integrations | `login` → `setup` → `deploy` | External configs | `login`, `push_to_hub`, `serve` |
| Pipelines | `preprocess` → `train` → `package` | Production data | `convert`, `train`, `package` |
| Experimental | Custom workflows | Research datasets | Varying, experimental commands |

Sources: [integrations/wandb/README.md:14-37](), [integrations/huggingface_hub/project.yml:41-47](), [tutorials/parser_low_resource/project.yml:41-44](), [pipelines/edit_tree_lemmatizer/project.yml:20-25]()

---

