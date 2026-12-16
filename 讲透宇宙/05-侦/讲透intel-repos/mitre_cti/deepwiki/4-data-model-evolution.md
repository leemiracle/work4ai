<!-- source: DeepWiki mcp.deepwiki.com · repo mitre/cti · page 4 Data Model Evolution · fetched 2026-11-19 -->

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

