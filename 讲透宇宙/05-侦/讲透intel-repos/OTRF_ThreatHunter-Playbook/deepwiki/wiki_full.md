# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/intro.md](docs/intro.md)
- [resources/README.md](resources/README.md)
- [resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf](resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf)
- [resources/papers/20170612_Detecting_LM.pdf](resources/papers/20170612_Detecting_LM.pdf)
- [resources/papers/Network_Profiling_Using_Flow.pdf](resources/papers/Network_Profiling_Using_Flow.pdf)
- [resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf](resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf)
- [resources/papers/advanced-threat-detection-and-response-tech-brief.pdf](resources/papers/advanced-threat-detection-and-response-tech-brief.pdf)
- [resources/papers/revoke-obfuscation-report.pdf](resources/papers/revoke-obfuscation-report.pdf)
- [resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf](resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf)

</details>



The Threat Hunter Playbook is a community-driven, open source project that provides detection logic, adversary tradecraft, and resources to make threat hunting and detection development more efficient. It serves as a comprehensive framework for security professionals to develop, validate, and share detection techniques for cyber threats.

This page provides an overview of the ThreatHunter-Playbook repository, its core components, and how they work together to enable effective threat hunting. For more specific information about the project's goals and benefits, see [Project Goals and Benefits](#1.1). For details on the MITRE ATT&CK integration, refer to [MITRE ATT&CK Integration](#1.2).

## Core Structure and Components

The ThreatHunter-Playbook is architected around several key components that work together to provide a comprehensive threat hunting framework.

```mermaid
graph TD
    subgraph "ThreatHunter-Playbook"
        DL["Detection Logic"]
        RF["MITRE ATT&CK Framework"]
        DS["Documentation System"]
        RS["Resources"]
    end
    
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
    
    IN --> BE["Binder Environment"]
    BE --> PV["Python Version"]
    BE --> DP["Dependencies"]
```

**Core Components Diagram**

Sources: [README.md:1-33]()

The repository is structured around four main components:

1. **Detection Logic**: The practical techniques for identifying threats, encoded in interactive notebooks
2. **MITRE ATT&CK Framework**: The organizing structure for categorizing post-compromise adversary behavior
3. **Documentation System**: Built using Jupyter Book for both static documentation and interactive execution
4. **Resources**: Additional tools, papers, and presentations to support threat hunting activities

## Workflow and Execution Model

The ThreatHunter-Playbook implements a unique execution model that allows users to run detection logic against security datasets both locally and in cloud environments.

```mermaid
flowchart TD
    subgraph "NB[Notebook Content]"
        DT["Detection Logic"]
        QR["Queries"]
        CD["Code"]
        TT["Text/Tutorial"]
    end
    
    subgraph "ExEnv[Execution Environments]"
        LO["Local"]
        BH["BinderHub"]
        GC["Google Colab"]
    end
    
    subgraph "Dependencies"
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
```

**Execution Environment Diagram**

Sources: [README.md:11-13]()

The workflow follows these general steps:

1. Users access detection content through interactive notebooks containing detection logic, queries, and code
2. These notebooks can be executed in various environments:
   - Locally on the user's machine
   - Remotely through BinderHub cloud computing environments
   - Via Google Colab
3. The notebooks connect to pre-recorded security datasets to demonstrate detection techniques
4. Results are generated, validating the effectiveness of the detection logic

## Data Flow for Threat Hunting

The data flow in the ThreatHunter-Playbook follows a structured approach to ensure effective threat hunting.

```mermaid
flowchart TD
    subgraph "DataSources[Data Sources]"
        EL["Event Logs"]
        SL["Security Logs"]
        PL["PowerShell Logs"]
    end
    
    subgraph "DataMgmt[Data Management]"
        DD["Data Documentation"]
        DM["Data Modeling"]
        DS["Data Standardization"]
        DQ["Data Quality"]
    end
    
    subgraph "HuntProcess[Hunt Process]"
        KL["Knowledge Library"]
        PH["Pre-Hunt Activities"]
        GH["Guided Hunts"]
    end
    
    subgraph "TechSystems[Technical Systems]"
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
```

**Data Flow Diagram**

Sources: [README.md:11-13]()

The data flow process involves:

1. **Data Sources**: Various logs and data points that contain evidence of potential threats
2. **Data Management**: Activities to ensure data is properly documented, modeled, standardized, and quality-checked
3. **Technical Systems Knowledge**: Understanding of Windows security components that are potential targets for threats
4. **Hunt Process**: Leveraging the Knowledge Library and Pre-Hunt Activities to conduct Guided Hunts

## MITRE ATT&CK Integration

The ThreatHunter-Playbook is tightly integrated with the MITRE ATT&CK framework, organizing detection techniques according to adversary tactics and techniques.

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
    
    subgraph "Hunts[Guided Hunts]"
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
```

**MITRE ATT&CK Integration Diagram**

Sources: [README.md:11-13]()

The MITRE ATT&CK integration provides:

1. A standardized taxonomy for classifying adversary behaviors
2. Mapping of guided hunts to specific tactics and techniques
3. A common language for discussing threat hunting activities
4. Structure for organizing detection content in a meaningful way

## Documentation System

The ThreatHunter-Playbook's documentation is built using Jupyter Book, which enables both static documentation and interactive execution of code.

```mermaid
graph LR
    subgraph "DocSystem[Documentation System]"
        Config["_config.yml"]
        TOC["_toc.yml"]
        Content["Content Files"]
        BuildProc["Build Process"]
    end
    
    subgraph "OutputFormats[Output Formats]"
        HTML["HTML Website"]
        PDF["PDF/LaTeX"]
    end
    
    subgraph "InteractiveEnv[Interactive Environments]"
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
```

**Documentation System Diagram**

Sources: [docs/intro.md:15-42](), [README.md:13-22]()

The documentation system consists of:

1. **Configuration Files**: `_config.yml` and `_toc.yml` that define the structure and settings
2. **Content Files**: Markdown, Jupyter notebooks, and other content that make up the playbook
3. **Build Process**: Converts content into HTML and PDF formats
4. **Interactive Environments**: Allow execution of notebook content directly from the documentation

## Key Benefits and Use Cases

The ThreatHunter-Playbook provides several key benefits for security professionals:

| Benefit | Description |
|---------|-------------|
| Expedited Development | Accelerates development of techniques and hypotheses for hunting campaigns |
| Behavior Pattern Understanding | Helps security researchers understand patterns of behavior during post-exploitation |
| Validation Resources | Shares resources to validate analytics locally or remotely through cloud computing |
| Dataset Mapping | Maps pre-recorded datasets to adversarial techniques for practical examples |
| Learning Acceleration | Accelerates infosec learning through structured, open source resources |

Sources: [README.md:14-20](), [docs/intro.md:24-30]()

## Resources and Community

The ThreatHunter-Playbook includes a rich collection of resources to support the threat hunting community:

- **Tools and Frameworks**: Hunter, Clearcut, Assimilate, and other tools for threat hunting
- **Papers**: "Subverting Trust in Windows," "Revoke-Obfuscation," and other research papers
- **Blog Posts**: Content on threat modeling, host-based detection techniques, and more
- **Presentations**: Conference sessions on detection techniques, adversarial simulation, and more

These resources are curated to help security professionals learn about threat hunting techniques and stay current with the latest adversary tradecraft.

Sources: [resources/README.md:9-61]()

## Conclusion

The ThreatHunter-Playbook provides a structured, community-driven approach to threat hunting that leverages the MITRE ATT&CK framework and interactive notebooks. By combining educational content with practical detection techniques, the playbook helps security professionals develop effective threat hunting capabilities and share their knowledge with the community.

For more detailed information about specific aspects of the ThreatHunter-Playbook, refer to the other sections of this wiki.

Sources: [README.md:1-33](), [docs/intro.md:15-42]()

---

# Page: Project Goals and Benefits

# Project Goals and Benefits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/intro.md](docs/intro.md)
- [resources/README.md](resources/README.md)
- [resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf](resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf)
- [resources/papers/20170612_Detecting_LM.pdf](resources/papers/20170612_Detecting_LM.pdf)
- [resources/papers/Network_Profiling_Using_Flow.pdf](resources/papers/Network_Profiling_Using_Flow.pdf)
- [resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf](resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf)
- [resources/papers/advanced-threat-detection-and-response-tech-brief.pdf](resources/papers/advanced-threat-detection-and-response-tech-brief.pdf)
- [resources/papers/revoke-obfuscation-report.pdf](resources/papers/revoke-obfuscation-report.pdf)
- [resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf](resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf)

</details>



This page provides an overview of the key goals and benefits of the ThreatHunter-Playbook project. For information about how the project integrates with the MITRE ATT&CK framework, see [MITRE ATT&CK Integration](#1.2).

## Project Purpose

The ThreatHunter-Playbook is a community-driven, open source project created to share detection logic, adversary tradecraft, and resources to make threat detection development more efficient. It addresses the challenges security professionals face when developing effective detection techniques by providing a structured framework, pre-recorded datasets, and interactive validation tools.

All detection documents in this project follow the structure of MITRE ATT&CK, categorizing post-compromise adversary behavior in tactical groups. The content is available in the form of interactive Jupyter notebooks, allowing users to not only read about detection methods but also execute and validate them against security datasets.

Sources: [README.md:10-11]()/[docs/intro.md:22-22]()

## Core Project Goals

```mermaid
graph TD
    subgraph "ThreatHunter-Playbook Goals"
        A["Expedite Detection Development"] --> B["Develop techniques and hypotheses for hunting campaigns"]
        C["Understand Adversary Patterns"] --> D["Help researchers understand post-exploitation behaviors"]
        E["Provide Validation Resources"] --> F["Share tools to validate analytics locally or in cloud environments"]
        G["Map Data to Techniques"] --> H["Connect pre-recorded datasets to adversarial techniques"]
        I["Accelerate Learning"] --> J["Support infosec learning through open source resources"]
    end

    classDef goalNode fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class A,C,E,G,I goalNode;
```

The ThreatHunter-Playbook project has five primary goals:

1. **Expedite Detection Development**: Accelerate the development of techniques and hypotheses for hunting campaigns by providing ready-to-use detection logic that security professionals can adapt to their environments.

2. **Understand Adversary Patterns**: Help security researchers comprehend common patterns of behavior observed during post-exploitation phases of attacks, making it easier to identify similar activities in their environments.

3. **Provide Validation Resources**: Share resources that enable security professionals to validate analytics locally or remotely through cloud computing environments at no cost, reducing the barrier to entry for sophisticated threat hunting.

4. **Map Data to Techniques**: Connect pre-recorded security datasets to specific adversarial techniques, allowing practitioners to see real-world examples of attack patterns and their corresponding evidence.

5. **Accelerate Learning**: Support information security learning through comprehensive open source resources, including tools, papers, blog posts, and presentations related to threat hunting.

Sources: [README.md:14-20]()/[docs/intro.md:24-30]()

## Benefits for Security Professionals

```mermaid
flowchart TB
    subgraph "Benefit Flow for Security Professionals"
        A["ThreatHunter-Playbook"] --> B["Structured Knowledge"]
        A --> C["Interactive Notebooks"]
        A --> D["Pre-recorded Datasets"]
        A --> E["Community Contributions"]
        
        B --> F["More Effective Hunt Strategies"]
        C --> G["Hands-on Learning & Validation"]
        D --> H["Realistic Testing Environment"]
        E --> I["Diverse Detection Techniques"]
        
        F --> J["Improved Detection Capabilities"]
        G --> J
        H --> J
        I --> J
    end
```

The ThreatHunter-Playbook offers several key benefits for security professionals:

| Benefit | Description |
|---------|-------------|
| **Efficiency** | Reduces time spent developing detection techniques from scratch |
| **Structure** | Organizes threat hunting knowledge according to the MITRE ATT&CK framework |
| **Validation** | Provides practical means to test and validate detection logic |
| **Practicality** | Offers real-world examples of adversary techniques and corresponding detection methods |
| **Accessibility** | Makes advanced threat hunting techniques available to a broader audience |
| **Collaboration** | Enables community contributions and knowledge sharing |
| **Skill Development** | Helps professionals build and refine their threat hunting skills |

By providing these benefits, the ThreatHunter-Playbook helps bridge the gap between theoretical knowledge about cyber threats and practical implementation of detection strategies.

Sources: [README.md:10-11]()/[resources/README.md:4-6]()

## Interactive Notebooks and Cloud Computing

```mermaid
flowchart LR
    subgraph "Interactive Notebook Workflow"
        A["Jupyter Notebook"] --> B["Detection Logic"]
        A --> C["Explanatory Text"]
        A --> D["Code Snippets"]
        A --> E["Expected Output"]
        
        B --> F["Execution Environment"]
        D --> F
        
        F --> G["Local Environment"]
        F --> H["BinderHub Cloud"]
        
        G --> I["Security Dataset"]
        H --> I
        
        I --> J["Detection Results"]
        
        J --> K["Validation & Learning"]
    end
```

A key innovation of the ThreatHunter-Playbook is its use of interactive Jupyter notebooks to share detection content. This approach offers several advantages:

1. **Interactive Execution**: Rather than just reading about detection techniques, users can execute the code and observe results.

2. **Integrated Environment**: Notebooks combine text explanations, queries, code, and expected output in a single document.

3. **Cloud Execution**: Through [BinderHub](https://mybinder.readthedocs.io/en/latest/index.html), users can run notebooks in cloud computing environments without setting up local infrastructure.

4. **Dataset Integration**: Notebooks connect directly to [pre-recorded security datasets](https://securitydatasets.com), allowing users to test detection logic against realistic data.

5. **Reproducible Results**: Standardized environments ensure consistent results across different users and systems.

This interactive approach transforms threat hunting from a theoretical exercise into a practical, hands-on learning experience, making it more accessible and effective.

Sources: [README.md:11-11]()/[docs/intro.md:22-22]()

## Community Collaboration Benefits

The open source, community-driven nature of the ThreatHunter-Playbook creates a collaborative ecosystem with several advantages:

1. **Diverse Expertise**: Contributors bring varied backgrounds and experiences, resulting in more comprehensive detection techniques.

2. **Continuous Improvement**: The community can refine and enhance detection logic over time, adapting to evolving threats.

3. **Knowledge Sharing**: Security professionals can learn from each other's approaches and methodologies.

4. **Collective Validation**: Detection techniques undergo scrutiny from multiple experts, improving reliability.

5. **Reduced Duplication**: Security teams don't need to independently develop similar detection capabilities.

This collaborative approach helps raise the collective security posture across organizations by democratizing access to advanced threat hunting techniques.

Sources: [README.md:11-11]()/[resources/README.md:4-6]()

## Relationship to MITRE ATT&CK Framework

```mermaid
graph TD
    subgraph "MITRE ATT&CK Integration"
        A["MITRE ATT&CK Framework"] --> B["Tactics"]
        A --> C["Techniques"]
        A --> D["Procedures"]
        
        B --> E["ThreatHunter-Playbook Structure"]
        C --> E
        D --> E
        
        E --> F["Categorized Detection Documents"]
        E --> G["Mapped Datasets"]
        E --> H["Hunt Notebooks"]
        
        F --> I["Systematic Threat Hunting"]
        G --> I
        H --> I
    end
```

The ThreatHunter-Playbook is tightly integrated with the MITRE ATT&CK framework, which provides several benefits:

1. **Standardized Taxonomy**: Using the ATT&CK framework provides a common language for describing adversary tactics and techniques.

2. **Comprehensive Coverage**: The framework helps ensure detection capabilities address the full spectrum of adversary behaviors.

3. **Contextual Understanding**: Security professionals can understand how specific detection techniques relate to broader attack patterns.

4. **Focus on Post-Compromise**: The project emphasizes detection of activities that occur after initial compromise, where traditional security tools often have gaps.

5. **Tactical Organization**: Detection techniques are organized into tactical groups, making it easier to develop systematic hunting campaigns.

This integration with ATT&CK helps security teams develop more strategic and comprehensive detection capabilities rather than focusing on isolated indicators.

Sources: [README.md:11-11]()/[docs/intro.md:22-22]()

## Summary

The ThreatHunter-Playbook project provides significant value to the security community by combining structured knowledge, practical tools, and collaborative development. By expediting detection development, enhancing understanding of adversary behaviors, providing validation resources, mapping data to techniques, and accelerating learning, it helps security professionals build more effective threat hunting capabilities.

Through its integration with the MITRE ATT&CK framework and innovative use of interactive notebooks, the project bridges the gap between theoretical knowledge and practical implementation, making advanced threat hunting more accessible to a broader audience of security practitioners.

Sources: [README.md:14-20]()/[docs/intro.md:24-30]()

---

# Page: MITRE ATT&CK Integration

# MITRE ATT&CK Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/_toc.yml](docs/_toc.yml)
- [docs/intro.md](docs/intro.md)
- [resources/README.md](resources/README.md)
- [resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf](resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf)
- [resources/papers/20170612_Detecting_LM.pdf](resources/papers/20170612_Detecting_LM.pdf)
- [resources/papers/Network_Profiling_Using_Flow.pdf](resources/papers/Network_Profiling_Using_Flow.pdf)
- [resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf](resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf)
- [resources/papers/advanced-threat-detection-and-response-tech-brief.pdf](resources/papers/advanced-threat-detection-and-response-tech-brief.pdf)
- [resources/papers/revoke-obfuscation-report.pdf](resources/papers/revoke-obfuscation-report.pdf)
- [resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf](resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf)

</details>



## Purpose and Scope

This document explains how the ThreatHunter-Playbook leverages the MITRE ATT&CK framework to categorize and understand adversary behavior. It covers the integration between the ATT&CK framework's tactics and techniques with the playbook's detection logic and guided hunts. This page focuses on the structural relationship between MITRE ATT&CK and the playbook's components rather than the technical implementation details of specific detection methods (which can be found in the guided hunts documentation).

Sources: [README.md:11-11](), [intro.md:22-22]()

## Overview of MITRE ATT&CK Framework

MITRE ATT&CK (Adversarial Tactics, Techniques & Common Knowledge) is a globally-accessible knowledge base of adversary tactics and techniques based on real-world observations. The ATT&CK framework serves as a foundation for the development of specific threat models and methodologies in the cybersecurity community.

### Key Components of ATT&CK Framework

```mermaid
graph TD
    subgraph "MITRE ATT&CK Framework Components"
        Tactics["Tactics (Why)"] --> Techniques["Techniques (How)"]
        Techniques --> Procedures["Procedures (Specific Implementation)"]
        
        Tactics --> |"Categories of<br>adversary objectives"| TacticExamples["Examples:<br>Initial Access<br>Execution<br>Persistence<br>Privilege Escalation<br>Defense Evasion<br>Credential Access<br>Discovery<br>Lateral Movement<br>Collection<br>Exfiltration<br>Command and Control<br>Impact"]
        
        Techniques --> |"Methods used by<br>adversaries to achieve<br>tactical objectives"| TechniqueExamples["Examples:<br>T1003 - OS Credential Dumping<br>T1059 - Command and Scripting Interpreter<br>T1055 - Process Injection"]
    end
```

Sources: [README.md:11-11]()

## Integration Architecture

The ThreatHunter-Playbook is structured around the MITRE ATT&CK framework, using it as the foundational taxonomy for organizing threat hunting scenarios and detection logic. This integration enables security analysts to relate observed behaviors to known adversary tactics and techniques.

### Framework-to-Hunt Mapping

```mermaid
graph LR
    ATT["MITRE ATT&CK Framework"] --> Tactics
    
    subgraph "Tactics"
        IA["Initial Access"]
        Ex["Execution"]
        PE["Privilege Escalation"]
        CA["Credential Access"]
        DE["Defense Evasion"]
        LM["Lateral Movement"]
    end
    
    subgraph "Guided Hunts"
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
```

The diagram above illustrates how specific ATT&CK tactics map to guided hunt scenarios in the playbook. For example, the "Credential Access" tactic maps to the "LSASS Memory Read Access" hunt, while the "Execution" tactic maps to both "PowerShell Execution" and "WMI Execution" hunts.

Sources: [README.md:11-11](), [docs/_toc.yml:33-36]()

### Hunt Organization Structure

```mermaid
graph TD
    subgraph "ThreatHunter-Playbook Repository"
        docs["Documentation System"]
        docs --> toc["_toc.yml (Table of Contents)"]
        docs --> hunts["Guided Hunts"]
        
        hunts --> windows["Windows Hunts"]
        
        windows --> LSASSHunt["170105-LSASSMemoryReadAccess<br>(T1003.001)"]
        windows --> DLLHunt["180719-DLLProcessInjectionCreateRemoteThread<br>(T1055.002)"]
        windows --> RegHunt["190407-RegModEnableRDPConnections<br>(T1112)"]
        windows --> PSHHunt["190410-LocalPwshExecution<br>(T1059.001)"]
        windows --> WMIHunt["190810-RemoteWMIExecution<br>(T1047)"]
        
        ATT["MITRE ATT&CK Mapping"] --> tactics["Tactics"]
        tactics --> techniques["Techniques"]
        techniques --> huntDocs["Hunt Documentation"]
    end
```

Each guided hunt in the playbook corresponds to one or more MITRE ATT&CK techniques, indicated by technique IDs (e.g., T1003.001 for LSASS Memory dumping). This mapping allows security professionals to quickly identify relevant detection methods for specific adversary techniques they're concerned about.

Sources: [docs/_toc.yml:33-56](), [README.md:11-11]()

## Hunt Notebook Structure

Each guided hunt notebook in the ThreatHunter-Playbook follows a consistent structure that includes explicit references to the corresponding MITRE ATT&CK techniques and tactics. This standardization makes it easier to understand the context of each detection method within the broader framework of adversary behavior.

### Typical Hunt Notebook Components

| Component | Description | MITRE ATT&CK Relevance |
|-----------|-------------|------------------------|
| Title | Descriptive name of the hunt scenario | Often includes technique reference |
| ATT&CK Technique | Specific technique ID and name | Direct mapping to ATT&CK |
| Tactics | Associated ATT&CK tactics | Categorizes the hunt by adversary objective |
| Detection Description | Overview of what the detection looks for | Explains the adversary behavior in context |
| Data Required | Events, logs needed for detection | Helps identify data sources for the technique |
| Detection Logic | Queries or code to detect the behavior | Implementation of detection for specific technique |
| Validation | Test methods to verify detection | Simulates the technique execution |

Sources: [README.md:11-11](), [docs/_toc.yml:33-56]()

## Using ATT&CK for Hunt Development

The MITRE ATT&CK framework serves as both a starting point and a reference for developing new hunt scenarios. Security researchers can use the framework to:

1. Identify gaps in detection coverage
2. Prioritize development of new hunts based on the prevalence or impact of specific techniques
3. Ensure comprehensive coverage across the tactics spectrum
4. Communicate findings in a standardized language

### Hunt Development Process

```mermaid
graph TD
    ATT["MITRE ATT&CK<br>Framework"] --> Identify["Identify Relevant<br>Techniques"]
    Identify --> Research["Research Detection<br>Opportunities"]
    Research --> Develop["Develop Detection<br>Logic"]
    Develop --> Test["Test Against<br>Security Datasets"]
    Test --> Document["Document as<br>Guided Hunt"]
    Document --> Publish["Publish to<br>ThreatHunter-Playbook"]
    
    ATT --> |"API Access"| API["Invoke-ATTACKAPI"]
    API --> |"Query techniques,<br>tactics, groups"| Research
    
    Test --> |"Validation"| datasets["Pre-recorded<br>Security Datasets"]
```

Sources: [README.md:14-20](), [resources/README.md:19-19]()

## Integration with Pre-Hunt Activities

Before executing the guided hunts, the ThreatHunter-Playbook emphasizes the importance of pre-hunt activities, particularly data management. The MITRE ATT&CK framework helps inform these activities by identifying what data sources are most relevant for detecting specific techniques.

### Data Source Mapping

```mermaid
graph TD
    subgraph "ATT&CK Data Sources"
        DS["Data Sources"] --> PS["Process Monitoring"]
        DS --> WR["Windows Registry"]
        DS --> WL["Windows Event Logs"]
        DS --> PS["PowerShell Logs"]
        DS --> NM["Network Monitoring"]
    end
    
    subgraph "Pre-Hunt Activities"
        DM["Data Management"] --> DD["Data Documentation"]
        DM --> DS["Data Standardization"]
        DM --> DQ["Data Quality"]
        DM --> DMo["Data Modeling"]
    end
    
    subgraph "Hunt Execution"
        GH["Guided Hunts"] --> LSASS["LSASS Memory<br>Access Detection"]
        GH --> DLL["DLL Process<br>Injection Detection"]
        GH --> REG["Registry<br>Modification Detection"]
        GH --> PSH["PowerShell<br>Execution Detection"]
    end
    
    PS --> PSH
    WR --> REG
    WL --> LSASS
    WL --> DLL
    
    DM --> GH
```

The diagram illustrates how the data sources identified in the MITRE ATT&CK framework connect to the pre-hunt activities and guide the execution of hunts.

Sources: [docs/_toc.yml:21-28]()

## Benefits of MITRE ATT&CK Integration

The integration of MITRE ATT&CK into the ThreatHunter-Playbook provides several key benefits:

1. **Standardized Language**: Provides a common vocabulary for describing adversary behavior
2. **Comprehensive Coverage**: Ensures that hunt scenarios cover a wide range of attack techniques
3. **Efficient Development**: Expedites the development of new detection methods by building on established knowledge
4. **Strategic Context**: Places individual hunting activities within the broader context of adversary campaigns
5. **Community Alignment**: Aligns with industry standard practices, making it easier to share and collaborate
6. **Improved Detection**: Enables the creation of more targeted and effective detection logic

Sources: [README.md:14-20]()

## Tools Supporting ATT&CK Integration

Several tools in the ThreatHunter-Playbook ecosystem support the integration with MITRE ATT&CK:

| Tool | Description | Role in ATT&CK Integration |
|------|-------------|----------------------------|
| Invoke-ATTACKAPI | PowerShell script to interact with MITRE ATT&CK API | Gathers information about techniques, tactics, groups, and software to inform hunt development |
| Atomic Red Team | Repository of small test scripts mapped to ATT&CK | Provides validation capabilities for detection logic |
| Security Datasets | Pre-recorded security event data | Allows testing of detection logic against known technique implementations |
| Jupyter Notebooks | Interactive documents containing detection logic | Serves as the medium for documenting and sharing ATT&CK-mapped hunts |

Sources: [resources/README.md:19-22]()

## Future Directions

The ThreatHunter-Playbook continues to evolve alongside the MITRE ATT&CK framework. As new techniques and tactics are added to the framework, the playbook will expand to include corresponding hunt scenarios and detection logic.

Some potential areas for future development include:

1. Expanded coverage of cloud-specific ATT&CK techniques
2. Integration with ATT&CK for Industrial Control Systems (ICS)
3. Mapping to ATT&CK sub-techniques for more granular detection capabilities
4. Enhanced visualization of the relationships between techniques and hunt scenarios

Sources: [README.md:14-20]()

---

# Page: System Architecture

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

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_config.yml](docs/_config.yml)
- [docs/_toc.yml](docs/_toc.yml)

</details>



## Purpose and Scope

The Documentation System forms a core component of the ThreatHunter-Playbook repository, providing the infrastructure to organize, build, and present all technical content in a coherent, accessible format. This system leverages Jupyter Book to transform Markdown files and Jupyter notebooks into a comprehensive, interactive documentation website and other publication formats.

This page covers the architecture, configuration, build process, and output formats of the Documentation System. For information about Interactive Notebooks themselves, see [Interactive Notebooks](#2.2), and for details on execution environments that run these notebooks, see [Execution Environments](#2.3).

## System Architecture

The Documentation System is built around the Jupyter Book framework, which converts source content into multiple output formats while enabling interactive execution capabilities.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "Documentation System Components"
        config["_config.yml (Configuration)"]
        toc["_toc.yml (Table of Contents)"]
        content["Content Files (.md/.ipynb)"]
        jb["Jupyter Book Build Process"]
    end
    
    subgraph "Output Formats"
        html["HTML Website"]
        pdf["PDF/LaTeX Documents"]
    end
    
    subgraph "Interactive Features"
        binder["BinderHub Integration"]
        colab["Google Colab Integration"]
        thebe["Thebe Live Code"]
    end
    
    config --> jb
    toc --> jb
    content --> jb
    
    jb --> html
    jb --> pdf
    
    html --> binder
    html --> colab
    html --> thebe
```

Sources: [docs/_config.yml:1-66](), [docs/_toc.yml:1-67]()

## Configuration System

The Documentation System relies on two primary configuration files that control its behavior and structure.

### Core Configuration File

The `_config.yml` file defines the global settings for the documentation system, including:

- Book metadata (title, author, copyright)
- Execution settings for notebooks
- Output format configurations (HTML, LaTeX)
- Repository integration
- Interactive environments (BinderHub, Colab, Thebe)
- Parser extensions and rendering options

```mermaid
graph TB
    subgraph "_config.yml Sections"
        bookSettings["Book Settings\n(title, author, logo)"]
        execSettings["Execution Settings\n(notebook execution)"]
        latexSettings["LaTeX Settings\n(PDF output)"]
        htmlSettings["HTML Settings\n(navigation, buttons)"]
        launchSettings["Launch Buttons\n(interactive environments)"]
        parseSettings["Parse and Render Settings\n(extensions, syntax)"]
    end
    
    bookSettings --> jupyterBook["Jupyter Book\nBuild System"]
    execSettings --> jupyterBook
    latexSettings --> jupyterBook
    htmlSettings --> jupyterBook
    launchSettings --> jupyterBook
    parseSettings --> jupyterBook
    
    jupyterBook --> documentationOutput["Documentation Output"]
```

Sources: [docs/_config.yml:1-66]()

Key configuration elements include:

| Section | Purpose | Key Settings |
|---------|---------|--------------|
| Book Settings | Define metadata | title, author, copyright, logo |
| Execution Settings | Control notebook execution | execute_notebooks, exclude_patterns |
| HTML Settings | Configure website behavior | use_repository_button, use_issues_button |
| Launch Button Settings | Set up interactive environments | binderhub_url, colab_url, thebe |
| Parse Settings | Enable syntax extensions | myst_enable_extensions |

Sources: [docs/_config.yml:1-66]()

### Table of Contents Structure

The `_toc.yml` file defines the hierarchical organization of all documentation content, organizing it into logical sections.

```mermaid
graph TB
    subgraph "Table of Contents Structure"
        root["root: intro"]
        
        subgraph "Parts (Major Sections)"
            kl["Knowledge Library"]
            ph["Pre-Hunt Activities"]
            gh["Guided Hunts"]
            tu["Tutorials"]
        end
        
        root --> kl
        root --> ph
        root --> gh
        root --> tu
        
        kl --> klChapters["Windows Security\nComponents Chapters"]
        ph --> phChapters["Data Management\nChapters"]
        gh --> ghChapters["Windows-specific\nHunt Notebooks"]
        tu --> tuChapters["Jupyter\nTutorials"]
    end
```

Sources: [docs/_toc.yml:1-67]()

The table of contents uses a hierarchical structure:
- Format: `jb-book` (Jupyter Book format)
- Root document: `intro`
- Parts (major sections): Knowledge Library, Pre-Hunt Activities, Guided Hunts, Tutorials
- Each part contains chapters and sections referencing specific content files

## Build Process

The Documentation System transforms source content into multiple output formats through the Jupyter Book build process.

```mermaid
flowchart LR
    subgraph "Input"
        md["Markdown Files (.md)"]
        nb["Jupyter Notebooks (.ipynb)"]
        img["Images"]
        config["Configuration Files"]
    end
    
    subgraph "Build Process"
        sphinx["Sphinx Engine"]
        myst["MyST Parser"]
        nbconvert["nbconvert"]
        jbextensions["Jupyter Book Extensions"]
    end
    
    subgraph "Output"
        html["HTML Website"]
        pdf["PDF Documents"]
        latex["LaTeX Source"]
    end
    
    md --> myst
    nb --> nbconvert
    nbconvert --> myst
    myst --> sphinx
    img --> sphinx
    config --> sphinx
    jbextensions --> sphinx
    
    sphinx --> html
    sphinx --> latex
    latex --> pdf
```

Sources: [docs/_config.yml:10-21](), [docs/_config.yml:47-66]()

## Output Formats

The Documentation System produces multiple output formats to serve different user needs:

### HTML Website

The primary output is an HTML website with the following features:
- Navigation sidebar based on the table of contents
- Repository, edit, and issues buttons
- Interactive code execution capabilities
- Mobile-responsive design
- Custom favicon and branding

```mermaid
graph TB
    subgraph "HTML Features"
        nav["Navigation Sidebar"]
        buttons["Repository/Edit/Issues Buttons"]
        interactive["Interactive Features"]
        responsive["Mobile Responsiveness"]
        branding["Custom Branding"]
    end
    
    subgraph "Interactive Elements"
        binder["Binder Launch Button"]
        colab["Google Colab Launch Button"]
        thebe["Thebe Live Code"]
    end
    
    interactive --> binder
    interactive --> colab
    interactive --> thebe
```

Sources: [docs/_config.yml:23-31](), [docs/_config.yml:34-44]()

### PDF/LaTeX Output

The system can also generate PDF documents via LaTeX:
- Complete documentation in printable format
- Custom LaTeX template
- Configurable output filename (`book.tex`)

Sources: [docs/_config.yml:16-20]()

## Interactive Environments Integration

A key feature of the Documentation System is its integration with interactive computing environments.

```mermaid
graph TB
    subgraph "HTML Output"
        nb["Notebook Content"]
        btn["Launch Buttons"]
    end
    
    subgraph "Interactive Environments"
        binder["BinderHub\n(mybinder.org)"]
        colab["Google Colab"]
        thebe["Thebe Live Code"]
    end
    
    btn --> binder
    btn --> colab
    btn --> thebe
    
    binder --> execute["Execute Detection Logic"]
    colab --> execute
    thebe --> execute
```

Sources: [docs/_config.yml:34-44]()

### Interactive Environment Configuration

| Environment | Purpose | Configuration Setting |
|-------------|---------|------------------------|
| BinderHub | Run notebooks in cloud environment | `binderhub_url: https://mybinder.org` |
| Google Colab | Run notebooks in Google's environment | `colab_url: https://colab.research.google.com` |
| Thebe | Run code directly in documentation | `thebe: true` |
| Interface | Set notebook interface type | `notebook_interface: classic` |

Sources: [docs/_config.yml:34-44]()

## Content Organization

The Documentation System organizes content according to a structured hierarchy that maps to the MITRE ATT&CK framework and guides users through threat hunting concepts.

```mermaid
graph TB
    subgraph "Content Structure"
        kl["Knowledge Library"]
        ph["Pre-Hunt Activities"]
        gh["Guided Hunts"]
        tu["Tutorials"]
    end
    
    subgraph "MITRE ATT&CK Mapping"
        tactics["ATT&CK Tactics"]
        techniques["ATT&CK Techniques"]
    end
    
    kl --> windows["Windows Security Components"]
    ph --> data["Data Management Practices"]
    gh --> hunt["Hunt Notebooks"]
    tu --> jupyter["Jupyter Usage Tutorials"]
    
    tactics --> hunt
    techniques --> hunt
```

Sources: [docs/_toc.yml:1-67]()

### Content Sections

The main content sections serve different purposes:

1. **Knowledge Library**: Technical details on Windows security components
   - Active Directory
   - ADFS DKM Keys
   - Data Protection API
   - LSA Policy Objects
   - Security Account Manager
   - Task Scheduler Service

2. **Pre-Hunt Activities**: Data management practices
   - Data Documentation
   - Data Standardization
   - Data Modeling
   - Data Quality

3. **Guided Hunts**: Specific threat hunting procedures
   - Organized by Windows security concepts
   - Mapped to MITRE ATT&CK techniques
   - Implemented as interactive notebooks

4. **Tutorials**: Educational materials
   - Introduction to Jupyter
   - Python basics
   - Data analysis libraries

Sources: [docs/_toc.yml:3-67]()

## Integration with Other Systems

The Documentation System integrates with other components of the ThreatHunter-Playbook repository.

```mermaid
graph TB
    subgraph "ThreatHunter-Playbook Components"
        ds["Documentation System"]
        dl["Detection Logic"]
        rf["MITRE ATT&CK Framework"]
        in["Interactive Notebooks"]
        rs["Resources"]
    end
    
    ds --> jb["Jupyter Book"]
    jb --> web["Web Interface"]
    jb --> pdf["PDF Documents"]
    
    dl --> in
    in --> ds
    rf --> ds
    rs --> ds
    
    web --> be["Binder Environment"]
    be --> sd["Security Datasets"]
```

Sources: [docs/_config.yml:1-66](), [docs/_toc.yml:1-67]()

## Summary

The Documentation System serves as the central hub for organizing, presenting, and interacting with threat hunting knowledge in the ThreatHunter-Playbook repository. It leverages Jupyter Book to transform technical content into an accessible, interactive documentation website while maintaining connections to execution environments that enable practical application of threat hunting concepts.

Sources: [docs/_config.yml:1-66](), [docs/_toc.yml:1-67]()

---

# Page: Interactive Notebooks

# Interactive Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [binder/requirements.txt](binder/requirements.txt)
- [binder/runtime.txt](binder/runtime.txt)
- [docs/intro.md](docs/intro.md)
- [resources/README.md](resources/README.md)
- [resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf](resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf)
- [resources/papers/20170612_Detecting_LM.pdf](resources/papers/20170612_Detecting_LM.pdf)
- [resources/papers/Network_Profiling_Using_Flow.pdf](resources/papers/Network_Profiling_Using_Flow.pdf)
- [resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf](resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf)
- [resources/papers/advanced-threat-detection-and-response-tech-brief.pdf](resources/papers/advanced-threat-detection-and-response-tech-brief.pdf)
- [resources/papers/revoke-obfuscation-report.pdf](resources/papers/revoke-obfuscation-report.pdf)
- [resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf](resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf)

</details>



Interactive notebooks form a core component of the ThreatHunter-Playbook, providing an executable environment for detection logic and threat hunting techniques. This page explains the interactive notebook system that allows users to execute and validate detection logic against pre-recorded security datasets. For information about the execution environments where these notebooks run, see [Execution Environments](#2.3).

## Purpose and Overview

The ThreatHunter-Playbook uses interactive notebooks to share detection techniques, adversary tradecraft, and resources in a format that combines explanatory text, queries, and executable code. These notebooks enable security practitioners to:

1. Validate detection analytics against pre-recorded datasets
2. Understand patterns of post-exploitation behavior
3. Execute detection logic locally or in cloud environments
4. Learn threat hunting techniques through hands-on experimentation

```mermaid
flowchart TD
    subgraph NB["Interactive Notebooks"]
        DL["Detection Logic"]
        QR["Queries"]
        CD["Code"]
        EO["Expected Output"]
        TX["Explanatory Text"]
    end
    
    SD["Security Datasets"]
    
    subgraph EX["Execution Environments"]
        LC["Local Execution"]
        BH["BinderHub Cloud"]
        GC["Google Colab"]
    end
    
    NB --> EX
    EX --> SD
    SD --> RES["Detection Results"]
    
    style NB fill:#f9f9f9,stroke:#333,stroke-width:1px
    style EX fill:#f9f9f9,stroke:#333,stroke-width:1px
    style SD fill:#f9f9f9,stroke:#333,stroke-width:1px
    style RES fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:11-13](), [docs/intro.md:22-23]()

## Notebook Structure and MITRE ATT&CK Integration

The interactive notebooks in ThreatHunter-Playbook follow the structure of the MITRE ATT&CK framework, categorizing post-compromise adversary behavior into tactical groups. This organization allows security analysts to understand and implement detection strategies aligned with known adversary techniques.

```mermaid
flowchart TD
    subgraph ATT["MITRE ATT&CK Framework"]
        TC["Tactics"]
        TQ["Techniques"]
        SD["Sub-techniques"]
    end
    
    subgraph NB["Interactive Notebooks"]
        DT["Detection Title"]
        AD["Adversary Overview"]
        QL["Query Logic"]
        EC["Executable Code"]
        DS["Data Transformation"]
        VD["Visualization & Detection"]
    end
    
    ATT --> NB
    NB --> SDS["Security Datasets"]
    SDS --> RES["Detection Results"]
    
    style ATT fill:#f9f9f9,stroke:#333,stroke-width:1px
    style NB fill:#f9f9f9,stroke:#333,stroke-width:1px
    style SDS fill:#f9f9f9,stroke:#333,stroke-width:1px
    style RES fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:11-13](), [docs/intro.md:22-23]()

## Notebook Format and Technology

The notebooks in ThreatHunter-Playbook leverage Jupyter technology, which allows for a combination of executable code, rich text, visualizations, and equations. Specifically, the notebooks:

1. Use the Jupyter Notebook format (.ipynb) or Jupytext-compatible formats
2. Contain metadata, markdown cells, and code cells
3. Support Python code execution for data analysis and visualization
4. Can interact with pre-recorded security datasets

```mermaid
graph TD
    subgraph NB["Notebook Components"]
        MD["Markdown Cells<br>- Text explanations<br>- Query descriptions<br>- Detection logic"]
        CD["Code Cells<br>- Python code<br>- Data processing<br>- Visualization logic"]
        MT["Metadata<br>- Kernel info<br>- Format details"]
    end
    
    subgraph EX["Execution Process"]
        RD["Read Dataset"]
        PR["Process Data"]
        AN["Apply Analytics"]
        VZ["Visualize Results"]
    end
    
    NB --> EX
    EX --> RE["Results"]
    
    style NB fill:#f9f9f9,stroke:#333,stroke-width:1px
    style EX fill:#f9f9f9,stroke:#333,stroke-width:1px
    style RE fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:11](), [docs/intro.md:22]()

## Technical Dependencies

The interactive notebooks require specific dependencies to execute properly. These dependencies are defined in the repository's binder directory and include:

| Dependency | Version | Purpose |
|------------|---------|---------|
| Python     | 3.9     | Runtime environment |
| pandas     | 1.4.4   | Data manipulation and analysis |
| jupytext   | 1.14.1  | Text-based representation of notebooks |
| itables    | 1.3.0   | Interactive tables for data display |
| requests   | 2.28.1  | HTTP requests for data retrieval |

Sources: [binder/runtime.txt:1](), [binder/requirements.txt:1-4]()

## Execution Workflow

A typical workflow for using the interactive notebooks involves:

```mermaid
sequenceDiagram
    participant User
    participant Notebook as "Interactive Notebook"
    participant Environment as "Execution Environment"
    participant Dataset as "Security Dataset"
    
    User->>Notebook: Open notebook
    User->>Environment: Select environment (Local/BinderHub/Colab)
    Environment->>Notebook: Initialize kernel
    User->>Notebook: Execute cells
    Notebook->>Dataset: Query data
    Dataset->>Notebook: Return relevant events
    Notebook->>Notebook: Process data
    Notebook->>User: Display detection results
    
```

Sources: [README.md:11-13](), [docs/intro.md:22-23]()

## Integration with Security Datasets

Interactive notebooks in ThreatHunter-Playbook are designed to work with pre-recorded security datasets from [SecurityDatasets.com](https://securitydatasets.com). This integration allows users to validate detection techniques against known malicious activities without needing to generate their own test data.

```mermaid
flowchart TD
    subgraph NB["Interactive Notebook"]
        QR["Detection Queries"]
        CD["Data Processing Code"]
        VZ["Visualization Logic"]
    end
    
    subgraph DS["Security Datasets"]
        ED["Event Data<br>(Windows, Linux, Network)"]
        AD["Adversary Techniques"]
        META["Metadata & Context"]
    end
    
    NB-- "Import & Query" -->DS
    DS-- "Event Records" -->NB
    NB-- "Process & Analyze" -->RES["Detection Results"]
    
    style NB fill:#f9f9f9,stroke:#333,stroke-width:1px
    style DS fill:#f9f9f9,stroke:#333,stroke-width:1px
    style RES fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [README.md:11](), [docs/intro.md:22]()

## Cloud Execution with BinderHub

The ThreatHunter-Playbook provides a BinderHub integration that allows users to execute notebooks without installing any software locally. This feature makes the Playbook accessible to a wider audience and simplifies the setup process.

```mermaid
flowchart LR
    subgraph BH["BinderHub Environment"]
        GR["Git Repository<br>(ThreatHunter-Playbook)"]
        DR["Docker Container"]
        JK["Jupyter Kernel"]
        NB["Interactive Notebooks"]
    end
    
    User-- "Click Binder Badge" -->BH
    GR-- "Clone & Configure" -->DR
    DR-- "Initialize" -->JK
    JK-- "Execute" -->NB
    NB-- "Display Results" -->User
    
    style BH fill:#f9f9f9,stroke:#333,stroke-width:1px
```

To launch notebooks in the BinderHub environment, users can click the Binder badge found on the project's README or visit the project's documentation website.

Sources: [README.md:3](), [README.md:11-13]()

## Example Use Cases

Interactive notebooks in the ThreatHunter-Playbook support several key use cases:

1. **Learning Threat Hunting Techniques**: Users can study real-world detection methods with explanatory text and executable examples.

2. **Validating Detection Logic**: Security analysts can test their detection approaches against known malicious activities.

3. **Developing New Analytics**: The interactive environment facilitates the development and refinement of new detection techniques.

4. **Training and Skill Development**: Organizations can use the notebooks for hands-on security training.

## Conclusion

Interactive notebooks serve as the primary medium for sharing threat hunting knowledge within the ThreatHunter-Playbook project. By combining explanatory text, queries, and executable code, they enable security practitioners to understand and validate detection techniques in a hands-on manner. The integration with pre-recorded security datasets and cloud execution environments makes these notebooks accessible and practical for a wide range of users.

For more information on how to run these notebooks in different environments, see [Execution Environments](#2.3).

Sources: [README.md:11-13](), [docs/intro.md:22-23]()

---

# Page: Execution Environments

# Execution Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [binder/requirements.txt](binder/requirements.txt)
- [binder/runtime.txt](binder/runtime.txt)
- [docs/_config.yml](docs/_config.yml)
- [resources/README.md](resources/README.md)
- [resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf](resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf)
- [resources/papers/20170612_Detecting_LM.pdf](resources/papers/20170612_Detecting_LM.pdf)
- [resources/papers/Network_Profiling_Using_Flow.pdf](resources/papers/Network_Profiling_Using_Flow.pdf)
- [resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf](resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf)
- [resources/papers/advanced-threat-detection-and-response-tech-brief.pdf](resources/papers/advanced-threat-detection-and-response-tech-brief.pdf)
- [resources/papers/revoke-obfuscation-report.pdf](resources/papers/revoke-obfuscation-report.pdf)
- [resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf](resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf)

</details>



This page provides a technical overview of the various execution environments available in the ThreatHunter-Playbook system that enable users to run detection logic. We'll cover local and cloud-based execution options (BinderHub, Google Colab) and explain how to set up and use each environment for running threat hunting playbooks.

For information about the interactive notebooks that run in these environments, see [Interactive Notebooks](#2.2).

## Execution Environment Architecture

The ThreatHunter-Playbook's execution environments enable threat hunting through interactive notebooks that connect to security datasets. The system is designed to provide maximum flexibility in how and where detection logic can be executed.

### Architecture Overview

```mermaid
graph TD
    subgraph "NotebookContent"
        DT["Detection Logic (ATT&CK Techniques)"]
        QR["Threat Hunting Queries"]
        CD["Python Analysis Code"]
        MD["Markdown Documentation"]
    end
    
    subgraph "ExecutionEnvironments"
        LO["Local Jupyter Environment"]
        BH["BinderHub (mybinder.org)"]
        GC["Google Colab"]
        TB["Thebe (in-browser)"]
    end
    
    subgraph "Dependencies"
        PY["Python 3.9"]
        PD["pandas==1.4.4"]
        JT["jupytext==1.14.1"]
        IT["itables==1.3.0"]
        RQ["requests==2.28.1"]
    end
    
    NotebookContent --> ExecutionEnvironments
    Dependencies --> ExecutionEnvironments
    ExecutionEnvironments --> SD["SecurityDatasets.com Data"]
    SD --> Results["Threat Detection Results"]
```

Sources: [`README.md:11-13`](), [`docs/_config.yml:40-44`](), [`binder/requirements.txt:1-4`](), [`binder/runtime.txt:1`]()

## Supported Execution Environments

The ThreatHunter-Playbook supports three primary execution environments, each with its own advantages and use cases.

### Local Environment

Running notebooks locally gives you full control over the environment and allows for persistent storage of results and customizations.

#### Setup Process

```mermaid
flowchart LR
    A["git clone<br>OTRF/ThreatHunter-Playbook"] --> B["pip install -r<br>binder/requirements.txt"]
    B --> C["jupyter notebook"]
    C --> D["Open .ipynb file"]
    D --> E["Execute cells"]
```

Sources: [`README.md:11-13`](), [`binder/requirements.txt:1-4`]()

### BinderHub Environment

BinderHub provides a zero-setup environment for running notebooks in the cloud. The ThreatHunter-Playbook is configured to work with MyBinder.org.

#### How BinderHub Works

```mermaid
flowchart TD
    A["OTRF/ThreatHunter-Playbook<br>GitHub Repository"] --> B["mybinder.org Service"]
    B --> C["Docker Container<br>with Dependencies"]
    C --> D["Jupyter Environment"]
    D --> E["Interactive Notebook"]
    E --> F["Detection Logic Execution"]
```

The ThreatHunter-Playbook includes a Binder badge in the README.md that users can click to launch the repository in a BinderHub environment. When launched, BinderHub reads the configuration files in the `binder/` directory to set up the environment.

Sources: [`README.md:3`](), [`docs/_config.yml:40-44`](), [`binder/requirements.txt:1-4`](), [`binder/runtime.txt:1`]()

### Google Colab Environment

Google Colab provides free access to computing resources, including GPUs, making it suitable for more intensive analyses.

#### Using Google Colab

```mermaid
flowchart TD
    A["ThreatHunterPlaybook.com<br>Documentation"] --> B["Click 'Open in Colab' Button"]
    B --> C["Google Colab Environment"]
    C --> D["Connect to Runtime"]
    D --> E["Execute Detection Logic"]
```

The ThreatHunter-Playbook documentation includes links to open notebooks in Google Colab, configured in the `_config.yml` file.

Sources: [`docs/_config.yml:40-44`]()

### Thebe Integration

Thebe allows for interactive execution of code cells directly in the documentation website.

```mermaid
flowchart LR
    A["Documentation Website"] --> B["Thebe Integration"]
    B --> C["Interactive Code Cells"]
    C --> D["Execute Code in Browser"]
```

Thebe is enabled in the ThreatHunter-Playbook through the `_config.yml` file, allowing users to run code directly in the documentation without leaving the page.

Sources: [`docs/_config.yml:44`]()

## Technical Configuration

### Dependencies

All execution environments require the following dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| Python     | 3.9     | Runtime environment |
| pandas     | 1.4.4   | Data manipulation and analysis |
| jupytext   | 1.14.1  | Converting between notebook formats |
| itables    | 1.3.0   | Interactive tables in notebooks |
| requests   | 2.28.1  | HTTP requests for data retrieval |

Sources: [`binder/requirements.txt:1-4`](), [`binder/runtime.txt:1`]()

### Configuration Files

The execution environments are configured through several key files:

1. **`_config.yml`**: Contains launch button configuration for BinderHub, Google Colab, and Thebe
2. **`binder/requirements.txt`**: Lists Python package dependencies
3. **`binder/runtime.txt`**: Specifies the Python version

#### Launch Button Configuration

```yaml
launch_buttons:
  notebook_interface: classic
  binderhub_url: https://mybinder.org
  colab_url: https://colab.research.google.com
  thebe: true
```

This configuration enables buttons in the documentation for launching notebooks in BinderHub, Google Colab, and for running code interactively using Thebe.

Sources: [`docs/_config.yml:40-44`]()

## Execution Environment Selection Guide

| Environment | Advantages | Limitations | Best For |
|-------------|------------|-------------|----------|
| Local | Full control, persistent storage, no internet required once set up | Requires local setup, limited by local hardware | Advanced users, custom analyses, working with sensitive data |
| BinderHub | Zero setup, consistent environment, accessible from any device | Limited resources, session timeouts, ephemeral environment | Quick exploration, demonstration, teaching |
| Google Colab | Free GPU/TPU access, integration with Google Drive | Requires Google account, session timeouts | Compute-intensive tasks, longer analyses with saved states |
| Thebe | Runs directly in documentation, no context switching | Limited to simpler examples, requires internet connection | Learning concepts, quick demonstrations |

## Execution Workflow

The general workflow for executing notebooks, regardless of environment, follows this pattern:

```mermaid
flowchart LR
    A["Select Execution<br>Environment"] --> B["Load Notebook"]
    B --> C["Connect to<br>Security Datasets"]
    C --> D["Execute Detection<br>Logic"]
    D --> E["Analyze Results"]
```

This modular approach allows for the same detection logic to be executed across different environments without modification.

Sources: [`README.md:11-13`]()

## Summary

The ThreatHunter-Playbook's flexible execution environments enable security professionals to run detection logic in their preferred environment, whether local or cloud-based. This design removes barriers to entry and allows users to focus on threat hunting rather than environment setup.

By supporting multiple execution environments, the ThreatHunter-Playbook makes advanced threat hunting techniques accessible to a wide range of users, from those who prefer complete control with local installations to those who need the convenience of cloud-based solutions.

Sources: [`README.md:11-13`](), [`docs/_config.yml:40-44`]()

---

# Page: Content Organization

# Content Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_toc.yml](docs/_toc.yml)
- [docs/intro.md](docs/intro.md)

</details>



## Purpose and Scope

This document outlines how threat hunting content is organized and structured within the ThreatHunter-Playbook repository. It explains the main content categories, their hierarchical structure, and how they support the threat hunting workflow. For information about the overall technical architecture, see [System Architecture](#2).

## Content Structure Overview

The ThreatHunter-Playbook organizes content into four main sections, each serving a specific purpose in the threat hunting process:

```mermaid
graph TD
    THP["ThreatHunter-Playbook Content"]
    KL["Knowledge Library"]
    PH["Pre-Hunt Activities"]
    GH["Guided Hunts"]
    TU["Tutorials"]
    
    THP --> KL
    THP --> PH
    THP --> GH
    THP --> TU
    
    KL --> WS["Windows Security Concepts"]
    PH --> DM["Data Management Practices"]
    GH --> HN["Hunt Notebooks by Technique"]
    TU --> JT["Jupyter & Tools Tutorials"]
```

Title: High-level Content Organization

Sources: [docs/_toc.yml:4-66]()

This structure is reflected in the Table of Contents file, which defines the hierarchical organization of the documentation:

| Section | File Path | Purpose |
|---------|-----------|---------|
| Knowledge Library | library/windows/* | Foundational security concepts |
| Pre-Hunt Activities | pre-hunt/* | Data management practices |
| Guided Hunts | hunts/windows/* | Technique-specific hunt notebooks |
| Tutorials | tutorials/jupyter/* | Educational resources for tools |

Sources: [docs/_toc.yml:1-67]()

## Knowledge Library

The Knowledge Library serves as the foundational reference material for threat hunters, containing detailed documentation about Windows security components and concepts relevant to hunting activities.

```mermaid
graph TD
    KL["Knowledge Library"]
    WI["library/windows/intro"]
    AD["active_directory_replication"]
    ADFS["adfs_dkm_keys"]
    DPAPI["data_protection_api"]
    LS["logon_session"]
    LSA["lsa_policy_objects"]
    MM["mimikatz_openprocess_modules"]
    PAR["process_access_rights"]
    SAM["security_account_manager_database"]
    SAMP["security_account_manager_protocol"]
    SAML["security_assertion_markup_language"]
    SCM["service_control_manager"]
    SK["syskey"]
    TSS["task_scheduler_service"]
    
    KL --> WI
    WI --> AD
    WI --> ADFS
    WI --> DPAPI
    WI --> LS
    WI --> LSA
    WI --> MM
    WI --> PAR
    WI --> SAM
    WI --> SAMP
    WI --> SAML
    WI --> SCM
    WI --> SK
    WI --> TSS
```

Title: Knowledge Library File Structure

Sources: [docs/_toc.yml:4-20]()

Each document provides in-depth information about specific Windows security components, their normal operation, and how they might be abused by attackers. This knowledge forms the theoretical foundation needed for effective threat hunting. For more detailed information about the Knowledge Library, see [Knowledge Library](#3.1).

## Pre-Hunt Activities

The Pre-Hunt Activities section focuses on data management practices essential for effective threat hunting. These activities ensure that the data being analyzed is properly documented, standardized, and of sufficient quality.

```mermaid
graph TD
    PH["Pre-Hunt Activities"]
    DM["data_management"]
    DD["data_documentation"]
    DS["data_standardization"]
    DMO["data_modeling"]
    DQ["data_quality"]
    
    PH --> DM
    DM --> DD
    DM --> DS
    DM --> DMO
    DM --> DQ
```

Title: Pre-Hunt Activities Structure

Sources: [docs/_toc.yml:21-28]()

This section emphasizes the importance of proper data preparation before beginning the actual hunting process, ensuring hunters have access to well-structured, high-quality data. For more information on Pre-Hunt Activities, see [Pre-Hunt Activities](#3.2).

## Guided Hunts

The Guided Hunts section forms the core of the ThreatHunter-Playbook, providing detailed hunt notebooks organized according to the MITRE ATT&CK framework. Each hunt includes detection logic, queries, and explanations.

```mermaid
flowchart TD
    subgraph "Guided Hunts"
        WI["hunts/windows/intro"]
        
        subgraph "Hunt Notebooks"
            HN1["170105-LSASSMemoryReadAccess"]
            HN2["180719-DLLProcessInjectionCreateRemoteThread"]
            HN3["180815-ADObjectAccessReplication"]
            HN4["190407-RegModEnableRDPConnections"]
            HN5["190410-LocalPwshExecution"]
            HN6["190813-LocalServiceInstallation"]
            HN7["More hunt notebooks..."]
        end
        
        WI --> HN1
        WI --> HN2
        WI --> HN3
        WI --> HN4
        WI --> HN5
        WI --> HN6
        WI --> HN7
    end
    
    subgraph "MITRE ATT&CK Tactics"
        CA["Credential Access"]
        DE["Defense Evasion"]
        EX["Execution"]
        PE["Privilege Escalation"]
        LM["Lateral Movement"]
    end
    
    HN1 --> CA
    HN2 --> DE
    HN3 --> CA
    HN4 --> DE
    HN5 --> EX
    HN6 --> PE
```

Title: Guided Hunts Organization and MITRE ATT&CK Mapping

Sources: [docs/_toc.yml:29-58]()

Hunt notebooks follow a naming convention of YYMMDD-TechniqueName (e.g., `190410-LocalPwshExecution`), providing chronological ordering and clear identification of the threat being hunted. For more detailed information about Guided Hunts, see [Guided Hunts](#3.3).

## Tutorials

The Tutorials section provides educational resources to help users learn the tools and techniques necessary for effective threat hunting, with a focus on Jupyter notebooks.

```mermaid
graph TD
    TU["Tutorials"]
    JI["jupyter/introduction"]
    IJ["installing_jupyter"]
    P1["01_intro_to_python"]
    P2["02_intro_to_numpy_arrays"]
    P3["03_intro_to_pandas"]
    
    TU --> JI
    JI --> IJ
    JI --> P1
    JI --> P2
    JI --> P3
```

Title: Tutorials Structure

Sources: [docs/_toc.yml:59-66]()

These tutorials focus on technical skills needed to work with the interactive notebooks that form the basis of the ThreatHunter-Playbook. For more information about the Tutorials section, see [Tutorials](#3.4).

## Content Flow in the Threat Hunting Process

The content sections are designed to work together in a logical flow that supports the threat hunting process:

```mermaid
flowchart TD
    subgraph "Content Organization"
        KL["Knowledge Library"]
        PH["Pre-Hunt Activities"]
        GH["Guided Hunts"]
        TU["Tutorials"]
    end
    
    subgraph "Threat Hunting Process"
        SC["Security Concepts\n(Windows components)"]
        DM["Data Management\n(Preparation)"]
        TI["Threat Identification\n(Detection logic)"]
        SK["Skill Development\n(Tools & techniques)"]
    end
    
    KL --> SC
    PH --> DM
    GH --> TI
    TU --> SK
    
    SC --> TI
    DM --> TI
    SK -.-> SC
    SK -.-> DM
    SK -.-> TI
```

Title: Content Alignment with Threat Hunting Process

Sources: [docs/_toc.yml:4-66](), [docs/intro.md:15-31]()

This diagram illustrates how each content section aligns with specific stages of the threat hunting process:
- Knowledge Library provides security concepts understanding
- Pre-Hunt Activities ensures data is properly prepared
- Guided Hunts delivers actionable detection logic
- Tutorials support skill development across all areas

## Interactive Notebook Structure

All guided hunts are presented as interactive Jupyter notebooks, allowing users to execute detection logic against pre-recorded security datasets.

```mermaid
graph TD
    NB["Hunt Notebook Structure"]
    
    MD["Markdown\n(Explanatory text)"]
    PY["Python code\n(Detection logic)"]
    QR["Queries\n(Data retrieval)"]
    VZ["Visualization\n(Result display)"]
    
    NB --> MD
    NB --> PY
    NB --> QR
    NB --> VZ
    
    EE["Execution Environments"]
    DS["SecurityDatasets.com\n(Pre-recorded data)"]
    
    NB --> EE
    EE --> DS
```

Title: Notebook Content Structure

Sources: [docs/intro.md:22]()

Each notebook typically contains:
1. Background information and adversary technique description
2. Data source requirements
3. Detection logic and queries
4. Visualization of results
5. Interpretation guidance

## Physical File Organization

The repository's file organization mirrors the logical content structure:

```mermaid
graph TD
    docs["docs/"]
    lib["library/windows/"]
    pre["pre-hunt/"]
    hunt["hunts/windows/"]
    tut["tutorials/jupyter/"]
    
    docs --> lib
    docs --> pre
    docs --> hunt
    docs --> tut
    
    hunt --> tech_dir["YYMMDD-TechniqueName/"]
    tech_dir --> nb["notebook.md"]
```

Title: File System Organization

Sources: [docs/_toc.yml:4-66]()

The guided hunts are organized in directories named using the date-technique convention, with each containing a `notebook.md` file that holds the actual hunt content.

## Summary

The ThreatHunter-Playbook content is organized into a comprehensive structure that supports the full threat hunting workflow:

| Section | Purpose | Next Step |
|---------|---------|-----------|
| Knowledge Library | Build foundational understanding of security concepts | Prepare data using Pre-Hunt Activities |
| Pre-Hunt Activities | Ensure data is properly managed for hunting | Execute hunts using Guided Hunts |
| Guided Hunts | Provide detection logic for specific adversary techniques | Develop new hunts based on findings |
| Tutorials | Learn tools and techniques for using the playbook | Apply skills across all hunting activities |

This organization enables security practitioners to:
1. Learn necessary security concepts
2. Prepare their data properly
3. Execute proven hunt techniques
4. Develop the skills needed to create their own hunts

Sources: [docs/_toc.yml:1-67](), [docs/intro.md:15-31]()

---

# Page: Knowledge Library

# Knowledge Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_toc.yml](docs/_toc.yml)
- [docs/library/azure/intro.md](docs/library/azure/intro.md)
- [docs/library/linux/intro.md](docs/library/linux/intro.md)
- [docs/library/macOS/intro.md](docs/library/macOS/intro.md)
- [docs/library/task_scheduler_service.md](docs/library/task_scheduler_service.md)
- [docs/library/windows/active_directory_replication.md](docs/library/windows/active_directory_replication.md)
- [docs/library/windows/adfs_dkm_keys.md](docs/library/windows/adfs_dkm_keys.md)
- [docs/library/windows/data_protection_api.md](docs/library/windows/data_protection_api.md)
- [docs/library/windows/intro.md](docs/library/windows/intro.md)
- [docs/library/windows/logon_session.md](docs/library/windows/logon_session.md)
- [docs/library/windows/lsa_policy_objects.md](docs/library/windows/lsa_policy_objects.md)
- [docs/library/windows/task_scheduler_service.md](docs/library/windows/task_scheduler_service.md)

</details>



The Knowledge Library serves as a comprehensive repository of technical information about various system components and security concepts that are relevant to threat hunting. It provides detailed documentation on Windows security mechanisms, protocols, services, and potential abuse vectors that security professionals need to understand when performing threat hunting activities.

The Knowledge Library bridges the gap between theoretical cybersecurity knowledge and practical threat hunting techniques. For information about how to implement this knowledge in actual hunting scenarios, see [Guided Hunts](#3.3). For preparatory activities needed before hunting, see [Pre-Hunt Activities](#3.2).

## Purpose and Scope

The Knowledge Library is designed to:

1. Provide foundational technical knowledge about system components that are frequently targeted by threat actors
2. Document the internal workings of security-critical Windows subsystems
3. Explain protocols, APIs, and services that may be abused during attacks
4. Serve as a reference for security professionals conducting threat hunting operations

This technical documentation focuses primarily on Windows security components, with planned expansion to cover Linux, macOS, and Azure environments.

Sources: [docs/_toc.yml:4-20](), [docs/library/windows/intro.md](), [docs/library/linux/intro.md](), [docs/library/azure/intro.md](), [docs/library/macOS/intro.md]()

## Knowledge Library Structure

The Knowledge Library is organized by platform and security component, with the Windows section being the most comprehensive. The following diagram illustrates the current organization:

```mermaid
graph TD
    KL["Knowledge Library"]
    
    KL --> WIN["Windows Security Components"]
    KL --> LIN["Linux"]
    KL --> MAC["macOS"]
    KL --> AZ["Azure"]
    
    WIN --> ADR["Active Directory Replication"]
    WIN --> ADFS["ADFS DKM Keys"]
    WIN --> DPAPI["Data Protection API"]
    WIN --> LS["Logon Session"]
    WIN --> LSA["LSA Policy Objects"]
    WIN --> MM["Mimikatz OpenProcess Modules"]
    WIN --> PAR["Process Access Rights"]
    WIN --> SAMD["Security Account Manager Database"]
    WIN --> SAMP["Security Account Manager Protocol"]
    WIN --> SAML["Security Assertion Markup Language"]
    WIN --> SCM["Service Control Manager"]
    WIN --> SK["Syskey"]
    WIN --> TSS["Task Scheduler Service"]
```

Sources: [docs/_toc.yml:4-20]()

## Key Windows Security Components

The Knowledge Library provides detailed documentation on several critical Windows security components. These components are often targeted by attackers and understanding their design, functionality, and potential vulnerabilities is essential for effective threat hunting.

### Component Documentation Format

Each component in the Knowledge Library is documented using a consistent structure that includes:

| Section | Purpose |
|---------|---------|
| Overview | Brief description of the component and its role in the system |
| Technical Details | In-depth explanation of how the component works |
| Security Implications | How the component can be abused by threat actors |
| Event Logs | Relevant event logs for monitoring the component |
| Detection Opportunities | Potential indicators of compromise |
| References | External resources for further reading |

Sources: [docs/library/windows/task_scheduler_service.md](), [docs/library/windows/adfs_dkm_keys.md](), [docs/library/windows/lsa_policy_objects.md]()

## Windows Security Components and Threat Hunting

The Knowledge Library documents several critical Windows security components that are frequently targeted in attacks. Understanding these components is crucial for developing effective threat hunting techniques.

### Task Scheduler Service

The Task Scheduler service allows for the execution of automated tasks on a computer, either at a specified time or when triggered by specific events. This service is frequently abused by attackers to establish persistence and execute malicious code.

Key aspects documented include:
- RPC interfaces and protocols used by the service
- Task triggers and actions
- Methods for interacting with the service remotely
- Relevant event logs for monitoring task creation and execution

Sources: [docs/library/task_scheduler_service.md:1-40](), [docs/library/task_scheduler_service.md:86-104]()

### Active Directory Federation Services (ADFS) DKM Keys

ADFS enables federated identity and access management across security boundaries. The Distributed Key Manager (DKM) is a critical component that manages encryption keys for securing sensitive ADFS information.

The documentation covers:
- ADFS service startup process
- DKM Master Key storage and protection
- Recovery key mechanisms
- Auditing of DKM container access

Understanding this component is essential for detecting attacks that target federated authentication systems, such as the compromise of SAML token signing certificates.

Sources: [docs/library/windows/adfs_dkm_keys.md:1-35](), [docs/library/windows/adfs_dkm_keys.md:36-96]()

### LSA Policy Objects

The Local Security Authority (LSA) stores local security policy information in a set of objects that can be queried or modified. These objects contain critical security information and are often targeted by attackers.

The documentation covers:
- Types of LSA policy objects (Policy, TrustedDomain, Account, Private Data)
- Functions and security implications of each object type
- Storage and protection of sensitive information like server account passwords

Sources: [docs/library/windows/lsa_policy_objects.md:1-13](), [docs/library/windows/lsa_policy_objects.md:14-47]()

### Data Protection API (DPAPI)

DPAPI provides operating system-level data protection services through encryption. It is used to protect various sensitive data including saved credentials, WiFi passwords, and browser cookies.

The documentation details:
- How DPAPI protects and manages encryption keys
- The master key generation and protection process
- Key backup and recovery mechanisms
- Common secrets protected by DPAPI

Sources: [docs/library/windows/data_protection_api.md:1-26](), [docs/library/windows/data_protection_api.md:28-85]()

## Relationship to Threat Hunting Process

The Knowledge Library forms a critical foundation for the overall threat hunting process. The following diagram illustrates how the Knowledge Library integrates with other components of the ThreatHunter-Playbook:

```mermaid
flowchart TD
    subgraph "ThreatHunter-Playbook"
        KL["Knowledge Library"]
        PH["Pre-Hunt Activities"]
        GH["Guided Hunts"]
        TU["Tutorials"]
        
        subgraph "Windows Security Components"
            TSS["Task Scheduler Service"]
            ADFS["ADFS DKM Keys"]
            LSA["LSA Policy Objects"]
            DPAPI["Data Protection API"]
            AR["Active Directory Replication"]
        end
        
        KL --> "Windows Security Components"
        "Windows Security Components" --> GH
        PH --> GH
        TU --> GH
    end
    
    subgraph "Hunting Techniques"
        LSASS["LSASS Memory Read Access"]
        PSH["PowerShell Execution"]
        TSH["Scheduled Task Abuse"]
        DPI["DLL Process Injection"]
        SCM["Service Installation"]
    end
    
    TSS --> TSH
    ADFS --> LSASS
    LSA --> LSASS
    DPAPI --> LSASS
    AR --> LSASS
    "Windows Security Components" --> "Hunting Techniques"
```

Sources: [docs/_toc.yml:4-57]()

## Technical Detail Example: Task Scheduler Service

The Task Scheduler service documentation exemplifies the depth of technical information provided in the Knowledge Library. The following diagram illustrates the Task Scheduler service architecture and its components:

```mermaid
graph TD
    subgraph "Task Scheduler Service"
        TS["Task Scheduler Service (Schedule)"]
        
        subgraph "RPC Servers"
            ITSS["ITaskSchedulerService RPC Server<br>UUID: 86d35949-83c9-4044-b424-db363231fd0c<br>FilePath: C:\Windows\System32\schedsvc.dll"]
            ATSVC["ATSvc RPC Server<br>UUID: 1ff70682-0a51-30e8-076d-740be8cee98b<br>FilePath: C:\Windows\System32\taskcomp.dll"]
        end
        
        subgraph "RPC Clients"
            TC["taskcomp.dll"]
            TSCH["taskschd.dll"]
            WMIC["wmicmiplugin.dll"]
            MST["mstask.dll"]
            SCLI["schedcli.dll"]
        end
        
        subgraph "Actions"
            CA["ComHandler Action"]
            EA["Exec Action"]
            EM["E-mail Action"]
            SM["Show Message Action"]
        end
        
        subgraph "Triggers"
            ET["Event Trigger"]
            TT["Time Trigger"]
            DT["Daily Trigger"]
            WT["Weekly Trigger"]
            MT["Monthly Trigger"]
            IT["Idle Trigger"]
            RT["Registration Trigger"]
            BT["Boot Trigger"]
            LT["Logon Trigger"]
            ST["Session State Change Trigger"]
        end
        
        subgraph "Event Logs"
            SEL["Security Event Logs<br>EventID 4702: Task Updated<br>EventID 4688: Process Created"]
            TSEL["TaskScheduler/Operational Logs<br>EventID 140: Task Updated<br>EventID 100: Task Started"]
            SYL["Sysmon Logs<br>EventID 1: Process Created"]
        end
    end
    
    TS --> "RPC Servers"
    "RPC Servers" --> "RPC Clients"
    TS --> "Actions"
    TS --> "Triggers"
    TS --> "Event Logs"
```

Sources: [docs/library/task_scheduler_service.md:1-40](), [docs/library/task_scheduler_service.md:86-104](), [docs/library/task_scheduler_service.md:140-189](), [docs/library/task_scheduler_service.md:191-285]()

## Real-World Security Implications

The Knowledge Library documents not only the technical details of each component but also explains their security implications and how they might be abused by threat actors. For example:

### ADFS DKM Keys Abuse Scenario

```mermaid
sequenceDiagram
    participant A as "Attacker"
    participant AD as "Active Directory"
    participant ADFS as "ADFS Service"
    participant FS as "Federated Services"
    
    A->>AD: Access AD and locate DKM container
    A->>AD: Extract thumbnailPhoto attribute from contact object
    Note over A,AD: DKM Master Key is stored in thumbnailPhoto
    A->>ADFS: Access ADFS configuration
    A->>ADFS: Extract encrypted certificate with DKM Key
    A->>ADFS: Decrypt ADFS token signing certificate
    A->>FS: Create fraudulent SAML tokens
    A->>FS: Impersonate users in federated environment
```

Sources: [docs/library/windows/adfs_dkm_keys.md:9-34]()

## Conclusion

The Knowledge Library in the ThreatHunter-Playbook provides essential technical information about Windows security components and other systems relevant to threat hunting. By documenting the internal workings of these components, their potential abuse vectors, and relevant event logs, the Knowledge Library serves as a foundation for developing effective threat hunting techniques.

Security professionals can use this information to better understand the systems they are protecting, recognize signs of compromise, and develop more effective detection strategies. The Knowledge Library directly supports the guided hunts by providing the necessary background knowledge about the systems being monitored and the attack techniques being detected.

---

# Page: Pre-Hunt Activities

# Pre-Hunt Activities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_toc.yml](docs/_toc.yml)
- [docs/pre-hunt/data_documentation.md](docs/pre-hunt/data_documentation.md)
- [docs/pre-hunt/data_modeling.md](docs/pre-hunt/data_modeling.md)
- [docs/pre-hunt/data_quality.md](docs/pre-hunt/data_quality.md)
- [docs/pre-hunt/data_standardization.md](docs/pre-hunt/data_standardization.md)

</details>



## Purpose and Scope

Pre-Hunt Activities encompass the essential data management practices required before conducting effective threat hunting operations. These activities focus on ensuring that security data is properly documented, standardized, modeled, and of sufficient quality to support threat detection. This page describes the foundational data preparation work that forms the basis for successful [Guided Hunts](#3.3) in the ThreatHunter-Playbook.

## Data Management Overview

Data Management is a critical prerequisite for threat hunting that is often overlooked. Without proper data preparation, even the most sophisticated hunting techniques may fail to detect adversary behaviors due to incomplete, inconsistent, or poorly understood data.

```mermaid
flowchart TD
    subgraph "Pre-Hunt_Activities"
        DD["Data Documentation"]
        DS["Data Standardization"]
        DM["Data Modeling"]
        DQ["Data Quality"]
    end
    
    subgraph "Hunt_Process"
        PH["Preparation"]
        GH["Guided Hunts"]
        AA["Analytics Assessment"]
    end
    
    DS -->|"Enables consistent queries"| GH
    DD -->|"Provides field knowledge"| GH
    DM -->|"Maps relationships"| GH
    DQ -->|"Ensures reliable results"| GH
    
    PH -->|"Uses"| DD
    PH -->|"Uses"| DS
    PH -->|"Uses"| DM
    PH -->|"Uses"| DQ
    
    PH --> GH --> AA
```

**Pre-Hunt Activities Process**

Sources: [docs/_toc.yml:21-28](docs/_toc.yml:21-28)

## Data Documentation

Data Documentation involves creating comprehensive inventories of all security data sources being collected in your environment, including detailed information about each event field.

### What is a Data Dictionary?

A data dictionary is a structured compilation of names, definitions, and attributes about data elements being captured in security logs and other information systems. It serves as a knowledge base for understanding available fields in each event type.

```mermaid
flowchart TD
    subgraph "DataDictionary"
        ES["Event Source"]
        EID["Event ID"]
        ED["Event Description"]
        Fields["Field Definitions"]
        FS["Field Structure"]
        DT["Data Types"]
    end
    
    subgraph "Applications"
        Query["Query Development"]
        Analytics["Analytics Creation"]
        Documentation["Knowledge Base"]
    end
    
    ES --> Fields
    EID --> Fields
    ED --> Fields
    Fields --> FS
    FS --> DT
    
    Fields -->|"Enables"| Query
    DT -->|"Informs"| Analytics
    ES -->|"Populates"| Documentation
```

**Data Dictionary Components and Applications**

A well-documented event log helps analysts and threat hunters understand the full context of the data available to them, identifying fields beyond just the commonly used ones like process name or command line.

### Documentation Process

1. Collect raw event samples from your data pipeline
2. Identify all fields and their meanings
3. Translate useful fields to a structured format (e.g., YAML)
4. Convert to other formats as needed (Markdown, etc.)
5. Create centralized documentation accessible to all hunting teams

Sources: [docs/pre-hunt/data_documentation.md:1-81](docs/pre-hunt/data_documentation.md:1-81)

## Data Standardization

Data Standardization relies on implementing a Common Information Model (CIM) to normalize data across diverse sources, enabling consistent querying and correlation regardless of the original field naming conventions.

### Common Information Model (CIM)

A CIM describes entities in a domain as objects with properties (attributes) and relationships. In security contexts, this allows for a unified way to reference similar concepts across different log sources.

```mermaid
flowchart LR
    subgraph "RawEvents"
        Sysmon["Sysmon Events"]
        Windows["Windows Security"]
        EDR["EDR Solution"]
        Firewall["Firewall Logs"]
    end
    
    subgraph "CIM_Objects"
        Process["process object"]
        User["user object"]
        Network["network object"]
        File["file object"]
    end
    
    subgraph "StandardizedFields"
        ProcessFields["process_name\nprocess_id\nprocess_command_line\nprocess_path"]
        UserFields["user_name\nuser_id\ndomain\nlogon_id"]
        NetworkFields["src_ip\ndst_ip\ndst_port\nprotocol"]
    end
    
    Sysmon -->|"Maps to"| Process
    Sysmon -->|"Maps to"| Network
    Windows -->|"Maps to"| User
    Windows -->|"Maps to"| Process
    EDR -->|"Maps to"| Process
    EDR -->|"Maps to"| File
    Firewall -->|"Maps to"| Network
    
    Process --> ProcessFields
    User --> UserFields
    Network --> NetworkFields
```

**Common Information Model Standardization Process**

### Standardization Process

1. Define data objects representing entities in the cyber domain (Process, User, Network connection)
2. Define standard properties for each data object
3. Map raw event fields to their standardized equivalents
4. Apply the CIM to normalize logs during ingestion or at query time

This standardization enables hunters to write queries once that work across multiple data sources, avoiding the complexity of accounting for different field names in each source.

Sources: [docs/pre-hunt/data_standardization.md:1-92](docs/pre-hunt/data_standardization.md:1-92)

## Data Modeling

Data Modeling involves identifying and documenting the relationships between different security events to map chains of activity that may indicate adversarial behavior.

### Event Relationships

Understanding how events relate to each other is critical for building comprehensive detection logic. For example, Sysmon events can be correlated using the ProcessGUID field to track a process's complete lifecycle.

```mermaid
flowchart TD
    subgraph "Sysmon_Events"
        Event1["Event ID 1: Process Creation"]
        Event3["Event ID 3: Network Connection"]
        Event7["Event ID 7: Image Loaded"]
        Event10["Event ID 10: Process Access"]
        Event11["Event ID 11: File Creation"]
    end
    
    subgraph "Correlation_Keys"
        ProcessGUID["ProcessGUID"]
        ProcessID["ProcessId"]
        Image["Image Path"]
    end
    
    Event1 -->|"generates"| ProcessGUID
    ProcessGUID -->|"links to"| Event3
    ProcessGUID -->|"links to"| Event7
    ProcessGUID -->|"links to"| Event10
    ProcessGUID -->|"links to"| Event11
    
    Event1 -->|"records"| Image
    Image -->|"referenced in"| Event7
    
    Event1 -->|"creates"| ProcessID
    ProcessID -->|"used in"| Event10
```

**Security Event Relationship Model**

### Mapping to Adversary Behaviors

Once relationships between events are understood, they can be mapped to specific adversarial techniques. This allows hunters to develop more targeted and comprehensive detection logic.

For example, mapping Windows Management Instrumentation (WMI) lateral movement:

```mermaid
flowchart TD
    subgraph "MITRE_ATT&CK"
        T1047["T1047: Windows Management Instrumentation"]
        T1021["T1021: Remote Services"]
    end
    
    subgraph "Event_Chain"
        WMIProcess["WMI Process Creation\n(Sysmon Event ID 1)"]
        RemoteConn["Network Connection\n(Sysmon Event ID 3)"]
        RemoteExec["Remote Process Execution\n(Windows Security 4688)"]
    end
    
    T1047 -->|"manifests as"| WMIProcess
    T1021 -->|"uses"| RemoteConn
    
    WMIProcess -->|"ProcessGUID"| RemoteConn
    RemoteConn -->|"Destination IP"| RemoteExec
    
    subgraph "Detection_Logic"
        ProcessFilter["process_name contains 'wmiprvse.exe'"]
        NetworkFilter["initiates external connection"]
        TimeFilter["within 5 seconds"]
    end
    
    WMIProcess -->|"filtered by"| ProcessFilter
    RemoteConn -->|"filtered by"| NetworkFilter
    ProcessFilter -->|"correlated"| TimeFilter
    NetworkFilter -->|"correlated"| TimeFilter
```

**Adversary Behavior Mapping to Events**

### Modeling Process

1. Document security events and their fields
2. Identify relationships between events (shared identifiers like ProcessGUID)
3. Map chains of events to known adversary techniques
4. Document these relationships for use in analytics development

Sources: [docs/pre-hunt/data_modeling.md:1-74](docs/pre-hunt/data_modeling.md:1-74)

## Data Quality

Data Quality ensures that the data used for hunting is fit for its intended purpose. If data doesn't meet specific requirements defined by the hunt team, it may undermine the entire hunting effort.

### Data Quality Dimensions

According to research and industry standards, there are several key dimensions to data quality that are particularly relevant to threat hunting:

| Dimension | Description | Relevance to Hunting |
|-----------|-------------|----------------------|
| Completeness | All required data is present | Ensures no detection gaps due to missing logs |
| Consistency | Data is reliable across sources | Allows correlation across multiple log sources |
| Timeliness | Data is available when needed | Critical for near real-time detection |
| Accuracy | Data correctly represents reality | Prevents false positives/negatives |
| Relevance | Data is applicable to the task | Focuses collection on useful event types |

### Quality Assessment Process

1. Define data requirements for specific hunting scenarios
2. Assess current data against quality dimensions
3. Identify gaps in collection, processing, or storage
4. Implement improvements to address quality issues
5. Continuously monitor data quality

Poor data quality is often the root cause of unsuccessful hunting engagements. Teams may spend weeks troubleshooting analytics that fail to detect threats, when the underlying issue is that they lack quality data in the first place.

Sources: [docs/pre-hunt/data_quality.md:1-26](docs/pre-hunt/data_quality.md:1-26)

## Integration with Guided Hunts

The culmination of pre-hunt activities is their integration with the [Guided Hunts](#3.3) process. Well-prepared data enables more effective hunting by ensuring that:

1. Hunters understand all available data fields (Data Documentation)
2. Queries can be written consistently across data sources (Data Standardization)
3. Event relationships can be mapped to adversary behavior (Data Modeling)
4. Results are reliable and actionable (Data Quality)

```mermaid
flowchart LR
    subgraph "Pre-Hunt_Activities"
        DD["Data Documentation"]
        DS["Data Standardization"]
        DM["Data Modeling"]
        DQ["Data Quality"]
    end
    
    subgraph "Guided_Hunts"
        KL["Knowledge Library"]
        HT["Hunt Techniques"]
        AN["Analytics"]
        DE["Detection Engineering"]
    end
    
    DD -->|"Informs"| HT
    DS -->|"Enables"| AN
    DM -->|"Structures"| DE
    DQ -->|"Validates"| AN
    
    KL -->|"References"| DD
    KL -->|"Leverages"| DM
    
    HT --> AN --> DE
```

**Integration of Pre-Hunt Activities with Guided Hunts**

By investing time in pre-hunt activities, organizations build a strong foundation for their threat hunting program, increasing the efficiency and effectiveness of their detection capabilities.

Sources: [docs/_toc.yml:21-58](docs/_toc.yml:21-58)

---

# Page: Guided Hunts

# Guided Hunts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_toc.yml](docs/_toc.yml)
- [docs/intro.md](docs/intro.md)

</details>



## Purpose and Scope

Guided Hunts are interactive Jupyter notebooks that provide step-by-step instructions for detecting specific adversary behaviors in security datasets. These notebooks form the practical application layer of the ThreatHunter-Playbook, enabling security professionals to execute real detection logic against pre-recorded security data. Guided Hunts leverage the technical concepts documented in the [Knowledge Library](#3.1) and build upon data preparation practices outlined in [Pre-Hunt Activities](#3.2).

Each hunt notebook focuses on a specific adversary technique, providing executable queries, data analysis code, and visualization tools to help threat hunters develop and validate detection approaches.

Sources: [`docs/intro.md:22-23`](), [`docs/_toc.yml:29-31`]()

## Notebook Organization and Structure

The Guided Hunts are organized hierarchically within the documentation system, primarily focused on Windows environments as shown in the `_toc.yml` file. Each hunt follows a standardized naming convention of `YYMMDD-DescriptiveTitle`, where `YYMMDD` represents the creation date and `DescriptiveTitle` summarizes the focus area.

```mermaid
graph TD
    GH["Guided Hunts (hunts/)"] --> WH["Windows Hunts (windows/)"]
    WH --> INTRO["intro.md"]
    WH --> NOTEBOOKS["Individual Hunt Notebooks"]
    
    NOTEBOOKS --> N1["170105-LSASSMemoryReadAccess/notebook.md"]
    NOTEBOOKS --> N2["180719-DLLProcessInjectionCreateRemoteThread/notebook.md"]
    NOTEBOOKS --> N3["190410-LocalPwshExecution/notebook.md"]
    NOTEBOOKS --> N4["190510-RegModWDigestDowngrade/notebook.md"]
    NOTEBOOKS --> N5["190810-RemoteWMIExecution/notebook.md"]
    NOTEBOOKS --> N6["Other hunt notebooks..."]
```

Sources: [`docs/_toc.yml:29-58`]()

## Notebook Components

Each hunt notebook follows a consistent structure with specific components designed to guide the threat hunter through the detection process.

```mermaid
graph TD
    HN["Hunt Notebook"] --> MD["Metadata Block (YAML frontmatter)"]
    HN --> TC["Technique Information"]
    HN --> ATT["ATT&CK Mapping"]
    HN --> DS["Data Source Requirements"]
    HN --> DL["Detection Logic (Queries)"]
    HN --> CE["Code Execution Section"]
    HN --> RA["Results Analysis"]
    
    MD --> JT["jupytext configuration"]
    MD --> KS["kernel specification"]
    
    TC --> TI["Title and Description"]
    TC --> DES["Adversary Context"]
    
    ATT --> TA["Tactic"]
    ATT --> TE["Technique ID"]
    ATT --> TN["Technique Name"]
    
    DS --> LS["Log Sources"]
    DS --> DT["Data Types"]
    DS --> SD["Security Dataset References"]
    
    DL --> HYP["Hypothesis"]
    DL --> QRY["Query/Analytics"]
    
    CE --> PY["Python code blocks"]
    CE --> PD["pandas DataFrame manipulation"]
    CE --> VIZ["Data visualization"]
    
    RA --> FP["False Positive Analysis"]
    RA --> TUN["Tuning Recommendations"]
```

Sources: Hunt notebook files listed in [`docs/_toc.yml:33-58`]()

## Available Hunt Scenarios

The ThreatHunter-Playbook offers a wide range of hunt scenarios, each mapped to specific MITRE ATT&CK techniques. The table below provides an overview of key hunt notebooks available:

| Notebook File | ATT&CK Technique | Detection Focus |
|---------------|------------------|-----------------|
| `170105-LSASSMemoryReadAccess` | T1003.001 | LSASS process memory access for credential dumping |
| `180719-DLLProcessInjectionCreateRemoteThread` | T1055.002 | Process injection via CreateRemoteThread Windows API |
| `180815-ADObjectAccessReplication` | T1003.006 | Active Directory replication requests |
| `190407-RegModEnableRDPConnections` | T1021.001 | Registry modifications to enable RDP connections |
| `190410-LocalPwshExecution` | T1059.001 | Local PowerShell execution patterns |
| `190510-RegModWDigestDowngrade` | T1112 | WDigest registry modifications for credential exposure |
| `190810-RemoteWMIExecution` | T1047 | Remote execution via WMI |
| `190813-LocalServiceInstallation` | T1543.003 | Suspicious service installation |
| `190815-RemoteServiceInstallation` | T1543.003 | Remote service creation |
| `200902-RemoteWMIActiveScriptEventConsumers` | T1546.003 | WMI Event Subscription persistence |

Sources: [`docs/_toc.yml:33-58`]()

## MITRE ATT&CK Integration

A key feature of Guided Hunts is their explicit mapping to the MITRE ATT&CK framework. Each hunt notebook is associated with specific tactics and techniques, enabling a structured approach to threat detection.

```mermaid
graph LR
    subgraph "ATT&CK Tactics"
        IA["Initial Access"]
        EX["Execution"]
        PE["Privilege Escalation"]
        CA["Credential Access"]
        DE["Defense Evasion"]
        LM["Lateral Movement"]
        PS["Persistence"]
    end
    
    subgraph "Hunt Notebooks"
        N1["170105-LSASSMemoryReadAccess"]
        N2["180719-DLLProcessInjection"]
        N3["190410-LocalPwshExecution"]
        N4["190510-RegModWDigestDowngrade"]
        N5["190810-RemoteWMIExecution"]
        N6["190813-LocalServiceInstallation"]
        N7["200902-RemoteWMIEventConsumers"]
    end
    
    CA ---|"T1003.001"| N1
    DE ---|"T1055.002"| N2
    EX ---|"T1059.001"| N3
    DE ---|"T1112"| N4
    EX ---|"T1047"| N5
    PE ---|"T1543.003"| N6
    PS ---|"T1546.003"| N7
```

Sources: Hunt notebook files listed in [`docs/_toc.yml:33-58`]()

## Execution Environment

Hunt notebooks are designed to be executed in various environments, allowing flexibility for different user preferences and requirements.

```mermaid
graph TD
    HN["Hunt Notebook (.md file)"] --> JP["Jupytext Processing"]
    JP --> JNB["Jupyter Notebook (.ipynb)"]
    
    JNB --> LE["Local Execution"]
    JNB --> RE["Remote Execution"]
    
    LE --> JL["Jupyter Lab/Notebook"]
    LE --> VSC["VS Code with Jupyter Extension"]
    
    RE --> BH["BinderHub Environment"]
    RE --> GC["Google Colab"]
    
    BH --> BEF["Binder Environment File"]
    BEF --> PV["Python Version"]
    BEF --> PD["pandas dependency"]
    BEF --> RQ["requests dependency"]
    BEF --> JT["jupytext dependency"]
    BEF --> IT["itables dependency"]
    
    JL --> SD["SecurityDatasets.com API"]
    VSC --> SD
    BH --> SD
    GC --> SD
    
    SD --> DR["Detection Results (DataFrame)"]
    DR --> VIZ["Visualization (itables)"]
```

Sources: Repository structure and [`docs/intro.md:22`]()

## Detection Logic Implementation

The core value of the hunt notebooks lies in their detection logic, typically implemented as analytical queries designed to identify specific adversary behaviors in security datasets. These queries are executable directly within the notebook environment.

A typical detection logic section includes:

1. **Hypothesis formulation** - A clear statement of what the detection aims to identify
2. **Data retrieval** - Code to access relevant security datasets
3. **Query implementation** - Filtering and analysis logic applied to the data
4. **Results visualization** - Presentation of findings in tabular or graphical format

Example detection logic pattern:

```python
# Retrieve security dataset
df = pd.DataFrame()
for file in securityDatasets:
    if file['title'] == 'mordor-lsass-memory-access':
        df = pd.read_json(file['url'])
        break

# Apply detection logic
if not df.empty:
    results = df[
        (df['event_id'] == 10) &  # Process access events
        (df['target_process_name'].str.lower() == 'lsass.exe') &
        (df['granted_access'].isin(['0x1010', '0x1410', '0x143a', '0x1438']))  # Specific access masks
    ]
    display(results)
```

Sources: Hunt notebook files listed in [`docs/_toc.yml:33-58`]()

## Security Dataset Integration

Guided Hunts rely on pre-recorded security datasets to validate detection logic. This integration allows threat hunters to test their detection approaches against realistic security data without needing access to a security lab environment.

```mermaid
sequenceDiagram
    participant N as "Hunt Notebook"
    participant API as "SecurityDatasets API"
    participant DS as "Dataset Repository"
    
    N->>API: Request dataset list
    API->>DS: Fetch available datasets
    DS->>API: Return dataset metadata
    API->>N: Provide dataset options
    N->>API: Request specific dataset
    API->>DS: Fetch dataset content
    DS->>API: Return dataset
    API->>N: Provide dataset as DataFrame
    N->>N: Apply detection logic
    N->>N: Display and analyze results
```

Sources: Repository structure and [`docs/intro.md:22`]()

## Example Hunt: LSASS Memory Read Access

To illustrate the typical content and flow of a hunt notebook, let's examine the LSASS Memory Read Access hunt, which detects attempts to access LSASS process memory - a common technique used for credential dumping.

1. **Technique Information**:
   - Title: LSASS Memory Read Access
   - ATT&CK Mapping: T1003.001 (Credential Access: OS Credential Dumping: LSASS Memory)

2. **Data Sources**:
   - Windows Security Event Log
   - Sysmon Event Log
   - Key Events: Process Access (Event ID 10)

3. **Detection Logic**:
   - Identify processes accessing LSASS.exe memory
   - Filter for specific access masks associated with credential dumping
   - Analyze the accessing process and user context

4. **Validation**:
   - Execute against pre-recorded dataset containing known LSASS memory access events
   - Verify detection of both malicious access and potential false positives
   - Provide recommendations for tuning

Sources: [`docs/_toc.yml:33`]() referring to file `hunts/windows/170105-LSASSMemoryReadAccess/notebook.md`

## Integration with Knowledge Library and Pre-Hunt Activities

Guided Hunts build upon the technical foundations documented in other sections of the ThreatHunter-Playbook, particularly the Knowledge Library and Pre-Hunt Activities.

```mermaid
graph TD
    KL["Knowledge Library (library/)"] --> GH["Guided Hunts (hunts/)"]
    PH["Pre-Hunt Activities (pre-hunt/)"] --> GH
    
    subgraph "Knowledge Library Concepts"
        AD["Active Directory (active_directory_replication.md)"]
        DPAPI["Data Protection API (data_protection_api.md)"]
        LSA["LSA Policy Objects (lsa_policy_objects.md)"]
        TS["Task Scheduler (task_scheduler_service.md)"]
        SAM["Security Account Manager (security_account_manager_database.md)"]
    end
    
    subgraph "Pre-Hunt Activities"
        DM["Data Management (data_management.md)"]
        DD["Data Documentation (data_documentation.md)"]
        DS["Data Standardization (data_standardization.md)"]
        DMO["Data Modeling (data_modeling.md)"]
        DQ["Data Quality (data_quality.md)"]
    end
    
    subgraph "Guided Hunt Applications"
        LSASS["LSASS Memory Access"]
        DLL["DLL Process Injection"]
        PWSH["PowerShell Execution"]
        WMI["WMI Execution"]
        REG["Registry Modifications"]
        SVC["Service Installation"]
    end
    
    AD --> LSASS
    LSA --> LSASS
    DPAPI --> LSASS
    TS --> SVC
    SAM --> REG
    
    DD --> LSASS
    DS --> DLL
    DMO --> WMI
    DQ --> PWSH
    DM --> REG
```

Sources: [`docs/_toc.yml:4-58`]()

## Benefits of the Guided Hunts Approach

The Guided Hunts section provides several key benefits to security practitioners:

1. **Practical Application**: Converts theoretical knowledge into executable detection logic
2. **Standardized Format**: Consistent structure makes hunts easy to follow and adopt
3. **Validated Detection**: Pre-recorded datasets allow immediate validation of detection effectiveness
4. **MITRE ATT&CK Alignment**: Direct mapping to industry-standard framework for comprehensive coverage
5. **Executable Documentation**: Interactive notebooks serve as both documentation and functional tools
6. **Community Contribution**: Open source format encourages community additions and improvements

Sources: [`docs/intro.md:24-30`]()

## Summary

Guided Hunts represent the practical application layer of the ThreatHunter-Playbook, providing executable detection logic for specific adversary techniques. These interactive notebooks combine theoretical knowledge with practical implementation, allowing security practitioners to develop and validate their threat hunting approaches using pre-recorded security datasets. Through their integration with the MITRE ATT&CK framework and connection to other components of the playbook, Guided Hunts offer a comprehensive approach to threat detection that bridges theory and practice.

Sources: [`docs/_toc.yml:29-58`](), [`docs/intro.md:22-30`]()

---

# Page: Tutorials

# Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_config.yml](docs/_config.yml)
- [docs/_toc.yml](docs/_toc.yml)

</details>



This page documents the tutorial materials within the ThreatHunter-Playbook designed to help users learn how to use Jupyter notebooks and related data analysis tools. These tutorials provide the foundational technical skills needed to effectively work with the interactive threat hunting notebooks in the playbook.

For information about security concepts and Windows components, see the [Knowledge Library](#3.1). For pre-hunt data management practices, refer to [Pre-Hunt Activities](#3.2). To explore specific threat hunting scenarios, see [Guided Hunts](#3.3).

## Purpose and Scope

The tutorials section serves as a technical onboarding resource for security analysts who may be familiar with threat hunting concepts but need guidance on the specific tools used in the ThreatHunter-Playbook. These tutorials focus on:

1. Understanding the Jupyter notebook environment
2. Installing and configuring Jupyter locally
3. Learning Python fundamentals for security data analysis
4. Mastering core data analysis libraries (NumPy and Pandas)

This technical foundation enables analysts to effectively leverage the interactive guided hunts and adapt them to their specific environments.

Sources: [docs/_toc.yml:59-66]()

## Tutorial Structure and Organization

Tutorial Structure
```mermaid
graph TD
    subgraph "TutorialContent"
        intro["Introduction to Jupyter"]
        install["Installing Jupyter"]
        python["Intro to Python"]
        numpy["Intro to NumPy Arrays"]
        pandas["Intro to Pandas"]
    end
    
    intro --> install
    install --> python
    python --> numpy
    numpy --> pandas
```

The tutorials follow a progressive learning path, starting with basic concepts and building toward more advanced data manipulation techniques required for effective threat hunting. The structure is defined in the project's table of contents configuration.

Sources: [docs/_toc.yml:59-66]()

## Available Tutorials

| Tutorial | File Path | Key Concepts | Relevance to Threat Hunting |
|----------|-----------|--------------|------------------------------|
| Introduction to Jupyter | tutorials/jupyter/introduction | Notebook interface, cells, kernels | Foundation for interactive analysis |
| Installing Jupyter | tutorials/jupyter/installing_jupyter | Environment setup, dependencies | Enables local execution of hunt notebooks |
| Intro to Python | tutorials/jupyter/notebooks/01_intro_to_python | Variables, data types, functions | Core programming skills for custom analysis |
| Intro to NumPy Arrays | tutorials/jupyter/notebooks/02_intro_to_numpy_arrays | Arrays, vectorized operations, indexing | Efficient numerical data processing |
| Intro to Pandas | tutorials/jupyter/notebooks/03_intro_to_pandas | DataFrames, filtering, aggregation | Event log analysis and correlation |

Sources: [docs/_toc.yml:59-66]()

## Interactive Execution Environments

Interactive Execution Environments
```mermaid
graph LR
    subgraph "TutorialNotebooks"
        JN["Jupyter Notebooks (.ipynb)"]
    end
    
    subgraph "ExecutionEnvironments"
        classic["Classic Jupyter Interface"]
        binderhub["BinderHub Cloud Execution"]
        colab["Google Colab"]
        thebe["Thebe In-browser Execution"]
    end
    
    JN --> classic
    JN --> binderhub
    JN --> colab
    JN --> thebe
```

The ThreatHunter-Playbook's tutorials can be executed in multiple environments to accommodate different user preferences and technical setups:

- **Classic Jupyter Interface**: Traditional notebook experience for users with local installations
- **BinderHub**: Cloud-based execution without requiring local setup (mybinder.org)
- **Google Colab**: Alternative cloud platform with additional computational resources
- **Thebe**: In-browser code execution directly within the documentation pages

These execution options are configured in the project's configuration file and provide flexibility for different learning preferences.

Sources: [docs/_config.yml:40-44]()

## From Tutorial Skills to Threat Hunting

Data Analysis Workflow
```mermaid
flowchart TD
    subgraph "TutorialSkills"
        JP["Jupyter Notebooks"]
        PY["Python Programming"]
        NP["NumPy Arrays"]
        PD["Pandas DataFrames"]
    end
    
    subgraph "ThreatHuntingWorkflow"
        DR["Data Retrieval"]
        DP["Data Processing"]
        DT["Detection Logic"]
        VZ["Visualization"]
        RP["Reporting"]
    end
    
    JP --> DR
    JP --> RP
    PY --> DR
    PY --> DT
    NP --> DP
    PD --> DP
    PD --> DT
    DP --> DT
    DT --> VZ
    VZ --> RP
```

The tutorial skills map directly to the threat hunting workflow used throughout the guided hunts. Each component of the workflow leverages specific technical capabilities:

- **Data Retrieval**: Python code for accessing security events and logs
- **Data Processing**: NumPy and Pandas for filtering, transforming, and normalizing data
- **Detection Logic**: Python conditional logic and Pandas queries for identifying indicators
- **Visualization**: Jupyter's display capabilities for visualizing patterns and relationships
- **Reporting**: Jupyter's markdown and export features for documenting findings

Sources: [docs/_toc.yml:29-58](), [docs/_toc.yml:59-66]()

## Interactive Learning Features

Interactive Learning Components
```mermaid
graph TD
    subgraph "JupyterBookComponents"
        MD["Markdown Content"]
        CC["Code Cells"]
        EO["Execution Outputs"]
    end
    
    subgraph "InteractiveFeatures"
        TB["Thebe Engine"]
        BH["BinderHub"]
        GC["Google Colab"]
    end
    
    subgraph "UserExperience"
        RD["Reading Documentation"]
        EX["Executing Code"]
        VR["Viewing Results"]
    end
    
    MD --> RD
    CC --> EX
    EX --> TB
    EX --> BH
    EX --> GC
    TB --> EO
    BH --> EO
    GC --> EO
    EO --> VR
```

The ThreatHunter-Playbook leverages Jupyter Book to create an interactive learning environment. This architecture enables users to:

1. Read conceptual documentation in markdown format
2. Execute code examples directly within the documentation
3. View the results without leaving the documentation
4. Modify examples to experiment with different approaches

These capabilities are powered by the integration of Jupyter Book with various execution engines, as configured in the project settings.

Sources: [docs/_config.yml:11-14](), [docs/_config.yml:40-44]()

## Application to Guided Hunts

Tutorial Application to Guided Hunts
```mermaid
graph LR
    subgraph "TutorialSkills"
        PY["Python"]
        NP["NumPy"]
        PD["Pandas"]
    end
    
    subgraph "GuidedHuntExamples"
        LSASS["LSASS Memory Read Access"]
        PowerShell["PowerShell Execution"]
        RegMod["Registry Modifications"]
        WMI["WMI Execution"]
        ServiceInst["Service Installation"]
    end
    
    PY --> LSASS
    PY --> PowerShell
    PY --> RegMod
    PY --> WMI
    PY --> ServiceInst
    
    PD --> LSASS
    PD --> PowerShell
    PD --> RegMod
    PD --> WMI
    PD --> ServiceInst
    
    NP --> LSASS
    NP --> WMI
```

The skills developed through the tutorials are directly applied in specific hunting scenarios found in the Guided Hunts section, such as:

- Detecting LSASS memory read access attempts
- Analyzing PowerShell execution patterns
- Identifying suspicious registry modifications
- Monitoring for WMI-based attacks
- Detecting unauthorized service installations

Each guided hunt notebook utilizes Python, NumPy, and Pandas for data analysis and detection.

Sources: [docs/_toc.yml:29-58]()

## Technical Implementation

Technical Implementation
```mermaid
graph TD
    subgraph "DocumentationSystem"
        config["_config.yml"]
        toc["_toc.yml"]
        mdFiles["Markdown Files"]
        notebookFiles["Notebook Files (.ipynb)"]
    end
    
    subgraph "BuildProcess"
        jupyterBook["Jupyter Book"]
        sphinxExt["Sphinx Extensions"]
        mystParser["MyST Parser"]
    end
    
    subgraph "OutputSystem"
        htmlOutput["HTML Website"]
        interactiveFeatures["Interactive Features"]
        launchButtons["Launch Buttons"]
    end
    
    config --> jupyterBook
    toc --> jupyterBook
    mdFiles --> mystParser
    mystParser --> jupyterBook
    notebookFiles --> jupyterBook
    jupyterBook --> htmlOutput
    sphinxExt --> jupyterBook
    htmlOutput --> interactiveFeatures
    htmlOutput --> launchButtons
```

The tutorial system is implemented using:

1. **Configuration Files**: 
   - `_config.yml` defines execution settings and interactive features
   - `_toc.yml` structures the tutorial content in a logical progression

2. **Content Files**:
   - Markdown files for conceptual explanations
   - Jupyter notebook files (.ipynb) for interactive code examples

3. **Build System**:
   - Jupyter Book compiles the content into an interactive website
   - Sphinx extensions provide additional functionality
   - MyST Parser enables rich markdown features

4. **Output**:
   - HTML website with embedded interactive features
   - Launch buttons for different execution environments

Sources: [docs/_config.yml:1-66](), [docs/_toc.yml:59-66]()

## Summary

The Tutorials section provides the technical foundation needed to effectively use the ThreatHunter-Playbook's interactive features. By progressing through the tutorials, users gain familiarity with Jupyter notebooks and Python data analysis libraries, enabling them to:

1. Understand the structure and function of guided hunt notebooks
2. Execute and modify detection logic
3. Apply data analysis techniques to security datasets
4. Develop custom detection approaches

These skills bridge the gap between security knowledge and practical implementation, ensuring that users can fully leverage the playbook's capabilities for effective threat hunting.

---

# Page: Windows Security Components

# Windows Security Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/library/azure/intro.md](docs/library/azure/intro.md)
- [docs/library/linux/intro.md](docs/library/linux/intro.md)
- [docs/library/macOS/intro.md](docs/library/macOS/intro.md)
- [docs/library/task_scheduler_service.md](docs/library/task_scheduler_service.md)
- [docs/library/windows/active_directory_replication.md](docs/library/windows/active_directory_replication.md)
- [docs/library/windows/adfs_dkm_keys.md](docs/library/windows/adfs_dkm_keys.md)
- [docs/library/windows/data_protection_api.md](docs/library/windows/data_protection_api.md)
- [docs/library/windows/intro.md](docs/library/windows/intro.md)
- [docs/library/windows/logon_session.md](docs/library/windows/logon_session.md)
- [docs/library/windows/lsa_policy_objects.md](docs/library/windows/lsa_policy_objects.md)
- [docs/library/windows/task_scheduler_service.md](docs/library/windows/task_scheduler_service.md)

</details>



This document provides a comprehensive overview of critical Windows security components relevant for threat hunting. Understanding these security mechanisms is essential as they can be leveraged by threat actors during various stages of an attack, from initial access to persistence and lateral movement.

The focus of this document is on Windows-specific security components including Task Scheduler, Active Directory Federation Services, Local Security Authority, and the Data Protection API. For information about Active Directory replication specifically, see [Active Directory Replication](#4.2).

## Overview of Windows Security Components

Windows implements multiple security components that interact with each other to provide system security. These components often serve as both security mechanisms and potential attack vectors when abused.

```mermaid
graph TD
    subgraph "Windows Security Components"
        TS["Task Scheduler Service"]
        ADFS["Active Directory Federation Services"]
        DKM["Distributed Key Manager"]
        LSA["Local Security Authority"]
        PO["Policy Objects"]
        DPAPI["Data Protection API"]
    end
    
    TS --> |"Used for"| PERSIST["Persistence<br>Privilege Escalation<br>Execution"]
    ADFS --> |"Contains"| DKM
    DKM --> |"Manages"| KEYS["Encryption Keys<br>Certificate Protection"]
    LSA --> |"Contains"| PO
    LSA --> |"Manages"| LOGON["Logon Sessions<br>Authentication"]
    DPAPI --> |"Protects"| SECRETS["Credentials<br>Certificates<br>Keys"]
    
    ADFS --> |"Enables"| IDENTITY["Identity Federation<br>Single Sign-On"]
    LSA --> |"Enforces"| POLICY["Security Policies"]
```

Sources: [docs/library/windows/lsa_policy_objects.md](), [docs/library/windows/adfs_dkm_keys.md](), [docs/library/windows/task_scheduler_service.md](), [docs/library/windows/data_protection_api.md]()

## Task Scheduler Service

The Task Scheduler service enables automated task execution on Windows systems. It can be scheduled to run at specific times or in response to specific events, making it a common persistence mechanism for attackers.

### Task Scheduler Architecture

```mermaid
graph TD
    TS["Task Scheduler Service<br>schedsvc.dll"]
    
    subgraph "RPC Interfaces"
        ITS["ITaskSchedulerService<br>UUID: 86d35949-83c9-4044-b424-db363231fd0c"]
        ATS["ATSvc<br>UUID: 1ff70682-0a51-30e8-076d-740be8cee98b"]
    end
    
    subgraph "RPC Clients"
        RC1["taskcomp.dll<br>taskschd.dll<br>wmicmiplugin.dll"]
        RC2["mstask.dll<br>schedcli.dll"]
    end
    
    subgraph "Methods"
        M1["SchRpcRegisterTask<br>SchRpcRetrieveTask<br>SchRpcRun"]
        M2["NetrJobAdd<br>NetrJobDel<br>NetrJobEnum"]
    end
    
    subgraph "Task Components"
        TA["Task Actions"]
        TT["Task Triggers"]
    end
    
    TS --> ITS
    TS --> ATS
    ITS --> RC1
    ATS --> RC2
    ITS --> M1
    ATS --> M2
    TS --> TA
    TS --> TT
    
    TA --> A1["ComHandler Action"]
    TA --> A2["Exec Action"]
    TA --> A3["E-mail Action"]
    TA --> A4["Show Message Action"]
    
    TT --> T1["Event Trigger (0)"]
    TT --> T2["Time Trigger (1)"]
    TT --> T3["Boot Trigger (8)"]
    TT --> T4["Logon Trigger (9)"]
```

Sources: [docs/library/task_scheduler_service.md:5-104]()

### Task Scheduler RPC Interfaces

The Task Scheduler service implements two main RPC interfaces:

1. **ITaskSchedulerService RPC Server**
   - UUID: `86d35949-83c9-4044-b424-db363231fd0c`
   - FilePath: `C:\Windows\System32\schedsvc.dll`
   - Protocol: Uses `ncacn_ip_tcp` RPC protocol with dynamic endpoints
   - Key Methods:
     - `SchRpcRegisterTask` - Registers a task with the server
     - `SchRpcRetrieveTask` - Returns a task definition
     - `SchRpcRun` - Runs a task specified by a path

2. **ATSvc RPC Server**
   - UUID: `1ff70682-0a51-30e8-076d-740be8cee98b`
   - FilePath: `C:\Windows\System32\taskcomp.dll`
   - Protocol: Uses `ncacn_np` with well-known endpoint `\PIPE\atsvc`
   - Key Methods:
     - `NetrJobAdd` - Adds a single AT task to the server's task store
     - `NetrJobDel` - Deletes tasks from the task store
     - `NetrJobEnum` - Returns an enumeration of all AT tasks

Sources: [docs/library/task_scheduler_service.md:7-84]()

### Task Actions and Triggers

Tasks consist of actions (what to do) and triggers (when to do it):

| Task Actions | Description |
|--------------|-------------|
| ComHandler Action | Fires a COM handler |
| Exec Action | Executes a command-line operation |
| E-mail Action | Sends an email when triggered |
| Show Message Action | Shows a message box |

| Task Triggers | Value | Description |
|---------------|-------|-------------|
| TASK_TRIGGER_EVENT | 0 | Starts when a specific event occurs |
| TASK_TRIGGER_TIME | 1 | Starts at a specific time |
| TASK_TRIGGER_DAILY | 2 | Starts daily |
| TASK_TRIGGER_BOOT | 8 | Starts when the computer boots |
| TASK_TRIGGER_LOGON | 9 | Starts when a specific user logs on |

Sources: [docs/library/task_scheduler_service.md:86-103]()

### Remote Interaction and Forensic Evidence

Task Scheduler can be manipulated remotely using PowerShell's `Schedule.Service` COM object:

```powershell
# Connect to remote system
$service = New-Object -ComObject Schedule.Service
$service.Connect("WORKSTATION6")

# Get tasks
$folder = $service.GetFolder('\')
$alltasks = $folder.GetTasks(0)

# Modify task
$taskdefinition = $ward0gtask.Definition
$taskdefinition.Actions | ForEach-Object {$_.Path = "powershell"}

# Execute task
$NewTask = $folder.GetTask("Ward0g")
$NewTask.run.Invoke(@(''))
```

Task Scheduler activities generate several important event logs:

| Log Source | Event ID | Description |
|------------|----------|-------------|
| Security | 4702 | A Scheduled Task was updated |
| TaskScheduler/Operational | 140 | Task registration updated |
| TaskScheduler/Operational | 100 | Task started |
| TaskScheduler/Operational | 201 | Task completed |
| Sysmon | 1 | Process creation |

Sources: [docs/library/task_scheduler_service.md:105-285]()

## Active Directory Federation Services (ADFS) and DKM Keys

Active Directory Federation Service (ADFS) enables federated identity management by securely sharing digital identity across security boundaries. It extends single sign-on functionality to Internet-facing applications.

### ADFS and DKM Architecture

```mermaid
graph TD
    ADFS["ADFS Service"]
    WID["Windows Internal Database"]
    DKM["Distributed Key Manager"]
    CERT["ADFS Certificates"]
    AD["Active Directory"]
    MK["DKM Master Key"]
    CONT["AD Contact Object"]
    
    ADFS --> |"1. Starts"| WID
    WID --> |"2. Reads settings"| ADFS
    ADFS --> |"3. Loads certificates"| CERT
    DKM --> |"4. Derives key"| DER["Derived Key"]
    DER --> |"5. Decrypts"| CERT
    
    DKM --> MK
    MK --> |"Stored in"| AD
    AD --> |"Contains"| CONT
    CONT --> |"thumbnailPhoto attribute"| MK
```

Sources: [docs/library/windows/adfs_dkm_keys.md:1-34]()

### Distributed Key Manager (DKM)

The Distributed Key Manager is a client-side functionality that uses secret keys to encrypt and decrypt information. Only members of specific security groups in Active Directory can access these keys for decryption.

### ADFS DKM Master Key

The ADFS DKM master key is stored in Active Directory:

- Located in an AD container such as: `CN=ADFS,CN=Microsoft,CN=Program Data,DC=domain,DC=local`
- Stored in the `thumbnailPhoto` attribute of an AD contact object
- Can be extracted using PowerShell:

```powershell
$key=(Get-ADObject -filter 'ObjectClass -eq "Contact" -and name -ne "CryptoPolicy"' -SearchBase "CN=ADFS,CN=Microsoft,CN=Program Data,DC=domain,DC=local" -Properties thumbnailPhoto).thumbnailPhoto
[System.BitConverter]::ToString($key)
```

If an attacker obtains this key, they can decrypt the ADFS token signing certificate and potentially forge SAML tokens to impersonate users in a federated environment.

### Auditing DKM Key Access

Security monitoring should be implemented to detect unauthorized access to the DKM master key:

```powershell
Set-AuditRule -AdObjectPath 'AD:\CN=ADFS,CN=Microsoft,CN=Program Data,DC=domain,DC=local' -WellKnownSidType WorldSid -Rights GenericRead -InheritanceFlags None -AuditFlags Success
```

This will generate Event ID 4662 in the security log when the `thumbnailPhoto` attribute (GUID: `8d3bca50-1d7e-11d0-a081-00aa006c33ed`) is accessed.

Sources: [docs/library/windows/adfs_dkm_keys.md:36-96]()

## Local Security Authority (LSA)

The Local Security Authority is a protected subsystem that authenticates and logs users onto the local system. It also maintains information about all aspects of local security on a system.

### LSA Policy Objects

```mermaid
graph TD
    LSA["Local Security Authority"]
    PO["Policy Objects"]
    
    LSA --> PO
    
    PO --> P1["Policy Object<br>(System-wide settings)"]
    PO --> P2["TrustedDomain Object<br>(Domain trust relationships)"]
    PO --> P3["Account Object<br>(User privileges)"]
    PO --> P4["Private Data Object<br>(Protected information)"]
    
    P4 --> PD1["Local Private Data (L$)<br>Local access only"]
    P4 --> PD2["Global Private Data (G$)<br>Replicated across DCs"]
    P4 --> PD3["Machine Private Data (M$)<br>OS access only"]
    
    PD2 --> G1["G$BCKUPKEY_PREFERRED"]
    PD2 --> G2["G$BCKUPKEY_P"]
```

Sources: [docs/library/windows/lsa_policy_objects.md:1-47]()

LSA stores local security policy information in four main object types:

1. **Policy Object**
   - Contains global policy information
   - One per system, created at startup
   - Applications cannot create or destroy it

2. **TrustedDomain Object**
   - Stores information about trust relationships with domains
   - Created on the trusting system

3. **Account Object**
   - Assigns privileges, system access, and quotas to users or groups

4. **Private Data Object**
   - Stores protected, encrypted information
   - Often used for server account passwords
   - Three specialized types:

| Private Data Type | Prefix | Description | Example |
|-------------------|--------|-------------|---------|
| Local | L$ | Can only be read locally | $machine.acc, SAC |
| Global | G$ | Replicated across domain controllers | G$BCKUPKEY_PREFERRED |
| Machine | M$ | OS-only access | - |

Sources: [docs/library/windows/lsa_policy_objects.md:1-47]()

## Logon Sessions

A logon session begins when user authentication succeeds and ends when the user logs off. When a user is authenticated:

1. The authentication package creates a logon session
2. Returns information to the LSA to create a user token
3. The token includes a locally unique identifier (LUID) for the logon session (logon ID)

From a security event perspective, the logon ID first appears in successful authentication events (Event ID 4624) and can be tracked throughout the session to correlate user activities.

Sources: [docs/library/windows/logon_session.md:1-13]()

## Data Protection API (DPAPI)

The Data Protection API provides operating system-level data protection services through two main function calls: `CryptProtectData` and `CryptUnprotectData`.

### DPAPI Architecture

```mermaid
graph TD
    APP["Application"]
    DPAPI["Data Protection API"]
    LSA["Local Security Authority"]
    CRYPTAPI["CryptoAPI (Crypt32.dll)"]
    MK["Master Key"]
    SK["Session Key"]
    DATA["Protected Data BLOB"]
    
    APP --> |"1. CryptProtectData()"| DPAPI
    DPAPI --> |"2. Local RPC call"| LSA
    LSA --> |"3. Private functions"| DPAPI
    DPAPI --> |"4. Encryption/Decryption"| CRYPTAPI
    
    DPAPI --> |"Generates"| MK
    MK --> |"Derives"| SK
    SK --> |"Encrypts"| DATA
    
    MK --> |"Protected by"| PWD["User Password"]
    MK --> |"Backed up with"| DCK["Domain Controller Key"]
    
    MK --> EXP["Expires after 3 months"]
```

Sources: [docs/library/windows/data_protection_api.md:1-25]()

### Master Keys and Password Protection

DPAPI is a password-based data protection service:

1. It generates a 512-bit MasterKey
2. Uses Password-Based Key Derivation (PBKDF2) with the user's password
3. The derived key encrypts the MasterKey using Triple-DES
4. The encrypted MasterKey is stored in the user's profile
5. A symmetric session key is generated from the MasterKey, random data, and optional entropy
6. Data is encrypted with the session key, which is never stored

Security features include:
- MasterKeys expire after three months
- Expired MasterKeys are kept for backward compatibility
- When a user changes their password, all MasterKeys are re-encrypted
- A "Credential History" file tracks old passwords to handle password changes

Sources: [docs/library/windows/data_protection_api.md:26-58]()

### Domain Environment Backup

In a domain environment, DPAPI creates two copies of each master key:

1. One protected by the user's password
2. Another encrypted with a public key from domain controllers

If local decryption fails:
1. DPAPI sends the backup MasterKey to a Domain Controller
2. The DC decrypts it with its private key
3. Returns it via protected RPC
4. This allows data recovery even after password resets

Sources: [docs/library/windows/data_protection_api.md:59-68]()

### DPAPI-Protected Secrets

DPAPI protects various sensitive data:

| User Secrets | System Secrets |
|--------------|----------------|
| Windows Credentials (saved RDP) | Scheduled tasks |
| Windows Vaults | Azure sync accounts |
| IE/Chrome logins & cookies | WiFi passwords |
| Remote Desktop Connection Manager files | |
| Dropbox syncs | |

Sources: [docs/library/windows/data_protection_api.md:69-90]()

## Security Implications for Threat Hunting

Understanding these Windows security components is essential for effective threat hunting:

1. **Task Scheduler Service**
   - Monitor for unusual scheduled tasks (Event IDs 4702, 140)
   - Watch for tasks with encoded PowerShell commands
   - Check for remote task creation using COM objects

2. **ADFS and DKM Keys**
   - Monitor access to the ADFS DKM container (Event ID 4662)
   - Watch for extraction of the DKM key from the `thumbnailPhoto` attribute
   - Check for unauthorized certificate exports from ADFS

3. **LSA and Policy Objects**
   - Monitor for access to LSA private data objects
   - Watch for extraction of LSA secrets using tools like Mimikatz
   - Look for unusual logon sessions and credential access

4. **DPAPI**
   - Monitor for access to DPAPI-protected secrets
   - Watch for master key extraction attempts
   - Check for unauthorized backup key requests to domain controllers

Sources: [docs/library/windows/task_scheduler_service.md](), [docs/library/windows/adfs_dkm_keys.md](), [docs/library/windows/lsa_policy_objects.md](), [docs/library/windows/data_protection_api.md]()

## References

- [Task Scheduler Service Documentation](https://docs.microsoft.com/en-us/openspecs/windows_protocols/ms-tsch/eb12c947-7e20-4a30-a528-85bc433cec44)
- [ADFS Overview](https://docs.microsoft.com/en-us/windows-server/identity/ad-fs/ad-fs-overview)
- [DPAPI Documentation](https://docs.microsoft.com/en-us/previous-versions/ms995355(v=msdn.10))
- [LSA Policy Objects Documentation](https://docs.microsoft.com/en-us/windows/win32/secauthn/lsa-policy-objects)

---

# Page: Task Scheduler Service

# Task Scheduler Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/library/task_scheduler_service.md](docs/library/task_scheduler_service.md)
- [docs/library/windows/task_scheduler_service.md](docs/library/windows/task_scheduler_service.md)

</details>



## Overview

The Task Scheduler service is a Windows component that enables automated execution of programs or scripts at predefined times or when specific events occur. This document provides technical details about the Task Scheduler service architecture, protocols, and security implications relevant to threat hunting. Understanding this service is essential as it's frequently leveraged by adversaries for persistence, privilege escalation, and remote code execution.

Sources: [docs/library/task_scheduler_service.md:1-3]()

## Task Scheduler Architecture

The Task Scheduler operates through two primary RPC interfaces that allow local and remote task management. These interfaces enable programmatic control over scheduled tasks and are key components for both legitimate administration and potential abuse.

```mermaid
graph TD
    subgraph "Task Scheduler Components"
        TS["Task Scheduler Service\n(Schedule)"]
        TF["Task Folders"]
        TD["Task Definitions"]
        TE["Task Execution Engine"]
    end
    
    subgraph "RPC Interfaces"
        ISS["ITaskSchedulerService\n(schedsvc.dll)"]
        ATS["ATSvc\n(taskcomp.dll)"]
    end
    
    subgraph "Client Components"
        TC["taskcomp.dll"]
        TS2["taskschd.dll"]
        WM["wmicmiplugin.dll"]
        MT["mstask.dll"]
        SC["schedcli.dll"]
        PS["PowerShell\nSchedule.Service COM"]
    end
    
    TS --> ISS
    TS --> ATS
    ISS --> TF
    ATS --> TF
    TF --> TD
    TD --> TE
    
    TC --> ISS
    TS2 --> ISS
    WM --> ISS
    MT --> ATS
    SC --> ATS
    PS --> ISS
```

Task Scheduler Architectural Components

Sources: [docs/library/task_scheduler_service.md:5-73]()

### ITaskSchedulerService RPC Server

The ITaskSchedulerService interface is the modern RPC interface for Task Scheduler that uses the **ncacn_ip_tcp** RPC protocol sequence with dynamic endpoints.

**Server Details:**
- **Name**: ITaskSchedulerService
- **UUID**: 86d35949-83c9-4044-b424-db363231fd0c
- **FilePath**: C:\Windows\System32\schedsvc.dll

**Key RPC Methods:**
- **SchRpcRegisterTask (Opnum 1)**: Registers or updates a task with the server
- **SchRpcRetrieveTask (Opnum 2)**: Returns a task definition
- **SchRpcRun (Opnum 12)**: Executes a task specified by path

**RPC Clients:**
- taskcomp.dll
- taskschd.dll
- wmicmiplugin.dll

Sources: [docs/library/task_scheduler_service.md:7-45]()

### ATSvc RPC Server

The ATSvc interface is a legacy RPC interface that uses the **ncacn_np** protocol sequence with the well-known endpoint **\PIPE\atsvc**.

**Server Details:**
- **Name**: ATSvc
- **UUID**: 1ff70682-0a51-30e8-076d-740be8cee98b
- **FilePath**: C:\Windows\System32\taskcomp.dll

**Key RPC Methods:**
- **NetrJobAdd (Opnum 0)**: Adds a single AT task to the server's task store
- **NetrJobDel (Opnum 1)**: Deletes specified tasks from the task store
- **NetrJobEnum (Opnum 2)**: Returns an enumeration of all AT tasks on the server
- **NetrJobGetInfo (Opnum 3)**: Returns information for a specified ATSvc task

**RPC Clients:**
- mstask.dll
- schedcli.dll

Sources: [docs/library/task_scheduler_service.md:47-84]()

## Task Scheduler Components

### Task Actions

Task Actions define what happens when a task is triggered. The Task Scheduler supports four types of actions:

| Action Type | Description |
|-------------|-------------|
| ComHandler Action | Fires a COM handler |
| Exec Action | Executes a command-line operation |
| E-mail Action | Sends an email when triggered |
| Show Message Action | Displays a message box with specified text |

Sources: [docs/library/task_scheduler_service.md:86-90]()

### Task Triggers

Task Triggers define when a task is executed. The Task Scheduler supports various trigger types:

| Trigger Type | Value | Description |
|--------------|-------|-------------|
| TASK_TRIGGER_EVENT | 0 | Triggers on specific events |
| TASK_TRIGGER_TIME | 1 | Triggers at a specific time |
| TASK_TRIGGER_DAILY | 2 | Triggers daily |
| TASK_TRIGGER_WEEKLY | 3 | Triggers weekly |
| TASK_TRIGGER_MONTHLY | 4 | Triggers monthly |
| TASK_TRIGGER_MONTHLYDOW | 5 | Triggers monthly on specific days of week |
| TASK_TRIGGER_IDLE | 6 | Triggers when system is idle |
| TASK_TRIGGER_REGISTRATION | 7 | Triggers when task is registered |
| TASK_TRIGGER_BOOT | 8 | Triggers at system boot |
| TASK_TRIGGER_LOGON | 9 | Triggers when specific user logs on |
| TASK_TRIGGER_SESSION_STATE_CHANGE | 11 | Triggers on session state changes |

Sources: [docs/library/task_scheduler_service.md:92-103]()

## Task Execution Process Flow

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant TS as "Task Scheduler Service\n(svchost.exe -k netsvcs -p -s Schedule)"
    participant TH as "taskhostw.exe"
    participant EP as "Executable Process"
    
    Client->>TS: Register Task (SchRpcRegisterTask)
    Note over Client,TS: Task definition XML contains actions, triggers, principals
    TS->>TS: Store task definition
    
    Note over TS: When trigger conditions met
    TS->>TH: Launch task host
    TH->>EP: Execute specified action
    
    Note over EP: For PowerShell example
    EP->>EP: Execute PowerShell with parameters
    
    EP-->>TH: Return execution status
    TH-->>TS: Report completion
    
    Note over TS: Logging occurs throughout process
```

Task Execution Process Flow

Sources: [docs/library/task_scheduler_service.md:192-285]()

## Remote Interaction with Task Scheduler

The Task Scheduler can be managed remotely through PowerShell using the Schedule.Service COM object:

```powershell
# Connect to remote Task Scheduler
$service = New-Object -ComObject Schedule.Service
$service.Connect("WORKSTATION6")

# Access task folders
$folder = $service.GetFolder('\Microsoft\Windows\')
# or root folder
$folder = $service.GetFolder('\')

# Enumerate tasks
$specificTask = $folder.GetTask('TaskName')
$allTasks = $folder.GetTasks(0)

# Modify task definition
$taskDefinition = $specificTask.Definition
$taskDefinition.Actions | ForEach-Object {$_.Path = "powershell"}
$taskDefinition.Actions | ForEach-Object {$_.Arguments = "-noP -sta -w 1 -enc BASE64ENCODEDCOMMAND"}

# Update task (mode 4 = Update)
$folder.RegisterTaskDefinition($task.Name, $taskDefinition, 4, $null, $null, $null)

# Execute task
$task = $folder.GetTask("TaskName")
$task.run.Invoke(@(''))

# Stop task
$task.stop(0)
```

Sources: [docs/library/task_scheduler_service.md:105-138]()

## Security Monitoring and Threat Hunting

The Task Scheduler service generates various event logs that are valuable for security monitoring and threat hunting. These logs can help identify malicious use of scheduled tasks for persistence or execution of malicious code.

### Security Event Logs

**Security Log Events:**
- **EventID 4624**: Successful Logon
- **EventID 4702**: A Scheduled Task Was Updated - Contains the full task XML definition including command and arguments
- **EventID 4688**: A New Process Has Been Created

**Microsoft-Windows-TaskScheduler/Operational Log Events:**
- **EventID 140**: Task Registration Updated
- **EventID 100**: Task Started
- **EventID 201**: Action Completed
- **EventID 201**: Task Completed
- **EventID 111**: Task Terminated
- **EventID 332**: Launch request ignored. Instance already running

Sources: [docs/library/task_scheduler_service.md:140-189]()

### Sysmon Events

**Relevant Sysmon Events:**
- **EventID 1**: Process Creation - Captures execution of tasks through taskhostw.exe or directly through specified executables
- **EventID 7**: Image Loaded - Can detect loading of Task Scheduler related DLLs:
  - taskcomp.dll
  - taskschd.dll
  - wmicmiplugin.dll
  - mstask.dll
  - schedcli.dll

Sources: [docs/library/task_scheduler_service.md:191-292]()

## Task Scheduler in Threat Hunting

```mermaid
graph TD
    subgraph "Task Scheduler Components"
        TS["Task Scheduler Service"]
        RPC["RPC Interfaces\n(ITaskSchedulerService/ATSvc)"]
        XML["Task XML Definition"]
    end
    
    subgraph "Attack Techniques"
        PE["Privilege Escalation"]
        PS["Persistence"]
        RCE["Remote Code Execution"]
        DE["Defense Evasion"]
    end
    
    subgraph "Detection Methods"
        SL["Security Logs\n(4624, 4702, 4688)"]
        TSL["Task Scheduler Logs\n(100, 140, 201)"]
        SM["Sysmon\n(EventID 1, 7)"]
    end
    
    TS --> RPC
    RPC --> XML
    
    XML --> PS
    XML --> PE
    RPC --> RCE
    XML --> DE
    
    PS --> SL
    PS --> TSL
    RCE --> SM
    PE --> SL
    DE --> SM
```

Task Scheduler in Threat Hunting Context

Sources: [docs/library/task_scheduler_service.md:86-103](), [docs/library/task_scheduler_service.md:140-189](), [docs/library/task_scheduler_service.md:191-292]()

## Security Implications

The Task Scheduler service presents several security implications for threat hunting:

1. **Persistence Mechanism**: Adversaries frequently use scheduled tasks to maintain persistence on compromised systems by setting up tasks that execute malicious code at system startup or at regular intervals.

2. **Privilege Escalation**: Tasks can be configured to run with elevated privileges, which attackers may exploit to escalate their privileges on a system.

3. **Remote Command Execution**: The Task Scheduler's RPC interfaces can be used for remote task management, potentially enabling remote command execution if an attacker has appropriate credentials.

4. **Defense Evasion**: Malicious tasks may be disguised with legitimate-looking names or hidden in folders with numerous other tasks to avoid detection.

5. **Lateral Movement**: Attackers can use the remote capabilities of Task Scheduler to execute commands on other systems in a network.

Sources: [docs/library/task_scheduler_service.md:7-45](), [docs/library/task_scheduler_service.md:47-84](), [docs/library/task_scheduler_service.md:105-138]()

## References

- [MS-TSCH Protocol Documentation](https://docs.microsoft.com/en-us/openspecs/windows_protocols/ms-tsch/eb12c947-7e20-4a30-a528-85bc433cec44)
- [Task Scheduler API Documentation](https://docs.microsoft.com/en-us/windows/win32/taskschd/displaying-task-names-and-state--scripting-)
- [Task Trigger Types](https://docs.microsoft.com/en-us/windows/win32/taskschd/trigger-type)
- [Task Settings](https://docs.microsoft.com/en-us/windows/win32/taskschd/tasksettings)

Sources: [docs/library/task_scheduler_service.md:294-301]()

---

# Page: Active Directory and ADFS

# Active Directory and ADFS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/library/azure/intro.md](docs/library/azure/intro.md)
- [docs/library/linux/intro.md](docs/library/linux/intro.md)
- [docs/library/macOS/intro.md](docs/library/macOS/intro.md)
- [docs/library/windows/active_directory_replication.md](docs/library/windows/active_directory_replication.md)
- [docs/library/windows/adfs_dkm_keys.md](docs/library/windows/adfs_dkm_keys.md)
- [docs/library/windows/data_protection_api.md](docs/library/windows/data_protection_api.md)
- [docs/library/windows/intro.md](docs/library/windows/intro.md)
- [docs/library/windows/logon_session.md](docs/library/windows/logon_session.md)
- [docs/library/windows/lsa_policy_objects.md](docs/library/windows/lsa_policy_objects.md)
- [docs/library/windows/security_assertion_markup_language.md](docs/library/windows/security_assertion_markup_language.md)

</details>



This document provides technical details about Active Directory Federation Services (ADFS) and its integration with Active Directory (AD), with particular focus on ADFS Distributed Key Manager (DKM) keys and their security implications. For detailed information about Active Directory replication mechanisms, see [Active Directory Replication](#4.3).

## Introduction to ADFS

Active Directory Federation Service (AD FS) enables Federated Identity and Access Management by securely sharing digital identity and entitlements across security and enterprise boundaries. AD FS extends single sign-on functionality that is available within a single security boundary to Internet-facing applications, enabling customers, partners, and suppliers to have a streamlined user experience when accessing web-based applications of an organization.

Key scenarios where ADFS is utilized include:
- Enterprise to cloud federation
- Business-to-business (B2B) federation
- Web single sign-on (SSO) solutions
- Applications requiring complex identity integration

Sources: [docs/library/windows/adfs_dkm_keys.md:3-5]()

## ADFS and Active Directory Architecture

The following diagram illustrates the basic ADFS architecture and its relationship with Active Directory:

```mermaid
flowchart TD
    subgraph "External Networks"
        C["Client"]
        RP["Relying Party<br>Applications"]
    end
    
    subgraph "Organization Network"
        subgraph "ADFS Infrastructure"
            FS["ADFS Server"]
            PS["Proxy Server"]
            WID["Windows Internal<br>Database (WID)"]
        end
        
        subgraph "Active Directory"
            DC["Domain Controller"]
            AD["AD Objects"]
            DKM["DKM Container<br>CN=ADFS,CN=Microsoft,<br>CN=Program Data,DC=domain,DC=local"]
        end
    end
    
    C --> PS
    PS --> FS
    FS --> WID
    FS --> DC
    DC --> AD
    AD --> DKM
    RP --> PS
```

ADFS is designed to work alongside Active Directory, with the following key relationships:
- ADFS servers authenticate to Active Directory and retrieve user information
- ADFS stores critical cryptographic materials in Active Directory via the DKM
- All configuration settings are stored in the Windows Internal Database (WID)
- Clients and relying party applications connect through ADFS proxy servers in larger deployments

Sources: [docs/library/windows/adfs_dkm_keys.md:3-5](), [docs/library/windows/adfs_dkm_keys.md:20-25]()

## Distributed Key Manager (DKM)

Distributed Key Manager (DKM) is a client-side functionality that uses a set of secret keys to encrypt and decrypt information. Only members of a specific security group in Active Directory Domain Services can access these keys to decrypt the data that is encrypted by DKM.

### DKM Architecture and Operation

```mermaid
sequenceDiagram
    participant FS as ADFS Service
    participant AD as Active Directory
    participant WID as Windows Internal Database
    
    FS->>AD: Retrieve DKM Master Key
    Note over FS,AD: DKM key from thumbnailPhoto attribute
    AD-->>FS: Return DKM Master Key
    FS->>FS: Derive encryption key using NIST SP 800-108
    FS->>WID: Read encrypted certificate from database
    WID-->>FS: Return encrypted certificate data
    FS->>FS: Decrypt certificate using derived key
    Note over FS: Certificate now available for SAML operations
```

The DKM Master Key is stored in Active Directory within a specific container. The key components are:
1. An ADFS DKM container in AD (e.g., `CN=ADFS,CN=Microsoft,CN=Program Data,DC=domain,DC=local`)
2. An AD contact object inside the container that holds the DKM key
3. The DKM key is stored in the `thumbnailPhoto` attribute of the AD contact object

This design allows the key to be accessible from any ADFS server in the farm while maintaining security through AD permissions.

Sources: [docs/library/windows/adfs_dkm_keys.md:7-9](), [docs/library/windows/adfs_dkm_keys.md:20-25]()

## ADFS Service Startup Process

When the ADFS service starts, it performs several critical operations to load its configuration and cryptographic materials:

1. ADFS Service initiates startup
2. Reads service settings from the Windows Internal Database (WID) in XML format
3. Loads the ADFS certificate collection by reading certificate encrypted PFX blob (base64 encoded) from the XML object
4. Decodes the Base64 string
5. Retrieves the ADFS DKM Master Key from Active Directory
6. Derives an encryption key using the NIST SP 800-108 standard
7. Uses the derived key to decrypt the certificate
8. Begins normal operation with the decrypted certificate

The ADFS service must have access to both the Windows Internal Database and Active Directory to start successfully. If either component is unavailable, the service will fail to start properly.

Sources: [docs/library/windows/adfs_dkm_keys.md:11-18]()

## ADFS and SAML Integration

Security Assertion Markup Language (SAML) is a critical component of ADFS operations. SAML defines a framework for exchanging security information between online business partners.

```mermaid
sequenceDiagram
    participant U as User
    participant RP as Relying Party
    participant FS as ADFS Server
    participant AD as Active Directory
    
    U->>RP: Access resource
    RP->>RP: Determine auth needed
    RP->>U: Redirect to ADFS
    U->>FS: Authentication request
    FS->>AD: Validate credentials
    AD-->>FS: Authentication result
    FS->>FS: Generate SAML token using<br>token signing certificate
    FS->>U: Return SAML token
    U->>RP: Present SAML token
    RP->>RP: Validate token signature<br>using ADFS public key
    RP->>U: Grant access
```

The ADFS token signing certificate, protected by the DKM mechanism, is a critical security component in this process. If compromised, an attacker could forge SAML tokens and impersonate any user in the federated environment.

Sources: [docs/library/windows/security_assertion_markup_language.md:1-4](), [docs/library/windows/adfs_dkm_keys.md:34]()

## Security Considerations

### DKM Key Security

The DKM Master Key is a critical security component. If obtained, an attacker can:
1. Decrypt the AD FS token signing certificate from the AD FS configuration
2. Use the certificate to sign new SAML tokens
3. Impersonate any user in a federated environment

This makes the DKM Master Key a high-value target for attackers looking to compromise federated environments.

### Audit Rules for DKM Containers

To monitor access to DKM keys, audit rules should be implemented on the DKM container or directly on the AD contact object containing the key. This involves adding an Access Control Entry (ACE) to the System Access Control List (SACL) of the AD object and auditing access requests to it.

Example PowerShell commands to set up auditing:

**Audit Rule on DKM Container:**
```PowerShell
Set-AuditRule -AdObjectPath 'AD:\CN=ADFS,CN=Microsoft,CN=Program Data,DC=domain,DC=local' -WellKnownSidType WorldSid -Rights GenericRead -InheritanceFlags None -AuditFlags Success
```

**Audit Rule on Specific AD Contact Object:**
```PowerShell
Set-AuditRule -AdObjectPath 'AD:\CN=<Contact Object>,CN=<DKM Container>,CN=ADFS,CN=Microsoft,CN=Program Data,DC=domain,DC=local' -WellKnownSidType WorldSid -Rights GenericRead -InheritanceFlags None -AuditFlags Success
```

### Monitoring for Unauthorized Access

When monitoring for unauthorized access to DKM keys, security event 4662 is particularly important. This event captures attempts to access directory service objects.

Key aspects to monitor in event 4662:
- The thumbnailPhoto attribute GUID: `8d3bca50-1d7e-11d0-a081-00aa006c33ed`
- Object Type GUID of the AD contact object
- The "Properties" field which contains the thumbnailPhoto GUID

Example event:
```xml
<Event xmlns="http://schemas.microsoft.com/win/2004/08/events/event"> 
<System> 
  <Provider Name="Microsoft-Windows-Security-Auditing" Guid="{54849625-5478-4994-a5ba-3e3b0328c30d}" /> 
  <EventID>4662</EventID> 
  <!-- Other event details -->
</System> 
<EventData> 
  <Data Name="SubjectUserSid">S-1-5-21-1640822366-3528877384-3060188657-1103</Data> 
  <Data Name="SubjectUserName">adfsuser</Data> 
  <Data Name="SubjectDomainName">DOMAIN</Data> 
  <!-- Other data -->
  <Data Name="Properties">%%7684 {77b5b886-944a-11d1-aebd-0000f80367c1} {8d3bca50-1d7e-11d0-a081-00aa006c33ed} {5cb41ed0-0e4c-11d0-a286-00aa003049e2}</Data> 
  <!-- Other data -->
</EventData> 
</Event>
```

The presence of the thumbnailPhoto GUID `8d3bca50-1d7e-11d0-a081-00aa006c33ed` in the Properties field indicates access to the DKM key.

Sources: [docs/library/windows/adfs_dkm_keys.md:34-96]()

## Attack Vectors and Mitigation

### Potential Attack Vectors

1. **DKM Key Theft**: Attackers with appropriate AD permissions can extract the DKM key from the thumbnailPhoto attribute of the AD contact object.

2. **Certificate Export**: Once the DKM key is obtained, the ADFS token signing certificate can be decrypted and exported.

3. **SAML Token Forgery**: With the token signing certificate, attackers can forge SAML tokens to impersonate any user in the federated environment.

### Mitigation Strategies

| Mitigation | Description | Implementation |
|------------|-------------|----------------|
| Strict Access Controls | Limit access to the ADFS DKM container in AD | Apply least privilege principles to the ADFS DKM container |
| Enhanced Auditing | Monitor access to DKM keys | Implement audit policies as described in the Audit Rules section |
| Regular Certificate Rotation | Reduce impact of compromised certificates | Implement a process for regular rotation of ADFS certificates |
| Multi-Factor Authentication | Add additional layer of security | Configure ADFS to require MFA for high-value applications |
| Anomaly Detection | Identify unusual authentication patterns | Monitor for unexpected authentication sources or volumes |

Sources: [docs/library/windows/adfs_dkm_keys.md:34-96]()

## Related Systems and Technologies

### Data Protection Mechanisms

ADFS security relies on several data protection mechanisms in Windows, including:

1. **Local Security Authority (LSA)**: Stores security policy information and plays a role in authentication processes.

2. **Data Protection API (DPAPI)**: Used for secure storage of certificates and keys.

These components work together to ensure that cryptographic materials remain secure both at rest and during processing.

Sources: [docs/library/windows/lsa_policy_objects.md:1-32](), [docs/library/windows/data_protection_api.md:3-19]()

## Operational Tasks

### Retrieving the DKM Key for Troubleshooting

For legitimate administrative purposes, the DKM key can be retrieved using PowerShell:

```PowerShell
$key=(Get-ADObject -filter 'ObjectClass -eq "Contact" -and name -ne "CryptoPolicy"' -SearchBase "CN=ADFS,CN=Microsoft,CN=Program Data,DC=domain,DC=local" -Properties thumbnailPhoto).thumbnailPhoto

[System.BitConverter]::ToString($key)
```

This command retrieves the DKM key as a byte array and converts it to a string. This should only be used by authorized administrators for legitimate operational purposes.

Sources: [docs/library/windows/adfs_dkm_keys.md:26-32]()

## Conclusion

ADFS integrates with Active Directory to provide federation services, with the security of the entire system dependent on the protection of the DKM Master Key stored in AD. Understanding the architecture, startup process, and security implications is essential for properly securing ADFS deployments.

Proper monitoring and access controls for the ADFS DKM container in Active Directory are critical security measures that should be implemented in any ADFS deployment.

---

# Page: Data Protection Mechanisms

# Data Protection Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/library/azure/intro.md](docs/library/azure/intro.md)
- [docs/library/linux/intro.md](docs/library/linux/intro.md)
- [docs/library/macOS/intro.md](docs/library/macOS/intro.md)
- [docs/library/windows/active_directory_replication.md](docs/library/windows/active_directory_replication.md)
- [docs/library/windows/adfs_dkm_keys.md](docs/library/windows/adfs_dkm_keys.md)
- [docs/library/windows/data_protection_api.md](docs/library/windows/data_protection_api.md)
- [docs/library/windows/intro.md](docs/library/windows/intro.md)
- [docs/library/windows/logon_session.md](docs/library/windows/logon_session.md)
- [docs/library/windows/lsa_policy_objects.md](docs/library/windows/lsa_policy_objects.md)

</details>



This document provides a technical overview of Windows data protection mechanisms used to secure sensitive information within the operating system. It covers Local Security Authority (LSA) Policy Objects and the Data Protection API (DPAPI), explaining how these systems work to encrypt and protect credentials and other sensitive data.

For information about Active Directory Federation Services (ADFS) and DKM keys, see [Active Directory and ADFS](#4.2).

## Overview of Windows Data Protection

Windows implements several layers of data protection to secure different types of secrets, from user credentials to system configuration data. These mechanisms ensure that sensitive information remains encrypted both at rest and during specific operations, preventing unauthorized access even if an attacker gains access to the underlying storage.

```mermaid
graph TD
    subgraph "Windows Data Protection Ecosystem"
        DPM["Data Protection Mechanisms"]
        DPM --> LSA["LSA Policy Objects"]
        DPM --> DPAPI["Data Protection API (DPAPI)"]
        
        LSA --> LSAPD["LSA Private Data Objects"]
        LSAPD --> LPDL["Local Private Data (L$)"]
        LSAPD --> LPDG["Global Private Data (G$)"]
        LSAPD --> LPDM["Machine Private Data (M$)"]
        
        DPAPI --> UM["User Mode Protection"]
        DPAPI --> DM["Domain Mode Protection"]
    end
```

Sources: [docs/library/windows/lsa_policy_objects.md](), [docs/library/windows/data_protection_api.md]()

## Local Security Authority (LSA) Policy Objects

The Local Security Authority (LSA) stores security policy information in a set of objects that applications can query or modify to interact with the local security policy.

### Types of LSA Policy Objects

LSA maintains four primary types of objects:

| Object Type | Description | Purpose |
|-------------|-------------|---------|
| Policy | Global policy information | Controls access to the LSA database, only one per system |
| TrustedDomain | Information about trusted domains | Stores trust relationships with domains |
| Account | User/group account information | Assigns privileges, system access, and quotas |
| Private Data | Protected information | Stores encrypted strings like server account passwords |

The Private Data objects are particularly important for protecting sensitive information and deserve special attention.

Sources: [docs/library/windows/lsa_policy_objects.md:1-11]()

### Private Data Objects

Private Data objects are designed to store information in a protected, encrypted fashion. They are primarily used for storing server account passwords, which need to be secured but are also needed to log the server on.

```mermaid
graph TD
    subgraph "LSA Private Data Objects"
        PDO["Private Data Objects"]
        PDO --> LPD["Local Private Data (L$)"]
        PDO --> GPD["Global Private Data (G$)"]
        PDO --> MPD["Machine Private Data (M$)"]
        
        LPD --> LPD_Examples["Examples:
        - $machine.acc
        - SAC
        - SAI
        - SANSC"]
        
        GPD --> GPD_Examples["Examples:
        - G$BCKUPKEY_PREFERRED
        - G$BCKUPKEY_P"]
    end
```

There are three specialized types of Private Data objects:

1. **Local Private Data Objects (L$)**
   - Can only be read locally from the computer storing the object
   - Remote access attempts result in ACCESS_DENIED
   - Key names begin with prefix "L$"
   - Examples include system-defined objects like $machine.acc, SAC, SAI, and SANSC

2. **Global Private Data Objects (G$)**
   - When created on a domain controller, they're replicated to all domain controllers in the domain
   - Key names begin with prefix "G$"
   - Examples include:
     - G$BCKUPKEY_PREFERRED: Contains key pair identifier (GUID) of the current modern key
     - G$BCKUPKEY_P: Contains GUID of the object holding the legacy key

3. **Machine Private Data Objects (M$)**
   - Accessible only by the operating system
   - Key names begin with prefix "M$"

Sources: [docs/library/windows/lsa_policy_objects.md:24-46]()

## Data Protection API (DPAPI)

The Data Protection API (DPAPI) is a core Windows service introduced in Windows 2000 that provides data protection services to user and system processes. It offers application-level encryption capabilities through two primary function calls: `CryptProtectData` and `CryptUnprotectData`.

### DPAPI Architecture and Operation

DPAPI is a password-based data protection service that uses the user's logon credential to provide protection. The following diagram illustrates how DPAPI protects data:

```mermaid
flowchart TD
    subgraph "DPAPI Operation"
        UP["User Password"] --> PBKDF["Password-Based Key
        Derivation Function"]
        PBKDF --> MK["MasterKey"]
        MK --> SK["Session Key"]
        APP["Application Data"] --> EP["Encryption Process"]
        SK --> EP
        EP --> PDB["Protected Data BLOB"]
        
        PDB --> DP["Decryption Process"]
        SK --> DP
        DP --> APP2["Decrypted Application Data"]
    end
```

The process works as follows:

1. DPAPI generates a strong 512-bit random key called the MasterKey
2. The user's password is processed through SHA-1 to create a password hash
3. The password hash is provided to PBKDF2 with a salt and iteration count
4. This derived key is used with Triple-DES to encrypt the MasterKey
5. The encrypted MasterKey is stored in the user's profile directory
6. For protecting data, a symmetric session key is generated using the MasterKey, random data, and optional entropy
7. The session key encrypts the actual data
8. The protected data is returned as an opaque BLOB that includes encrypted data and metadata for decryption

Sources: [docs/library/windows/data_protection_api.md:1-18]()

### DPAPI RPC Call Flow

When an application uses DPAPI, the following flow occurs:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant DPAPI as "DPAPI Functions"
    participant LSA as "Local Security Authority"
    participant CryptoAPI as "CryptoAPI (Crypt32.dll)"
    
    App->>DPAPI: Call CryptProtectData/CryptUnprotectData
    DPAPI->>LSA: Make local RPC call
    LSA->>DPAPI: Call DPAPI private functions
    DPAPI->>CryptoAPI: Call encryption/decryption in LSA context
    CryptoAPI-->>DPAPI: Return result
    DPAPI-->>App: Return protected/unprotected data
```

Key points about this process:
- DPAPI calls are processed via local RPC to the LSA (never traversing the network)
- The operations run in the security context of the LSA for proper security auditing
- Applications are responsible for storing the protected data BLOBs

Sources: [docs/library/windows/data_protection_api.md:19-26]()

### MasterKey Management

DPAPI implements several mechanisms to handle MasterKey management:

1. **MasterKey Expiration**
   - MasterKeys expire after three months
   - New MasterKeys are generated but old ones are retained
   - Each protected data BLOB stores the GUID of its MasterKey
   - This prevents an attacker from compromising a single MasterKey and accessing all protected data

2. **Password Change Handling**
   - When a user changes their password, all MasterKeys are re-encrypted
   - A "Credential History" file keeps old passwords, encrypted with the new password
   - If needed, DPAPI can use the current password to decrypt the history file and try old passwords to decrypt MasterKeys

3. **Domain Backup and Recovery**
   - In domain environments, a backup copy of the MasterKey is created
   - This backup is encrypted with a domain controller public key
   - If the user's password version fails, DPAPI sends the backup to a domain controller
   - The domain controller decrypts it with its private key and returns it via protected RPC
   - This enables recovery scenarios like password resets

Sources: [docs/library/windows/data_protection_api.md:49-68]()

### DPAPI Protected Secrets

DPAPI is used to protect various types of secrets in Windows:

| User Secrets | System Secrets |
|--------------|----------------|
| Windows Credentials (saved RDP credentials) | Scheduled tasks |
| Windows Vaults | Azure sync accounts |
| Saved IE and Chrome logins/cookies | WiFi passwords |
| Remote Desktop Connection Manager passwords | |
| Dropbox syncs | |

Sources: [docs/library/windows/data_protection_api.md:70-84]()

## Integration with Active Directory

When used in an Active Directory domain environment, Windows data protection mechanisms integrate with domain services to provide additional capabilities:

```mermaid
graph TD
    subgraph "Domain Integration"
        UWS["User Workstation"]
        DC["Domain Controller"]
        
        subgraph "User Workstation Components"
            UD["User Data"]
            DPAPI_L["DPAPI"]
            MK["MasterKeys"]
        end
        
        subgraph "Domain Controller Components"
            DKPR["Domain Key Pair"]
            BMK["Backup MasterKeys"]
        end
        
        UD --> DPAPI_L
        DPAPI_L --> MK
        MK --> DC
        DC --> DKPR
        DKPR --> BMK
    end
```

In a domain environment:

1. When a MasterKey is generated, DPAPI contacts a domain controller
2. Domain controllers maintain a domain-wide public/private key pair for DPAPI
3. The local DPAPI client gets the public key via authenticated RPC
4. The MasterKey is encrypted with this public key and stored as a backup
5. If the user changes their password or it is administratively reset, the backup key can be used
6. The domain controller can decrypt and return the MasterKey via protected RPC

This integration ensures that data remains protected while still allowing for administrative recovery when needed.

Sources: [docs/library/windows/data_protection_api.md:59-68](), [docs/library/windows/adfs_dkm_keys.md:7-19]()

## Security Implications

Understanding Windows data protection mechanisms is crucial for security professionals and threat hunters for several reasons:

1. **Attack Surface**: These mechanisms protect high-value targets that attackers frequently target
2. **Credential Theft**: Many credential theft techniques involve attempting to extract DPAPI-protected secrets
3. **Privilege Escalation**: Access to LSA Private Data Objects can lead to privilege escalation
4. **Defense Evasion**: Knowledge of how these systems work helps detect attempts to bypass them

Security monitoring should include auditing access to these protection mechanisms, especially:
- Access to LSA Private Data Objects
- DPAPI function calls outside of normal patterns
- Attempts to extract or manipulate MasterKeys
- Unusual domain controller interactions with backup keys

Sources: [docs/library/windows/data_protection_api.md](), [docs/library/windows/lsa_policy_objects.md]()

## References

For more information about Windows data protection mechanisms, consult the following resources:

- Microsoft Data Protection API documentation
- Windows Local Security Authority documentation
- Active Directory Federation Services documentation 
- For detailed information about ADFS DKM Keys, see [Active Directory and ADFS](#4.2)

---

# Page: Additional Resources

# Additional Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [resources/README.md](resources/README.md)
- [resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf](resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf)
- [resources/papers/20170612_Detecting_LM.pdf](resources/papers/20170612_Detecting_LM.pdf)
- [resources/papers/Network_Profiling_Using_Flow.pdf](resources/papers/Network_Profiling_Using_Flow.pdf)
- [resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf](resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf)
- [resources/papers/advanced-threat-detection-and-response-tech-brief.pdf](resources/papers/advanced-threat-detection-and-response-tech-brief.pdf)
- [resources/papers/revoke-obfuscation-report.pdf](resources/papers/revoke-obfuscation-report.pdf)
- [resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf](resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf)

</details>



This page compiles valuable supplementary materials provided by the Threat Hunter Playbook project to enhance the capabilities of security professionals. These resources serve as extensions to the core playbook content, offering tools, research papers, blog posts, and presentations that can be used alongside the interactive notebooks and guided hunts.

## Resource Types and Integration

The following diagram illustrates how different types of resources support the threat hunting lifecycle and integrate with the ThreatHunter-Playbook components:

```mermaid
flowchart TD
    subgraph "Resource Categories"
        Tools["Tools & Frameworks"]
        Papers["Papers & Research"]
        Blogs["Blog Posts"]
        Presentations["Presentations"]
    end

    subgraph "Hunting Lifecycle"
        Preparation["Preparation"]
        Detection["Detection Development"]
        Hunting["Hunting Execution"]
        Analysis["Analysis & Validation"]
        Response["Response"]
    end

    subgraph "ThreatHunter-Playbook Integration"
        KnowledgeLibrary["Knowledge Library"]
        GuidedHunts["Guided Hunts"]
        DetectionLogic["Detection Logic"]
        PreHunt["Pre-Hunt Activities"]
    end

    Tools -->|"Supports"| Preparation
    Tools -->|"Enhances"| Detection
    Tools -->|"Automates"| Hunting
    Tools -->|"Integrates with"| DetectionLogic
    
    Papers -->|"Informs"| Preparation
    Papers -->|"Expands"| KnowledgeLibrary
    Papers -->|"Provides context for"| GuidedHunts
    
    Blogs -->|"Shares techniques"| Detection
    Blogs -->|"Enhances"| Analysis
    Blogs -->|"Supplements"| KnowledgeLibrary
    
    Presentations -->|"Demonstrates"| Hunting
    Presentations -->|"Communicates"| Analysis
    Presentations -->|"Complements"| PreHunt
```

Sources: [resources/README.md:1-22](), [README.md:1-33]()

## Tools and Frameworks

The Threat Hunter Playbook community has compiled a collection of tools and frameworks specifically designed for threat hunting activities. These tools help automate analysis, focus review efforts, and enhance detection capabilities.

| Tool | Description | Author |
|------|-------------|--------|
| Hunter | A threat hunting/data analysis environment based on Python, Pandas, PySpark and Jupyter Notebook | David Bianco |
| Clearcut | Uses machine learning to help focus on log entries that need manual review | David Bianco |
| Assimilate | Python scripts using Naïve Bayes algorithm to find potential malicious activity in HTTP headers | Soinull |
| Appcompatprocessor | Efficiently processes and analyzes ShimCache and AmCache data at scale for enterprise-wide hunting | Matias Bevilacqua |
| Get-InjectedThreat | PowerShell tool using PSReflect for automated memory analysis across systems | Jared Catkinson & Dez |
| ACE | Automated Collection and Enrichment platform for collecting and enriching data from many endpoints | Jared Catkinson & Rob Winchester |
| NOAH | Agentless open source Incident Response framework based on PowerShell | P.A. Braeken |
| Invoke-ATTACKAPI | PowerShell script to interact with the MITRE ATT&CK Framework via its API | Roberto Rodriguez |
| Get-ClrReflection | Scans processes for executables in memory regions that are not associated with files on disk | Dez |
| Atomic-Red-Team | Small and portable detection tests mapped to MITRE ATT&CK Framework | Red Canary |

Sources: [resources/README.md:9-22]()

## Tool Relationship with Detection Logic

This diagram illustrates how the tools and frameworks relate to the detection logic components in the ThreatHunter-Playbook:

```mermaid
graph TD
    subgraph "Detection Tools"
        Hunter["Hunter - Python Data Analysis Environment"]
        Clearcut["Clearcut - ML for Log Analysis"]
        Assimilate["Assimilate - HTTP Header Analysis"]
        GetInjected["Get-InjectedThreat - Memory Analysis"]
        ACE["ACE - Automated Collection & Enrichment"]
        ART["Atomic-Red-Team - Detection Tests"]
    end

    subgraph "MITRE Integration"
        InvokeATTACK["Invoke-ATTACKAPI - ATT&CK Integration"]
        ATTCK["MITRE ATT&CK Framework"]
    end

    subgraph "Data Collection & Enrichment"
        NOAH["NOAH - Agentless IR Framework"]
        Appcompat["Appcompatprocessor - ShimCache Analysis"]
        ClrReflection["Get-ClrReflection - Memory Scanner"]
    end

    subgraph "ThreatHunterPlaybook"
        JupyterNotebooks["Interactive Notebooks"]
        SecurityDatasets["Security Datasets"]
        DetectionLogic["Detection Logic"]
    end

    Hunter -->|"Powers"| JupyterNotebooks
    Clearcut -->|"Prioritizes"| DetectionLogic
    Assimilate -->|"Feeds"| DetectionLogic
    GetInjected -->|"Enhances"| DetectionLogic
    ART -->|"Validates"| DetectionLogic
    
    NOAH -->|"Collects from"| SecurityDatasets
    Appcompat -->|"Processes"| SecurityDatasets
    ClrReflection -->|"Feeds"| SecurityDatasets
    
    InvokeATTACK -->|"Queries"| ATTCK
    ATTCK -->|"Categorizes"| DetectionLogic
    
    ACE -->|"Automates"| SecurityDatasets
```

Sources: [resources/README.md:9-22](), [README.md:11-20]()

## Papers and Research

These research papers provide in-depth analysis and methodologies that support threat hunting activities:

| Paper | Description | Author |
|-------|-------------|--------|
| [Subverting Trust in Windows](https://github.com/Cyb3rWard0g/ThreatHunter-Playbook/blob/master/resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf) | Examines trust relationships within Windows and how they can be subverted | Matt Graeber |
| [Revoke-Obfuscation: PowerShell Obfuscation Detection (And Evasion) Using Science](https://github.com/Cyb3rWard0g/ThreatHunter-Playbook/blob/master/resources/papers/revoke-obfuscation-report.pdf) | Techniques for detecting and evading PowerShell obfuscation | Daniel Bohannon & Lee Holmes |
| [Finding Cyber Threats With ATT&CK-Based Analytics](https://github.com/Cyb3rWard0g/ThreatHunter-Playbook/blob/master/resources/papers/16-3713-finding-cyber-threats%20with%20att%26ck-based-analytics.pdf) | Methodology for using MITRE ATT&CK framework to identify relevant defensive sensors and build analytics | MITRE |
| [Advanced Threat Detection And Response](https://github.com/Cyb3rWard0g/ThreatHunter-Playbook/blob/master/resources/papers/advanced-threat-detection-and-response-tech-brief.pdf) | Using Splunk software to defend against advanced threats | Splunk |
| [Network Profiling Using Flow](https://github.com/Cyb3rWard0g/ThreatHunter-Playbook/blob/master/resources/papers/Network_Profiling_Using_Flow.pdf) | Step-by-step guide for profiling networks using netflow data | SEI |
| [Detecting Lateral Movement through Tracking Event Logs](https://github.com/Cyb3rWard0g/ThreatHunter-Playbook/blob/master/resources/papers/20170612_Detecting_LM.pdf) | Research into what logs are left by attacker tools and what settings are needed for evidence collection | JPCERT/CC |

Sources: [resources/README.md:24-33](), [resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf:1-100](), [resources/papers/revoke-obfuscation-report.pdf:1-100](), [resources/papers/Network_Profiling_Using_Flow.pdf:1-100](), [resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf:1-100]()

## Blog Posts

These blog posts provide practical threat hunting techniques, methodologies, and insights:

| Blog Post | Description | Author |
|-----------|-------------|--------|
| [How Hot is your Hunt Team?](https://cyberwardog.blogspot.com/2017/07/how-hot-is-your-hunt-team.html) | Using MITRE ATT&CK framework as a heat map to measure Hunt Team effectiveness | Roberto Rodriguez |
| [Host-based Threat Modeling & Indicator Design](https://posts.specterops.io/host-based-threat-modeling-indicator-design-a9dbbb53d5ea) | Methodology for threat modeling and designing defensive indicators | Jared Atkinson |
| [Hunting in Memory](https://www.endgame.com/blog/technical-blog/hunting-memory) | Low-noise approach to hunting for adversaries hiding in memory | Dez |
| [Hunting For In-Memory .NET Attacks](https://www.endgame.com/blog/technical-blog/hunting-memory-net-attacks) | Investigation of .NET-based in-memory techniques used to evade detection | Dez |
| [Building Operational Threat Hunting Models](https://happythreathunting.blogspot.com/2017/08/building-operational-threat-hunting.html) | 5 Threat Hunting Models to frame discussions about threat hunting programs | Andrew Tsonchev |
| [How to Use Windows API Knowledge to Be a Better Defender](https://www.redcanary.com/blog/windows-technical-deep-dive/) | How understanding Windows API can improve event analysis and malware analysis skills | B.J. Sarma |
| [Thoughts on Host-based Detection Techniques](https://posts.specterops.io/thoughts-on-host-based-detection-techniques-21d9c97082ce) | Three different concepts used to describe detections | Jared Atkinson |
| [What's in a name? TTPs in InfoSec](https://posts.specterops.io/whats-in-a-name-ttps-in-info-sec-14f24480ddcc) | Definition and explanation of Tactics, Techniques, and Procedures | Rob Winchester |

Sources: [resources/README.md:35-47]()

## Presentations

These presentations provide valuable insights, methodologies, and practical examples for threat hunting:

| Presentation | Description | Speaker | Resource |
|--------------|-------------|---------|----------|
| Revoke-Obfuscation: PowerShell Obfuscation Detection (And Evasion) Using Science | Industry research collaboration on PowerShell obfuscation detection | Daniel Bohannon & Lee Holmes | [Video](https://www.youtube.com/watch?v=x97ejtv56xw) |
| Building A Successful Internal Adversarial Simulation Team | Guidance on creating an effective red team | Chris Gates & Jared Haight | [Video](https://www.youtube.com/watch?v=Q5Fu6AvXi_A&feature=youtu.be) |
| Go to Hunt Then Sleep | Where to start with threat hunting | David Bianco | [Slides](https://speakerdeck.com/davidjbianco/go-to-hunt-then-sleep) |
| Advanced Incident Detection and Threat Hunting using Sysmon and Splunk | Introduction to Sysmon and threat hunting examples | Tom Ueltschi | [Slides](https://github.com/Cyb3rWard0g/ThreatHunter-Playbook/blob/master/resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf) |
| Hunting for Memory-Resident Malware | Techniques for detecting memory-resident threats | Dez | [Video](http://www.irongeek.com/i.php?page=videos/derbycon7/s21-hunting-for-memory-resident-malware-joe-desimone) |
| Blue Team Keeping Tempo with Offense | Building defensive strategies that assume as little as possible | Keith McCammon & Casey Smith | [Video](http://www.irongeek.com/i.php?page=videos/derbycon7/t409-blue-team-keeping-tempo-with-offense-casey-smith-keith-mccammon) |
| Detecting the Elusive. AD Threat Hunting | Active Directory threat hunting techniques | Sean Metcalf | [Video](https://www.youtube.com/watch?v=9Uo7V9OUaUw&feature=youtu.be) |
| Purpose Driven Hunt: What do I do with all this data? | Hunt hypothesis generation to guide targeted collection and analysis | Jared Atkinson & Rob Winchester | [Video](http://www.irongeek.com/i.php?page=videos/derbycon7/t304-purpose-driven-hunt-what-do-i-do-with-all-this-data-jared-atkinson-robby-winchester) |
| Windows Event Logs -- Zero 2 Hero | Logging, consuming, and analyzing Windows Event Logs | Nate Guagenti & Adam Swan | [Video](http://www.irongeek.com/i.php?page=videos/derbycon7/t317-windows-event-logs-zero-2-hero-nate-guagenti-adam-swan) |
| Tracing Adversaries: Detecting Attacks with ETW | Operationalizing ETW to combat intrusion methodologies | Matt Hastings & Dave Hull | [Video](http://www.irongeek.com/i.php?page=videos/derbycon7/s25-tracing-adversaries-detecting-attacks-with-etw-matt-hastings-dave-hull) |

Sources: [resources/README.md:48-62](), [resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf:1-100]()

## Resource Usage in Threat Hunting Workflow

The following diagram illustrates how these various resources can be utilized within a typical threat hunting workflow:

```mermaid
graph TD
    subgraph "Preparation Phase"
        HP1["Hypothesis Generation"]
        HP2["Data Source Identification"]
        HP3["Tool Selection"]
    end
    
    subgraph "Execution Phase"
        HE1["Data Collection"]
        HE2["Detection Implementation"]
        HE3["Analysis"]
        HE4["Validation"]
    end
    
    subgraph "Documentation Phase"
        HD1["Documentation"]
        HD2["Knowledge Sharing"]
        HD3["Process Improvement"]
    end
    
    subgraph "Resources"
        Papers["Research Papers"]
        Tools["Tools & Frameworks"]
        Blogs["Blog Posts"]
        Pres["Presentations"]
    end

    Papers -->|"Provides theoretical foundation"| HP1
    Papers -->|"Identifies relevant data sources"| HP2
    
    Tools -->|"Supports"| HP3
    Tools -->|"Automates"| HE1
    Tools -->|"Enhances"| HE2
    
    Blogs -->|"Shares practical techniques"| HE2
    Blogs -->|"Provides analysis methodologies"| HE3
    
    Pres -->|"Demonstrates methods"| HE3
    Pres -->|"Shows validation techniques"| HE4
    
    Papers -.->|"Documents findings"| HD1
    Blogs -.->|"Shares knowledge"| HD2
    Pres -.->|"Improves processes"| HD3
    
    HD3 -->|"Feeds back into"| HP1
```

Sources: [resources/README.md:1-62](), [README.md:11-20]()

## Contributing New Resources

The Threat Hunter Playbook is an open-source, community-driven project that welcomes contributions of additional resources. If you have tools, papers, blog posts, or presentations that would benefit threat hunters, consider contributing them to the repository.

To contribute new resources:

1. Fork the [ThreatHunter-Playbook repository](https://github.com/OTRF/ThreatHunter-Playbook)
2. Add your resource to the appropriate section in the `resources/README.md` file
3. Submit a pull request with a brief description of the resource you're adding

For more detailed information on contributing to the project, please see [Contributing to the Playbook](#6).

Sources: [README.md:22-33](), [LICENSE:1-22]()

---

# Page: Tools and Frameworks

# Tools and Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [resources/README.md](resources/README.md)
- [resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf](resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf)
- [resources/papers/20170612_Detecting_LM.pdf](resources/papers/20170612_Detecting_LM.pdf)
- [resources/papers/Network_Profiling_Using_Flow.pdf](resources/papers/Network_Profiling_Using_Flow.pdf)
- [resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf](resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf)
- [resources/papers/advanced-threat-detection-and-response-tech-brief.pdf](resources/papers/advanced-threat-detection-and-response-tech-brief.pdf)
- [resources/papers/revoke-obfuscation-report.pdf](resources/papers/revoke-obfuscation-report.pdf)
- [resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf](resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf)

</details>



This page documents tools and frameworks that support threat hunting activities and can be used in conjunction with the ThreatHunter-Playbook. These resources enhance threat hunting capabilities by providing specialized utilities for data collection, analysis, detection, and validation.

For information about papers and research related to threat hunting, see [Papers and Research](#5.2). For blog posts and presentations, see [Blog Posts and Presentations](#5.3).

## Relationship to ThreatHunter-Playbook

**Tool Categories and Integration**

```mermaid
graph TD
    THP["ThreatHunter-Playbook"]
    
    subgraph "Core Components"
        DL["Detection Logic"]
        IN["Interactive Notebooks"]
        DS["Documentation System"]
        KL["Knowledge Library"]
    end
    
    subgraph "External Tools & Frameworks"
        DCT["Data Collection Tools"]
        AT["Analysis Tools"]
        TT["Testing Tools"]
        MITRE["ATT&CK Integration Tools"]
    end
    
    THP --> DL
    THP --> IN
    THP --> DS
    THP --> KL
    
    DCT -.-> IN
    AT -.-> DL
    TT -.-> DL
    MITRE -.-> THP
    
    DCT --> ACE["ACE (Automated Collection)"]
    DCT --> NOAH["NOAH (No Agent Hunting)"]
    DCT --> Appcompat["Appcompatprocessor"]
    
    AT --> Hunter["Hunter"]
    AT --> Clearcut["Clearcut"]
    AT --> Assimilate["Assimilate"]
    AT --> GetInjected["Get-InjectedThreat"]
    AT --> GetClr["Get-ClrReflection"]
    
    TT --> AtomicRed["Atomic-Red-Team"]
    
    MITRE --> InvokeATTACK["Invoke-ATTACKAPI"]
    MITRE --> AtomicRed
```

Sources: [README.md:1-33](). [resources/README.md:1-62]().

## Data Collection and Processing Tools

These tools help gather, process, and enrich security-relevant data from endpoints or networks.

### ACE (Automated Collection and Enrichment)

ACE is a suite of tools designed to collect data from many endpoints in a network and automatically enrich the data. The platform operates without requiring software installation on target systems.

**Key Features:**
- Agentless data collection across Windows, macOS, and Linux hosts
- Automated data enrichment capabilities
- Created by Jared Atkinson and Rob Winchester

**Integration with ThreatHunter-Playbook:**
- Provides raw data needed for execution of hunt playbooks
- Facilitates enterprise-wide data collection

Sources: [resources/README.md:17-18]().

### NOAH (No Agent Hunting)

NOAH is an agentless open source Incident Response framework based on PowerShell for gathering key artifacts without installing agents on endpoints.

**Key Features:**
- PowerShell-based for native Windows integration
- Collects artifacts with minimal system impact
- Developed by Paul Braeken

**Use Cases:**
- Time-sensitive incident response
- Environments where agent deployment is restricted
- Preliminary forensic data collection

Sources: [resources/README.md:19]().

### Appcompatprocessor

A tool designed to efficiently process and analyze ShimCache and AmCache data at scale for enterprise-wide hunting purposes.

**Key Features:**
- Specialized for ShimCache and AmCache analysis
- Optimized for performance with large datasets
- Created by Matias Bevilacqua

**Technical Value:**
- Identifies executable execution history across systems
- Helps establish baseline of normal vs. abnormal execution patterns

Sources: [resources/README.md:16]().

## Analysis and Detection Tools

These tools assist in analyzing collected data, identifying patterns, and detecting potential threats.

**Analysis Workflow**

```mermaid
graph LR
    subgraph "Data Sources"
        logs["Log Data"]
        memory["Memory Dumps"]
        traffic["Network Traffic"]
        artifacts["System Artifacts"]
    end
    
    subgraph "Analysis Tools"
        Hunter["Hunter (Python/Pandas/PySpark)"]
        Clearcut["Clearcut (ML Log Analysis)"]
        Assimilate["Assimilate (HTTP Analysis)"]
        MemTools["Memory Analysis Tools"]
    end
    
    subgraph "Detection Outputs"
        alerts["Alerts"]
        reports["Reports"]
        iocs["IOCs"]
        ttps["Identified TTPs"]
    end
    
    logs --> Clearcut
    logs --> Hunter
    traffic --> Assimilate
    traffic --> Hunter
    memory --> MemTools
    artifacts --> Hunter
    
    Clearcut --> alerts
    Clearcut --> reports
    Assimilate --> iocs
    Hunter --> reports
    Hunter --> ttps
    MemTools --> iocs
    MemTools --> alerts
    
    MemTools --> GetInjected["Get-InjectedThreat"]
    MemTools --> GetClr["Get-ClrReflection"]
```

Sources: [resources/README.md:13-22]().

### Hunter

A threat hunting / data analysis environment based on Python, Pandas, PySpark, and Jupyter Notebook.

**Key Features:**
- Interactive notebook environment, similar to ThreatHunter-Playbook's approach
- Python-based data analysis with Pandas and PySpark
- Developed by David Bianco

**Technical Applications:**
- Custom analysis of security datasets
- Creating and testing complex detection analytics
- Aligns with ThreatHunter-Playbook's Jupyter Notebook methodology

Sources: [resources/README.md:13]().

### Clearcut

Clearcut uses machine learning to help analysts focus on log entries that require manual review.

**Key Features:**
- Machine learning-based prioritization of suspicious log entries
- Reduces false positives in large log volumes
- Created by David Bianco

**Technical Value:**
- Helps process high volume logs more efficiently
- Identifies anomalous patterns that warrant further investigation
- Can be used as a preliminary filter before detailed analysis

Sources: [resources/README.md:14]().

### Assimilate

A series of Python scripts that use the Naïve Bayes algorithm to find potential malicious activity in HTTP headers.

**Key Features:**
- Specialized for HTTP header analysis
- Uses Naïve Bayes classification algorithm
- Created by Soinull

**Technical Implementation:**
- Identifies C2 communication patterns in web traffic
- Useful for detecting beaconing activity
- Can be integrated into HTTP proxy analysis workflows

Sources: [resources/README.md:15]().

### Get-InjectedThreat

A pure PowerShell tool built on PSReflect that automatically analyzes memory across systems to highlight injected in-memory-only attacks.

**Key Features:**
- No external dependencies (pure PowerShell)
- Uses PSReflect for direct memory access
- Developed by Jared Atkinson and Joe DeMesy

**Technical Capabilities:**
- Detects memory injection techniques
- Operates at scale across multiple systems
- Identifies fileless malware by memory characteristics

Sources: [resources/README.md:17]().

### Get-ClrReflection

Scans processes for executables in memory regions with specific characteristics consistent with memory-only CLR (.NET) reflection.

**Key Features:**
- Focused on .NET reflection techniques
- Identifies MEM_MAPPED memory regions with PAGE_READWRITE permissions
- Detects reflection not associated with files on disk
- Created by Joe DeMesy

**Technical Details:**
- Targets processes using CLR (.NET) reflection
- Looks for suspicious memory patterns indicative of attack tools
- Helps detect sophisticated .NET-based attacks

Sources: [resources/README.md:21]().

## Testing and Validation Tools

These tools help validate detection logic, create test scenarios, and simulate adversary behaviors.

### Atomic-Red-Team

Small and highly portable detection tests mapped to the MITRE ATT&CK Framework.

**Key Features:**
- Direct mapping to MITRE ATT&CK techniques
- Lightweight, portable test cases
- Developed by Red Canary

**Technical Implementation:**
- Provides atomic test units for individual techniques
- Facilitates validation of detection capabilities
- Useful for testing ThreatHunter-Playbook detection logic

Sources: [resources/README.md:22]().

## MITRE ATT&CK Integration

Tools that specifically integrate with or leverage the MITRE ATT&CK framework, which forms the organizational backbone of the ThreatHunter-Playbook.

**ATT&CK Integration Diagram**

```mermaid
graph TD
    subgraph "ATT&CK Framework Components"
        Tactics["Tactics"]
        Techniques["Techniques"]
        Groups["Groups"]
        Software["Software"]
    end
    
    subgraph "Integration Tools"
        InvokeATTACK["Invoke-ATTACKAPI"]
        AtomicRed["Atomic-Red-Team"]
    end
    
    subgraph "ThreatHunter-Playbook"
        THP_Hunts["Guided Hunts"]
        THP_Detection["Detection Logic"]
    end
    
    Tactics --> Techniques
    Groups --> Techniques
    Software --> Techniques
    
    InvokeATTACK --> Tactics
    InvokeATTACK --> Techniques
    InvokeATTACK --> Groups
    InvokeATTACK --> Software
    
    AtomicRed --> Techniques
    
    InvokeATTACK --> THP_Hunts
    AtomicRed --> THP_Detection
```

Sources: [resources/README.md:20-22](), [README.md:11-20]().

### Invoke-ATTACKAPI

A PowerShell script to interact with the MITRE ATT&CK Framework via its API to gather information about techniques, tactics, groups, software, and references.

**Key Features:**
- Programmatic access to the ATT&CK API
- PowerShell-based for Windows environments
- Created by Roberto Rodriguez (Cyb3rWard0g)

**Technical Application:**
- Automates information gathering about ATT&CK techniques
- Helps identify use cases for hunting campaigns
- Facilitates mapping of detection logic to ATT&CK framework

Sources: [resources/README.md:20]().

## Threat Hunting Workflow Integration

The following diagram illustrates how these tools can be integrated into a comprehensive threat hunting workflow that aligns with the ThreatHunter-Playbook methodology.

```mermaid
graph TD
    subgraph "Preparation"
        Prep["Hypothesis Generation"]
        TI["Threat Intelligence"]
    end
    
    subgraph "Data Collection"
        DC["Data Collection"]
        DP["Data Processing"]
    end
    
    subgraph "Analysis & Detection"
        Analysis["Analysis"]
        Detection["Detection"]
    end
    
    subgraph "Validation"
        Val["Validation"]
        Doc["Documentation"]
    end
    
    TI --> Prep
    Prep --> DC
    DC --> DP
    DP --> Analysis
    Analysis --> Detection
    Detection --> Val
    Val --> Doc
    
    InvokeATTACK["Invoke-ATTACKAPI"] --> TI
    InvokeATTACK --> Prep
    
    ACE["ACE"] --> DC
    NOAH["NOAH"] --> DC
    
    Appcompat["Appcompatprocessor"] --> DP
    
    Hunter["Hunter"] --> Analysis
    Clearcut["Clearcut"] --> Analysis
    Assimilate["Assimilate"] --> Analysis
    
    GetInjected["Get-InjectedThreat"] --> Detection
    GetClr["Get-ClrReflection"] --> Detection
    
    AtomicRed["Atomic-Red-Team"] --> Val
    
    THP["ThreatHunter-Playbook"] --> Doc
```

Sources: [resources/README.md:1-62](), [README.md:1-33]().

## Tool Selection Guide

The following table provides guidance on selecting appropriate tools based on different threat hunting scenarios:

| Scenario | Recommended Tools | Key Considerations |
|----------|------------------|-------------------|
| Initial environment assessment | ACE, NOAH | Begin with comprehensive data collection to establish baselines |
| Memory-based threat hunting | Get-InjectedThreat, Get-ClrReflection | Focus on detecting fileless malware and in-memory attacks |
| Web traffic analysis | Assimilate, Clearcut | Analyze HTTP headers and web logs for suspicious patterns |
| Executable tracking | Appcompatprocessor | Review historical execution via ShimCache and AmCache |
| Detection validation | Atomic-Red-Team | Test detection capabilities against known TTPs |
| ATT&CK mapping | Invoke-ATTACKAPI | Align your environment and detections to the ATT&CK framework |
| Custom analytics development | Hunter | Develop and test custom detection logic in a notebook environment |

Sources: [resources/README.md:1-62]().

## Conclusion

The tools and frameworks documented in this page provide valuable capabilities that complement the ThreatHunter-Playbook's detection methodologies. By integrating these tools into your threat hunting workflow, you can enhance your ability to collect, analyze, and validate security data across your environment.

Each tool has specific technical strengths and use cases, and they can be combined to create a comprehensive threat hunting ecosystem. The integration with the MITRE ATT&CK framework ensures that your hunting activities remain aligned with the structure of the ThreatHunter-Playbook.

Sources: [README.md:1-33](), [resources/README.md:1-62]().

---

# Page: Papers and Research

# Papers and Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [resources/README.md](resources/README.md)
- [resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf](resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf)
- [resources/papers/20170612_Detecting_LM.pdf](resources/papers/20170612_Detecting_LM.pdf)
- [resources/papers/Network_Profiling_Using_Flow.pdf](resources/papers/Network_Profiling_Using_Flow.pdf)
- [resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf](resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf)
- [resources/papers/advanced-threat-detection-and-response-tech-brief.pdf](resources/papers/advanced-threat-detection-and-response-tech-brief.pdf)
- [resources/papers/revoke-obfuscation-report.pdf](resources/papers/revoke-obfuscation-report.pdf)
- [resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf](resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf)

</details>



This section provides a compilation of academic and industry research papers relevant to threat hunting. These resources offer in-depth knowledge on various aspects of cybersecurity, adversary behaviors, and detection techniques that security professionals can leverage to develop more effective detection logic and hunting campaigns. For information about tools and frameworks used in threat hunting, see [Tools and Frameworks](#5.1).

Sources: resources/README.md

## Research Categories

The research papers in the ThreatHunter-Playbook repository cover several critical areas of cybersecurity and threat hunting:

| Category | Description | Example Papers |
|----------|-------------|----------------|
| Windows Security | Research exploring Windows trust mechanisms and security features | Subverting Trust in Windows |
| PowerShell Security | Studies on detecting obfuscated PowerShell scripts | Revoke-Obfuscation |
| MITRE ATT&CK Framework | Papers on leveraging ATT&CK for detection | Finding Cyber Threats with ATT&CK-Based Analytics |
| Network Analysis | Guides on using network data for security monitoring | Network Profiling Using Flow |
| Lateral Movement | Research on detecting lateral movement techniques | Detecting Lateral Movement through Event Logs |

Sources: resources/README.md, resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf, resources/papers/revoke-obfuscation-report.pdf

## Research Paper Relationship to Threat Hunting Activities

```mermaid
graph TD
    papers["Research Papers"]
    
    windowsTrust["Subverting Trust in Windows"]
    powershellObf["Revoke-Obfuscation"]
    attackAnalytics["ATT&CK-Based Analytics"]
    networkFlow["Network Profiling Using Flow"]
    lateralMovement["Detecting Lateral Movement"]
    
    threatDetection["Threat Detection Techniques"]
    adversaryBehavior["Adversary Behavior Modeling"]
    defenseEvasion["Defense Evasion Techniques"]
    networkAnalysis["Network Analysis Methods"]
    lateralTech["Lateral Movement Detection"]
    
    papers --> windowsTrust
    papers --> powershellObf
    papers --> attackAnalytics
    papers --> networkFlow
    papers --> lateralMovement
    
    windowsTrust --> threatDetection
    windowsTrust --> adversaryBehavior
    
    powershellObf --> defenseEvasion
    powershellObf --> threatDetection
    
    attackAnalytics --> adversaryBehavior
    attackAnalytics --> threatDetection
    
    networkFlow --> networkAnalysis
    networkFlow --> threatDetection
    
    lateralMovement --> lateralTech
    lateralMovement --> threatDetection
```

Sources: resources/README.md

## Key Research Papers

### Subverting Trust in Windows

**Title:** Subverting Trust in Windows  
**Authors:** Matt Graeber et al. (SpecterOps)  
**Summary:** This paper explores how trust is established in the Windows operating system and how attackers can subvert these trust mechanisms. It provides detailed technical analysis of Windows authenticode, catalog files, module signing, and other trust components.

**Relevance to Threat Hunting:** Understanding how trust can be subverted in Windows helps threat hunters identify suspicious behaviors and develop more effective detection logic for advanced threats targeting Windows systems.

Sources: resources/README.md, resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf

### Revoke-Obfuscation: PowerShell Obfuscation Detection

**Title:** Revoke-Obfuscation: PowerShell Obfuscation Detection (And Evasion) Using Science  
**Authors:** Daniel Bohannon and Lee Holmes  
**Summary:** This paper presents a methodology for detecting obfuscated PowerShell commands and scripts, which are commonly used by adversaries to evade detection. The authors apply scientific principles to identify patterns in obfuscated code and develop detection techniques.

**Relevance to Threat Hunting:** PowerShell is frequently used in advanced attacks, and obfuscation is a common evasion technique. This research helps threat hunters detect malicious PowerShell usage even when obfuscation is employed.

Sources: resources/README.md, resources/papers/revoke-obfuscation-report.pdf

### Finding Cyber Threats with ATT&CK-Based Analytics

**Title:** Finding Cyber Threats with ATT&CK-Based Analytics  
**Authors:** MITRE Corporation  
**Summary:** This paper presents a methodology for using the MITRE ATT&CK framework to identify relevant defensive sensors and build, test, and refine behavioral-based analytic detection capabilities using adversary emulation.

**Relevance to Threat Hunting:** The MITRE ATT&CK framework is central to the ThreatHunter-Playbook. This paper provides valuable insights on how to leverage this framework for effective threat detection and hunting.

Sources: resources/README.md, resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf

### Network Profiling Using Flow

**Title:** Network Profiling Using Flow  
**Authors:** Software Engineering Institute (SEI)  
**Summary:** This report provides a step-by-step guide for network profiling—discovering public-facing assets on a network—using network flow (netflow) data.

**Relevance to Threat Hunting:** Network flow analysis is a crucial aspect of threat hunting, helping identify unusual network behaviors that may indicate compromise. This paper offers practical guidance on using netflow data for security analysis.

Sources: resources/README.md, resources/papers/Network_Profiling_Using_Flow.pdf

### Detecting Lateral Movement through Event Logs

**Title:** Detecting Lateral Movement through Tracking Event Logs  
**Authors:** JPCERT/CC  
**Summary:** This paper documents what kinds of logs are left when attackers use various lateral movement tools, and what settings need to be configured to obtain logs with sufficient evidence for investigation.

**Relevance to Threat Hunting:** Lateral movement is a common technique used by attackers after initial compromise. This research helps threat hunters understand the telltale signs of lateral movement in event logs.

Sources: resources/README.md

## Integration with ThreatHunter-Playbook Components

```mermaid
graph TD
    papers["Research Papers"]
    
    JupyterNotebooks["Jupyter Notebooks"]
    ATTCKMapping["ATT&CK Mapping"]
    DetectionEngineering["Detection Engineering"]
    
    windowsTrust["Subverting Trust in Windows"]
    powershellObf["Revoke-Obfuscation"]
    attackAnalytics["ATT&CK-Based Analytics"]
    networkFlow["Network Profiling Using Flow"]
    lateralMovement["Detecting Lateral Movement"]
    
    knowledgeLib["Knowledge Library"]
    guidedHunts["Guided Hunts"]
    detectionLogic["Detection Logic"]
    
    papers --> windowsTrust
    papers --> powershellObf
    papers --> attackAnalytics
    papers --> networkFlow
    papers --> lateralMovement
    
    windowsTrust --> knowledgeLib
    windowsTrust --> detectionLogic
    
    powershellObf --> JupyterNotebooks
    powershellObf --> detectionLogic
    
    attackAnalytics --> ATTCKMapping
    attackAnalytics --> DetectionEngineering
    
    networkFlow --> guidedHunts
    networkFlow --> detectionLogic
    
    lateralMovement --> guidedHunts
    lateralMovement --> knowledgeLib
```

Sources: README.md, resources/README.md

## Practical Application of Research

The research papers in the ThreatHunter-Playbook serve as foundational knowledge that directly informs the development of:

1. **Detection Logic** - Papers like Revoke-Obfuscation provide specific techniques for detecting obfuscated PowerShell that can be implemented in detection rules

2. **Guided Hunt Notebooks** - Research on lateral movement and network flow analysis informs the development of structured hunting playbooks

3. **Knowledge Library Content** - Papers on Windows security mechanisms enhance the understanding of potential attack vectors

4. **ATT&CK Mappings** - Research that references the MITRE ATT&CK framework helps map detection techniques to specific adversary tactics and techniques

The integration of research findings into practical hunting techniques is a cornerstone of the ThreatHunter-Playbook methodology.

Sources: README.md, resources/README.md

## Research-Based Detection Development Process

```mermaid
flowchart TD
    researchPaper["Research Paper"]
    attackMapping["ATT&CK Technique Mapping"]
    telemetry["Required Telemetry"]
    detectionLogic["Detection Logic Development"]
    validation["Validation with Security Datasets"]
    notebook["Interactive Notebook"]
    
    researchPaper --> attackMapping
    attackMapping --> telemetry
    telemetry --> detectionLogic
    detectionLogic --> validation
    validation --> notebook
    
    researchPaper -.-> detectionLogic
    researchPaper -.-> validation
```

Sources: README.md, resources/README.md

## Contributing New Research

The ThreatHunter-Playbook is a community-driven project that welcomes contributions of relevant research papers. To contribute new research:

1. Ensure the paper is relevant to threat hunting and cybersecurity
2. Add the paper to the `resources/papers/` directory
3. Add an entry in the `resources/README.md` file with the following information:
   - Paper title
   - Brief description
   - Author(s)
4. Submit a pull request following the [Contributing Guidelines](#6)

Sources: README.md, resources/README.md

---

# Page: Blog Posts and Presentations

# Blog Posts and Presentations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [resources/README.md](resources/README.md)
- [resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf](resources/papers/16-3713-finding-cyber-threats with att&ck-based-analytics.pdf)
- [resources/papers/20170612_Detecting_LM.pdf](resources/papers/20170612_Detecting_LM.pdf)
- [resources/papers/Network_Profiling_Using_Flow.pdf](resources/papers/Network_Profiling_Using_Flow.pdf)
- [resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf](resources/papers/SpecterOps_Subverting_Trust_in_Windows.pdf)
- [resources/papers/advanced-threat-detection-and-response-tech-brief.pdf](resources/papers/advanced-threat-detection-and-response-tech-brief.pdf)
- [resources/papers/revoke-obfuscation-report.pdf](resources/papers/revoke-obfuscation-report.pdf)
- [resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf](resources/presentations/FIRST-2017_Tom-Ueltschi_Sysmon_FINAL.pdf)

</details>



## Purpose and Scope

This page catalogs blog posts and presentations that serve as valuable resources for security professionals engaged in threat hunting. These materials complement the interactive notebooks and detection logic in the ThreatHunter-Playbook by providing contextual knowledge, methodologies, and real-world examples of threat hunting techniques. While the [Knowledge Library](#3.1) focuses on foundational Windows security concepts, and [Guided Hunts](#3.3) provide specific detection notebooks, this collection serves as a community-curated repository of external references that can enhance your threat hunting capabilities.

Sources: [resources/README.md:34-60](), [README.md:10-11]()

## Relationship to ThreatHunter-Playbook System

```mermaid
flowchart TD
    subgraph "Knowledge Repository"
        BP["Blog Posts"]
        PR["Presentations"]
        PA["Papers"]
        TF["Tools/Frameworks"]
    end

    subgraph "Core ThreatHunter Components"
        KL["Knowledge Library"]
        GH["Guided Hunts"]
        IN["Interactive Notebooks"]
        DS["Security Datasets"]
    end

    BP --> |"informs methodology"| GH
    PR --> |"enriches techniques"| GH
    BP --> |"provides context"| KL
    PR --> |"demonstrates techniques"| IN
    PA --> |"supports analytics"| IN
    PA --> |"deepens understanding"| KL
    TF --> |"enhances capabilities"| IN
    TF --> |"supports analysis"| DS
```

Blog posts and presentations represent important community knowledge that complements the core technical components of the ThreatHunter-Playbook. They provide methodological context, real-world examples, and practical applications that inform the guided hunts and interactive notebooks.

Sources: [resources/README.md:1-7](), [README.md:11-20]()

## Organizational Structure

```mermaid
flowchart LR
    subgraph "resources/README.md"
        direction TB
        GOALS["Goals"] --> TYPES["Types of Resources"]
        TYPES --> TOOLS["Tools/Frameworks"]
        TYPES --> PAPERS["Papers"]
        TYPES --> BLOGS["Blog Posts"]
        TYPES --> PRES["Presentations"]
        
        BLOGS --> |"contains"| BT["Blog Tables"]
        PRES --> |"contains"| PT["Presentation Tables"]
    end

    BT --> |"Name\nDescription\nAuthor"| BE["Blog Entries"]
    PT --> |"Session Title\nDescription\nSpeaker\nReference"| PE["Presentation Entries"]
```

The blog posts and presentations are organized as curated tables within the `resources/README.md` file. Each entry includes metadata such as title, description, and author, allowing security professionals to quickly identify relevant materials for their threat hunting activities.

Sources: [resources/README.md:1-7](), [resources/README.md:34-60]()

## Blog Posts Collection

The ThreatHunter-Playbook includes a collection of high-quality blog posts that cover various aspects of threat hunting, from methodologies and frameworks to specific techniques and case studies.

### Notable Blog Posts

| Name | Description | Author |
|------|-------------|--------|
| How Hot is your Hunt Team? | MITRE ATT&CK framework in the form of a heat map to measure Hunt Team effectiveness | @Cyb3rWard0g |
| Host-based Threat Modeling & Indicator Design | Methodology for threat modeling and design of defensive indicators | @jaredatkinson |
| Hunting in Memory | Low noise approach to hunting for adversaries hiding in memory | @dez_ |
| Hunting For In-Memory .NET Attacks | Investigation of adversaries using .NET-based in-memory techniques to evade detection | @dez_ |
| Building Operational Threat Hunting Models | 5 Threat Hunting Models for framing a threat hunting program | @kathayra |
| How to Use Windows API Knowledge to Be a Better Defender | Using Windows API knowledge to improve event analysis and malware analysis skills | @Bewg12 |
| Thoughts on Host-based Detection Techniques | Three different concepts used to describe detections | @jaredcatkinson |
| What's in a name? TTPs in InfoSec | Explanation of Tactics, Techniques, and Procedures | @robwinchester3 |

Sources: [resources/README.md:34-47]()

## Presentations Collection

The presentations section includes recorded talks, conference presentations, and workshops that demonstrate practical threat hunting techniques, tools, and methodologies.

### Key Presentations

| Session Title | Description | Speaker | Reference Type |
|---------------|-------------|---------|---------------|
| Revoke-Obfuscation: PowerShell Obfuscation Detection (And Evasion) Using Science | Industry research collaboration on PowerShell obfuscation detection | @danielhbohannon & @Lee_Holmes | Video |
| Building A Successful Internal Adversarial Simulation Team | Guidance on creating internal red teams | @carnal0wnage & @indi303 | Video |
| Go to Hunt Then Sleep | Starting points for threat hunting | @DavidJBianco | Slides |
| Advanced Incident Detection and Threat Hunting using Sysmon and Splunk | Sysmon implementation and threat hunting examples | @c_APT_ure | Slides |
| Hunting for Memory-Resident Malware | Detection of .NET-based in-memory techniques | @dez_ | Video |
| Blue Team Keeping Tempo with Offense | Building defensive strategies that favor suppression | @kwm & @subTee | Video |
| Detecting the Elusive. AD Threat Hunting | Active Directory threat hunting techniques | @PyroTek3 | Video |
| Purpose Driven Hunt | Hypothesis generation process to develop hunt operations | @jaredcatkinson & @robwinchester3 | Video |
| Windows Event Logs -- Zero 2 Hero | Analyzing Windows Event Logs and WMI tracing logs | @neu5ron & @acalarch | Video |
| Tracing Adversaries: Detecting Attacks with ETW | Using Event Tracing for Windows for detection | @_mhastings_ & @davehull | Video |

Sources: [resources/README.md:48-61]()

## Integration with Threat Hunting Process

```mermaid
flowchart TD
    subgraph "Learning Phase"
        BP["Blog Posts"]
        PR["Presentations"]
        PA["Papers"]
    end

    subgraph "Hunt Preparation"
        HYP["Hypothesis Generation"]
        DM["Data Collection/Modeling"]
        TM["Threat Modeling"]
    end

    subgraph "Hunt Execution"
        GH["Guided Hunts"]
        IN["Interactive Notebooks"]
        DS["Security Datasets"]
    end

    BP --> |"informs"| HYP
    PR --> |"demonstrates"| TM
    PA --> |"supports"| DM
    
    HYP --> GH
    TM --> GH
    DM --> DS
    GH --> |"executes"| IN
    DS --> |"provides data for"| IN
```

Blog posts and presentations integrate with the threat hunting process by informing hypothesis generation, demonstrating threat modeling approaches, and supporting data collection and analysis methodologies. They serve as bridges between theoretical knowledge and practical hunting techniques.

Sources: [resources/README.md:34-61](), [README.md:14-20]()

## MITRE ATT&CK Integration

```mermaid
flowchart LR
    subgraph "External Knowledge"
        BP["Blog Posts"]
        PR["Presentations"]
    end

    subgraph "MITRE ATT&CK Framework"
        direction TB
        TA["Tactics"]
        TE["Techniques"]
        PR["Procedures"]
    end

    subgraph "ThreatHunter-Playbook"
        direction TB
        AN["Analytics"]
        DL["Detection Logic"]
        HN["Hunt Notebooks"]
    end

    BP --> |"references"| TA
    BP --> |"explains"| TE
    PR --> |"demonstrates"| PR
    
    TA --> |"categorizes"| AN
    TE --> |"informs"| DL
    PR --> |"implemented in"| HN
```

Blog posts and presentations frequently reference the MITRE ATT&CK framework, providing explanations of tactics and techniques that inform the development of detection logic and analytics within the ThreatHunter-Playbook. They help translate the framework's concepts into practical hunting approaches.

Sources: [resources/README.md:39](), [README.md:11]()

## Contributing New Resources

The ThreatHunter-Playbook welcomes contributions of high-quality blog posts and presentations. Resources are evaluated based on their relevance to threat hunting, technical depth, and practical applicability.

### Contribution Process

1. Identify a blog post or presentation that provides valuable threat hunting insights
2. Submit a pull request adding the resource to the appropriate section in `resources/README.md`
3. Include all required metadata (Name/Title, Description, Author/Speaker, Reference link)
4. Ensure the resource aligns with the project's goals of sharing detection logic and adversary tradecraft

Sources: [resources/README.md:1-7](), [README.md:24-32]()

## Usage Guidelines

### How to Use Blog Posts and Presentations

1. **Knowledge Acquisition**: Use blog posts and presentations to understand threat hunting methodologies and approaches
2. **Technique Enhancement**: Apply techniques described in resources to enhance your own hunting capabilities
3. **Tool Discovery**: Identify and evaluate tools and frameworks mentioned in presentations
4. **Hypothesis Generation**: Use blog post concepts to develop hypotheses for hunting campaigns
5. **Communication Reference**: Reference these materials when communicating findings or approaches with your security team

Sources: [resources/README.md:2-6](), [README.md:15-18]()

## Related Resources

For additional resources, see:

* [Tools and Frameworks](#5.1) for threat hunting tools mentioned in blog posts and presentations
* [Papers and Research](#5.2) for academic and research papers on threat hunting
* [Knowledge Library](#3.1) for foundational security concepts
* [Contributing to the Playbook](#6) for guidelines on contributing new resources

Sources: [resources/README.md:9-33]()

---

# Page: Contributing to the Playbook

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