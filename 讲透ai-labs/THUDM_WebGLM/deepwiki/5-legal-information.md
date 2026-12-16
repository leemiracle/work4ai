<!-- source: DeepWiki mcp.deepwiki.com · repo THUDM/WebGLM · page 5 Legal Information · fetched 2026-11-19 -->

# Legal Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [MODEL_LICENSE](MODEL_LICENSE)

</details>



## Overview

This document outlines the dual licensing framework governing the WebGLM repository. Understanding these legal constraints is essential for developers and researchers who intend to use, modify, or distribute any part of the WebGLM system.

WebGLM employs two separate licenses:
1. Apache License 2.0 for the source code
2. Custom Non-Commercial License for the model parameters and data

Sources: [LICENSE](), [MODEL_LICENSE]()

## Licensing Architecture

The following diagram illustrates the dual licensing structure applied to different components of the WebGLM system:

```mermaid
graph TD
    WebGLM["WebGLM Repository"] --> CodeBase["Source Code Components"]
    WebGLM --> ModelArtifacts["Model Artifacts"]
    
    CodeBase --> ApacheLicense["Apache License 2.0<br>LICENSE file"]
    ModelArtifacts --> CustomLicense["Custom Non-Commercial License<br>MODEL_LICENSE file"]
    
    CodeBase --> CodeComponents["Components:
      - webglm/retriever/*
      - webglm/generator/*
      - webglm/scorer/*
      - webglm/utils/*
      - cli_demo.py
      - web_demo.py
      - train scripts"]
    
    ModelArtifacts --> ModelComponents["Components:
      - WebGLM-2B model
      - WebGLM-10B model
      - Model weights
      - WebGLM-QA dataset"]
```

Sources: [LICENSE](), [MODEL_LICENSE]()

## Source Code License (Apache 2.0)

The source code of WebGLM is licensed under the Apache License 2.0, which is a permissive open-source license.

### License Scope and Components

The Apache License 2.0 applies to all software code in the repository, including:

| Component | Path | Purpose |
|-----------|------|---------|
| Retriever | `webglm/retriever/` | Web content retrieval and processing |
| Generator | `webglm/generator/` | Response generation using LLM |
| Scorer | `webglm/scorer/` | Response quality evaluation |
| Interfaces | `cli_demo.py`, `web_demo.py` | User interaction interfaces |
| Training | `train_*.py` | Training scripts for system components |
| Utilities | `webglm/utils/` | Shared utility functions |

### Key Apache 2.0 Terms

```mermaid
graph TD
    ApacheLicense["Apache License 2.0"]
    
    ApacheLicense --> Permissions["Permissions:
      - Commercial use
      - Modification
      - Distribution
      - Patent use
      - Private use"]
    
    ApacheLicense --> Conditions["Conditions:
      - License and copyright notice
      - State changes
      - No trademark use"]
    
    ApacheLicense --> Limitations["Limitations:
      - No warranty
      - No liability"]
```

Sources: [LICENSE:66-164]()

## Model License (Custom Non-Commercial)

The WebGLM model parameters, trained weights, and associated data are covered by a custom non-commercial license that is significantly more restrictive than the Apache License.

### License Scope and Components

The custom non-commercial license applies specifically to:

| Component | Description | Restriction |
|-----------|-------------|-------------|
| Model Parameters | Neural network parameters | Non-commercial use only |
| WebGLM-2B | 2 billion parameter model | Non-commercial use only |
| WebGLM-10B | 10 billion parameter model | Non-commercial use only |
| Training Data | WebGLM-QA dataset | Non-commercial use only |

### Key Custom License Terms

```mermaid
graph TD
    CustomLicense["Custom Model License"]
    
    CustomLicense --> Scope["License Scope:
      - WebGLM model parameters
      - Training data"]
    
    CustomLicense --> Permitted["Permitted Use:
      - Non-commercial research only"]
    
    CustomLicense --> Prohibited["Prohibited Use:
      - Commercial purposes
      - Military applications
      - National security threats
      - Illegal purposes"]
    
    CustomLicense --> Legal["Legal Framework:
      - PRC Law
      - Haidian District Court"]
```

Sources: [MODEL_LICENSE:9-17](), [MODEL_LICENSE:27-29]()

## License Boundaries in System Architecture

The following diagram illustrates how the dual licensing applies to different components in the WebGLM system architecture:

```mermaid
graph TD
    User(["User"]) --> Interface
    
    subgraph "Apache License 2.0"
        Interface["User Interfaces<br>cli_demo.py, web_demo.py"]
        Retriever["LLM-augmented Retriever<br>webglm/retriever/*"]
        Generator["Bootstrapped Generator<br>webglm/generator/*"]
        Scorer["Human Preference-aware Scorer<br>webglm/scorer/*"]
    end
    
    subgraph "Custom Non-Commercial License"
        ModelParams["WebGLM Model Parameters"]
        TrainedWeights["Pre-trained Weights"]
    end
    
    Interface --> Retriever
    Interface --> Generator
    Interface --> Scorer
    
    Generator --> ModelParams
    Generator --> TrainedWeights
```

Sources: [LICENSE](), [MODEL_LICENSE]()

## Compliance Requirements

### For Source Code (Apache 2.0)

When working with the source code:

1. Include the Apache License 2.0 text with any distribution
2. Maintain all copyright notices (Hanyu Lai, Hao Yu, Xiao Liu)
3. Document any significant modifications
4. No trademark rights are granted

Sources: [LICENSE:89-128]()

### For Model Components (Custom License)

When working with the model:

1. Use only for non-commercial research purposes
2. Do not use for commercial, military, or illegal purposes
3. Do not use in ways that may "undermine China's national security and national unity"
4. No warranties or liability protection is provided

Sources: [MODEL_LICENSE:9-25]()

## Integration Considerations

The restrictive nature of the model license affects how WebGLM can be integrated with other systems:

| Integration Scenario | Compatibility |
|----------------------|---------------|
| Using WebGLM code with your own models | Compatible with commercial use |
| Using WebGLM models in any system | Non-commercial research only |
| Modifying WebGLM code | Compatible (must comply with Apache 2.0) |
| Training new models using WebGLM architecture | Compatible |
| Distributing WebGLM model weights | Restricted to non-commercial context |
| Complete WebGLM system (code + models) | Non-commercial research only |

Sources: [LICENSE](), [MODEL_LICENSE]()

## Use Case Examples

The following table illustrates practical examples of allowed and prohibited uses:

| Use Case | Allowed? | Explanation |
|----------|----------|-------------|
| Academic research project | Yes | Non-commercial research is permitted |
| Educational demonstrations | Yes | Educational use is non-commercial |
| Commercial web service | No | Using the model commercially is prohibited |
| Military applications | No | Explicitly prohibited by model license |
| Modified code with different models | Yes | Source code can be used commercially |
| Personal non-profit projects | Yes | Non-commercial use is permitted |

Sources: [MODEL_LICENSE:9-17]()

## Governing Law and Dispute Resolution

Any dispute arising from the model license is subject to:
- Laws of the People's Republic of China
- Jurisdiction of the Haidian District People's Court in Beijing

Source: [MODEL_LICENSE:27-29]()

## Disclaimer

Both licenses explicitly disclaim warranties and limit liability. The WebGLM system and models are provided "AS IS" without any warranty of any kind.

Sources: [LICENSE:143-164](), [MODEL_LICENSE:19-25]()

## Further Considerations

For specific legal questions regarding usage or redistribution:
1. Consult the full license texts in the repository
2. Seek independent legal advice for specific use cases
3. Note that the model license states it is "subject to update to a more comprehensive version"

Sources: [LICENSE](), [MODEL_LICENSE:31]()