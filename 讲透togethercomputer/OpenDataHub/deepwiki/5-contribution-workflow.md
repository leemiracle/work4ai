<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/OpenDataHub · page 5 Contribution Workflow · fetched 2026-12-02 -->

# Contribution Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/oig--new-data-source.md](.github/ISSUE_TEMPLATE/oig--new-data-source.md)
- [.github/ISSUE_TEMPLATE/openchatkit--bug-report.md](.github/ISSUE_TEMPLATE/openchatkit--bug-report.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the processes by which users and community members can contribute to the OpenDataHub repository to improve the quality, capabilities, and performance of the models. It covers the complete workflow from issue reporting to data contribution and model improvement, with a focus on the practical steps required to make effective contributions.

For information about specific dataset structures and formats, see [Dataset Structure and Formats](#2.1). For details on the training system, see [Training System](#3).

Sources: [README.md:77-99]()

## Contribution Types Overview

OpenDataHub supports several types of contributions, each serving different purposes in the model improvement lifecycle:

| Contribution Type | Purpose | Output |
|-------------------|---------|--------|
| Finding Bugs | Identify model performance issues | GitHub issue |
| Fixing Bugs | Provide data to address known issues | Pull request with data |
| Adding New Data Sources | Expand model capabilities with new datasets | Pull request with dataset YAML |
| Creating Specializations | Develop task-specific models | New branch with specialized data |

The following diagram illustrates the high-level contribution workflow:

```mermaid
flowchart TD
    subgraph "Contribution Types"
        A["User/Community"] --> B{"Contribution Type"}
        B -->|"Bug Report"| C["Open Issue"]
        B -->|"Bug Fix"| D["Add Data & Pull Request"]
        B -->|"New Data Source"| E["Add Dataset YAML & Pull Request"]
        B -->|"Specialization"| F["Create New Branch"]
    end
    
    subgraph "Review Process"
        C --> G["OpenDataHub Team Review"]
        D --> G
        E --> G
        G --> H["Model Training"]
        H --> I["Model Update"]
    end

    F --> J["Independent Development"]
    J -.-> G["Optional Merge to Main"]
```

Sources: [README.md:77-99](), [.github/ISSUE_TEMPLATE/openchatkit--bug-report.md:1-33](), [.github/ISSUE_TEMPLATE/oig--new-data-source.md:1-35]()

## Bug Reporting Process

The bug reporting process is the first step in identifying model performance issues that need to be addressed.

### Reporting a Bug

To report a bug in the model's behavior:

1. Navigate to the Issues tab in the OpenDataHub repository
2. Create a new issue using the "OpenChatKit: Bug Report" template
3. Fill in the required information:
   - Clear description of the bug
   - Complete conversation log that demonstrates the issue
   - Expected behavior (what the model should have produced)
   - Version of the model being used
   - Potential fixes (if known)
   - Any additional context

```mermaid
sequenceDiagram
    participant User
    participant GitHub
    participant Team as "OpenDataHub Team"
    
    User->>GitHub: Create new issue
    User->>GitHub: Select "Bug Report" template
    User->>GitHub: Fill in bug details
    User->>GitHub: Submit issue
    GitHub->>Team: Notify about new issue
    Team->>GitHub: Review issue
    Team->>GitHub: Label & prioritize
    Team->>User: Request additional info (if needed)
```

Sources: [.github/ISSUE_TEMPLATE/openchatkit--bug-report.md:1-33](), [README.md:81-84]()

## Data Contribution Process

The data contribution process allows users to contribute fixes or improvements to the model by adding new training data.

### Contributing Data to Fix Issues

To contribute data to fix known issues:

1. Fork the OpenDataHub repository
2. Add your data to the `data` folder following the required format
3. Create a pull request, referencing the issue it addresses
4. The OpenDataHub team will review the contribution, train a model, and merge if approved

### Data Format Options

Users can contribute data in various formats, as outlined in the README:

1. **IOPairs** - Collection of input/output pairs:
```yaml
IOPairs:
- input: "User input text"
  output: "Expected model output"
- input: "Another input"
  output: "Another output"
```

2. **Text** - Pure text samples:
```yaml
Text:
- text: "Text sample 1"
- text: "Text sample 2"
```

3. **HuggingFace** - Link to a HuggingFace dataset:
```yaml
HuggingFace:
- link: "URL to HuggingFace dataset"
```

4. **OpenAIJsonl** - Link to dataset in OpenAI JSONL format:
```yaml
OpenAIJsonl:
- link: "URL to OpenAI format dataset"
```

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Add Data Files to data/ Directory"]
    B --> C{"Choose Data Format"}
    C -->|"IOPairs"| D["Create YAML with input/output pairs"]
    C -->|"Text"| E["Create YAML with text samples"]
    C -->|"HuggingFace"| F["Create YAML with dataset link"]
    C -->|"OpenAIJsonl"| G["Create YAML with JSONL dataset link"]
    D & E & F & G --> H["Create Pull Request"]
    H --> I["Reference Related Issue"]
    I --> J["Team Review & Model Training"]
    J --> K["PR Merged"]
```

Sources: [README.md:13-59](), [README.md:86-92]()

## Adding New Data Sources

Adding new data sources expands the model's capabilities and knowledge. This process has its own dedicated issue template.

### Proposing a New Data Source

1. Create a new issue using the "OIG: New Data Source" template
2. Provide metadata about the data source:
   - Name
   - License
   - Language
   - Multilinguality
   - Download link
   - Source
   - Task types
   - Processor information
   - Description
3. Include example prompts where this data source would be beneficial
4. The OpenDataHub team will review the proposal

### Contributing a New Data Source

After approval of a data source proposal:

1. Fork the repository
2. Create a YAML file in the `data` directory with the metadata and data
3. Submit a pull request with the new data source
4. Link to the original proposal issue

```mermaid
sequenceDiagram
    participant User
    participant GitHub
    participant Team as "OpenDataHub Team"
    
    User->>GitHub: Create "New Data Source" issue
    User->>GitHub: Fill metadata template
    User->>GitHub: Add example prompts
    GitHub->>Team: Notify about new proposal
    Team->>GitHub: Review proposal
    
    alt Proposal Approved
        Team->>User: Approve proposal
        User->>GitHub: Fork repository
        User->>GitHub: Add data YAML to data/
        User->>GitHub: Create pull request
        GitHub->>Team: Notify about pull request
        Team->>GitHub: Review data
        Team->>GitHub: Train with new data
        opt Data Improves Model
            Team->>GitHub: Merge pull request
            Team->>GitHub: Update model.yaml
        end
    end
```

Sources: [.github/ISSUE_TEMPLATE/oig--new-data-source.md:1-35](), [README.md:86-92]()

## Creating Specialized Bots

The OpenDataHub framework allows users to create specialized versions of bots for specific tasks or domains.

### Creating a Specialization

1. Create a new branch in the repository
2. Add specialized data to the `data` folder
3. Update `training.yaml` with specialized mixture weights if needed
4. Document the specialization purpose in the branch's README
5. Optionally, share the specialization by making a pull request to make it an official branch

```mermaid
flowchart TD
    subgraph "Specialization Process"
        A["Create New Branch"] --> B["Add Specialized Data"]
        B --> C["Configure training.yaml"]
        C --> D["Update README"]
        D --> E["Train Specialized Model"]
        
        E --> F{"Share Specialization?"}
        F -->|"Yes"| G["Create PR to Main Repository"]
        F -->|"No"| H["Keep as Personal Branch"]
    end
```

Sources: [README.md:94-97]()

## Contribution Review and Training Process

All contributions go through a review process before being incorporated into the model.

### Review Process

1. OpenDataHub team reviews the issue or pull request
2. For data contributions, the team evaluates data quality, format, and relevance
3. Approved data is used to train or fine-tune the model
4. Training results are logged in `training_log`
5. If successful, the contribution is merged and `model.yaml` is updated

### Training Process

Each merged pull request triggers (currently manually) the training of a model. The `training.yaml` file specifies:

- Training hyperparameters (learning rate, momentum, etc.)
- Dataset mixture weights 

After training, a `training_log` file is committed to the repository, and the `model.yaml` file is updated to point to the new model.

```mermaid
flowchart TD
    subgraph "Contribution to Model Update Process"
        A["User Contribution"] --> B["Team Review"]
        
        B --> C["Data Quality Evaluation"]
        C --> D["Update Data Mixture"]
        
        D --> E["Configure Training Parameters"]
        E --> F["Train/Fine-tune Model"]
        
        F --> G["Evaluate Model Performance"]
        
        G -->|"Improved"| H["Update training_log"]
        H --> I["Update model.yaml"]
        I --> J["Merge Contribution"]
        
        G -->|"Not Improved"| K["Request Refinements"]
        K --> A
    end
```

Sources: [README.md:61-75]()

## Complete Contribution Lifecycle

The following diagram illustrates the complete lifecycle of a contribution, from initial issue reporting to model improvement:

```mermaid
flowchart TD
    subgraph "Contribution Initiation"
        A["User Identifies Issue/Improvement"] --> B{"Issue Type"}
        B -->|"Bug in Model Behavior"| C["Open Bug Report Issue"]
        B -->|"Missing Knowledge"| D["Open Data Source Issue"]
        B -->|"Specialized Use Case"| E["Create Specialized Branch"]
    end
    
    subgraph "Data Preparation"
        C --> F["Collect Fix Data"]
        D --> G["Prepare New Dataset"]
        
        F & G --> H["Format Data According to Standards"]
        H --> I["Create YAML File in data/"]
    end
    
    subgraph "Submission Process"
        I --> J["Create Pull Request"]
        J --> K["Link to Original Issue"]
        K --> L["OpenDataHub Team Review"]
    end
    
    subgraph "Model Improvement Cycle"
        L --> M["Update training.yaml Mixture"]
        M --> N["Train/Fine-tune Model"]
        N --> O["Log Results in training_log"]
        O --> P["Update model.yaml"]
        P --> Q["Deploy Updated Model"]
        Q --> R["Close Original Issue"]
    end
    
    E --> S["Independent Development"]
    S -.-> L
```

Sources: [README.md:77-99](), [.github/ISSUE_TEMPLATE/openchatkit--bug-report.md:1-33](), [.github/ISSUE_TEMPLATE/oig--new-data-source.md:1-35]()

## Key Files in the Contribution Workflow

The contribution workflow interacts with several key files in the repository:

| File | Purpose | Edited By |
|------|---------|-----------|
| `data/*.yaml` | Dataset definitions | Contributors |
| `training.yaml` | Training configuration | OpenDataHub team |
| `training_log` | Record of training runs | Automated (post-training) |
| `model.yaml` | Pointer to latest model | OpenDataHub team |
| `README.md` | Documentation | OpenDataHub team |

Sources: [README.md:3-7](), [README.md:61-75]()

---

