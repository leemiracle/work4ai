<!-- source: DeepWiki mcp.deepwiki.com · repo OTRF/ThreatHunter-Playbook · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/_config.yml](docs/_config.yml)
- [docs/_toc.yml](docs/_toc.yml)
- [resources/README.md](resources/README.md)
- [resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf](resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf)
- [resources/papers/20170612_Detecting_LM.pdf](resources/papers/20170612_Detecting_LM.pdf)
- [resources/papers/Network_Profiling_Using_Flow.pdf](resources/papers/Network_Profiling_Using_Flow.pdf)
- [resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf](resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf)
- [resources/papers/advanced-threat-detection-and-response-tech-brief.pdf](resources/papers/advanced-threat-detection-and-response-tech-brief.pdf)
- [resources/papers/revoke-obfuscation-report.pdf](resources/papers/revoke-obfuscation-report.pdf)
- [resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf](resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf)

</details>



This document provides a comprehensive overview of the technical architecture of the ThreatHunter-Playbook system. It explains the core components and their relationships, including the documentation system, interactive notebooks, execution environments, and integration with the MITRE ATT&CK framework. For information about the specific content organization within these systems, see [Content Organization](#3).

## High-Level Architecture

The ThreatHunter-Playbook consists of several core components that work together to provide threat detection capabilities, documentation, and educational resources.

**High-Level System Architecture**
```mermaid
graph TD
    THP["ThreatHunter-Playbook"] --> DL["Detection Logic"]
    THP --> RF["MITRE ATT&CK Framework"]
    THP --> DS["Documentation System"]
    THP --> RS["Resources"]
    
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
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: README.md, docs/_config.yml, docs/_toc.yml

The ThreatHunter-Playbook is organized around Detection Logic that follows the MITRE ATT&CK framework. This logic is presented as Interactive Notebooks that can be executed against Security Datasets. The Documentation System, built using Jupyter Book, organizes content into a Knowledge Library, Pre-Hunt Activities, Guided Hunts, and Tutorials. Additional Resources include Tools/Frameworks, Papers, Blog Posts, and Presentations.

## Documentation System Architecture

The documentation system is built using Jupyter Book, which transforms markdown and notebook files into a static website and other output formats.

**Documentation System Architecture**
```mermaid
graph LR
    subgraph DocSystem["Documentation System"]
        Config["_config.yml"]
        TOC["_toc.yml"]
        Content["Content Files"]
        BuildProc["Build Process"]
    end
    
    subgraph OutputFormats["Output Formats"]
        HTML["HTML Website"]
        PDF["PDF/LaTeX"]
    end
    
    subgraph InteractiveEnv["Interactive Environments"]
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
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: docs/_config.yml, docs/_toc.yml

The documentation system consists of:
- **Configuration (_config.yml)**: Sets parameters for the documentation site, including title, author, output formats, and launch button settings
- **Table of Contents (_toc.yml)**: Defines the structure of the documentation, organizing content into sections
- **Content Files**: Markdown and notebook files containing the actual content
- **Build Process**: Converts content into HTML and PDF outputs
- **Output Formats**: HTML website and PDF documents
- **Interactive Environments**: Integration with BinderHub, Google Colab, and Thebe for executing notebooks

## Interactive Notebooks

Interactive notebooks are the core of the detection logic implementation. They contain code, queries, and explanations that can be executed against security datasets.

**Interactive Notebook Structure**
```mermaid
graph TD
    subgraph NB["Notebook Content"]
        DT["Detection Logic"]
        QR["Queries"]
        CD["Code"]
        TT["Text/Tutorial"]
    end
    
    subgraph ExEnv["Execution Environments"]
        LO["Local"]
        BH["BinderHub"]
        GC["Google Colab"]
    end
    
    subgraph Dependencies
        PV["Python Version"]
        PD["Pandas"]
        JT["Jupytext"]
        IT["ITables"]
        RQ["Requests"]
    end
    
    NB --> ExEnv
    Dependencies --> ExEnv
    ExEnv --> SD["Security Datasets"]
    SD --> Results["Detection Results"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: README.md, docs/_config.yml

The notebooks contain:

| Component | Description |
|-----------|-------------|
| Detection Logic | Algorithms and techniques for identifying threats |
| Queries | Data extraction and transformation logic |
| Code | Python code for analysis and visualization |
| Text/Tutorial | Explanations and guidance |

These notebooks can be executed in different environments (local, BinderHub, Google Colab) and connect to security datasets to produce detection results.

## Execution Environments

The ThreatHunter-Playbook supports multiple execution environments for running detection logic against datasets.

**Execution Environment Architecture**
```mermaid
graph TD
    subgraph LocalEnv["Local Environment"]
        JP["Jupyter Notebook"]
        PY["Python Interpreter"]
        LC["Local Configuration"]
    end
    
    subgraph BinderEnv["BinderHub Environment"]
        BH["BinderHub Service"]
        DC["Docker Container"]
        BC["Binder Configuration"]
    end
    
    subgraph ColabEnv["Google Colab Environment"]
        GC["Google Colab Service"]
        VC["Virtual Machine"]
        CC["Colab Configuration"]
    end
    
    NB["Notebook Files"] --> JP
    NB --> BH
    NB --> GC
    
    JP --> SD["Security Datasets"]
    BH --> SD
    GC --> SD
    
    SD --> DR["Detection Results"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: README.md, docs/_config.yml

The system supports three main execution environments:
- **Local Environment**: Running notebooks locally using Jupyter Notebook
- **BinderHub Environment**: Running notebooks in a containerized cloud environment 
- **Google Colab Environment**: Running notebooks in Google's cloud-based Jupyter environment

All environments connect to the same security datasets and produce detection results that can be used to validate detection logic.

## Data Flow for Threat Hunting

This diagram illustrates how data flows through the system during the threat hunting process.

**Data Flow Architecture**
```mermaid
flowchart TD
    subgraph DataMgmt["Data Management"]
        DD["Data Documentation"]
        DM["Data Modeling"]
        DS["Data Standardization"]
        DQ["Data Quality"]
    end
    
    subgraph HuntProcess["Hunt Process"]
        KL["Knowledge Library"]
        PH["Pre-Hunt Activities"]
        GH["Guided Hunts"]
    end
    
    subgraph DataSources["Data Sources"]
        EL["Event Logs"]
        SL["Security Logs"]
        PL["PowerShell Logs"]
    end
    
    subgraph TechSystems["Technical Systems"]
        WS["Windows Security"]
        TS["Task Scheduler"]
        AD["Active Directory"]
        DPAPI["Data Protection API"]
        ADFS["ADFS DKM Keys"]
        LSA["LSA Policy Objects"]
    end
    
    DataSources --> DataMgmt
    DataMgmt --> HuntProcess
    TechSystems --> KL
    KL --> GH
    PH --> GH
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: docs/_toc.yml

The data flow starts with Data Sources (Event Logs, Security Logs, PowerShell Logs) which are processed through Data Management activities (Documentation, Modeling, Standardization, Quality). This prepared data is then used in the Hunt Process, which is informed by the Knowledge Library's understanding of Technical Systems.

## MITRE ATT&CK Integration

The MITRE ATT&CK framework is integrated throughout the project, providing a structure for organizing detection logic and understanding adversary behavior.

**MITRE ATT&CK Integration**
```mermaid
graph LR
    ATT["MITRE ATT&CK Framework"]
    
    subgraph Tactics
        IA["Initial Access"]
        Ex["Execution"]
        PE["Privilege Escalation"]
        CA["Credential Access"]
        DE["Defense Evasion"]
        LM["Lateral Movement"]
    end
    
    subgraph Hunts["Guided Hunts"]
        H1["LSASS Memory Read Access"]
        H2["PowerShell Execution"]
        H3["Registry Modifications"]
        H4["DLL Process Injection"]
        H5["Service Installation"]
        H6["WMI Execution"]
    end
    
    ATT --> Tactics
    Ex --> H2
    Ex --> H6
    PE --> H5
    CA --> H1
    DE --> H4
    DE --> H3
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: README.md, docs/_toc.yml

The MITRE ATT&CK framework provides a taxonomy of tactics and techniques used by adversaries. Each guided hunt in the ThreatHunter-Playbook is mapped to specific tactics and techniques, allowing security professionals to focus their hunting efforts on specific adversary behaviors.

## Windows Security Components

The project includes detailed documentation on Windows security components that are relevant to threat hunting scenarios.

**Windows Security Components**
```mermaid
graph TD
    subgraph WindowsSecurity["Windows Security Components"]
        TS["Task Scheduler"]
        ADFS["ADFS DKM Keys"]
        LSA["LSA Policy Objects"]
        DPAPI["Data Protection API"]
        AD["Active Directory"]
        SAML["Security Assertion Markup Language"]
        SAM["Security Account Manager"]
        WMI["Windows Management Instrumentation"]
    end
    
    subgraph HuntScenarios["Hunt Scenarios"]
        CT["Credential Theft"]
        RCE["Remote Code Execution"]
        PrivEsc["Privilege Escalation"]
        DefEv["Defense Evasion"]
    end
    
    ADFS --> CT
    DPAPI --> CT
    LSA --> CT
    SAM --> CT
    TS --> RCE
    WMI --> RCE
    AD --> PrivEsc
    SAML --> DefEv
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: docs/_toc.yml

The Windows security components documented in the Knowledge Library are directly related to the hunt scenarios in the Guided Hunts section. Understanding these components is essential for effective threat hunting in Windows environments.

## Repository Structure

The repository structure reflects the system architecture, with dedicated directories for documentation, resources, and technical content.

**Repository Structure**
```mermaid
graph TD
    Root["ThreatHunter-Playbook/"] --> Docs["docs/"]
    Root --> Resources["resources/"]
    
    Docs --> Config["_config.yml"]
    Docs --> TOC["_toc.yml"]
    Docs --> Library["library/"]
    Docs --> PreHunt["pre-hunt/"]
    Docs --> Hunts["hunts/"]
    Docs --> Tutorials["tutorials/"]
    
    Library --> Windows["windows/"]
    
    Hunts --> WindowsHunts["windows/"]
    WindowsHunts --> HuntNotebooks["**/notebook.md"]
    
    Resources --> Papers["papers/"]
    Resources --> Presentations["presentations/"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: README.md, docs/_toc.yml

The repository is organized into two main directories:
- **docs/**: Contains all documentation and notebook content
  - _config.yml: Configuration for the Jupyter Book
  - _toc.yml: Table of contents structure
  - library/: Knowledge Library content
  - pre-hunt/: Pre-Hunt Activities content
  - hunts/: Guided Hunts notebooks
  - tutorials/: Tutorial content
- **resources/**: Contains additional resources
  - papers/: PDF papers related to threat hunting
  - presentations/: Presentation materials

## Conclusion

The ThreatHunter-Playbook system architecture integrates several key components to provide a comprehensive framework for threat hunting. The documentation system built with Jupyter Book makes the content accessible as a website and PDF. The interactive notebooks enable hands-on execution of detection logic against security datasets, and the integration with the MITRE ATT&CK framework provides a structured approach to understanding adversary behavior.

This architecture supports the project's goals of expediting the development of hunting techniques, helping security researchers understand post-exploitation patterns, sharing resources for validating analytics, mapping datasets to adversarial techniques, and accelerating infosec learning through open source resources.

Sources: README.md, docs/_config.yml, docs/_toc.yml

---

