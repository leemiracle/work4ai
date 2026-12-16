<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/KnowLM · page 7 Datasets · fetched 2026-11-19 -->

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_ZH.md](README_ZH.md)
- [pdf/Knowledge_Editing.pdf](pdf/Knowledge_Editing.pdf)

</details>



This page documents the datasets available within the KnowLM framework for training and evaluating large language models. It provides a comprehensive overview of both pretraining and instruction fine-tuning datasets that power KnowLM models, including information about data composition, sources, processing methodologies, and usage.

## Dataset Overview

KnowLM employs a diverse collection of datasets designed to enhance different aspects of language model capabilities, including general knowledge, reasoning, tool learning, and information extraction in both Chinese and English. This multi-faceted approach enables the development of knowledgeable language models with specialized capabilities.

The datasets are categorized into two main groups:
1. **Pretraining Datasets**: Large-scale text corpora used for base model training
2. **Instruction Fine-tuning Datasets**: Specialized instruction-following datasets for enhancing model capabilities

```mermaid
flowchart TD
    subgraph "KnowLM Dataset Ecosystem"
        PretrainData["Pretraining Datasets"]
        InstructData["Instruction Datasets"]
        
        PretrainData --> ChineseCorp["Chinese Corpora"]
        PretrainData --> EnglishCorp["English Corpora"] 
        PretrainData --> CodeCorp["Code Corpora"]
        
        InstructData --> CoT["KnowLM-CR\n(Chain-of-Thought & Reasoning)"]
        InstructData --> Tool["KnowLM-Tool\n(Tool Learning)"]
        InstructData --> Ocean["OceanBench\n(Ocean Knowledge)"]
        InstructData --> IE["InstructIE\n(Information Extraction)"]
        InstructData --> IEP["IEPile\n(Information Extraction)"]
        
        ChineseCorp --> BaiduBaike["Baidu Baike"]
        ChineseCorp --> Wudao["Wudao Corpus"]
        ChineseCorp --> ChWiki["Chinese Wikipedia"]
        
        EnglishCorp --> LLaMA["LLaMA English Corpus"]
        EnglishCorp --> EnWiki["Extended English Wikipedia"]
        
        CodeCorp --> GitHub["GitHub Code"]
        CodeCorp --> LeetCode["LeetCode Problems"]
    end
```

Sources: [README.md:662-673]()

## Pretraining Datasets

The pretraining phase of KnowLM uses a combination of Chinese, English, and code corpora to build a foundation model with strong multilingual and programming capabilities while preserving the original strengths of LLaMA.

### Dataset Composition

```mermaid
flowchart LR
    subgraph "Pretraining Dataset Composition"
        direction LR
        Total["Total Pretraining\nData"]
        Chinese["Chinese Samples\n(5.5M)"]
        English["English Samples\n(1.5M)"]
        Code["Code Samples\n(0.9M)"]
        
        Total --> Chinese
        Total --> English
        Total --> Code
    end
```

Sources: [README.md:681-681]()

The pretraining dataset consists of:

| Corpus Type | Sample Count | Sources |
|-------------|--------------|---------|
| Chinese     | 5.5 million  | Baidu Baike, Wudao, Chinese Wikipedia |
| English     | 1.5 million  | LLaMA original English corpus, Extended Wikipedia |
| Code        | 0.9 million  | GitHub, LeetCode |

### Chinese Corpora

Chinese text data was collected from three primary sources:
- **Baidu Baike**: A Chinese encyclopedia similar to Wikipedia, containing articles on a wide range of topics
- **Wudao**: A large-scale Chinese text corpus developed for natural language processing tasks
- **Chinese Wikipedia**: Articles from the Chinese version of Wikipedia

### English Corpora

The English data consists of:
- **LLaMA English Corpus**: Samples from the original English corpus used to train LLaMA
- **Extended English Wikipedia**: Additional Wikipedia data crawled from September 2022 to February 2023, extending beyond the August 2022 data used in the original LLaMA training

### Code Corpora

Due to quality concerns with the code in the Pile dataset (which was used in the original LLaMA), KnowLM uses:
- **GitHub**: Code repositories crawled from GitHub
- **LeetCode**: Programming problems and solutions from LeetCode

Sources: [README.md:662-673]()

### Data Processing

KnowLM implements a specialized preprocessing pipeline for the pretraining data:

```mermaid
flowchart TD
    subgraph "Pretraining Data Processing Pipeline"
        RawData["Raw Corpora Data"] --> Clean["Data Cleaning"]
        Clean --> Dedup["Deduplication"]
        Dedup --> Tokenize["Tokenization"]
        Tokenize --> Segment["Document Segmentation"]
        Segment --> GreedyAlgo["Greedy Algorithm\nfor Document Splitting"]
        GreedyAlgo --> FixedLength["Fixed Length Samples\n(1024 tokens)"]
        FixedLength --> IndexCreation["Index Creation"]
        IndexCreation --> Storage["Disk Storage with\nMemory-Mapped Access"]
    end
```

The preprocessing involves:

1. **Data Cleaning**: Heuristic methods to filter out harmful content
2. **Deduplication**: Removal of duplicate data
3. **Tokenization**: Converting text to tokens using the LLaMA tokenizer
4. **Document Segmentation**: A greedy algorithm that splits documents while:
   - Preserving complete sentences
   - Minimizing the number of segments
   - Maximizing the length of each sample (up to 1024 tokens)
5. **Memory-Mapped Access**: Using `mmap` to efficiently load large datasets by storing indices in memory and accessing corresponding data on disk when needed

Sources: [README.md:679-681]()

## Instruction Fine-tuning Datasets

KnowLM provides five specialized instruction datasets for fine-tuning models to follow human instructions and develop specific capabilities:

```mermaid
flowchart TD
    subgraph "Instruction Dataset Statistics"
        InstructData["Instruction\nDatasets"]
        
        InstructData --> CR["KnowLM-CR\n202,333 samples\nChinese & English"]
        InstructData --> Tool["KnowLM-Tool\n38,241 samples\nEnglish"]
        InstructData --> Ocean["OceanBench\n11,000 samples\nEnglish"]
        InstructData --> InstructIE["InstructIE\n364,076 samples\nChinese & English"]
        InstructData --> IEPile["IEPile\n2,000,000+ samples\nChinese & English"]
    end
```

Sources: [README.md:41-47]()

### KnowLM-CR Dataset

**Purpose**: Chain-of-Thought (CoT) reasoning capabilities in both Chinese and English

**Size**: 202,333 samples

**Composition**: Reasoning problems that require step-by-step thinking to solve, including mathematical reasoning, logical reasoning, and commonsense reasoning tasks.

**Language**: Bilingual (Chinese and English)

**Download Links**: 
- Google Drive: [https://drive.google.com/drive/folders/1iJgksjOStk0m9GM0RP9jB6KdNWfJ62Xe?usp=sharing](https://drive.google.com/drive/folders/1iJgksjOStk0m9GM0RP9jB6KdNWfJ62Xe?usp=sharing)
- HuggingFace: [https://huggingface.co/datasets/zjunlp/KnowLM-CR](https://huggingface.co/datasets/zjunlp/KnowLM-CR)

Sources: [README.md:43-43]()

### KnowLM-Tool Dataset

**Purpose**: Tool learning capabilities in English

**Size**: 38,241 samples

**Composition**: Instruction-response pairs for teaching models to use external tools effectively

**Source**: Derived from the paper "Making Language Models Better Tool Learners with Execution Feedback" and associated GitHub repository ([https://github.com/zjunlp/trice](https://github.com/zjunlp/trice))

**Language**: English

**Download Links**:
- Google Drive: [https://drive.google.com/file/d/1PyzXXv_pr2T-FysnCumWTDzFNCvtLDv2/view?usp=sharing](https://drive.google.com/file/d/1PyzXXv_pr2T-FysnCumWTDzFNCvtLDv2/view?usp=sharing)
- HuggingFace: [https://huggingface.co/datasets/zjunlp/KnowLM-Tool](https://huggingface.co/datasets/zjunlp/KnowLM-Tool)

Sources: [README.md:44-44](), [README.md:49-49]()

### OceanBench Dataset

**Purpose**: Benchmark for ocean knowledge

**Size**: 11,000 samples

**Composition**: Evaluation questions related to ocean science and knowledge

**Language**: English

**Download Link**:
- HuggingFace: [https://huggingface.co/datasets/zjunlp/OceanBench](https://huggingface.co/datasets/zjunlp/OceanBench)

Sources: [README.md:45-45]()

### InstructIE Dataset

**Purpose**: Information extraction in both Chinese and English

**Size**: 364,076 samples

**Composition**: Instruction-tuning dataset for information extraction tasks including Named Entity Recognition (NER), Relation Extraction (RE), and Event Extraction (EE)

**Method**: Created using distant supervision on Chinese Wikipedia and Wikidata, covering a wide range of domains

**Source**: Derived from the paper "InstructIE: A Chinese Instruction-based Information Extraction Dataset" and associated GitHub repository ([https://github.com/zjunlp/DeepKE/tree/main/example/llm/InstructKGC](https://github.com/zjunlp/DeepKE/tree/main/example/llm/InstructKGC))

**Note**: Contains some noise due to distant supervision methodology

**Language**: Bilingual (Chinese and English)

**Download Links**:
- HuggingFace: [https://huggingface.co/datasets/zjunlp/InstructIE](https://huggingface.co/datasets/zjunlp/InstructIE)
- WiseModel: [https://www.wisemodel.cn/datasets/zjunlp/InstructIE](https://www.wisemodel.cn/datasets/zjunlp/InstructIE)
- ModelScope: [https://www.modelscope.cn/datasets/ZJUNLP/InstructIE](https://www.modelscope.cn/datasets/ZJUNLP/InstructIE)

Sources: [README.md:46-46](), [README.md:49-49]()

### IEPile Dataset

**Purpose**: Large-scale information extraction in both Chinese and English

**Size**: 2,000,000+ samples

**Composition**: Constructed based on 33 existing information extraction datasets

**Language**: Bilingual (Chinese and English)

**Download Links**:
- HuggingFace: [https://huggingface.co/datasets/zjunlp/iepile](https://huggingface.co/datasets/zjunlp/iepile)
- WiseModel: [https://www.wisemodel.cn/datasets/zjunlp/IEPile](https://www.wisemodel.cn/datasets/zjunlp/IEPile)
- ModelScope: [https://www.modelscope.cn/datasets/ZJUNLP/IEPile](https://www.modelscope.cn/datasets/ZJUNLP/IEPile)

Sources: [README.md:47-47]()

## Dataset Creation for Instruction Fine-tuning

The instruction datasets were created through several methodologies:

```mermaid
flowchart TD
    subgraph "Instruction Dataset Creation Process"
        English["English Datasets\n(Alpaca, CoT, Code)"] --> Translation["GPT-4 Translation"]
        Translation --> Method1["Direct Translation\n(Questions & Answers)"]
        Translation --> Method2["Generate Chinese Responses\nfrom English Questions"]
        
        Method1 --> CoT["CoT Dataset\nCode Dataset"]
        Method2 --> General["General Dataset"]
        
        IESource["Information Extraction\nSources"] --> EnglishIE["English IE\n(CoNLL, ACE, CASIS)"]
        IESource --> ChineseIE["Chinese IE\n(DuEE, PEOPLE DAILY, DuIE)"]
        
        ChineseIE --> KG2I["KG2Instruction\n(InstructIE)"]
        
        KG2I --> DistantSup["Distant Supervision on\nChinese Wikipedia & Wikidata"]
        
        Manual["Manual Construction"] --> GeneralChinese["General Chinese Dataset"]
        GeneralChinese --> TransToEng["Translation to English"]
    end
```

Sources: [README.md:692-699]()

### Translation Methods

To create bilingual instruction datasets, KnowLM employed two GPT-4-based translation approaches:

1. **Direct Translation**: 
   - Source: English instruction-response pairs
   - Process: Translate both questions and answers directly into Chinese
   - Used for: CoT dataset and code dataset

2. **Response Generation**:
   - Source: English questions
   - Process: Input English questions to GPT-4 to generate Chinese responses
   - Used for: General datasets

### Information Extraction Dataset Creation

The information extraction datasets were constructed from:

1. **English IE Datasets**:
   - Sources: CoNLL, ACE, CASIS, etc.
   - Process: Converted to instruction format for information extraction tasks

2. **Chinese IE Datasets**:
   - Sources: DuEE, PEOPLE DAILY, DuIE, etc.
   - Process: Converted to instruction format
   - Additional source: KG2Instruction (InstructIE) - created through distant supervision on Chinese Wikipedia and Wikidata

3. **IEPile**:
   - Methodology: Constructed based on 33 existing information extraction datasets
   - Coverage: Both Chinese and English

Sources: [README.md:692-699]()

## Dataset Distribution for Training

The instruction fine-tuning datasets were distributed as follows:

| Dataset Type | Sample Count |
|--------------|--------------|
| COT Datasets (Chinese, English) | 202,333 |
| General Datasets (Chinese, English) | 105,216 |
| Code Datasets (Chinese, English) | 44,688 |
| Information Extraction Datasets (English) | 537,429 |
| Information Extraction Datasets (Chinese) | 486,768 |

Sources: [README.md:702-709]()

## Dataset-Model Alignment

The following diagram illustrates how specific datasets were used to train different models in the KnowLM ecosystem:

```mermaid
flowchart TD
    subgraph "Dataset-Model Alignment"
        Datasets["KnowLM Datasets"] --> Pretrain["Pretraining\nDatasets"]
        Datasets --> Instruct["Instruction\nDatasets"]
        
        Pretrain --> Base["KnowLM-13B-Base"]
        
        Instruct --> General["General Instruction\nCapabilities"]
        Instruct --> IE["Information Extraction\nCapabilities"]
        Instruct --> Ocean["Ocean Knowledge"]
        Instruct --> KE["Knowledge Extraction"]
        
        Base --> ZhiXi["KnowLM-13B-ZhiXi"]
        Base --> KnowLMIE["KnowLM-13B-IE"]
        Base --> OceanGPT["OceanGPT-7b"]
        Base --> OneKE["OneKE"]
        
        General --> ZhiXi
        IE --> KnowLMIE
        Ocean --> OceanGPT
        KE --> OneKE
        
        CR["KnowLM-CR"] --> General
        Tool["KnowLM-Tool"] --> General
        InstructIE["InstructIE"] --> IE
        IEPile["IEPile"] --> IE
        OceanBench["OceanBench"] --> Ocean
    end
```

Sources: [README.md:33-39](), [README.md:41-47]()

## Using the Datasets

### Accessing the Datasets

All datasets mentioned above are available for download from:
- HuggingFace 🤗
- Google Drive (for some datasets)
- WiseModel (for some datasets)
- ModelScope (for some datasets)

Specific download links are provided in the individual dataset sections.

### Data Format Examples

These datasets follow standard instruction-tuning formats with variations for specific tasks:

**General Instruction Format**:
```
{
  "instruction": "Translate the following sentence into English",
  "input": "我们今天准备去西安看兵马俑。",
  "output": "We are going to see the Terracotta Warriors in Xi'an today."
}
```

**Information Extraction Format**:
```
{
  "instruction": "Extract all entity mentions from the following text and classify them by their types.",
  "input": "Apple Inc. is planning to open a new store in Shanghai, China next month.",
  "output": "Organization: Apple Inc.\nLocation: Shanghai, China"
}
```

## Integration with KnowLM Training Pipeline

The datasets integrate with the training pipeline as illustrated below:

```mermaid
flowchart LR
    subgraph "KnowLM Training Pipeline"
        RawData["Raw Datasets"] --> Preprocess["Data Processing"]
        Preprocess --> Training["Model Training"]
        
        subgraph "Data Processing"
            Cleaning["Cleaning"]
            Filtering["Filtering"]
            Format["Formatting"]
            Tokenization["Tokenization"]
        end
        
        subgraph "Model Training"
            Pretraining["Pretraining with\nChinese/English/Code Corpus"]
            LoRAFT["LoRA Instruction\nFine-tuning"]
        end
        
        Pretraining --> Base["KnowLM-13B-Base"]
        Base --> LoRAFT
        LoRAFT --> Models["Specialized Models:\nZhiXi, IE, OceanGPT, OneKE"]
    end
```

Sources: [README.md:659-681](), [README.md:713-718]()

## Future Dataset Improvements

The KnowLM team continues to develop new datasets to enhance model capabilities:

- Larger-scale pretraining data
- Expanded instruction datasets, including for specialized domains like biomolecules (Mol-Instructions)
- More comprehensive and high-quality information extraction datasets

Sources: [README.md:735-740]()

## Conclusion

The KnowLM framework employs a diverse set of datasets for both pretraining and instruction fine-tuning, with special emphasis on information extraction capabilities in both Chinese and English. These datasets, ranging from general knowledge to specialized domains like information extraction and tool learning, enable the development of knowledgeable language models with diverse capabilities. For detailed usage examples of these datasets for training, see the [Training Pipeline](#4) page.

---

