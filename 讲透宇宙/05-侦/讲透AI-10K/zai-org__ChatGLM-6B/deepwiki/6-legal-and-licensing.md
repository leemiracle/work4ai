<!-- source: DeepWiki mcp.deepwiki.com · repo zai-org/ChatGLM-6B · page 6 Legal and Licensing · fetched 2026-11-19 -->

# Legal and Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [MODEL_LICENSE](MODEL_LICENSE)

</details>



This document provides comprehensive information about the licensing terms and legal considerations for using ChatGLM-6B. The project uses a dual licensing structure that separates the codebase licensing from the model licensing, each with distinct terms and restrictions.

For information about community contributions and development guidelines, see [Development and Contributing](#7). For third-party integrations and their respective licenses, see [Third-party Integrations](#5.1).

## Dual Licensing Structure

The ChatGLM-6B project employs a dual licensing approach that distinguishes between the source code and the model parameters. This separation is crucial for understanding your rights and obligations when using different components of the project.

```mermaid
graph TB
    subgraph "ChatGLM-6B Project"
        CODEBASE["Source Code Repository<br/>Python files, scripts, demos"]
        MODEL["ChatGLM-6B Model Parameters<br/>pytorch_model.bin, config.json"]
    end
    
    subgraph "Licensing Framework"
        APACHE["Apache License 2.0<br/>LICENSE"]
        CUSTOM["ChatGLM-6B License<br/>MODEL_LICENSE"]
    end
    
    subgraph "Licensed Components"
        CODE_FILES["Code Files<br/>*.py, *.sh, *.json configs"]
        MODEL_FILES["Model Weights<br/>THUDM/chatglm-6b"]
        DOCS["Documentation<br/>README, examples"]
    end
    
    CODEBASE --> APACHE
    MODEL --> CUSTOM
    
    APACHE --> CODE_FILES
    APACHE --> DOCS
    CUSTOM --> MODEL_FILES
    
    CODE_FILES --> |"Permissive licensing"| USAGE1["Commercial use allowed<br/>Modification allowed<br/>Distribution allowed"]
    MODEL_FILES --> |"Restricted licensing"| USAGE2["No military use<br/>No illegal purposes<br/>China jurisdiction"]
```

**Licensing Structure Overview**

| Component | License Type | File Reference | Coverage |
|-----------|--------------|----------------|----------|
| Source Code | Apache License 2.0 | [LICENSE:1-200]() | Python files, configuration scripts, documentation |
| Model Parameters | ChatGLM-6B License | [MODEL_LICENSE:1-66]() | Model weights, tokenizer configurations |
| Third-party Dependencies | Various | Requirements files | External libraries and frameworks |

Sources: [LICENSE:1-200](), [MODEL_LICENSE:1-66]()

## Code Licensing - Apache License 2.0

The source code, including all Python files, shell scripts, configuration files, and documentation, is licensed under the Apache License 2.0. This is a permissive open-source license that allows significant freedom in usage, modification, and distribution.

### Key Permissions

The Apache License 2.0 grants the following permissions for the codebase:

- **Commercial Use**: The code can be used for commercial purposes without restriction
- **Modification**: You can modify the source code to suit your needs
- **Distribution**: You can distribute the original or modified code
- **Patent Grant**: Patent rights are granted for contributions
- **Private Use**: The code can be used privately without disclosure

### Requirements

When using or distributing the code, you must:

- Include the original license text ([LICENSE:1-176]())
- Include copyright notices ([LICENSE:189]())
- State changes made to the original code ([LICENSE:97-98]())
- Include attribution notices if present ([LICENSE:106-121]())

### Copyright Information

The codebase is copyrighted by Zhengxiao Du, as stated in [LICENSE:189](). The license contact for code-related questions can be inferred from the license structure, though model-specific licensing questions should be directed to the model license contact.

Sources: [LICENSE:1-200]()

## Model Licensing - ChatGLM-6B License

The ChatGLM-6B model parameters are governed by a custom license that imposes specific restrictions and requirements. This license applies exclusively to the ChatGLM-6B model and explicitly excludes second-generation models like ChatGLM2-6B.

### License Scope

```mermaid
graph LR
    subgraph "Covered Models"
        CHATGLM6B["ChatGLM-6B<br/>THUDM/chatglm-6b"]
    end
    
    subgraph "Excluded Models"
        CHATGLM2["ChatGLM2-6B<br/>Future models"]
        OTHER["Subsequent models<br/>Different licenses"]
    end
    
    subgraph "License Terms"
        GRANT["License Grant<br/>Non-exclusive, worldwide"]
        RESTRICT["Usage Restrictions<br/>Military, illegal purposes"]
        DISCLAIM["Disclaimers<br/>AS IS basis"]
    end
    
    CHATGLM6B --> GRANT
    CHATGLM6B --> RESTRICT
    CHATGLM6B --> DISCLAIM
    
    CHATGLM2 -.-> |"Not covered"| OTHER
```

As defined in [MODEL_LICENSE:37-39](), the license covers "the ChatGLM-6B model parameters made available under this license (does not include the second-generation model ChatGLM2-6B and subsequent models)."

### Grant of Rights

The license provides a **non-exclusive, worldwide, non-transferable, non-sublicensable, revocable, royalty-free copyright license** ([MODEL_LICENSE:43]()) to use the ChatGLM-6B model parameters.

**Key characteristics of the license grant:**

| Aspect | Limitation | Implication |
|--------|------------|-------------|
| Exclusivity | Non-exclusive | Others can also receive the same license |
| Geography | Worldwide | Can be used globally |
| Transfer | Non-transferable | Cannot transfer license to others |
| Sublicensing | Non-sublicensable | Cannot grant sublicenses |
| Revocation | Revocable | License can be terminated |
| Cost | Royalty-free | No payment required |

Sources: [MODEL_LICENSE:35-46]()

## Usage Restrictions

The ChatGLM-6B License imposes significant restrictions that users must carefully observe. These restrictions are legally binding and violation may result in license termination.

### Prohibited Uses

The license explicitly prohibits several categories of usage as outlined in [MODEL_LICENSE:47-52]():

```mermaid
graph TB
    subgraph "Prohibited Activities"
        MILITARY["Military Purposes<br/>Any military application"]
        ILLEGAL["Illegal Purposes<br/>Any unlawful activity"]
        SECURITY["National Security Threats<br/>Undermining China's security"]
        UNITY["National Unity Threats<br/>Harming national unity"]
        PUBLIC["Public Interest Harm<br/>Damaging social interests"]
        RIGHTS["Human Rights Violations<br/>Infringing personal rights"]
    end
    
    subgraph "Enforcement Mechanism"
        DETECT["Violation Detection"]
        REVOKE["License Revocation"]
        LEGAL["Legal Action"]
    end
    
    MILITARY --> DETECT
    ILLEGAL --> DETECT
    SECURITY --> DETECT
    UNITY --> DETECT
    PUBLIC --> DETECT
    RIGHTS --> DETECT
    
    DETECT --> REVOKE
    REVOKE --> LEGAL
```

**Specific Prohibition Categories:**

1. **Military Applications** ([MODEL_LICENSE:49]()): Any use for military purposes is strictly forbidden
2. **Illegal Purposes** ([MODEL_LICENSE:49]()): Usage for any illegal activities is prohibited
3. **National Security** ([MODEL_LICENSE:51]()): Activities that may undermine China's national security
4. **Social Harm** ([MODEL_LICENSE:51]()): Actions that harm public interest or infringe human rights

### Compliance Requirements

Users must ensure their applications and use cases do not fall into any prohibited categories. This includes:

- Reviewing application purposes before deployment
- Monitoring usage to prevent misuse
- Implementing appropriate safeguards in production systems
- Regular compliance audits for commercial deployments

Sources: [MODEL_LICENSE:47-52]()

## Legal Framework and Disclaimers

### Warranty Disclaimers

Both licenses include comprehensive warranty disclaimers that limit the liability of the licensors.

**Apache License Disclaimers** ([LICENSE:143-151]()):
- Software provided "AS IS"
- No warranties of merchantability or fitness for purpose
- No guarantee of non-infringement
- Users assume all risks

**Model License Disclaimers** ([MODEL_LICENSE:53-55]()):
- Model provided "AS IS" without any warranties
- No liability for claims, damages, or other issues
- Users responsible for determining appropriateness of use

### Limitation of Liability

Both licenses include strong liability limitations:

```mermaid
graph LR
    subgraph "Liability Exclusions"
        DIRECT["Direct Damages<br/>Immediate losses"]
        INDIRECT["Indirect Damages<br/>Consequential losses"]
        SPECIAL["Special Damages<br/>Specific circumstances"]
        COMMERCIAL["Commercial Losses<br/>Business damages"]
    end
    
    subgraph "Protection Scope"
        AUTHORS["Authors/Copyright Holders"]
        LICENSORS["Licensors"]
        CONTRIBUTORS["Contributors"]
    end
    
    AUTHORS --> DIRECT
    AUTHORS --> INDIRECT
    LICENSORS --> SPECIAL
    LICENSORS --> COMMERCIAL
    CONTRIBUTORS --> DIRECT
    CONTRIBUTORS --> INDIRECT
```

**Liability Limitations:**

- **Apache License** ([LICENSE:153-163]()): No liability for direct, indirect, special, or consequential damages
- **Model License** ([MODEL_LICENSE:57-59]()): Similar comprehensive liability exclusions
- **Exception**: Only where prohibited by applicable law

### Jurisdictional Considerations

The licensing framework involves different jurisdictional considerations:

**Apache License**: Generally governed by the jurisdiction where the license is enforced, with standard international copyright principles.

**Model License Jurisdiction** ([MODEL_LICENSE:61-63]()):
- Governed by **People's Republic of China law**
- Disputes resolved in **Haidian District People's Court in Beijing**
- This applies specifically to model parameter usage

Sources: [LICENSE:143-163](), [MODEL_LICENSE:53-65]()

## License Updates and Contact Information

### Version Management

Both licenses include provisions for updates:

**Model License Updates** ([MODEL_LICENSE:65]()): "Note that the license is subject to update to a more comprehensive version."

This means users should:
- Monitor for license updates
- Review new versions when available
- Ensure compliance with current license terms
- Update internal policies accordingly

### Contact Information

For licensing questions and clarifications:

**Model License Contact** ([MODEL_LICENSE:65]()): 
- Email: `license@zhipuai.cn`
- Purpose: Questions related to license and copyright for model parameters

**General Inquiries**:
- The Apache License for code follows standard Apache Foundation guidelines
- For code-specific licensing questions, standard Apache License resources apply

### Third-party Dependencies

The project includes various third-party dependencies with their own licenses:

```mermaid
graph TB
    subgraph "Dependency Categories"
        ML["ML Frameworks<br/>torch, transformers"]
        WEB["Web Frameworks<br/>gradio, streamlit, fastapi"]
        UTILS["Utilities<br/>numpy, sentencepiece"]
        DEV["Development<br/>deepspeed, accelerate"]
    end
    
    subgraph "License Compliance"
        CHECK["License Compatibility Check"]
        ATTRIBUTION["Attribution Requirements"]
        DISTRIBUTION["Distribution Terms"]
    end
    
    ML --> CHECK
    WEB --> CHECK
    UTILS --> CHECK
    DEV --> CHECK
    
    CHECK --> ATTRIBUTION
    CHECK --> DISTRIBUTION
```

Users must ensure compliance with all dependency licenses when distributing or modifying the codebase.

Sources: [MODEL_LICENSE:65]()

---

