<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/ditto-talkinghead · page 7 Legal Information · fetched 2026-11-22 -->

# Legal Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document specifies the licensing terms and conditions for the Ditto Talking Head synthesis system. The system is distributed under the Apache License, Version 2.0.

## License Overview

The Ditto Talking Head synthesis system is licensed under the Apache License, Version 2.0, effective January 2004. This license applies to all source code, configuration files, and documentation in the repository.

### License Coverage

```mermaid
flowchart TD
    subgraph "Licensed Components"
        inference_py["inference.py"]
        cvt_script["cvt_onnx_to_trt.py"]
        avatar_registrar["AvatarRegistrar"]
        audio2motion["Audio2Motion"]
        config_files["Configuration (.pkl files)"]
    end
    
    license["Apache License 2.0"]
    
    inference_py --> license
    cvt_script --> license
    avatar_registrar --> license
    audio2motion --> license
    config_files --> license
    
    license --> section2["Section 2: Copyright Grant"]
    license --> section3["Section 3: Patent Grant"]
    license --> section4["Section 4: Redistribution"]
    license --> section7["Section 7: Warranty Disclaimer"]
    license --> section8["Section 8: Liability Limitation"]
```

Sources: [LICENSE:1-201]()

## License Terms

### Rights Granted

The Apache License 2.0 grants the following rights:

| Right | License Section | Description |
|-------|----------------|-------------|
| Copyright License | Section 2 | Perpetual, worldwide, non-exclusive, royalty-free copyright license to reproduce, prepare derivative works, publicly display, publicly perform, sublicense, and distribute |
| Patent License | Section 3 | Perpetual, worldwide, non-exclusive, royalty-free patent license to make, have made, use, offer to sell, sell, import, and otherwise transfer |

### Redistribution Conditions

Section 4 requires compliance with the following conditions when redistributing:

1. **License Copy**: Provide a copy of this License to recipients
2. **Attribution**: Retain all copyright, patent, trademark, and attribution notices from the Source form
3. **Modification Notice**: Cause modified files to carry prominent notices stating the changes
4. **NOTICE File**: If the Work includes a NOTICE text file, include readable copy of attribution notices in derivative works

Sources: [LICENSE:66-128]()

## Distribution Requirements

### Redistribution Workflow

```mermaid
flowchart TD
    distribute["Distribute Ditto System"]
    
    distribute --> check_source{"Source or Object form?"}
    
    check_source -->|"Source"| source_reqs["Requirements:
    - Include LICENSE file
    - Retain copyright notices
    - Mark modified files"]
    
    check_source -->|"Object"| object_reqs["Requirements:
    - Include LICENSE file
    - Provide attribution notices
    - Include NOTICE file contents"]
    
    source_reqs --> modifications{"Made modifications?"}
    object_reqs --> modifications
    
    modifications -->|"Yes"| modified["Additional Requirements:
    - Mark changed files (Section 4b)
    - State changes made"]
    
    modifications -->|"No"| compliant["Distribution Compliant"]
    modified --> compliant
```

Sources: [LICENSE:89-128]()

## Third-Party Dependencies

The Ditto system uses external model files and dependencies that may have separate licenses:

### Model Files

Pre-trained models referenced in the system may have independent licensing:

| Model Type | File Extensions | License Status |
|------------|----------------|----------------|
| PyTorch Models | `.pth`, `.pt`, `.pth.tar` | Check individual model licenses |
| ONNX Models | `.onnx` | Check individual model licenses |
| Configuration | `.pkl` files | Covered by Apache 2.0 |

### Component Dependencies

```mermaid
graph TD
    ditto_system["Ditto System (Apache 2.0)"]
    
    ditto_system --> pytorch_models["PyTorch Models (.pth)"]
    ditto_system --> onnx_models["ONNX Models (.onnx)"]
    ditto_system --> config_files["Config Files (.pkl)"]
    
    pytorch_models --> separate_license["May have separate licenses"]
    onnx_models --> separate_license
    config_files --> apache_license["Apache 2.0"]
    
    separate_license --> verify["Verify licensing before use"]
```

Sources: [LICENSE:1-201]()

## Warranty and Liability

### Warranty Disclaimer (Section 7)

The software is provided on an "AS IS" basis, without warranties or conditions of any kind, including:

- No warranty of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A PARTICULAR PURPOSE
- Users are solely responsible for determining appropriateness of use
- Users assume all risks associated with exercising permissions under the license

### Liability Limitation (Section 8)

Contributors shall not be liable for damages including:
- Direct, indirect, special, incidental, or consequential damages
- Damages for loss of goodwill, work stoppage, computer failure or malfunction
- Any and all other commercial damages or losses

Sources: [LICENSE:143-163]()

## Patent License (Section 3)

The Apache License 2.0 includes patent protection:

### Patent Grant
Each Contributor grants a perpetual, worldwide, non-exclusive, royalty-free patent license to make, have made, use, offer to sell, sell, import, and otherwise transfer the Work.

### Patent Termination
Patent licenses granted under this License terminate if you institute patent litigation against any entity alleging that the Work constitutes direct or contributory patent infringement.

### License Relationship to Code Components

```mermaid
classDiagram
    class ApacheLicense2_0 {
        +section2_copyright_license()
        +section3_patent_license()
        +section4_redistribution()
        +section7_warranty_disclaimer()
        +section8_liability_limitation()
    }
    
    class inference_py {
        +main()
        +run_inference()
    }
    
    class cvt_onnx_to_trt_py {
        +convert_models()
    }
    
    class AvatarRegistrar {
        +register_avatar()
    }
    
    class Audio2Motion {
        +audio_to_motion()
    }
    
    ApacheLicense2_0 ||--|| inference_py : "governs"
    ApacheLicense2_0 ||--|| cvt_onnx_to_trt_py : "governs"
    ApacheLicense2_0 ||--|| AvatarRegistrar : "governs"
    ApacheLicense2_0 ||--|| Audio2Motion : "governs"
```

Sources: [LICENSE:73-87]()

## Patent Considerations

The Apache License 2.0 includes a patent license from contributors. This means:

1. Contributors grant you a patent license for their contributions
2. If you initiate patent litigation against any entity alleging that the work infringes a patent, your rights under the license will terminate

This provision helps protect the community from patent litigation while allowing commercial use of the software.

Sources: [LICENSE:73-87]()

## Proper Attribution

When using the Ditto Talking Head system in published work, it is good practice to cite the original work. While the specific citation format is not mandated by the license, including proper attribution helps acknowledge the original creators and complies with the license requirements.

## Conclusion

The Ditto Talking Head system is released under the Apache License 2.0, a permissive license that allows for broad use, modification, and distribution while requiring proper attribution and notification of changes. When using this system, ensure you comply with all license terms, particularly if you distribute modified versions or incorporate it into commercial products.

For specific legal advice related to your use case, consult with a legal professional familiar with open-source licensing.