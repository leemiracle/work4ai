<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM2-6B · page 8 License & Legal Information · fetched 2026-11-19 -->

# License & Legal Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MODEL_LICENSE](MODEL_LICENSE)
- [README.md](README.md)

</details>



This document details the licensing terms and legal requirements for using ChatGLM2-6B. The repository employs a dual licensing structure: the code is licensed under Apache-2.0, while the model weights are governed by a custom ChatGLM2-6B Model License with specific usage restrictions and registration requirements.

For information about model deployment and integration, see [Deployment Options](#3). For fine-tuning workflows that may produce derivative model weights, see [Fine-Tuning](#4).

---

## Dual Licensing Structure

ChatGLM2-6B uses separate licenses for different components of the repository. Understanding this distinction is critical for compliance.

```mermaid
graph TB
    Repo["ChatGLM2-6B Repository<br/>github.com/THUDM/ChatGLM2-6B"]
    
    subgraph "Code Components"
        CodeFiles["Python Source Code<br/>*.py files"]
        Scripts["Shell Scripts<br/>*.sh files"]
        Configs["Configuration Files<br/>requirements.txt, etc."]
    end
    
    subgraph "Model Components"
        Weights["Model Weights<br/>THUDM/chatglm2-6b"]
        QuantWeights["Quantized Weights<br/>chatglm2-6b-int4"]
        DerivedModels["Derived Models<br/>chatglm2-6b-32k"]
    end
    
    Repo --> CodeFiles
    Repo --> Scripts
    Repo --> Configs
    Repo --> Weights
    Repo --> QuantWeights
    Repo --> DerivedModels
    
    CodeFiles --> Apache["Apache-2.0 License"]
    Scripts --> Apache
    Configs --> Apache
    
    Weights --> ModelLic["ChatGLM2-6B Model License<br/>MODEL_LICENSE"]
    QuantWeights --> ModelLic
    DerivedModels --> ModelLic
    
    Apache --> UseCase1["Permissive Use<br/>Modification & Distribution"]
    ModelLic --> UseCase2["Restricted Use<br/>Registration Required"]
    
    style ModelLic fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources**: [README.md:350-352](), [MODEL_LICENSE:1-66]()

---

### License Application Matrix

| Component | License Type | Registration Required | Commercial Use | Key File Reference |
|-----------|-------------|----------------------|----------------|-------------------|
| **Source Code** (`*.py`, `*.sh`) | Apache-2.0 | No | Allowed | [README.md:350]() |
| **Model Weights** (base, INT4, INT8) | ChatGLM2-6B Model License | Yes (for commercial) | Allowed with registration | [MODEL_LICENSE:1-66]() |
| **Documentation** | Apache-2.0 | No | Allowed | [README.md:350]() |
| **Fine-tuned Checkpoints** | ChatGLM2-6B Model License | Yes (if commercial) | Subject to base license | [README.md:352]() |

**Sources**: [README.md:350-352](), [MODEL_LICENSE:1-66]()

---

## Model License Terms

The ChatGLM2-6B Model License governs the use of all model weights (base, quantized, and derived variants). This section details the specific terms defined in [MODEL_LICENSE]().

### License Grant

The license provides a **non-exclusive, worldwide, non-transferable, non-sublicensable, revocable, royalty-free copyright license** to use the Software (defined as ChatGLM2-6B model parameters).

**Key Characteristics**:
- **Non-exclusive**: Multiple parties can use the model simultaneously
- **Non-transferable**: Cannot transfer license rights to third parties
- **Revocable**: License can be revoked by the licensor
- **Royalty-free**: No payment required (after registration for commercial use)

```mermaid
graph LR
    Licensor["Licensor<br/>ChatGLM2-6B Model Team"]
    
    subgraph "License Grant Properties"
        NonExclusive["Non-Exclusive<br/>Multi-party usage allowed"]
        Global["Worldwide<br/>No geographic restrictions"]
        NonTransfer["Non-Transferable<br/>Cannot sublicense"]
        Revocable["Revocable<br/>Can be terminated"]
        RoyaltyFree["Royalty-Free<br/>No ongoing fees"]
    end
    
    Licensor --> NonExclusive
    Licensor --> Global
    Licensor --> NonTransfer
    Licensor --> Revocable
    Licensor --> RoyaltyFree
    
    NonExclusive --> Usage["Permitted Usage"]
    Global --> Usage
    NonTransfer --> Usage
    Revocable --> Usage
    RoyaltyFree --> Usage
    
    Usage --> Academic["Academic Research"]
    Usage --> Commercial["Commercial Use<br/>with registration"]
```

**Sources**: [MODEL_LICENSE:41-45]()

---

### Usage Restrictions

The license explicitly prohibits specific use cases. Violation of these restrictions constitutes breach of license and may result in revocation.

#### Prohibited Use Categories

```mermaid
graph TB
    ModelUse["ChatGLM2-6B Model Usage"]
    
    subgraph "Prohibited Uses"
        Military["Military Purposes<br/>Section 3, Line 49"]
        Illegal["Illegal Purposes<br/>Section 3, Line 49"]
        NatSec["Undermining National Security<br/>Section 3, Line 51"]
        PublicInt["Harming Public Interest<br/>Section 3, Line 51"]
        HumanRights["Infringing Human Rights<br/>Section 3, Line 51"]
    end
    
    ModelUse -.->|Prohibited| Military
    ModelUse -.->|Prohibited| Illegal
    ModelUse -.->|Prohibited| NatSec
    ModelUse -.->|Prohibited| PublicInt
    ModelUse -.->|Prohibited| HumanRights
    
    Military --> Revocation["License Revocation"]
    Illegal --> Revocation
    NatSec --> Revocation
    PublicInt --> Revocation
    HumanRights --> Revocation
    
    style Revocation fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Specific Restrictions** ([MODEL_LICENSE:47-51]()):

1. **Military or Illegal Purposes**: Cannot use, copy, modify, merge, publish, distribute, reproduce, or create derivative works for any military or illegal purposes
2. **National Security**: Cannot undermine China's national security and national unity
3. **Public Interest**: Cannot harm the public interest of society
4. **Human Rights**: Cannot infringe upon the rights and interests of human beings

**Sources**: [MODEL_LICENSE:47-51](), [README.md:45-47]()

---

### Disclaimer and Liability

The license includes standard "AS IS" disclaimers and liability limitations.

#### Warranty Disclaimer

The software is provided **"AS IS"** without any warranties ([MODEL_LICENSE:54-55]()):

| Warranty Type | Status | Reference |
|--------------|--------|-----------|
| **Merchantability** | Not warranted | [MODEL_LICENSE:55]() |
| **Fitness for particular purpose** | Not warranted | [MODEL_LICENSE:55]() |
| **Non-infringement** | Not warranted | [MODEL_LICENSE:55]() |
| **Accuracy of outputs** | Not guaranteed | [README.md:47]() |

**Important Note**: The README explicitly states that due to the model's small size (6B parameters) and probabilistic nature, output accuracy cannot be guaranteed, and the model is susceptible to being misled ([README.md:47]()).

#### Liability Limitations

The licensor is **not liable** for ([MODEL_LICENSE:57-59]()):
- Direct or indirect damages
- Special, incidental, or exemplary damages
- Consequential damages
- Commercial losses
- Any damages, even if advised of possibility

**Sources**: [MODEL_LICENSE:54-59](), [README.md:47]()

---

### Dispute Resolution

```mermaid
graph LR
    Dispute["License Dispute"]
    
    Dispute --> Jurisdiction["Jurisdiction:<br/>People's Republic of China"]
    Jurisdiction --> Court["Haidian District<br/>People's Court, Beijing"]
    
    Court --> Resolution["Dispute Resolution"]
    
    style Court fill:#f9f9f9,stroke:#333,stroke-width:2px
```

All disputes arising from or relating to the license are subject to:
- **Governing Law**: Laws of the People's Republic of China ([MODEL_LICENSE:63]())
- **Jurisdiction**: Haidian District People's Court in Beijing ([MODEL_LICENSE:63]())

**Sources**: [MODEL_LICENSE:61-63]()

---

## Academic & Commercial Use

ChatGLM2-6B distinguishes between academic research and commercial use, with different requirements for each.

### Academic Use

Academic research use is **completely open** without registration requirements.

**Permitted Activities**:
- Research experiments and evaluation
- Academic publications citing the model
- Educational demonstrations
- Benchmark comparisons
- Non-commercial prototyping

**No Registration Required** for purely academic purposes ([README.md:41]()).

**Sources**: [README.md:41](), [README.md:352]()

---

### Commercial Use

Commercial use is **allowed** but requires completing a registration questionnaire.

#### Registration Process

```mermaid
graph TB
    Commercial["Commercial Use Intent"]
    
    Commercial --> Questionnaire["Complete Registration Form<br/>open.bigmodel.cn/mla/form"]
    Questionnaire --> Approval["License Granted"]
    Approval --> Deploy["Deploy in Production"]
    
    subgraph "Commercial Use Cases"
        SaaS["SaaS Applications"]
        Enterprise["Enterprise Integration"]
        CustomerFacing["Customer-Facing Products"]
        InternalTools["Internal Business Tools"]
    end
    
    Deploy --> SaaS
    Deploy --> Enterprise
    Deploy --> CustomerFacing
    Deploy --> InternalTools
    
    SaaS --> Compliance["Compliance Requirements"]
    Enterprise --> Compliance
    CustomerFacing --> Compliance
    InternalTools --> Compliance
    
    Compliance --> Notice["Include Copyright Notice"]
    Compliance --> Restrictions["Adhere to Usage Restrictions"]
    Compliance --> Updates["Monitor License Updates"]
    
    style Questionnaire fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Registration URL**: [https://open.bigmodel.cn/mla/form](https://open.bigmodel.cn/mla/form) ([README.md:41](), [README.md:352]())

**Sources**: [README.md:41](), [README.md:352]()

---

### Compliance Requirements

All users (academic and commercial) must adhere to the following requirements:

#### Copyright Notice Inclusion

The copyright notice and permission notice **must be included** in all copies or substantial portions of the Software ([MODEL_LICENSE:45]()):

```
The ChatGLM2-6B License

Copyright (c) ChatGLM2-6B Model Team

[Full license text from MODEL_LICENSE]
```

When distributing applications using ChatGLM2-6B:
- Include [MODEL_LICENSE]() file in distribution
- Clearly indicate use of ChatGLM2-6B in documentation
- Maintain attribution to the ChatGLM2-6B Model Team

#### Derivatives and Fine-Tuned Models

Models produced through fine-tuning (see [Fine-Tuning](#4)) are considered derivative works:

| Fine-Tuning Method | Checkpoint Type | License Application |
|-------------------|-----------------|---------------------|
| **P-Tuning v2** | PrefixEncoder only (`pytorch_model.bin` in `ptuning/output/`) | Subject to Model License | 
| **Full Fine-Tuning** | Complete model checkpoint | Subject to Model License |
| **Custom Variants** | Modified architecture | Subject to Model License |

All fine-tuned checkpoints inherit the ChatGLM2-6B Model License restrictions and registration requirements for commercial use.

**Sources**: [README.md:352](), [ptuning/README.md:1-43]()

---

### Prohibited Applications

The repository explicitly disclaims any official applications beyond the provided demo code:

**No Official Apps**: The project team has **not** developed any applications based on ChatGLM2-6B, including ([README.md:45]()):
- Web applications
- Android apps
- iOS apps
- Windows applications

Any such applications claiming official status are unauthorized.

**Safety Requirements**: The model cannot be used for ([README.md:45]()):
- Services without security assessment and filing
- Activities that may harm national or social interests
- Applications that could pose data security or public opinion risks

**Sources**: [README.md:45-47]()

---

### License Updates and Contact

The license is **subject to updates** to more comprehensive versions ([MODEL_LICENSE:65]()).

#### Contact Information

For licensing questions, copyright inquiries, or registration issues:

**Email**: license@zhipuai.cn ([MODEL_LICENSE:65]())

**Support Channels**:
- Discord: [https://discord.gg/fK2dz4bg](https://discord.gg/fK2dz4bg) ([README.md:7]())
- WeChat: See [resources/WECHAT.md]() ([README.md:7]())

#### License Version Tracking

When loading models from HuggingFace, you can specify a revision to lock to a specific model version ([README.md:231]()):

```python
from transformers import AutoModel, AutoTokenizer

# Lock to specific version for compatibility
model = AutoModel.from_pretrained(
    "THUDM/chatglm2-6b",
    trust_remote_code=True,
    revision="v1.0"  # Specify version
)
```

Check the [Change Log](https://huggingface.co/THUDM/chatglm2-6b#change-log) for version history.

**Sources**: [MODEL_LICENSE:65](), [README.md:7](), [README.md:231]()

---

## Summary Checklist

Before deploying ChatGLM2-6B in any context, verify compliance:

- [ ] **Determine Use Case**: Academic (no registration) vs Commercial (registration required)
- [ ] **Complete Registration**: If commercial, submit questionnaire at [open.bigmodel.cn/mla/form](https://open.bigmodel.cn/mla/form)
- [ ] **Include Copyright Notice**: Add [MODEL_LICENSE]() to distributions
- [ ] **Verify Restrictions**: Ensure use case does not fall under prohibited categories
- [ ] **Monitor Updates**: Check [MODEL_LICENSE]() for updates periodically
- [ ] **Contact if Uncertain**: Email license@zhipuai.cn with questions

**Sources**: [README.md:350-352](), [MODEL_LICENSE:1-66]()

---

