<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M1 · page 6 Reference · fetched 2026-12-14 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This page serves as the central reference hub for MiniMax-M1 project documentation, licensing information, and project assets. It provides quick access to legal terms, visual materials, and essential project metadata that support development, deployment, and distribution activities.

For detailed license terms and conditions, see [License](#6.1). For visual assets, logos, and project branding materials, see [Project Assets](#6.2).

## Reference Material Structure

The MiniMax-M1 reference materials are organized into two primary categories that support different aspects of project usage and distribution:

```mermaid
graph TB
    subgraph "Reference Materials"
        REF["Reference Documentation"]
        
        subgraph "Legal Framework"
            LICENSE_DOC["License Documentation<br/>Page 6.1"]
            LICENSE_FILE["LICENSE File<br/>Apache 2.0 Terms"]
            COPYRIGHT["Copyright Notice<br/>MiniMax 2025"]
        end
        
        subgraph "Project Assets"
            ASSETS_DOC["Project Assets Documentation<br/>Page 6.2"]
            VISUAL_ASSETS["Visual Assets<br/>Logos and Branding"]
            DIAGRAMS["Technical Diagrams<br/>Architecture Visuals"]
        end
        
        subgraph "Repository Structure"
            ROOT_LICENSE["LICENSE<br/>Root directory"]
            README_ASSETS["README Assets<br/>Embedded visuals"]
            DOC_ASSETS["Documentation Assets<br/>Supporting materials"]
        end
    end
    
    REF --> LICENSE_DOC
    REF --> ASSETS_DOC
    
    LICENSE_DOC --> LICENSE_FILE
    LICENSE_DOC --> COPYRIGHT
    LICENSE_FILE --> ROOT_LICENSE
    
    ASSETS_DOC --> VISUAL_ASSETS
    ASSETS_DOC --> DIAGRAMS
    VISUAL_ASSETS --> README_ASSETS
    DIAGRAMS --> DOC_ASSETS
```

**Sources:** [LICENSE:1-202]()

## License Framework

The MiniMax-M1 project operates under the Apache License 2.0, which provides a permissive open-source licensing framework. The license grants broad usage rights while maintaining appropriate copyright protections.

### Key License Characteristics

| Aspect | Details |
|--------|---------|
| **License Type** | Apache License 2.0 |
| **Copyright Holder** | MiniMax |
| **Copyright Year** | 2025 |
| **License Location** | [LICENSE:1-202]() |
| **Usage Rights** | Reproduce, distribute, modify, sublicense |
| **Patent Protection** | Includes patent license grant |
| **Attribution Requirements** | Must retain copyright notices |

The license text follows the standard Apache 2.0 format with MiniMax-specific copyright attribution. Key permissions include commercial use, modification, distribution, and private use, with requirements for license inclusion and state changes documentation.

**Sources:** [LICENSE:189-190](), [LICENSE:1-176]()

## Project Metadata

The MiniMax-M1 project includes several key identifiers and references that are used throughout the codebase and documentation:

```mermaid
graph LR
    subgraph "Project Identity"
        PROJECT_NAME["MiniMax-M1"]
        MODEL_VARIANTS["Model Variants"]
        VERSION_INFO["Version Information"]
    end
    
    subgraph "Code References"
        CONFIG_CLASS["MiniMaxM1Config<br/>configuration_minimax_m1.py"]
        MODEL_CLASS["MiniMaxM1ForCausalLM<br/>modeling_minimax_m1.py"]
        TOKENIZER_CONFIG["tokenizer_config.json"]
    end
    
    subgraph "Distribution Points"
        HF_40K["MiniMax-M1-40k<br/>HuggingFace Model"]
        HF_80K["MiniMax-M1-80k<br/>HuggingFace Model"]
        GITHUB_REPO["MiniMax-AI/MiniMax-M1<br/>GitHub Repository"]
    end
    
    subgraph "Legal References"
        APACHE_LICENSE["Apache-2.0<br/>SPDX Identifier"]
        COPYRIGHT_NOTICE["Copyright 2025 MiniMax"]
        LICENSE_URL["apache.org/licenses/LICENSE-2.0"]
    end
    
    PROJECT_NAME --> MODEL_VARIANTS
    MODEL_VARIANTS --> HF_40K
    MODEL_VARIANTS --> HF_80K
    
    CONFIG_CLASS --> MODEL_CLASS
    MODEL_CLASS --> TOKENIZER_CONFIG
    
    GITHUB_REPO --> APACHE_LICENSE
    APACHE_LICENSE --> COPYRIGHT_NOTICE
    COPYRIGHT_NOTICE --> LICENSE_URL
```

**Sources:** [LICENSE:189-190](), [LICENSE:195]()

## Reference Material Categories

### Legal Documentation
- **Primary License**: Apache License 2.0 with MiniMax copyright
- **License File**: Complete terms and conditions in [LICENSE:1-202]()
- **Usage Guidelines**: Redistribution and modification requirements
- **Patent Provisions**: Patent license grants and termination conditions

### Project Assets
- **Visual Identity**: Logos, branding materials, and design elements
- **Technical Diagrams**: Architecture visualizations and system diagrams  
- **Documentation Assets**: Supporting materials for deployment guides
- **README Graphics**: Embedded visuals for repository presentation

### Metadata Standards
- **Naming Conventions**: MiniMax-M1 prefix for all project components
- **Version Identifiers**: 40k and 80k variant designations
- **File Naming**: Consistent patterns across configuration and model files
- **Attribution Format**: Standardized copyright and license notices

## Integration Points

The reference materials integrate with the broader MiniMax-M1 ecosystem through several key touchpoints:

- **Configuration System**: License and asset references in model configuration files
- **Documentation Pipeline**: Automated asset inclusion in generated documentation  
- **Distribution Packages**: License bundling with model weights and code
- **Web Interfaces**: Asset usage in online platforms and API documentation

For implementation details of licensing integration, see the deployment guides in [vLLM Deployment](#3.1) and [Transformers Deployment](#3.2). For usage of project assets in documentation, see [Project Assets](#6.2).

**Sources:** [LICENSE:1-202]()

---

