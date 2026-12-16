<!-- source: DeepWiki mcp.deepwiki.com · repo mitre/cti · page 1 Overview · fetched 2026-11-19 -->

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

