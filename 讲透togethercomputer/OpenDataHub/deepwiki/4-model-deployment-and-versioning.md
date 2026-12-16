<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/OpenDataHub · page 4 Model Deployment and Versioning · fetched 2026-12-02 -->

# Model Deployment and Versioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/oig_v0.11.yaml](models/oig_v0.11.yaml)
- [models/oig_v0.13.yaml](models/oig_v0.13.yaml)

</details>



## Purpose and Scope

This document describes how trained models in the OpenDataHub system are versioned, tracked, and deployed for use. It covers the model versioning system, YAML file structures, and deployment processes that make models accessible through API endpoints. This represents the final stage of the OpenDataHub pipeline, after models have been trained using the [Training System](#3) and before they're accessed by users.

For information on contributing improvements to models, see the [Contribution Workflow](#5).

## Model YAML Structure

OpenDataHub uses YAML files to document and manage models. There are two primary types of model YAML files:

1. **Version-specific model files** in the `models/` directory (e.g., `oig_v0.11.yaml`, `oig_v0.13.yaml`) that record:
   - `model_name`: Name of the model (e.g., OIG)
   - `version`: Version number (e.g., 0.11, 0.13)
   - `training_config`: List of training configurations used with token counts

2. **Root `model.yaml` file** that serves as a pointer to the current active model, specifying:
   - Where to find the deployed model
   - The Together API endpoint to query the model (optional)

Example of a version-specific model file:

```yaml
model_name: OIG
version: 0.13
training_config:
    - training_22_2_27.yaml for 524M tokens
    - training_22_2_28.yaml for 262M tokens
    - training_22_3_1.yaml for 367M tokens
```

### Repository Structure for Model Files

```mermaid
graph TD
    subgraph "Repository Structure"
        A["OpenDataHub Repository"] --> B["models/ directory"]
        A --> C["model.yaml"]
        A --> D["training_log/"]
        
        B --> E["oig_v0.11.yaml"]
        B --> F["oig_v0.13.yaml"]
        
        E --> G["model_name: OIG<br>version: 0.11<br>training_config:<br>- training_22_2_27.yaml for 524M tokens"]
        
        F --> H["model_name: OIG<br>version: 0.13<br>training_config:<br>- training_22_2_27.yaml for 524M tokens<br>- training_22_2_28.yaml for 262M tokens<br>- training_22_3_1.yaml for 367M tokens"]
        
        C --> I["Points to current model<br>and Together API endpoint"]
    end
```

Sources: [models/oig_v0.11.yaml](), [models/oig_v0.13.yaml](), [README.md:3-5]()

## Model Versioning System

OpenDataHub employs a structured versioning system to track model iterations over time. Each model version is identified by a unique version number and is defined by:

1. The base model name (e.g., OIG)
2. The specific training configurations used 
3. The number of tokens processed during training

Newer model versions typically build upon previous versions by incorporating additional training data. For example, OIG v0.13 includes all the training from v0.11 plus additional training with new configurations.

The following table compares the existing model versions:

| Model Version | Training Configurations | Total Tokens Processed |
|---------------|-------------------------|------------------------|
| OIG v0.11     | training_22_2_27.yaml   | 524M tokens            |
| OIG v0.13     | training_22_2_27.yaml   | 524M tokens            |
|               | training_22_2_28.yaml   | 262M tokens            |
|               | training_22_3_1.yaml    | 367M tokens            |

### Model Versioning Structure

```mermaid
graph TD
    A["models/ directory"] --> B["Model Versions"]
    B --> B1["oig_v0.11.yaml"]
    B --> B2["oig_v0.13.yaml"]
    
    B1 --> C1["Training Config v0.11"]
    C1 --> D1["training_22_2_27.yaml<br>524M tokens"]
    
    B2 --> C2["Training Config v0.13"]
    C2 --> D1
    C2 --> D2["training_22_2_28.yaml<br>262M tokens"]
    C2 --> D3["training_22_3_1.yaml<br>367M tokens"]
    
    B --> E["Together API Endpoint"]
```

Sources: [models/oig_v0.11.yaml](), [models/oig_v0.13.yaml]()

## Model Deployment Process

After a model has been trained, it goes through a deployment process to make it accessible for use. According to the README, this process involves:

1. A `training_log` is committed to the repository documenting the training process
2. A `model.yaml` file is created at the repository root, specifying:
   - Where to find the trained model
   - The Together API endpoint to query the model (optional)

The `model.yaml` file serves as a pointer to the current active model in the system and provides the necessary information for users to access it.

### Model Deployment Workflow

```mermaid
flowchart TD
    A["Training Process<br>with training.yaml"] --> B["Trained Model"]
    A --> C["training_log"]
    B --> D["Version-specific YAML<br>in models/ directory"]
    B & C & D --> E["model.yaml<br>Current Active Model"]
    E --> F["Together API Endpoint"]
    F --> G["User Access"]
```

Sources: [README.md:73-75]()

## Model Access

Models deployed in the OpenDataHub system can be accessed through the Together API endpoint specified in the `model.yaml` file. This provides a standardized interface for users to interact with the trained models.

### Model Access Flow

```mermaid
sequenceDiagram
    participant User
    participant API as "Together API"
    participant Model as "Deployed Model"
    
    User->>API: Send Query
    API->>Model: Process Query
    Model->>API: Generate Response
    API->>User: Return Response
```

Sources: [README.md:74-75]()

## Specialized Model Versions

As mentioned in the README, different specialized versions of the OpenChatKit bot can be found in different branches of the repository. This allows for customized versions of the model tailored to specific tasks or domains.

```mermaid
graph TD
    A["OpenDataHub Repository"] --> B["Main Branch<br>General Purpose Model"]
    A --> C["Specialized Branch 1<br>e.g., text2sql"]
    A --> D["Specialized Branch 2<br>e.g., Code Generation"]
    A --> E["Specialized Branch 3<br>e.g., Domain-Specific Model"]
    
    B --> F["Together API<br>General Endpoint"]
    C --> G["Together API<br>Specialized Endpoint 1"]
    D --> H["Together API<br>Specialized Endpoint 2"]
    E --> I["Together API<br>Specialized Endpoint 3"]
```

Sources: [README.md:7-8]()

---

