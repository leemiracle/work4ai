<!-- source: DeepWiki mcp.deepwiki.com · repo mitre/cti · page 2 ATT&CK Data · fetched 2026-11-19 -->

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

