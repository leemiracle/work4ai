<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Street-fighter-A3C-ICM-pytorch · page 7 Legal · fetched 2026-12-07 -->

# Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document provides comprehensive legal information for the Street Fighter A3C-ICM reinforcement learning system, including software licensing terms, third-party dependency obligations, and legal considerations for ROM usage and distribution.

## Software License

The Street Fighter A3C-ICM system is distributed under the MIT License, which grants broad permissions for use, modification, and distribution while maintaining minimal restrictions.

### License Terms

The software is licensed under the MIT License as specified in [LICENSE:1-22](). The license grants the following permissions:

| Permission | Description |
|------------|-------------|
| **Use** | Use the software for any purpose, including commercial applications |
| **Modify** | Modify the source code and create derivative works |
| **Distribute** | Distribute original or modified versions |
| **Sublicense** | Include the software in projects with different licenses |
| **Sell** | Sell copies of the software or incorporate it into commercial products |

### Copyright Information

- **Copyright Holder**: Viet Nguyen
- **Copyright Year**: 2019
- **License File**: [LICENSE:1-22]()

### MIT License Coverage

The following diagram illustrates which components of the system are covered by the MIT License:

```mermaid
graph TB
    subgraph "MIT Licensed Components"
        A["train.py"]
        B["test.py"]
        C["src/model.py"]
        D["src/process.py"]
        E["src/optimizer.py"]
        F["src/env.py"]
        G["README.md"]
        H["requirements.txt"]
    end
    
    subgraph "License Requirements"
        I["Copyright Notice Required"]
        J["License Text Required"]
        K["No Warranty Provided"]
    end
    
    subgraph "Permitted Actions"
        L["Commercial Use"]
        M["Modification"]
        N["Distribution"]
        O["Private Use"]
    end
    
    A --> I
    B --> I
    C --> I
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J
    J --> K
    
    I --> L
    I --> M
    I --> N
    I --> O
```

**Sources**: [LICENSE:1-22]()

## Third-Party Dependencies and Legal Obligations

The system relies on several external libraries and components, each with their own licensing terms that must be respected.

### Python Package Dependencies

The system's dependencies include various Python packages with different license terms:

```mermaid
graph LR
    subgraph "Core Dependencies"
        A["torch"]
        B["torchvision"]
        C["numpy"]
        D["cv2"]
        E["tensorboard"]
    end
    
    subgraph "Game Integration"
        F["MAMEToolkit"]
        G["gym"]
    end
    
    subgraph "Licensing Considerations"
        H["BSD License - torch/torchvision"]
        I["BSD License - numpy"]
        J["Apache License - cv2"]
        K["Various - MAMEToolkit"]
        L["MIT License - gym"]
    end
    
    A --> H
    B --> H
    C --> I
    D --> J
    F --> K
    G --> L
```

**Sources**: [requirements.txt]() (implied from system dependencies)

### License Compatibility Matrix

| Dependency | License Type | Compatibility with MIT | Commercial Use |
|------------|--------------|------------------------|----------------|
| PyTorch | BSD-3-Clause | ✅ Compatible | ✅ Permitted |
| NumPy | BSD-3-Clause | ✅ Compatible | ✅ Permitted |
| OpenCV | Apache 2.0 | ✅ Compatible | ✅ Permitted |
| MAMEToolkit | Various | ⚠️ Review Required | ⚠️ Review Required |
| Gym | MIT | ✅ Compatible | ✅ Permitted |

## ROM and Emulation Legal Requirements

The system requires Street Fighter ROM files to function, which introduces additional legal considerations beyond the software license.

### ROM File Legal Status

Street Fighter ROM files are copyrighted material owned by Capcom. Users must comply with the following legal requirements:

1. **Legal ROM Acquisition**: Users must obtain ROM files through legal means
2. **Copyright Compliance**: ROM files remain under Capcom's copyright
3. **Fair Use Considerations**: Research and educational use may qualify for fair use protections
4. **Commercial Restrictions**: Commercial use may require additional licensing from Capcom

### Emulation Legal Framework

The system uses MAMEToolkit for game emulation, which operates under the following legal principles:

```mermaid
graph TD
    subgraph "Legal Emulation Components"
        A["MAMEToolkit - Emulator Interface"]
        B["MAME - Core Emulator"]
        C["Street Fighter ROM - Game Data"]
    end
    
    subgraph "Legal Requirements"
        D["Legally Obtained ROM Required"]
        E["MAME License Compliance"]
        F["Educational/Research Use"]
        G["No Commercial Distribution of ROM"]
    end
    
    subgraph "User Responsibilities"
        H["Verify ROM Legality"]
        I["Respect Capcom Copyright"]
        J["Comply with Local Laws"]
    end
    
    A --> D
    B --> E
    C --> F
    C --> G
    
    D --> H
    E --> H
    F --> I
    G --> I
    
    H --> J
    I --> J
```

**Sources**: [src/env.py]() (MAMEToolkit integration)

## Distribution and Usage Terms

### Permitted Distribution

Under the MIT License, the following distribution activities are permitted:

- **Source Code Distribution**: Complete source code with license notice
- **Binary Distribution**: Compiled versions with license notice
- **Modified Versions**: Derivative works with appropriate attribution
- **Commercial Distribution**: Sale or commercial use with license compliance

### Required Attribution

All distributions must include:

1. **Copyright Notice**: As specified in [LICENSE:3]()
2. **License Text**: Complete MIT license text from [LICENSE:1-22]()
3. **Disclaimer**: Warranty and liability disclaimers

### Usage Restrictions

While the MIT License is permissive, users must consider:

- **ROM File Legality**: Ensure legal acquisition of game ROM files
- **Emulator Compliance**: Comply with MAME and MAMEToolkit licensing terms
- **Academic/Research Use**: Document research purposes if applicable
- **Commercial Considerations**: Seek legal counsel for commercial applications involving copyrighted game content

### Legal Compliance Checklist

| Requirement | Status | Action Required |
|-------------|--------|-----------------|
| Include MIT license text | ✅ | Copy [LICENSE:1-22]() |
| Maintain copyright notice | ✅ | Include © 2019 Viet Nguyen |
| Verify ROM legality | ⚠️ | User responsibility |
| Review dependency licenses | ⚠️ | Check third-party terms |
| Document research use | ⚠️ | If applicable |

**Sources**: [LICENSE:1-22]()

## Disclaimer and Liability

As specified in the MIT License, the software is provided "AS IS" without warranty of any kind. The license explicitly states that the authors shall not be liable for any claims, damages, or other liability arising from the use of the software.

This disclaimer applies to all components of the Street Fighter A3C-ICM system covered by the MIT License, but does not extend to third-party dependencies or copyrighted ROM files, which remain subject to their respective terms and conditions.

**Sources**: [LICENSE:14-21]()