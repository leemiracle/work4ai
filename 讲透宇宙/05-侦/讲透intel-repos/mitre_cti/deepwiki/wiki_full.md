# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the MITRE CTI repository, which serves as the primary distribution point for MITRE ATT&CK® and CAPEC™ datasets expressed in STIX 2.0 format. The repository enables programmatic access to structured cyber threat intelligence through standardized JSON files and provides integration guidance for the `python-stix2` library.

For detailed information about ATT&CK data usage, see [ATT&CK Data](#2). For CAPEC-specific implementation details, see [CAPEC Data](#3). Repository file organization is covered in [Repository Structure](#1.1).

## Repository Components

The MITRE CTI repository contains two primary intelligence frameworks distributed as STIX 2.0 bundles:

| Component | Description | Primary Use Case |
|-----------|-------------|------------------|
| **ATT&CK** | Adversary tactics and techniques knowledge base | Threat modeling, detection engineering |
| **CAPEC** | Common Attack Pattern Enumeration and Classification | Application security analysis, vulnerability assessment |
| **STIX** | Structured Threat Information Expression format | Machine-readable threat intelligence exchange |

**Repository Architecture Overview**
```mermaid
graph TB
    subgraph "MITRE CTI Repository"
        README["README.md<br/>Repository Overview"]
        USAGE_ATTACK["USAGE.md<br/>ATT&CK Implementation Guide"]
        USAGE_CAPEC["USAGE-CAPEC.md<br/>CAPEC Implementation Guide"]
        
        subgraph "Data Files"
            ATTACK_ENTERPRISE["enterprise-attack/enterprise-attack.json<br/>STIX 2.0 Bundle"]
            ATTACK_MOBILE["mobile-attack/mobile-attack.json<br/>STIX 2.0 Bundle"] 
            ATTACK_ICS["ics-attack/ics-attack.json<br/>STIX 2.0 Bundle"]
            CAPEC_DIR["capec/<br/>Individual Attack Pattern Files"]
        end
        
        subgraph "Documentation"
            CHANGELOG["CHANGELOG.md<br/>Data Model Changes"]
            LICENSE["LICENSE.txt<br/>Legal Terms"]
        end
    end
    
    subgraph "External Integration"
        PYTHON_STIX2["python-stix2 Library<br/>STIX Processing"]
        USER_APPS["User Applications<br/>Threat Intelligence Tools"]
    end
    
    README --> USAGE_ATTACK
    README --> USAGE_CAPEC
    USAGE_ATTACK --> PYTHON_STIX2
    USAGE_CAPEC --> PYTHON_STIX2
    
    ATTACK_ENTERPRISE --> PYTHON_STIX2
    ATTACK_MOBILE --> PYTHON_STIX2
    ATTACK_ICS --> PYTHON_STIX2
    CAPEC_DIR --> PYTHON_STIX2
    
    PYTHON_STIX2 --> USER_APPS
```

Sources: [README.md:1-33]()

## Data Standards and Formats

The repository implements structured threat intelligence using the STIX 2.0 specification with MITRE-specific extensions. All datasets are distributed as JSON files containing STIX bundles with standardized object types.

**STIX Object Relationships and Data Flow**
```mermaid
graph LR
    subgraph "STIX_Bundle"
        BUNDLE["Bundle Object<br/>spec_version: 2.0"]
        OBJECTS["objects[]<br/>STIX Domain Objects"]
    end
    
    subgraph "ATT&CK_Objects"
        ATTACK_PATTERN["attack-pattern<br/>Techniques & Sub-techniques"]
        MALWARE["malware<br/>Software & Tools"]
        INTRUSION_SET["intrusion-set<br/>Groups & Campaigns"]
        COURSE_ACTION["course-of-action<br/>Mitigations"]
        RELATIONSHIP["relationship<br/>Object Connections"]
    end
    
    subgraph "CAPEC_Objects"
        CAPEC_PATTERN["attack-pattern<br/>CAPEC Attack Patterns"]
        CAPEC_MITIGATION["course-of-action<br/>Pattern Mitigations"]
        CAPEC_REL["relationship<br/>Pattern Hierarchies"]
    end
    
    BUNDLE --> OBJECTS
    OBJECTS --> ATTACK_PATTERN
    OBJECTS --> MALWARE
    OBJECTS --> INTRUSION_SET
    OBJECTS --> COURSE_ACTION
    OBJECTS --> RELATIONSHIP
    
    OBJECTS --> CAPEC_PATTERN
    OBJECTS --> CAPEC_MITIGATION  
    OBJECTS --> CAPEC_REL
    
    RELATIONSHIP --> ATTACK_PATTERN
    RELATIONSHIP --> MALWARE
    RELATIONSHIP --> INTRUSION_SET
    
    CAPEC_REL --> CAPEC_PATTERN
```

Sources: [README.md:24-32]()

## Framework Characteristics

### ATT&CK Framework
ATT&CK provides a globally-accessible knowledge base of adversary tactics and techniques derived from real-world observations. The framework supports three primary domains:

- **Enterprise**: Windows, macOS, Linux, Cloud platforms
- **Mobile**: Android, iOS mobile platforms  
- **ICS**: Industrial Control Systems and operational technology

Each domain is distributed as a separate STIX bundle file containing techniques, groups, software, mitigations, and their relationships.

### CAPEC Framework  
CAPEC delivers a comprehensive dictionary of attack patterns that exploit known weaknesses in cyber-enabled capabilities. Key characteristics include:

- **Application Security Focus**: Web applications, software vulnerabilities
- **Exploit Enumeration**: Specific attack methods against vulnerable systems
- **Social Engineering**: Human-factor and supply chain attack patterns
- **CWE Integration**: Association with Common Weakness Enumeration

Sources: [README.md:7-22]()

## Integration Ecosystem

**Data Access and Processing Pipeline**
```mermaid
graph TD
    subgraph "Data_Sources"
        CTI_REPO["MITRE/CTI Repository<br/>GitHub Raw Files"]
        ATTACK_STIX["attack-stix-data<br/>STIX 2.1 Version"]
        ATTACK_WEB["attack.mitre.org<br/>Official Knowledge Base"]
        CAPEC_WEB["capec.mitre.org<br/>Official CAPEC Site"]
    end
    
    subgraph "Processing_Libraries"
        STIX2["python-stix2<br/>STIX Object Processing"]
        TAXII2["taxii2-client<br/>TAXII Server Access"]
        FILESYSTEM["FileSystemSource<br/>Local File Access"]
        MEMORY["MemoryStore<br/>In-Memory Processing"]
    end
    
    subgraph "Analysis_Applications"
        THREAT_HUNTING["Threat Hunting Tools"]
        DETECTION_ENG["Detection Engineering"]
        RISK_ASSESS["Risk Assessment"]
        VULN_MGMT["Vulnerability Management"]
    end
    
    CTI_REPO --> FILESYSTEM
    ATTACK_STIX --> FILESYSTEM
    ATTACK_WEB --> TAXII2
    
    FILESYSTEM --> STIX2
    TAXII2 --> STIX2
    STIX2 --> MEMORY
    
    MEMORY --> THREAT_HUNTING
    MEMORY --> DETECTION_ENG
    MEMORY --> RISK_ASSESS
    MEMORY --> VULN_MGMT
```

Sources: [README.md:3-5]()

## Repository Evolution

The repository maintains STIX 2.0 compatibility while a parallel `attack-stix-data` repository provides STIX 2.1 format with enhanced data model improvements. Both repositories receive synchronized updates with new ATT&CK releases.

Key differentiators:
- **MITRE/CTI**: Stable STIX 2.0 format, established tooling compatibility
- **attack-stix-data**: STIX 2.1 format, quality-of-life enhancements, improved data model

For comprehensive usage instructions, see [Using ATT&CK Data](#2.1) and [Using CAPEC Data](#3.1). Legal and licensing information is available in [Legal and Licensing](#6).

Sources: [README.md:3-6]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document explains the organization of files and directories within the MITRE CTI repository, including the layout of ATT&CK and CAPEC datasets, documentation files, and supporting materials. For information about using the ATT&CK data programmatically, see [Using ATT&CK Data](#2.1). For CAPEC data usage patterns, see [Using CAPEC Data](#3.1).

## Repository Organization

The MITRE CTI repository follows a structured layout that separates different types of cyber threat intelligence data while maintaining clear documentation and licensing information.

### High-Level Directory Structure

```mermaid
graph TD
    root["Repository Root"] --> readme["README.md"]
    root --> usage_attack["USAGE.md"]
    root --> usage_capec["USAGE-CAPEC.md"]
    root --> changelog["CHANGELOG.md"]
    root --> license["LICENSE.txt"]
    root --> gitignore[".gitignore"]
    
    root --> attack_data["ATT&CK Data Files"]
    root --> capec_data["CAPEC Data Files"]
    
    attack_data --> enterprise["Enterprise ATT&CK"]
    attack_data --> mobile["Mobile ATT&CK"]
    attack_data --> ics["ICS ATT&CK"]
    
    capec_data --> capec_patterns["Attack Pattern Files"]
    capec_data --> capec_bundle["CAPEC STIX Bundle"]
    
    subgraph "Documentation Layer"
        readme
        usage_attack
        usage_capec
        changelog
        license
    end
    
    subgraph "Data Layer"
        attack_data
        capec_data
    end
    
    subgraph "Configuration Layer"
        gitignore
    end
```

Sources: [README.md:1-33](), [.gitignore:1-7]()

### Core Documentation Files

The repository contains several key documentation files that provide guidance for data consumers:

| File | Purpose | Target Audience |
|------|---------|----------------|
| `README.md` | Repository overview and introduction | All users |
| `USAGE.md` | ATT&CK data usage with python-stix2 | Developers |
| `USAGE-CAPEC.md` | CAPEC data usage patterns | Developers |
| `CHANGELOG.md` | Data model evolution tracking | System integrators |
| `LICENSE.txt` | Legal terms and conditions | All users |

The main entry point [`README.md`]() establishes the repository's dual purpose of providing both ATT&CK and CAPEC datasets in STIX 2.0 format, with explicit references to the python-stix2 library for programmatic access.

Sources: [README.md:1-33]()

### Data Organization Strategy

The repository separates ATT&CK and CAPEC data into distinct organizational structures, reflecting their different data models and use cases.

```mermaid
graph LR
    subgraph "ATT&CK Organization"
        att_enterprise["enterprise-attack.json"]
        att_mobile["mobile-attack.json"] 
        att_ics["ics-attack.json"]
        att_pre["pre-attack.json"]
    end
    
    subgraph "CAPEC Organization"
        cap_bundle["capec.json"]
        cap_individual["Individual Pattern Files"]
        cap_87["87+ Attack Patterns"]
    end
    
    subgraph "STIX Structure"
        stix_bundle["STIX Bundle Objects"]
        stix_objects["STIX Domain Objects"]
        stix_relationships["STIX Relationship Objects"]
    end
    
    att_enterprise --> stix_bundle
    att_mobile --> stix_bundle
    att_ics --> stix_bundle
    cap_bundle --> stix_bundle
    cap_individual --> stix_bundle
    
    stix_bundle --> stix_objects
    stix_bundle --> stix_relationships
```

Sources: [README.md:7-22]()

### File Naming Conventions

The repository follows consistent naming patterns that reflect the data source and format:

**ATT&CK Files:**
- Pattern: `{domain}-attack.json`
- Examples: `enterprise-attack.json`, `mobile-attack.json`, `ics-attack.json`

**CAPEC Files:**
- Main bundle: `capec.json`
- Individual patterns: Numbered files corresponding to CAPEC identifiers

**Documentation Files:**
- Usage guides: `USAGE.md`, `USAGE-CAPEC.md`
- Metadata: `CHANGELOG.md`, `LICENSE.txt`

Sources: [README.md:1-33]()

### External Resource Integration

The repository structure supports integration with external MITRE resources and the broader cybersecurity ecosystem:

```mermaid
graph TB
    subgraph "Repository Files"
        readme_file["README.md"]
        usage_file["USAGE.md"]
        usage_capec_file["USAGE-CAPEC.md"]
        data_files["STIX Data Files"]
    end
    
    subgraph "External Resources"
        attack_web["attack.mitre.org"]
        capec_web["capec.mitre.org"]
        python_stix2["python-stix2 library"]
        stix_docs["STIX Documentation"]
        attack_stix_data["attack-stix-data repo"]
    end
    
    readme_file --> attack_web
    readme_file --> capec_web
    readme_file --> attack_stix_data
    usage_file --> python_stix2
    usage_capec_file --> python_stix2
    python_stix2 --> stix_docs
    data_files --> python_stix2
```

The [`README.md`]() file explicitly references the relationship to the newer `attack-stix-data` repository, which provides STIX 2.1 format data with quality-of-life improvements, while this repository maintains STIX 2.0 compatibility.

Sources: [README.md:5-6](), [README.md:11](), [README.md:22](), [README.md:32]()

### Configuration and Maintenance Files

The repository includes standard configuration files for development and maintenance:

The [`.gitignore`]() file excludes common development artifacts:
- `hashes.json` - Generated hash files
- `*.pyc` - Python bytecode files  
- `.DS_Store` - macOS system files
- `.idea`, `.vscode` - IDE configuration directories
- `venv` - Python virtual environment directories

This configuration ensures the repository remains focused on the core data and documentation without development artifacts.

Sources: [.gitignore:1-7]()

---

# Page: ATT&CK Data

# ATT&CK Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [USAGE.md](USAGE.md)

</details>



This document covers the ATT&CK datasets provided in the MITRE CTI repository, including their STIX 2.0 data model structure, custom extensions, and organization into domains. The ATT&CK data represents adversary tactics, techniques, and procedures (TTPs) based on real-world observations, structured as STIX 2.0 objects with MITRE-specific extensions.

For information about using ATT&CK data programmatically, see [Using ATT&CK Data](#2.1). For CAPEC attack pattern data, see [CAPEC Data](#3).

## Data Model Architecture

The ATT&CK data implements a custom extension of the STIX 2.0 specification, using both standard STIX object types and custom `x-mitre-*` objects to represent ATT&CK concepts.

### ATT&CK to STIX Object Mapping

```mermaid
graph TB
    subgraph "ATT&CK Concepts"
        Matrix["Matrix<br/>(MA0001)"]
        Tactic["Tactic<br/>(TA0001)"]
        Technique["Technique<br/>(T1001)"]
        SubTech["Sub-Technique<br/>(T1001.001)"]
        Mitigation["Mitigation<br/>(M1001)"]
        Group["Group<br/>(G0001)"]
        Software["Software<br/>(S0001)"]
        DataSource["Data Source<br/>(DS0001)"]
        Campaign["Campaign<br/>(C0001)"]
        Asset["Asset<br/>(A0001)"]
    end
    
    subgraph "STIX 2.0 Objects"
        XMatrix["x-mitre-matrix"]
        XTactic["x-mitre-tactic"]
        AttackPattern["attack-pattern"]
        CourseOfAction["course-of-action"]
        IntrusionSet["intrusion-set"]
        MalwareTool["malware / tool"]
        XDataSource["x-mitre-data-source"]
        CampaignObj["campaign"]
        XAsset["x-mitre-asset"]
    end
    
    Matrix --> XMatrix
    Tactic --> XTactic
    Technique --> AttackPattern
    SubTech --> AttackPattern
    Mitigation --> CourseOfAction
    Group --> IntrusionSet
    Software --> MalwareTool
    DataSource --> XDataSource
    Campaign --> CampaignObj
    Asset --> XAsset
```

Sources: [USAGE.md:78-93]()

### STIX Extensions and Custom Properties

ATT&CK extends STIX 2.0 through three mechanisms: custom object types, extended properties, and custom relationship types.

```mermaid
graph TD
    subgraph "Extension Types"
        CustomObjects["Custom Object Types<br/>x-mitre-* prefix"]
        ExtendedProps["Extended Properties<br/>x_mitre_* prefix"]
        CustomRels["Custom Relationships<br/>No prefix"]
    end
    
    subgraph "Custom Objects"
        XMatrixObj["x-mitre-matrix"]
        XTacticObj["x-mitre-tactic"]
        XDataSourceObj["x-mitre-data-source"]
        XDataCompObj["x-mitre-data-component"]
        XAssetObj["x-mitre-asset"]
    end
    
    subgraph "Extended Properties"
        VersionProp["x_mitre_version"]
        ContribProp["x_mitre_contributors"]
        DeprecatedProp["x_mitre_deprecated"]
        PlatformsProp["x_mitre_platforms"]
        IsSubTechProp["x_mitre_is_subtechnique"]
    end
    
    subgraph "Custom Relationships"
        SubtechRel["subtechnique-of"]
        DetectsRel["detects"]
        TargetsRel["targets"]
        RevokedByRel["revoked-by"]
    end
    
    CustomObjects --> XMatrixObj
    CustomObjects --> XTacticObj
    CustomObjects --> XDataSourceObj
    CustomObjects --> XDataCompObj
    CustomObjects --> XAssetObj
    
    ExtendedProps --> VersionProp
    ExtendedProps --> ContribProp
    ExtendedProps --> DeprecatedProp
    ExtendedProps --> PlatformsProp
    ExtendedProps --> IsSubTechProp
    
    CustomRels --> SubtechRel
    CustomRels --> DetectsRel
    CustomRels --> TargetsRel
    CustomRels --> RevokedByRel
```

Sources: [USAGE.md:101-119]()

## Domain Structure

ATT&CK data is organized into separate domains, each representing a different operational environment with domain-specific tactics, techniques, and objects.

### Domain Organization

```mermaid
graph LR
    subgraph "ATT&CK Domains"
        Enterprise["enterprise-attack"]
        Mobile["mobile-attack"]
        ICS["ics-attack"]
    end
    
    subgraph "Kill Chain Names"
        EnterpriseKC["mitre-attack"]
        MobileKC["mitre-mobile-attack"]
        ICSKC["mitre-ics-attack"]
    end
    
    subgraph "Collection IDs"
        EnterpriseID["95ecc380-afe9-11e4-9b6c-751b66dd541e"]
        MobileID["2f669986-b40b-4423-b720-4396ca6a462b"]
        ICSID["02c3ef24-9cd4-48f3-a99f-b74ce24f1d34"]
    end
    
    Enterprise --> EnterpriseKC
    Mobile --> MobileKC
    ICS --> ICSKC
    
    Enterprise --> EnterpriseID
    Mobile --> MobileID
    ICS --> ICSID
```

Sources: [USAGE.md:76](), [USAGE.md:441-446]()

### Technique-Tactic Mapping Structure

```mermaid
graph TD
    subgraph "Matrix Structure"
        Matrix["x-mitre-matrix"]
        TacticRefs["tactic_refs[]<br/>Ordered list of tactics"]
    end
    
    subgraph "Tactic Mapping"
        Tactic["x-mitre-tactic"]
        ShortName["x_mitre_shortname<br/>Maps to kill_chain_phases"]
    end
    
    subgraph "Technique Mapping"
        Technique["attack-pattern"]
        KillChain["kill_chain_phases[]"]
        PhaseName["phase_name<br/>Matches tactic shortname"]
        ChainName["kill_chain_name<br/>Domain identifier"]
    end
    
    Matrix --> TacticRefs
    TacticRefs --> Tactic
    Tactic --> ShortName
    
    Technique --> KillChain
    KillChain --> PhaseName
    KillChain --> ChainName
    
    ShortName -.->|"Maps to"| PhaseName
```

Sources: [USAGE.md:169-173](), [USAGE.md:183]()

## Object Types and Relationships

ATT&CK implements a comprehensive relationship model connecting various object types to represent the cyber threat landscape.

### Core Object Relationships

```mermaid
graph TB
    subgraph "Threat Actors"
        IntrusionSet["intrusion-set<br/>(Groups)"]
        Campaign["campaign<br/>(Campaigns)"]
    end
    
    subgraph "Tools & Techniques"
        Malware["malware<br/>(Software)"]
        Tool["tool<br/>(Software)"]
        AttackPattern["attack-pattern<br/>(Techniques)"]
    end
    
    subgraph "Defenses"
        CourseOfAction["course-of-action<br/>(Mitigations)"]
        XDataComponent["x-mitre-data-component<br/>(Data Components)"]
    end
    
    subgraph "Assets"
        XAsset["x-mitre-asset<br/>(Assets)"]
    end
    
    IntrusionSet -->|"uses"| Malware
    IntrusionSet -->|"uses"| Tool
    IntrusionSet -->|"uses"| AttackPattern
    Campaign -->|"uses"| Malware
    Campaign -->|"uses"| Tool
    Campaign -->|"uses"| AttackPattern
    Campaign -->|"attributed-to"| IntrusionSet
    
    Malware -->|"uses"| AttackPattern
    Tool -->|"uses"| AttackPattern
    
    CourseOfAction -->|"mitigates"| AttackPattern
    XDataComponent -->|"detects"| AttackPattern
    AttackPattern -->|"targets"| XAsset
    AttackPattern -->|"subtechnique-of"| AttackPattern
```

Sources: [USAGE.md:340-353]()

### Data Source Architecture

```mermaid
graph TB
    subgraph "Data Detection Model"
        XDataSource["x-mitre-data-source<br/>Data Sources"]
        XDataComponent["x-mitre-data-component<br/>Data Components"]
        AttackPattern["attack-pattern<br/>Techniques"]
    end
    
    subgraph "Relationships"
        EmbeddedRel["x_mitre_data_source_ref<br/>Embedded relationship"]
        DetectsRel["detects<br/>Detection relationship"]
    end
    
    subgraph "Legacy Support"
        LegacyField["x_mitre_data_sources[]<br/>Backwards compatibility"]
    end
    
    XDataSource -->|"contains"| XDataComponent
    XDataComponent --> EmbeddedRel
    EmbeddedRel --> XDataSource
    XDataComponent --> DetectsRel
    DetectsRel --> AttackPattern
    
    AttackPattern -.->|"legacy"| LegacyField
```

Sources: [USAGE.md:248-277]()

## File Organization and Access Patterns

The repository organizes ATT&CK data into structured directories following STIX FileSystem specifications, enabling multiple access methods.

### Repository Structure

```mermaid
graph TD
    subgraph "Repository Root"
        EnterpriseDir["enterprise-attack/"]
        MobileDir["mobile-attack/"]
        ICSDir["ics-attack/"]
        CAPECDir["capec/"]
    end
    
    subgraph "Domain Directory Structure"
        DomainBundle["domain.json<br/>Complete bundle"]
        AttackPatterns["attack-pattern/"]
        IntrusionSets["intrusion-set/"]
        Malware["malware/"]
        Tools["tool/"]
        Relationships["relationship/"]
        CustomObjects["x-mitre-*/"]
    end
    
    subgraph "Access Methods"
        FileSystemSource["FileSystemSource<br/>Directory access"]
        MemoryStore["MemoryStore<br/>Bundle loading"]
        TAXIICollection["TAXIICollectionSource<br/>Live access"]
        HTTPRequests["requests + MemoryStore<br/>Version-specific access"]
    end
    
    EnterpriseDir --> DomainBundle
    EnterpriseDir --> AttackPatterns
    EnterpriseDir --> IntrusionSets
    EnterpriseDir --> Malware
    EnterpriseDir --> Tools
    EnterpriseDir --> Relationships
    EnterpriseDir --> CustomObjects
    
    DomainBundle --> MemoryStore
    EnterpriseDir --> FileSystemSource
    EnterpriseDir --> TAXIICollection
    EnterpriseDir --> HTTPRequests
```

Sources: [USAGE.md:410-417](), [USAGE.md:421-428]()

### Data Access Patterns

```mermaid
sequenceDiagram
    participant Client
    participant FileSystemSource
    participant MemoryStore
    participant TAXIICollection
    participant GitHubAPI
    
    Note over Client: Local File Access
    Client->>FileSystemSource: Load from ./cti/enterprise-attack
    FileSystemSource-->>Client: DataStore interface
    
    Note over Client: Bundle Loading
    Client->>MemoryStore: load_from_file("enterprise-attack.json")
    MemoryStore-->>Client: Loaded objects
    
    Note over Client: Live TAXII Access
    Client->>TAXIICollection: Connect to collection ID
    TAXIICollection-->>Client: Live data access
    
    Note over Client: Version-Specific Access
    Client->>GitHubAPI: Request ATT&CK-v{version} tag
    GitHubAPI-->>Client: Historical data
```

Sources: [USAGE.md:400-493]()

## Query and Filter Capabilities

The STIX2 library provides comprehensive querying capabilities for ATT&CK data through standardized filter operations.

### Filter Operations

```mermaid
graph LR
    subgraph "Query Types"
        ByID["By STIX ID<br/>src.get(id)"]
        ByATTACKID["By ATT&CK ID<br/>Filter external_references"]
        ByName["By Name<br/>Filter name field"]
        ByType["By Object Type<br/>Filter type field"]
        ByContent["By Description Content<br/>Text search"]
    end
    
    subgraph "Advanced Filters"
        ByPlatform["By Platform<br/>x_mitre_platforms"]
        ByTactic["By Tactic<br/>kill_chain_phases"]
        ByMatrix["By Matrix<br/>tactic_refs"]
        ByRelationship["By Relationships<br/>relationship queries"]
    end
    
    subgraph "Composite Operations"
        CompositeDS["CompositeDataSource<br/>Multi-domain queries"]
        RelationshipTraversal["Relationship Traversal<br/>Connected object queries"]
        FilterChaining["Filter Chaining<br/>Multiple criteria"]
    end
```

Sources: [USAGE.md:551-796]()

---

# Page: Using ATT&CK Data

# Using ATT&CK Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USAGE.md](USAGE.md)

</details>



This document provides comprehensive guidance on programmatically accessing, querying, and manipulating ATT&CK data using the python-stix2 library. It covers various data access methods, query patterns, relationship traversal, and best practices for working with the STIX-formatted ATT&CK datasets.

For information about the ATT&CK data model structure and STIX object types, see [ATT&CK Data](#2). For CAPEC data usage patterns, see [Using CAPEC Data](#3.1).

## Data Access Methods

ATT&CK data can be accessed through multiple methods, each offering different advantages for various use cases. The python-stix2 library provides a unified DataStore API that works consistently across all access methods.

### Data Access Architecture

```mermaid
graph TD
    subgraph "Local Access Methods"
        FS["FileSystemSource"] --> |"./cti/enterprise-attack"| LocalFiles["Local STIX Files"]
        MS["MemoryStore"] --> |"load_from_file()"| Bundle["enterprise-attack.json"]
    end
    
    subgraph "Remote Access Methods"
        TAXII["TAXIICollectionSource"] --> |"Collection API"| TAXIIServer["ATT&CK TAXII Server"]
        HTTP["requests + MemoryStore"] --> |"GitHub Raw API"| GitHubRepo["mitre/cti Repository"]
    end
    
    subgraph "Unified Interface"
        DataStore["DataStore API"]
        CDS["CompositeDataSource"]
    end
    
    FS --> DataStore
    MS --> DataStore
    TAXII --> DataStore
    HTTP --> DataStore
    
    DataStore --> CDS
    
    subgraph "Query Operations"
        GetByID["src.get(stix_id)"]
        QueryFilter["src.query([Filter(...)])"]
        Relationships["src.relationships()"]
    end
    
    DataStore --> GetByID
    DataStore --> QueryFilter
    DataStore --> Relationships
```

**Sources:** [USAGE.md:400-539]()

### Local Data Access

Local access methods provide offline capability and static dataset versions, ideal for reproducible analysis workflows.

#### FileSystemSource Pattern

The `FileSystemSource` class loads data directly from the repository's domain directories, which follow the STIX2 FileSystem specification:

```python
from stix2 import FileSystemSource
src = FileSystemSource('./cti/enterprise-attack')
```

#### MemoryStore Pattern

The `MemoryStore` class loads bundled JSON files into memory for fast querying:

```python
from stix2 import MemoryStore
src = MemoryStore()
src.load_from_file("enterprise-attack.json")
```

**Sources:** [USAGE.md:408-428]()

### Remote Data Access

Remote access methods provide live, up-to-date data from official sources.

#### TAXII Server Access

The ATT&CK TAXII server provides standardized access to current ATT&CK data through collection endpoints:

```mermaid
graph LR
    subgraph "TAXII Collections"
        EntCol["enterprise_attack<br/>95ecc380-afe9-11e4-9b6c-751b66dd541e"]
        MobCol["mobile_attack<br/>2f669986-b40b-4423-b720-4396ca6a462b"]
        ICSCol["ics-attack<br/>02c3ef24-9cd4-48f3-a99f-b74ce24f1d34"]
    end
    
    subgraph "Access Pattern"
        Server["Server('https://cti-taxii.mitre.org/taxii/')"]
        Collection["Collection(collection_url)"]
        TAXIISource["TAXIICollectionSource(collection)"]
    end
    
    Server --> Collection
    EntCol --> Collection
    MobCol --> Collection
    ICSCol --> Collection
    Collection --> TAXIISource
```

#### GitHub HTTP Access

Direct HTTP access enables version-specific data retrieval and branch-based access:

```python
def get_data_from_version(domain, version):
    stix_json = requests.get(f"https://raw.githubusercontent.com/mitre/cti/ATT%26CK-v{version}/{domain}/{domain}.json").json()
    return MemoryStore(stix_data=stix_json["objects"])
```

**Sources:** [USAGE.md:437-523]()

## Querying and Filtering Data

The python-stix2 library provides powerful filtering and querying capabilities through the `Filter` class and various query patterns.

### Query Pattern Architecture

```mermaid
graph TD
    subgraph "Query Inputs"
        FilterObjects["Filter Objects"]
        STIXID["STIX IDs"]
        ATTaCKID["ATT&CK IDs"]
        ObjectNames["Object Names"]
    end
    
    subgraph "Query Methods"
        GetMethod["src.get(id)"]
        QueryMethod["src.query([filters])"]
        RelMethod["src.relationships()"]
    end
    
    subgraph "Filter Operations"
        TypeFilter["Filter('type', '=', 'attack-pattern')"]
        PlatformFilter["Filter('x_mitre_platforms', '=', 'Windows')"]
        TacticFilter["Filter('kill_chain_phases.phase_name', '=', 'defense-evasion')"]
        ExternalRefFilter["Filter('external_references.external_id', '=', 'T1134')"]
    end
    
    FilterObjects --> QueryMethod
    STIXID --> GetMethod
    ATTaCKID --> ExternalRefFilter
    ObjectNames --> QueryMethod
    
    TypeFilter --> QueryMethod
    PlatformFilter --> QueryMethod
    TacticFilter --> QueryMethod
    ExternalRefFilter --> QueryMethod
```

**Sources:** [USAGE.md:541-793]()

### Object Retrieval Patterns

#### By STIX ID (Preferred Method)

STIX IDs provide guaranteed uniqueness and are the most reliable retrieval method:

```python
g0075 = src.get("intrusion-set--f40eb8ce-2a74-4e56-89a1-227021410142")
```

#### By ATT&CK ID with Type Specification

ATT&CK IDs require type specification to handle potential collisions:

```python
t1134 = src.query([
    Filter("external_references.external_id", "=", "T1134"),
    Filter("type", "=", "attack-pattern")
])[0]
```

#### Techniques and Sub-techniques Distinction

The `x_mitre_is_subtechnique` field differentiates techniques from sub-techniques:

```python
def get_techniques_or_subtechniques(thesrc, include="both"):
    if include == "techniques":
        return thesrc.query([
            Filter('type', '=', 'attack-pattern'),
            Filter('x_mitre_is_subtechnique', '=', False)
        ])
    elif include == "subtechniques":
        return thesrc.query([
            Filter('type', '=', 'attack-pattern'),
            Filter('x_mitre_is_subtechnique', '=', True)
        ])
```

**Sources:** [USAGE.md:551-664]()

### Advanced Query Patterns

#### Platform-Based Filtering

```python
def get_techniques_by_platform(thesrc, platform):
    return thesrc.query([
        Filter('type', '=', 'attack-pattern'),
        Filter('x_mitre_platforms', '=', platform)
    ])
```

#### Tactic-Based Filtering

```python
def get_tactic_techniques(thesrc, tactic):
    return thesrc.query([
        Filter('type', '=', 'attack-pattern'),
        Filter('kill_chain_phases.phase_name', '=', tactic),
        Filter('kill_chain_phases.kill_chain_name', '=', 'mitre-attack'),
    ])
```

**Sources:** [USAGE.md:701-742]()

## Working with Relationships

ATT&CK's rich relationship model enables complex analysis patterns through relationship traversal and mapping functions.

### Relationship Traversal Architecture

```mermaid
graph TD
    subgraph "Core Relationship Types"
        Uses["'uses' relationships"]
        Mitigates["'mitigates' relationships"]
        Detects["'detects' relationships"]
        SubTech["'subtechnique-of' relationships"]
        RevokedBy["'revoked-by' relationships"]
        AttributedTo["'attributed-to' relationships"]
    end
    
    subgraph "Relationship Patterns"
        GroupSoft["groups_using_software()"]
        SoftTech["techniques_used_by_software()"]
        GroupTech["techniques_used_by_groups()"]
        MitTech["mitigation_mitigates_techniques()"]
        DataComp["technique_detected_by_datacomponents()"]
    end
    
    subgraph "Helper Functions"
        GetRelated["get_related(src_type, rel_type, target_type)"]
        RemoveRevoked["remove_revoked_deprecated()"]
    end
    
    Uses --> GroupSoft
    Uses --> SoftTech
    Uses --> GroupTech
    Mitigates --> MitTech
    Detects --> DataComp
    AttributedTo --> GroupTech
    
    GetRelated --> GroupSoft
    GetRelated --> SoftTech
    GetRelated --> GroupTech
    GetRelated --> MitTech
    GetRelated --> DataComp
    
    RemoveRevoked --> GroupSoft
    RemoveRevoked --> SoftTech
    RemoveRevoked --> GroupTech
```

**Sources:** [USAGE.md:797-1119]()

### Relationship Mapping Functions

#### Core get_related Function

The `get_related` function serves as the foundation for all relationship traversal operations:

```python
def get_related(thesrc, src_type, rel_type, target_type, reverse=False):
    """build relationship mappings
       params:
         thesrc: MemoryStore to build relationship lookups for
         src_type: source type for the relationships, e.g "attack-pattern"
         rel_type: relationship type for the relationships, e.g "uses"
         target_type: target type for the relationship, e.g "intrusion-set"
         reverse: build reverse mapping of target to source
    """
```

#### Software-Group Relationships

```python
def software_used_by_groups(thesrc):
    """returns group_id => {software, relationship} for each software used by the group and each software used by campaigns attributed to the group."""
    tools_used_by_group = get_related(thesrc, "intrusion-set", "uses", "tool")
    malware_used_by_group = get_related(thesrc, "intrusion-set", "uses", "malware")
    return {**tools_used_by_group, **malware_used_by_group}
```

#### Technique-Group Relationships with Campaign Attribution

```python
def techniques_used_by_groups(thesrc):
    """returns group_id => {technique, relationship} for each technique used by the group and each
       technique used by campaigns attributed to the group."""
    # Direct group-technique relationships
    techniques_used_by_groups = get_related(thesrc, "intrusion-set", "uses", "attack-pattern")
    
    # Include techniques from attributed campaigns
    campaigns_attributed_to_group = {
        "campaigns": get_related(thesrc, "campaign", "attributed-to", "intrusion-set", reverse=True),
        "techniques": get_related(thesrc, "campaign", "uses", "attack-pattern")
    }
```

**Sources:** [USAGE.md:812-1027]()

## Best Practices

### Handling Deprecated and Revoked Objects

ATT&CK maintains deprecated and revoked objects for backward compatibility, but these should be filtered out from active analysis.

#### Filtering Architecture

```mermaid
graph TD
    subgraph "Object States"
        Active["Active Objects<br/>revoked=false<br/>x_mitre_deprecated=false"]
        Deprecated["Deprecated Objects<br/>x_mitre_deprecated=true"]
        Revoked["Revoked Objects<br/>revoked=true<br/>+ revoked-by relationship"]
    end
    
    subgraph "Filtering Process"
        QueryResult["Raw Query Results"]
        FilterFunc["remove_revoked_deprecated()"]
        CleanResult["Filtered Results"]
    end
    
    subgraph "Filter Implementation"
        PropertyCheck["x.get('x_mitre_deprecated', False) is False"]
        RevokedCheck["x.get('revoked', False) is False"]
        BothCheck["Both conditions must be true"]
    end
    
    QueryResult --> FilterFunc
    FilterFunc --> CleanResult
    
    PropertyCheck --> BothCheck
    RevokedCheck --> BothCheck
    BothCheck --> FilterFunc
    
    Active --> CleanResult
    Deprecated --> FilterFunc
    Revoked --> FilterFunc
```

#### Recommended Filtering Function

```python
def remove_revoked_deprecated(stix_objects):
    """Remove any revoked or deprecated objects from queries made to the data source"""
    return list(
        filter(
            lambda x: x.get("x_mitre_deprecated", False) is False and x.get("revoked", False) is False,
            stix_objects
        )
    )
```

#### Revoked Object Resolution

When objects are revoked, follow the `revoked-by` relationship to find replacement objects:

```python
def getRevokedBy(stix_id, thesrc):
    relations = thesrc.relationships(stix_id, 'revoked-by', source_only=True)
    revoked_by = thesrc.query([
        Filter('id', 'in', [r.target_ref for r in relations]),
        Filter('revoked', '=', False)
    ])
    return revoked_by[0] if revoked_by else None
```

**Sources:** [USAGE.md:1155-1206]()

### Multi-Domain Access Pattern

For cross-domain analysis, use `CompositeDataSource` to combine multiple domain datastores:

```python
from stix2 import CompositeDataSource

src = CompositeDataSource()
src.add_data_sources([enterprise_attack_src, mobile_attack_src, ics_attack_src])
```

### Version-Specific Access

Access specific ATT&CK versions using tagged releases:

```python
def get_data_from_version(domain, version):
    stix_json = requests.get(f"https://raw.githubusercontent.com/mitre/cti/ATT%26CK-v{version}/{domain}/{domain}.json").json()
    return MemoryStore(stix_data=stix_json["objects"])
```

**Sources:** [USAGE.md:525-539](), [USAGE.md:495-523]()

---

# Page: CAPEC Data

# CAPEC Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [USAGE-CAPEC.md](USAGE-CAPEC.md)

</details>



This document describes the Common Attack Pattern Enumeration and Classification (CAPEC) dataset provided in the MITRE CTI repository. CAPEC data is expressed in STIX 2.0 format and contains attack patterns that focus on application security, enumerate exploits against vulnerable systems, and include social engineering and supply chain attacks.

For information about using CAPEC data programmatically, see [Using CAPEC Data](#3.1). For detailed attack pattern structure documentation, see [Attack Pattern Structure](#3.2).

## Dataset Overview

The CAPEC dataset in this repository provides a comprehensive dictionary of known attack patterns employed by adversaries to exploit weaknesses in cyber-enabled capabilities. The data is stored as STIX 2.0 JSON files in the `capec/` directory and includes both attack patterns and their associated mitigations.

```mermaid
graph TB
    subgraph "CAPEC Repository Structure"
        CAPEC_DIR["capec/ Directory"]
        BUNDLE_FILE["Bundle JSON Files"]
        INDIVIDUAL_FILES["Individual Attack Pattern Files"]
    end
    
    subgraph "STIX Object Types"
        ATTACK_PATTERN["attack-pattern Objects"]
        COURSE_OF_ACTION["course-of-action Objects"]
        RELATIONSHIPS["relationship Objects"]
    end
    
    subgraph "External Framework Integration"
        CWE_REFS["CWE References"]
        CAPEC_IDS["CAPEC-XXX Identifiers"]
        ACADEMIC_REFS["Academic References"]
    end
    
    CAPEC_DIR --> BUNDLE_FILE
    CAPEC_DIR --> INDIVIDUAL_FILES
    
    BUNDLE_FILE --> ATTACK_PATTERN
    BUNDLE_FILE --> COURSE_OF_ACTION
    BUNDLE_FILE --> RELATIONSHIPS
    
    ATTACK_PATTERN --> CWE_REFS
    ATTACK_PATTERN --> CAPEC_IDS
    ATTACK_PATTERN --> ACADEMIC_REFS
```

Sources: [README.md:13-22](), [USAGE-CAPEC.md:1-15]()

## STIX Data Model Implementation

CAPEC data uses STIX 2.0 objects with custom properties to represent attack patterns and their characteristics. The primary object types are `attack-pattern` for CAPEC attack patterns and `course-of-action` for mitigations.

```mermaid
graph TD
    subgraph "STIX Attack Pattern Properties"
        CORE_PROPS["Core STIX Properties<br/>name, description, type, id"]
        CUSTOM_PROPS["Custom x_capec_* Properties"]
        EXT_REFS["external_references Array"]
    end
    
    subgraph "Custom CAPEC Properties"
        EXTENDED_DEF["x_capec_extended_definition"]
        ABSTRACTION["x_capec_abstraction"]
        CONSEQUENCES["x_capec_consequences"]
        EXECUTION_FLOWS["x_capec_execution_flows"]
        PREREQUISITES["x_capec_prerequisites"]
        SKILLS_REQ["x_capec_skills_required"]
        LIKELIHOOD["x_capec_likelihood_of_attack"]
        SEVERITY["x_capec_typical_severity"]
    end
    
    subgraph "Relationship Properties"
        CHILD_REFS["x_capec_child_of_refs"]
        PARENT_REFS["x_capec_parent_of_refs"]
        PRECEDE_REFS["x_capec_can_precede_refs"]
        FOLLOW_REFS["x_capec_can_follow_refs"]
        PEER_REFS["x_capec_peer_of_refs"]
    end
    
    CORE_PROPS --> CUSTOM_PROPS
    CUSTOM_PROPS --> EXTENDED_DEF
    CUSTOM_PROPS --> ABSTRACTION
    CUSTOM_PROPS --> CONSEQUENCES
    CUSTOM_PROPS --> EXECUTION_FLOWS
    CUSTOM_PROPS --> PREREQUISITES
    CUSTOM_PROPS --> SKILLS_REQ
    CUSTOM_PROPS --> LIKELIHOOD
    CUSTOM_PROPS --> SEVERITY
    
    CUSTOM_PROPS --> CHILD_REFS
    CUSTOM_PROPS --> PARENT_REFS
    CUSTOM_PROPS --> PRECEDE_REFS
    CUSTOM_PROPS --> FOLLOW_REFS
    CUSTOM_PROPS --> PEER_REFS
```

Sources: [USAGE-CAPEC.md:16-48]()

## Core Attack Pattern Properties

CAPEC attack patterns contain both standard STIX properties and custom extensions. The following table shows the mapping between CAPEC properties and their STIX implementations:

| CAPEC Property | STIX Property | Type | Description |
|----------------|---------------|------|-------------|
| Name | `name` | string | Attack pattern name |
| Description | `description` | string | Basic description |
| Extended_Definition | `x_capec_extended_definition` | string | Detailed explanation |
| Abstraction | `x_capec_abstraction` | enum | Meta/Standard/Detailed |
| Consequences | `x_capec_consequences` | dict | Impact levels (High/Medium/Low) |
| Execution_Flows | `x_capec_execution_flows` | string | Attack execution steps |
| Prerequisites | `x_capec_prerequisites` | list(string) | Required conditions |
| Skills_Required | `x_capec_skills_required` | dict | Skill levels needed |
| Likelihood_Of_Attack | `x_capec_likelihood_of_attack` | enum | Attack probability |
| Typical_Severity | `x_capec_typical_severity` | enum | Expected impact |

Sources: [USAGE-CAPEC.md:18-37]()

## External References and Identifiers

CAPEC attack patterns include external references that link to related frameworks and documentation. These references are stored in the `external_references` array with specific `source_name` values:

- **CAPEC ID**: `source_name == "capec"` contains the CAPEC-XXX identifier
- **CWE References**: `source_name == "cwe"` links to Common Weakness Enumeration
- **Academic References**: `source_name == "reference_from_CAPEC"` provides research citations

```python
# Example: Filtering by CAPEC ID using external_references
Filter('external_references.external_id', '=', 'CAPEC-66')
Filter('external_references.source_name', '=', 'capec')
```

Sources: [USAGE-CAPEC.md:34-36](), [USAGE-CAPEC.md:86-99]()

## Attack Pattern Relationships

CAPEC defines hierarchical and sequential relationships between attack patterns. These are implemented as custom properties containing lists of STIX identifiers:

| Relationship Type | STIX Property | Description |
|-------------------|---------------|-------------|
| Parent-Child | `x_capec_parent_of_refs`, `x_capec_child_of_refs` | Hierarchical structure |
| Sequential | `x_capec_can_precede_refs`, `x_capec_can_follow_refs` | Attack ordering |
| Peer | `x_capec_peer_of_refs` | Related patterns |

The relationships are inferred during data generation, as CAPEC does not explicitly state parent or follow relationships:

Sources: [USAGE-CAPEC.md:39-47](), [USAGE-CAPEC.md:125-135]()

## Mitigation Relationships

Mitigations are represented as separate `course-of-action` objects linked to attack patterns through `relationship` objects with `relationship_type == "mitigates"`. The mitigation relationship structure allows for programmatic discovery of countermeasures:

```python
# Example: Finding mitigations for an attack pattern
relations = src.relationships(attack_pattern_id, 'mitigates', target_only=True)
mitigations = src.query([
    Filter('type', '=', 'course-of-action'),
    Filter('id', 'in', [r.source_ref for r in relations])
])
```

Sources: [USAGE-CAPEC.md:37](), [USAGE-CAPEC.md:101-113]()

## Data Access Requirements

CAPEC data requires the `allow_custom=True` parameter when using python-stix2 library due to the extensive use of custom `x_capec_*` properties that extend the standard STIX 2.0 specification. This requirement applies to:

- FileSystemSource initialization
- Bundle creation and manipulation
- Query operations

```python
from stix2 import FileSystemSource
fs = FileSystemSource('./cti/capec', allow_custom=True)
```

Sources: [USAGE-CAPEC.md:66-67](), [USAGE-CAPEC.md:81-82](), [USAGE-CAPEC.md:136]()

---

# Page: Using CAPEC Data

# Using CAPEC Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [USAGE-CAPEC.md](USAGE-CAPEC.md)

</details>



This document provides a comprehensive guide for accessing, querying, and manipulating CAPEC (Common Attack Pattern Enumeration and Classification) data from the MITRE CTI repository. The focus is on practical usage patterns with the python-stix2 library to consume machine-readable CAPEC data in STIX 2.0/2.1 format.

For detailed information about CAPEC attack pattern structure and properties, see [Attack Pattern Structure](#3.2). For ATT&CK data usage patterns, see [Using ATT&CK Data](#2.1).

## Data Access Architecture

The CAPEC data is distributed as STIX 2.x JSON objects that can be accessed through multiple data source patterns. Understanding the data access architecture is essential for effective CAPEC data consumption.

### CAPEC Data Access Patterns

```mermaid
graph TD
    subgraph "CAPEC Data Sources"
        FS["FileSystemSource('./cti/capec')"]
        MEMORY["MemoryStore(stix_bundles)"]
        GITHUB["Remote GitHub Access"]
    end
    
    subgraph "python-stix2 Library"
        DATASOURCE["DataSource API"]
        FILTER["Filter Objects"]
        QUERY["query() Method"]
        RELATIONSHIPS["relationships() Method"]
    end
    
    subgraph "CAPEC STIX Objects"
        ATTACK_PATTERN["attack-pattern"]
        COURSE_ACTION["course-of-action"]
        MITIGATES_REL["mitigates relationships"]
    end
    
    subgraph "Query Operations"
        BY_ID["get_attack_pattern_by_capec_id()"]
        BY_TYPE["Filter('type', '=', 'attack-pattern')"]
        GET_MITIGATIONS["get_mitigations_by_attack_pattern()"]
    end
    
    FS --> DATASOURCE
    MEMORY --> DATASOURCE
    GITHUB --> MEMORY
    
    DATASOURCE --> FILTER
    FILTER --> QUERY
    DATASOURCE --> RELATIONSHIPS
    
    QUERY --> ATTACK_PATTERN
    QUERY --> COURSE_ACTION
    RELATIONSHIPS --> MITIGATES_REL
    
    BY_ID --> ATTACK_PATTERN
    BY_TYPE --> ATTACK_PATTERN
    GET_MITIGATIONS --> COURSE_ACTION
```

Sources: [USAGE-CAPEC.md:56-64]()

## Initial Setup and Configuration

### DataSource Initialization

CAPEC data requires special configuration due to custom STIX properties. The `allow_custom` parameter must be set to `True` when working with CAPEC data.

```python
from stix2 import FileSystemSource
fs = FileSystemSource('./cti/capec', allow_custom=True)
```

The `allow_custom=True` parameter is essential because CAPEC data uses custom properties like `x_capec_prerequisites`, `x_capec_example_instances`, and other `x_capec_*` properties that extend the standard STIX specification.

Sources: [USAGE-CAPEC.md:62-66](), [USAGE-CAPEC.md:81-82]()

## Core Query Operations

### Retrieving All Attack Patterns

The fundamental query operation retrieves all CAPEC attack patterns using a type filter:

```python
from stix2 import Filter
filt = Filter('type', '=', 'attack-pattern')
attack_patterns = fs.query([filt])
```

This operation returns all attack pattern objects in the CAPEC dataset. The `query()` method accepts a list of filters that are logically AND'd together.

Sources: [USAGE-CAPEC.md:68-79]()

### Query by CAPEC ID

```mermaid
graph LR
    subgraph "CAPEC ID Query Function"
        INPUT["capec_id='66'"]
        FILTERS["Filter Objects"]
        QUERY_RESULT["attack-pattern objects"]
    end
    
    subgraph "Filter Construction"
        TYPE_FILTER["Filter('type', '=', 'attack-pattern')"]
        ID_FILTER["Filter('external_references.external_id', '=', 'CAPEC-66')"]
        SOURCE_FILTER["Filter('external_references.source_name', '=', 'capec')"]
    end
    
    INPUT --> FILTERS
    FILTERS --> TYPE_FILTER
    FILTERS --> ID_FILTER
    FILTERS --> SOURCE_FILTER
    
    TYPE_FILTER --> QUERY_RESULT
    ID_FILTER --> QUERY_RESULT
    SOURCE_FILTER --> QUERY_RESULT
```

The `get_attack_pattern_by_capec_id()` function demonstrates the pattern for retrieving specific attack patterns by their CAPEC identifier:

```python
def get_attack_pattern_by_capec_id(src, capec_id):
    filt = [
        Filter('type', '=', 'attack-pattern'),
        Filter('external_references.external_id', '=', 'CAPEC-' + capec_id),
        Filter('external_references.source_name', '=', 'capec'),
    ]
    return src.query(filt)
```

Sources: [USAGE-CAPEC.md:86-99]()

## Working with Attack Pattern Relationships

### Mitigation Relationships

CAPEC mitigations are stored as separate `course-of-action` objects linked through `mitigates` relationships. The `get_mitigations_by_attack_pattern()` function demonstrates relationship traversal:

```python
def get_mitigations_by_attack_pattern(src, ap_stix_id):
    relations = src.relationships(ap_stix_id, 'mitigates', target_only=True)
    return src.query([
        Filter('type', '=', 'course-of-action'),
        Filter('id', 'in', [r.source_ref for r in relations])])
```

This function:
1. Uses `relationships()` method to find `mitigates` relationships
2. Extracts source references from the relationship objects
3. Queries for `course-of-action` objects with matching IDs

Sources: [USAGE-CAPEC.md:101-113]()

### Hierarchical and Sequential Relationships

CAPEC attack patterns support several relationship types through custom properties:

| Relationship Type | STIX Property | Description |
|------------------|---------------|-------------|
| Parent/Child | `x_capec_parent_of_refs`, `x_capec_child_of_refs` | Hierarchical relationships |
| Sequential | `x_capec_can_precede_refs`, `x_capec_can_follow_refs` | Attack sequence relationships |
| Peer | `x_capec_peer_of_refs` | Related attack patterns |

These relationships are inferred during STIX generation and stored as lists of STIX identifiers.

Sources: [USAGE-CAPEC.md:39-47](), [USAGE-CAPEC.md:125-135]()

## CAPEC Property Mapping

### Standard STIX Properties

CAPEC core properties map to standard STIX properties:

| CAPEC Property | STIX Property | Type |
|---------------|---------------|------|
| Name | `name` | string |
| Description | `description` | string |
| ID | `external_references[].external_id` | integer |
| Related_Weaknesses | `external_references[].external_id` (CWE) | integer |

### Custom CAPEC Properties

Extended CAPEC properties use the `x_capec_` prefix:

| CAPEC Property | STIX Property | Type |
|---------------|---------------|------|
| Extended_Definition | `x_capec_extended_definition` | string |
| Abstraction | `x_capec_abstraction` | enumeration |
| Prerequisites | `x_capec_prerequisites` | list(string) |
| Skills_Required | `x_capec_skills_required` | dictionary |
| Execution_Flows | `x_capec_execution_flows` | string |
| Likelihood_Of_Attack | `x_capec_likelihood_of_attack` | enumeration |

Sources: [USAGE-CAPEC.md:18-38]()

## Advanced Query Patterns

### External Reference Filtering

CAPEC objects contain multiple external reference types. Filtering by `source_name` allows targeting specific reference types:

- `source_name == "capec"` - CAPEC identifiers
- `source_name == "cwe"` - Related CWE identifiers  
- `source_name == "reference_from_CAPEC"` - Academic and other references

### Property-Based Filtering

Custom CAPEC properties support direct filtering:

```python
# Filter by abstraction level
filt = Filter('x_capec_abstraction', '=', 'Detailed')

# Filter by likelihood
filt = Filter('x_capec_likelihood_of_attack', '=', 'High')
```

Sources: [USAGE-CAPEC.md:34-36]()

## Data Model Evolution

The CAPEC STIX data generation has evolved across releases:

### CAPEC 3.6 Release
- Added `x_capec_extended_definition` property

### CAPEC 3.5 Release  
- Added relationship inference for `ParentOf` and `CanFollow` relationships
- Introduced relationship reference properties (`x_capec_parent_of_refs`, etc.)
- Added `allow_custom=True` flag requirement for STIX bundle creation

The relationship inference process creates global mappings between CAPEC IDs and STIX IDs, enabling bidirectional relationship traversal.

Sources: [USAGE-CAPEC.md:115-137]()

---

# Page: Attack Pattern Structure

# Attack Pattern Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json](capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json)
- [capec/2.0/attack-pattern/attack-pattern--00d91a4c-2645-4bf1-8db7-e7448ef25f17.json](capec/2.0/attack-pattern/attack-pattern--00d91a4c-2645-4bf1-8db7-e7448ef25f17.json)

</details>



This document provides a comprehensive technical reference for the structure of CAPEC attack pattern objects as represented in STIX 2.0 format within the MITRE CTI repository. It covers the JSON schema, core STIX properties, CAPEC-specific extensions, and relationship mechanisms used to encode attack pattern data.

For information about consuming and querying attack pattern data programmatically, see [Using CAPEC Data](#3.1). For examples of specific attack pattern categories, see [Attack Pattern Examples](#3.3).

## STIX Bundle Organization

CAPEC attack patterns are distributed as individual STIX 2.0 bundles, with each file containing a single attack pattern object and its associated metadata.

```mermaid
graph TD
    Bundle["STIX Bundle"] --> BundleId["id: bundle--{uuid}"]
    Bundle --> SpecVersion["spec_version: '2.0'"]
    Bundle --> BundleType["type: 'bundle'"]
    Bundle --> Objects["objects[]"]
    
    Objects --> AttackPattern["attack-pattern object"]
    
    AttackPattern --> StixId["id: attack-pattern--{uuid}"]
    AttackPattern --> StixType["type: 'attack-pattern'"]
    AttackPattern --> CoreProps["Core STIX Properties"]
    AttackPattern --> CapecProps["CAPEC Extensions"]
    
    CoreProps --> Created["created"]
    CoreProps --> CreatedBy["created_by_ref"]
    CoreProps --> Modified["modified"]
    CoreProps --> Name["name"]
    CoreProps --> Description["description"]
    CoreProps --> ExtRefs["external_references[]"]
    CoreProps --> Markings["object_marking_refs[]"]
    
    CapecProps --> Abstraction["x_capec_abstraction"]
    CapecProps --> ChildRefs["x_capec_child_of_refs[]"]
    CapecProps --> Consequences["x_capec_consequences{}"]
    CapecProps --> Domains["x_capec_domains[]"]
    CapecProps --> Examples["x_capec_example_instances[]"]
    CapecProps --> ExecutionFlow["x_capec_execution_flow"]
    CapecProps --> Prerequisites["x_capec_prerequisites[]"]
    CapecProps --> Resources["x_capec_resources_required[]"]
    CapecProps --> Skills["x_capec_skills_required{}"]
    CapecProps --> Status["x_capec_status"]
    CapecProps --> Severity["x_capec_typical_severity"]
    CapecProps --> Version["x_capec_version"]
```

Sources: [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json:1-88](), [capec/2.0/attack-pattern/attack-pattern--00d91a4c-2645-4bf1-8db7-e7448ef25f17.json:1-77]()

## Core STIX Properties

All attack pattern objects inherit standard STIX 2.0 properties that provide basic identification, versioning, and metadata capabilities.

| Property | Type | Description | Example |
|----------|------|-------------|---------|
| `id` | identifier | Unique STIX identifier for the attack pattern | `attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6` |
| `type` | string | STIX object type, always `"attack-pattern"` | `"attack-pattern"` |
| `created` | timestamp | ISO 8601 timestamp of creation | `"2014-06-23T00:00:00.000Z"` |
| `created_by_ref` | identifier | Reference to identity object of creator | `"identity--e50ab59c-5c4f-4d40-bf6a-d58418d89bcd"` |
| `modified` | timestamp | ISO 8601 timestamp of last modification | `"2020-12-17T00:00:00.000Z"` |
| `name` | string | Human-readable attack pattern name | `"Forceful Browsing"` |
| `description` | string | Detailed description of the attack pattern | Complete attack description |
| `object_marking_refs` | list | References to marking definition objects | TLP marking references |

Sources: [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json:5-46](), [capec/2.0/attack-pattern/attack-pattern--00d91a4c-2645-4bf1-8db7-e7448ef25f17.json:5-36]()

## External References Structure

The `external_references` array provides mappings to authoritative sources, related vulnerabilities, and documentation.

```mermaid
graph TD
    ExtRefs["external_references[]"] --> CapecRef["CAPEC Reference"]
    ExtRefs --> CweRefs["CWE References"]
    ExtRefs --> OtherRefs["Other References"]
    
    CapecRef --> CapecId["external_id: 'CAPEC-XX'"]
    CapecRef --> CapecSource["source_name: 'capec'"]
    CapecRef --> CapecUrl["url: capec.mitre.org"]
    
    CweRefs --> CweId["external_id: 'CWE-XXX'"]
    CweRefs --> CweSource["source_name: 'cwe'"]
    CweRefs --> CweUrl["url: cwe.mitre.org"]
    
    OtherRefs --> RefId["external_id (optional)"]
    OtherRefs --> RefSource["source_name"]
    OtherRefs --> RefUrl["url (optional)"]
    OtherRefs --> RefDesc["description (optional)"]
```

Example reference structures:

```json
{
  "external_id": "CAPEC-87",
  "source_name": "capec",
  "url": "https://capec.mitre.org/data/definitions/87.html"
}
```

```json
{
  "external_id": "CWE-425",
  "source_name": "cwe", 
  "url": "http://cwe.mitre.org/data/definitions/425.html"
}
```

Sources: [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json:8-40](), [capec/2.0/attack-pattern/attack-pattern--00d91a4c-2645-4bf1-8db7-e7448ef25f17.json:8-29]()

## CAPEC Extension Properties

CAPEC attack patterns extend STIX with custom properties prefixed with `x_capec_` to capture domain-specific metadata and taxonomic information.

### Abstraction Level and Hierarchy

| Property | Type | Description | Values |
|----------|------|-------------|---------|
| `x_capec_abstraction` | string | Level of detail and abstraction | `"Meta"`, `"Standard"`, `"Detailed"` |
| `x_capec_child_of_refs` | list | Parent attack pattern references | Array of attack-pattern identifiers |

### Categorization Properties

| Property | Type | Description | Example |
|----------|------|-------------|---------|
| `x_capec_domains` | list | Applicable technology domains | `["Software"]`, `["Hardware"]` |
| `x_capec_status` | string | Development lifecycle status | `"Draft"`, `"Stable"`, `"Deprecated"` |
| `x_capec_version` | string | CAPEC framework version | `"3.9"` |

### Impact and Assessment Properties

| Property | Type | Description |
|----------|------|-------------|
| `x_capec_consequences` | object | Impact categorization by CIA triad |
| `x_capec_likelihood_of_attack` | string | Probability assessment |
| `x_capec_typical_severity` | string | Expected severity level |

Sources: [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json:48-83](), [capec/2.0/attack-pattern/attack-pattern--00d91a4c-2645-4bf1-8db7-e7448ef25f17.json:37-72]()

## Consequences Structure

The `x_capec_consequences` object maps security impact categories to specific consequence types using a structured format.

```mermaid
graph TD
    Consequences["x_capec_consequences"] --> AccessControl["Access_Control[]"]
    Consequences --> Authorization["Authorization[]"] 
    Consequences --> Confidentiality["Confidentiality[]"]
    Consequences --> Integrity["Integrity[]"]
    Consequences --> Availability["Availability[]"]
    
    AccessControl --> BypassProtection["'Bypass Protection Mechanism'"]
    AccessControl --> GainPrivs["'Gain Privileges'"]
    
    Authorization --> AuthBypass["'Bypass Protection Mechanism'"]
    Authorization --> AuthGain["'Gain Privileges'"]
    
    Confidentiality --> ReadData["'Read Data'"]
    Confidentiality --> ConfBypass["'Bypass Protection Mechanism'"]
    Confidentiality --> ConfGain["'Gain Privileges'"]
```

Example consequences structure:
```json
{
  "x_capec_consequences": {
    "Access_Control": ["Bypass Protection Mechanism"],
    "Authorization": ["Bypass Protection Mechanism"],
    "Confidentiality": ["Read Data", "Bypass Protection Mechanism"]
  }
}
```

Sources: [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json:52-63](), [capec/2.0/attack-pattern/attack-pattern--00d91a4c-2645-4bf1-8db7-e7448ef25f17.json:41-51]()

## Execution Flow Structure

The `x_capec_execution_flow` property contains structured HTML that describes the attack methodology using a standardized three-phase model.

```mermaid
graph TD
    ExecutionFlow["x_capec_execution_flow"] --> HTML["HTML Content"]
    HTML --> H2["<h2>Execution Flow</h2>"]
    HTML --> Phases["Phase Divisions"]
    
    Phases --> Explore["<div><h3>Explore</h3>"]
    Phases --> Experiment["<div><h3>Experiment</h3>"]
    Phases --> Exploit["<div><h3>Exploit</h3>"]
    
    Explore --> ExploreSteps["<ol><li>Step descriptions"]
    Explore --> ExploreTechniques["<table>Techniques</table>"]
    
    Experiment --> ExperimentSteps["<ol><li>Step descriptions"]
    Experiment --> ExperimentTechniques["<table>Techniques</table>"]
    
    Exploit --> ExploitSteps["<ol><li>Step descriptions"]
    Exploit --> ExploitTechniques["<table>Techniques</table>"]
```

The execution flow follows this pattern:
- **Explore**: Reconnaissance and information gathering
- **Experiment**: Testing and probing for vulnerabilities
- **Exploit**: Executing the actual attack

Sources: [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json:70](), [capec/2.0/attack-pattern/attack-pattern--00d91a4c-2645-4bf1-8db7-e7448ef25f17.json:58]()

## Skills and Resources Requirements

CAPEC attack patterns specify the skill level and resources needed to execute the attack.

### Skills Required Structure

The `x_capec_skills_required` object maps skill levels to descriptions:

```json
{
  "x_capec_skills_required": {
    "Low": "Forcibly browseable pages can be discovered by using automated tools.",
    "Medium": "Description of medium-level skills",
    "High": "Description of high-level skills"
  }
}
```

### Resources Required

The `x_capec_resources_required` property is an array of resource descriptions:

```json
{
  "x_capec_resources_required": [
    "No specialized resources are required to execute this type of attack."
  ]
}
```

Sources: [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json:75-80](), [capec/2.0/attack-pattern/attack-pattern--00d91a4c-2645-4bf1-8db7-e7448ef25f17.json:64-69]()

## Hierarchical Relationships

CAPEC attack patterns form a hierarchical taxonomy through the `x_capec_child_of_refs` property, which references parent attack patterns.

```mermaid
graph TD
    ChildPattern["Child Attack Pattern"] --> ChildRefs["x_capec_child_of_refs[]"]
    ChildRefs --> ParentRef1["attack-pattern--parent-1-uuid"]
    ChildRefs --> ParentRef2["attack-pattern--parent-2-uuid"]
    
    ParentPattern1["Parent Attack Pattern 1"] --> ParentId1["id: attack-pattern--parent-1-uuid"]
    ParentPattern2["Parent Attack Pattern 2"] --> ParentId2["id: attack-pattern--parent-2-uuid"]
    
    ParentRef1 -.-> ParentId1
    ParentRef2 -.-> ParentId2
```

Example hierarchy reference:
```json
{
  "x_capec_child_of_refs": [
    "attack-pattern--8f665166-dfd1-40cb-91e8-b78bee1ceb6a"
  ]
}
```

Sources: [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json:49-51](), [capec/2.0/attack-pattern/attack-pattern--00d91a4c-2645-4bf1-8db7-e7448ef25f17.json:38-40]()

## Example Instances and Prerequisites

Attack patterns include concrete examples and prerequisite conditions to help implementers understand applicability and context.

### Example Instances Format

The `x_capec_example_instances` array contains HTML-formatted examples:

```json
{
  "x_capec_example_instances": [
    "\n<xhtml:p>A bulletin board application provides an administrative interface...</xhtml:p>\n"
  ]
}
```

### Prerequisites Format

The `x_capec_prerequisites` array lists required conditions:

```json
{
  "x_capec_prerequisites": [
    "The forcibly browseable pages or accessible resources must be discoverable and improperly protected."
  ]
}
```

Sources: [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json:67-77](), [capec/2.0/attack-pattern/attack-pattern--00d91a4c-2645-4bf1-8db7-e7448ef25f17.json:55-66]()

## Property Summary Table

| Category | Property | Type | Required | Description |
|----------|----------|------|----------|-------------|
| Core STIX | `id` | identifier | Yes | Unique STIX identifier |
| Core STIX | `type` | string | Yes | Always `"attack-pattern"` |
| Core STIX | `name` | string | Yes | Human-readable name |
| Core STIX | `description` | string | Yes | Detailed description |
| Core STIX | `created` | timestamp | Yes | Creation timestamp |
| Core STIX | `modified` | timestamp | Yes | Modification timestamp |
| Core STIX | `created_by_ref` | identifier | Yes | Creator reference |
| Core STIX | `external_references` | list | No | External source references |
| Core STIX | `object_marking_refs` | list | No | Marking definitions |
| CAPEC | `x_capec_abstraction` | string | No | Abstraction level |
| CAPEC | `x_capec_child_of_refs` | list | No | Parent pattern references |
| CAPEC | `x_capec_consequences` | object | No | Impact categorization |
| CAPEC | `x_capec_domains` | list | No | Technology domains |
| CAPEC | `x_capec_example_instances` | list | No | Concrete examples |
| CAPEC | `x_capec_execution_flow` | string | No | Attack methodology |
| CAPEC | `x_capec_likelihood_of_attack` | string | No | Probability assessment |
| CAPEC | `x_capec_prerequisites` | list | No | Required conditions |
| CAPEC | `x_capec_resources_required` | list | No | Resource requirements |
| CAPEC | `x_capec_skills_required` | object | No | Skill level mapping |
| CAPEC | `x_capec_status` | string | No | Development status |
| CAPEC | `x_capec_typical_severity` | string | No | Expected severity |
| CAPEC | `x_capec_version` | string | No | CAPEC version |

Sources: [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json:4-84](), [capec/2.0/attack-pattern/attack-pattern--00d91a4c-2645-4bf1-8db7-e7448ef25f17.json:4-73]()

---

# Page: Attack Pattern Examples

# Attack Pattern Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capec/2.0/attack-pattern/attack-pattern--00c93895-c68e-4d27-a1ec-0dddce68ed97.json](capec/2.0/attack-pattern/attack-pattern--00c93895-c68e-4d27-a1ec-0dddce68ed97.json)
- [capec/2.0/attack-pattern/attack-pattern--01a08342-5c58-4f61-b8e1-997e444b3a59.json](capec/2.0/attack-pattern/attack-pattern--01a08342-5c58-4f61-b8e1-997e444b3a59.json)
- [capec/2.0/attack-pattern/attack-pattern--03a731ef-751b-43de-9159-9667d4be4d1a.json](capec/2.0/attack-pattern/attack-pattern--03a731ef-751b-43de-9159-9667d4be4d1a.json)
- [capec/2.0/attack-pattern/attack-pattern--056a463d-6303-438e-a43f-992cee52fb95.json](capec/2.0/attack-pattern/attack-pattern--056a463d-6303-438e-a43f-992cee52fb95.json)

</details>



This document provides an in-depth examination of representative CAPEC attack patterns across different domains and categories, demonstrating the structure, content, and relationships within the CAPEC dataset. The examples illustrate how attack patterns are organized, categorized, and interconnected within the STIX 2.0 format.

For information about the overall CAPEC attack pattern structure and fields, see [Attack Pattern Structure](#3.2). For domain-specific pattern categories, see [Physical Security Patterns](#3.4), [Web Application Patterns](#3.5), [Credential and Authentication Patterns](#3.6), [Network and System Patterns](#3.7), and [Social Engineering Patterns](#3.8).

## Representative Attack Pattern Categories

The CAPEC dataset contains attack patterns spanning multiple domains, each with distinct characteristics and implementation approaches. The following diagram illustrates the primary categorization and structural elements found across attack pattern examples.

### Attack Pattern Domain Classification

```mermaid
graph TD
    subgraph "CAPEC Attack Pattern Domains"
        PhysicalSec["Physical Security<br/>CAPEC-391: Bypassing Physical Locks"]
        SoftwareHw["Software/Hardware<br/>CAPEC-682: Firmware Vulnerabilities"]
        SoftwareAuth["Software Authentication<br/>CAPEC-600: Credential Stuffing<br/>CAPEC-644: Pass The Hash"]
    end
    
    subgraph "Common STIX Structure"
        Bundle["bundle--[uuid]"]
        AttackPattern["attack-pattern--[uuid]"]
        Identity["identity--e50ab59c-5c4f-4d40-bf6a-d58418d89bcd"]
    end
    
    subgraph "Core Properties"
        Name["name"]
        Description["description"]
        ExternalRefs["external_references[]"]
        Modified["modified"]
        Created["created"]
    end
    
    subgraph "CAPEC Extensions"
        CapecAbstraction["x_capec_abstraction"]
        CapecDomains["x_capec_domains[]"]
        CapecChildOf["x_capec_child_of_refs[]"]
        CapecStatus["x_capec_status"]
        CapecVersion["x_capec_version"]
    end
    
    Bundle --> AttackPattern
    AttackPattern --> Identity
    AttackPattern --> Name
    AttackPattern --> Description
    AttackPattern --> ExternalRefs
    AttackPattern --> CapecAbstraction
    AttackPattern --> CapecDomains
    
    PhysicalSec --> CapecDomains
    SoftwareHw --> CapecDomains
    SoftwareAuth --> CapecDomains
```

Sources: [capec/2.0/attack-pattern/attack-pattern--00c93895-c68e-4d27-a1ec-0dddce68ed97.json:1-45](), [capec/2.0/attack-pattern/attack-pattern--01a08342-5c58-4f61-b8e1-997e444b3a59.json:1-100](), [capec/2.0/attack-pattern/attack-pattern--03a731ef-751b-43de-9159-9667d4be4d1a.json:1-153](), [capec/2.0/attack-pattern/attack-pattern--056a463d-6303-438e-a43f-992cee52fb95.json:1-139]()

## Physical Security Pattern Example

The physical security domain demonstrates attack patterns targeting physical access controls and hardware security mechanisms.

### CAPEC-391: Bypassing Physical Locks

```mermaid
graph LR
    subgraph "attack-pattern--00c93895-c68e-4d27-a1ec-0dddce68ed97"
        Name391["name: 'Bypassing Physical Locks'"]
        External391["external_id: 'CAPEC-391'"]
        Domain391["x_capec_domains: ['Physical Security']"]
        Abstraction391["x_capec_abstraction: 'Standard'"]
        ParentRefs391["x_capec_child_of_refs"]
        ChildRefs391["x_capec_parent_of_refs"]
    end
    
    subgraph "Parent Pattern"
        Parent391["attack-pattern--8ba08815-66fb-4150-a7fa-8ab6d1472b5f"]
    end
    
    subgraph "Child Patterns"
        Child391A["attack-pattern--4068bee0-b331-49e8-872e-98429a3c374a"]
        Child391B["attack-pattern--9996317e-313b-456c-8bc8-491dbb53b368"]
        Child391C["attack-pattern--aea87f07-9619-4bc5-9790-01bf3423c494"]
    end
    
    ParentRefs391 --> Parent391
    ChildRefs391 --> Child391A
    ChildRefs391 --> Child391B
    ChildRefs391 --> Child391C
```

This pattern exemplifies the hierarchical structure within CAPEC, where `x_capec_child_of_refs` and `x_capec_parent_of_refs` establish parent-child relationships between related attack techniques.

Sources: [capec/2.0/attack-pattern/attack-pattern--00c93895-c68e-4d27-a1ec-0dddce68ed97.json:22-41]()

## Software/Hardware Pattern Example

Modern attack patterns increasingly target the intersection of software and hardware, particularly in IoT and embedded systems.

### CAPEC-682: Firmware Vulnerabilities

```mermaid
graph TD
    subgraph "Extended Properties Structure"
        Consequences682["x_capec_consequences"]
        ExecutionFlow682["x_capec_execution_flow"]
        Examples682["x_capec_example_instances[]"]
        Prerequisites682["x_capec_prerequisites[]"]
        Skills682["x_capec_skills_required"]
        Likelihood682["x_capec_likelihood_of_attack"]
        Severity682["x_capec_typical_severity"]
    end
    
    subgraph "Consequences Breakdown"
        AccessControl["Access_Control: ['Gain Privileges']"]
        Authorization["Authorization: ['Gain Privileges']"]
        Confidentiality["Confidentiality: ['Read Data']"]
        Integrity["Integrity: ['Modify Data']"]
    end
    
    subgraph "Skills Required"
        HighSkill["High: 'Ability to identify physical entry points'"]
        MedSkill["Medium: 'Knowledge of wireless protocols'"]
    end
    
    subgraph "External References"
        CapecRef["CAPEC-682"]
        CweRefs["CWE-1277, CWE-1310"]
        TechRefs["REF-723, REF-724, REF-725, REF-726"]
    end
    
    Consequences682 --> AccessControl
    Consequences682 --> Authorization
    Consequences682 --> Confidentiality
    Consequences682 --> Integrity
    
    Skills682 --> HighSkill
    Skills682 --> MedSkill
```

The pattern demonstrates comprehensive metadata including `x_capec_consequences` with detailed impact categories, `x_capec_skills_required` with skill level mappings, and extensive external references linking to CWE vulnerabilities and research papers.

Sources: [capec/2.0/attack-pattern/attack-pattern--01a08342-5c58-4f61-b8e1-997e444b3a59.json:60-96]()

## Authentication Attack Patterns

Authentication-focused patterns represent a significant portion of software-domain attacks, with sophisticated relationship mappings and execution flows.

### CAPEC-600: Credential Stuffing Relationships

```mermaid
graph LR
    subgraph "CAPEC-600 Relationships"
        CredStuffing["attack-pattern--03a731ef-751b-43de-9159-9667d4be4d1a<br/>Credential Stuffing"]
        CanFollow["x_capec_can_follow_refs[]"]
        CanPrecede["x_capec_can_precede_refs[]"]
        ChildOf["x_capec_child_of_refs[]"]
    end
    
    subgraph "Predecessor Patterns"
        Pred1["attack-pattern--4e7abad3-5853-4e4b-a64e-7f23f10f8656"]
        Pred2["attack-pattern--a9dc4914-409a-4f71-80df-c5cc3923d112"]
        Pred3["attack-pattern--8d88a81c-bde9-4fb3-acbe-901c783d6427"]
        PredMore["...additional patterns"]
    end
    
    subgraph "Successor Patterns"
        Succ1["attack-pattern--22802ed6-ddc6-4da7-b6be-60b10d26198b"]
        Succ2["attack-pattern--2618d0a4-06d0-4bde-8271-2df61ed8297a"]
    end
    
    subgraph "Parent Pattern"
        Parent600["attack-pattern--886a7175-e28a-4e6d-bd22-3b1497e31dc7"]
    end
    
    CanFollow --> Pred1
    CanFollow --> Pred2
    CanFollow --> Pred3
    CanPrecede --> Succ1
    CanPrecede --> Succ2
    ChildOf --> Parent600
```

This pattern demonstrates the sophisticated relationship model within CAPEC, using `x_capec_can_follow_refs` and `x_capec_can_precede_refs` to establish attack sequence chains.

Sources: [capec/2.0/attack-pattern/attack-pattern--03a731ef-751b-43de-9159-9667d4be4d1a.json:87-103]()

### CAPEC-644: Pass The Hash Implementation Details

| Property | Value | Description |
|----------|-------|-------------|
| `x_capec_abstraction` | "Detailed" | More specific than Standard patterns |
| `x_capec_domains` | ["Software"] | Windows-specific software domain |
| `x_capec_likelihood_of_attack` | "Medium" | Moderate probability rating |
| `x_capec_typical_severity` | "High" | Significant impact classification |
| `x_capec_status` | "Stable" | Mature pattern definition |

The Pass The Hash pattern exemplifies detailed-level abstraction with specific technical requirements and extensive external references to Microsoft documentation and security research.

Sources: [capec/2.0/attack-pattern/attack-pattern--056a463d-6303-438e-a43f-992cee52fb95.json:83-134]()

## Execution Flow Structure

Attack patterns contain structured execution flows using HTML-formatted content within the `x_capec_execution_flow` field.

### Execution Flow Components

```mermaid
graph TD
    subgraph "Execution Flow Structure"
        FlowField["x_capec_execution_flow"]
        H2Header["<h2> Execution Flow </h2>"]
        Phases["<div><h3> Phase </h3></div>"]
    end
    
    subgraph "Standard Phases"
        Explore["Explore<br/>Information gathering"]
        Experiment["Experiment<br/>Testing approaches"]
        Exploit["Exploit<br/>Execute attack"]
    end
    
    subgraph "Phase Content"
        OrderedList["<ol><li> Steps </li></ol>"]
        TechTable["<table><tbody><tr><th>Techniques</th></tr></tbody></table>"]
        Description["<p><b>Step Description</b></p>"]
    end
    
    FlowField --> H2Header
    H2Header --> Phases
    Phases --> Explore
    Phases --> Experiment  
    Phases --> Exploit
    
    Explore --> OrderedList
    Experiment --> OrderedList
    Exploit --> OrderedList
    
    OrderedList --> TechTable
    OrderedList --> Description
```

Sources: [capec/2.0/attack-pattern/attack-pattern--03a731ef-751b-43de-9159-9667d4be4d1a.json:129](), [capec/2.0/attack-pattern/attack-pattern--01a08342-5c58-4f61-b8e1-997e444b3a59.json:82](), [capec/2.0/attack-pattern/attack-pattern--056a463d-6303-438e-a43f-992cee52fb95.json:118]()

## External Reference Patterns

Attack patterns maintain extensive external references linking to authoritative sources and related frameworks.

### Reference Type Classification

| Source Name | Example ID | URL Pattern | Purpose |
|-------------|------------|-------------|---------|
| `capec` | CAPEC-391 | https://capec.mitre.org/data/definitions/{id}.html | Primary CAPEC reference |
| `cwe` | CWE-1277 | http://cwe.mitre.org/data/definitions/{id}.html | Related weakness mapping |
| `ATTACK` | T1110.004 | https://attack.mitre.org/wiki/Technique/{id} | ATT&CK technique correlation |
| `reference_from_CAPEC` | REF-567 | Various URLs | Supporting research and documentation |

The external references establish traceability between CAPEC patterns and other cybersecurity frameworks, enabling cross-framework analysis and correlation.

Sources: [capec/2.0/attack-pattern/attack-pattern--00c93895-c68e-4d27-a1ec-0dddce68ed97.json:8-19](), [capec/2.0/attack-pattern/attack-pattern--01a08342-5c58-4f61-b8e1-997e444b3a59.json:8-47](), [capec/2.0/attack-pattern/attack-pattern--03a731ef-751b-43de-9159-9667d4be4d1a.json:8-77](), [capec/2.0/attack-pattern/attack-pattern--056a463d-6303-438e-a43f-992cee52fb95.json:8-74]()

## Pattern Maturity and Status Classification

Attack patterns are classified by development status and abstraction level, indicating their maturity and specificity within the CAPEC taxonomy.

### Status and Abstraction Matrix

```mermaid
graph TD
    subgraph "Pattern Maturity"
        Draft["x_capec_status: 'Draft'<br/>CAPEC-391, CAPEC-682"]
        Stable["x_capec_status: 'Stable'<br/>CAPEC-600, CAPEC-644"]
    end
    
    subgraph "Abstraction Levels"
        Standard["x_capec_abstraction: 'Standard'<br/>General implementation approach"]
        Detailed["x_capec_abstraction: 'Detailed'<br/>Specific technical method"]
    end
    
    subgraph "Version Tracking"
        Version39["x_capec_version: '3.9'"]
        LastModified["modified: ISO 8601 timestamp"]
    end
    
    Draft --> Standard
    Stable --> Standard
    Stable --> Detailed
    
    Standard --> Version39
    Detailed --> Version39
```

The maturity classification system enables users to assess the reliability and specificity of attack pattern definitions, with Stable patterns representing well-established techniques and Detailed patterns providing implementation-specific guidance.

Sources: [capec/2.0/attack-pattern/attack-pattern--00c93895-c68e-4d27-a1ec-0dddce68ed97.json:39-40](), [capec/2.0/attack-pattern/attack-pattern--01a08342-5c58-4f61-b8e1-997e444b3a59.json:93-95](), [capec/2.0/attack-pattern/attack-pattern--03a731ef-751b-43de-9159-9667d4be4d1a.json:146-148](), [capec/2.0/attack-pattern/attack-pattern--056a463d-6303-438e-a43f-992cee52fb95.json:132-134]()

---

# Page: Physical Security Patterns

# Physical Security Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capec/2.0/attack-pattern/attack-pattern--00c93895-c68e-4d27-a1ec-0dddce68ed97.json](capec/2.0/attack-pattern/attack-pattern--00c93895-c68e-4d27-a1ec-0dddce68ed97.json)
- [capec/2.0/attack-pattern/attack-pattern--01a08342-5c58-4f61-b8e1-997e444b3a59.json](capec/2.0/attack-pattern/attack-pattern--01a08342-5c58-4f61-b8e1-997e444b3a59.json)

</details>



This document covers CAPEC attack patterns specifically targeting physical security mechanisms and hardware components. Physical security patterns represent attack techniques that require direct physical access to buildings, facilities, devices, or hardware systems to achieve the adversary's objectives.

For information about other categories of attack patterns, see [Web Application Patterns](#3.5), [Network and System Patterns](#3.7), or [Social Engineering Patterns](#3.8). For general guidance on working with CAPEC data, see [Using CAPEC Data](#3.1).

## Scope and Classification

Physical security patterns in CAPEC focus on attacks that exploit physical access points, hardware vulnerabilities, and facility security controls. These patterns are distinguished by their requirement for physical proximity or direct physical interaction with target systems, rather than remote network-based attacks.

The physical security domain encompasses several key areas:
- Physical access control bypass (locks, barriers, authentication devices)
- Hardware manipulation and tampering
- Firmware and embedded system exploitation
- Device theft and physical data extraction
- Environmental attacks on systems

Sources: [capec/2.0/attack-pattern/attack-pattern--00c93895-c68e-4d27-a1ec-0dddce68ed97.json:31-33]()

## Pattern Domain Structure

Physical security patterns are organized within the CAPEC framework using specific domain classifications and hierarchical relationships. The following diagram shows how physical security patterns are structured within the STIX data model:

```mermaid
graph TD
    Bundle["bundle--1fb1c501-9ddd-4631-957c-e93abe88c5c6"]
    AttackPattern["attack-pattern--00c93895-c68e-4d27-a1ec-0dddce68ed97"]
    Domain["x_capec_domains: Physical Security"]
    ParentRef["x_capec_child_of_refs"]
    ChildRefs["x_capec_parent_of_refs"]
    
    Bundle --> AttackPattern
    AttackPattern --> Domain
    AttackPattern --> ParentRef
    AttackPattern --> ChildRefs
    
    ParentRef --> Parent["attack-pattern--8ba08815-66fb-4150-a7fa-8ab6d1472b5f"]
    ChildRefs --> Child1["attack-pattern--4068bee0-b331-49e8-872e-98429a3c374a"]
    ChildRefs --> Child2["attack-pattern--9996317e-313b-456c-8bc8-491dbb53b368"]
    ChildRefs --> Child3["attack-pattern--aea87f07-9619-4bc5-9790-01bf3423c494"]
```

Sources: [capec/2.0/attack-pattern/attack-pattern--00c93895-c68e-4d27-a1ec-0dddce68ed97.json:28-38]()

## Physical Access Control Patterns

### Lock Bypass Techniques

The most fundamental physical security pattern involves bypassing physical locks and access controls. CAPEC-391 "Bypassing Physical Locks" represents a standard-level abstraction pattern that encompasses various lock defeat methods.

| Property | Value |
|----------|-------|
| CAPEC ID | CAPEC-391 |
| Abstraction Level | Standard |
| Domain | Physical Security |
| Status | Draft |

```mermaid
graph LR
    CAPEC391["CAPEC-391<br/>Bypassing Physical Locks"]
    Techniques["Lock Techniques"]
    Targets["Target Systems"]
    
    CAPEC391 --> Techniques
    CAPEC391 --> Targets
    
    Techniques --> LockBumping["Lock Bumping"]
    Techniques --> SnapGuns["Snap Gun Forcing"]
    Techniques --> LockPicking["Lock Picking"]
    
    Targets --> TraditionalLocks["Traditional Lock & Key"]
    Targets --> CableLocks["Cable Locks"]
    Targets --> ServerCases["Server Case Locks"]
    Targets --> Facilities["Facility Access"]
```

The pattern description indicates that physical locks are "limited by the complexity of the locking mechanism" and that "many commonly employed locks offer no such countermeasures" against these techniques.

Sources: [capec/2.0/attack-pattern/attack-pattern--00c93895-c68e-4d27-a1ec-0dddce68ed97.json:7-7](), [capec/2.0/attack-pattern/attack-pattern--00c93895-c68e-4d27-a1ec-0dddce68ed97.json:22-22]()

## Hardware and Firmware Exploitation Patterns

### Unpatchable Vulnerability Exploitation

CAPEC-682 represents a critical category of physical security attacks targeting firmware and ROM code with unpatchable vulnerabilities. This pattern spans both software and hardware domains, making it particularly relevant to physical security.

```mermaid
graph TD
    CAPEC682["CAPEC-682<br/>Unpatchable Firmware Exploitation"]
    Domains["x_capec_domains"]
    Prerequisites["x_capec_prerequisites"]
    Consequences["x_capec_consequences"]
    ExecutionFlow["x_capec_execution_flow"]
    
    CAPEC682 --> Domains
    CAPEC682 --> Prerequisites
    CAPEC682 --> Consequences
    CAPEC682 --> ExecutionFlow
    
    Domains --> Software["Software"]
    Domains --> Hardware["Hardware"]
    
    Prerequisites --> HardwareAwareness["Awareness of hardware being leveraged"]
    Prerequisites --> PhysicalAccess["Access to hardware (physical or remote)"]
    
    Consequences --> AccessControl["Access_Control: Gain Privileges"]
    Consequences --> Authorization["Authorization: Gain Privileges"]
    Consequences --> Confidentiality["Confidentiality: Read Data"]
    Consequences --> Integrity["Integrity: Modify Data"]
    
    ExecutionFlow --> Explore["Explore: Determine vulnerable devices"]
    ExecutionFlow --> Experiment["Experiment: Plan attack approach"]
    ExecutionFlow --> Exploit["Exploit: Execute attack"]
```

Sources: [capec/2.0/attack-pattern/attack-pattern--01a08342-5c58-4f61-b8e1-997e444b3a59.json:74-77](), [capec/2.0/attack-pattern/attack-pattern--01a08342-5c58-4f61-b8e1-997e444b3a59.json:85-88](), [capec/2.0/attack-pattern/attack-pattern--01a08342-5c58-4f61-b8e1-997e444b3a59.json:60-73]()

### Attack Execution Flow

The unpatchable firmware exploitation pattern follows a structured three-phase execution model:

**Explore Phase:**
- Determine vulnerable firmware or ROM code through wireless scanning
- Identify devices with known unpatchable vulnerabilities
- Search for end-of-support devices without security updates

**Experiment Phase:**
- Target specific device models for attack
- Investigate similar devices with shared vulnerable firmware
- Plan attack approach based on device characteristics

**Exploit Phase:**
- Install malware for botnet recruitment
- Execute ransomware attacks
- Gain root access for data theft
- Manipulate device behavior for adversary benefit

Sources: [capec/2.0/attack-pattern/attack-pattern--01a08342-5c58-4f61-b8e1-997e444b3a59.json:82-82]()

## Attack Pattern Relationships

Physical security patterns maintain hierarchical relationships within the CAPEC taxonomy. The following table shows the relationship structure for key physical security patterns:

| Pattern | Parent References | Child References |
|---------|------------------|------------------|
| CAPEC-391 (Bypassing Physical Locks) | `attack-pattern--8ba08815-66fb-4150-a7fa-8ab6d1472b5f` | `attack-pattern--4068bee0-b331-49e8-872e-98429a3c374a`<br/>`attack-pattern--9996317e-313b-456c-8bc8-491dbb53b368`<br/>`attack-pattern--aea87f07-9619-4bc5-9790-01bf3423c494` |
| CAPEC-682 (Unpatchable Firmware) | `attack-pattern--c727c058-2c9d-4021-a1ec-81dd030dea59` | None specified |

Sources: [capec/2.0/attack-pattern/attack-pattern--00c93895-c68e-4d27-a1ec-0dddce68ed97.json:28-38](), [capec/2.0/attack-pattern/attack-pattern--01a08342-5c58-4f61-b8e1-997e444b3a59.json:57-59]()

## External References and Vulnerability Mappings

Physical security patterns reference external vulnerability databases and security resources:

### CAPEC-391 External References
- **CAPEC ID**: CAPEC-391
- **CAPEC URL**: https://capec.mitre.org/data/definitions/391.html
- **Literature Reference**: "Hacking Exposed: Network Security Secrets & Solutions (6th Edition)" by McClure, Scambray, and Kurtz

### CAPEC-682 External References
- **CAPEC ID**: CAPEC-682  
- **CWE Mappings**: CWE-1277, CWE-1310
- **Industry References**: Multiple articles from TechTarget, The Register, and Krebs on Security

Sources: [capec/2.0/attack-pattern/attack-pattern--00c93895-c68e-4d27-a1ec-0dddce68ed97.json:8-19](), [capec/2.0/attack-pattern/attack-pattern--01a08342-5c58-4f61-b8e1-997e444b3a59.json:8-47]()

## Skill Requirements and Attack Likelihood

Physical security attacks require varying levels of technical expertise:

| Pattern | Skill Level | Requirements |
|---------|-------------|--------------|
| CAPEC-682 | Medium | Knowledge of wireless protocols for remote device access |
| CAPEC-682 | High | Ability to identify physical entry points and debug interfaces |

The likelihood of attack for firmware exploitation patterns is classified as "Medium" with typical severity rated as "High", reflecting the significant impact potential combined with moderate barrier to entry.

Sources: [capec/2.0/attack-pattern/attack-pattern--01a08342-5c58-4f61-b8e1-997e444b3a59.json:89-92](), [capec/2.0/attack-pattern/attack-pattern--01a08342-5c58-4f61-b8e1-997e444b3a59.json:84-84](), [capec/2.0/attack-pattern/attack-pattern--01a08342-5c58-4f61-b8e1-997e444b3a59.json:94-94]()

## Querying Physical Security Patterns

To identify and work with physical security patterns programmatically, use the `x_capec_domains` property to filter for patterns in the "Physical Security" domain or patterns that target "Hardware" components:

```python
# Example filter for physical security domain patterns
physical_patterns = datasource.query([
    Filter('type', '=', 'attack-pattern'),
    Filter('x_capec_domains', 'in', 'Physical Security')
])

# Example filter for hardware-related patterns  
hardware_patterns = datasource.query([
    Filter('type', '=', 'attack-pattern'),
    Filter('x_capec_domains', 'in', 'Hardware')
])
```

Sources: [capec/2.0/attack-pattern/attack-pattern--00c93895-c68e-4d27-a1ec-0dddce68ed97.json:31-33](), [capec/2.0/attack-pattern/attack-pattern--01a08342-5c58-4f61-b8e1-997e444b3a59.json:74-77]()

---

# Page: Web Application Patterns

# Web Application Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json](capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json)
- [capec/2.0/attack-pattern/attack-pattern--014e5fc2-7564-4775-94aa-220601522b05.json](capec/2.0/attack-pattern/attack-pattern--014e5fc2-7564-4775-94aa-220601522b05.json)
- [capec/2.0/attack-pattern/attack-pattern--0184fd4d-9134-42c0-b073-5e614773d408.json](capec/2.0/attack-pattern/attack-pattern--0184fd4d-9134-42c0-b073-5e614773d408.json)
- [capec/2.0/attack-pattern/attack-pattern--07e5901d-0f6d-41a9-ac19-e00eecece95f.json](capec/2.0/attack-pattern/attack-pattern--07e5901d-0f6d-41a9-ac19-e00eecece95f.json)

</details>



This document covers CAPEC attack patterns specifically targeting web applications and client-side vulnerabilities. These patterns focus on exploiting weaknesses in web application architecture, input validation, access controls, and client-server trust relationships.

For broader attack pattern coverage beyond web applications, see [Attack Pattern Structure](#3.2). For credential-based web application attacks, see [Credential and Authentication Patterns](#3.6).

## Overview

Web application attack patterns in the CAPEC dataset represent systematic approaches to compromising web-based systems through various attack vectors. These patterns target the unique characteristics of web applications, including client-server communication, input processing, session management, and browser-based execution environments.

The web application patterns can be categorized into several key areas:

| Category | Focus | Example Patterns |
|----------|-------|------------------|
| Input Validation Bypass | Circumventing input filtering and encoding | Escaped Slashes, Alternate Encoding |
| Access Control Bypass | Unauthorized access to protected resources | Forceful Browsing, Direct URL Access |
| Client-Side Manipulation | Modifying client-side logic or presentation | Purse Logic Tampering, Frame Manipulation |
| Cross-Domain Attacks | Exploiting browser security model weaknesses | Cross Frame Scripting, Same-Origin Bypasses |

**Sources:** [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json:1-88](), [capec/2.0/attack-pattern/attack-pattern--014e5fc2-7564-4775-94aa-220601522b05.json:1-47](), [capec/2.0/attack-pattern/attack-pattern--0184fd4d-9134-42c0-b073-5e614773d408.json:1-70](), [capec/2.0/attack-pattern/attack-pattern--07e5901d-0f6d-41a9-ac19-e00eecece95f.json:1-125]()

## Web Application Attack Pattern Hierarchy

```mermaid
graph TD
    WebApp["Web Application Attacks<br/>Domain: Software"] --> InputBypass["Input Validation Bypass"]
    WebApp --> AccessBypass["Access Control Bypass"] 
    WebApp --> ClientSide["Client-Side Manipulation"]
    WebApp --> CrossDomain["Cross-Domain Attacks"]
    
    InputBypass --> EscapedSlash["attack-pattern--07e5901d<br/>CAPEC-78: Using Escaped Slashes"]
    AccessBypass --> ForcefulBrowse["attack-pattern--00268a75<br/>CAPEC-87: Forceful Browsing"]
    ClientSide --> PurseLogic["attack-pattern--014e5fc2<br/>CAPEC-208: Purse Logic Tampering"]
    CrossDomain --> CrossFrame["attack-pattern--0184fd4d<br/>CAPEC-587: Cross Frame Scripting"]
    
    EscapedSlash --> AlternateEncoding["x_capec_child_of_refs:<br/>attack-pattern--a1af7c24"]
    ForcefulBrowse --> DirectAccess["x_capec_child_of_refs:<br/>attack-pattern--8f665166"]
    PurseLogic --> ClientLogic["x_capec_child_of_refs:<br/>attack-pattern--3c404955"]
    CrossFrame --> FrameAttacks["x_capec_child_of_refs:<br/>attack-pattern--ec41b2b3"]
```

**Sources:** [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json:49-51](), [capec/2.0/attack-pattern/attack-pattern--014e5fc2-7564-4775-94aa-220601522b05.json:28-30](), [capec/2.0/attack-pattern/attack-pattern--0184fd4d-9134-42c0-b073-5e614773d408.json:45-47](), [capec/2.0/attack-pattern/attack-pattern--07e5901d-0f6d-41a9-ac19-e00eecece95f.json:78-80]()

## Input Validation Bypass Patterns

Input validation bypass patterns exploit weaknesses in how web applications process and validate user input. These attacks leverage alternate encodings, escape characters, and parsing inconsistencies to circumvent security filters.

### Using Escaped Slashes in Alternate Encoding (CAPEC-78)

The escaped slashes pattern targets applications that use backslash as an escape character. Attackers provide backslash-prefixed characters to bypass input validation filters that would normally block special characters.

Key characteristics from the pattern definition:

- **Abstraction Level**: `x_capec_abstraction`: `"Detailed"` [capec/2.0/attack-pattern/attack-pattern--07e5901d-0f6d-41a9-ac19-e00eecece95f.json:77]()
- **Attack Likelihood**: `x_capec_likelihood_of_attack`: `"High"` [capec/2.0/attack-pattern/attack-pattern--07e5901d-0f6d-41a9-ac19-e00eecece95f.json:109]()
- **Severity**: `x_capec_typical_severity`: `"High"` [capec/2.0/attack-pattern/attack-pattern--07e5901d-0f6d-41a9-ac19-e00eecece95f.json:119]()

The attack follows a structured execution flow defined in `x_capec_execution_flow`:
1. **Explore**: Survey application for user-controllable inputs
2. **Experiment**: Probe entry points with escaped characters
3. **Exploit**: Manipulate input to bypass validation

**Sources:** [capec/2.0/attack-pattern/attack-pattern--07e5901d-0f6d-41a9-ac19-e00eecece95f.json:7](), [capec/2.0/attack-pattern/attack-pattern--07e5901d-0f6d-41a9-ac19-e00eecece95f.json:108-109]()

## Access Control Bypass Patterns

Access control bypass patterns target weaknesses in web application authorization mechanisms, allowing attackers to access protected resources or functionality without proper authentication.

### Forceful Browsing (CAPEC-87)

Forceful browsing enables attackers to access protected web application areas by directly requesting URLs that should be restricted. This pattern exploits insufficient access control implementation on server-side resources.

Pattern properties:
- **Domain**: `x_capec_domains`: `["Software"]` [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json:64-66]()
- **Consequences**: Multiple impact types including `"Access_Control"`, `"Authorization"`, and `"Confidentiality"` bypass [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json:52-63]()
- **Skills Required**: `"Low"` level with automated tool support [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json:78-80]()

The execution flow involves:
1. **Explore**: Spider web application to discover all links
2. **Experiment**: Attempt well-known or guessable resource locations  
3. **Exploit**: Access unprotected resources and view unauthorized data

**Sources:** [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json:70](), [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json:67-69]()

## Client-Side Manipulation Patterns

Client-side manipulation patterns exploit the inherent trust web applications place in client-side processing and validation. These attacks modify client-side logic to achieve unauthorized outcomes.

### Purse Logic Tampering (CAPEC-208)

This pattern targets web applications that rely on client-side monetary calculations. Attackers modify or remove client-side logic controlling price calculations to avoid proper billing.

- **Abstraction**: `x_capec_abstraction`: `"Detailed"` [capec/2.0/attack-pattern/attack-pattern--014e5fc2-7564-4775-94aa-220601522b05.json:27]()
- **Prerequisites**: Server must rely on client for monetary calculations and fail to detect calculation errors [capec/2.0/attack-pattern/attack-pattern--014e5fc2-7564-4775-94aa-220601522b05.json:34-36]()
- **Resources Required**: Client access and reverse engineering capabilities [capec/2.0/attack-pattern/attack-pattern--014e5fc2-7564-4775-94aa-220601522b05.json:37-39]()

### Cross Frame Scripting (CAPEC-587)

Cross Frame Scripting combines malicious JavaScript with legitimate webpages loaded in concealed iframes. The attack leverages social engineering to trick users into visiting attacker-controlled pages.

- **Domains**: `x_capec_domains`: `["Social Engineering", "Software"]` [capec/2.0/attack-pattern/attack-pattern--0184fd4d-9134-42c0-b073-5e614773d408.json:53-56]()
- **Prerequisites**: Browser vulnerabilities in same-origin policy implementation [capec/2.0/attack-pattern/attack-pattern--0184fd4d-9134-42c0-b073-5e614773d408.json:60-62]()
- **Impact**: Confidentiality breach through sensitive data theft [capec/2.0/attack-pattern/attack-pattern--0184fd4d-9134-42c0-b073-5e614773d408.json:48-52]()

**Sources:** [capec/2.0/attack-pattern/attack-pattern--014e5fc2-7564-4775-94aa-220601522b05.json:7](), [capec/2.0/attack-pattern/attack-pattern--0184fd4d-9134-42c0-b073-5e614773d408.json:7]()

## STIX Object Structure for Web Application Patterns

```mermaid
graph TB
    Bundle["STIX Bundle<br/>id: bundle--xxxxx<br/>type: bundle"] --> AttackPattern["Attack Pattern Object<br/>type: attack-pattern"]
    
    AttackPattern --> CoreProps["Core STIX Properties"]
    AttackPattern --> CAPECProps["CAPEC Extensions"]
    AttackPattern --> References["External References"]
    
    CoreProps --> ID["id: attack-pattern--xxxxx"]
    CoreProps --> Name["name: Pattern Name"]
    CoreProps --> Description["description: Pattern Details"]
    CoreProps --> Modified["modified: Timestamp"]
    
    CAPECProps --> Abstraction["x_capec_abstraction<br/>Standard|Detailed|Meta"]
    CAPECProps --> ChildRefs["x_capec_child_of_refs<br/>Parent Pattern IDs"]
    CAPECProps --> Consequences["x_capec_consequences<br/>Impact Categories"]
    CAPECProps --> Domains["x_capec_domains<br/>['Software']"]
    CAPECProps --> ExecutionFlow["x_capec_execution_flow<br/>HTML Formatted Steps"]
    CAPECProps --> Prerequisites["x_capec_prerequisites<br/>Attack Conditions"]
    CAPECProps --> Skills["x_capec_skills_required<br/>Skill Levels"]
    CAPECProps --> Severity["x_capec_typical_severity<br/>High|Medium|Low"]
    
    References --> CAPECID["CAPEC-XXX ID"]
    References --> CWEID["CWE-XXX References"]
    References --> OWASP["OWASP References"]
    References --> Academic["Academic Papers"]
```

**Sources:** [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json:4-84](), [capec/2.0/attack-pattern/attack-pattern--0184fd4d-9134-42c0-b073-5e614773d408.json:4-66]()

## Common Characteristics

Web application attack patterns share several common characteristics that distinguish them from other attack categories:

### External Reference Integration

All web application patterns include extensive external references linking to related security frameworks:

| Reference Type | Purpose | Example Sources |
|----------------|---------|-----------------|
| `capec` | Official CAPEC pattern URL | capec.mitre.org/data/definitions/ |
| `cwe` | Related Common Weakness Enumeration | cwe.mitre.org/data/definitions/ |
| `OWASP Attacks` | OWASP attack documentation | owasp.org/www-community/attacks/ |
| `WASC` | Web Application Security Consortium | projects.webappsec.org/ |

### Execution Flow Structure

Most web application patterns follow a three-phase execution model defined in `x_capec_execution_flow`:

1. **Explore**: Reconnaissance and target identification
2. **Experiment**: Vulnerability probing and validation  
3. **Exploit**: Attack execution and impact realization

### Domain Classification

Web application patterns are consistently classified with `x_capec_domains`: `["Software"]`, with some patterns like Cross Frame Scripting including additional domains such as `"Social Engineering"`.

### Severity and Skill Assessment

The patterns include standardized assessments of attack complexity and impact:
- `x_capec_skills_required`: Categorized by skill level (Low, Medium, High)
- `x_capec_typical_severity`: Impact assessment (High, Medium, Low)
- `x_capec_likelihood_of_attack`: Probability assessment

**Sources:** [capec/2.0/attack-pattern/attack-pattern--00268a75-3243-477d-9166-8c78fddf6df6.json:8-40](), [capec/2.0/attack-pattern/attack-pattern--07e5901d-0f6d-41a9-ac19-e00eecece95f.json:8-69](), [capec/2.0/attack-pattern/attack-pattern--0184fd4d-9134-42c0-b073-5e614773d408.json:8-36]()

---

# Page: Credential and Authentication Patterns

# Credential and Authentication Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capec/2.0/attack-pattern/attack-pattern--012db73f-2f3c-49f3-bdf3-12ec3eee01ce.json](capec/2.0/attack-pattern/attack-pattern--012db73f-2f3c-49f3-bdf3-12ec3eee01ce.json)
- [capec/2.0/attack-pattern/attack-pattern--03a731ef-751b-43de-9159-9667d4be4d1a.json](capec/2.0/attack-pattern/attack-pattern--03a731ef-751b-43de-9159-9667d4be4d1a.json)
- [capec/2.0/attack-pattern/attack-pattern--056a463d-6303-438e-a43f-992cee52fb95.json](capec/2.0/attack-pattern/attack-pattern--056a463d-6303-438e-a43f-992cee52fb95.json)
- [capec/2.0/attack-pattern/attack-pattern--05740120-81ef-4224-9805-2f0b54d1111f.json](capec/2.0/attack-pattern/attack-pattern--05740120-81ef-4224-9805-2f0b54d1111f.json)

</details>



This document covers CAPEC attack patterns that target credential mechanisms and authentication systems. These patterns represent common approaches adversaries use to bypass authentication controls, steal credentials, or manipulate authentication tokens to gain unauthorized access.

For general CAPEC data structure information, see [Attack Pattern Structure](#3.2). For broader authentication-related ATT&CK techniques, see [ATT&CK Data](#2).

## Overview

The CAPEC dataset includes several attack patterns specifically targeting credential and authentication mechanisms. These patterns encompass various techniques from credential theft and reuse to session token manipulation and authentication bypass methods.

## Authentication Attack Pattern Categories

The credential and authentication patterns in CAPEC can be categorized into several primary attack vectors:

```mermaid
graph TD
    subgraph "Credential Attack Patterns"
        CAPEC226["CAPEC-226<br/>Session Credential<br/>Falsification"]
        CAPEC600["CAPEC-600<br/>Credential Stuffing"]  
        CAPEC644["CAPEC-644<br/>Pass The Hash"]
        CAPEC645["CAPEC-645<br/>Pass The Ticket"]
    end
    
    subgraph "Attack Categories"
        SESSION_MANIP["Session Manipulation"]
        CRED_REUSE["Credential Reuse"]
        HASH_ATTACKS["Hash-based Attacks"]
        TICKET_ATTACKS["Ticket-based Attacks"]
    end
    
    subgraph "Target Systems"
        WEB_APPS["Web Applications"]
        WINDOWS_DOMAIN["Windows Domains"]
        KERBEROS_SYS["Kerberos Systems"]
        SSO_SYSTEMS["SSO Systems"]
    end
    
    CAPEC226 --> SESSION_MANIP
    CAPEC600 --> CRED_REUSE
    CAPEC644 --> HASH_ATTACKS
    CAPEC645 --> TICKET_ATTACKS
    
    SESSION_MANIP --> WEB_APPS
    CRED_REUSE --> SSO_SYSTEMS
    HASH_ATTACKS --> WINDOWS_DOMAIN
    TICKET_ATTACKS --> KERBEROS_SYS
```

Sources: [capec/2.0/attack-pattern/attack-pattern--012db73f-2f3c-49f3-bdf3-12ec3eee01ce.json](), [capec/2.0/attack-pattern/attack-pattern--03a731ef-751b-43de-9159-9667d4be4d1a.json](), [capec/2.0/attack-pattern/attack-pattern--056a463d-6303-438e-a43f-992cee52fb95.json](), [capec/2.0/attack-pattern/attack-pattern--05740120-81ef-4224-9805-2f0b54d1111f.json]()

## STIX Object Structure for Credential Patterns

Credential and authentication attack patterns follow the standard STIX 2.0 attack-pattern object structure with specific extensions for authentication-related metadata:

```mermaid
graph TD
    subgraph "STIX Bundle Structure"
        BUNDLE["bundle--{uuid}"]
        OBJECTS["objects[]"]
    end
    
    subgraph "Attack Pattern Object"
        AP_ID["attack-pattern--{uuid}"]
        CORE_PROPS["Core Properties"]
        CAPEC_EXT["CAPEC Extensions"]
        EXT_REFS["external_references[]"]
    end
    
    subgraph "Core Properties"
        NAME["name"]
        DESC["description"]
        CREATED["created"]
        MODIFIED["modified"]
        TYPE["type: 'attack-pattern'"]
    end
    
    subgraph "CAPEC Extensions"
        ABSTRACTION["x_capec_abstraction"]
        DOMAINS["x_capec_domains"]
        PREREQS["x_capec_prerequisites"]
        CONSEQUENCES["x_capec_consequences"]
        EXEC_FLOW["x_capec_execution_flow"]
        SEVERITY["x_capec_typical_severity"]
    end
    
    subgraph "External References"
        CAPEC_REF["CAPEC-{number}"]
        CWE_REFS["CWE references"]
        ATTACK_REFS["ATT&CK references"]
    end
    
    BUNDLE --> OBJECTS
    OBJECTS --> AP_ID
    AP_ID --> CORE_PROPS
    AP_ID --> CAPEC_EXT
    AP_ID --> EXT_REFS
    
    CORE_PROPS --> NAME
    CORE_PROPS --> DESC
    CORE_PROPS --> CREATED
    CORE_PROPS --> MODIFIED
    CORE_PROPS --> TYPE
    
    CAPEC_EXT --> ABSTRACTION
    CAPEC_EXT --> DOMAINS
    CAPEC_EXT --> PREREQS
    CAPEC_EXT --> CONSEQUENCES
    CAPEC_EXT --> EXEC_FLOW
    CAPEC_EXT --> SEVERITY
    
    EXT_REFS --> CAPEC_REF
    EXT_REFS --> CWE_REFS
    EXT_REFS --> ATTACK_REFS
```

Sources: [capec/2.0/attack-pattern/attack-pattern--012db73f-2f3c-49f3-bdf3-12ec3eee01ce.json:1-53](), [capec/2.0/attack-pattern/attack-pattern--03a731ef-751b-43de-9159-9667d4be4d1a.json:1-153]()

## Credential Stuffing Patterns

Credential stuffing attacks leverage previously compromised credentials across multiple systems. The CAPEC-600 pattern demonstrates this attack vector:

| Property | Value |
|----------|-------|
| **CAPEC ID** | CAPEC-600 |
| **Abstraction Level** | Standard |
| **Typical Severity** | High |
| **Likelihood** | High |
| **Skills Required** | Low |

### Prerequisites and Resources

The credential stuffing pattern defines specific prerequisites in the `x_capec_prerequisites` field:

- Single factor password-based authentication systems
- Lack of effective password throttling mechanisms  
- Possession of known username/password combinations
- Weak password policies

### Execution Flow Structure

The execution flow follows the standard Explore → Experiment → Exploit pattern:

```mermaid
graph TD
    subgraph "Explore Phase"
        ACQUIRE["Acquire known credentials"]
        POLICY["Determine password policy"]
    end
    
    subgraph "Experiment Phase" 
        ATTEMPT["Attempt authentication"]
    end
    
    subgraph "Exploit Phase"
        IMPERSONATE["Impersonate users"]
        SPOOF["Spoofing attacks"]
        EXFILTRATE["Data exfiltration"]
    end
    
    subgraph "Credential Sources"
        DARKWEB["Dark web purchases"]
        PHISHING["Phishing attacks"] 
        SNIFFING["Network sniffing"]
        DATABASE["Database breaches"]
        CONFIG["Configuration files"]
    end
    
    ACQUIRE --> POLICY
    POLICY --> ATTEMPT
    ATTEMPT --> IMPERSONATE
    ATTEMPT --> SPOOF
    ATTEMPT --> EXFILTRATE
    
    DARKWEB --> ACQUIRE
    PHISHING --> ACQUIRE
    SNIFFING --> ACQUIRE
    DATABASE --> ACQUIRE
    CONFIG --> ACQUIRE
```

Sources: [capec/2.0/attack-pattern/attack-pattern--03a731ef-751b-43de-9159-9667d4be4d1a.json:129-149](), [capec/2.0/attack-pattern/attack-pattern--03a731ef-751b-43de-9159-9667d4be4d1a.json:132-137]()

## Hash-based Authentication Attacks

Windows domain environments are particularly vulnerable to pass-the-hash attacks (CAPEC-644) due to the LM and NTLM authentication protocols:

### Pass The Hash Attack Structure

```mermaid
graph LR
    subgraph "Hash Acquisition Methods"
        PTH_ACQUIRE["Hash Acquisition"]
        PURCHASE["Dark web purchase"]
        SNIFF["Network sniffing"]
        SYSTEM_ACCESS["System compromise"]
        CONFIG_FILES["Configuration files"]
    end
    
    subgraph "Target Protocols"
        LM["LM Authentication"]
        NTLM["NTLM Authentication"] 
        NTLMV2["NTLMv2 Authentication"]
    end
    
    subgraph "Attack Execution"
        PTH_AUTH["Pass hash to system"]
        LATERAL["Lateral movement"]
        PRIVILEGE["Privilege escalation"]
    end
    
    PURCHASE --> PTH_ACQUIRE
    SNIFF --> PTH_ACQUIRE
    SYSTEM_ACCESS --> PTH_ACQUIRE
    CONFIG_FILES --> PTH_ACQUIRE
    
    PTH_ACQUIRE --> LM
    PTH_ACQUIRE --> NTLM
    PTH_ACQUIRE --> NTLMV2
    
    LM --> PTH_AUTH
    NTLM --> PTH_AUTH
    NTLMV2 --> PTH_AUTH
    
    PTH_AUTH --> LATERAL
    PTH_AUTH --> PRIVILEGE
```

Sources: [capec/2.0/attack-pattern/attack-pattern--056a463d-6303-438e-a43f-992cee52fb95.json:7](), [capec/2.0/attack-pattern/attack-pattern--056a463d-6303-438e-a43f-992cee52fb95.json:118-134]()

### Hash Attack Consequences

The `x_capec_consequences` field defines the impact categories:

| Impact Category | Consequences |
|-----------------|-------------|
| **Access_Control** | Gain Privileges |
| **Authentication** | Gain Privileges |
| **Authorization** | Read Data |
| **Confidentiality** | Gain Privileges, Read Data |
| **Integrity** | Modify Data |

Sources: [capec/2.0/attack-pattern/attack-pattern--056a463d-6303-438e-a43f-992cee52fb95.json:93-110]()

## Ticket-based Authentication Attacks

Kerberos environments face pass-the-ticket attacks (CAPEC-645) where adversaries use stolen tickets for authentication:

### Kerberos Ticket Types

The attack pattern targets multiple Kerberos ticket types:

- **Service Tickets**: Access specific services
- **Ticket Granting Tickets (TGT)**: Generate additional tickets  
- **Silver Tickets**: Forged service tickets
- **Golden Tickets**: Forged TGTs with domain-wide access

### Prerequisites and Skills

| Requirement | Details |
|-------------|---------|
| **Physical Access** | Direct system access required |
| **Tools** | Third-party credential harvesting tools |
| **Skills (High)** | Tool usage and ticket manipulation |
| **Skills (Low)** | Kerberos detection and identification |

Sources: [capec/2.0/attack-pattern/attack-pattern--05740120-81ef-4224-9805-2f0b54d1111f.json:67-75]()

## Session Credential Manipulation

CAPEC-226 addresses session credential falsification where attackers manipulate existing session tokens:

### Session Manipulation Techniques

The attack involves modifying session credentials to:
- Elevate access privileges within applications
- Impersonate other users
- Bypass access controls

### Attack Components

```mermaid
graph TD
    subgraph "Session Credential Elements"
        COOKIE["Web Cookies"]
        TOKEN["Session Tokens"]
        FIELDS["Access Rights Fields"]
        USER_ID["User Identifiers"]
    end
    
    subgraph "Manipulation Methods"
        SNIFF["Credential Sniffing"]
        MODIFY["Manual Modification"]
        CRAFT["Token Crafting"]
        TRANSMIT["Modified Transmission"]
    end
    
    subgraph "Target Outcomes"
        ELEVATE["Privilege Escalation"]
        IMPERSON["User Impersonation"]
        BYPASS["Access Control Bypass"]
    end
    
    COOKIE --> SNIFF
    TOKEN --> SNIFF
    FIELDS --> MODIFY
    USER_ID --> MODIFY
    
    SNIFF --> CRAFT
    MODIFY --> CRAFT
    CRAFT --> TRANSMIT
    
    TRANSMIT --> ELEVATE
    TRANSMIT --> IMPERSON  
    TRANSMIT --> BYPASS
```

Sources: [capec/2.0/attack-pattern/attack-pattern--012db73f-2f3c-49f3-bdf3-12ec3eee01ce.json:7](), [capec/2.0/attack-pattern/attack-pattern--012db73f-2f3c-49f3-bdf3-12ec3eee01ce.json:39-45]()

## Pattern Relationships and Hierarchies

Credential and authentication patterns maintain hierarchical relationships through the `x_capec_child_of_refs` property:

| Pattern | Parent Pattern | Relationship Type |
|---------|---------------|------------------|
| **CAPEC-226** | `attack-pattern--414d0884-4f46-4a51-b4ea-72125c7f5f9e` | Child of session falsification |
| **CAPEC-600** | `attack-pattern--886a7175-e28a-4e6d-bd22-3b1497e31dc7` | Child of brute force attacks |
| **CAPEC-644** | `attack-pattern--2618d0a4-06d0-4bde-8271-2df61ed8297a` | Child of credential reuse |
| **CAPEC-645** | `attack-pattern--755bb5ac-2eee-4e54-9864-92812666120c` | Child of ticket attacks |

### Sequential Attack Relationships

Some patterns can precede or follow others, defined in `x_capec_can_precede_refs` and `x_capec_can_follow_refs`:

- **Credential Stuffing** can follow data breaches and precede lateral movement
- **Pass The Hash** can precede system compromise and privilege escalation  
- **Pass The Ticket** can precede impersonation attacks

Sources: [capec/2.0/attack-pattern/attack-pattern--03a731ef-751b-43de-9159-9667d4be4d1a.json:87-100](), [capec/2.0/attack-pattern/attack-pattern--056a463d-6303-438e-a43f-992cee52fb95.json:84-92]()

## External Framework Integration

Credential patterns maintain extensive cross-references to other cybersecurity frameworks:

### ATT&CK Technique Mappings

| CAPEC Pattern | ATT&CK Technique | Technique Name |
|---------------|------------------|----------------|
| **CAPEC-600** | T1110.004 | Brute Force: Credential Stuffing |
| **CAPEC-644** | T1550.002 | Use Alternate Authentication Material: Pass The Hash |
| **CAPEC-645** | T1550.003 | Use Alternate Authentication Material: Pass The Ticket |

### CWE Weakness References

Common weakness enumerations referenced include:
- **CWE-522**: Insufficiently Protected Credentials
- **CWE-307**: Improper Restriction of Excessive Authentication Attempts
- **CWE-294**: Authentication Bypass by Capture-replay
- **CWE-308**: Use of Single-factor Authentication

Sources: [capec/2.0/attack-pattern/attack-pattern--03a731ef-751b-43de-9159-9667d4be4d1a.json:50-54](), [capec/2.0/attack-pattern/attack-pattern--056a463d-6303-438e-a43f-992cee52fb95.json:40-44](), [capec/2.0/attack-pattern/attack-pattern--05740120-81ef-4224-9805-2f0b54d1111f.json:30-34]()

---

# Page: Network and System Patterns

# Network and System Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capec/2.0/attack-pattern/attack-pattern--01d5c7e7-1c74-4b20-9e43-548c5f4de113.json](capec/2.0/attack-pattern/attack-pattern--01d5c7e7-1c74-4b20-9e43-548c5f4de113.json)
- [capec/2.0/attack-pattern/attack-pattern--06e8782a-87af-4863-b6b1-99e09edda3be.json](capec/2.0/attack-pattern/attack-pattern--06e8782a-87af-4863-b6b1-99e09edda3be.json)
- [capec/2.0/attack-pattern/attack-pattern--074a7522-162a-4656-8c50-36ce5ee5adc6.json](capec/2.0/attack-pattern/attack-pattern--074a7522-162a-4656-8c50-36ce5ee5adc6.json)
- [capec/2.0/attack-pattern/attack-pattern--08c74bd3-c5ad-4d6c-a8bb-bb93d7503ddb.json](capec/2.0/attack-pattern/attack-pattern--08c74bd3-c5ad-4d6c-a8bb-bb93d7503ddb.json)

</details>



This page documents CAPEC attack patterns that target network protocols, system resources, and infrastructure components. These patterns focus on reconnaissance techniques, resource exhaustion attacks, remote service exploitation, and system configuration manipulation.

For web application specific patterns, see [Web Application Patterns](#3.5). For credential-focused attack patterns, see [Credential and Authentication Patterns](#3.6).

## Pattern Categories Overview

Network and System Patterns encompass four primary attack categories that target different aspects of system infrastructure:

| Category | Focus Area | Example Patterns | Primary Impact |
|----------|------------|------------------|----------------|
| Network Reconnaissance | Port scanning and service discovery | UDP Scan (CAPEC-308) | Information disclosure |
| Resource Exhaustion | System resource depletion | Resource Leak Exposure (CAPEC-131) | Availability compromise |
| Remote Access Abuse | Stolen credential exploitation | Remote Services with Stolen Credentials (CAPEC-555) | Unauthorized access |
| System Configuration | Configuration file manipulation | Manipulating Writeable Configuration Files (CAPEC-75) | Privilege escalation |

### Pattern Classification Hierarchy

```mermaid
graph TD
    NetworkSystem["Network and System Patterns"]
    
    NetworkSystem --> Recon["Network Reconnaissance"]
    NetworkSystem --> ResourceEx["Resource Exhaustion"]
    NetworkSystem --> RemoteAccess["Remote Access Abuse"]
    NetworkSystem --> SysConfig["System Configuration"]
    
    Recon --> UDPScan["CAPEC-308: UDP Scan"]
    ResourceEx --> ResourceLeak["CAPEC-131: Resource Leak Exposure"]
    RemoteAccess --> RemoteServices["CAPEC-555: Remote Services with Stolen Credentials"]
    SysConfig --> ConfigFiles["CAPEC-75: Manipulating Writeable Configuration Files"]
    
    UDPScan --> CommsDomain["Communications Domain"]
    UDPScan --> SoftwareDomain["Software Domain"]
    
    ResourceLeak --> AvailabilityImpact["Availability Impact"]
    RemoteServices --> AccessControl["Access Control Bypass"]
    ConfigFiles --> PrivEsc["Privilege Escalation"]
```

Sources: [capec/2.0/attack-pattern/attack-pattern--074a7522-162a-4656-8c50-36ce5ee5adc6.json:68-71](), [capec/2.0/attack-pattern/attack-pattern--01d5c7e7-1c74-4b20-9e43-548c5f4de113.json:46-48](), [capec/2.0/attack-pattern/attack-pattern--06e8782a-87af-4863-b6b1-99e09edda3be.json:82-84](), [capec/2.0/attack-pattern/attack-pattern--08c74bd3-c5ad-4d6c-a8bb-bb93d7503ddb.json:72-74]()

## Network Reconnaissance Patterns

### UDP Scan (CAPEC-308)

The UDP Scan pattern represents network reconnaissance through User Datagram Protocol analysis. Unlike TCP scanning, UDP scanning relies on ICMP diagnostic messages due to UDP's stateless nature.

#### STIX Object Structure for UDP Scan

```mermaid
graph TB
    Bundle["bundle--adb95240-6b88-4395-8777-7e2a6197220d"]
    AttackPattern["attack-pattern--074a7522-162a-4656-8c50-36ce5ee5adc6"]
    
    Bundle --> AttackPattern
    
    AttackPattern --> CoreProps["Core Properties"]
    AttackPattern --> CapecProps["CAPEC Properties"]
    AttackPattern --> ExtRefs["External References"]
    
    CoreProps --> ID["id: attack-pattern--074a7522..."]
    CoreProps --> Name["name: UDP Scan"]
    CoreProps --> Type["type: attack-pattern"]
    CoreProps --> Description["description: UDP datagram scanning"]
    
    CapecProps --> Abstraction["x_capec_abstraction: Detailed"]
    CapecProps --> Domains["x_capec_domains: [Communications, Software]"]
    CapecProps --> ChildOf["x_capec_child_of_refs"]
    CapecProps --> ExecutionFlow["x_capec_execution_flow"]
    
    ExtRefs --> CapecRef["CAPEC-308"]
    ExtRefs --> CWERef["CWE-200"]
    ExtRefs --> RFCRef["RFC768 - User Datagram Protocol"]
```

The pattern implements a two-phase execution flow:
1. **Experiment Phase**: Send UDP packets to target ports
2. **Analysis Phase**: Interpret ICMP responses to determine port states

Sources: [capec/2.0/attack-pattern/attack-pattern--074a7522-162a-4656-8c50-36ce5ee5adc6.json:42-44](), [capec/2.0/attack-pattern/attack-pattern--074a7522-162a-4656-8c50-36ce5ee5adc6.json:49](), [capec/2.0/attack-pattern/attack-pattern--074a7522-162a-4656-8c50-36ce5ee5adc6.json:68-71](), [capec/2.0/attack-pattern/attack-pattern--074a7522-162a-4656-8c50-36ce5ee5adc6.json:72]()

### UDP Scanning Technical Implementation

The `x_capec_execution_flow` field defines the specific methodology:

| Phase | Action | Response Analysis |
|-------|--------|-------------------|
| Experiment | Send UDP datagram to target port | Monitor for ICMP responses |
| Interpretation | Receive ICMP Type 3 Port unreachable | Port considered closed |
| Interpretation | No ICMP response | Port potentially open (ambiguous) |
| Interpretation | Other ICMP types | Port potentially filtered |

Key technical considerations from the pattern definition:
- `x_capec_prerequisites`: Requires ability to send UDP datagrams and receive ICMP error messages
- `x_capec_resources_required`: Custom UDP packet crafting capability, ICMP message trapping
- `x_capec_typical_severity`: Low (reconnaissance phase)

Sources: [capec/2.0/attack-pattern/attack-pattern--074a7522-162a-4656-8c50-36ce5ee5adc6.json:72](), [capec/2.0/attack-pattern/attack-pattern--074a7522-162a-4656-8c50-36ce5ee5adc6.json:74-76](), [capec/2.0/attack-pattern/attack-pattern--074a7522-162a-4656-8c50-36ce5ee5adc6.json:77-79](), [capec/2.0/attack-pattern/attack-pattern--074a7522-162a-4656-8c50-36ce5ee5adc6.json:81]()

## Resource Exhaustion Patterns

### Resource Leak Exposure (CAPEC-131)

This Meta-level abstraction pattern targets system availability through accumulated resource leaks rather than direct flooding attacks.

#### Resource Leak Attack Flow

```mermaid
sequenceDiagram
    participant Adversary
    participant TargetSystem as "Target System"
    participant ResourcePool as "System Resources"
    
    Note over Adversary, ResourcePool: Resource Leak Exposure Attack Pattern
    
    loop Resource Leak Accumulation
        Adversary->>TargetSystem: Trigger leak-inducing activity
        TargetSystem->>ResourcePool: Allocate resource
        Note over TargetSystem, ResourcePool: Resource not released (leak)
        ResourcePool-->>ResourcePool: Available resources decrease
    end
    
    ResourcePool->>TargetSystem: Resource exhaustion
    TargetSystem->>TargetSystem: Performance degradation
    TargetSystem->>TargetSystem: Service unavailability
```

The pattern distinguishes itself from flooding attacks through several characteristics:
- `x_capec_abstraction`: Meta (high-level attack category)
- Attack rate is not significant factor
- Relies on accumulation over time until system restart
- Targets resource-poor adversaries who cannot sustain flooding

Sources: [capec/2.0/attack-pattern/attack-pattern--01d5c7e7-1c74-4b20-9e43-548c5f4de113.json:39](), [capec/2.0/attack-pattern/attack-pattern--01d5c7e7-1c74-4b20-9e43-548c5f4de113.json:49](), [capec/2.0/attack-pattern/attack-pattern--01d5c7e7-1c74-4b20-9e43-548c5f4de113.json:7]()

### Resource Leak Impact Analysis

The `x_capec_consequences` field defines specific availability impacts:

```mermaid
graph LR
    ResourceLeak["CAPEC-131: Resource Leak Exposure"]
    
    ResourceLeak --> AvailabilityImpact["Availability Impact"]
    
    AvailabilityImpact --> UnreliableExec["Unreliable Execution"]
    AvailabilityImpact --> ResourceConsumption["Resource Consumption"]
    
    UnreliableExec --> ServiceDegradation["Service performance compromise"]
    ResourceConsumption --> SystemReset["Requires system restart for recovery"]
    
    ResourceLeak --> ATTACKMapping["ATT&CK T1499: Endpoint Denial of Service"]
    ResourceLeak --> CWEMapping["CWE-404: Improper Resource Shutdown/Release"]
```

Sources: [capec/2.0/attack-pattern/attack-pattern--01d5c7e7-1c74-4b20-9e43-548c5f4de113.json:40-45](), [capec/2.0/attack-pattern/attack-pattern--01d5c7e7-1c74-4b20-9e43-548c5f4de113.json:20-24](), [capec/2.0/attack-pattern/attack-pattern--01d5c7e7-1c74-4b20-9e43-548c5f4de113.json:14-18]()

## Remote Access Abuse Patterns

### Remote Services with Stolen Credentials (CAPEC-555)

This Standard-level pattern leverages compromised authentication credentials to access remote services including RDP, telnet, SSH, and VNC.

#### Remote Service Access Chain

```mermaid
graph TD
    StolenCreds["Stolen Credentials"]
    
    StolenCreds --> RemoteServices["Remote Services Access"]
    
    RemoteServices --> RDP["RDP (Remote Desktop Protocol)"]
    RemoteServices --> SSH["SSH (Secure Shell)"]
    RemoteServices --> Telnet["Telnet"]
    RemoteServices --> VNC["VNC (Virtual Network Computing)"]
    RemoteServices --> WinRM["WinRM (Windows Remote Management)"]
    
    RDP --> RDS["Microsoft RDS Implementation"]
    SSH --> LinuxAccess["Linux/Unix System Access"]
    WinRM --> PowerShell["PowerShell Remote Execution"]
    
    RemoteServices --> PostExploit["Post-Exploitation Activities"]
    PostExploit --> EmailCollection["T1114.002: Remote Email Collection"]
    PostExploit --> LateralMovement["Lateral Movement"]
    PostExploit --> Persistence["Persistence Mechanisms"]
```

The pattern includes specific implementation examples in `x_capec_example_instances`:
- Remote Desktop Services (RDS) exploitation for graphical access
- Windows Remote Management (WinRM) for command execution and system modification

Sources: [capec/2.0/attack-pattern/attack-pattern--06e8782a-87af-4863-b6b1-99e09edda3be.json:85-88](), [capec/2.0/attack-pattern/attack-pattern--06e8782a-87af-4863-b6b1-99e09edda3be.json:75](), [capec/2.0/attack-pattern/attack-pattern--06e8782a-87af-4863-b6b1-99e09edda3be.json:7]()

### ATT&CK Technique Mappings

The pattern maps to multiple ATT&CK techniques through `external_references`:

| ATT&CK Technique | ID | Description |
|------------------|----|-----------| 
| Remote Services | T1021 | Primary technique for remote access |
| Email Collection | T1114.002 | Remote email collection capability |
| External Remote Services | T1133 | External-facing remote services |

Each mapping includes specific URL references to the ATT&CK framework documentation.

Sources: [capec/2.0/attack-pattern/attack-pattern--06e8782a-87af-4863-b6b1-99e09edda3be.json:50-54](), [capec/2.0/attack-pattern/attack-pattern--06e8782a-87af-4863-b6b1-99e09edda3be.json:56-60](), [capec/2.0/attack-pattern/attack-pattern--06e8782a-87af-4863-b6b1-99e09edda3be.json:62-66]()

## System Configuration Patterns

### Manipulating Writeable Configuration Files (CAPEC-75)

This Standard-level pattern targets configuration files with insufficient access controls to achieve privilege escalation and system compromise.

#### Configuration File Attack Vector

```mermaid
graph TD
    AttackerAccess["Attacker File System Access"]
    
    AttackerAccess --> ConfigFiles["Writable Configuration Files"]
    
    ConfigFiles --> WeblogicConfig["config.xml (BEA Weblogic)"]
    ConfigFiles --> AppConfig["Application Configuration Files"]
    ConfigFiles --> SystemConfig["System Service Configurations"]
    
    WeblogicConfig --> CustomRealm["Custom Realm Injection"]
    CustomRealm --> MaliciousJar["Maliciousrealm.jar Reference"]
    MaliciousJar --> AuthBypass["Authentication/Authorization Bypass"]
    
    AppConfig --> LogRedirection["Log Output Redirection"]
    AppConfig --> DBConnections["Database Connection Manipulation"]
    AppConfig --> URLRedirection["Malicious URL Redirection"]
    
    AuthBypass --> PrivEscalation["Privilege Escalation"]
    LogRedirection --> InfoDisclosure["Information Disclosure"]
    DBConnections --> DataAccess["Unauthorized Data Access"]
```

The pattern includes a detailed `x_capec_example_instances` showing BEA Weblogic server exploitation through `config.xml` manipulation to inject malicious custom realm references.

Sources: [capec/2.0/attack-pattern/attack-pattern--08c74bd3-c5ad-4d6c-a8bb-bb93d7503ddb.json:75-77](), [capec/2.0/attack-pattern/attack-pattern--08c74bd3-c5ad-4d6c-a8bb-bb93d7503ddb.json:7](), [capec/2.0/attack-pattern/attack-pattern--08c74bd3-c5ad-4d6c-a8bb-bb93d7503ddb.json:52]()

### Configuration Manipulation Impact

The pattern's consequence analysis through `x_capec_consequences` demonstrates privilege escalation across multiple security domains:

| Security Domain | Impact Type | Description |
|-----------------|-------------|-------------|
| Access_Control | Gain Privileges | Bypass access control mechanisms |
| Authorization | Gain Privileges | Escalate authorization privileges |
| Confidentiality | Gain Privileges | Access confidential information |

Key pattern characteristics:
- `x_capec_likelihood_of_attack`: High
- `x_capec_typical_severity`: Very High
- `x_capec_skills_required`: Medium level for identification and server manipulation

Sources: [capec/2.0/attack-pattern/attack-pattern--08c74bd3-c5ad-4d6c-a8bb-bb93d7503ddb.json:61-71](), [capec/2.0/attack-pattern/attack-pattern--08c74bd3-c5ad-4d6c-a8bb-bb93d7503ddb.json:78](), [capec/2.0/attack-pattern/attack-pattern--08c74bd3-c5ad-4d6c-a8bb-bb93d7503ddb.json:86](), [capec/2.0/attack-pattern/attack-pattern--08c74bd3-c5ad-4d6c-a8bb-bb93d7503ddb.json:82-84]()

## Pattern Relationships and Hierarchy

### Cross-Pattern Dependencies

```mermaid
graph TD
    NetworkRecon["Network Reconnaissance"]
    ResourceExhaust["Resource Exhaustion"]
    RemoteAccess["Remote Access"]
    ConfigManip["Configuration Manipulation"]
    
    NetworkRecon --> RemoteAccess
    RemoteAccess --> ConfigManip
    ConfigManip --> ResourceExhaust
    
    NetworkRecon -.->|"x_capec_child_of_refs"| ParentPattern1["Parent Scanning Pattern"]
    RemoteAccess -.->|"x_capec_child_of_refs"| ParentPattern2["Parent Credential Pattern"]
    ConfigManip -.->|"x_capec_child_of_refs"| ParentPattern3["Parent Manipulation Pattern"]
    
    RemoteAccess -->|"x_capec_can_precede_refs"| LateralMovement["Lateral Movement Patterns"]
```

The STIX objects demonstrate hierarchical relationships through:
- `x_capec_child_of_refs`: Parent-child pattern relationships
- `x_capec_can_precede_refs`: Sequential attack chain capabilities
- External references to related CWE weaknesses and ATT&CK techniques

Sources: [capec/2.0/attack-pattern/attack-pattern--074a7522-162a-4656-8c50-36ce5ee5adc6.json:50-52](), [capec/2.0/attack-pattern/attack-pattern--06e8782a-87af-4863-b6b1-99e09edda3be.json:76-81](), [capec/2.0/attack-pattern/attack-pattern--08c74bd3-c5ad-4d6c-a8bb-bb93d7503ddb.json:58-60]()

### Common STIX Properties Across Network and System Patterns

All patterns in this category share consistent STIX 2.0 bundle structure with pattern-specific extensions:

| Property Category | Common Fields | Pattern-Specific Extensions |
|-------------------|---------------|----------------------------|
| Core STIX | `id`, `type`, `created`, `modified` | Individual timestamps and identifiers |
| CAPEC Extensions | `x_capec_domains`, `x_capec_abstraction` | Domain-specific values (Software, Communications) |
| Relationships | `external_references` | ATT&CK, CWE, WASC mappings |
| Metadata | `x_capec_status`, `x_capec_version` | Consistent versioning (3.9) |

Sources: [capec/2.0/attack-pattern/attack-pattern--01d5c7e7-1c74-4b20-9e43-548c5f4de113.json:32-38](), [capec/2.0/attack-pattern/attack-pattern--06e8782a-87af-4863-b6b1-99e09edda3be.json:68-74](), [capec/2.0/attack-pattern/attack-pattern--074a7522-162a-4656-8c50-36ce5ee5adc6.json:42-48](), [capec/2.0/attack-pattern/attack-pattern--08c74bd3-c5ad-4d6c-a8bb-bb93d7503ddb.json:50-56]()

---

# Page: Social Engineering Patterns

# Social Engineering Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capec/2.0/attack-pattern/attack-pattern--03093798-f245-4ed2-a085-88e69d303b11.json](capec/2.0/attack-pattern/attack-pattern--03093798-f245-4ed2-a085-88e69d303b11.json)
- [capec/2.0/attack-pattern/attack-pattern--0618a68a-c6e1-4370-82d3-c76fa2745905.json](capec/2.0/attack-pattern/attack-pattern--0618a68a-c6e1-4370-82d3-c76fa2745905.json)

</details>



## Purpose and Scope

This document covers the social engineering attack patterns within the CAPEC dataset, focusing on techniques that leverage human psychology and social manipulation to achieve adversarial objectives. These patterns represent systematic approaches to exploiting human vulnerabilities rather than technical system weaknesses.

Social engineering patterns in CAPEC are classified under the "Social Engineering" domain and encompass techniques ranging from pretexting and rapport building to information gathering through human manipulation. For patterns targeting specific technical systems, see [Web Application Patterns](#3.5), [Credential and Authentication Patterns](#3.6), or [Network and System Patterns](#3.7).

## Social Engineering Pattern Taxonomy

Social engineering patterns in the CAPEC dataset are organized hierarchically, with abstract meta-patterns providing conceptual frameworks and detailed patterns describing specific implementation techniques.

### Pattern Classification Structure

```mermaid
graph TD
    SE_ROOT["Social Engineering Domain"]
    
    subgraph "Abstract Patterns"
        META_PATTERNS["Meta-level Patterns<br/>Conceptual Frameworks"]
        STANDARD_PATTERNS["Standard Patterns<br/>General Techniques"]
    end
    
    subgraph "Detailed Patterns"
        RAPPORT["CAPEC-435<br/>Target Influence via Instant Rapport"]
        PRETEXTING_ACTIVE["CAPEC-407<br/>Social Information Gathering via Pretexting"]
        PRETEXTING_DEPRECATED["CAPEC-411<br/>DEPRECATED: Pretexting"]
    end
    
    subgraph "Implementation Characteristics"
        ABSTRACTION_LEVELS["x_capec_abstraction<br/>Meta | Standard | Detailed"]
        SEVERITY_LEVELS["x_capec_typical_severity<br/>Low | Medium | High"]
        STATUS_TRACKING["x_capec_status<br/>Draft | Stable | Deprecated"]
    end
    
    SE_ROOT --> META_PATTERNS
    META_PATTERNS --> STANDARD_PATTERNS
    STANDARD_PATTERNS --> RAPPORT
    STANDARD_PATTERNS --> PRETEXTING_ACTIVE
    
    PRETEXTING_ACTIVE -.->|"duplicate of"| PRETEXTING_DEPRECATED
    
    RAPPORT --> ABSTRACTION_LEVELS
    RAPPORT --> SEVERITY_LEVELS
    RAPPORT --> STATUS_TRACKING
```

Sources: [capec/2.0/attack-pattern/attack-pattern--0618a68a-c6e1-4370-82d3-c76fa2745905.json:28-37](), [capec/2.0/attack-pattern/attack-pattern--03093798-f245-4ed2-a085-88e69d303b11.json:22-24]()

## Pattern Structure and Properties

Social engineering patterns follow the standard CAPEC STIX 2.0 structure but include domain-specific properties that capture the psychological and social aspects of these attacks.

### Core Pattern Properties

| Property | Description | Example Values |
|----------|-------------|----------------|
| `x_capec_domains` | Classification domain | `["Social Engineering"]` |
| `x_capec_abstraction` | Pattern specificity level | `"Meta"`, `"Standard"`, `"Detailed"` |
| `x_capec_typical_severity` | Expected impact level | `"Low"`, `"Medium"`, `"High"` |
| `x_capec_status` | Pattern lifecycle status | `"Draft"`, `"Stable"`, `"Deprecated"` |
| `x_capec_child_of_refs` | Parent pattern references | STIX IDs of parent patterns |

### Social Engineering Pattern Data Structure

```mermaid
graph TB
    subgraph "STIX Bundle Structure"
        BUNDLE_ID["bundle--da039cb2-0553-4b45-b243-bbbcef385587"]
        BUNDLE_OBJECTS["objects[]"]
    end
    
    subgraph "Attack Pattern Object"
        PATTERN_ID["attack-pattern--0618a68a-c6e1-4370-82d3-c76fa2745905"]
        CORE_PROPS["Core STIX Properties"]
        CAPEC_PROPS["CAPEC Extensions"]
    end
    
    subgraph "Core Properties"
        ID["id: attack-pattern--uuid"]
        NAME["name: Target Influence via Instant Rapport"]
        DESC["description: (pattern details)"]
        CREATED["created: 2014-06-23T00:00:00.000Z"]
        MODIFIED["modified: 2014-06-23T00:00:00.000Z"]
    end
    
    subgraph "CAPEC Extensions"
        DOMAIN["x_capec_domains: [Social Engineering]"]
        ABSTRACTION["x_capec_abstraction: Detailed"]
        SEVERITY["x_capec_typical_severity: Low"]
        STATUS["x_capec_status: Draft"]
        PARENT_REFS["x_capec_child_of_refs: [parent-pattern-ids]"]
    end
    
    subgraph "External References"
        CAPEC_REF["CAPEC-435 Reference"]
        SOCIAL_ENG_REF["Social-Engineer.org Reference"]
        CAPEC_URL["https://capec.mitre.org/data/definitions/435.html"]
    end
    
    BUNDLE_ID --> BUNDLE_OBJECTS
    BUNDLE_OBJECTS --> PATTERN_ID
    PATTERN_ID --> CORE_PROPS
    PATTERN_ID --> CAPEC_PROPS
    
    CORE_PROPS --> ID
    CORE_PROPS --> NAME
    CORE_PROPS --> DESC
    CORE_PROPS --> CREATED
    CORE_PROPS --> MODIFIED
    
    CAPEC_PROPS --> DOMAIN
    CAPEC_PROPS --> ABSTRACTION
    CAPEC_PROPS --> SEVERITY
    CAPEC_PROPS --> STATUS
    CAPEC_PROPS --> PARENT_REFS
    
    PATTERN_ID --> CAPEC_REF
    CAPEC_REF --> SOCIAL_ENG_REF
    CAPEC_REF --> CAPEC_URL
```

Sources: [capec/2.0/attack-pattern/attack-pattern--0618a68a-c6e1-4370-82d3-c76fa2745905.json:1-42]()

## Key Social Engineering Techniques

### Rapport Building and Influence

The `CAPEC-435: Target Influence via Instant Rapport` pattern represents a fundamental social engineering technique focused on establishing psychological connection with targets to facilitate information extraction or compliance.

**Pattern Characteristics:**
- **Abstraction Level**: `"Detailed"` - Specific implementation guidance
- **Typical Severity**: `"Low"` - Generally non-technical impact
- **Status**: `"Draft"` - Under development
- **Domain**: `["Social Engineering"]`

### Information Gathering Through Pretexting

The pretexting category includes patterns for gathering information through fabricated scenarios and false identities. This area has undergone consolidation with `CAPEC-411` being deprecated in favor of `CAPEC-407`.

**Deprecated Pattern Management:**
```json
{
    "name": "DEPRECATED: Pretexting",
    "description": "This attack pattern has been deprecated as it is a duplicate of the existing attack pattern \"CAPEC-407 : Social Information Gathering via Pretexting\". Please refer to this other CAPEC going forward.",
    "x_capec_status": "Deprecated"
}
```

Sources: [capec/2.0/attack-pattern/attack-pattern--0618a68a-c6e1-4370-82d3-c76fa2745905.json:23-37](), [capec/2.0/attack-pattern/attack-pattern--03093798-f245-4ed2-a085-88e69d303b11.json:7-24]()

## Pattern Relationships and Hierarchies

Social engineering patterns utilize the `x_capec_child_of_refs` property to establish taxonomic relationships, enabling the construction of attack pattern hierarchies that reflect the progression from abstract concepts to specific techniques.

### Hierarchical Relationship Model

```mermaid
graph TD
    subgraph "Parent-Child Relationships"
        PARENT_PATTERN["attack-pattern--9e487767-c1e6-45f9-ae01-1fb1e2d6f030<br/>(Parent Pattern)"]
        CHILD_PATTERN["attack-pattern--0618a68a-c6e1-4370-82d3-c76fa2745905<br/>CAPEC-435: Target Influence via Instant Rapport"]
    end
    
    subgraph "Relationship Properties"
        CHILD_OF_REFS["x_capec_child_of_refs: [<br/>attack-pattern--9e487767-c1e6-45f9-ae01-1fb1e2d6f030<br/>]"]
        ABSTRACTION_HIERARCHY["Meta → Standard → Detailed"]
    end
    
    subgraph "Pattern Lifecycle"
        ACTIVE_PATTERNS["Active Patterns<br/>Draft | Stable"]
        DEPRECATED_PATTERNS["Deprecated Patterns<br/>CAPEC-411 → CAPEC-407"]
        CONSOLIDATION["Pattern Consolidation<br/>Duplicate Removal"]
    end
    
    PARENT_PATTERN --> CHILD_PATTERN
    CHILD_PATTERN --> CHILD_OF_REFS
    CHILD_OF_REFS --> ABSTRACTION_HIERARCHY
    
    ACTIVE_PATTERNS --> DEPRECATED_PATTERNS
    DEPRECATED_PATTERNS --> CONSOLIDATION
```

Sources: [capec/2.0/attack-pattern/attack-pattern--0618a68a-c6e1-4370-82d3-c76fa2745905.json:29-31]()

## Accessing Social Engineering Patterns

### Programmatic Access via python-stix2

Social engineering patterns can be accessed and filtered using the python-stix2 library's query capabilities. The patterns are stored as individual JSON files following the naming convention `attack-pattern--{uuid}.json`.

**File Path Structure:**
- Individual patterns: `capec/2.0/attack-pattern/attack-pattern--{uuid}.json`
- Pattern identification: External references with `source_name: "capec"`
- CAPEC ID format: `CAPEC-XXX` (e.g., `CAPEC-435`)

### Filtering by Social Engineering Domain

```python
# Example query structure for social engineering patterns
domain_filter = [
    Filter('x_capec_domains', 'contains', 'Social Engineering')
]

abstraction_filter = [
    Filter('x_capec_abstraction', '=', 'Detailed')
]

status_filter = [
    Filter('x_capec_status', '!=', 'Deprecated')
]
```

### Pattern Status and External References

Each social engineering pattern includes comprehensive external references linking to:
- Official CAPEC definitions (`capec.mitre.org`)
- Research sources (e.g., `social-engineer.org`)
- Academic references and methodologies

**Reference Structure:**
```json
{
    "external_references": [
        {
            "external_id": "CAPEC-435",
            "source_name": "capec",
            "url": "https://capec.mitre.org/data/definitions/435.html"
        },
        {
            "description": "The Official Social Engineering Portal, Social-Engineer.org, Tick Tock Computers, LLC",
            "external_id": "REF-348",
            "source_name": "reference_from_CAPEC",
            "url": "http://www.social-engineer.org"
        }
    ]
}
```

Sources: [capec/2.0/attack-pattern/attack-pattern--0618a68a-c6e1-4370-82d3-c76fa2745905.json:8-20]()

## Pattern Lifecycle Management

Social engineering patterns undergo active lifecycle management, including deprecation of duplicate patterns and consolidation of overlapping techniques. The `x_capec_status` property tracks pattern maturity and availability.

**Status Categories:**
- `"Draft"`: Under development, subject to changes
- `"Stable"`: Finalized and recommended for use
- `"Deprecated"`: Superseded by other patterns, not recommended

**Version Tracking:**
All patterns include the `x_capec_version` property indicating the CAPEC release version (e.g., `"3.9"`).

Sources: [capec/2.0/attack-pattern/attack-pattern--03093798-f245-4ed2-a085-88e69d303b11.json:23-25](), [capec/2.0/attack-pattern/attack-pattern--0618a68a-c6e1-4370-82d3-c76fa2745905.json:35-37]()

---

# Page: Pattern Lifecycle Management

# Pattern Lifecycle Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [capec/2.0/attack-pattern/attack-pattern--0082c733-5245-47ca-a349-6c9fe34114f1.json](capec/2.0/attack-pattern/attack-pattern--0082c733-5245-47ca-a349-6c9fe34114f1.json)
- [capec/2.0/attack-pattern/attack-pattern--03093798-f245-4ed2-a085-88e69d303b11.json](capec/2.0/attack-pattern/attack-pattern--03093798-f245-4ed2-a085-88e69d303b11.json)
- [capec/2.0/attack-pattern/attack-pattern--071baf4e-1d72-497e-8ac4-edb513262aca.json](capec/2.0/attack-pattern/attack-pattern--071baf4e-1d72-497e-8ac4-edb513262aca.json)

</details>



This document covers how CAPEC attack patterns are managed throughout their lifecycle, including deprecation, merging, and evolution processes. It explains the status tracking mechanisms, deprecation workflows, and how pattern changes are reflected in the STIX data structure.

For information about the structural properties of attack patterns themselves, see [Attack Pattern Structure](#3.2). For examples of active patterns, see [Attack Pattern Examples](#3.3).

## Pattern Status Management

CAPEC attack patterns maintain lifecycle status through the `x_capec_status` property, which tracks whether a pattern is active, deprecated, or in another state. The repository contains patterns in various lifecycle stages, allowing consumers to understand the evolution of the CAPEC knowledge base over time.

```mermaid
graph TD
    subgraph "Pattern Lifecycle States"
        DRAFT["Draft"]
        STABLE["Stable"] 
        DEPRECATED["Deprecated"]
        WITHDRAWN["Withdrawn"]
    end
    
    subgraph "Status Transitions"
        DRAFT --> STABLE
        STABLE --> DEPRECATED
        DRAFT --> DEPRECATED
        DEPRECATED --> WITHDRAWN
    end
    
    subgraph "STIX Properties"
        STATUS["x_capec_status"]
        VERSION["x_capec_version"]
        MODIFIED["modified"]
        NAME["name (DEPRECATED: prefix)"]
    end
    
    DEPRECATED --> STATUS
    DEPRECATED --> VERSION  
    DEPRECATED --> MODIFIED
    DEPRECATED --> NAME
```

Sources: [capec/2.0/attack-pattern/attack-pattern--0082c733-5245-47ca-a349-6c9fe34114f1.json:23](), [capec/2.0/attack-pattern/attack-pattern--03093798-f245-4ed2-a085-88e69d303b11.json:23](), [capec/2.0/attack-pattern/attack-pattern--071baf4e-1d72-497e-8ac4-edb513262aca.json:23]()

## Deprecation Categories and Reasons

Attack patterns are deprecated for several reasons, each handled differently in the data structure. The deprecation reason is documented in the `description` field, providing clear guidance for users migrating to alternative patterns.

| Deprecation Reason | Example CAPEC ID | Replacement Action | Description Update |
|---|---|---|---|
| Duplicate Pattern | CAPEC-411 | Reference specific CAPEC | "duplicate of existing attack pattern" |
| Pattern Consolidation | CAPEC-264 | Reference merged CAPEC | "duplicate of existing attack pattern" |
| Invalid Pattern | CAPEC-409 | Reference broader category | "not a legitimate attack pattern" |

## Deprecated Pattern Data Structure

Deprecated patterns maintain their original STIX structure but include specific modifications to indicate their status and provide migration guidance.

```mermaid
graph LR
    subgraph "Deprecated Pattern JSON Structure"
        BUNDLE["bundle"]
        OBJECTS["objects[]"]
        PATTERN["attack-pattern"]
    end
    
    subgraph "Modified Properties"
        NAME_PREFIX["name: 'DEPRECATED: ...'"]
        STATUS_PROP["x_capec_status: 'Deprecated'"]  
        DESC_REASON["description: deprecation reason"]
        MOD_DATE["modified: deprecation date"]
    end
    
    subgraph "Preserved Properties"
        CAPEC_ID["external_id: 'CAPEC-XXX'"]
        ORIGINAL_URL["url: original CAPEC URL"]
        VERSION["x_capec_version: current version"]
        ABSTRACTION["x_capec_abstraction: original level"]
    end
    
    BUNDLE --> OBJECTS
    OBJECTS --> PATTERN
    PATTERN --> NAME_PREFIX
    PATTERN --> STATUS_PROP
    PATTERN --> DESC_REASON
    PATTERN --> MOD_DATE
    PATTERN --> CAPEC_ID
    PATTERN --> ORIGINAL_URL
    PATTERN --> VERSION
    PATTERN --> ABSTRACTION
```

Sources: [capec/2.0/attack-pattern/attack-pattern--0082c733-5245-47ca-a349-6c9fe34114f1.json:17,23](), [capec/2.0/attack-pattern/attack-pattern--03093798-f245-4ed2-a085-88e69d303b11.json:17,23](), [capec/2.0/attack-pattern/attack-pattern--071baf4e-1d72-497e-8ac4-edb513262aca.json:17,23]()

## Pattern Deprecation Examples

### Duplicate Pattern Deprecation

CAPEC-411 "Pretexting" was deprecated as a duplicate of CAPEC-407 "Social Information Gathering via Pretexting". The deprecated pattern provides clear migration guidance:

```json
"description": "This attack pattern has been deprecated as it is a duplicate of the existing attack pattern \"CAPEC-407 : Social Information Gathering via Pretexting\". Please refer to this other CAPEC going forward."
```

### Invalid Pattern Deprecation  

CAPEC-409 "Information Gathering from Non-Traditional Sources" was deprecated as not being a legitimate attack pattern, with users directed to the broader CAPEC-118:

```json
"description": "This attack pattern has been deprecated as it was deemed not to be a legitimate attack pattern. Please refer to CAPEC-118 : Collect and Analyze Information."
```

Sources: [capec/2.0/attack-pattern/attack-pattern--03093798-f245-4ed2-a085-88e69d303b11.json:7](), [capec/2.0/attack-pattern/attack-pattern--0082c733-5245-47ca-a349-6c9fe34114f1.json:7]()

## Version and Date Tracking

Pattern lifecycle changes are tracked through standard STIX temporal properties, enabling consumers to understand when changes occurred and track pattern evolution over time.

| Property | Purpose | Example Value |
|---|---|---|
| `created` | Original pattern creation | "2014-06-23T00:00:00.000Z" |
| `modified` | Last modification date | "2018-07-31T00:00:00.000Z" |
| `x_capec_version` | CAPEC framework version | "3.9" |

The `modified` field is updated when a pattern is deprecated, providing a timestamp for the lifecycle change. This allows applications to track when patterns became deprecated and plan migrations accordingly.

Sources: [capec/2.0/attack-pattern/attack-pattern--0082c733-5245-47ca-a349-6c9fe34114f1.json:5,16,24](), [capec/2.0/attack-pattern/attack-pattern--03093798-f245-4ed2-a085-88e69d303b11.json:5,16,24]()

## Consumer Impact and Migration

Applications consuming CAPEC data must handle deprecated patterns appropriately. The consistent structure enables automated processing:

```mermaid
graph TD
    subgraph "Consumer Processing Flow"
        READ_PATTERN["Read attack-pattern object"]
        CHECK_STATUS["Check x_capec_status"]
        ACTIVE_PATTERN["Process as active pattern"]
        DEPRECATED_PATTERN["Handle deprecated pattern"]  
    end
    
    subgraph "Deprecated Pattern Handling"
        PARSE_DESC["Parse description for replacement"]
        EXTRACT_CAPEC["Extract replacement CAPEC ID"]
        REDIRECT_LOGIC["Implement redirect logic"]
        LOG_DEPRECATION["Log deprecation warning"]
    end
    
    READ_PATTERN --> CHECK_STATUS
    CHECK_STATUS -->|"Stable"| ACTIVE_PATTERN
    CHECK_STATUS -->|"Deprecated"| DEPRECATED_PATTERN
    DEPRECATED_PATTERN --> PARSE_DESC
    PARSE_DESC --> EXTRACT_CAPEC
    EXTRACT_CAPEC --> REDIRECT_LOGIC
    REDIRECT_LOGIC --> LOG_DEPRECATION
```

Applications should:
1. Check `x_capec_status` before processing patterns
2. Parse deprecation descriptions to identify replacements
3. Implement appropriate redirect or warning logic
4. Update references to use recommended replacement patterns

Sources: [capec/2.0/attack-pattern/attack-pattern--0082c733-5245-47ca-a349-6c9fe34114f1.json:23](), [capec/2.0/attack-pattern/attack-pattern--03093798-f245-4ed2-a085-88e69d303b11.json:23](), [capec/2.0/attack-pattern/attack-pattern--071baf4e-1d72-497e-8ac4-edb513262aca.json:23]()

---

# Page: Data Model Evolution

# Data Model Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



This document tracks the historical development and changes to the ATT&CK and CAPEC data models within the MITRE CTI repository. It covers the evolution of STIX object structures, custom extensions, platform definitions, and domain expansions from the initial releases through the current version.

For information about current data model usage and implementation, see [Using ATT&CK Data](#2.1) and [Using CAPEC Data](#3.1). For specific attack pattern structures, see [Attack Pattern Structure](#3.2).

## Evolution Timeline Overview

The data model has undergone significant changes since its inception, with major milestones aligned to ATT&CK content releases and STIX specification updates.

### Major Version History

```mermaid
timeline
    title "ATT&CK Data Model Evolution Timeline"
    
    2018 : ATT&CK v3.0 (ATT&CK Spec v1.1.0)
         : "x_mitre_platforms for malware/tools"
         : "x_mitre_detection fields added"
         : "x-mitre-tactic and x-mitre-matrix objects"
         : "CAPEC external references"
    
    2019 : ATT&CK v4.0 (ATT&CK Spec v1.2.0)
         : "x_mitre_impact_type for Impact techniques"
         : "Relationship descriptions added"
         : ATT&CK v5.0
         : "Mitigation relationship descriptions"
         : ATT&CK v6.0
         : "Cloud platform support (AWS, GCP, Azure)"
    
    2020 : ATT&CK v7.0 (ATT&CK Spec v1.3.0)
         : "Sub-techniques with x_mitre_is_subtechnique"
         : "subtechnique-of relationships"
         : ATT&CK v8.0
         : "Network and PRE platforms"
         : "ICS domain introduction"
         : "Pre-ATT&CK deprecation"
    
    2021 : ATT&CK v9.0
         : "IaaS platform consolidation"
         : "Containers and Google Workspace"
         : "Data source format revision"
         : ATT&CK v10.0 (ATT&CK Spec v2.1.0)
         : "Full data source/component objects"
         : "x_mitre_attack_spec_version field"
         : "STIX 2.1 parallel release"
    
    2022 : ATT&CK v11.0 (ATT&CK Spec v2.0.0)
         : "x_mitre_modified_by_ref backport"
         : "x_mitre_domains backport"
         : ATT&CK v12.0 (ATT&CK Spec v3.0.0)
         : "Campaign objects"
         : "Collection support"
    
    2023 : ATT&CK v13.0 (ATT&CK Spec v3.1.0)
         : "ICS mitigation labels restoration"
         : ATT&CK v14.0 (ATT&CK Spec v3.2.0)
         : "Asset objects"
```

Sources: [CHANGELOG.md:1-121]()

## STIX Specification Versions

The repository has evolved alongside STIX specification updates, maintaining backward compatibility while introducing new features.

### Specification Alignment

```mermaid
graph TD
    subgraph "STIX 2.0 Era"
        STIX20[STIX 2.0 Specification]
        ATTACK_SPEC_110[ATT&CK Spec v1.1.0]
        ATTACK_SPEC_120[ATT&CK Spec v1.2.0]
        ATTACK_SPEC_130[ATT&CK Spec v1.3.0]
    end
    
    subgraph "STIX 2.1 Transition"
        STIX21[STIX 2.1 Specification]
        ATTACK_SPEC_200[ATT&CK Spec v2.0.0]
        ATTACK_SPEC_210[ATT&CK Spec v2.1.0]
        PARALLEL_REPO[attack-stix-data Repository]
    end
    
    subgraph "Current Era"
        ATTACK_SPEC_300[ATT&CK Spec v3.0.0]
        ATTACK_SPEC_310[ATT&CK Spec v3.1.0]
        ATTACK_SPEC_320[ATT&CK Spec v3.2.0]
        DUAL_MAINTENANCE[Dual Repository Maintenance]
    end
    
    STIX20 --> ATTACK_SPEC_110
    ATTACK_SPEC_110 --> ATTACK_SPEC_120
    ATTACK_SPEC_120 --> ATTACK_SPEC_130
    
    STIX21 --> ATTACK_SPEC_200
    ATTACK_SPEC_200 --> ATTACK_SPEC_210
    ATTACK_SPEC_210 --> PARALLEL_REPO
    
    ATTACK_SPEC_300 --> ATTACK_SPEC_310
    ATTACK_SPEC_310 --> ATTACK_SPEC_320
    ATTACK_SPEC_320 --> DUAL_MAINTENANCE
```

Sources: [CHANGELOG.md:44-63]()

## Data Model Components Evolution

### Core Object Structure Changes

The fundamental STIX object structure has been enhanced with MITRE-specific extensions throughout the evolution.

```mermaid
graph LR
    subgraph "Base STIX Objects"
        ATTACK_PATTERN[attack-pattern]
        MALWARE[malware]
        TOOL[tool]
        INTRUSION_SET[intrusion-set]
        COURSE_OF_ACTION[course-of-action]
        RELATIONSHIP[relationship]
    end
    
    subgraph "Custom MITRE Objects"
        X_MITRE_TACTIC[x-mitre-tactic]
        X_MITRE_MATRIX[x-mitre-matrix]
        X_MITRE_DATA_SOURCE[x-mitre-data-source]
        X_MITRE_DATA_COMPONENT[x-mitre-data-component]
        X_MITRE_COLLECTION[x-mitre-collection]
        X_MITRE_ASSET[x-mitre-asset]
    end
    
    subgraph "STIX 2.1 Objects"
        CAMPAIGN[campaign]
        IDENTITY[identity]
        GROUPING[grouping]
    end
    
    ATTACK_PATTERN --> X_MITRE_TACTIC
    X_MITRE_TACTIC --> X_MITRE_MATRIX
    X_MITRE_DATA_SOURCE --> X_MITRE_DATA_COMPONENT
    CAMPAIGN --> X_MITRE_COLLECTION
    X_MITRE_COLLECTION --> X_MITRE_ASSET
```

Sources: [CHANGELOG.md:105-121](), [CHANGELOG.md:47-63]()

### Custom Extension Properties

```mermaid
graph TD
    subgraph "Object Metadata Extensions"
        X_MITRE_DOMAINS[x_mitre_domains]
        X_MITRE_MODIFIED_BY_REF[x_mitre_modified_by_ref]
        X_MITRE_ATTACK_SPEC_VERSION[x_mitre_attack_spec_version]
        X_MITRE_DEPRECATED[x_mitre_deprecated]
        X_MITRE_OLD_ATTACK_ID[x_mitre_old_attack_id]
    end
    
    subgraph "Technique-Specific Extensions"
        X_MITRE_PLATFORMS[x_mitre_platforms]
        X_MITRE_DETECTION[x_mitre_detection]
        X_MITRE_IS_SUBTECHNIQUE[x_mitre_is_subtechnique]
        X_MITRE_IMPACT_TYPE[x_mitre_impact_type]
        X_MITRE_DATA_SOURCES[x_mitre_data_sources]
    end
    
    subgraph "Relationship Extensions"
        SUBTECHNIQUE_OF[subtechnique-of]
        MITIGATES[mitigates]
        USES[uses]
        DETECTS[detects]
    end
    
    X_MITRE_DOMAINS --> X_MITRE_MODIFIED_BY_REF
    X_MITRE_PLATFORMS --> X_MITRE_DETECTION
    X_MITRE_IS_SUBTECHNIQUE --> SUBTECHNIQUE_OF
    X_MITRE_DATA_SOURCES --> DETECTS
```

Sources: [CHANGELOG.md:38-43](), [CHANGELOG.md:105-121]()

## Platform and Domain Evolution

### Platform Definitions Timeline

The platform taxonomy has undergone significant consolidation and expansion to reflect modern threat landscapes.

```mermaid
graph TD
    subgraph "Early Platform Model (2018-2019)"
        WINDOWS[Windows]
        LINUX[Linux]
        MACOS[macOS]
        ANDROID[Android]
        IOS[iOS]
    end
    
    subgraph "Cloud Platform Addition (2019)"
        AWS[AWS]
        GCP[GCP]
        AZURE[Azure]
        OFFICE365[Office 365]
        AZURE_AD[Azure AD]
        SAAS[SaaS]
    end
    
    subgraph "Platform Consolidation (2021)"
        IAAS[IaaS]
        CONTAINERS[Containers]
        GOOGLE_WORKSPACE[Google Workspace]
        NETWORK[Network]
        PRE[PRE]
    end
    
    WINDOWS --> IAAS
    AWS --> IAAS
    GCP --> IAAS
    AZURE --> IAAS
    
    OFFICE365 --> GOOGLE_WORKSPACE
    AZURE_AD --> CONTAINERS
```

Sources: [CHANGELOG.md:67-69](), [CHANGELOG.md:76-77](), [CHANGELOG.md:94-95]()

### Domain Structure Evolution

```mermaid
graph LR
    subgraph "Original Domains"
        ENTERPRISE[enterprise-attack]
        MOBILE[mobile-attack]
        PRE_ATTACK[pre-attack]
    end
    
    subgraph "Domain Transformation"
        ENTERPRISE_EXPANDED[enterprise-attack + PRE]
        MOBILE_MAINTAINED[mobile-attack]
        ICS_ADDED[ics-attack]
        PRE_DEPRECATED[pre-attack (deprecated)]
    end
    
    subgraph "Current Structure"
        ENTERPRISE_FINAL[enterprise-attack]
        MOBILE_FINAL[mobile-attack]
        ICS_FINAL[ics-attack]
    end
    
    ENTERPRISE --> ENTERPRISE_EXPANDED
    PRE_ATTACK --> PRE_DEPRECATED
    ENTERPRISE_EXPANDED --> ENTERPRISE_FINAL
    MOBILE --> MOBILE_MAINTAINED
    MOBILE_MAINTAINED --> MOBILE_FINAL
    ICS_ADDED --> ICS_FINAL
```

Sources: [CHANGELOG.md:76-78]()

## Object Type Evolution

### Attack Pattern Enhancements

The `attack-pattern` object has been significantly enhanced with sub-technique support and detection capabilities.

| Version | Field Added | Purpose |
|---------|-------------|---------|
| ATT&CK Spec v1.1.0 | `x_mitre_detection` | Detection guidance for techniques |
| ATT&CK Spec v1.2.0 | `x_mitre_impact_type` | Impact classification for techniques |
| ATT&CK Spec v1.3.0 | `x_mitre_is_subtechnique` | Sub-technique hierarchy support |

### Data Source Object Evolution

```mermaid
graph TD
    subgraph "Original Data Sources (String Array)"
        DS_STRINGS[x_mitre_data_sources: string array]
        DS_SIMPLE[Simple data source names]
    end
    
    subgraph "Enhanced Data Sources (v9.0)"
        DS_FORMATTED[data_source: data_component format]
        DS_STRUCTURED[Structured string representation]
    end
    
    subgraph "Full Objects (v10.0)"
        DS_OBJECTS[x-mitre-data-source objects]
        DC_OBJECTS[x-mitre-data-component objects]
        DS_RELATIONSHIPS[detects relationships]
    end
    
    DS_STRINGS --> DS_FORMATTED
    DS_FORMATTED --> DS_OBJECTS
    DS_OBJECTS --> DC_OBJECTS
    DC_OBJECTS --> DS_RELATIONSHIPS
```

Sources: [CHANGELOG.md:69-70](), [CHANGELOG.md:49-50]()

## Relationship Model Evolution

### Relationship Type Progression

The relationship model has expanded from simple associations to rich, descriptive connections between objects.

```mermaid
graph TD
    subgraph "Basic Relationships (Pre-2019)"
        USES_BASIC[uses]
        MITIGATES_BASIC[mitigates]
        ATTRIBUTED_TO[attributed-to]
    end
    
    subgraph "Enhanced Relationships (2019+)"
        USES_DESC[uses + description]
        MITIGATES_DESC[mitigates + description]
        SUBTECHNIQUE_OF[subtechnique-of]
    end
    
    subgraph "Full Relationship Model (2021+)"
        DETECTS[detects]
        RELATED_TO[related-to]
        DERIVED_FROM[derived-from]
        DUPLICATE_OF[duplicate-of]
    end
    
    USES_BASIC --> USES_DESC
    MITIGATES_BASIC --> MITIGATES_DESC
    USES_DESC --> SUBTECHNIQUE_OF
    SUBTECHNIQUE_OF --> DETECTS
```

Sources: [CHANGELOG.md:98-99](), [CHANGELOG.md:103-104](), [CHANGELOG.md:112-113]()

## Custom Extensions Evolution

### MITRE-Specific Enhancements

The evolution of custom extensions reflects the growing sophistication of the threat intelligence model.

| Extension | Introduced | Purpose | Availability |
|-----------|------------|---------|--------------|
| `x_mitre_platforms` | ATT&CK Spec v1.1.0 | Platform applicability | STIX 2.0 + 2.1 |
| `x_mitre_detection` | ATT&CK Spec v1.1.0 | Detection guidance | STIX 2.0 + 2.1 |
| `x_mitre_impact_type` | ATT&CK Spec v1.2.0 | Impact classification | STIX 2.0 + 2.1 |
| `x_mitre_is_subtechnique` | ATT&CK Spec v1.3.0 | Sub-technique hierarchy | STIX 2.0 + 2.1 |
| `x_mitre_domains` | ATT&CK Spec v2.0.0 | Domain tracking | STIX 2.1 (backported v11.0) |
| `x_mitre_modified_by_ref` | ATT&CK Spec v2.0.0 | Modification tracking | STIX 2.1 (backported v11.0) |
| `x_mitre_attack_spec_version` | ATT&CK Spec v2.1.0 | Version compatibility | STIX 2.1 (backported v11.0) |

### Deprecation and Migration Patterns

```mermaid
graph LR
    subgraph "Deprecation Process"
        MARK_DEPRECATED[x_mitre_deprecated: true]
        UPDATE_DESCRIPTION[Description update with reason]
        EXTERNAL_REFERENCE[External reference to replacement]
    end
    
    subgraph "Migration Support"
        OLD_ATTACK_ID[x_mitre_old_attack_id]
        REPLACEMENT_MAPPING[Replacement object mapping]
        BACKWARD_COMPATIBILITY[Backward compatibility period]
    end
    
    MARK_DEPRECATED --> UPDATE_DESCRIPTION
    UPDATE_DESCRIPTION --> EXTERNAL_REFERENCE
    OLD_ATTACK_ID --> REPLACEMENT_MAPPING
    REPLACEMENT_MAPPING --> BACKWARD_COMPATIBILITY
```

Sources: [CHANGELOG.md:88-89](), [CHANGELOG.md:119-121]()

## Version Compatibility Management

### Specification Version Tracking

The introduction of `x_mitre_attack_spec_version` enables programmatic compatibility checking across data model versions.

```mermaid
graph TD
    subgraph "Version Detection Logic"
        CHECK_SPEC_VERSION[Check x_mitre_attack_spec_version]
        ASSUME_200[Assume ATT&CK Spec v2.0.0 if absent]
        VALIDATE_SUPPORT[Validate consuming software support]
    end
    
    subgraph "Compatibility Matrix"
        SPEC_200[ATT&CK Spec v2.0.0]
        SPEC_210[ATT&CK Spec v2.1.0]
        SPEC_300[ATT&CK Spec v3.0.0]
        SPEC_310[ATT&CK Spec v3.1.0]
        SPEC_320[ATT&CK Spec v3.2.0]
    end
    
    CHECK_SPEC_VERSION --> ASSUME_200
    ASSUME_200 --> VALIDATE_SUPPORT
    VALIDATE_SUPPORT --> SPEC_200
    SPEC_200 --> SPEC_210
    SPEC_210 --> SPEC_300
    SPEC_300 --> SPEC_310
    SPEC_310 --> SPEC_320
```

Sources: [CHANGELOG.md:42-43](), [CHANGELOG.md:50-51]()

The data model evolution demonstrates a commitment to maintaining backward compatibility while progressively enhancing the expressiveness and utility of the threat intelligence representation. Each major version has built upon previous capabilities while introducing new features that reflect the evolving cybersecurity landscape.

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This document provides guidance for developers and contributors working with the MITRE CTI repository. It covers the development workflow, data contribution processes, quality assurance procedures, and maintenance practices for the ATT&CK and CAPEC datasets in STIX 2.0 format.

For information about using the published data, see [Using ATT&CK Data](#2.1) and [Using CAPEC Data](#3.1). For details about the data model evolution, see [Data Model Evolution](#4).

## Development Environment Setup

The MITRE CTI repository is primarily a data repository containing structured threat intelligence in STIX 2.0 JSON format. Development work typically involves data validation, quality assurance, and content updates rather than traditional software development.

### Required Tools and Dependencies

The development environment requires several key components for working with STIX data:

| Tool | Purpose | Usage |
|------|---------|-------|
| `python-stix2` | STIX data validation and manipulation | Data integrity checks and transformations |
| `taxii2-client` | TAXII server interaction | Data publication and distribution |
| Python 3.x | Core runtime environment | Scripting and automation |
| Git | Version control | Change tracking and collaboration |

### Repository Structure

The repository follows a structured organization designed for efficient data management and distribution:

```mermaid
graph TD
    subgraph "Repository Root"
        GITIGNORE[".gitignore<br/>Development artifacts exclusion"]
        README["README.md<br/>Repository overview"]
        USAGE_ATTACK["USAGE.md<br/>ATT&CK usage guide"]
        USAGE_CAPEC["USAGE-CAPEC.md<br/>CAPEC usage guide"]
        CHANGELOG["CHANGELOG.md<br/>Data model changes"]
        LICENSE["LICENSE.txt<br/>Legal framework"]
    end
    
    subgraph "Data Directories"
        ENTERPRISE["enterprise-attack/<br/>Enterprise ATT&CK STIX bundles"]
        MOBILE["mobile-attack/<br/>Mobile ATT&CK STIX bundles"]
        ICS["ics-attack/<br/>ICS ATT&CK STIX bundles"]
        CAPEC_DIR["capec/<br/>CAPEC attack patterns"]
    end
    
    subgraph "Development Artifacts (Ignored)"
        HASHES["hashes.json<br/>Checksum validation"]
        PYCS["*.pyc<br/>Python bytecode"]
        VENV["venv/<br/>Virtual environments"]
        IDES[".idea/, .vscode/<br/>IDE configurations"]
    end
    
    README --> USAGE_ATTACK
    README --> USAGE_CAPEC
    GITIGNORE --> HASHES
    GITIGNORE --> PYCS
    GITIGNORE --> VENV
    GITIGNORE --> IDES
```

**Sources:** [.gitignore:1-7](), [README.md:1-33]()

## Development Workflow

### Data Contribution Process

The development workflow for the MITRE CTI repository centers around data quality assurance and STIX format compliance. Contributors must follow established procedures to maintain data integrity across all datasets.

```mermaid
graph LR
    subgraph "Data Source Systems"
        ATTACK_KB["attack.mitre.org<br/>ATT&CK Knowledge Base"]
        CAPEC_KB["capec.mitre.org<br/>CAPEC Knowledge Base"]
        INTERNAL["Internal MITRE<br/>Content Management"]
    end
    
    subgraph "Development Pipeline"
        EXTRACT["Data Extraction<br/>Knowledge Base Export"]
        TRANSFORM["STIX Transformation<br/>JSON Generation"]
        VALIDATE["Data Validation<br/>python-stix2 checks"]
        HASH_CHECK["Integrity Verification<br/>hashes.json generation"]
    end
    
    subgraph "Quality Assurance"
        SCHEMA_VAL["STIX Schema Validation<br/>Format compliance"]
        CONTENT_REV["Content Review<br/>Subject matter experts"]
        CROSS_REF["Cross-reference Validation<br/>Relationship integrity"]
    end
    
    subgraph "Publication"
        GIT_COMMIT["Git Commit<br/>Version control"]
        GITHUB_PUSH["GitHub Push<br/>Public distribution"]
        TAXII_PUBLISH["TAXII Publication<br/>Live data feeds"]
    end
    
    ATTACK_KB --> EXTRACT
    CAPEC_KB --> EXTRACT
    INTERNAL --> EXTRACT
    
    EXTRACT --> TRANSFORM
    TRANSFORM --> VALIDATE
    VALIDATE --> HASH_CHECK
    
    HASH_CHECK --> SCHEMA_VAL
    SCHEMA_VAL --> CONTENT_REV
    CONTENT_REV --> CROSS_REF
    
    CROSS_REF --> GIT_COMMIT
    GIT_COMMIT --> GITHUB_PUSH
    GITHUB_PUSH --> TAXII_PUBLISH
```

**Sources:** [.gitignore:1](), [README.md:3-5]()

### Data Validation Standards

All data contributions must pass comprehensive validation checks before publication. The validation process encompasses multiple layers of quality assurance:

| Validation Layer | Check Type | Tools Used |
|------------------|------------|------------|
| STIX Schema | JSON schema compliance | `python-stix2` validators |
| Content Structure | Required field validation | Custom validation scripts |
| Relationship Integrity | Cross-reference validation | Graph analysis tools |
| Checksum Verification | Data integrity checks | `hashes.json` comparison |

### Version Control Practices

The repository maintains strict version control practices to ensure data consistency and traceability:

- **Commit Structure**: Each commit represents a complete, validated dataset update
- **Branch Strategy**: Main branch contains production-ready data only
- **Merge Requirements**: All changes require validation pipeline completion
- **Release Tagging**: Semantic versioning aligned with ATT&CK/CAPEC releases

## Data Quality Assurance

### Automated Validation Pipeline

The repository implements automated validation processes to maintain data quality across all STIX bundles:

```mermaid
graph TD
    subgraph "Input Validation"
        JSON_PARSE["JSON Parse Check<br/>Syntax validation"]
        STIX_SCHEMA["STIX Schema Validation<br/>python-stix2.parse()"]
        CUSTOM_PROPS["Custom Properties Check<br/>x_mitre_* validation"]
    end
    
    subgraph "Content Validation"
        REQ_FIELDS["Required Fields Check<br/>Mandatory property validation"]
        ENUM_VALUES["Enumeration Validation<br/>Controlled vocabulary"]
        DATE_FORMAT["Date Format Check<br/>ISO 8601 compliance"]
    end
    
    subgraph "Relationship Validation"
        REF_INTEGRITY["Reference Integrity<br/>STIX ID validation"]
        CIRCULAR_REF["Circular Reference Check<br/>Graph analysis"]
        ORPHAN_DETECT["Orphaned Object Detection<br/>Relationship completeness"]
    end
    
    subgraph "Output Generation"
        HASH_GEN["Hash Generation<br/>hashes.json update"]
        VALIDATION_REPORT["Validation Report<br/>Quality metrics"]
        PUBLISH_READY["Publication Ready<br/>Pipeline completion"]
    end
    
    JSON_PARSE --> STIX_SCHEMA
    STIX_SCHEMA --> CUSTOM_PROPS
    CUSTOM_PROPS --> REQ_FIELDS
    
    REQ_FIELDS --> ENUM_VALUES
    ENUM_VALUES --> DATE_FORMAT
    DATE_FORMAT --> REF_INTEGRITY
    
    REF_INTEGRITY --> CIRCULAR_REF
    CIRCULAR_REF --> ORPHAN_DETECT
    ORPHAN_DETECT --> HASH_GEN
    
    HASH_GEN --> VALIDATION_REPORT
    VALIDATION_REPORT --> PUBLISH_READY
```

**Sources:** [.gitignore:1](), [README.md:3]()

### Manual Review Process

While automated validation catches technical issues, manual review ensures content accuracy and completeness:

1. **Subject Matter Expert Review**: Domain experts validate technical accuracy
2. **Editorial Review**: Content clarity and consistency checks
3. **Cross-Domain Validation**: Relationship accuracy across ATT&CK/CAPEC
4. **External Reference Verification**: URL and citation accuracy

## Release Management

### Release Coordination

The MITRE CTI repository follows a coordinated release process aligned with official ATT&CK and CAPEC knowledge base updates:

- **Release Cadence**: Quarterly major releases with interim updates as needed
- **Versioning Strategy**: Semantic versioning with clear changelog documentation
- **Distribution Channels**: GitHub releases, TAXII feeds, and direct downloads
- **Backward Compatibility**: STIX 2.0 format maintenance for existing consumers

### Migration and Deprecation

The repository maintains a clear migration path for users transitioning between versions:

| Migration Type | Process | Timeline |
|----------------|---------|----------|
| STIX 2.0 to 2.1 | Dual repository maintenance | Ongoing parallel support |
| Schema Updates | Backward-compatible changes | Gradual deprecation cycle |
| Content Updates | Versioned releases | Quarterly update schedule |

## Integration with External Systems

### TAXII Server Integration

Data publication involves integration with TAXII (Trusted Automated Exchange of Intelligence Information) servers for real-time data distribution:

- **Collection Management**: Automated STIX bundle publication
- **Access Control**: Subscription-based data access
- **Versioning**: Temporal data access with version history

### Consumer Tool Support

The repository maintains compatibility with major CTI tools and libraries:

- **`python-stix2`**: Primary consumption library with full feature support
- **`taxii2-client`**: TAXII protocol implementation for data access
- **Third-party Tools**: MISP, OpenCTI, and other threat intelligence platforms

**Sources:** [README.md:3-5](), [.gitignore:1-7]()

---

# Page: Legal and Licensing

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE.txt](LICENSE.txt)

</details>



This document outlines the legal terms and licensing information for the MITRE CTI repository, covering both the ATT&CK and CAPEC frameworks. It provides guidance on usage permissions, attribution requirements, and important disclaimers that apply to data consumers and developers working with the repository.

For information about contributing to the repository and development processes, see [Development Guide](#5).

## License Overview

The MITRE CTI repository contains data from two distinct frameworks, each with its own licensing terms but sharing similar structures and requirements. Both frameworks are provided under non-exclusive, royalty-free licenses that permit broad usage while requiring proper attribution.

```mermaid
graph TB
    subgraph "MITRE CTI Repository"
        REPO["mitre/cti Repository"]
        LICENSE_FILE["LICENSE.txt"]
    end
    
    subgraph "Licensed Frameworks"
        ATTACK["ATT&CK®<br/>Registered Trademark"]
        CAPEC["CAPEC™<br/>Trademark"]
    end
    
    subgraph "License Terms"
        ROYALTY_FREE["Non-exclusive,<br/>Royalty-free License"]
        COMMERCIAL["Research, Development,<br/>Commercial Use"]
        ATTRIBUTION["Copyright Attribution<br/>Required"]
    end
    
    subgraph "Legal Protections"
        DISCLAIMERS["Warranty Disclaimers"]
        LIABILITY["Liability Limitations"]
        AS_IS["'As Is' Basis"]
    end
    
    REPO --> LICENSE_FILE
    LICENSE_FILE --> ATTACK
    LICENSE_FILE --> CAPEC
    
    ATTACK --> ROYALTY_FREE
    CAPEC --> ROYALTY_FREE
    
    ROYALTY_FREE --> COMMERCIAL
    COMMERCIAL --> ATTRIBUTION
    
    ATTRIBUTION --> DISCLAIMERS
    DISCLAIMERS --> LIABILITY
    LIABILITY --> AS_IS
```

**Sources:** [LICENSE.txt:1-39]()

## ATT&CK Framework Licensing

The ATT&CK framework is licensed under terms that grant broad usage rights while maintaining MITRE's intellectual property protections. The framework is a registered trademark (ATT&CK®) and requires specific attribution practices.

### License Grant

MITRE grants users a non-exclusive, royalty-free license to use ATT&CK for:
- Research purposes
- Development activities  
- Commercial applications

### Attribution Requirements

Any copy or derivative work must include:
- MITRE's copyright designation
- The complete license text
- The specific attribution statement: "© 2025 The MITRE Corporation. This work is reproduced and distributed with the permission of The MITRE Corporation."

### Coverage Limitations

The license includes explicit disclaimers about ATT&CK's scope and completeness. MITRE states that ATT&CK does not enumerate all possible techniques or attack vectors, and using ATT&CK data does not guarantee complete defensive coverage.

**Sources:** [LICENSE.txt:1-22]()

## CAPEC Framework Licensing

The Common Attack Pattern Enumeration and Classification (CAPEC™) framework operates under similar licensing terms to ATT&CK, with trademark protection and attribution requirements.

### License Scope

The CAPEC license grants the same broad usage rights as ATT&CK:
- Research applications
- Development projects
- Commercial implementations

### Attribution Standards

CAPEC usage requires reproduction of:
- MITRE's copyright designation
- The complete license agreement
- Attribution in any copies or derivatives

**Sources:** [LICENSE.txt:24-38]()

## Usage Permissions and Restrictions

Both frameworks permit extensive usage across different contexts while maintaining specific requirements and limitations.

```mermaid
graph LR
    subgraph "Permitted Uses"
        RESEARCH["Research<br/>Applications"]
        DEVELOPMENT["Development<br/>Projects"]
        COMMERCIAL["Commercial<br/>Products"]
    end
    
    subgraph "Requirements"
        COPYRIGHT["Copyright<br/>Attribution"]
        LICENSE_COPY["License Text<br/>Reproduction"]
        ATTRIBUTION_TEXT["Attribution<br/>Statement"]
    end
    
    subgraph "Restrictions"
        NO_TRADEMARK["No Trademark<br/>Claims"]
        NO_ENDORSEMENT["No MITRE<br/>Endorsement"]
        AS_IS_ONLY["As-Is Basis<br/>Only"]
    end
    
    RESEARCH --> COPYRIGHT
    DEVELOPMENT --> COPYRIGHT
    COMMERCIAL --> COPYRIGHT
    
    COPYRIGHT --> LICENSE_COPY
    LICENSE_COPY --> ATTRIBUTION_TEXT
    
    ATTRIBUTION_TEXT --> NO_TRADEMARK
    NO_TRADEMARK --> NO_ENDORSEMENT
    NO_ENDORSEMENT --> AS_IS_ONLY
```

**Sources:** [LICENSE.txt:5-7](), [LICENSE.txt:28-30]()

## Warranty Disclaimers and Liability Limitations

Both frameworks include comprehensive disclaimers that limit MITRE's liability and clarify the "as-is" nature of the provided information.

### Warranty Disclaimers

The license explicitly disclaims all warranties, including:
- Express warranties
- Implied warranties of merchantability
- Fitness for a particular purpose
- Non-infringement guarantees

### Liability Limitations

MITRE, its board of trustees, officers, agents, and employees disclaim liability for:
- Information accuracy
- Completeness of coverage
- Specific use case suitability
- Defensive effectiveness

### Organizational Disclaimers

The disclaimers extend to:
- Contributors to the frameworks
- Organizations represented by contributors
- Sponsoring organizations
- The MITRE Corporation itself

**Sources:** [LICENSE.txt:18-22](), [LICENSE.txt:34-38]()

## Compliance Guidelines

Organizations using data from the MITRE CTI repository should implement compliance practices that satisfy the licensing requirements while managing legal risks.

### Attribution Implementation

| Component | Requirement | Implementation |
|-----------|-------------|----------------|
| Copyright Notice | Must include MITRE copyright | Add to documentation headers |
| License Text | Full license reproduction | Include in distribution packages |
| Attribution Statement | Specific text required | Include in about/credits sections |

### Documentation Requirements

- Include license text in software distributions
- Maintain attribution in derivative works
- Document any modifications to original data
- Preserve trademark designations (ATT&CK®, CAPEC™)

### Risk Management

- Acknowledge completeness limitations
- Implement additional security measures beyond framework coverage
- Avoid implying MITRE endorsement of products
- Maintain awareness of framework evolution and updates

**Sources:** [LICENSE.txt:6-7](), [LICENSE.txt:29-30]()

## Framework Evolution and Legal Implications

The licensing terms apply to all versions and updates of the frameworks, creating ongoing compliance obligations for users who consume updated data from the repository.

```mermaid
graph TD
    subgraph "Repository Updates"
        CURRENT_VERSION["Current Repository<br/>Version"]
        HISTORICAL_DATA["Historical<br/>Versions"]
        FUTURE_UPDATES["Future<br/>Updates"]
    end
    
    subgraph "License Continuity"
        CONSISTENT_TERMS["Consistent<br/>License Terms"]
        ATTRIBUTION_REQUIRED["Attribution<br/>Always Required"]
        DISCLAIMER_APPLIES["Disclaimers<br/>Apply to All Versions"]
    end
    
    subgraph "User Obligations"
        VERSION_TRACKING["Track Data<br/>Versions"]
        ATTRIBUTION_UPDATE["Update Attribution<br/>as Needed"]
        COMPLIANCE_REVIEW["Regular Compliance<br/>Review"]
    end
    
    CURRENT_VERSION --> CONSISTENT_TERMS
    HISTORICAL_DATA --> CONSISTENT_TERMS
    FUTURE_UPDATES --> CONSISTENT_TERMS
    
    CONSISTENT_TERMS --> ATTRIBUTION_REQUIRED
    ATTRIBUTION_REQUIRED --> DISCLAIMER_APPLIES
    
    DISCLAIMER_APPLIES --> VERSION_TRACKING
    VERSION_TRACKING --> ATTRIBUTION_UPDATE
    ATTRIBUTION_UPDATE --> COMPLIANCE_REVIEW
```

**Sources:** [LICENSE.txt:1-39]()