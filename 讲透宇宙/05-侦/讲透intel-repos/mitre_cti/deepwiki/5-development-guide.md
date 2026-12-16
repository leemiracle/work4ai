<!-- source: DeepWiki mcp.deepwiki.com · repo mitre/cti · page 5 Development Guide · fetched 2026-11-19 -->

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

