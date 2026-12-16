<!-- source: DeepWiki mcp.deepwiki.com · repo OTRF/ThreatHunter-Playbook · page 3 Content Organization · fetched 2026-11-19 -->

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

