<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/radial-attention · page 6 License and Legal · fetched 2026-11-22 -->

# License and Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENCE.txt](LICENCE.txt)

</details>



This document covers the licensing terms and legal information for the Radial Attention system. It explains the rights and obligations for users, contributors, and developers working with the codebase.

For information about installation and setup requirements, see [Installation and Setup](#5). For details about the core system architecture, see [Core Radial Attention System](#2).

## License Overview

The Radial Attention system is released under the **Apache License, Version 2.0**, with copyright held by MIT HAN Lab. This is a permissive open-source license that allows broad usage while maintaining certain attribution and warranty disclaimer requirements.

### License Structure

```mermaid
graph TB
    subgraph "Apache License 2.0"
        LICENSE[LICENCE.txt]
        COPYRIGHT["Copyright 2025 MIT HAN Lab"]
        TERMS["Apache 2.0 Terms and Conditions"]
    end
    
    subgraph "Covered Components"
        CORE["radial_attn/*"]
        HUNYUAN["hunyuan_video/*"]
        WAN["wan/*"]
        SCRIPTS["*.py inference scripts"]
        CONFIGS["*.sh shell scripts"]
    end
    
    subgraph "Third-Party Dependencies"
        PYTORCH["PyTorch"]
        DIFFUSERS["Diffusers"]
        FLASHINFER["FlashInfer Submodule"]
        TRANSFORMERS["Transformers"]
    end
    
    LICENSE --> COPYRIGHT
    LICENSE --> TERMS
    
    TERMS --> CORE
    TERMS --> HUNYUAN
    TERMS --> WAN
    TERMS --> SCRIPTS
    TERMS --> CONFIGS
    
    CORE -.-> PYTORCH
    HUNYUAN -.-> DIFFUSERS
    WAN -.-> TRANSFORMERS
    CORE -.-> FLASHINFER
```

**Sources:** [LICENCE.txt:1-202]()

## Key Terms and Permissions

### Granted Rights

The Apache License 2.0 provides the following permissions:

| Permission | Description | Code Reference |
|------------|-------------|----------------|
| **Use** | Run the software for any purpose | All `.py` files in repository |
| **Modification** | Create derivative works | `radial_attn/`, `hunyuan_video/`, `wan/` |
| **Distribution** | Share original or modified versions | Entire codebase |
| **Patent Grant** | Use any patents covering the software | Contributors' patent claims |
| **Private Use** | Use privately without disclosure | All components |
| **Commercial Use** | Use for commercial purposes | All inference scripts |

### License Compliance Workflow

```mermaid
graph TD
    START["Using Radial Attention"]
    
    subgraph "Distribution Requirements"
        INCLUDE_LICENSE["Include LICENCE.txt"]
        INCLUDE_COPYRIGHT["Include Copyright Notice"]
        MARK_CHANGES["Mark Modified Files"]
        INCLUDE_NOTICE["Include NOTICE file if exists"]
    end
    
    subgraph "Patent Considerations"
        NO_PATENT_LITIGATION["No Patent Litigation Against Project"]
        PATENT_TERMINATION["Patent License Terminates if Sued"]
    end
    
    subgraph "Compliance Actions"
        COPY_LICENSE["Copy LICENCE.txt to distribution"]
        ADD_HEADERS["Add license headers to modified files"]
        DOCUMENT_CHANGES["Document modifications in source"]
        RETAIN_NOTICES["Retain all existing notices"]
    end
    
    START --> INCLUDE_LICENSE
    INCLUDE_LICENSE --> INCLUDE_COPYRIGHT
    INCLUDE_COPYRIGHT --> MARK_CHANGES
    MARK_CHANGES --> INCLUDE_NOTICE
    
    START --> NO_PATENT_LITIGATION
    NO_PATENT_LITIGATION --> PATENT_TERMINATION
    
    INCLUDE_LICENSE --> COPY_LICENSE
    INCLUDE_COPYRIGHT --> ADD_HEADERS
    MARK_CHANGES --> DOCUMENT_CHANGES
    INCLUDE_NOTICE --> RETAIN_NOTICES
```

**Sources:** [LICENCE.txt:89-128](), [LICENCE.txt:66-87]()

## Attribution Requirements

### Copyright Notice

The required copyright notice format is specified in the license:

```
Copyright 2025 MIT HAN Lab

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
```

### File Modification Headers

When modifying source files, developers must add prominent notices indicating changes. The license requires modified files to carry notices stating the modifications were made.

**Sources:** [LICENCE.txt:189-201](), [LICENCE.txt:97-98]()

## Third-Party Dependencies

The Radial Attention system integrates with several third-party libraries, each with their own licensing terms:

### Dependency License Matrix

| Component | License | Integration Type | Files |
|-----------|---------|------------------|-------|
| **PyTorch** | BSD-3-Clause | Runtime Dependency | `requirements.txt` |
| **Diffusers** | Apache 2.0 | Runtime Dependency | `hunyuan_video/`, `wan/` |
| **Transformers** | Apache 2.0 | Runtime Dependency | Model loading code |
| **FlashInfer** | Apache 2.0 | Git Submodule | `3rdparty/flashinfer/` |

### Submodule Licensing

```mermaid
graph LR
    subgraph "Main Repository"
        MAIN_REPO["radial-attention"]
        MAIN_LICENSE["Apache 2.0 License"]
    end
    
    subgraph "Git Submodules"
        FLASHINFER_SUB["3rdparty/flashinfer"]
        FLASHINFER_LICENSE["FlashInfer Apache 2.0"]
    end
    
    subgraph "Runtime Dependencies"
        PYTORCH_DEP["PyTorch"]
        DIFFUSERS_DEP["Diffusers"]
        TRANSFORMERS_DEP["Transformers"]
    end
    
    MAIN_REPO --> MAIN_LICENSE
    MAIN_REPO --> FLASHINFER_SUB
    FLASHINFER_SUB --> FLASHINFER_LICENSE
    
    MAIN_REPO -.-> PYTORCH_DEP
    MAIN_REPO -.-> DIFFUSERS_DEP
    MAIN_REPO -.-> TRANSFORMERS_DEP
```

**Sources:** [LICENCE.txt:1-202]()

## Warranty and Liability Disclaimers

### "AS IS" Basis

The Apache License includes important disclaimers:

- **No Warranty**: Software provided "AS IS" without warranties of any kind
- **No Liability**: Contributors not liable for damages from use of the software
- **User Responsibility**: Users assume all risks when using the software

### Key Disclaimer Sections

| Section | Coverage | License Lines |
|---------|----------|---------------|
| **Section 7** | Warranty Disclaimer | [LICENCE.txt:143-151]() |
| **Section 8** | Liability Limitation | [LICENCE.txt:153-163]() |
| **Section 9** | Additional Liability | [LICENCE.txt:165-174]() |

## Compliance Best Practices

### For End Users

1. **Include License**: Always include `LICENCE.txt` with distributions
2. **Preserve Copyright**: Maintain copyright notices in source files
3. **Document Usage**: Keep records of how the software is used

### For Contributors

1. **Contribution Agreement**: Contributions submitted under Apache 2.0 terms
2. **Original Work**: Ensure contributions are original or properly licensed
3. **Patent Rights**: Understand patent grant implications

### For Commercial Users

1. **Commercial Use Permitted**: No restrictions on commercial usage
2. **Patent Protection**: Benefit from patent grant provisions
3. **Compliance Documentation**: Maintain compliance records for audits

**Sources:** [LICENCE.txt:130-136](), [LICENCE.txt:66-87]()

## Contact and Legal Questions

For legal questions regarding the Radial Attention system licensing, contact MIT HAN Lab. The copyright holder information is specified in the license file as "MIT HAN Lab" with a 2025 copyright date.

**Sources:** [LICENCE.txt:189]()