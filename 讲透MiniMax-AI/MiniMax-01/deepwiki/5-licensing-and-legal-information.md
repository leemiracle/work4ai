<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-01 · page 5 Licensing and Legal Information · fetched 2026-12-14 -->

# Licensing and Legal Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-MODEL](LICENSE-MODEL)
- [README.md](README.md)

</details>



This page provides a comprehensive overview of the licensing terms, permitted uses, and restrictions that apply to the MiniMax-01 models (MiniMax-Text-01 and MiniMax-VL-01). For information about the models' technical capabilities and architecture, see [Models](#2). For deployment information, see [Deployment](#3).

## License Structure Overview

The MiniMax-01 repository employs a dual licensing approach:

1. **MiniMax Model License** - Governs the model materials (weights, inference code, etc.)
2. **MIT License** - Applies to the repository code

```mermaid
flowchart TD
    subgraph "MiniMax-01 Repository"
        Model["Model Materials<br>(weights, inference code)"]
        Code["Repository Code"]
    end
    
    Model -->|"Licensed under"| ModelLicense["MiniMax Model License"]
    Code -->|"Licensed under"| CodeLicense["MIT License"]
    
    ModelLicense -->|"Includes"| PermittedUses["Permitted Uses"]
    ModelLicense -->|"Includes"| Prohibitions["Prohibited Uses"]
    ModelLicense -->|"Includes"| RedistributionTerms["Redistribution Terms"]
    ModelLicense -->|"Includes"| Disclaimers["Disclaimers and Limitations"]
```

Sources: [README.md:36-41](), [LICENSE-MODEL:1-10]()

## The MiniMax Model License

The MiniMax Model License was released on January 15, 2025, and grants users a non-exclusive, worldwide, and royalty-free limited license to use the model materials.

### License Scope and Definitions

The license defines and covers the "Model Materials," which include:

| Component | Description |
|-----------|-------------|
| Foundation Models | MiniMax-Text-01 and MiniMax-VL-01 |
| Model Weights | Trained parameters for both models |
| Code Components | Inference, training, and fine-tuning code |
| Documentation | Source code, scripts, specifications, manuals |

```mermaid
graph TD
    ModelMaterials["Model Materials"]
    Models["Foundation Models<br>MiniMax-Text-01<br>MiniMax-VL-01"]
    Weights["Trained Model Weights"]
    InferenceCode["Inference-enabling Code"]
    TrainingCode["Training-enabling Code"]
    FineTuningCode["Fine-tuning Code"]
    Documentation["Documentation"]
    
    ModelMaterials --> Models
    ModelMaterials --> Weights
    ModelMaterials --> InferenceCode
    ModelMaterials --> TrainingCode
    ModelMaterials --> FineTuningCode
    ModelMaterials --> Documentation
```

Sources: [LICENSE-MODEL:6-10]()

### Rights Granted

The MiniMax Model License grants users the following rights regarding the model materials:

```mermaid
graph LR
    License["MiniMax Model License"]
    
    License -->|"Grants Rights to"| Use["Use"]
    License -->|"Grants Rights to"| Reproduce["Reproduce"]
    License -->|"Grants Rights to"| Distribute["Distribute"]
    License -->|"Grants Rights to"| Copy["Copy"]
    License -->|"Grants Rights to"| Create["Create Derivative Works"]
    License -->|"Grants Rights to"| Modify["Make Modifications"]
```

Sources: [LICENSE-MODEL:14]()

### Redistribution Requirements

When redistributing the Model Materials or derivative works, users must comply with specific requirements:

1. Include a copy of the MiniMax Model License with any redistributed materials
2. Add prominent notices for any modified files stating that changes were made
3. Retain the attribution notice in a "Notice" text file:
   ```
   MiniMax AI model is licensed under the MiniMax Model License, Copyright © MiniMax. All Rights Reserved.
   ```
4. Comply with applicable laws and regulations, including trade compliance laws
5. Adhere to the Prohibited Uses Policy

Users may add their own copyright statements to modifications and provide additional license terms for their modifications, as long as the use, reproduction, and distribution otherwise complies with the MiniMax Model License.

```mermaid
flowchart TD
    Redistribution["Redistribution of<br>Model Materials"]
    
    Redistribution --> License["Include MiniMax<br>Model License"]
    Redistribution --> Notice["Include notices<br>for modified files"]
    Redistribution --> Attribution["Retain attribution<br>notice"]
    Redistribution --> Compliance["Comply with laws<br>and regulations"]
    Redistribution --> ProhibitedUses["Adhere to<br>Prohibited Uses Policy"]
    
    Modifications["User Modifications"]
    Modifications --> OwnCopyright["May add own<br>copyright statement"]
    Modifications --> AdditionalTerms["May provide additional<br>license terms"]
```

Sources: [LICENSE-MODEL:15-18]()

### Prohibited Uses

The license explicitly prohibits using the models or derivatives for the following purposes:

```mermaid
graph TD
    ProhibitedUses["Prohibited Uses"]
    
    ProhibitedUses --> IllegalActivity["Violate laws or<br>infringe third-party rights"]
    ProhibitedUses --> Military["Military purposes"]
    ProhibitedUses --> HarmToMinors["Exploit or harm minors"]
    ProhibitedUses --> Misinformation["Generate false information<br>with intent to harm"]
    ProhibitedUses --> IllegalContent["Generate illegal content"]
    ProhibitedUses --> PII["Misuse personally<br>identifiable information"]
    ProhibitedUses --> Defamation["Defame, disparage,<br>or harass"]
    ProhibitedUses --> AutomatedDecisions["Conduct harmful automated<br>decision-making"]
    ProhibitedUses --> Discrimination["Promote discrimination<br>or hate speech"]
```

Sources: [LICENSE-MODEL:33-43]()

### Disclaimers and Limitations

The license includes several important disclaimers and limitations:

1. **No Warranty**: The Model Materials are provided "as is" without warranties of any kind
2. **Limitation of Liability**: MiniMax is not liable for any lost profits or indirect, special, consequential, incidental, exemplary, or punitive damages
3. **Intellectual Property**:
   - No trademark license is granted to use MiniMax's trade names, trademarks, etc.
   - For derivative works made by users, the user owns those works (subject to MiniMax's ownership of the original materials)
   - If a user initiates litigation against MiniMax alleging infringement, all licenses granted to that user terminate
   - Users must indemnify MiniMax against third-party claims arising from their use of the Model Materials

Sources: [LICENSE-MODEL:20-27]()

### Term and Termination

The license remains in effect until terminated. MiniMax can terminate the license if the user breaches any term or condition. Upon termination, users must delete and cease use of the Model Materials.

Sections covering disclaimers of warranty, limitation of liability, and governing law/jurisdiction survive termination.

```mermaid
flowchart TD
    Term["License Term"]
    Term --> Commencement["Commences upon<br>acceptance/access"]
    Term --> Continuation["Continues until<br>terminated"]
    
    Termination["Termination"]
    Termination --> Breach["MiniMax can terminate<br>if user breaches terms"]
    Termination --> UserObligations["User must delete and<br>cease use of materials"]
    Termination --> Survival["Survival of Sections 3, 4, 7<br>(Disclaimers, Limitations, Governing Law)"]
```

Sources: [LICENSE-MODEL:29]()

### Governing Law and Jurisdiction

The license is governed by the laws of Singapore without regard to choice of law principles. Any disputes are to be resolved by arbitration administered by the Singapore International Arbitration Centre (SIAC).

Sources: [LICENSE-MODEL:31]()

## Repository Code License (MIT)

While the Model Materials are licensed under the MiniMax Model License, the code in the repository is licensed under the MIT License, which is a permissive open-source license allowing for commercial use, modification, distribution, and private use with minimal restrictions.

Sources: [README.md:39-41]()

## Legal Framework and Model Relationships

The following diagram illustrates the legal relationships between MiniMax, the models, and end users:

```mermaid
graph TD
    MiniMax["MiniMax AI"] -->|"Owns"| ModelMaterials["Model Materials"]
    ModelMaterials -->|"Licensed under"| ModelLicense["MiniMax Model License"]
    
    ModelMaterials -->|"Includes"| Text01["MiniMax-Text-01"]
    ModelMaterials -->|"Includes"| VL01["MiniMax-VL-01"]
    
    ModelLicense -->|"Grants"| Rights["Rights to Use, Reproduce,<br>Distribute, Modify"]
    ModelLicense -->|"Requires"| Compliance["Compliance with<br>Redistribution Requirements"]
    ModelLicense -->|"Prohibits"| ProhibitedUses["Prohibited Uses"]
    
    User["End Users / Licensees"] -->|"Subject to"| ModelLicense
    User -->|"May Create"| Derivatives["Derivative Works"]
    Derivatives -->|"Subject to"| ModelLicense
    Derivatives -->|"May include"| UserTerms["Additional Terms<br>from Users"]
    
    User -->|"Must not engage in"| ProhibitedUses
```

Sources: [LICENSE-MODEL:1-43]()

## License Application to Deployment Methods

The license applies regardless of how you deploy the models. This diagram illustrates the relationship between the license and different deployment methods:

```mermaid
flowchart TD
    ModelLicense["MiniMax Model License"]
    
    ModelLicense -->|"Applies to"| Models["Model Materials<br>MiniMax-Text-01<br>MiniMax-VL-01"]
    
    Models -->|"Deployed via"| vLLM["vLLM_Deployment<br>(production deployment)"]
    Models -->|"Deployed via"| HF["HuggingFace_Integration<br>(AutoModelForCausalLM)"]
    Models -->|"Deployed via"| API["MiniMax_API<br>(online service)"]
    Models -->|"Deployed via"| MCP["MiniMax_MCP_Server<br>(multimodal capabilities)"]
    
    ModelLicense -.->|"Governs use via"| vLLM
    ModelLicense -.->|"Governs use via"| HF
    ModelLicense -.->|"Governs use via"| API
    ModelLicense -.->|"Governs use via"| MCP
```

Sources: [README.md:345-353](), [README.md:370-371]()

## Practical Implications for Users

The licensing terms have several practical implications for users of the MiniMax models:

| Activity | Permitted | Requirements/Limitations |
|----------|-----------|--------------------------|
| Using the models for research | ✅ | Must comply with Prohibited Uses Policy |
| Using the models in commercial applications | ✅ | Must comply with Prohibited Uses Policy |
| Fine-tuning the models | ✅ | Resulting model still subject to license terms |
| Distributing the models | ✅ | Must include license and attribution |
| Creating and distributing derivatives | ✅ | Must include license and attribution |
| Adding your own copyright to derivatives | ✅ | Original license still applies to base materials |
| Using models for military purposes | ❌ | Explicitly prohibited |
| Using models to generate harmful content | ❌ | Explicitly prohibited |
| Using models for discrimination | ❌ | Explicitly prohibited |
| Claiming the models as your own | ❌ | Attribution required |

Sources: [LICENSE-MODEL:14-43]()

## How to Comply with Attribution Requirements

When redistributing the Model Materials or derivative works, ensure you:

1. Include a complete copy of the MiniMax Model License
2. Include the attribution notice in a "Notice" text file:
   ```
   MiniMax AI model is licensed under the MiniMax Model License, Copyright © MiniMax. All Rights Reserved.
   ```
3. Add notices to any modified files indicating that changes were made

Sources: [LICENSE-MODEL:16-17]()

---

