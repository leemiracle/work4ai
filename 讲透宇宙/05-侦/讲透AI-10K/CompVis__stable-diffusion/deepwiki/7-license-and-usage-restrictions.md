<!-- source: DeepWiki mcp.deepwiki.com · repo CompVis/stable-diffusion · page 7 License and Usage Restrictions · fetched 2026-11-19 -->

# License and Usage Restrictions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page documents the licensing terms and usage restrictions that apply to the Stable Diffusion model and its associated code. Understanding these restrictions is essential for both research and commercial applications of the model.

## Overview of License

Stable Diffusion is released under the **CreativeML Open RAIL-M** license (dated August 22, 2022). This license was developed to balance open science with responsible AI development, allowing for broad use while preventing specific harmful applications.

```mermaid
flowchart TD
    A["CreativeML Open RAIL-M License"]
    A --> B["Permissive Grant of Rights"]
    A --> C["Use-based Restrictions"]
    
    B --> D["Copyright License"]
    B --> E["Patent License"]
    
    C --> F["Prohibited Uses Listed in Attachment A"]
    
    D --> G["Reproduce, Display, and Distribute"]
    E --> H["Make, Use, Sell, and Import"]
    
    F --> I["Legal Violations"]
    F --> J["Harm to Minors"]
    F --> K["False Information"]
    F --> L["Personal Data Misuse"]
    F --> M["Harassment"]
    F --> N["Automated Decision Making"]
    F --> O["Discrimination"]
    F --> P["Exploitation of Vulnerabilities"]
    F --> Q["Medical Advice"]
    F --> R["Law Enforcement/Justice Administration"]
```

Sources: [LICENSE:1-83](), [README.md:52-54]()

## License Goals and Structure

The CreativeML Open RAIL-M license serves dual purposes:

1. **Open Development**: Provides permissive rights similar to open-source licenses for research and development
2. **Responsible Use**: Incorporates specific restrictions to prevent harmful applications

The license consists of four main sections:
- **Preamble**: Background and goals
- **Intellectual Property Rights**: Copyright and patent grants
- **Conditions of Usage, Distribution, and Redistribution**: Terms for sharing and modifying
- **Other Provisions**: Disclaimers, liability limitations, and additional terms

```mermaid
graph TD
    subgraph "License_Structure"
        A["CreativeML Open RAIL-M License"]
        A --> B["Section I: Preamble"]
        A --> C["Section II: IP Rights"]
        A --> D["Section III: Usage Conditions"]
        A --> E["Section IV: Other Provisions"]
        A --> F["Attachment A: Use Restrictions"]
    end
    
    subgraph "Code_Repository"
        G["Stable Diffusion Repository"]
        G --> I["Model Weights"]
        G --> J["Source Code"]
        G --> K["Scripts"]
    end
    
    H["LICENSE File"] --- A
    G --- H
```

Sources: [LICENSE:6-62](), [README.md:53-54]()

## Intellectual Property Rights

The license grants broad intellectual property rights, making it permissive in many ways:

1. **Copyright License**: Perpetual, worldwide, non-exclusive, royalty-free rights to reproduce, display, and distribute the model and complementary material
2. **Patent License**: Rights to make, use, sell, and import the model and complementary material

These rights are subject to the usage restrictions specified in the license.

Sources: [LICENSE:35-41]()

## Usage Restrictions

The license explicitly prohibits using the model or its derivatives for certain purposes. These restrictions are detailed in Attachment A of the license and include:

| Prohibited Use Category | Description |
|-------------------------|-------------|
| Legal violations | Any way that violates applicable laws or regulations |
| Harm to minors | Exploiting or harming minors |
| Disinformation | Generating false information to harm others |
| Privacy violations | Generating personal identifiable information to harm individuals |
| Harassment | Defaming, disparaging, or harassing others |
| Automated decision-making | Fully automated decisions that impact legal rights or create binding obligations |
| Discrimination (behavior-based) | Discriminating based on online/offline social behavior or personal characteristics |
| Vulnerability exploitation | Exploiting vulnerabilities of specific groups |
| Discrimination (protected categories) | Discriminating based on legally protected characteristics |
| Medical advice | Providing medical advice or medical results interpretation |
| Legal/justice systems | Administration of justice, law enforcement, immigration, or asylum processes |

Sources: [LICENSE:67-82]()

## Model Distribution and Derivatives

When distributing the model or its derivatives, you must:

1. Include the use-based restrictions in any legal agreement governing the use or distribution
2. Provide a copy of the license to recipients
3. Mark any modified files with notices of your changes
4. Retain all copyright, patent, trademark, and attribution notices

Even if derivatives of the model are released under different license terms, they must still include the same use-based restrictions.

```mermaid
flowchart LR
    A["Original Model"] --> B["Your Distribution"]
    A --> C["Your Derivative Model"]
    
    B --> D["Third Party Recipients"]
    C --> E["Modified Distribution"]
    
    D -.-> F["Must Comply with\nUse Restrictions"]
    E -.-> F
    
    G["License Terms"] --> B
    G --> C
    
    subgraph "Requirements"
        H["Include Use Restrictions"]
        I["Provide License Copy"]
        J["Mark Modified Files"]
        K["Retain Notices"]
    end
    
    B --- H
    B --- I
    B --- J
    B --- K
    
    C --- H
```

Sources: [LICENSE:43-50](), [README.md:52]()

## Commercial Use Considerations

While commercial use is permitted under the license, the README explicitly states:

> **We do not recommend using the provided weights for services or products without additional safety mechanisms and considerations**

This caution is due to known limitations and biases documented in the model card. The weights are described as "research artifacts and should be treated as such."

For commercial applications, consider implementing:
- Additional safety filters beyond the included Safety Checker Module
- Content moderation systems
- User guidelines and restrictions
- Monitoring and feedback mechanisms

Sources: [README.md:52]()

## Model Outputs

The license makes the following claims regarding outputs generated by the model:

1. The licensor claims no rights in the output you generate using the model
2. You are accountable for the output you generate and its subsequent uses
3. No use of the output can contravene any provision stated in the license

This means that while you generally own the outputs, you remain responsible for ensuring they don't violate the use restrictions.

Sources: [LICENSE:51-52]()

## Disclaimers and Liability

The license includes standard disclaimers:

1. **No Warranty**: The model and materials are provided "AS IS" without warranties of any kind
2. **Limitation of Liability**: Contributors are not liable for damages arising from the use of the model
3. **Your Responsibility**: You are solely responsible for determining the appropriateness of using or redistributing the model

Sources: [LICENSE:55-60]()

## Updates and Restrictions

The licensor reserves the right to:

1. Restrict usage of the model in violation of the license (remotely or otherwise)
2. Update the model through electronic means
3. Modify the output of the model based on updates

Users are expected to make reasonable efforts to use the latest version of the model.

Sources: [LICENSE:55-56]()

## Relationship to Stable Diffusion System

The license and usage restrictions apply to the entire Stable Diffusion system, particularly affecting how the model can be deployed and used in applications.

```mermaid
graph TD
    subgraph "Stable_Diffusion_System"
        A["Stable Diffusion Model"] --- B["UNet Backbone"]
        A --- C["CLIP Text Encoder"]
        A --- D["Autoencoder"]
        A --- E["Sampler"]
        A --- F["Safety Checker"]
        A --- G["Watermarker"]
    end
    
    subgraph "License_Requirements"
        H["CreativeML Open RAIL-M"]
        I["Use Restrictions"]
        J["Distribution Terms"]
        K["Update Requirements"]
    end
    
    H --- A
    I --- F
    I --- usage["User Scripts\n(txt2img.py/img2img.py)"]
    J --- deployment["Model Deployment"]
    K --- versioning["Model Versioning"]
```

Sources: [README.md:52-54](), [LICENSE:1-83]()

## Summary

The CreativeML Open RAIL-M license provides a framework for broad use of Stable Diffusion while prohibiting specific harmful applications. Key points to remember:

1. Commercial use is permitted but not recommended without additional safety measures
2. Specific use cases are prohibited (see Attachment A of the license)
3. You own the outputs but remain responsible for their compliance with the license
4. When distributing the model or derivatives, you must maintain the use restrictions
5. The license includes standard disclaimers of warranty and liability

Understanding and complying with these license terms and usage restrictions is essential for responsible use of the Stable Diffusion model.

Sources: [LICENSE:1-83](), [README.md:52-54]()