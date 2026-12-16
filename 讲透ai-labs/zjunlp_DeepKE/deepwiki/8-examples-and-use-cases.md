<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/DeepKE · page 8 Examples and Use Cases · fetched 2026-11-19 -->

# Examples and Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [README_CNSCHEMA.md](README_CNSCHEMA.md)
- [README_CNSCHEMA_CN.md](README_CNSCHEMA_CN.md)
- [example/ae/standard/predict.py](example/ae/standard/predict.py)
- [example/ae/standard/run.py](example/ae/standard/run.py)
- [example/llm/InstructKGC/README.md](example/llm/InstructKGC/README.md)
- [example/llm/InstructKGC/README_CN.md](example/llm/InstructKGC/README_CN.md)
- [example/llm/InstructKGC/ft_scripts/fine_qwen2.bash](example/llm/InstructKGC/ft_scripts/fine_qwen2.bash)
- [example/llm/InstructKGC/infer_scripts/infer_qwen2.bash](example/llm/InstructKGC/infer_scripts/infer_qwen2.bash)
- [example/llm/OneKE.md](example/llm/OneKE.md)
- [example/llm/README.md](example/llm/README.md)
- [example/llm/README_CN.md](example/llm/README_CN.md)
- [example/llm/assets/oneke.gif](example/llm/assets/oneke.gif)
- [example/llm/assets/oneke_logo.png](example/llm/assets/oneke_logo.png)
- [example/llm/assets/oneke_results.png](example/llm/assets/oneke_results.png)
- [example/llm/assets/qwen_logo.png](example/llm/assets/qwen_logo.png)
- [example/llm/assets/supervision_ee.jpg](example/llm/assets/supervision_ee.jpg)
- [example/llm/assets/supervision_ner.jpg](example/llm/assets/supervision_ner.jpg)
- [example/llm/assets/supervision_re.jpg](example/llm/assets/supervision_re.jpg)
- [example/llm/assets/zero_en.jpg](example/llm/assets/zero_en.jpg)
- [example/llm/assets/zero_zh.jpg](example/llm/assets/zero_zh.jpg)
- [example/ner/standard/run_bert.py](example/ner/standard/run_bert.py)
- [example/re/standard/conf/config.yaml](example/re/standard/conf/config.yaml)
- [example/re/standard/conf/train.yaml](example/re/standard/conf/train.yaml)
- [example/re/standard/predict.py](example/re/standard/predict.py)
- [example/re/standard/run.py](example/re/standard/run.py)
- [pics/architectures.png](pics/architectures.png)
- [pics/logo.png](pics/logo.png)
- [pics/logo_cnschema.png](pics/logo_cnschema.png)
- [pics/logo_zju_klab.png](pics/logo_zju_klab.png)
- [src/deepke/attribution_extraction/standard/tools/dataset.py](src/deepke/attribution_extraction/standard/tools/dataset.py)
- [src/deepke/attribution_extraction/standard/utils/nnUtils.py](src/deepke/attribution_extraction/standard/utils/nnUtils.py)
- [src/deepke/relation_extraction/standard/tools/dataset.py](src/deepke/relation_extraction/standard/tools/dataset.py)
- [src/deepke/relation_extraction/standard/utils/nnUtils.py](src/deepke/relation_extraction/standard/utils/nnUtils.py)

</details>



This page provides practical examples and use cases for DeepKE, a deep learning-based knowledge extraction toolkit for knowledge graph construction. We'll demonstrate how to use various components of DeepKE across different scenarios including standard supervised learning, few-shot learning, multimodal, and LLM-based approaches. For installation and setup details, see [Installation and Setup](#2), and for architectural information, see [Architecture](#3).

## Standard Knowledge Extraction Examples

DeepKE provides straightforward workflows for three primary knowledge extraction tasks: Named Entity Recognition (NER), Relation Extraction (RE), and Attribute Extraction (AE). Below are examples for each task using the standard supervised learning approach.

### Named Entity Recognition (NER)

The following example shows how to use DeepKE for recognizing entities in Chinese text:

```
# Example text
本报北京9月4日讯记者杨涌报道：部分省区人民日报宣传发行工作座谈会9月3日在4日在京举行。

# Extracted entities
人物: 杨涌
地理位置: 北京
组织机构: 人民日报
```

The process involves:
1. Data preprocessing and tokenization
2. Model training with a predefined schema
3. Entity prediction from new text

**Standard NER Workflow:**

```mermaid
flowchart LR
    A["Input Text"] --> B["Tokenization"]
    B --> C["Model Prediction"]
    C --> D["Entity Recognition"]
    D --> E["Entities with Types"]
    
    subgraph "NER Models"
        M1["BERT-based"]
        M2["BiLSTM-CRF"]
        M3["W2NER"]
    end
    
    C --- M1 & M2 & M3
```

Sources: [example/ner/standard/run_bert.py](), [README.md:256-304]()

### Relation Extraction (RE)

DeepKE can extract relationships between entities in text:

```
# Example text
《岳父也是爹》是王军执导的电视剧，由马恩然、范明主演。

# Extracted relation
关系: 导演
头实体: 岳父也是爹
尾实体: 王军
```

The workflow includes:
1. Identifying entity pairs in text
2. Classifying the relationship between them
3. Outputting structured relation triples

**Standard RE Workflow:**

```mermaid
flowchart LR
    A["Text with Entity Pairs"] --> B["Feature Extraction"]
    B --> C["Relation Classification"]
    C --> D["Relation Triples"]
    
    subgraph "Entity Processing"
        E1["Entity Marking"]
        E2["Position Encoding"]
    end
    
    B --- E1 & E2
```

Sources: [example/re/standard/run.py](), [example/re/standard/predict.py](), [README.md:348-384]()

### Attribute Extraction (AE)

DeepKE can extract attributes of entities:

```
# Example text
张冬梅，女，汉族，1968年2月生，河南淇县人

# Extracted attribute
实体: 张冬梅
属性: 民族
属性值: 汉族
```

**Standard AE Workflow:**

```mermaid
flowchart LR
    A["Text with Entities"] --> B["Entity Context Analysis"]
    B --> C["Attribute Value Extraction"]
    C --> D["Entity-Attribute-Value Triples"]
```

Sources: [example/ae/standard/run.py](), [example/ae/standard/predict.py](), [README.md:464-496]()

## Low-Resource Scenarios

DeepKE provides solutions for knowledge extraction in low-resource settings where limited labeled data is available.

### Few-Shot Named Entity Recognition

```mermaid
flowchart LR
    A["Limited Labeled Data"] --> B["Few-Shot Learning Model"]
    B --> C["Protocol Training"]
    C --> D["Entity Recognition"]
    
    subgraph "Few-Shot Techniques"
        F1["Prototypical Networks"]
        F2["LightNER"]
        F3["Data Augmentation"]
    end
    
    B --- F1 & F2 & F3
```

The workflow typically includes:
1. Preparing a small set of labeled examples (e.g., 5-10 examples per entity type)
2. Leveraging prototypical networks or similar few-shot learning techniques
3. Training models that can generalize from limited examples

Sources: [README.md:294-318]()

### Few-Shot Relation Extraction

DeepKE supports relation extraction with few labeled samples using techniques like KnowPrompt:

```mermaid
flowchart LR
    A["Small Set of Examples"] --> B["Template Construction"]
    B --> C["KnowPrompt Model"]
    C --> D["Relation Prediction"]
    
    subgraph "Data Enhancement"
        E1["Data Augmentation"]
        E2["Prompt Engineering"]
    end
    
    B --- E1 & E2
```

Sources: [README.md:386-410]()

## Multimodal Knowledge Extraction

DeepKE supports knowledge extraction from both text and images, using visual information to enhance extraction quality.

### Multimodal NER

```mermaid
flowchart LR
    T["Text Input"] --> F["Text Feature Extraction"]
    I["Image Input"] --> V["Visual Feature Extraction"]
    V --> VO["Visual Objects (RCNN)"]
    V --> VG["Visual Grounding"]
    
    F & VO & VG --> FM["Multimodal Fusion"]
    FM --> NE["Named Entity Recognition"]
    
    subgraph "Visual Processing"
        RCNN["Faster RCNN"]
        OSG["One-Stage Grounding"]
    end
    
    V --- RCNN & OSG
```

The multimodal approach:
1. Processes both text and corresponding images
2. Extracts visual objects using Faster RCNN and visual grounding
3. Fuses text and visual features to improve entity recognition

Sources: [README.md:320-345]()

### Multimodal Relation Extraction

```mermaid
flowchart LR
    T["Text with Entity Pairs"] --> TF["Text Feature Extraction"]
    I["Associated Image"] --> VF["Visual Feature Extraction"]
    VF --> VO["Visual Objects"]
    
    TF & VO --> MF["Multimodal Fusion (IFAformer)"]
    MF --> RP["Relation Prediction"]
```

Sources: [README.md:436-461]()

## LLM-based Knowledge Extraction

DeepKE-LLM leverages large language models for knowledge extraction tasks through various methods.

### Instruction-based Knowledge Extraction

```mermaid
flowchart TB
    I["Input Text"] --> InC["Instruction Construction"]
    InC --> S["Schema Definition"]
    S --> LLM["Large Language Model"]
    LLM --> P["Parse Response"]
    P --> O["Structured Knowledge"]
    
    subgraph "Method Options"
        ICL["In-Context Learning"]
        LoRA["LoRA Fine-tuning"]
        PT["P-Tuning"]
    end
    
    LLM --- ICL & LoRA & PT
```

Example workflow:
1. Format text with instructions and schema definition
2. Submit to LLM (e.g., LLaMA, ChatGLM, Baichuan)
3. Parse structured output (JSON) into knowledge graph triples

Input-output example:

```
# Input instruction
{"instruction": "You are an expert in named entity recognition. Please extract entities that match the schema definition from the input. Return an empty list if the entity type does not exist.", 
 "schema": ["person", "organization", "location"], 
 "input": "Robert Allenby from Australia and Miguel Angel Martin from Spain competed in the tournament."}

# LLM output
{"person": ["Robert Allenby", "Miguel Angel Martin"], "organization": [], "location": ["Australia", "Spain"]}
```

Sources: [example/llm/README.md:234-255](), [example/llm/InstructKGC/README.md:51-96]()

### OneKE: Bilingual Knowledge Extraction

DeepKE provides OneKE, a bilingual (Chinese and English) model for schema-based information extraction:

```mermaid
flowchart LR
    I["Input Text + Schema"] --> P["System Prompt Construction"]
    P --> M["OneKE LLM"]
    M --> O["JSON-formatted Knowledge"]
    
    subgraph "Model Variants"
        A["Chinese-Alpaca-2-13B"]
        L["LLaMA2-based Models"]
        B["Baichuan2-based Models"]
    end
    
    M --- A & L & B
```

Example usage:
```python
system_prompt = '<<SYS>>\nYou are a helpful assistant. 你是一个乐于助人的助手。\n<</SYS>>\n\n'
instruction = {"instruction": "You are an expert in named entity recognition...", 
               "schema": ["person", "organization", "else", "location"], 
               "input": "..."}
formatted_input = '[INST] ' + system_prompt + json.dumps(instruction) + '[/INST]'
```

Sources: [example/llm/OneKE.md:48-97]()

## Connection between User Queries and System Components

The following diagram illustrates how user queries are processed through DeepKE's pipeline, connecting natural language space with code components:

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        Query["User Query Text"]
        Task["Task Selection (NER/RE/AE/EE)"]
        Result["Extracted Knowledge"]
    end
    
    subgraph "Code Entity Space"
        Preprocess["preprocess() Function"]
        Tokenize["Tokenizer Component"]
        Model["Model Selection"]
        Predict["predict.py Execution"]
    end
    
    Query --> Task
    Task --> |"run.py or predict.py"| Preprocess
    Preprocess --> |"_serialize_sentence()"| Tokenize
    Tokenize --> |"_convert_tokens_into_index()"| Model
    Model --> |"model.forward()"| Predict
    Predict --> Result
    
    subgraph "Model Selection Logic"
        BERT["BERT/RoBERTa Models"]
        LSTM["BiLSTM-CRF Models"]
        LLM["LLM-based Models"]
    end
    
    Model --- BERT & LSTM & LLM
```

Sources: [example/re/standard/predict.py:45-78](), [example/ner/standard/run_bert.py:66-102]()

## Integration with DeepKE-cnSchema

DeepKE provides pre-trained models for Chinese knowledge extraction based on the cnSchema ontology:

```mermaid
flowchart LR
    T["Chinese Text"] --> PM["Pre-trained Model"]
    PM --> E["Entities (28 Types)"]
    PM --> R["Relations (50 Types)"]
    
    subgraph "Available Models"
        B["DeepKE(NER/RE), BERT-wwm, Chinese"]
        RB["DeepKE(NER/RE), RoBERTa-wwm-ext, Chinese"]
        BL["DeepKE(NER), BiLSTM-CRF, Chinese"]
    end
    
    PM --- B & RB & BL
    
    E --> |"cns:人物, cns:地点, etc."| KG["Knowledge Graph"]
    R --> |"cns:祖籍, cns:出生地, etc."| KG
```

Example usage:
```python
# Load pre-trained Chinese NER model
model = torch.load('checkpoints_robert/pytorch_model.bin')
# Input Chinese text
text = "张冬梅，女，汉族，1968年2月生，河南淇县人"
# Get entity predictions
entities = model.predict(text)
# Result: {'人物': ['张冬梅'], '地理位置': ['河南淇县']}
```

Sources: [README_CNSCHEMA_CN.md:57-79](), [README_CNSCHEMA_CN.md:149-193]()

## LLM-ICL Examples

DeepKE supports in-context learning (ICL) with large language models for various extraction tasks:

```mermaid
flowchart TB
    T["Input Text"] --> P["Prompt Construction"]
    P --> E["Example Selection"]
    E --> L["LLM (e.g., GPT)"]
    L --> O["Structured Output"]
    
    subgraph "ICL Applications"
        IE["Information Extraction"]
        DA["Data Augmentation"]
        KG["Knowledge Graph Construction"]
    end
    
    L --- IE & DA & KG
```

Example ICL applications:
1. Zero-shot information extraction
2. Few-shot relation extraction with demonstration examples
3. Generating synthetic training data for downstream models
4. Instruction-based KG construction with specific schemas

Sources: [example/llm/README.md:247-259]()

## Data Format Examples

### NER Data Format

```
本报北京9月4日讯记者杨涌报道：部分省区人民日报宣传发行工作座谈会9月3日在4日在京举行。

Entity annotations:
人物: 杨涌
地理位置: 北京
组织机构: 人民日报
```

### RE Data Format

```
Sentence,Relation,Head,Head_offset,Tail,Tail_offset
《岳父也是爹》是王军执导的电视剧，由马恩然、范明主演。,导演,岳父也是爹,1,王军,8
《九玄珠》是在纵横中文网连载的一部小说，作者是龙马。,连载网站,九玄珠,1,纵横中文网,7
提起杭州的美景，西湖总是第一个映入脑海的词语。,所在城市,西湖,8,杭州,2
```

### AE Data Format

```
Sentence,Att,Ent,Ent_offset,Val,Val_offset
张冬梅，女，汉族，1968年2月生，河南淇县人,民族,张冬梅,0,汉族,6
诸葛亮，字孔明，三国时期杰出的军事家、文学家、发明家。,朝代,诸葛亮,0,三国时期,8
```

### LLM Instruction Format

```json
{
  "instruction": "You are an expert in named entity recognition. Please extract entities that match the schema definition from the input. Return an empty list if the entity type does not exist. Please respond in the format of a JSON string.", 
  "schema": ["person", "organization", "else", "location"], 
  "input": "284 Robert Allenby ( Australia ) 69 71 71 73 , Miguel Angel Martin ( Spain ) 75 70 71 68 ( Allenby won at first play-off hole )"
}
```

Sources: [example/llm/InstructKGC/README.md:62-73](), [README.md:261-278](), [README.md:351-370](), [README.md:466-479]()

## Advanced Use Cases

### Cross-Modal Knowledge Extraction

Use case: Extract knowledge from text with corresponding images to improve extraction quality.

### Cross-Domain Knowledge Extraction

Use OneKE for domain adaptation with instruction fine-tuning.

### Code-based Knowledge Graph Construction

Use CodeKGC to leverage code language models for structured knowledge graph construction.

Sources: [example/llm/README.md:250-255]()

## Expected Outputs

For all methods, DeepKE outputs structured knowledge that can be used for knowledge graph construction:

| Task | Input | Output Format | Example Output |
|------|-------|---------------|----------------|
| NER | Text | Entity types and mentions | `{"人物": ["张冬梅"], "地理位置": ["河南淇县"]}` |
| RE | Text with entities | Subject-relation-object triples | `{"国籍": [], "作者": [{"subject": "你的名字", "object": "新海诚"}]}` |
| AE | Text with entities | Entity-attribute-value triples | `{"民族": {"张冬梅": "汉族"}}` |
| EE | Text | Event types with arguments | `{"人生-订婚": [{"trigger": "订婚", "arguments": {"订婚主体": ["向佐", "郭碧婷"], "时间": "NAN"}}]}` |

Sources: [example/llm/InstructKGC/README_CN.md:65-86](), [README.md:479-488]()

---

