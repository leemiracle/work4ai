<!-- source: DeepWiki mcp.deepwiki.com · repo Open-Reasoner-Zero/Open-Reasoner-Zero · page 7 License & Legal · fetched 2026-11-13 -->

# License & Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page outlines the licensing and legal considerations relevant to the Open-Reasoner-Zero repository. It covers copyright information, license terms, attribution requirements, and guidelines for proper citation when using the codebase, models, or datasets.

## License Overview

Open-Reasoner-Zero is released under the MIT License, a permissive open-source license that allows for extensive freedom in both academic and commercial use of the software.

```mermaid
flowchart TD
    A["Open-Reasoner-Zero Repository"] --> B["MIT License"]
    B --> C["Use Rights"]
    B --> D["Distribution Rights"]
    B --> E["Modification Rights"]
    B --> F["Commercial Rights"]
    B --> G["Liability Limitations"]
    
    C --> H["Free to use without<br>royalty payments"]
    D --> I["Can be shared and<br>distributed freely"]
    E --> J["Can be modified and<br>extended"]
    F --> K["Can be used in<br>commercial products"]
    G --> L["No warranty<br>provided"]
```

Sources: [LICENSE:1-21]()

## MIT License Terms

The Open-Reasoner-Zero project is licensed under the MIT License with the following key provisions:

- **Permission Grant**: Users are free to use, copy, modify, publish, distribute, sublicense, and/or sell copies of the software without restriction.
- **Attribution Requirement**: The copyright notice and permission notice must be included in all copies or substantial portions of the software.
- **Disclaimer of Warranty**: The software is provided "as is" without warranty of any kind.
- **Limitation of Liability**: The authors or copyright holders are not liable for any claims, damages, or liabilities arising from the use of the software.

Sources: [LICENSE:1-21]()

## Copyright Information

```
Copyright (c) 2025 Open-Reasoner-Zero
```

The copyright for the Open-Reasoner-Zero codebase is held by the Open-Reasoner-Zero project. This copyright applies to the code implementation, documentation, and other materials created specifically for this project.

Sources: [LICENSE:3]()

## Dependencies and Third-Party Components

Open-Reasoner-Zero builds upon various third-party components, each with its own licensing terms. Users must comply with all relevant licenses when using the system.

```mermaid
graph TD
    subgraph "Open-Reasoner-Zero System"
        A["Open-Reasoner-Zero<br>MIT License"]
    end
    
    subgraph "Base Models"
        B["Qwen2.5-0.5B"]
        C["Qwen2.5-1.5B"]
        D["Qwen2.5-7B"]
        E["Qwen2.5-32B"]
    end
    
    subgraph "Framework Dependencies"
        F["OpenRLHF"]
        G["vLLM"]
        H["DeepSpeed"]
        I["Ray"]
    end
    
    subgraph "Training Data Sources"
        J["Project Numina"]
        K["Tulu3"]
        L["OpenR1-Math-220k"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    A -.-> F
    A -.-> G
    A -.-> H
    A -.-> I
    
    A -.-> J
    A -.-> K
    A -.-> L
```

Sources: [README.md:197-200]()

### Key Dependencies

1. **Base Models**: The system is built on Qwen2.5 Series base models:
   - Qwen2.5-0.5B
   - Qwen2.5-1.5B
   - Qwen2.5-7B
   - Qwen2.5-32B

2. **Framework Components**:
   - OpenRLHF
   - vLLM
   - DeepSpeed
   - Ray

3. **Data Sources**:
   - Project Numina
   - Tulu3
   - OpenR1-Math-220k

Users should review the license terms of these individual components when deploying Open-Reasoner-Zero or derivatives.

Sources: [README.md:197-200]()

## Attribution and Acknowledgments

When using Open-Reasoner-Zero, proper attribution should be given to:

1. The Open-Reasoner-Zero project itself
2. The computing resources provided by StepFun and Tsinghua University
3. The framework components (OpenRLHF, vLLM, DeepSpeed, Ray)
4. The base models from Qwen2.5 Series
5. The data sources (Project Numina, Tulu3, OpenR1-Math-220k)

The README explicitly acknowledges these contributions, and users should maintain similar acknowledgments in derivative works.

Sources: [README.md:195-200]()

## Citation Requirements

When using Open-Reasoner-Zero in academic or research contexts, please cite the project using the following BibTeX entry:

```
@misc{hu2025openreasonerzeroopensourceapproach,
      title={Open-Reasoner-Zero: An Open Source Approach to Scaling Up Reinforcement Learning on the Base Model}, 
      author={Jingcheng Hu and Yinmin Zhang and Qi Han and Daxin Jiang and Xiangyu Zhang and Heung-Yeung Shum},
      year={2025},
      eprint={2503.24290},
      archivePrefix={arXiv},
      primaryClass={cs.LG},
      url={https://arxiv.org/abs/2503.24290}, 
}
```

Sources: [README.md:216-226]()

## Using Models and Data

### Model Usage Considerations

The Open-Reasoner-Zero releases several policy and critic models at different parameter scales (0.5B, 1.5B, 7B, 32B). These models are available on Hugging Face and can be used as specified in the documentation:

```mermaid
flowchart LR
    A["Open-Reasoner-Zero<br>Repository"] --> B["Policy Models"]
    A --> C["Critic Models"]
    
    B --> D["ORZ-0.5B-Policy"]
    B --> E["ORZ-1.5B-Policy"]
    B --> F["ORZ-7B-Policy"]
    B --> G["ORZ-32B-Policy"]
    
    C --> H["ORZ-0.5B-Critic"]
    C --> I["ORZ-1.5B-Critic"]
    C --> J["ORZ-7B-Critic"]
    C --> K["ORZ-32B-Critic"]
    
    D --> L["HuggingFace<br>Access"]
    E --> L
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    K --> L
    
    L --> M["Usage Terms<br>Governed by MIT License<br>+ HF Model Terms"]
```

Sources: [README.md:68-70](), [README.md:188-193]()

### Dataset Usage Considerations

The Open-Reasoner-Zero repository includes several datasets:
- Original 57k dataset
- Extended 72k dataset
- Hard 13k dataset

When using these datasets, proper attribution to the original sources and the Open-Reasoner-Zero project should be maintained.

Sources: [README.md:89-93]()

## Commercial Use

Under the MIT License, commercial use of Open-Reasoner-Zero is permitted. Key considerations for commercial deployment include:

1. Maintaining the MIT License copyright notice in all copies or substantial portions of the software
2. Understanding that the software is provided "as is" with no warranty
3. Complying with the license terms of all dependencies and third-party components
4. Properly acknowledging the original authors and contributors

Commercial users should conduct their own legal review to ensure compliance with all relevant terms.

Sources: [LICENSE:1-21]()

## License Compliance Checklist

When using Open-Reasoner-Zero:

| Requirement | Details |
|-------------|---------|
| Include License | Include the MIT License text in your distribution |
| Maintain Copyright | Keep the copyright notice intact |
| Proper Attribution | Acknowledge the Open-Reasoner-Zero project and contributors |
| Academic Citation | Use the provided BibTeX for academic works |
| Third-Party Compliance | Comply with licenses of all dependencies |
| No Warranty Claims | Understand the software is provided "as is" |
| No Liability Claims | Authors are not liable for damages |

Sources: [LICENSE:1-21](), [README.md:216-226]()

## Feedback and Legal Questions

For specific legal questions about using Open-Reasoner-Zero that aren't addressed here, users can reach out to the project maintainers through the community channels mentioned in the [Community Resources](#1.2) section.