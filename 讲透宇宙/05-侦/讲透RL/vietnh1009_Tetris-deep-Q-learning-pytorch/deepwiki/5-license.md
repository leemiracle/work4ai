<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Tetris-deep-Q-learning-pytorch · page 5 License · fetched 2026-12-07 -->

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document covers the legal terms and conditions governing the use, modification, and distribution of the Tetris Deep Q-Learning codebase. The license defines the rights and obligations of users who wish to use, modify, or redistribute any part of this software system.

## License Overview

The Tetris Deep Q-Learning repository is distributed under the MIT License, which is a permissive open-source license that allows broad usage rights while maintaining minimal restrictions. The license applies to all components of the system including the neural network implementation, game environment, training scripts, and associated documentation.

### License Details

| **License Type** | MIT License |
|------------------|-------------|
| **Copyright Holder** | Viet Nguyen |
| **Copyright Year** | 2020 |
| **License File** | `LICENSE` |

The complete license text is located in [LICENSE:1-22]() and follows the standard MIT License format with specific copyright attribution to Viet Nguyen.

Sources: [LICENSE:1-22]()

## Usage Rights

The MIT License grants users extensive rights to use and modify the software without restriction. The following rights are explicitly granted:

```mermaid
graph TB
    subgraph "Granted Rights"
        Use["Use"]
        Modify["Modify"] 
        Publish["Publish"]
        Distribute["Distribute"]
        Sublicense["Sublicense"]
        Sell["Sell"]
    end
    
    subgraph "Code Components"
        TrainScript["train.py"]
        TestScript["test.py"]
        DQN["src/deep_q_network.py"]
        TetrisGame["src/tetris.py"]
        TrainedModel["trained_models/tetris"]
    end
    
    subgraph "Documentation"
        License["LICENSE"]
        ReadMe["README.md"]
        Demo["demo/tetris.gif"]
    end
    
    Use --> TrainScript
    Use --> TestScript
    Use --> DQN
    Use --> TetrisGame
    Use --> TrainedModel
    
    Modify --> TrainScript
    Modify --> TestScript
    Modify --> DQN
    Modify --> TetrisGame
    
    Distribute --> License
    Distribute --> ReadMe
    Distribute --> Demo
    
    Sublicense --> TrainScript
    Sublicense --> TestScript
    Sublicense --> DQN
    Sublicense --> TetrisGame
    
    Sell --> TrainScript
    Sell --> TestScript
    Sell --> DQN
    Sell --> TetrisGame
    Sell --> TrainedModel
```

**Licensed Rights for Code Components**

Users may exercise these rights without restriction on all system components:

- **Training System**: `train.py` and associated training logic
- **Testing System**: `test.py` and evaluation scripts  
- **Neural Network**: `src/deep_q_network.py` and the `DeepQNetwork` class
- **Game Environment**: `src/tetris.py` and the `Tetris` class
- **Trained Models**: `trained_models/tetris` and serialized network weights

Sources: [LICENSE:5-10]()

## Distribution Requirements

Any distribution of the software or substantial portions thereof must comply with specific attribution requirements. The license mandates inclusion of copyright notice and license terms in all distributed copies.

### Required Attribution Elements

```mermaid
flowchart TD
    subgraph "Distribution Package"
        SourceCode["Source Code Files"]
        Documentation["Documentation Files"]
        BinaryFiles["Binary/Compiled Files"]
    end
    
    subgraph "Required Inclusions"
        CopyrightNotice["Copyright Notice<br/>© 2020 Viet Nguyen"]
        LicenseNotice["License Notice<br/>MIT License Terms"]
        PermissionNotice["Permission Notice<br/>Lines 5-10 of LICENSE"]
    end
    
    subgraph "Distribution Channels"
        DirectDownload["Direct Download"]
        PackageManager["Package Manager"]
        ForkRepository["Fork Repository"]
        ModifiedVersion["Modified Version"]
    end
    
    SourceCode --> CopyrightNotice
    Documentation --> CopyrightNotice
    BinaryFiles --> CopyrightNotice
    
    SourceCode --> LicenseNotice
    Documentation --> LicenseNotice
    BinaryFiles --> LicenseNotice
    
    SourceCode --> PermissionNotice
    Documentation --> PermissionNotice
    BinaryFiles --> PermissionNotice
    
    CopyrightNotice --> DirectDownload
    CopyrightNotice --> PackageManager
    CopyrightNotice --> ForkRepository
    CopyrightNotice --> ModifiedVersion
    
    LicenseNotice --> DirectDownload
    LicenseNotice --> PackageManager
    LicenseNotice --> ForkRepository
    LicenseNotice --> ModifiedVersion
```

**Mandatory Attribution Requirements**

All distributions must include:

1. **Copyright Notice**: [LICENSE:3]() - `Copyright (c) 2020 Viet Nguyen`
2. **License Text**: [LICENSE:12-13]() - Complete MIT License terms
3. **Permission Notice**: [LICENSE:5-10]() - Usage rights declaration

Sources: [LICENSE:12-13]()

## Warranty and Liability Disclaimers

The MIT License includes comprehensive warranty disclaimers and liability limitations that apply to all components of the Tetris Deep Q-Learning system.

### Warranty Disclaimer

The software is provided "as is" without warranty of any kind, as specified in [LICENSE:15-17](). This disclaimer applies to:

| **Component** | **Warranty Status** |
|---------------|---------------------|
| `DeepQNetwork` class | No warranty |
| `Tetris` game environment | No warranty |
| `train.py` training process | No warranty |
| `test.py` evaluation system | No warranty |
| `trained_models/tetris` | No warranty |
| Demo outputs | No warranty |

### Liability Limitations

The license explicitly limits liability for damages arising from software use [LICENSE:18-21](). The copyright holder and contributors are not liable for:

- Direct damages from software defects
- Indirect damages from usage
- Consequential damages from distribution
- Claims arising from contract, tort, or other legal theories

Sources: [LICENSE:15-21]()

## License Compliance Workflow

Organizations and individuals using this software should follow established procedures to ensure license compliance:

```mermaid
sequenceDiagram
    participant User
    participant Repository as "Repository"
    participant License as "LICENSE File"
    participant Distribution as "Distribution Package"
    participant Legal as "Legal Compliance"
    
    User->>Repository: "Access codebase"
    Repository->>License: "Review license terms"
    License->>User: "MIT License terms"
    
    User->>User: "Develop modifications"
    User->>Distribution: "Prepare distribution"
    
    Distribution->>License: "Include copyright notice"
    Distribution->>License: "Include license text"
    Distribution->>Legal: "Verify compliance"
    
    Legal->>User: "Approved for distribution"
    User->>Repository: "Distribute derivative work"
    
    Note over User,Repository: "License obligations fulfilled"
```

**Compliance Checklist**

For any distribution of this software:

1. ✅ Include complete [LICENSE:1-22]() file
2. ✅ Maintain copyright notice `Copyright (c) 2020 Viet Nguyen`
3. ✅ Include permission text from [LICENSE:5-10]()
4. ✅ Include warranty disclaimer from [LICENSE:15-17]()
5. ✅ Include liability limitation from [LICENSE:18-21]()

Sources: [LICENSE:1-22]()