<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M2.5 · page 10 License and Terms · fetched 2026-12-14 -->

# License and Terms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page documents the licensing terms for the MiniMax-M2.5 model and associated software. The repository uses a **modified MIT License** that includes a specific commercial use requirement. This page explains the standard MIT permissions, the commercial branding modification, and how these terms apply to different deployment scenarios.

For information about deployment options and usage patterns, see [Getting Started](#2). For support channels and contact information, see [Support and Contact](#11).

---

## License Overview

The MiniMax-M2.5 repository is licensed under the MIT License with a single modification related to commercial use. This hybrid approach provides:

- **Permissive baseline**: Standard MIT License freedoms for use, modification, and distribution
- **Commercial requirement**: Mandatory branding display when used in commercial products or services

**Primary License File**: [LICENSE:1-27]()

```mermaid
graph TB
    subgraph "License Structure"
        BaseLicense["MIT License (2025 MiniMax AI)"]
        StandardTerms["Standard MIT Permissions<br/>Lines 5-21"]
        Modification["Commercial Use Modification<br/>Lines 23-26"]
    end
    
    subgraph "Applies To"
        Software["Software: Deployment code<br/>guides, examples"]
        ModelWeights["Model Weights: M2.5, M2.5-Lightning<br/>via HuggingFace Hub"]
        Documentation["Documentation: Markdown guides<br/>deployment instructions"]
    end
    
    subgraph "License Requirements"
        CopyrightNotice["Copyright Notice<br/>Line 3, 12-13"]
        PermissionNotice["Permission Notice<br/>Lines 12-13"]
        BrandingReq["Branding Requirement<br/>Lines 24-26"]
    end
    
    BaseLicense --> StandardTerms
    BaseLicense --> Modification
    
    StandardTerms --> Software
    StandardTerms --> ModelWeights
    StandardTerms --> Documentation
    
    Modification --> Software
    Modification --> ModelWeights
    
    Software --> CopyrightNotice
    Software --> PermissionNotice
    
    ModelWeights --> BrandingReq
    Software --> BrandingReq
```

**License File Structure**

Sources: [LICENSE:1-27]()

---

## Standard MIT License Permissions

The base license grants standard MIT License freedoms, as defined in [LICENSE:5-21]().

### Granted Rights

The following rights are granted without restriction:

| Right | Description | License Reference |
|-------|-------------|-------------------|
| **Use** | Run and execute the software for any purpose | [LICENSE:7-8]() |
| **Copy** | Create copies of the software | [LICENSE:7]() |
| **Modify** | Make changes and create derivative works | [LICENSE:7]() |
| **Merge** | Combine with other software | [LICENSE:7]() |
| **Publish** | Make available to the public | [LICENSE:7]() |
| **Distribute** | Share copies with others | [LICENSE:7]() |
| **Sublicense** | Grant licenses to third parties | [LICENSE:7-8]() |
| **Sell** | Offer for commercial sale | [LICENSE:8]() |

### Standard Conditions

The license requires:

1. **Copyright Notice Inclusion**: [LICENSE:12-13]() requires that "the above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software."

2. **As-Is Warranty Disclaimer**: [LICENSE:15-21]() provides the software "AS IS" without warranties of any kind, including but not limited to:
   - MERCHANTABILITY
   - FITNESS FOR A PARTICULAR PURPOSE
   - NONINFRINGEMENT

3. **Liability Limitation**: [LICENSE:17-21]() limits liability for claims, damages, or other liability arising from the software.

Sources: [LICENSE:5-21]()

---

## Commercial Use Modification

The repository includes a **single modification** to the standard MIT License, detailed in [LICENSE:23-26](). This modification adds a branding requirement for commercial use.

### Branding Requirement

```mermaid
graph LR
    subgraph "Condition Evaluation"
        UsageCheck{"Software or<br/>derivative used for<br/>commercial product/service?"}
    end
    
    subgraph "Commercial Use Detected"
        CommercialYes["YES: Used in<br/>commercial product"]
        BrandingRequired["MUST display 'MiniMax M2.5'<br/>prominently on user interface"]
    end
    
    subgraph "Non-Commercial Use"
        CommercialNo["NO: Personal, research,<br/>or internal use"]
        NoBranding["No branding requirement"]
    end
    
    UsageCheck -->|"commercial"| CommercialYes
    UsageCheck -->|"non-commercial"| CommercialNo
    
    CommercialYes --> BrandingRequired
    CommercialNo --> NoBranding
```

**Commercial Use Branding Decision Flow**

### Exact Text of Modification

[LICENSE:23-26]() states:

> "Our only modification is that, if the Software (or any derivative works thereof) is used for any of your commercial products or services, you shall prominently display "MiniMax M2.5" on the user interface of such product or service."

### Key Terms

| Term | Definition | Implication |
|------|------------|-------------|
| **Software** | The code, scripts, and deployment tools in this repository | Covers all repository contents |
| **Derivative works thereof** | Modified versions or works derived from the software | Extends to customizations and integrations |
| **Commercial products or services** | Any offering where users pay or where revenue is generated | Includes SaaS, APIs, embedded applications |
| **Prominently display** | Visible and clear presentation to users | Cannot be hidden in settings or obscured |
| **User interface** | The interface where end users interact with your product | UI/UX, not just documentation or backend |

Sources: [LICENSE:23-26]()

---

## Application Across Deployment Scenarios

The commercial branding requirement applies differently depending on how MiniMax-M2.5 is deployed. This section maps license requirements to the deployment options documented in [Local Deployment](#6) and [API Platform](#5).

```mermaid
graph TB
    subgraph "Deployment Scenarios"
        CloudAPI["MiniMax API Platform<br/>platform.minimax.io"]
        AgentPlatform["MiniMax Agent Platform<br/>agent.minimax.io"]
        LocalDeploy["Local Deployment<br/>Self-hosted inference"]
    end
    
    subgraph "Usage Context"
        Internal["Internal Use<br/>Research, development"]
        NonCommercial["Non-Commercial<br/>Academic, personal projects"]
        Commercial["Commercial Use<br/>Revenue-generating products"]
    end
    
    subgraph "Branding Requirements"
        NoBrandingInternal["No branding required"]
        NoBrandingNonComm["No branding required"]
        BrandingReqComm["MUST display 'MiniMax M2.5'<br/>on product UI"]
    end
    
    LocalDeploy --> Internal
    LocalDeploy --> NonCommercial
    LocalDeploy --> Commercial
    
    Internal --> NoBrandingInternal
    NonCommercial --> NoBrandingNonComm
    Commercial --> BrandingReqComm
    
    CloudAPI -.->|"Already branded<br/>MiniMax handles compliance"| CloudAPI
    AgentPlatform -.->|"Already branded<br/>MiniMax handles compliance"| AgentPlatform
```

**Branding Requirements by Deployment Type**

### Scenario Breakdown

#### 1. MiniMax API Platform (platform.minimax.io)

**License Status**: Branding handled by MiniMax
- Users access M2.5 via API endpoints documented in [API Platform](#5)
- MiniMax manages branding compliance in its service interface
- Downstream applications using the API **must** display "MiniMax M2.5" branding if they are commercial products

**Example**: A company building a commercial chatbot that calls the MiniMax API must display "MiniMax M2.5" branding in the chatbot's user interface.

#### 2. MiniMax Agent Platform (agent.minimax.io)

**License Status**: Branding handled by MiniMax
- Users interact directly with the Agent platform described in [MiniMax Agent Platform](#4)
- Platform already displays "MiniMax M2.5" branding
- No additional compliance required from end users

#### 3. Local Deployment (Self-Hosted)

**License Status**: User responsible for branding compliance

Local deployments using the methods described in [Local Deployment](#6) have different requirements based on usage:

| Usage Type | Branding Required | Details |
|------------|-------------------|---------|
| **Internal corporate use** | No | Internal tools for employees only |
| **Research and academic** | No | Non-commercial research purposes |
| **Personal projects** | No | Non-revenue generating personal use |
| **Commercial products** | **Yes** | Must display "MiniMax M2.5" prominently |
| **Commercial services** | **Yes** | Must display "MiniMax M2.5" prominently |

**Deployment Methods Covered**:
- SGLang deployment (see [SGLang Deployment](#6.2))
- vLLM deployment (see [vLLM Deployment](#6.3))
- Transformers deployment (see [Transformers Deployment](#6.4))
- KTransformers deployment

Sources: [LICENSE:23-26]()

---

## Compliance Requirements

### For Commercial Use

If your product or service is commercial (revenue-generating, customer-facing, or provided as a paid service), you must:

1. **Display "MiniMax M2.5" branding** prominently on the user interface
2. **Ensure visibility** - users should see the branding without searching for it
3. **Maintain attribution** - do not obscure or minimize the display

### Acceptable Branding Placements

```mermaid
graph TB
    subgraph "UI Components"
        Header["Application Header<br/>'Powered by MiniMax M2.5'"]
        Footer["Application Footer<br/>'Built with MiniMax M2.5'"]
        AboutPage["About/Credits Page<br/>'Uses MiniMax M2.5 model'"]
        ChatInterface["Chat Interface<br/>'MiniMax M2.5' badge"]
        LoadingScreen["Loading Screen<br/>'Loading MiniMax M2.5...'"]
    end
    
    subgraph "Visibility Assessment"
        Prominent["Prominent Display<br/>✓ Compliant"]
        Hidden["Hidden in Settings<br/>✗ Non-compliant"]
    end
    
    Header --> Prominent
    Footer --> Prominent
    ChatInterface --> Prominent
    LoadingScreen --> Prominent
    
    AboutPage -.->|"May not be sufficient<br/>if rarely accessed"| Hidden
```

**Acceptable Branding Locations**

### Non-Compliant Examples

The following do **not** satisfy the branding requirement:
- Branding only in documentation or README files
- Branding only in backend logs or API responses
- Branding hidden behind multiple menu clicks
- Branding in fine print or obscured text
- Branding only in developer-facing interfaces (not end-user interfaces)

### Copyright Notice Requirements

All copies or substantial portions of the software must include:

1. **Copyright notice** from [LICENSE:3](): "Copyright 2025 MiniMax AI."
2. **License text** from [LICENSE:5-21](): The full MIT License permission grant
3. **Modification text** from [LICENSE:23-26](): The commercial branding requirement

Sources: [LICENSE:12-13](), [LICENSE:23-26]()

---

## License File in Code Context

The license applies to all components of the repository, as shown in the following diagram:

```mermaid
graph TB
    subgraph "Repository Structure"
        LicenseFile["LICENSE<br/>Root directory"]
        
        subgraph "Deployment Code"
            SGLangGuide["sglang_deploy_guide.md<br/>sglang_deploy_guide_cn.md"]
            vLLMGuide["vllm_deploy_guide.md<br/>vllm_deploy_guide_cn.md"]
            TransGuide["transformers_deploy_guide.md<br/>transformers_deploy_guide_cn.md"]
        end
        
        subgraph "Tool Calling"
            ToolGuideEN["tool_calling_guide.md"]
            ToolGuideCN["tool_calling_guide_cn.md"]
        end
        
        subgraph "Documentation"
            README["README.md"]
            Images["figures/ directory<br/>bench_*.png, rl_*.png"]
        end
        
        subgraph "External Assets"
            ModelWeights["Model Weights<br/>HuggingFace Hub"]
        end
    end
    
    LicenseFile -->|"governs"| SGLangGuide
    LicenseFile -->|"governs"| vLLMGuide
    LicenseFile -->|"governs"| TransGuide
    LicenseFile -->|"governs"| ToolGuideEN
    LicenseFile -->|"governs"| ToolGuideCN
    LicenseFile -->|"governs"| README
    LicenseFile -->|"governs"| Images
    LicenseFile -.->|"applies to derivatives"| ModelWeights
```

**License Coverage Across Repository Components**

### File References

The license applies to:

- **Deployment guides**: All markdown files in the repository root providing deployment instructions
- **Tool calling documentation**: Both English and Chinese versions of tool calling guides
- **README and documentation**: Primary documentation in [README.md]() and supporting materials
- **Visual assets**: Benchmark figures and training diagrams in the `figures/` directory
- **Model weights**: Weights distributed via HuggingFace Hub are subject to the same license

Sources: [LICENSE:1-27]()

---

## Frequently Asked Questions

### Q: Do I need to display branding for internal corporate use?

**A**: No. If the software is used only internally by your organization (e.g., an internal research tool, employee-facing chatbot, or development environment), the branding requirement does not apply. The modification in [LICENSE:23-26]() specifically states "your commercial products or services," which refers to customer-facing or revenue-generating offerings.

### Q: Does research use require branding?

**A**: No. Academic research, personal projects, and non-commercial use do not trigger the branding requirement. Only commercial products or services require the "MiniMax M2.5" display.

### Q: What counts as "prominent display"?

**A**: Prominent display means the branding is visible to users without requiring them to navigate through menus or settings. Acceptable locations include application headers, footers, chat interfaces, or loading screens. The branding should be clearly legible and not obscured.

### Q: Can I modify the software and still comply?

**A**: Yes. The MIT License grants full rights to modify the software [LICENSE:7](). However, if your modified version ("derivative work") is used for commercial products or services, it must still display "MiniMax M2.5" branding [LICENSE:24]().

### Q: Does using the MiniMax API require branding?

**A**: If you build a commercial product that calls the MiniMax API (see [API Platform](#5)), your product's user interface must display "MiniMax M2.5" branding. MiniMax handles branding on its own platform, but downstream commercial applications must comply.

### Q: What if I deploy locally using SGLang or vLLM?

**A**: Local deployments documented in [SGLang Deployment](#6.2) and [vLLM Deployment](#6.3) follow the same rules: non-commercial use requires no branding; commercial use requires "MiniMax M2.5" display on your product's user interface.

### Q: Where should I include the copyright notice?

**A**: The copyright notice from [LICENSE:3]() and full license text from [LICENSE:5-26]() should be included in:
- Source code distributions (typically as a LICENSE file)
- Documentation for your derivative work
- Any substantial portions of the software you redistribute

### Q: Can I charge for products built with MiniMax-M2.5?

**A**: Yes. The MIT License grants the right to sell [LICENSE:8](). The only requirement for commercial use is displaying "MiniMax M2.5" branding on your product's user interface [LICENSE:24-26]().

---

## License Compliance Summary

```mermaid
graph TB
    subgraph "Compliance Checklist"
        UseCase{"What is your<br/>use case?"}
    end
    
    subgraph "Non-Commercial Path"
        NonComm["Personal, research,<br/>or internal use"]
        NCReq1["✓ Include copyright notice<br/>in code/docs"]
        NCReq2["✓ Include full license text"]
        NCReq3["✓ No branding required"]
    end
    
    subgraph "Commercial Path"
        Comm["Commercial product<br/>or service"]
        CReq1["✓ Include copyright notice<br/>in code/docs"]
        CReq2["✓ Include full license text"]
        CReq3["✓ Display 'MiniMax M2.5'<br/>prominently in UI"]
        CReq4["✓ Ensure branding visible<br/>to all users"]
    end
    
    UseCase -->|"non-commercial"| NonComm
    UseCase -->|"commercial"| Comm
    
    NonComm --> NCReq1
    NCReq1 --> NCReq2
    NCReq2 --> NCReq3
    
    Comm --> CReq1
    CReq1 --> CReq2
    CReq2 --> CReq3
    CReq3 --> CReq4
```

**License Compliance Decision Tree**

### Quick Reference Table

| Requirement | Non-Commercial | Commercial |
|-------------|---------------|------------|
| Include copyright notice | ✓ Required | ✓ Required |
| Include license text | ✓ Required | ✓ Required |
| Display "MiniMax M2.5" branding | ✗ Not required | ✓ **Required** |
| Branding location | N/A | User interface (prominent) |
| Can modify code | ✓ Yes | ✓ Yes |
| Can distribute | ✓ Yes | ✓ Yes |
| Can charge for product | ✓ Yes | ✓ Yes |

Sources: [LICENSE:1-27]()

---

## Support for License Questions

For questions or clarifications about license terms, contact MiniMax AI through the channels documented in [Support and Contact](#11):

- **Email**: model@minimax.io
- **GitHub Issues**: For public discussions about license interpretation
- **License File**: [LICENSE:1-27]() in repository root

When contacting support about licensing, include:
1. Description of your use case (commercial vs. non-commercial)
2. Deployment method (API, Agent platform, or local)
3. Specific compliance questions or concerns

Sources: [LICENSE:1-27]()

---

