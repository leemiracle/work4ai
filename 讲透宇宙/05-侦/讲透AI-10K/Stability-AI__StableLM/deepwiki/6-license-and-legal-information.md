<!-- source: DeepWiki mcp.deepwiki.com · repo Stability-AI/StableLM · page 6 License and Legal Information · fetched 2026-11-19 -->

# License and Legal Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides comprehensive information about the licenses that apply to different components of the StableLM repository. It covers model licensing, code licensing, usage restrictions, and attribution requirements. Understanding these legal aspects is crucial for proper usage, distribution, and derivative work creation based on StableLM models and code.

This page focuses specifically on licensing and legal information. For information about how to use StableLM models for inference, see [Usage Guide](#5) and [Getting Started with Hugging Face](#5.1).

## License Overview

StableLM components are licensed under different licenses depending on their nature and intended use. The table below summarizes the licensing structure:

| Component | License | Commercial Use | Modification Allowed | Share-Alike Requirement |
|-----------|---------|----------------|----------------------|-------------------------|
| Base Models (StableLM-Base-Alpha, StableLM-3B-4E1T) | CC BY-SA-4.0 | Yes | Yes | Yes |
| Fine-tuned Models (StableLM-Tuned-Alpha) | CC BY-NC-SA-4.0 | No | Yes | Yes |
| Delta Weights (StableVicuna-13B) | CC BY-NC-SA-4.0 | No | Yes | Yes |
| Repository Code | Apache License 2.0 | Yes | Yes | No |

Sources: [README.md:12-12](), [README.md:24-24](), [README.md:444-448]()

## Model Licensing Structure

```mermaid
flowchart TD
    subgraph "StableLM License Structure"
        direction TB
        
        subgraph "Base Models (CC BY-SA-4.0)"
            SLM3B4E1T["StableLM-3B-4E1T"]
            SLMAlphaV2_3B["StableLM-Base-Alpha-3B-v2"]
            SLMAlphaV2_7B["StableLM-Base-Alpha-7B-v2"]
            SLMAlpha_3B["StableLM-Base-Alpha-3B"]
            SLMAlpha_7B["StableLM-Base-Alpha-7B"]
        end
        
        subgraph "Fine-tuned Models (CC BY-NC-SA-4.0)"
            SLMTunedAlpha_3B["StableLM-Tuned-Alpha-3B"]
            SLMTunedAlpha_7B["StableLM-Tuned-Alpha-7B"]
            StableVicuna["StableVicuna-13B (Delta weights)"]
        end
        
        subgraph "Code (Apache License 2.0)"
            RepoCode["Repository Code"]
            Scripts["Scripts"]
            Configs["Configuration Files"]
        end
        
        SLMAlpha_3B --> SLMTunedAlpha_3B
        SLMAlpha_7B --> SLMTunedAlpha_7B
    end
```

Sources: [README.md:12-13](), [README.md:20-21](), [README.md:24-25](), [README.md:444-448]()

## Base Models Licensing (CC BY-SA-4.0)

The following models are released under the Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA-4.0) license:

1. StableLM-3B-4E1T
2. StableLM-Base-Alpha-3B and StableLM-Base-Alpha-7B
3. StableLM-Base-Alpha-3B-v2 and StableLM-Base-Alpha-7B-v2

This license allows for:
- Commercial and non-commercial use
- Distribution and sharing
- Modification and adaptation
- Creation of derivative works

With the following conditions:
- **Attribution**: You must give appropriate credit to Stability AI, provide a link to the license, and indicate if changes were made.
- **ShareAlike**: If you remix, transform, or build upon the material, you must distribute your contributions under the same license as the original.

Sources: [README.md:12-12](), [README.md:24-24](), [README.md:444-445]()

## Fine-tuned Models Licensing (CC BY-NC-SA-4.0)

The following models are released under the Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (CC BY-NC-SA-4.0) license:

1. StableLM-Tuned-Alpha-3B and StableLM-Tuned-Alpha-7B
2. StableVicuna-13B (released as delta weights)

This license allows for:
- Non-commercial use
- Distribution and sharing
- Modification and adaptation
- Creation of derivative works

With the following conditions:
- **Attribution**: You must give appropriate credit to Stability AI, provide a link to the license, and indicate if changes were made.
- **NonCommercial**: You may not use the material for commercial purposes.
- **ShareAlike**: If you remix, transform, or build upon the material, you must distribute your contributions under the same license as the original.

The non-commercial restriction follows the original license specified by Stanford Alpaca, as these models were fine-tuned using methodologies and/or data from that project.

Sources: [README.md:20-21](), [README.md:154-154](), [README.md:446-447]()

## Code Licensing (Apache License 2.0)

All code in the StableLM repository is licensed under the Apache License 2.0. This includes:

- Python scripts
- Configuration files
- Utility code
- Examples

The Apache License 2.0 is a permissive license that allows:
- Commercial and non-commercial use
- Distribution and modification
- Sublicensing
- Patent grants

With the following conditions:
- Include the original license
- State changes made to the code
- Preserve copyright notices

Sources: [README.md:448-448](), [LICENSE:1-201]()

## License Relationship to Code Components

```mermaid
graph TD
    subgraph "Code Components and Associated Licenses"
        RepoStructure["Repository Structure"]
        
        subgraph "Apache License 2.0"
            Config["Configuration Files<br>(configs/*.yml)"]
            Scripts["Python Scripts"]
            Utils["Utility Functions"]
            Examples["Examples & Notebooks"]
        end
        
        subgraph "Model Weights"
            Base["Base Model Weights<br>(CC BY-SA-4.0)"]
            Tuned["Fine-tuned Model Weights<br>(CC BY-NC-SA-4.0)"]
            Delta["Delta Weights<br>(CC BY-NC-SA-4.0)"]
        end
        
        RepoStructure --> Config
        RepoStructure --> Scripts
        RepoStructure --> Utils
        RepoStructure --> Examples
        RepoStructure --> Base
        RepoStructure --> Tuned
        RepoStructure --> Delta
        
        Config -.-> Base
        Scripts -.-> |"Used to create"| Tuned
        Base --> |"Fine-tuned into"| Tuned
    end
```

Sources: [README.md:444-448](), [LICENSE:1-201]()

## Understanding Creative Commons Licenses

### CC BY-SA-4.0 (Attribution-ShareAlike)

This license requires that others who use your work in any way must give you credit the way you request, and license their new creations under the identical terms. This license is often compared to "copyleft" free and open source software licenses.

Key points:
- **Attribution**: Credit must be given to Stability AI
- **ShareAlike**: Derivative works must be shared under the same license

### CC BY-NC-SA-4.0 (Attribution-NonCommercial-ShareAlike)

This license adds a non-commercial restriction to the ShareAlike license. It allows others to remix, adapt, and build upon your work non-commercially, as long as they credit you and license their new creations under the identical terms.

Key points:
- **Attribution**: Credit must be given to Stability AI
- **NonCommercial**: Cannot be used for commercial purposes
- **ShareAlike**: Derivative works must be shared under the same license

Sources: [README.md:444-447]()

## Commercial Usage Considerations

When considering commercial usage of StableLM models, it's important to understand the licensing distinctions:

1. **Permitted for commercial use**:
   - StableLM-3B-4E1T model
   - StableLM-Base-Alpha models (both original and v2 variants)
   - Repository code (under Apache License 2.0)

2. **Not permitted for commercial use**:
   - StableLM-Tuned-Alpha models
   - StableVicuna-13B delta weights

For commercial applications, you should use the base models or create your own fine-tuned versions of the base models (while adhering to the ShareAlike requirement).

Sources: [README.md:444-447]()

## Attribution Requirements

Proper attribution is required for all StableLM models. According to Creative Commons best practices, attribution should include:

1. Title of the material
2. Name of the creator (Stability AI)
3. Link to the license
4. Indication if changes were made

Example attribution format:
```
This work uses [Model Name] by Stability AI, licensed under [CC BY-SA-4.0 or CC BY-NC-SA-4.0 as appropriate].
[If applicable] Changes were made to the original model.
```

Sources: [README.md:444-445]()

## Derivative Works and ShareAlike Requirements

Both the CC BY-SA-4.0 and CC BY-NC-SA-4.0 licenses include a "ShareAlike" requirement, which means that any derivative works must be distributed under the same license as the original. 

Key implications:
- If you fine-tune a StableLM-Base-Alpha model, your resulting model must be released under CC BY-SA-4.0
- If you modify a StableLM-Tuned-Alpha model, your resulting model must be released under CC BY-NC-SA-4.0

Note that the ShareAlike provision doesn't apply to the outputs generated by the models, only to modifications of the models themselves.

Sources: [README.md:444-447]()

## License Compatibility Considerations

When combining StableLM with other models or code, license compatibility becomes important:

```mermaid
flowchart TD
    subgraph "License Compatibility"
        SLM["StableLM Models"]
        SLM --> BYSA["CC BY-SA-4.0<br>Base Models"]
        SLM --> BYNCSA["CC BY-NC-SA-4.0<br>Tuned Models"]
        
        OtherLicenses["Other Licenses"]
        OtherLicenses --> Permissive["Permissive Licenses<br>MIT, BSD, Apache"]
        OtherLicenses --> Copyleft["Copyleft Licenses<br>GPL, AGPL"]
        OtherLicenses --> Other["Other CC Licenses"]
        
        BYSA --> |"Compatible with"| Apache["Apache 2.0<br>(Code)"]
        BYSA -.-> |"May have<br>compatibility issues"| Copyleft
        
        BYNCSA -.-> |"Not compatible for<br>commercial use"| Permissive
        BYNCSA -.-> |"Not compatible for<br>commercial use"| Copyleft
    end
```

Sources: [README.md:444-448](), [LICENSE:1-201]()

## Special Case: StableVicuna Delta Weights

StableVicuna-13B is released as delta weights due to the licensing restrictions of the underlying LLaMA model. Users need to:

1. Obtain the original LLaMA-13B weights (which has its own license terms)
2. Apply the StableVicuna delta weights
3. Adhere to both the LLaMA license terms and the CC BY-NC-SA-4.0 license of StableVicuna

This is a more complex licensing scenario that requires compliance with multiple licenses.

Sources: [README.md:20-21](), [README.md:154-157]()

## Conclusion

Understanding the licensing terms for StableLM components is essential for proper usage and compliance. The repository uses a dual-licensing approach with Creative Commons licenses for models and Apache License 2.0 for code. Base models allow commercial use (under CC BY-SA-4.0), while fine-tuned models are restricted to non-commercial use (under CC BY-NC-SA-4.0).

When using StableLM, always check the specific license that applies to the component you're using and ensure that your usage complies with the terms of that license. For any legal uncertainties about usage, consult with a legal professional specialized in intellectual property and open-source licensing.

Sources: [README.md:444-448](), [LICENSE:1-201]()