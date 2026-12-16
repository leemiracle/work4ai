<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/binbloom · page 5 Legal and Licensing · fetched 2026-11-16 -->

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document covers the legal framework governing the use, distribution, and modification of the binbloom firmware analysis tool. It explains the licensing terms, copyright information, user rights and obligations, and contribution requirements.

For information about building and distributing binbloom, see [Build System](#4.1). For development guidelines and contribution processes, see [Development Guide](#4).

## License Overview

Binbloom is distributed under the Apache License, Version 2.0, a permissive open source license that allows broad usage while requiring attribution and license preservation.

| License Aspect | Details |
|----------------|---------|
| **License Type** | Apache License 2.0 |
| **Version Date** | January 2004 |
| **License File** | [LICENSE:1-203]() |
| **Copyright Holders** | G. Heilles (2020), Quarkslab (2020) |
| **License URL** | http://www.apache.org/licenses/ |

The Apache License 2.0 is a widely-adopted permissive license that provides significant freedom for both commercial and non-commercial use while establishing clear terms for attribution and liability.

### License Compliance Workflow

```mermaid
graph TD
    A["User Obtains binbloom"] --> B{"Usage Type?"}
    B -->|"Direct Use"| C["No Additional Requirements"]
    B -->|"Distribution"| D["Include LICENSE File"]
    B -->|"Modification"| E["Mark Changed Files"]
    B -->|"Derivative Work"| F["Multiple Requirements"]
    
    D --> G["Preserve Copyright Notices"]
    E --> G
    F --> G
    F --> H["Include NOTICE File if Present"]
    F --> I["Retain Attribution Notices"]
    
    G --> J["Distribution Complete"]
    H --> J
    I --> J
    
    C --> K["Usage Complete"]
    J --> K
```

**License Compliance Process for Different Usage Scenarios**

Sources: [LICENSE:89-128]()

## Copyright Information

The binbloom project is owned by multiple copyright holders as specified in the license appendix:

```mermaid
graph LR
    subgraph "Copyright Holders"
        A["G. Heilles"]
        B["Quarkslab"]
    end
    
    subgraph "Copyright Year"
        C["2020"]
    end
    
    subgraph "Licensed Work"
        D["binbloom Source Code"]
        E["binbloom Documentation"]
        F["binbloom Build System"]
    end
    
    A --> C
    B --> C
    C --> D
    C --> E
    C --> F
```

**Copyright Ownership Structure**

The copyright notice appears in the license appendix at [LICENSE:189-191]() and establishes joint ownership between the individual contributor G. Heilles and the organization Quarkslab, both holding 2020 copyrights.

Sources: [LICENSE:189-191]()

## Rights Granted to Users

The Apache License 2.0 grants users comprehensive rights for using, modifying, and distributing binbloom:

### Copyright License Rights

| Right | Scope | Restrictions |
|-------|-------|-------------|
| **Reproduce** | Make copies of the work | Must include license |
| **Prepare Derivative Works** | Create modified versions | Must mark changes |
| **Publicly Display** | Show the work publicly | Must preserve attribution |
| **Publicly Perform** | Execute the work publicly | Must preserve attribution |
| **Sublicense** | Grant rights to others | Cannot modify license terms |
| **Distribute** | Share with others | Must include license and notices |

### Patent License Rights

The license includes an explicit patent grant covering any patent claims necessarily infringed by using binbloom, with termination provisions for patent litigation.

```mermaid
graph TD
    A["Patent License Grant"] --> B["Perpetual Rights"]
    A --> C["Worldwide Scope"]
    A --> D["Non-exclusive"]
    A --> E["No-charge"]
    A --> F["Royalty-free"]
    A --> G["Irrevocable*"]
    
    G --> H["*Except Patent Litigation"]
    H --> I["License Terminates if User"]
    I --> J["Sues Over Patent Infringement"]
    
    B --> K["Full Patent Protection"]
    C --> K
    D --> K
    E --> K
    F --> K
```

**Patent License Rights and Termination Conditions**

Sources: [LICENSE:66-87]()

## Obligations and Restrictions

Users must comply with specific obligations when redistributing or modifying binbloom:

### Distribution Requirements

When redistributing binbloom or derivative works, users must:

1. **Include License**: Provide a copy of the Apache License 2.0 [LICENSE:94-95]()
2. **Mark Modifications**: Add prominent notices to any modified files [LICENSE:97-98]()
3. **Preserve Notices**: Retain all copyright, patent, trademark, and attribution notices [LICENSE:100-103]()
4. **Include NOTICE File**: If present, distribute any NOTICE file with attribution information [LICENSE:106-121]()

### Trademark Restrictions

The license explicitly restricts use of licensor trademarks:

```mermaid
graph LR
    A["Apache License"] --> B["Does NOT Grant"]
    B --> C["Trade Names"]
    B --> D["Trademarks"]
    B --> E["Service Marks"]
    B --> F["Product Names"]
    
    G["Exception"] --> H["Reasonable Use for"]
    H --> I["Describing Origin"]
    H --> J["NOTICE File Content"]
```

**Trademark Usage Restrictions**

Sources: [LICENSE:138-141]()

## Contributing Code

The Apache License establishes clear terms for code contributions to binbloom:

### Contribution License Terms

```mermaid
graph TD
    A["Contributor Submits Code"] --> B{"Explicit License Statement?"}
    B -->|"No"| C["Automatic Apache 2.0 License"]
    B -->|"Yes"| D["Use Specified Terms"]
    
    C --> E["Same Terms as Original Work"]
    C --> F["No Additional Conditions"]
    
    E --> G["Contribution Incorporated"]
    F --> G
    D --> G
    
    G --> H["Contributor Becomes"]
    H --> I["Subject to License Terms"]
    I --> J["Grants Rights to All Users"]
```

**Contribution Licensing Process**

All contributions submitted to binbloom are automatically licensed under Apache 2.0 unless explicitly stated otherwise, as defined in [LICENSE:130-136](). This ensures consistent licensing across all project components.

### Contributor Obligations

Contributors automatically grant the same comprehensive rights (copyright and patent licenses) to all users that they received, creating a consistent legal framework for the entire codebase.

Sources: [LICENSE:130-136](), [LICENSE:62-64]()

## Warranty and Liability Disclaimers

The Apache License includes comprehensive disclaimers protecting contributors from legal liability:

### Warranty Disclaimer

| Disclaimer Type | Coverage |
|----------------|----------|
| **Express Warranties** | None provided |
| **Implied Warranties** | None provided |
| **Title** | No guarantee of ownership |
| **Non-infringement** | No patent/copyright guarantees |
| **Merchantability** | No fitness for sale guarantees |
| **Fitness for Purpose** | No suitability guarantees |

### Liability Limitations

```mermaid
graph TD
    A["Liability Limitation"] --> B["No Contributor Liable"]
    B --> C["For Any Damages"]
    
    C --> D["Direct Damages"]
    C --> E["Indirect Damages"]
    C --> F["Special Damages"]
    C --> G["Incidental Damages"]
    C --> H["Consequential Damages"]
    
    I["Examples Include"] --> J["Loss of Goodwill"]
    I --> K["Work Stoppage"]
    I --> L["Computer Failure"]
    I --> M["Commercial Losses"]
    
    D --> N["User Assumes All Risk"]
    E --> N
    F --> N
    G --> N
    H --> N
```

**Comprehensive Liability Protection for Contributors**

The license places full responsibility for determining appropriate use and assuming associated risks on the user, as specified in [LICENSE:143-163]().

### Risk Allocation

Users are solely responsible for:
- Determining appropriateness of use or redistribution
- Assuming all risks associated with exercising license permissions
- Any damages resulting from use or inability to use binbloom

Sources: [LICENSE:143-163]()

## License File Location and Access

The complete license text is maintained in the project root directory as `LICENSE` and must be preserved in all distributions. The license file contains the full Apache License 2.0 text plus the specific copyright notices for binbloom.

For the complete legal text and all terms and conditions, refer to [LICENSE:1-203]().

Sources: [LICENSE:1-203]()