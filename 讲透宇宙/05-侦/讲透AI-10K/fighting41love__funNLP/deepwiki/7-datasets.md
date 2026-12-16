<!-- source: DeepWiki mcp.deepwiki.com · repo fighting41love/funNLP · page 7 Datasets · fetched 2026-11-19 -->

# Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/paper/LLM_Survey_Chinese_0418.pdf](data/paper/LLM_Survey_Chinese_0418.pdf)

</details>



## Introduction

This page provides an overview of the datasets available in the funNLP repository, which serves as a comprehensive collection of Natural Language Processing (NLP) resources. The datasets are categorized into LLM-specific datasets and traditional NLP datasets, covering various domains and applications. For information about pre-trained models that use these datasets, see [Pre-trained Language Models](#3).

Sources: [README.md:22-40]()

## Dataset Categories and Organization

The datasets in the funNLP repository are organized into different categories based on their purpose and application areas. The main categories include LLM datasets, traditional NLP corpus collections, and domain-specific datasets.

### Dataset Categorization

```mermaid
graph TD
    Datasets["Datasets in funNLP"]
    Datasets --> LLMDatasets["LLM Datasets"]
    Datasets --> TraditionalNLPDatasets["Traditional NLP Datasets"]
    Datasets --> DomainSpecificDatasets["Domain-Specific Datasets"]
    
    LLMDatasets --> InstructionData["Instruction Tuning Data"]
    LLMDatasets --> MultimodalData["Multimodal Data"]
    LLMDatasets --> DialogueData["Dialogue Data"]
    LLMDatasets --> CodeData["Code Data"]

    TraditionalNLPDatasets --> CorpusData["Text Corpus"]
    TraditionalNLPDatasets --> NamedEntityData["Named Entity Data"]
    TraditionalNLPDatasets --> QAData["Question-Answering Data"]
    TraditionalNLPDatasets --> SentimentData["Sentiment Analysis Data"]
    TraditionalNLPDatasets --> ParallelData["Parallel Text Data"]
    
    DomainSpecificDatasets --> MedicalData["Medical Data"]
    DomainSpecificDatasets --> LegalData["Legal Data"]
    DomainSpecificDatasets --> FinancialData["Financial Data"]
    DomainSpecificDatasets --> EducationData["Education Data"]
```

Sources: [README.md:326-337](), [README.md:342-395]()

## LLM Datasets

Large Language Models (LLMs) require extensive and diverse datasets for training, fine-tuning, and evaluation. The funNLP repository includes various datasets specifically designed for LLM development and research.

### Key LLM Datasets

| Dataset Name | Description | Size | Purpose |
|--------------|-------------|------|---------|
| UltraChat | Large-scale, informative, and diverse multi-round dialogue data | 150+ million entries | Instruction tuning |
| MMC4 | Multi-modal dataset with images, documents, and tokens | 5.8B images, 10M documents, 40B tokens | Multimodal training |
| EleutherAI Data | Text corpus for training LLMs | 800GB | Pre-training |
| Alpaca Chinese Dataset | Manually fine-tuned Chinese dialogue dataset | - | Instruction tuning |
| CodeGPT-data | Code dialogue dataset in Chinese | 32K entries | Programming ability improvement |
| The Botbots Dataset | Dialogue content from ChatGPT instances | - | Dialogue model training |
| Ambiguity Dataset | Dataset for evaluating ambiguity resolution in LLMs | 1,645 entries | Model evaluation |
| ConvFinQA | Financial data question-answering dataset | - | Domain-specific fine-tuning |

Sources: [README.md:327-336]()

### LLM Dataset Processing Flow

The following diagram illustrates how raw data is processed into datasets suitable for different stages of LLM development:

```mermaid
graph TD
    RawData["Raw Text Sources"] --> Collection["Data Collection"]
    Collection --> Cleaning["Data Cleaning"]
    Cleaning --> Processing["Data Processing"]
    Processing --> Formatting["Dataset Formatting"]
    Formatting --> FinalDataset["Final Dataset"]
    
    FinalDataset --> Pretraining["Pre-training"]
    FinalDataset --> InstructionTuning["Instruction Tuning"]
    FinalDataset --> RLHF["Reinforcement Learning from Human Feedback"]
    
    Pretraining --> BaseModel["Base LLM Model"]
    InstructionTuning --> InstructModel["Instruction-following Model"]
    RLHF --> AlignedModel["Aligned Model"]
```

Sources: [README.md:202-236]()

## Traditional NLP Datasets

The repository contains a rich collection of traditional NLP datasets that support various NLP tasks such as text classification, named entity recognition, sentiment analysis, and more.

### Corpus Collections

| Corpus Name | Description | Size/Features |
|-------------|-------------|---------------|
| Chinese Names Corpus | Collection of Chinese person names | - |
| Chinese-Word-Vectors | Various Chinese word vectors | - |
| Chinese Chat Corpus | Chat data from Douban, PTT, TV show dialogues, forums, Weibo, etc. | - |
| Chinese Rumor Dataset | JSON-formatted rumor data | - |
| WeChat Public Account Corpus | Articles from WeChat public accounts | 3GB, JSON format |
| Classical-Modern Chinese Parallel Corpus | Parallel corpus of classical Chinese and modern Chinese | Includes Analects, Mencius, Zuo Zhuan, etc. |
| Ancient Poetry Library | Collection of Chinese ancient poetry | 700,000+ poems |
| Couplet Dataset | Chinese couplets data | 700,000 pairs |

Sources: [README.md:343-366](), [README.md:390-391]()

### Specialized Datasets

| Dataset Name | Description | Purpose |
|--------------|-------------|---------|
| GAOKAO-bench | Based on Chinese college entrance examination questions | Evaluating language understanding and logical reasoning |
| COLDDataset | Chinese offensive language detection dataset | Detecting offensive content |
| Dependency Syntax Analysis Corpus | High-quality labeled syntax data | Dependency parsing |
| Multi-document Summarization Dataset | Data for summarizing multiple documents | Text summarization |
| Chinese Reading Comprehension Datasets | DRCD and CMRC 2018 datasets | Reading comprehension tasks |
| Chinese Question Answering Dataset | Q&A pairs | Question answering systems |

Sources: [README.md:371-394]()

## Domain-Specific Datasets

The repository includes datasets tailored for specific domains, enabling the development of specialized NLP applications.

### Medical Datasets

| Dataset Name | Description | Size/Features |
|--------------|-------------|---------------|
| Chinese Medical Dialogue Data | Doctor-patient dialogue data | - |
| Medical Dialogue System Dataset | Medical consultations and doctor-patient dialogues | 1.1M consultations, 4M dialogues |
| COVID-19 Related Data | COVID and other pneumonia Chinese medical dialogue datasets | - |
| Medical NER Dataset | Data for medical entity recognition | Includes dictionaries and annotated corpus |

Sources: [README.md:989-996]()

### Legal Datasets

| Dataset Name | Description | Purpose |
|--------------|-------------|---------|
| Legal Papers List | Legal intelligence literature resources | Research reference |
| Crime Knowledge Graph Assistant | 856 crime knowledge graph items, 2.8M crime training corpus | Crime prediction, legal Q&A |
| Legal NLP Resource List | Comprehensive collection of legal NLP resources | Research and development |

Sources: [README.md:1000-1006]()

### Financial Datasets

| Dataset Name | Description | Purpose |
|--------------|-------------|---------|
| BDCI2019 Negative Finance Info Judge | Financial negative information judgment dataset | Sentiment analysis |
| Financial Investment Data Extraction Tool | Tool for extracting financial investment data | Data collection |
| Financial Knowledge Graph | Small-scale securities knowledge graph | Knowledge representation |

Sources: [README.md:976-983]()

## Dataset Role in NLP Pipeline

Datasets play a crucial role throughout the NLP development pipeline, from training to evaluation and application. The following diagram illustrates how datasets fit into the broader NLP ecosystem:

```mermaid
graph LR
    RawData["Raw Text Data"] --> DataProcessing["Data Processing"]
    DataProcessing --> NLPDatasets["NLP Datasets"]
    NLPDatasets --> Training["Model Training"]
    NLPDatasets --> Evaluation["Model Evaluation"]
    NLPDatasets --> FineTuning["Fine-tuning"]
    
    Training --> PretrainedModels["Pre-trained Models"]
    Evaluation --> Benchmarks["Benchmarks & Leaderboards"]
    FineTuning --> TaskSpecificModels["Task-Specific Models"]
    
    PretrainedModels --> Applications["NLP Applications"]
    TaskSpecificModels --> Applications
    Benchmarks --> ModelImprovement["Model Improvement"]
    ModelImprovement --> PretrainedModels
```

Sources: [README.md:31-39](), [README.md:128-233]()

## Benchmark and Evaluation Datasets

Several datasets in the repository are specifically designed for benchmarking and evaluating NLP models:

| Benchmark Name | Description | Tasks |
|----------------|-------------|-------|
| C-Eval | Comprehensive Chinese evaluation suite | 13,948 multiple-choice questions, 52 subjects, 4 difficulty levels |
| OpenCompass | Open evaluation platform | Supports LLM and multimodal model evaluation |
| CLUE | Chinese Language Understanding Evaluation | Representative datasets, baselines, corpus, leaderboard |
| Chinese NLP Open Tasks | Tasks with datasets and current SOTA results | Various NLP tasks |

Sources: [README.md:138-139](), [README.md:372-387]()

## Accessing and Using Datasets

Most datasets in the funNLP repository are available through links to their respective GitHub repositories or other hosting platforms. Users can access these datasets by following the provided links and adhering to the specific licensing requirements of each dataset.

### Common Dataset Formats

- Text files (.txt)
- JSON/JSONL files
- CSV/TSV files
- Specialized formats (e.g., CONLL for sequence labeling)
- Hugging Face datasets

### Dataset Processing Tools

Several tools are available for processing and preparing datasets:

| Tool Name | Description | Purpose |
|-----------|-------------|---------|
| CLUEDatasetSearch | Search tool for Chinese and English NLP datasets | Dataset discovery |
| Speech Recognition Corpus Generation Tool | Creates ASR corpus from online videos with audio/subtitles | Speech dataset creation |
| TextCluster | Short text clustering preprocessing module | Data preparation |
| OpenData | Financial investment data extraction tool | Domain-specific data collection |
| JD-NLPPDF | PDF information extraction for NLP datasets | Document processing |

Sources: [README.md:374](), [README.md:352](), [README.md:829](), [README.md:980]()

## Conclusion

The datasets available in the funNLP repository provide a comprehensive foundation for various NLP tasks, especially for Chinese language processing and large language model development. By leveraging these diverse datasets, researchers and practitioners can train, fine-tune, and evaluate models for a wide range of applications across different domains.

For working with these datasets in practical applications, refer to the [Document Q&A Systems](#3) and [Traditional NLP Resources](#8) sections.

---

