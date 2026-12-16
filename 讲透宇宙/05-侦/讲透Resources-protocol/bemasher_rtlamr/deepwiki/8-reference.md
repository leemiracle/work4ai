<!-- source: DeepWiki mcp.deepwiki.com · repo bemasher/rtlamr · page 8 Reference · fetched 2026-11-16 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/fcc_label_01.png](assets/fcc_label_01.png)
- [assets/fcc_label_02.png](assets/fcc_label_02.png)
- [assets/fcc_label_03.png](assets/fcc_label_03.png)
- [misc/example.jpg](misc/example.jpg)

</details>



This page provides an overview of additional reference materials, examples, and regulatory documentation included with rtlamr. These materials supplement the core documentation with practical examples, compliance information, and supplementary assets that aid in understanding and deploying rtlamr systems.

For detailed usage examples and sample data, see [Examples](#8.1). For FCC compliance labels and regulatory documentation, see [Regulatory Assets](#8.2).

## Overview

The rtlamr project includes several categories of reference materials organized into dedicated directories and assets:

- **Example Materials**: Sample images and demonstration data used for documentation.
- **Regulatory Assets**: FCC compliance labels and regulatory documentation for smart meter hardware.
- **Miscellaneous Assets**: Supporting documentation artifacts.

## Reference Material Organization

```mermaid
graph TD
    subgraph "Reference Materials"
        REF["Reference Documentation"]
        
        subgraph "Examples (8.1)"
            MISC["misc/ Directory"]
            EXJPG["example.jpg"]
            LOGS["Sample Log Files"]
        end
        
        subgraph "Regulatory (8.2)"
            ASSETS["assets/ Directory"] 
            FCC1["fcc_label_01.png"]
            FCC2["fcc_label_02.png"]
            FCC3["fcc_label_03.png"]
        end
        
        subgraph "Code Entities"
            MAIN["main.go"]
            PKT["PacketConfig"]
            LOG["LogMessage"]
        end
    end
    
    REF --> MISC
    REF --> ASSETS
    
    MISC --> EXJPG
    ASSETS --> FCC1
    ASSETS --> FCC2
    ASSETS --> FCC3
    
    MAIN -.-> PKT
    PKT -.-> LOG
    LOG -.-> LOGS
```

**Reference Material Structure**: This diagram shows how reference materials are organized within the project structure, connecting asset files to their conceptual usage in the code.

Sources: [misc/example.jpg:1-1](), [assets/fcc_label_01.png:1-1](), [assets/fcc_label_02.png:1-1](), [assets/fcc_label_03.png:1-1]()

## File System Layout

The reference materials are organized in the following directory structure:

| Directory | Purpose | Contents |
|-----------|---------|----------|
| `misc/` | Example materials and demonstrations | Sample images (e.g., `example.jpg`) |
| `assets/` | Regulatory and compliance assets | FCC labels (`fcc_label_01.png` through `fcc_label_03.png`) |

## Regulatory Context and Code Mapping

The regulatory assets provide visual evidence of the FCC compliance for the meters rtlamr is designed to decode. In the "Code Entity Space," these relate to how messages are identified and logged.

```mermaid
flowchart LR
    subgraph "Natural Language / Physical Space"
        METER["Smart Meter"]
        FCC_LBL["FCC Label (assets/)"]
        REG["Regulatory Compliance"]
    end
    
    subgraph "Code Entity Space"
        DECODE["decoder.go"]
        S_TYPE["Meter Type (SCM/IDM)"]
        LOG_MSG["LogMessage struct"]
    end
    
    METER -- carries --> FCC_LBL
    FCC_LBL -- identifies --> S_TYPE
    S_TYPE -- processed by --> DECODE
    DECODE -- generates --> LOG_MSG
```

**Regulatory to Code Mapping**: This diagram bridges the physical regulatory assets found in the `assets/` directory to the internal data structures like `LogMessage` that represent the data transmitted by these regulated devices.

Sources: [assets/fcc_label_01.png:1-1](), [assets/fcc_label_02.png:1-1](), [assets/fcc_label_03.png:1-1]()

## Asset Types and Usage

### Example Assets
The `misc/` directory contains demonstration materials. The `example.jpg` file [misc/example.jpg:1-26]() serves as a photographic reference for the environment or hardware typically associated with the project.

### Regulatory Assets  
The `assets/` directory houses FCC compliance materials essential for understanding the legal operation of the meters being monitored:
- `fcc_label_01.png`: Equipment authorization label [assets/fcc_label_01.png:1-27]().
- `fcc_label_02.png`: Secondary equipment label [assets/fcc_label_02.png:1-7]().
- `fcc_label_03.png`: Detailed regulatory marking [assets/fcc_label_03.png:1-41]().

These labels are required for devices operating in the 900MHz ISM bands, which rtlamr monitors.

## Practical Applications

Reference materials serve several key purposes:

1. **Learning and Training**: Example files demonstrate the physical context of smart meters.
2. **Compliance Documentation**: Regulatory assets provide the FCC IDs and technical constraints of the target hardware.
3. **Troubleshooting**: Visual references help users identify meter types (SCM, IDM, R900) by comparing physical labels to the documentation.

## File Format Details

| File | Format | Purpose |
|------|--------|---------|
| `example.jpg` | JPEG | Photographic reference asset |
| `fcc_label_*.png` | PNG | High-resolution regulatory labels |

The image assets use standard formats. The FCC labels use PNG to maintain text legibility for regulatory identification.

## Related Documentation

- See [Examples](#8.1) for detailed sample outputs and usage demonstrations.
- See [Regulatory Assets](#8.2) for the complete collection of FCC compliance documentation.
- See [Glossary](#9) for definitions of terms like **SCM**, **IDM**, and **ISM band** found on these labels.

Sources: [misc/example.jpg:1-26](), [assets/fcc_label_01.png:1-27](), [assets/fcc_label_02.png:1-7](), [assets/fcc_label_03.png:1-41]()

---

