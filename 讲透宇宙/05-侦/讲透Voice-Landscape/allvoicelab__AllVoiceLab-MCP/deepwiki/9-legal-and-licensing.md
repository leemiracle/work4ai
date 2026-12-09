<!-- source: DeepWiki mcp.deepwiki.com · repo allvoicelab/AllVoiceLab-MCP · page 9 Legal and Licensing · fetched 2026-12-09 -->

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document provides comprehensive legal information about using the AllVoiceLab MCP server software, including license terms, copyright notices, and usage rights. This covers only the open-source MCP server software itself - for information about AllVoiceLab's cloud API service terms, users should consult AllVoiceLab's official service documentation.

## Software License

The AllVoiceLab MCP server is distributed under the MIT License, one of the most permissive open-source licenses available. This license grants broad rights to use, modify, and distribute the software with minimal restrictions.

### MIT License Terms

The software is licensed under the MIT License as specified in [LICENSE:1-21](). The complete license text is reproduced below:

```
MIT License

Copyright (c) 2025 All Voice Lab

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

Sources: [LICENSE:1-21]()

## Copyright Information

The AllVoiceLab MCP server software is copyrighted by All Voice Lab, with a 2025 copyright date as specified in [LICENSE:3](). This copyright applies to all original code and documentation within the repository.

### Copyright Notice Requirements

When redistributing or modifying the software, the MIT license requires that the copyright notice and license text be included in all copies or substantial portions of the software. This applies to:

- Source code distributions
- Binary distributions 
- Modified versions
- Derivative works

Sources: [LICENSE:12-13]()

## Permitted Uses

The MIT license grants the following rights without restriction:

| Permission | Description | Requirements |
|------------|-------------|--------------|
| **Use** | Run the software for any purpose | Include license notice |
| **Copy** | Make copies of the software | Include license notice |
| **Modify** | Change or enhance the software | Include license notice |
| **Distribute** | Share copies with others | Include license notice |
| **Sublicense** | License derivatives under different terms | Include license notice |
| **Sell** | Distribute commercially | Include license notice |

All permissions are granted "free of charge" as specified in [LICENSE:5]().

Sources: [LICENSE:5-10]()

## Licensing Architecture

The following diagram illustrates how licensing applies to different components of the system:

```mermaid
graph TD
    subgraph "MIT Licensed Components"
        A["allvoicelab_mcp/server.py"]
        B["allvoicelab_mcp/tools/"]
        C["client/all_voice_lab.py"]
        D["client/model.py"]
        E["Documentation"]
    end
    
    subgraph "Third-Party Dependencies"
        F["mcp[cli]>=1.6.0"]
        G["requests>=2.32.3"]
        H["FastMCP"]
    end
    
    subgraph "External Services"
        I["AllVoiceLab API"]
        J["api.allvoicelab.com"]
        K["api.allvoicelab.cn"]
    end
    
    L["MIT License<br/>LICENSE"] --> A
    L --> B
    L --> C
    L --> D
    L --> E
    
    M["Third-Party Licenses"] --> F
    M --> G
    M --> H
    
    N["AllVoiceLab Terms of Service"] --> I
    N --> J
    N --> K
    
    A --> F
    A --> G
    A --> H
    C --> I
```

Sources: [LICENSE:1-21]()

## Limitations and Disclaimers

The MIT license includes important disclaimers and limitations of liability:

### Warranty Disclaimer

The software is provided "AS IS" without any warranty, express or implied. This includes but is not limited to:

- **Merchantability**: No guarantee the software is suitable for sale or commerce
- **Fitness for Purpose**: No guarantee the software meets specific requirements  
- **Non-infringement**: No guarantee the software doesn't violate third-party rights

As stated in [LICENSE:15-17](): "THE SOFTWARE IS PROVIDED 'AS IS', WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT."

### Liability Limitations

The license explicitly limits the liability of the copyright holders. They are not liable for:

- Direct damages from software use
- Indirect or consequential damages
- Claims arising from contract, tort, or other legal theories
- Any damages related to software use or distribution

This limitation is specified in [LICENSE:18-21]().

Sources: [LICENSE:15-21]()

## License Compliance Flow

The following diagram shows the compliance requirements when using or distributing the software:

```mermaid
flowchart TD
    A["Use AllVoiceLab MCP"] --> B{"Redistributing?"}
    
    B -->|"No"| C["No additional requirements"]
    B -->|"Yes"| D{"Source or Binary?"}
    
    D -->|"Source"| E["Include LICENSE file"]
    D -->|"Binary"| F["Include copyright notice<br/>in documentation"]
    
    E --> G["Include copyright notice<br/>in all source files"]
    F --> H["Provide license text<br/>to end users"]
    
    G --> I["Compliant Distribution"]
    H --> I
    C --> J["Compliant Use"]
    
    K["Modify Code"] --> L["Include original<br/>copyright notice"]
    L --> M{"Creating derivative?"}
    M -->|"Yes"| N["Add your copyright<br/>for modifications"]
    M -->|"No"| E
    N --> E
```

Sources: [LICENSE:12-13]()

## Third-Party Dependencies

The AllVoiceLab MCP server relies on several third-party packages, each with their own licensing terms. While the specific dependency licenses are not enumerated in the provided files, common dependencies typically include:

- **MCP Framework**: Model Context Protocol implementation
- **HTTP Libraries**: For API communication with AllVoiceLab services
- **File Processing**: Libraries for handling audio, video, and text files

Users are responsible for compliance with all dependency licenses when redistributing the software.

## Service vs. Software Licensing

It's important to distinguish between the software license and service terms:

| Component | License/Terms | Scope |
|-----------|---------------|-------|
| **MCP Server Software** | MIT License | Open-source code, local execution |
| **AllVoiceLab API** | Service Terms of Use | Cloud API usage, data processing |
| **Third-party Dependencies** | Various OSS licenses | Included libraries and frameworks |

The MIT license covers only the MCP server code itself. Usage of AllVoiceLab's cloud APIs is governed by separate service terms and requires valid API credentials.

Sources: [LICENSE:1-21]()

## Legal Contact Information

For legal questions regarding the AllVoiceLab MCP server software license, users should refer to the copyright holder "All Voice Lab" as specified in [LICENSE:3](). For questions about AllVoiceLab's cloud API service terms, users should contact AllVoiceLab directly through their official channels.

Sources: [LICENSE:3]()