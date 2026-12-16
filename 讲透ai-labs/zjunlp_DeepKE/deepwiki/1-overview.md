<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/DeepKE · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_CNSCHEMA.md](README_CNSCHEMA.md)
- [README_CNSCHEMA_CN.md](README_CNSCHEMA_CN.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/setup_docker.py](docker/setup_docker.py)
- [example/ae/standard/predict.py](example/ae/standard/predict.py)
- [example/ae/standard/run.py](example/ae/standard/run.py)
- [example/llm/InstructKGC/README.md](example/llm/InstructKGC/README.md)
- [example/llm/InstructKGC/README_CN.md](example/llm/InstructKGC/README_CN.md)
- [example/llm/InstructKGC/ft_scripts/fine_qwen2.bash](example/llm/InstructKGC/ft_scripts/fine_qwen2.bash)
- [example/llm/InstructKGC/infer_scripts/infer_qwen2.bash](example/llm/InstructKGC/infer_scripts/infer_qwen2.bash)
- [example/llm/README.md](example/llm/README.md)
- [example/llm/README_CN.md](example/llm/README_CN.md)
- [example/llm/assets/qwen_logo.png](example/llm/assets/qwen_logo.png)
- [example/ner/standard/run_bert.py](example/ner/standard/run_bert.py)
- [example/re/standard/conf/config.yaml](example/re/standard/conf/config.yaml)
- [example/re/standard/conf/train.yaml](example/re/standard/conf/train.yaml)
- [example/re/standard/predict.py](example/re/standard/predict.py)
- [example/re/standard/run.py](example/re/standard/run.py)
- [pics/architectures.png](pics/architectures.png)
- [pics/logo.png](pics/logo.png)
- [pics/logo_cnschema.png](pics/logo_cnschema.png)
- [pics/logo_zju_klab.png](pics/logo_zju_klab.png)
- [pretrained/README_CN.md](pretrained/README_CN.md)
- [pretrained/readme.md](pretrained/readme.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [src/deepke/attribution_extraction/standard/tools/dataset.py](src/deepke/attribution_extraction/standard/tools/dataset.py)
- [src/deepke/attribution_extraction/standard/utils/nnUtils.py](src/deepke/attribution_extraction/standard/utils/nnUtils.py)
- [src/deepke/relation_extraction/few_shot/lit_models/base.py](src/deepke/relation_extraction/few_shot/lit_models/base.py)
- [src/deepke/relation_extraction/few_shot/lit_models/transformer.py](src/deepke/relation_extraction/few_shot/lit_models/transformer.py)
- [src/deepke/relation_extraction/standard/tools/__init__.py](src/deepke/relation_extraction/standard/tools/__init__.py)
- [src/deepke/relation_extraction/standard/tools/dataset.py](src/deepke/relation_extraction/standard/tools/dataset.py)
- [src/deepke/relation_extraction/standard/tools/loss.py](src/deepke/relation_extraction/standard/tools/loss.py)
- [src/deepke/relation_extraction/standard/utils/nnUtils.py](src/deepke/relation_extraction/standard/utils/nnUtils.py)

</details>



DeepKE (Deep Knowledge Extraction) is a comprehensive knowledge extraction framework designed to support knowledge graph construction. It provides modular, extensible components for extracting entities, relations, and attributes from unstructured text. DeepKE supports multiple scenarios including standard (fully supervised), few-shot (low-resource), document-level, and multimodal (text and image) extraction. The framework has recently expanded to integrate Large Language Models (LLMs) through DeepKE-LLM.

This document provides an overview of DeepKE's architecture, main components, and fundamental workflows. For specific task implementations like Named Entity Recognition, Relation Extraction, or Attribute Extraction, see their respective wiki pages.

Sources: [README.md:31-34](), [README_CN.md:31-34]()

## System Architecture

DeepKE follows a modular architecture that separates tasks (what is being extracted), scenarios (how much data is available), and implementation components (data, model, and core functionality).

```mermaid
graph TB
    subgraph "DeepKE System Architecture"
        Core["DeepKE Core"]
        
        subgraph "Knowledge Extraction Tasks"
            NER["Named Entity Recognition (NER)"]
            RE["Relation Extraction (RE)"]
            AE["Attribute Extraction (AE)"]
            EE["Event Extraction (EE)"]
            Triple["Triple Extraction"]
            LLM_KE["LLM-based Extraction"]
        end
        
        subgraph "Extraction Scenarios"
            Standard["Standard (Fully Supervised)"]
            FewShot["Few-Shot (Low-Resource)"]
            Document["Document-Level"]
            Multimodal["Multimodal (Text+Image)"]
        end
        
        subgraph "Implementation Components"
            Data["Data Module
            - Tokenization
            - Preprocessing
            - Loading"]
            
            Model["Model Module
            - Encoders
            - Modules
            - Forwarders"]
            
            CoreFuncs["Core Functions
            - Training
            - Evaluation
            - Prediction"]
        end
        
        Core --> NER & RE & AE & EE & Triple & LLM_KE
        
        NER --> Standard & FewShot & Multimodal
        RE --> Standard & FewShot & Document & Multimodal
        AE --> Standard
        EE --> Standard
        Triple --> Standard
        LLM_KE --> Standard
        
        Standard & FewShot & Document & Multimodal --> Data & Model & CoreFuncs
    end
```

Sources: [README.md:123-126](), [README_CN.md:123-126](), [pics/architectures.png]()

## Data Flow and Processing Pipeline

The complete knowledge extraction workflow in DeepKE follows a typical machine learning pipeline, but with domain-specific components for knowledge extraction:

```mermaid
flowchart LR
    subgraph "Input"
        RawData["Raw Unstructured Text"]
    end
    
    subgraph "Processing Pipeline"
        Preprocess["Data Preprocessing"]
        Training["Model Training"]
        Inference["Model Inference"]
        Models["Trained Models"]
    end
    
    subgraph "Output"
        Entities["Extracted Entities"]
        Relations["Extracted Relations"]
        Attributes["Extracted Attributes"]
        Events["Extracted Events"]
        Triples["Knowledge Triples"]
    end
    
    subgraph "Knowledge Construction"
        KG["Knowledge Graph"]
    end
    
    RawData --> Preprocess
    Preprocess --> Training
    Training --> Models
    Models --> Inference
    RawData --> Inference
    Inference --> Entities & Relations & Attributes & Events & Triples
    Entities & Relations & Attributes & Events & Triples --> KG
```

Sources: [README.md:127-128](), [README_CN.md:127-128]()

## Task-Specific Implementations

DeepKE provides dedicated implementations for different knowledge extraction tasks:

| Task | Description | Scenarios | Entry Points |
|------|-------------|-----------|--------------|
| Named Entity Recognition (NER) | Identifies and classifies named entities in text | Standard, Few-shot, Multimodal | `example/ner/standard`, `example/ner/few-shot`, `example/ner/multimodal` |
| Relation Extraction (RE) | Extracts semantic relations between entities | Standard, Few-shot, Document-level, Multimodal | `example/re/standard`, `example/re/few-shot`, `example/re/document`, `example/re/multimodal` |
| Attribute Extraction (AE) | Extracts attributes of entities | Standard | `example/ae/standard` |
| Event Extraction (EE) | Extracts events, triggers, and arguments | Standard | `example/ee/standard` |
| Triple Extraction | Joint extraction of entity and relation triples | Multiple approaches (PRGC, ASP, PURE, etc.) | `example/triple/PRGC`, `example/triple/ASP`, etc. |
| LLM-based Extraction | Uses large language models for knowledge extraction | Various approaches | `example/llm` |

Sources: [README.md:266-281](), [README.md:347-363](), [README.md:478-484](), [README.md:519-520](), [README_CN.md:266-281](), [README_CN.md:347-363](), [README_CN.md:478-484](), [README_CN.md:519-520]()

## Model Architectures

DeepKE supports various model architectures for different knowledge extraction tasks:

```mermaid
graph TB
    subgraph "Model Architectures in DeepKE"
        subgraph "Traditional Models"
            BiLSTM["BiLSTM-CRF"]
            CNN["CNN/PCNN"]
            RNN["RNN"]
            GCN["Graph Convolutional Network"]
            W2NER["W2NER (AAAI'22)"]
        end
        
        subgraph "Pretrained Language Models"
            BERT["BERT/RoBERTa"]
            BART["BART/mBART"]
            MT5["MT5"]
        end
        
        subgraph "Large Language Models"
            LLaMA["LLaMA Series"]
            ChatGLM["ChatGLM"]
            MOSS["MOSS"]
            Baichuan["Baichuan"]
            GPT["GPT Series"]
            Qwen["Qwen"]
            OneKE["OneKE"]
        end
        
        subgraph "Integration Methods"
            FullFineTuning["Full Fine-tuning"]
            FewShot["Few-shot Learning"]
            PromptTuning["Prompt Tuning"]
            ICL["In-Context Learning"]
            LoRA["LoRA Fine-tuning"]
            PTuning["P-Tuning"]
        end
        
        Traditional --> FullFineTuning
        Pretrained --> FullFineTuning & FewShot & PromptTuning
        LLMs --> ICL & LoRA & PTuning
    end
```

Sources: [README.md:34-37](), [README_CN.md:34-37](), [example/llm/README.md:34-35](), [example/llm/README_CN.md:34-35]()

## DeepKE-LLM: LLM-based Knowledge Extraction

DeepKE-LLM is an extension of DeepKE that leverages Large Language Models for knowledge extraction tasks. It provides methods for both in-context learning and fine-tuning approaches:

```mermaid
flowchart TB
    subgraph "DeepKE-LLM Pipeline"
        Input["Input Text"] --> Instruction["Create Instruction"]
        Instruction --> Schema["Add Schema Definition"]
        Schema --> Examples["Add Few-shot Examples"]
        Examples --> LLM["Large Language Model"]
        LLM --> Parsing["Parse Response"]
        Parsing --> Knowledge["Structured Knowledge"]
    end
    
    subgraph "Training Methods"
        ICL["In-Context Learning"]
        LoRA["LoRA Fine-tuning"]
        PTuning["P-Tuning"]
        FullFT["Full Fine-tuning"]
    end
    
    subgraph "Supported LLMs"
        LLaMA2["LLaMA Series"]
        ChatGLM2["ChatGLM"]
        MOSS2["MOSS"]
        Baichuan2["Baichuan"]
        Qwen2["Qwen"]
        GPT2["GPT Series"]
        OneKE2["OneKE"]
    end
    
    Training --> LLM
    LLaMA2 & ChatGLM2 & MOSS2 & Baichuan2 & Qwen2 & GPT2 & OneKE2 --> LLM
    ICL & LoRA & PTuning & FullFT --> Training
```

Sources: [example/llm/README.md:28-29](), [example/llm/README.md:62-75](), [example/llm/README_CN.md:28-29](), [example/llm/README_CN.md:62-75]()

## System Components and Integration

The core system components of DeepKE are organized by task and scenario, with a consistent structure across different implementations:

```mermaid
graph TB
    subgraph "DeepKE File Structure"
        Root["DeepKE/"]
        
        Example["example/"]
        Src["src/"]
        
        NERDir["ner/"]
        REDir["re/"]
        AEDir["ae/"]
        EEDir["ee/"]
        LLMDir["llm/"]
        TripleDir["triple/"]
        
        Standard["standard/"]
        FewShot["few-shot/"]
        Document["document/"]
        Multimodal["multimodal/"]
        
        Run["run.py"]
        Predict["predict.py"]
        Config["conf/"]
        Data["data/"]
        
        SrcDeepKE["deepke/"]
        TaskImpl["task_implementations/"]
    end
    
    Root --> Example & Src
    Example --> NERDir & REDir & AEDir & EEDir & LLMDir & TripleDir
    NERDir --> Standard & FewShot & Multimodal
    REDir --> Standard & FewShot & Document & Multimodal
    AEDir --> Standard
    EEDir --> Standard
    
    Standard --> Run & Predict & Config & Data
    FewShot --> Run & Predict & Config & Data
    Document --> Run & Predict & Config & Data
    Multimodal --> Run & Predict & Config & Data
    
    Src --> SrcDeepKE
    SrcDeepKE --> TaskImpl
```

Sources: [README.md:154-173](), [README.md:364-384](), [README.md:485-496](), [README_CN.md:154-173](), [README_CN.md:364-384](), [README_CN.md:485-496]()

## Entry Points and Workflow

DeepKE uses consistent entry points across different tasks and scenarios:

1. **Training**: Use `run.py` to train models with configurations specified in the `conf` folder.
   ```bash
   cd DeepKE/example/<task>/<scenario>
   python run.py
   ```

2. **Prediction**: Use `predict.py` for making predictions with trained models.
   ```bash
   cd DeepKE/example/<task>/<scenario>
   python predict.py
   ```

3. **Configuration**: Configurations are managed through YAML files in the `conf` directory using Hydra.

4. **LLM-based approaches**: Use specialized scripts in the `example/llm` directory.

Sources: [README.md:183-211](), [README.md:383-399](), [README.md:500-512](), [README_CN.md:183-211](), [README_CN.md:383-399](), [README_CN.md:500-512]()

## Installation and Setup

DeepKE can be installed through multiple methods:

1. **Manual environment setup**:
   ```bash
   git clone --depth 1 https://github.com/zjunlp/DeepKE.git
   conda create -n deepke python=3.8
   conda activate deepke
   pip install -r requirements.txt
   python setup.py install
   python setup.py develop
   ```

2. **Docker-based setup**:
   ```bash
   docker pull zjunlp/deepke:latest
   docker run -it zjunlp/deepke:latest /bin/bash
   ```

3. **PyPI installation** (not recommended due to potential package conflicts):
   ```bash
   pip install deepke
   ```

For DeepKE-LLM, a separate environment is required:
```bash
conda create -n deepke-llm python=3.9
conda activate deepke-llm
cd example/llm
pip install -r requirements.txt
```

Sources: [README.md:149-171](), [README.md:218-232](), [README.md:134-143](), [README_CN.md:149-171](), [README_CN.md:218-232](), [README_CN.md:134-143]()

## Data Format and Processing

DeepKE supports different data formats for different tasks:

1. **Named Entity Recognition (NER)**: Text files with entity annotations.
2. **Relation Extraction (RE)**: CSV files with sentence, relation, head, and tail entities.
3. **Attribute Extraction (AE)**: CSV files with sentence, attribute, entity, and value.
4. **Event Extraction (EE)**: TSV files with sentence, event type, trigger, role, and argument.

For LLM-based approaches, the data is formatted as JSON with instruction, schema, and input text.

Each task implementation includes data preprocessing components that handle tokenization, feature extraction, and data loading.

Sources: [README.md:272-278](), [README.md:364-370](), [README.md:465-471](), [README.md:520-571](), [README_CN.md:272-278](), [README_CN.md:364-370](), [README_CN.md:465-471](), [README_CN.md:520-571](), [example/llm/README.md:62-96](), [example/llm/README_CN.md:62-96]()

## Supported Model Implementations

DeepKE implements various model architectures for different knowledge extraction tasks:

| Task | Supported Models | Configuration |
|------|-----------------|---------------|
| NER | BiLSTM-CRF, BERT, RoBERTa, W2NER | Set in `conf/model.yaml` |
| RE | CNN, RNN, Transformer, GCN, Capsule, BERT, RoBERTa | Set in `conf/config.yaml` as `model_name` |
| AE | CNN, RNN, Transformer, GCN, Capsule, BERT, RoBERTa | Set in `conf/config.yaml` as `model_name` |
| EE | Various task-specific architectures | Set in task-specific configuration files |
| LLM-based | LLaMA, Alpaca, Vicuna, ZhiXi, ChatGLM, MOSS, Baichuan, Qwen, GPT series | Set in LLM-specific configuration files |

Sources: [example/re/standard/run.py:35-42](), [example/ae/standard/run.py:35-42](), [example/ner/standard/run_bert.py:118](), [example/llm/README.md:257-258](), [example/llm/README_CN.md:257-258]()

## Special Features

DeepKE includes several special features and extensions:

1. **DeepKE-cnSchema**: A pre-trained version that supports knowledge extraction based on the Chinese cnSchema, allowing out-of-the-box extraction of 28 entity types and 50 relation types.

2. **DeepKE-LLM**: Integration with large language models for knowledge extraction using both in-context learning and fine-tuning approaches.

3. **OneKE**: A specialized LLM for knowledge extraction based on Chinese-Alpaca-2-13B.

4. **Multi-scenario support**: Implementations for standard, few-shot, document-level, and multimodal scenarios.

5. **Comprehensive task coverage**: Support for entity, relation, attribute, and event extraction.

Sources: [README.md:34-35](), [README.md:90](), [README_CN.md:34-35](), [README_CN.md:90](), [README_CNSCHEMA.md:30-31](), [README_CNSCHEMA_CN.md:30-31](), [example/llm/README.md:27-28](), [example/llm/README_CN.md:27-28]()

This overview provides a high-level understanding of the DeepKE framework. For detailed information about specific tasks and scenarios, please refer to the respective wiki pages.

---

