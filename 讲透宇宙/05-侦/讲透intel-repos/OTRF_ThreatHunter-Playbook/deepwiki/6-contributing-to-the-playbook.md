<!-- source: DeepWiki mcp.deepwiki.com · repo OTRF/ThreatHunter-Playbook · page 6 Contributing to the Playbook · fetched 2026-11-19 -->

# Contributing to the Playbook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [binder/requirements.txt](binder/requirements.txt)
- [binder/runtime.txt](binder/runtime.txt)
- [docs/library/windows/security_assertion_markup_language.md](docs/library/windows/security_assertion_markup_language.md)
- [resources/README.md](resources/README.md)
- [resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf](resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf)
- [resources/papers/20170612_Detecting_LM.pdf](resources/papers/20170612_Detecting_LM.pdf)
- [resources/papers/Network_Profiling_Using_Flow.pdf](resources/papers/Network_Profiling_Using_Flow.pdf)
- [resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf](resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf)
- [resources/papers/advanced-threat-detection-and-response-tech-brief.pdf](resources/papers/advanced-threat-detection-and-response-tech-brief.pdf)
- [resources/papers/revoke-obfuscation-report.pdf](resources/papers/revoke-obfuscation-report.pdf)
- [resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf](resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf)

</details>



This document provides guidance for those who want to contribute to the ThreatHunter-Playbook repository. It outlines the contribution process, technical requirements, and best practices to ensure that new additions align with the project's goals and structure.

## Purpose and Scope

The ThreatHunter-Playbook is a community-driven, open source project focused on sharing detection logic, adversary tradecraft, and resources for threat hunting. Contributions may include interactive notebooks documenting detection techniques, threat hunting methodologies, adversary behaviors, or relevant tools and resources. This guide helps new contributors understand how to effectively add to the project.

For information about using the playbook's resources, see [Overview](#1).

Sources: [README.md:1-13]()

## Project Overview

Before contributing, it's important to understand how the ThreatHunter-Playbook is structured and how its components interact.

### Project Architecture

```mermaid
flowchart TD
    subgraph "ThreatHunter-Playbook"
        DL["Detection Logic"]
        RF["MITRE ATT&CK Framework"]
        DS["Documentation System"]
        RS["Resources"]
        
        DL --> IN["Interactive Notebooks"]
        IN --> SD["Security Datasets"]
        
        DS --> JB["Jupyter Book"]
        DS --> TC["Table of Contents"]
        DS --> DC["Documentation Content"]
        
        TC --> KL["Knowledge Library"]
        TC --> PH["Pre-Hunt Activities"]
        TC --> GH["Guided Hunts"]
        TC --> TU["Tutorials"]
        
        RS --> TF["Tools/Frameworks"]
        RS --> PP["Papers"]
        RS --> BP["Blog Posts"]
        RS --> PR["Presentations"]
    end
    
    subgraph "Contribution Areas"
        style Contribution Areas fill:#f5f5f5,stroke:#333
        CA1["Detection Techniques"] -.-> DL
        CA2["Documentation"] -.-> DS
        CA3["Resource Links"] -.-> RS
        CA4["Knowledge Library Content"] -.-> KL
        CA5["Guided Hunt Scenarios"] -.-> GH
    end
```

Sources: [README.md:11-21]()

### Documentation System Architecture

```mermaid
graph LR
    subgraph "Documentation System"
        Config["_config.yml"]
        TOC["_toc.yml"]
        Content["Content Files"]
        BuildProc["Build Process"]
    end
    
    subgraph "Output Formats"
        HTML["HTML Website"]
        PDF["PDF/LaTeX"]
    end
    
    subgraph "Interactive Environments"
        Binder["BinderHub"]
        Colab["Google Colab"]
        Thebe["Thebe"]
    end
    
    Config --> BuildProc
    TOC --> BuildProc
    Content --> BuildProc
    BuildProc --> HTML
    BuildProc --> PDF
    
    HTML --> Binder
    HTML --> Colab
    HTML --> Thebe
    
    style Config fill:#f5f5f5,stroke:#333
    style TOC fill:#f5f5f5,stroke:#333
    style Content fill:#f5f5f5,stroke:#333
```

Sources: [README.md:13-14]()

## Types of Contributions

The ThreatHunter-Playbook welcomes various types of contributions:

1. **Detection Techniques**: Interactive notebooks that demonstrate detection logic for specific adversary behaviors
2. **Knowledge Library Content**: Documentation on Windows security components, concepts, and their security implications
3. **Pre-Hunt Activities**: Guidance on data preparation and management for effective threat hunting
4. **Guided Hunt Scenarios**: Step-by-step guides for specific threat hunting scenarios
5. **Resource Links**: Tools, papers, blog posts, and presentations relevant to threat hunting
6. **Documentation Improvements**: Enhancements to existing documentation

### MITRE ATT&CK Integration

All detection-related contributions should be mapped to the MITRE ATT&CK framework:

```mermaid
graph LR
    ATT["MITRE ATT&CK Framework"]
    
    subgraph "Tactics"
        IA["Initial Access"]
        Ex["Execution"]
        PE["Privilege Escalation"]
        CA["Credential Access"]
        DE["Defense Evasion"]
        LM["Lateral Movement"]
    end
    
    subgraph "Contribution Mapping"
        style Contribution Mapping fill:#f5f5f5,stroke:#333
        H1["LSASS Memory Access Detection"]
        H2["PowerShell Execution Detection"]
        H3["Registry Modification Detection"]
        H4["Process Injection Detection"]
        H5["Service Installation Detection"]
    end
    
    ATT --> Tactics
    CA --> H1
    Ex --> H2
    DE --> H3
    DE --> H4
    PE --> H5
```

Sources: [README.md:11-13]()

## Technical Requirements

### Environment Setup

To contribute to the ThreatHunter-Playbook, you'll need:

1. Python 3.9 environment
2. Required Python packages:

| Package | Version |
|---------|---------|
| pandas | 1.4.4 |
| jupytext | 1.14.1 |
| itables | 1.3.0 |
| requests | 2.28.1 |

Sources: [binder/runtime.txt:1](), [binder/requirements.txt:1-4]()

### Notebook Execution Environment

```mermaid
graph TD
    subgraph "Notebook Content Creation"
        DT["Detection Technique"]
        QR["Queries"]
        CD["Code"]
        TT["Text/Tutorial"]
    end
    
    subgraph "Execution Environments"
        LO["Local"]
        BH["BinderHub"]
        GC["Google Colab"]
    end
    
    subgraph "Dependencies"
        PV["Python 3.9"]
        PD["pandas 1.4.4"]
        JT["jupytext 1.14.1"]
        IT["itables 1.3.0"]
        RQ["requests 2.28.1"]
    end
    
    DT --> LO
    QR --> LO
    CD --> LO
    TT --> LO
    
    Dependencies --> LO
    Dependencies --> BH
    Dependencies --> GC
    
    LO --> SD["Security Datasets"]
    BH --> SD
    GC --> SD
    
    SD --> Results["Detection Results"]
```

Sources: [binder/runtime.txt:1](), [binder/requirements.txt:1-4](), [README.md:11]()

## Contribution Workflow

### Getting Started

1. **Fork the Repository**: First, fork the [OTRF/ThreatHunter-Playbook](https://github.com/OTRF/ThreatHunter-Playbook) repository to your personal GitHub account.
2. **Clone Your Fork**: Clone your forked repository to your local machine.

```bash
git clone https://github.com/YOUR-USERNAME/ThreatHunter-Playbook.git
cd ThreatHunter-Playbook
```

3. **Set Up the Environment**: Install the required Python packages.

```bash
pip install pandas==1.4.4 jupytext==1.14.1 itables==1.3.0 requests==2.28.1
```

### Making Changes

```mermaid
flowchart TD
    Fork["Fork Repository"]
    Clone["Clone Repository"]
    Branch["Create Branch"]
    SetupEnv["Setup Environment"]
    ImplementChanges["Implement Changes"]
    TestChanges["Test Changes"]
    CommitChanges["Commit Changes"]
    PushChanges["Push Changes"]
    CreatePR["Create Pull Request"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> SetupEnv
    SetupEnv --> ImplementChanges
    ImplementChanges --> TestChanges
    TestChanges --> CommitChanges
    CommitChanges --> PushChanges
    PushChanges --> CreatePR
    
    subgraph "Contribution Types"
        NotebookContribution["Notebook Contribution"]
        DocumentationContribution["Documentation Contribution"]
        ResourceContribution["Resource Contribution"]
    end
    
    NotebookContribution -.-> ImplementChanges
    DocumentationContribution -.-> ImplementChanges
    ResourceContribution -.-> ImplementChanges
    
    subgraph "Testing"
        LocalExecution["Local Execution"]
        BinderExecution["Binder Execution"]
    end
    
    LocalExecution -.-> TestChanges
    BinderExecution -.-> TestChanges
```

#### For Notebook Contributions:

1. Create a new Jupyter notebook in the appropriate directory based on the MITRE ATT&CK tactic/technique.
2. Include the following sections in your notebook:
   - Title and description
   - MITRE ATT&CK mapping
   - Detection logic/query
   - Example output
   - False positives/negatives
   - References

#### For Documentation Contributions:

1. Make changes to the markdown files in the `docs` directory.
2. Follow the existing documentation structure and style.

#### For Resource Contributions:

1. Add new resources to the appropriate section in the `resources` directory.
2. Include a brief description of the resource and its relevance to threat hunting.

### Submitting Your Contribution

1. **Commit Your Changes**: Once you've made your changes, commit them with a descriptive message.

```bash
git add .
git commit -m "Add detection for [technique name]"
```

2. **Push to Your Fork**: Push your changes to your forked repository.

```bash
git push origin your-branch-name
```

3. **Create a Pull Request**: Go to the original [OTRF/ThreatHunter-Playbook](https://github.com/OTRF/ThreatHunter-Playbook) repository and create a pull request from your fork.

4. **Describe Your Changes**: In the pull request, describe what you've added or changed and why it's valuable.

5. **Respond to Feedback**: Project maintainers may provide feedback on your contribution. Be prepared to make adjustments based on their suggestions.

## Documentation Guidelines

### Content Structure

All documentation should follow this general structure:

| Section | Description |
|---------|-------------|
| Title | Clear title that describes the content |
| Overview | Brief introduction to the topic |
| MITRE ATT&CK Mapping | Relevant tactics and techniques |
| Prerequisites | Required knowledge or data sources |
| Detection Logic | Queries, algorithms, or methods |
| Example | Working example with sample data |
| References | Links to additional resources |

### Markdown Formatting

- Use headers (`#`, `##`, `###`) for section titles
- Use code blocks for queries and code examples
- Use tables to organize information
- Include images where helpful
- Use links to reference external resources

## Resource Contributions

If you're adding resources to the project, ensure they follow the structure in the resources directory:

| Type | Format |
|------|--------|
| Tools/Frameworks | Name, Description, Author |
| Papers | Name, Description, Author |
| Blog Posts | Name, Description, Author |
| Presentations | Session Title, Description, Speaker, Reference |

Sources: [resources/README.md:9-61]()

## Community Guidelines

As a community-driven project, we expect contributors to:

1. **Be Respectful**: Treat other contributors with respect and consideration.
2. **Be Constructive**: Provide constructive feedback and be open to receiving it.
3. **Stay Focused**: Keep contributions relevant to the project's goals of improving threat hunting capabilities.
4. **Give Credit**: Properly attribute work that isn't your own.

## License Information

The ThreatHunter-Playbook is released under the MIT License. By contributing to this project, you agree that your contributions will be licensed under the project's MIT license.

Sources: [LICENSE:1-21]()

## Additional Resources

For more information about the project and its components, see:

- [Project Goals and Benefits](#1.1)
- [MITRE ATT&CK Integration](#1.2)
- [System Architecture](#2)
- [Content Organization](#3)

For technical questions or support, you can reach out to the project maintainers:

- Roberto Rodriguez [@Cyb3rWard0g](https://twitter.com/Cyb3rWard0g)
- Jose Luis Rodriguez [@Cyb3rPandaH](https://twitter.com/Cyb3rPandaH)

Sources: [README.md:22-32]()