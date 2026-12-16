<!-- source: DeepWiki mcp.deepwiki.com · repo ymcui/Chinese-BERT-wwm · page 7 License and Citation · fetched 2026-11-19 -->

# License and Citation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_EN.md](README_EN.md)

</details>



This page provides comprehensive information about the licensing terms for the Chinese-BERT-wwm models and how to properly cite these resources in academic work. For details about the model architecture and technical specifications, see [Model Architecture](#2).

## License Information

All models and resources in the Chinese-BERT-wwm repository are released under the **Apache License 2.0**. This is an open-source license that permits users to freely use, modify, and distribute the models subject to certain conditions.

```mermaid
graph TD
    A["Chinese-BERT-wwm Repository"] -->|"Licensed under"| B["Apache License 2.0"]
    B --> C["Freedom to use, modify,<br>and distribute"]
    B --> D["Must include license<br>and copyright notice"]
    B --> E["No warranty or liability"]
    B --> F["Must state changes<br>if modified"]
```

Sources: [LICENSE:1-201](), [README.md:10-14]()

### Key License Provisions

The Apache License 2.0 grants you the following rights, provided you comply with all conditions:

1. **Freedom to use**: You can freely use the models for any purpose
2. **Freedom to modify**: You can adapt the models to your needs
3. **Freedom to distribute**: You can share your modified or unmodified versions

#### License Requirements

When using the Chinese-BERT-wwm models, you must:

- Include a copy of the Apache License 2.0 with any distribution
- Retain all copyright, patent, and attribution notices
- Clearly mark any modified files indicating your changes
- Include proper attribution to the original work

Sources: [LICENSE:1-201]()

### Disclaimer

The project includes important disclaimers that users should be aware of:

- This is NOT an official project by Google
- This is NOT an official product of Harbin Institute of Technology (HIT) or iFLYTEK
- Experimental results represent specific conditions and should not be considered definitive
- Results may vary due to random seeds, computing devices, and other factors
- The project contents are for technical research purposes only and do not provide conclusive recommendations
- The creators are not responsible for direct or indirect losses resulting from the use of this project

Sources: [README.md:527-532](), [README_EN.md:476-479]()

## Citation Information

If you use Chinese-BERT-wwm models in your research, the authors request that you cite their work. Two main publications document this research:

### Primary Citation (Journal Paper)

The preferred citation is the journal paper published in IEEE Transactions on Audio, Speech and Language Processing:

```
@journal{cui-etal-2021-pretrain,
  title={Pre-Training with Whole Word Masking for Chinese BERT},
  author={Cui, Yiming and Che, Wanxiang and Liu, Ting and Qin, Bing and Yang, Ziqing},
  journal={IEEE Transactions on Audio, Speech and Language Processing},
  year={2021},
  url={https://ieeexplore.ieee.org/document/9599397},
  doi={10.1109/TASLP.2021.3124365},
}
```

Sources: [README.md:490-500](), [README_EN.md:444-454]()

### Secondary Citation (Conference Paper)

Alternatively, you can cite the conference paper from the Findings of EMNLP 2020:

```
@inproceedings{cui-etal-2020-revisiting,
    title = "Revisiting Pre-Trained Models for {C}hinese Natural Language Processing",
    author = "Cui, Yiming  and
      Che, Wanxiang  and
      Liu, Ting  and
      Qin, Bing  and
      Wang, Shijin  and
      Hu, Guoping",
    booktitle = "Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing: Findings",
    month = nov,
    year = "2020",
    address = "Online",
    publisher = "Association for Computational Linguistics",
    url = "https://www.aclweb.org/anthology/2020.findings-emnlp.58",
    pages = "657--668",
}
```

Sources: [README.md:502-520](), [README_EN.md:455-473]()

## Model Integration and Citation Relationships

The following diagram illustrates how the Chinese-BERT-wwm models relate to the licensing and citation frameworks, as well as how they connect with various integration methods:

```mermaid
graph TD
    subgraph "Legal and Citation Framework"
        L["Apache License 2.0"] 
        C1["Journal Citation:<br>Pre-Training with Whole<br>Word Masking for Chinese BERT"]
        C2["Conference Citation:<br>Revisiting Pre-Trained Models<br>for Chinese NLP"]
    end

    subgraph "Chinese-BERT-wwm Models"
        BERT_WWM["BERT-wwm"]
        BERT_WWM_EXT["BERT-wwm-ext"]
        ROBERTA_WWM_EXT["RoBERTa-wwm-ext"]
        ROBERTA_WWM_EXT_LARGE["RoBERTa-wwm-ext-large"]
        RBT3["RBT3"]
        RBTL3["RBTL3"]
    end

    subgraph "Integration Methods"
        HF["Hugging Face<br>Transformers"]
        PH["PaddleHub"]
        DD["Direct Download"]
    end

    L --> BERT_WWM
    L --> BERT_WWM_EXT
    L --> ROBERTA_WWM_EXT
    L --> ROBERTA_WWM_EXT_LARGE
    L --> RBT3
    L --> RBTL3

    BERT_WWM --> HF
    BERT_WWM --> PH
    BERT_WWM --> DD
    BERT_WWM_EXT --> HF
    BERT_WWM_EXT --> PH
    BERT_WWM_EXT --> DD
    ROBERTA_WWM_EXT --> HF
    ROBERTA_WWM_EXT --> PH
    ROBERTA_WWM_EXT --> DD
    ROBERTA_WWM_EXT_LARGE --> HF
    ROBERTA_WWM_EXT_LARGE --> PH
    ROBERTA_WWM_EXT_LARGE --> DD
    RBT3 --> HF
    RBT3 --> PH
    RBT3 --> DD
    RBTL3 --> HF
    RBTL3 --> PH
    RBTL3 --> DD

    C1 --> BERT_WWM
    C1 --> BERT_WWM_EXT
    C1 --> ROBERTA_WWM_EXT
    C1 --> ROBERTA_WWM_EXT_LARGE
    C1 --> RBT3
    C1 --> RBTL3

    C2 -.-> BERT_WWM
    C2 -.-> BERT_WWM_EXT
    C2 -.-> ROBERTA_WWM_EXT
    C2 -.-> ROBERTA_WWM_EXT_LARGE
    C2 -.-> RBT3
    C2 -.-> RBTL3
```

Sources: [README.md:101-131](), [README.md:162-182](), [README_EN.md:99-111](), [README_EN.md:141-159]()

## Code Entities and License Relationships

This diagram shows the relationship between the code entities in the repository and the license/citation framework:

```mermaid
graph LR
    subgraph "Repository Structure"
        REPO["ymcui/Chinese-BERT-wwm"]
        LICENSE_FILE["LICENSE file<br>(Apache 2.0)"]
        README["README.md<br>(Citation info)"]
        MODEL_FILES["Model Files<br>(.ckpt, .bin, .json)"]
    end

    subgraph "Model Types"
        BERT_TYPES["BERT Models"]
        BERT_TYPES --> BERT_BASE["BERT-base, Chinese"]
        BERT_TYPES --> BERT_WWM["BERT-wwm"]
        BERT_TYPES --> BERT_WWM_EXT["BERT-wwm-ext"]
        
        ROBERTA_TYPES["RoBERTa Models"]
        ROBERTA_TYPES --> ROBERTA_WWM_EXT["RoBERTa-wwm-ext"]
        ROBERTA_TYPES --> ROBERTA_WWM_EXT_LARGE["RoBERTa-wwm-ext-large"]
        
        SMALL_TYPES["Small Models"]
        SMALL_TYPES --> RBT3["RBT3"]
        SMALL_TYPES --> RBTL3["RBTL3"]
    end

    REPO --> LICENSE_FILE
    REPO --> README
    REPO --> MODEL_FILES
    REPO --> BERT_TYPES
    REPO --> ROBERTA_TYPES
    REPO --> SMALL_TYPES

    LICENSE_FILE -.-> BERT_TYPES
    LICENSE_FILE -.-> ROBERTA_TYPES
    LICENSE_FILE -.-> SMALL_TYPES
    
    README -.-> BERT_TYPES
    README -.-> ROBERTA_TYPES
    README -.-> SMALL_TYPES
```

Sources: [README.md:101-131](), [README.md:487-520](), [LICENSE:1-201]()

## Integration Methods and Model Names

The following table shows the specific model names to use when integrating with different libraries:

### Hugging Face Transformers

| Original Model | MODEL_NAME for Hugging Face |
|----------------|------------------------------|
| RoBERTa-wwm-ext-large | hfl/chinese-roberta-wwm-ext-large |
| RoBERTa-wwm-ext | hfl/chinese-roberta-wwm-ext |
| BERT-wwm-ext | hfl/chinese-bert-wwm-ext |
| BERT-wwm | hfl/chinese-bert-wwm |
| RBT3 | hfl/rbt3 |
| RBTL3 | hfl/rbtl3 |

Sources: [README.md:173-181](), [README_EN.md:152-159]()

### PaddleHub

| Original Model | MODULE_NAME for PaddleHub |
|----------------|---------------------------|
| RoBERTa-wwm-ext-large | chinese-roberta-wwm-ext-large |
| RoBERTa-wwm-ext | chinese-roberta-wwm-ext |
| BERT-wwm-ext | chinese-bert-wwm-ext |
| BERT-wwm | chinese-bert-wwm |
| RBT3 | rbt3 |
| RBTL3 | rbtl3 |

Sources: [README.md:194-201](), [README_EN.md:172-179]()

## Acknowledgments

The first author of the Chinese-BERT-wwm project was partially supported by the Google TensorFlow Research Cloud (TFRC) Program, which provided computing resources for training the models.

Sources: [README.md:523-524](), [README_EN.md:482-482]()

## Issues and Support

For problems or questions related to the models, users are encouraged to submit issues on the GitHub repository.

Sources: [README.md:540-541](), [README_EN.md:485-485]()