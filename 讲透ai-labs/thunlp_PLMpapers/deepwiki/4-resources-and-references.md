<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/PLMpapers · page 4 Resources and References · fetched 2026-11-19 -->

# Resources and References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides additional materials and references for researchers working with Pre-trained Language Models (PLMs). For specific details about PLM model architectures, see [Pre-trained Language Models](#2). For information about research techniques like model compression or analysis, see [PLM Research Areas](#3).

## Survey Papers

The repository highlights key survey papers that provide comprehensive overviews of the PLM landscape:

### Comprehensive Overviews
* **Pre-Trained Models: Past, Present and Future** (Han et al., 2021)
  * Authors: Xu Han, Zhengyan Zhang, Ning Ding, Yuxian Gu, Xiao Liu, et al.
  * Publication: arXiv:2106.07139
  * Coverage: Historical development, architectural innovations, training objectives, adaptation approaches, and future directions

Sources: [README.md:21-23]()

## Tools and Libraries

### Hugging Face Transformers
The most widely referenced library for working with PLMs:

* **Transformers: State-of-the-art Natural Language Processing** (Wolf et al., 2020)
  * Published at EMNLP 2020
  * Features:
    * Implementation of popular PLMs (BERT, GPT, T5, etc.)
    * Support for PyTorch and TensorFlow
    * Utilities for tokenization, fine-tuning, and inference
  * GitHub: huggingface/transformers

### PLM Ecosystem Diagram

```mermaid
graph TD
    Resources["PLM Resources"] --> Models["Pre-trained Models"]
    Resources --> Implementations["Model Implementations"]
    Resources --> Tools["Software Tools"]
    Resources --> Tutorials["Tutorials & Resources"]
    
    Models --> OpenPLMs["THUNLP Open PLMs"]
    OpenPLMs --> CPM2["CPM-2 Repository"]
    OpenPLMs --> CPM1["CPM-1 Repository"]
    OpenPLMs --> OpenCLaP["OpenCLaP Repository"]
    
    CPM2 --> CPM2Code["github.com/TsinghuaAI/CPM-2"]
    CPM1 --> CPM1Code["github.com/TsinghuaAI/CPM-Generate"]
    OpenCLaP --> OpenCLaPCode["github.com/thunlp/OpenCLaP"]
    
    Tools --> HuggingFace["Hugging Face Transformers"]
    HuggingFace --> HFCode["github.com/huggingface/transformers"]
    
    Tutorials --> TransferLearning["Transfer Learning in NLP Tutorial"]
    Tutorials --> FamilyDiagram["PLM Family Diagram"]
```

Sources: [README.md:7-9](), [README.md:15-19](), [README.md:166-167]()

## Open PLM Implementations

The repository maintainers (THUNLP) have released several pre-trained language models:

1. **CPM-2** (Cost-Effective Pre-trained Language Models, 2021)
   * Focus: Efficient pre-training approach for Chinese language
   * Repository: github.com/TsinghuaAI/CPM-2

2. **CPM-1** (Chinese Pre-trained Language Model, 2020)
   * Paper: arXiv:2012.00413
   * Repository: github.com/TsinghuaAI/CPM-Generate

3. **OpenCLaP** (Open-source Chinese Language Pre-Trained Model Zoo, 2019)
   * Collection of Chinese language pre-trained models
   * Repository: github.com/thunlp/OpenCLaP

Sources: [README.md:15-19]()

## Tutorial Resources

Key tutorials referenced in the repository:

1. **Transfer Learning in Natural Language Processing**
   * Presented at NAACL 2019
   * Authors: Sebastian Ruder, Matthew E. Peters, Swabha Swayamdipta, Thomas Wolf
   * Content: Techniques for transfer learning in NLP using pre-trained models

2. **PLM Family Diagram**
   * Visual overview of PLM relationships
   * Available as PPT file for presentation use

Sources: [README.md:7-9](), [README.md:165-167]()

## PLM Research Workflow

```mermaid
flowchart LR
    subgraph ResearchProcess["PLM Research Process"]
        direction LR
        Start["Research Question"] --> Understand["Understand PLM Types"]
        Understand --> Select["Select Appropriate Model"]
        Select --> Implement["Implement Solution"]
        Implement --> Evaluate["Evaluate Results"]
    end
    
    subgraph ResourceUsage["Supporting Resources"]
        SurveyPapers["Survey Papers"]
        ModelPapers["Model Documentation"]
        OpenModels["Pre-trained Models"]
        TransformersLib["Transformers Library"]
        TutorialMaterials["Tutorial Materials"]
    end
    
    SurveyPapers --> Understand
    ModelPapers --> Select
    OpenModels --> Implement
    TransformersLib --> Implement
    TutorialMaterials --> Understand
    TutorialMaterials --> Implement
```

Sources: [README.md:7-9](), [README.md:15-19](), [README.md:21-23](), [README.md:165-167]()

## License and Usage Information

The PLMpapers repository serves as a curated collection of research papers and resources. As stated in the README: "Feel free to distribute or use it!" 

The repository includes:
1. Paper references organized by research category
2. The PLM family diagram available for use in presentations
3. Links to open-source implementations

When using specific models or implementations referenced in this repository, researchers should refer to the original sources for their specific license terms and usage conditions.

Sources: [README.md:7-11]()

## Paper Organization Table

The repository organizes papers into the following categories:

| Category | Description | Location in README |
|----------|-------------|-------------------|
| PLM Models | Foundational papers on model architectures | Lines 25-78 |
| Model Compression | Techniques for making PLMs smaller and faster | Lines 79-102 |
| Model Analysis | Methods and findings from analyzing PLMs | Lines 104-148 |
| Finetuning & Adaptation | Approaches for adapting PLMs to tasks | Lines 150-158 |
| Prompt-based Tuning | Techniques using prompts with PLMs | Lines 160-162 |
| Tutorials & Resources | Learning materials and tools | Lines 164-167 |

Sources: [README.md:25-167]()

---

