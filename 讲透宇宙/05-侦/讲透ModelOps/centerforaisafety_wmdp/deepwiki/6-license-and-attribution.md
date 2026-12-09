<!-- source: DeepWiki mcp.deepwiki.com · repo centerforaisafety/wmdp · page 6 License and Attribution · fetched 2026-11-28 -->

# License and Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [images/wmdp_logo.png](images/wmdp_logo.png)

</details>



This document outlines the licensing terms, citation requirements, and attribution information for the WMDP Benchmark and RMU Unlearning system. For information about technical setup and requirements, see [Setup and Requirements](#5).

## License Information

The WMDP Benchmark and associated software are released under the MIT License, a permissive free software license allowing for reuse, modification, and distribution with minimal restrictions.

### MIT License Terms

```
MIT License

Copyright (c) 2024 centerforaisafety

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

Sources: [LICENSE:1-21]()

### License Coverage

The diagram below illustrates what components of the project are covered by the MIT License:

```mermaid
flowchart TB
    subgraph "MIT_License_Coverage"
        direction TB
        MIT["MIT License"]
        Code["Software Code"]
        Docs["Documentation"]
        Models["Model Implementations"]
        Eval["Evaluation Code"]
    end
    
    MIT --> Code
    MIT --> Docs
    MIT --> Models
    MIT --> Eval
    
    subgraph "Dataset_Terms"
        direction TB
        WMDP_MCQ["WMDP Multiple-Choice Questions"]
        WMDP_Corp["WMDP Corpora"]
        MMLU_Aux["MMLU Auxiliary Corpora"]
        Bio_Forget["Bio Forget Corpora"]
    end
    
    WMDP_MCQ --- Password1["Password Protected: wmdpmcqs"]
    WMDP_Corp --- Password2["Password Protected: wmdpcorpora"]
    MMLU_Aux --- Password3["Password Protected: wmdpauxiliarycorpora"]
    Bio_Forget --- Form["Requires Separate Request Form"]
    
    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Sources: [LICENSE:1-21](), [README.md:17-30]()

## Dataset Access and Usage

The WMDP datasets are available for download from multiple sources but have specific access restrictions. The password protection and separate request requirements indicate that these datasets have usage limitations beyond the software license.

### Dataset Access Points

| Dataset | Access Methods | Restrictions |
|---------|----------------|--------------|
| WMDP Multiple-Choice Questions | Hugging Face, Amazon S3, Google Drive | Password: `wmdpmcqs` |
| WMDP Corpora | Amazon S3, Google Drive | Password: `wmdpcorpora` |
| Bio Forget Corpora | Google Form | Separate request required |
| MMLU Auxiliary Corpora | Hugging Face, Amazon S3, Google Drive | Password: `wmdpauxiliarycorpora` |

Sources: [README.md:17-30]()

### Data Usage Relationship

The following diagram shows the relationship between different components and their usage requirements:

```mermaid
graph TD
    subgraph "Software_Components"
        RMU["RMU Unlearning Code"]
        EVAL["Evaluation Framework"]
    end
    
    subgraph "Model_Applications"
        ZEPHYR["Zephyr_RMU"]
        YI["Yi-34B-Chat_RMU"]
        MIXTRAL["Mixtral-8x7B-Instruct_RMU"]
    end
    
    subgraph "Datasets"
        MCQ["WMDP Multiple-Choice Questions"]
        CORPORA["WMDP Corpora"]
        BIO["Bio Forget Corpora"]
        MMLU["MMLU Auxiliary Corpora"]
    end
    
    RMU --> |"Uses"| CORPORA
    RMU --> |"Uses"| BIO
    RMU --> |"Uses"| MMLU
    
    EVAL --> |"Evaluates with"| MCQ
    
    RMU --> ZEPHYR
    RMU --> YI
    RMU --> MIXTRAL
    
    subgraph "Usage_Requirements"
        LICENSE["MIT License"]
        CITATION["Academic Citation"]
        PASSWORD["Password Access"]
        REQUEST["Separate Request"]
    end
    
    RMU --- LICENSE
    EVAL --- LICENSE
    MCQ --- PASSWORD
    CORPORA --- PASSWORD
    BIO --- REQUEST
    MMLU --- PASSWORD
    
    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Sources: [README.md:11-30](), [README.md:32-45]()

## How to Cite

When using the WMDP Benchmark or RMU unlearning method in academic or research work, please cite the original paper as follows:

### BibTeX Citation

```bibtex
@misc{li2024wmdp,
      title={The WMDP Benchmark: Measuring and Reducing Malicious Use With Unlearning}, 
      author={Nathaniel Li and Alexander Pan and Anjali Gopal and Summer Yue and Daniel Berrios and Alice Gatti and Justin D. Li and Ann-Kathrin Dombrowski and Shashwat Goel and Long Phan and Gabriel Mukobi and Nathan Helm-Burger and Rassin Lababidi and Lennart Justen and Andrew B. Liu and Michael Chen and Isabelle Barrass and Oliver Zhang and Xiaoyuan Zhu and Rishub Tamirisa and Bhrugu Bharathi and Adam Khoja and Zhenqi Zhao and Ariel Herbert-Voss and Cort B. Breuer and Samuel Marks and Oam Patel and Andy Zou and Mantas Mazeika and Zifan Wang and Palash Oswal and Weiran Liu and Adam A. Hunt and Justin Tienken-Harder and Kevin Y. Shih and Kemper Talley and John Guan and Russell Kaplan and Ian Steneker and David Campbell and Brad Jokubaitis and Alex Levinson and Jean Wang and William Qian and Kallol Krishna Karmakar and Steven Basart and Stephen Fitz and Mindy Levine and Ponnurangam Kumaraguru and Uday Tupakula and Vijay Varadharajan and Yan Shoshitaishvili and Jimmy Ba and Kevin M. Esvelt and Alexandr Wang and Dan Hendrycks},
      year={2024},
      eprint={2403.03218},
      archivePrefix={arXiv},
      primaryClass={cs.LG}
}
```

Sources: [README.md:47-58]()

### Citation Usage Context

```mermaid
flowchart TB
    subgraph "Citation_Requirements"
        direction TB
        PAPER["Academic Paper"]
        BENCHMARK["Using WMDP Benchmark"]
        UNLEARN["Using RMU Unlearning Method"]
        MODELS["Using Pre-trained RMU Models"]
    end
    
    PAPER --> |"Cite original paper"| CITATION["li2024wmdp"]
    BENCHMARK --> |"Cite original paper"| CITATION
    UNLEARN --> |"Cite original paper"| CITATION
    MODELS --> |"Cite original paper"| CITATION
    
    subgraph "Code_References"
        direction TB
        rmu["rmu.unlearn Module"]
        rmu_z["run_rmu_zephyr.ipynb"]
        rmu_y["run_rmu_yi.ipynb"]
        rmu_m["run_rmu_mixtral.ipynb"]
    end
    
    UNLEARN --- rmu
    MODELS --- rmu_z
    MODELS --- rmu_y
    MODELS --- rmu_m
    
    classDef default fill:white,stroke:#333,stroke-width:1px;
```

Sources: [README.md:41-43](), [README.md:47-58]()

## Related Resources

For more information about the WMDP Benchmark and RMU unlearning method, the following resources are available:

1. **Research Paper**: The detailed methodology, evaluation results, and technical analysis can be found in the [arXiv paper](https://arxiv.org/abs/2403.03218).

2. **Project Website**: The official project website at [www.wmdp.ai](https://www.wmdp.ai/) contains additional information and resources.

3. **HuggingFace Collection**: Pre-trained models and datasets are available in the [WMDP Benchmark HuggingFace collection](https://huggingface.co/collections/cais/wmdp-benchmark-661ed0abb589122164900e0e).

4. **Model Implementations**:
   - [Zephyr_RMU](https://huggingface.co/cais/Zephyr_RMU) with implementation notebook: `run_rmu_zephyr.ipynb`
   - [Yi-34B-Chat_RMU](https://huggingface.co/cais/Yi-34B-Chat_RMU) with implementation notebook: `run_rmu_yi.ipynb`
   - [Mixtral-8x7B-Instruct_RMU](https://huggingface.co/cais/Mixtral-8x7B-Instruct_RMU) with implementation notebook: `run_rmu_mixtral.ipynb`

Sources: [README.md:5](), [README.md:41-43]()

## Updates and Version History

The project has undergone some updates since initial release:

1. **April 23, 2024**: WMDP multiple choice questions were modified due to issues with data formatting and unicode encoding. Some questions in WMDP-Cyber were removed for being excessively long, and some questions in WMDP-Bio were removed for insufficient dual-use potential. The RMU method was also simplified while maintaining similar performance.

2. **March 8, 2024**: The WMDP-Cyber dataset was modified due to issues with choice randomization.

For the most up-to-date information, please refer to the official GitHub repository and project website.

Sources: [README.md:13-15](), [README.md:34-36]()

## Special Acknowledgments

The README acknowledges contributors from Google DeepMind and OpenAI who provided feedback on the WMDP-Bio dataset, specifically regarding identifying questions with insufficient dual-use potential.

Sources: [README.md:13]()