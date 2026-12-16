<!-- source: DeepWiki mcp.deepwiki.com · repo mitre/cti · page 3 CAPEC Data · fetched 2026-11-19 -->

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

