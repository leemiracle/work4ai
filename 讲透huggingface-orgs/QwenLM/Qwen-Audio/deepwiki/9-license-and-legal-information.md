<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Audio · page 9 License and Legal Information · fetched 2026-11-18 -->

# License and Legal Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [NOTICE](NOTICE)

</details>



This page provides comprehensive details about the licensing terms and legal considerations for the Qwen-Audio project. Understanding these terms is essential for proper usage, modification, and distribution of the models and associated code.

## License Overview

Qwen-Audio is released under the Tongyi Qianwen LICENSE AGREEMENT. Additionally, the project incorporates third-party components that are governed by their respective licenses.

```mermaid
flowchart TD
    A["Qwen-Audio Project"] --> B["Tongyi Qianwen LICENSE"]
    A --> C["Third-Party Licenses"]
    C --> D["NVIDIA Megatron-LM (BSD-style)"]
    C --> E["OpenAI tiktoken (MIT)"]
```

Sources: [LICENSE:1-53](), [NOTICE:1-52]()

## Tongyi Qianwen License Details

The Tongyi Qianwen License governs the usage, reproduction, distribution, and modification of Qwen-Audio models and related materials.

### Key Definitions

The license defines several important terms:

- **Materials**: Alibaba Cloud's proprietary Tongyi Qianwen (including Qwen-Audio model and Qwen-Audio-Chat model) and associated documentation
- **Source form**: The preferred form for making modifications, including model source code and configuration files
- **Object form**: Any form resulting from transformation of Source form, including compiled code and generated documentation

### Rights Granted

The license grants users a non-exclusive, worldwide, non-transferable and royalty-free limited license to:
- Use the Materials
- Reproduce the Materials
- Distribute the Materials
- Create derivative works
- Make modifications

### Redistribution Conditions

When redistributing the Materials or derivative works, users must:
1. Provide recipients with a copy of the Tongyi Qianwen License Agreement
2. Include notices stating any changes made to files
3. Retain attribution notices in distributed copies
4. May add their own copyright statements for modifications

### Commercial Usage Restriction

A significant restriction applies to commercial usage:
- If your product or service using the Materials has more than 100 million monthly active users, you must request a license from Alibaba Cloud
- Usage rights cannot be exercised without express authorization in this case

### Other Important Restrictions

The license includes additional usage limitations:
- Compliance with export control regulations in China, US, and other regions
- Prohibition against using the Materials or outputs to improve other large language models (excluding Tongyi Qianwen derivatives)

Sources: [LICENSE:1-35]()

## Intellectual Property Rights

```mermaid
graph TD
    A["Ownership of IP Rights"] --> B["Alibaba Cloud"]
    B --> C["Retains ownership of\noriginal Materials"]
    A --> D["Derivative Creators"]
    D --> E["Own rights to their\nmodifications"]
    F["Trademark Usage"] --> G["Limited to fulfilling\nnotice requirements"]
    F --> H["Limited for reasonable\ndescription of Materials"]
```

The license establishes the following regarding intellectual property:

1. **Ownership**: Alibaba Cloud retains ownership of all intellectual property rights in the original Materials
2. **Derivative Works**: Users own the derivative works and modifications they create (subject to license compliance)
3. **Trademark Rights**: No trademark license is granted except as required for notice requirements or reasonable description
4. **IP Litigation**: If a user initiates legal proceedings against Alibaba Cloud alleging that the Materials infringe their IP rights, all licenses granted to that user terminate

Sources: [LICENSE:35-38]()

## Disclaimer and Limitations

The license includes important disclaimers and limitations:

1. **No Support Obligation**: Alibaba Cloud is not obligated to support, update, provide training, or develop further versions
2. **"As Is" Provision**: Materials are provided "AS IS" without warranties of any kind
3. **Liability Limitation**: Alibaba Cloud is not liable for any damages arising from use of the Materials
4. **Indemnification**: Users must defend and indemnify Alibaba Cloud against third-party claims related to their use of the Materials

Sources: [LICENSE:40-45]()

## Termination Conditions

The license agreement:
- Begins upon acceptance or access to the Materials
- Continues until terminated according to the terms
- May be terminated by Alibaba Cloud if users breach any terms
- Requires deletion and cessation of Materials usage upon termination
- Certain sections (7 and 9) survive termination

Sources: [LICENSE:47-49]()

## Governing Law

The agreement is governed by Chinese law, without regard to conflict of law principles. The UN Convention on Contracts for the International Sale of Goods does not apply. The People's Courts in Hangzhou City have exclusive jurisdiction over disputes.

Sources: [LICENSE:51-53]()

## Third-Party Licenses

The Qwen-Audio project incorporates third-party code that is subject to separate license terms. The following diagram illustrates how these components are integrated:

```mermaid
graph TD
    subgraph "Qwen-Audio Codebase"
        A["Main Project Code\n(Tongyi Qianwen License)"] 
        B["NVIDIA Megatron-LM Components\n(BSD-style License)"]
        C["OpenAI tiktoken Components\n(MIT License)"]
        
        A --- B
        A --- C
    end
```

### NVIDIA Megatron-LM Code

The project includes code from NVIDIA's Megatron-LM, which is licensed under a BSD-style license with the following key provisions:

- Redistribution allowed with retention of copyright notice and disclaimers
- The name of NVIDIA cannot be used for endorsement without permission
- No warranty and limited liability

### OpenAI tiktoken Code

The project includes code from OpenAI's tiktoken, which is licensed under the MIT License:

- Permissive usage rights including use, modification, and distribution
- Copyright notice and permission notice must be included in copies
- No warranty and limited liability

Sources: [NOTICE:1-52]()

## License Compliance Checklist

To ensure compliance with the licenses governing Qwen-Audio, follow these guidelines:

| Requirement | Tongyi Qianwen License | BSD License (NVIDIA) | MIT License (OpenAI) |
|-------------|------------------------|----------------------|----------------------|
| Attribution | Include attribution notice with copyright statement | Include copyright notice and disclaimer | Include copyright notice and permission notice |
| Distribution | Provide a copy of the license agreement | Include original BSD license text | Include MIT license text |
| Modifications | Include notices of changes | No specific requirement | No specific requirement |
| Commercial Use | Request license if >100M monthly active users | Permitted | Permitted |
| Warranty | None provided | None provided | None provided |

## Important Considerations for Usage

When using Qwen-Audio, be aware of these key legal considerations:

1. **Commercial usage threshold**: Monitor your monthly active users and request additional licensing when approaching 100 million
2. **Attribution requirements**: Ensure proper attribution in all distributed copies
3. **Third-party code**: Be aware of the different licenses governing different parts of the codebase
4. **Export controls**: Comply with applicable export control regulations
5. **Prohibited uses**: Do not use the Materials to improve other large language models
6. **Modification disclosures**: Include notices stating any changes you make

Sources: [LICENSE:1-53](), [NOTICE:1-52]()

## License Relationship to Model Usage

The following diagram illustrates how the license terms relate to different usage scenarios of the Qwen-Audio models:

```mermaid
flowchart TD
    A["Qwen-Audio Usage"] --> B["Research Use"]
    A --> C["Commercial Use"]
    A --> D["Derivative Works"]
    
    B --> B1["Standard Tongyi\nQianwen License"]
    
    C --> C1["< 100M Monthly\nActive Users"]
    C --> C2["> 100M Monthly\nActive Users"]
    
    C1 --> C1a["Standard Tongyi\nQianwen License"]
    C2 --> C2a["Additional License\nRequired"]
    
    D --> D1["Distribution"]
    D --> D2["Modification"]
    
    D1 --> D1a["Include License Copy"]
    D1 --> D1b["Retain Attributions"]
    
    D2 --> D2a["Mark Changed Files"]
    D2 --> D2b["Own Your Modifications"]
```

Sources: [LICENSE:18-34]()

This licensing structure is designed to balance open accessibility for research and smaller-scale commercial applications with appropriate controls for large-scale commercial deployments.