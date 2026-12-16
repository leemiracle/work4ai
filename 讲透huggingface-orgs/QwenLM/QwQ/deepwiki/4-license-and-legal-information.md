<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/QwQ · page 4 License and Legal Information · fetched 2026-11-18 -->

# License and Legal Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This page provides comprehensive information about the licensing terms under which the QwQ repository is distributed and important legal considerations for users. It outlines your rights, obligations, and limitations when using, modifying, or redistributing QwQ and its components.

## License Overview

The QwQ repository is licensed under the Apache License, Version 2.0 (the "License"), one of the most widely used open-source licenses.

```mermaid
flowchart TB
    subgraph "QwQ Repository License Structure"
        root["QwQ Repository"] --> license["Apache License 2.0"]
        
        license --> rights["User Rights"]
        license --> obligations["User Obligations"]
        license --> limitations["Limitations"]
        
        rights --> r1["Use"]
        rights --> r2["Modify"]
        rights --> r3["Distribute"]
        rights --> r4["Patent Grant"]
        
        obligations --> o1["License Notice"]
        obligations --> o2["Modification Notices"]
        obligations --> o3["Attribution Preservation"]
        
        limitations --> l1["Trademark Limitations"]
        limitations --> l2["Warranty Disclaimer"]
        limitations --> l3["Liability Limitations"]
    end
```

Sources: [LICENSE:1-201]()

## Key Terms and Definitions

The Apache License 2.0 provides clear definitions of important terms that apply to QwQ:

| Term | Definition | Relevance to QwQ |
|------|------------|------------------|
| **Work** | The QwQ repository and all its components | Includes QwQ-32B model code, evaluation systems, and documentation |
| **Derivative Works** | Modified versions of QwQ | Custom implementations, fine-tuned models, or modified evaluations based on QwQ |
| **Contribution** | Any modifications submitted to QwQ | Community contributions to improve or extend QwQ |
| **Contributor** | Anyone who submits contributions | QwenLM team members and external contributors |

Sources: [LICENSE:7-64]()

## User Rights

The Apache License 2.0 grants you the following rights for QwQ:

```mermaid
graph LR
    subgraph "License Grants for QwQ Users"
        User["User"] --> Rights["Rights Granted"]
        Rights --> Copyright["Copyright License"]
        Rights --> Patent["Patent License"]
        
        Copyright --> C1["Reproduce QwQ"]
        Copyright --> C2["Prepare Derivative Works"]
        Copyright --> C3["Publicly Display/Perform"]
        Copyright --> C4["Distribute QwQ"]
        
        Patent --> P1["Make, Use, Sell, Import"]
        Patent --> P2["Transfer the Work"]
    end
```

Sources: [LICENSE:66-87]()

### Copyright License

You have a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license to:
- Use the QwQ model
- Create derivative works (e.g., fine-tuned versions of QwQ-32B)
- Distribute original or derivative versions
- Publicly display or perform the work

Sources: [LICENSE:66-71]()

### Patent License

The license also grants you patent rights for any patent claims licensable by contributors that would be infringed by their contributions to QwQ.

**Important**: This patent license terminates if you initiate patent litigation against any entity alleging that QwQ or a contribution to it constitutes patent infringement.

Sources: [LICENSE:73-87]()

## User Obligations

When using, modifying, or distributing QwQ, you must comply with these requirements:

```mermaid
flowchart TD
    subgraph "QwQ User Obligations"
        Start["Using QwQ"] --> Using["Using As-Is"]
        Start --> Modifying["Modifying QwQ"]
        Start --> Redistributing["Redistributing QwQ"]
        
        Using --> UseCompliance["No Special Requirements"]
        
        Modifying --> ModRequirements["When Modifying QwQ"]
        ModRequirements --> M1["Include License Notice"]
        ModRequirements --> M2["Mark Modified Files"]
        
        Redistributing --> RedistRequirements["When Redistributing"]
        RedistRequirements --> R1["Include License Copy"]
        RedistRequirements --> R2["Retain All Notices"]
        RedistRequirements --> R3["Include NOTICE File Content"]
    end
```

Sources: [LICENSE:89-129]()

### Redistribution Requirements

If you redistribute QwQ or derivative works:

1. You must give recipients a copy of the Apache License 2.0
2. You must mark any modified files with prominent notices of your changes
3. You must retain all copyright, patent, trademark, and attribution notices
4. If a NOTICE file exists, you must include its content in any derivative works

You may add your own copyright statements and provide additional or different license terms for your modifications, as long as your distribution of the work otherwise complies with the license.

Sources: [LICENSE:89-128]()

## Limitations and Disclaimers

### Trademark Limitations

The Apache License 2.0 does not grant permission to use the trade names, trademarks, service marks, or product names of the licensor (QwenLM), except for reasonable and customary use in describing the origin of QwQ and reproducing the content of any NOTICE file.

Sources: [LICENSE:138-141]()

### Warranty Disclaimer

```mermaid
graph TD
    subgraph "QwQ Legal Limitations"
        Disclaimer["Disclaimer of Warranty"] --> NoWarranty["QwQ Provided 'AS IS'"]
        NoWarranty --> NoW1["No Title Warranty"]
        NoWarranty --> NoW2["No Non-infringement Warranty"]
        NoWarranty --> NoW3["No Merchantability Warranty"]
        NoWarranty --> NoW4["No Fitness Warranty"]
        
        Liability["Limitation of Liability"] --> NoLiability["Contributors Not Liable For:"]
        NoLiability --> NoL1["Direct Damages"]
        NoLiability --> NoL2["Indirect Damages"]
        NoLiability --> NoL3["Special Damages"]
        NoLiability --> NoL4["Incidental Damages"]
        NoLiability --> NoL5["Consequential Damages"]
    end
```

Sources: [LICENSE:143-163]()

QwQ is provided "AS IS" without warranties or conditions of any kind, either express or implied. This includes warranties of:
- Title
- Non-infringement
- Merchantability
- Fitness for a particular purpose

You are solely responsible for determining the appropriateness of using or redistributing QwQ and assume all associated risks.

Sources: [LICENSE:143-151]()

### Limitation of Liability

Contributors to QwQ will not be liable to you for damages arising from the use of QwQ, including:
- Direct damages
- Indirect damages
- Special damages
- Incidental damages
- Consequential damages

This includes damages for loss of goodwill, work stoppage, computer failure or malfunction, or any other commercial damages or losses.

Sources: [LICENSE:153-163]()

## License Application to QwQ Components

The Apache License 2.0 applies to all components of the QwQ repository, including:

```mermaid
graph TD
    subgraph "License Coverage of QwQ Components"
        License["Apache License 2.0"] --> Components["QwQ Components"]
        
        Components --> Model["QwQ-32B Model"]
        Components --> Evaluation["Evaluation System"]
        Components --> Documentation["Documentation"]
        
        Model --> Interfaces["User Interfaces"]
        Model --> Deployment["Deployment Options"]
        
        Interfaces --> I1["HuggingFace Transformers"]
        Interfaces --> I2["Ollama"]
        Interfaces --> I3["Llama.cpp"]
        Interfaces --> I4["Alibaba Cloud API"]
        
        Deployment --> D1["Local Deployment"]
        Deployment --> D2["Cloud Deployment"]
        
        Evaluation --> E1["Evaluation Pipeline"]
        Evaluation --> E2["Benchmark Datasets"]
        Evaluation --> E3["Evaluation Metrics"]
    end
```

Sources: [LICENSE:1-201]()

### Specific Components and Deployments

When using specific deployment methods:

1. **Local Deployment**: The Apache License 2.0 permits local deployment through any of the supported interfaces (HuggingFace, Ollama, Llama.cpp), subject to the terms and conditions of the license.

2. **Cloud Deployment**: You may deploy QwQ through cloud services, including Alibaba Cloud API, while still adhering to the license terms.

3. **Quantized Models**: Quantized versions of QwQ (e.g., GGUF format with various quantization levels) are considered Derivative Works under the license definition and are subject to the same terms.

## Special Considerations for Commercial Use

The Apache License 2.0 allows commercial use of QwQ, with the following considerations:

1. **Commercial Services**: You may offer commercial services built on top of QwQ, including:
   - Hosting QwQ for customers
   - Building applications that use QwQ
   - Providing consulting services for QwQ implementations

2. **Additional Liability**: When offering services that incorporate QwQ, you may accept additional liability obligations, but you must act only on your own behalf and not on behalf of other contributors.

3. **Patent Litigation**: Commercial users should be aware that engaging in patent litigation against contributors may terminate their patent rights under the license.

Sources: [LICENSE:165-174]()

## Contribution License Agreement

Any contributions intentionally submitted for inclusion in QwQ are subject to the same Apache License 2.0 without additional terms, unless explicitly stated otherwise.

Sources: [LICENSE:130-137]()

---

For questions regarding model capabilities and usage, please refer to the [QwQ-32B Model](#2) page.

Sources: [LICENSE:1-201]()