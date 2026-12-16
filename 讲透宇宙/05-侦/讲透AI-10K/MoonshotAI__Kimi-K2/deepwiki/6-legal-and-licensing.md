<!-- source: DeepWiki mcp.deepwiki.com · repo MoonshotAI/Kimi-K2 · page 6 Legal and Licensing · fetched 2026-11-19 -->

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [figures/banner.png](figures/banner.png)

</details>



This document covers the legal terms, licensing requirements, and compliance obligations for using the Kimi K2 system. It outlines the modified MIT license terms, commercial usage requirements, and branding obligations that apply to all variants of the Kimi K2 model and associated software.

For information about deploying Kimi K2 in different environments, see [Deployment Guide](#4). For details about accessing Kimi K2 through APIs, see [API Access](#3.1).

## License Overview

The Kimi K2 system is distributed under a Modified MIT License with specific commercial usage requirements. The license grants broad permissions for use, modification, and distribution while maintaining standard MIT license protections and disclaimers.

### License Terms

The core license follows the standard MIT License structure with the following key permissions:

| Permission | Description |
|------------|-------------|
| Use | Free to use for any purpose |
| Modify | Can create derivative works |
| Distribute | Can distribute copies |
| Sublicense | Can sublicense to others |
| Commercial Use | Permitted with conditions |

### Copyright and Attribution

- **Copyright Holder**: Moonshot AI (2025)
- **License Type**: Modified MIT License
- **Attribution Requirement**: Copyright notice must be included in all copies or substantial portions

Sources: [LICENSE:1-21]()

## Commercial Usage Requirements

The primary modification to the standard MIT License involves commercial usage thresholds that trigger additional branding requirements.

### Threshold Criteria

Commercial products or services must display "Kimi K2" branding if they meet **either** of these criteria:

```mermaid
graph TD
    CommercialUse["Commercial Product/Service<br/>using Kimi K2"]
    
    MAUCheck{"Monthly Active Users<br/>>100 million?"}
    RevenueCheck{"Monthly Revenue<br/>>$20 million USD<br/>(or equivalent)?"}
    
    BrandingRequired["Must prominently display<br/>'Kimi K2' on user interface"]
    NoRequirement["No additional<br/>branding requirement"]
    
    CommercialUse --> MAUCheck
    CommercialUse --> RevenueCheck
    
    MAUCheck -->|Yes| BrandingRequired
    MAUCheck -->|No| RevenueCheck
    
    RevenueCheck -->|Yes| BrandingRequired
    RevenueCheck -->|No| NoRequirement
```

### Branding Obligations

When the commercial usage thresholds are met, the "Kimi K2" branding must be:

- **Prominently displayed** on the user interface
- **Visible to end users** of the commercial product or service
- **Associated with** the functionality powered by Kimi K2

Sources: [LICENSE:23-27]()

## License Application Scope

The license terms apply to different components of the Kimi K2 ecosystem based on how they incorporate the licensed software.

### Component Coverage

```mermaid
graph LR
    subgraph "Licensed Components"
        BaseModel["Kimi-K2-Base<br/>Model Weights"]
        InstructModel["Kimi-K2-Instruct<br/>Model Weights"]
        Documentation["Documentation<br/>README.md, guides"]
        Assets["Visual Assets<br/>banner.png, logo"]
    end
    
    subgraph "License Requirements"
        Attribution["Copyright Notice<br/>Required in all copies"]
        CommercialCheck["Commercial Usage<br/>Threshold Evaluation"]
        BrandingReq["Branding Requirement<br/>UI Display of 'Kimi K2'"]
    end
    
    subgraph "Usage Contexts"
        Research["Research Use<br/>Academic/Non-commercial"]
        SmallCommercial["Small Commercial<br/><100M MAU, <$20M revenue"]
        LargeCommercial["Large Commercial<br/>>100M MAU OR >$20M revenue"]
    end
    
    BaseModel --> Attribution
    InstructModel --> Attribution
    Documentation --> Attribution
    Assets --> Attribution
    
    Attribution --> CommercialCheck
    CommercialCheck --> Research
    CommercialCheck --> SmallCommercial
    CommercialCheck --> LargeCommercial
    
    LargeCommercial --> BrandingReq
```

### Deployment Scenarios

The license terms apply differently based on deployment method:

| Deployment Method | License Application | Branding Requirement |
|------------------|-------------------|-------------------|
| Cloud API (`platform.moonshot.ai`) | Managed by Moonshot AI | Not applicable to end users |
| Local Deployment (HuggingFace) | Full license terms apply | Required if thresholds met |
| Derivative Works | License terms inherited | Required if thresholds met |
| Research Use | Standard MIT terms | Not applicable |

Sources: [LICENSE:1-28]()

## Compliance Implementation

Organizations using Kimi K2 should implement compliance checks to ensure proper license adherence.

### Compliance Decision Flow

```mermaid
flowchart TD
    Start["Implementing Kimi K2<br/>in Commercial Product"]
    
    CheckMAU{"Current or projected<br/>Monthly Active Users<br/>>100 million?"}
    CheckRevenue{"Current or projected<br/>Monthly Revenue<br/>>$20 million USD?"}
    
    ImplementBranding["Implement 'Kimi K2'<br/>branding in UI"]
    StandardCompliance["Follow standard<br/>MIT license terms"]
    
    ReviewPeriodic["Periodic Review<br/>of usage metrics"]
    
    Start --> CheckMAU
    CheckMAU -->|Yes| ImplementBranding
    CheckMAU -->|No| CheckRevenue
    
    CheckRevenue -->|Yes| ImplementBranding
    CheckRevenue -->|No| StandardCompliance
    
    ImplementBranding --> ReviewPeriodic
    StandardCompliance --> ReviewPeriodic
    
    ReviewPeriodic --> CheckMAU
```

### Implementation Considerations

When implementing compliance measures:

1. **Threshold Monitoring**: Regularly assess MAU and revenue metrics
2. **UI Integration**: Plan for "Kimi K2" branding integration in user interfaces
3. **Legal Review**: Consult legal counsel for specific use cases
4. **Documentation**: Maintain records of compliance decisions

Sources: [LICENSE:23-27]()

## Warranty and Liability

The license includes standard MIT License disclaimers regarding warranty and liability.

### Warranty Disclaimer

The software is provided "AS IS" without warranty of any kind, including:
- **No Express Warranties**: No guarantees of functionality or performance
- **No Implied Warranties**: No warranties of merchantability or fitness for purpose
- **No Infringement Warranties**: No guarantee of non-infringement of third-party rights

### Liability Limitations

Moonshot AI and contributors are not liable for:
- Direct damages from software use
- Indirect or consequential damages
- Claims arising from software use
- Any liability whether in contract, tort, or otherwise

Sources: [LICENSE:15-21]()

## Additional Considerations

### Currency Conversion

For the $20 million USD revenue threshold:
- Convert to equivalent amounts in other currencies
- Use reasonable exchange rates for conversion
- Consider fluctuations in exchange rates for compliance decisions

### Derivative Works

When creating derivative works based on Kimi K2:
- License terms apply to derivative works
- Commercial usage thresholds apply to products using derivative works
- Attribution requirements must be maintained

### Third-Party Integration

When integrating Kimi K2 with third-party systems:
- License terms apply to the integrated system
- Branding requirements apply to the end-user interface
- Consider impact on overall product compliance

Sources: [LICENSE:1-28]()