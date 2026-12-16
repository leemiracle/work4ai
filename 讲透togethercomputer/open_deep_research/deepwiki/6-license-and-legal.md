<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/open_deep_research · page 6 License and Legal · fetched 2026-12-02 -->

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document provides information about the licensing and legal considerations for the Open Deep Research project. It outlines the project's license terms, implications for users and contributors, and related legal requirements. For information about system usage and setup, please refer to [Getting Started](#2).

## Project License

The Open Deep Research project is released under the MIT License, a permissive open source license that allows for broad usage while requiring minimal conditions.

```mermaid
graph TD
    subgraph "MIT License Core Components"
        Copyright["Copyright © 2025 Together"]
        Permissions["Permissions Granted"]
        Conditions["Conditions Required"]
        Limitations["Limitations"]
    end
    
    Permissions --> P1["Commercial Use"]
    Permissions --> P2["Modification"]
    Permissions --> P3["Distribution"]
    Permissions --> P4["Private Use"]
    
    Conditions --> C1["License and Copyright Notice Must Be Included"]
    
    Limitations --> L1["No Liability"]
    Limitations --> L2["No Warranty"]
```

Sources: [LICENSE:1-21]()

### License Details

The MIT License as applied to the Open Deep Research project grants the following permissions and specifies the following conditions:

| Permissions | Conditions | Limitations |
|-------------|------------|-------------|
| ✅ Use commercially | ⚠️ License and copyright notice must be included | ❌ No liability |
| ✅ Modify | | ❌ No warranty |
| ✅ Distribute | | |
| ✅ Sublicense | | |
| ✅ Private use | | |

The full license text can be found in the [LICENSE:1-21]() file at the root of the repository.

Sources: [LICENSE:1-21]()

## License Coverage in Codebase

The MIT License applies to all original components of the Open Deep Research project. The copyright holder is specified as "Together" with a copyright year of 2025.

```mermaid
flowchart LR
    subgraph "License Coverage"
        CRS["together_open_deep_research.py<br>(Core Research System)"]
        Web["webapp.py<br>(Web Application)"]
        Bench["scoring.py/summary.py<br>(Benchmark System)"]
        Config["Configuration Files<br>(YAML)"]
        Docs["Documentation"]
    end
    
    License["MIT License<br>Copyright © 2025 Together"] --> CRS
    License --> Web
    License --> Bench
    License --> Config
    License --> Docs
```

Sources: [LICENSE:3]()

## Third-Party Dependencies and API Services

The Open Deep Research project utilizes several external dependencies and services that have their own licensing terms and usage requirements. Users must comply with these terms when using the system.

### External Services Integration

```mermaid
graph TD
    Project["Open Deep Research<br>(MIT License)"]
    
    subgraph "External API Services"
        Together["Together API<br>(Requires API Key)"]
        Tavily["Tavily API<br>(Requires API Key)"]
        HuggingFace["HuggingFace API<br>(Requires API Key)"]
    end
    
    subgraph "Document Generation Tools"
        Pandoc["Pandoc<br>(GPL License)"]
        PDFLaTeX["pdfLaTeX<br>(LPPL License)"]
    end
    
    Project --> Together
    Project --> Tavily
    Project --> HuggingFace
    Project --> Pandoc
    Project --> PDFLaTeX
    
    Together --> ToST["Together Terms of Service"]
    Tavily --> ToSV["Tavily Terms of Service"]
    HuggingFace --> ToSH["HuggingFace Terms of Service"]
```

Sources: Repository system architecture overview

### Legal Considerations for API Usage

When using the Open Deep Research system, users must:

1. Obtain their own API keys for Together AI, Tavily, and other services
2. Comply with each service's terms of use, data policies, and rate limits
3. Ensure their usage of these APIs complies with applicable laws and regulations

## User Compliance Requirements

To comply with the MIT License when using the Open Deep Research project, users must:

| Requirement | Description |
|-------------|-------------|
| Include License Text | The full MIT License text and copyright notice must be included in all copies or substantial portions of the software |
| Attribution | The original copyright notice must be preserved |
| No Warranty | Acknowledge that the software is provided "as is" without warranty |
| No Liability | Understand that authors or copyright holders are not liable for any damages arising from the use of the software |

## Contribution Licensing

All contributions to the Open Deep Research project are presumed to be made under the same MIT License terms. Contributors implicitly agree that their work may be distributed under the project's license.

```mermaid
sequenceDiagram
    participant Contributor
    participant Project as "Open Deep Research Repository"
    participant User
    
    Contributor->>Project: Submits contribution
    Note over Contributor,Project: Contribution implicitly licensed under MIT
    Project->>User: Distributes software including contribution
    Note over Project,User: All code received under MIT License terms
```

Sources: Standard open source contribution practices

## Disclaimer

This document provides a general overview of the licensing terms for the Open Deep Research project and is not legal advice. For specific legal questions regarding the use of this software, please consult with a qualified legal professional.

The software is provided "as is", without warranty of any kind, express or implied, including but not limited to the warranties of merchantability, fitness for a particular purpose, and noninfringement. In no event shall the authors or copyright holders be liable for any claim, damages, or other liability, whether in an action of contract, tort, or otherwise, arising from, out of, or in connection with the software or the use or other dealings in the software.

Sources: [LICENSE:15-21]()