<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/sense2vec · page 4 Integration and Usage · fetched 2026-11-19 -->

# Integration and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.cfg](setup.cfg)

</details>



This document covers the various ways to integrate sense2vec with external tools and frameworks for NLP workflows. It provides an overview of integration patterns, configuration mechanisms, and deployment strategies for using sense2vec in different contexts.

For specific details on spaCy pipeline integration, see [spaCy Integration](#4.1). For Prodigy annotation workflows, see [Prodigy Integration](#4.2).

## Integration Architecture Overview

The sense2vec system provides multiple integration points through well-defined interfaces and entry points, enabling seamless integration with various NLP tools and frameworks.

```mermaid
graph TB
    subgraph "Core sense2vec System"
        S2V["Sense2Vec"]
        S2VComp["Sense2VecComponent"]
        Registry["registry"]
    end
    
    subgraph "Integration Entry Points"
        SpacyFactory["spacy_factories<br/>sense2vec"]
        ProdigyRecipes["prodigy_recipes<br/>teach, eval, to-patterns"]
    end
    
    subgraph "External Framework Integration"
        SpacyPipeline["spaCy Language Pipeline"]
        ProdigyUI["Prodigy Annotation Interface"]
        StreamlitApp["Streamlit Demo App"]
        CustomApps["Custom Applications"]
    end
    
    subgraph "Configuration & Setup"
        SetupCfg["setup.cfg<br/>Entry Points"]
        InitConfig["initialize.components"]
        DiskSerialization["to_disk/from_disk"]
    end
    
    %% Entry point connections
    SetupCfg --> SpacyFactory
    SetupCfg --> ProdigyRecipes
    
    %% Core component relationships
    SpacyFactory --> S2VComp
    S2VComp --> S2V
    S2V --> Registry
    
    %% Integration pathways
    SpacyFactory --> SpacyPipeline
    ProdigyRecipes --> ProdigyUI
    S2V --> StreamlitApp
    S2V --> CustomApps
    
    %% Configuration flow
    InitConfig --> S2VComp
    DiskSerialization --> S2V
    DiskSerialization --> S2VComp
```

Sources: [setup.cfg:40-48](), [README.md:142-157](), [README.md:749-767]()

## Core Integration Patterns

sense2vec supports three primary integration patterns, each optimized for different use cases and workflows.

### Standalone Usage Pattern

The `Sense2Vec` class can be used directly for vector operations and similarity queries without external framework dependencies.

```mermaid
graph LR
    App["Application Code"]
    S2V["Sense2Vec"]
    VectorOps["Vector Operations<br/>similarity, most_similar"]
    DiskStorage["Disk Storage<br/>from_disk, to_disk"]
    
    App --> S2V
    S2V --> VectorOps
    S2V --> DiskStorage
```

This pattern is used when applications need direct access to vector operations without spaCy's linguistic processing pipeline.

Sources: [README.md:44-58](), [README.md:226-240]()

### Pipeline Component Pattern

The `Sense2VecComponent` integrates with spaCy's processing pipeline through the factory system, enabling automatic phrase detection and vector assignment.

```mermaid
graph TB
    NLP["nlp = spacy.load()"]
    Factory["make_sense2vec"]
    Component["Sense2VecComponent"]
    Pipeline["Processing Pipeline"]
    Extensions["Token/Span Extensions<br/>_.s2v_vec, _.s2v_most_similar"]
    
    NLP --> Factory
    Factory --> Component
    Component --> Pipeline
    Pipeline --> Extensions
```

The component factory is registered via entry points and can be added to any spaCy pipeline using `nlp.add_pipe("sense2vec")`.

Sources: [setup.cfg:41-42](), [README.md:140-157](), [README.md:564-599]()

### Recipe Integration Pattern

Prodigy recipes provide pre-built annotation interfaces that leverage sense2vec for various NLP tasks.

```mermaid
graph TB
    CLI["prodigy command"]
    Recipes["Recipe Functions<br/>teach, eval, to_patterns"]
    S2V["Sense2Vec"]
    UI["Prodigy Web Interface"]
    
    CLI --> Recipes
    Recipes --> S2V
    Recipes --> UI
```

Each recipe is registered as an entry point and provides a complete annotation workflow.

Sources: [setup.cfg:43-48](), [README.md:749-933]()

## Integration Mechanisms

### Entry Point Registration

The package registers its integration points through setuptools entry points defined in `setup.cfg`.

| Entry Point Type | Name | Target Function |
|------------------|------|----------------|
| `spacy_factories` | `sense2vec` | `sense2vec:component.make_sense2vec` |
| `prodigy_recipes` | `sense2vec.teach` | `sense2vec:prodigy_recipes.teach` |
| `prodigy_recipes` | `sense2vec.eval` | `sense2vec:prodigy_recipes.evaluate` |
| `prodigy_recipes` | `sense2vec.eval-most-similar` | `sense2vec:prodigy_recipes.eval_most_similar` |
| `prodigy_recipes` | `sense2vec.eval-ab` | `sense2vec:prodigy_recipes.eval_ab` |

Sources: [setup.cfg:40-48]()

### Component Factory System

The `make_sense2vec` factory function creates and configures `Sense2VecComponent` instances within spaCy pipelines.

```mermaid
graph LR
    SpacyConfig["spaCy Config"]
    Factory["make_sense2vec"]
    Component["Sense2VecComponent"]
    Vocab["Shared Vocab"]
    
    SpacyConfig --> Factory
    Vocab --> Factory
    Factory --> Component
```

The factory supports configuration parameters for customizing component behavior, including shape, merge_phrases, and lemmatize options.

Sources: [README.md:568-583](), [README.md:585-599]()

### Extension Attribute System

The component registers custom attributes on spaCy's `Token`, `Span`, and `Doc` objects through the extension system.

| Object Type | Attribute | Type | Description |
|-------------|-----------|------|-------------|
| `Doc` | `s2v_phrases` | property | All sense2vec-compatible phrases |
| `Token/Span` | `in_s2v` | property | Whether key exists in vectors |
| `Token/Span` | `s2v_key` | property | The sense2vec key |
| `Token/Span` | `s2v_vec` | property | Vector for the key |
| `Token/Span` | `s2v_freq` | property | Frequency of the key |
| `Token/Span` | `s2v_most_similar` | method | Get n most similar terms |
| `Token/Span` | `s2v_similarity` | method | Similarity to another object |

Sources: [README.md:182-202]()

## Configuration and Deployment

### Training Pipeline Integration

The component can be included in trained spaCy pipelines through configuration in the `[initialize]` block.

```mermaid
graph TB
    TrainingConfig["Training Config<br/>[initialize.components]"]
    DataPath["data_path parameter"]
    InitBlock["Component Initialization"]
    TrainedPipeline["Trained Pipeline<br/>with sense2vec"]
    
    TrainingConfig --> DataPath
    DataPath --> InitBlock
    InitBlock --> TrainedPipeline
```

This allows sense2vec to be packaged with trained models for distribution.

Sources: [README.md:212-224]()

### Serialization Integration

Both `Sense2Vec` and `Sense2VecComponent` support spaCy's serialization protocols for disk and bytes operations.

```mermaid
graph LR
    Component["Sense2VecComponent"]
    Serialization["Serialization Methods<br/>to_disk, from_disk<br/>to_bytes, from_bytes"]
    Storage["Persistent Storage"]
    
    Component --> Serialization
    Serialization --> Storage
```

This enables seamless integration with spaCy's model packaging and deployment workflows.

Sources: [README.md:617-652]()

## Integration Workflow Patterns

### Development Workflow

```mermaid
flowchart TD
    Install["pip install sense2vec"]
    LoadModel["Load/Train sense2vec Model"]
    Choose{Integration Type}
    
    Choose -->|Standalone| Standalone["Direct Sense2Vec Usage"]
    Choose -->|spaCy Pipeline| Pipeline["Add to spaCy Pipeline"]
    Choose -->|Prodigy| Recipes["Use Prodigy Recipes"]
    
    Standalone --> StandaloneOps["Vector Operations<br/>similarity queries"]
    Pipeline --> PipelineOps["Document Processing<br/>with s2v extensions"]
    Recipes --> RecipeOps["Annotation Workflows<br/>terminology building"]
    
    StandaloneOps --> Deploy["Deploy Application"]
    PipelineOps --> Deploy
    RecipeOps --> Deploy
```

### Production Deployment

```mermaid
graph TB
    subgraph "Development Environment"
        DevCode["Application Code"]
        DevModel["sense2vec Model"]
    end
    
    subgraph "Packaging"
        Package["Package Application"]
        ModelData["Model Data Files"]
    end
    
    subgraph "Production Environment"
        ProdApp["Production Application"]
        LoadModel["from_disk() Loading"]
        Runtime["Runtime Operations"]
    end
    
    DevCode --> Package
    DevModel --> ModelData
    Package --> ProdApp
    ModelData --> LoadModel
    ProdApp --> LoadModel
    LoadModel --> Runtime
```

The deployment pattern supports both bundled model distribution and separate model loading for different deployment scenarios.

Sources: [README.md:105-136](), [README.md:534-560]()

---

