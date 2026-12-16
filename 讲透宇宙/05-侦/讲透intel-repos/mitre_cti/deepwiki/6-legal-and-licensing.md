<!-- source: DeepWiki mcp.deepwiki.com · repo mitre/cti · page 6 Legal and Licensing · fetched 2026-11-19 -->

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