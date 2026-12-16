<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/DeepKE · page 4 LLM-based Knowledge Extraction · fetched 2026-11-19 -->

# LLM-based Knowledge Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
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

</details>



DeepKE-LLM is a framework that leverages Large Language Models (LLMs) to extract structured knowledge from unstructured text. This approach builds upon DeepKE's traditional supervised methods and offers new capabilities through instruction-tuning, in-context learning, and efficient fine-tuning techniques. For information about traditional supervised knowledge extraction methods in DeepKE, see [Standard Knowledge Extraction Models](#5).

## Overview of LLM-based Knowledge Extraction

LLM-based knowledge extraction utilizes the powerful text understanding and generation capabilities of large language models to extract entities, relations, and events from text without requiring extensive labeled data. This approach typically converts knowledge extraction tasks into instruction-based generation tasks where the LLM follows natural language instructions to produce structured outputs.

```mermaid
flowchart LR
    subgraph "Knowledge Extraction Input"
        Text[/"Unstructured Text"/]
        Schema[/"Schema Definition"/]
    end

    subgraph "LLM-based Knowledge Extraction"
        Instruction["Instruction Construction"]
        LLM["Large Language Model"]
        Output["Structured Output"]
    end

    subgraph "Knowledge Graph"
        Entities["Entities"]
        Relations["Relations"]
        Attributes["Attributes"]
        Events["Events"]
    end

    Text --> Instruction
    Schema --> Instruction
    Instruction --> LLM
    LLM --> Output
    Output --> Entities & Relations & Attributes & Events
```

Sources: [example/llm/README.md:28-29](example/llm/README.md:28-29), [README.md:32-35](README.md:32-35)

## Core Components

DeepKE-LLM consists of several key components that enable different knowledge extraction approaches using large language models:

```mermaid
flowchart TD
    subgraph "DeepKE-LLM Framework"
        direction LR
        LLM_Core["DeepKE-LLM Core"]
        
        subgraph "Key Components"
            OneKE["OneKE: Bilingual Knowledge Extraction Model"]
            LLMICL["LLMICL: In-Context Learning Framework"]
            UnleashLLM["UnleashLLMRE: Few-shot Relation Extraction"]
            CodeKGC["CodeKGC: Code-based Knowledge Graph Construction"]
            KG2Instruction["KG2Instruction: Knowledge Graph to Instruction"]
        end
        
        subgraph "Tasks"
            NER["Named Entity Recognition"]
            RE["Relation Extraction"]
            EE["Event Extraction"]
            KGC["Knowledge Graph Construction"]
        end
        
        LLM_Core --> OneKE & LLMICL & UnleashLLM & CodeKGC & KG2Instruction
        OneKE & LLMICL & UnleashLLM & CodeKGC & KG2Instruction --> NER & RE & EE & KGC
    end
```

Sources: [README.md:34-35](README.md:34-35), [example/llm/README.md:32-55](example/llm/README.md:32-55)

### OneKE

OneKE is a bilingual (Chinese and English) large language model specifically designed for schema-based knowledge extraction. It's built on the Chinese-Alpaca-2-13B model and supports multi-task knowledge extraction across various scenarios.

Key features:
- Built on Chinese-Alpaca-2-13B with full parameter fine-tuning
- Supports both Chinese and English extraction
- Multi-domain and multi-task capabilities
- Various inference acceleration options (vLLM, ollama)

Sources: [example/llm/OneKE.md:22-33](example/llm/OneKE.md:22-33)

### LLMICL

LLMICL provides in-context learning capabilities for knowledge extraction. It uses demonstrations and examples to guide LLMs without parameter updates, making it suitable for zero-shot and few-shot extraction scenarios.

Sources: [example/llm/README.md:247-251](example/llm/README.md:247-251)

### UnleashLLMRE

UnleashLLMRE is a framework designed to leverage LLMs for few-shot relation extraction, allowing models to extract relations with limited labeled examples.

Sources: [example/llm/README.md:256](example/llm/README.md:256)

### CodeKGC

CodeKGC is a code-based approach for knowledge graph construction that uses code language models to generate structured knowledge. It transforms relational triple extraction into code generation tasks.

Sources: [example/llm/README.md:258-260](example/llm/README.md:258-260)

### KG2Instruction

KG2Instruction provides methods to convert knowledge graph tasks into instructions suitable for LLMs.

## LLM-based Knowledge Extraction Pipeline

The knowledge extraction pipeline with LLMs follows a structured workflow that transforms unstructured text into structured knowledge:

```mermaid
flowchart TB
    Text["Input Text"] --> Instruction["Create Instruction"]
    Schema["Schema Definition"] --> Instruction
    Instruction --> Examples["Add In-Context Examples (Optional)"]
    Examples --> Model["Large Language Model"]
    Model --> Response["Parse LLM Response"]
    Response --> Knowledge["Structured Knowledge"]
    
    subgraph "Instruction Components"
        TaskDesc["Task Description"]
        SchemaFormat["Schema Format"]
        OutputFormat["Output Format Requirements"]
    end
    
    Instruction --- TaskDesc
    Instruction --- SchemaFormat
    Instruction --- OutputFormat
    
    subgraph "Knowledge Types"
        Entities["Named Entities"]
        Relations["Relations"]
        Events["Events"]
        Triples["Knowledge Triples"]
    end
    
    Knowledge --> Entities & Relations & Events & Triples
```

Sources: [README.md:32-35](README.md:32-35), [example/llm/InstructKGC/README.md:52-59](example/llm/InstructKGC/README.md:52-59)

## Instruction-based Knowledge Extraction

At the core of DeepKE-LLM is the instruction-based approach, which reformulates knowledge extraction as a natural language instruction-following task. This approach enables more flexible and dynamic knowledge extraction compared to traditional methods.

### Instruction Format

The instruction typically follows a JSON-like structure consisting of three main components:

1. **Instruction**: Task description explaining what the model should extract
2. **Schema**: A list of schema elements to extract (entity types, relation types, event types)
3. **Input**: The text from which to extract information

Example instruction for Named Entity Recognition:

```json
{
  "instruction": "You are an expert in named entity recognition. Please extract entities that match the schema definition from the input. Return an empty list if the entity type does not exist. Please respond in the format of a JSON string.",
  "schema": ["person", "organization", "location"],
  "input": "Satya Nadella became the CEO of Microsoft in 2014, succeeding Steve Ballmer."
}
```

Expected output:

```json
{
  "person": ["Satya Nadella", "Steve Ballmer"],
  "organization": ["Microsoft"],
  "location": []
}
```

Sources: [example/llm/InstructKGC/README.md:62-70](example/llm/InstructKGC/README.md:62-70), [example/llm/README.md:145-163](example/llm/README.md:145-163)

## Supported Models and Methods

DeepKE-LLM supports a wide range of large language models and training methods:

```mermaid
flowchart LR
    subgraph "Supported Models"
        LLaMA["LLaMA/Alpaca/Vicuna/LLaMA3"]
        ZhiXi["ZhiXi (KnowLM)"]
        ChatGLM["ChatGLM"]
        Baichuan["Baichuan"]
        Qwen["Qwen"]
        MOSS["MOSS"]
        GPT["GPT-3/4"]
        CodeLLM["Code Language Models"]
    end
    
    subgraph "Training Methods"
        ICL["In-Context Learning (ICL)"]
        LoRA["Low-Rank Adaptation (LoRA)"]
        PTuning["P-Tuning"]
        FullFT["Full Fine-tuning"]
    end
    
    subgraph "Extraction Tasks"
        NER["Named Entity Recognition"]
        RE["Relation Extraction"]
        EE["Event Extraction"]
        JointExt["Joint Extraction"]
    end
    
    LLaMA & ZhiXi & ChatGLM & Baichuan & Qwen & MOSS & GPT & CodeLLM --> ICL & LoRA & PTuning & FullFT
    ICL & LoRA & PTuning & FullFT --> NER & RE & EE & JointExt
```

Sources: [example/llm/README.md:177-258](example/llm/README.md:177-258)

### In-Context Learning (ICL)

In-Context Learning allows models to perform knowledge extraction without parameter updates by providing demonstrations and examples. This method is particularly useful for zero-shot and few-shot scenarios where limited or no labeled data is available.

Key advantages:
- No training required
- Flexible and adaptable to new schemas
- Works with API-based models (e.g., GPT-4)

Sources: [example/llm/README.md:267-268](example/llm/README.md:267-268)

### Fine-tuning Methods

DeepKE-LLM supports several efficient fine-tuning methods:

1. **LoRA (Low-Rank Adaptation)**:
   - Reduces trainable parameters by learning low-rank decomposition matrices
   - Freezes original model weights
   - Enables efficient task switching without inference latency
   - Widely used for adapting LLMs to knowledge extraction tasks

2. **P-Tuning**:
   - Adds trainable parameters to model embeddings and/or preceding layers
   - Particularly designed for large models like ChatGLM
   - More parameter-efficient than full fine-tuning

3. **Full Fine-tuning**:
   - Updates all parameters of the model
   - Requires more computational resources
   - Usually provides best performance but is more expensive

Sources: [example/llm/README.md:269-275](example/llm/README.md:269-275), [example/llm/README_CN.md:258-267](example/llm/README_CN.md:258-267)

## Knowledge Extraction Datasets

DeepKE-LLM provides specialized datasets for training and fine-tuning LLMs for knowledge extraction:

1. **InstructIE**:
   - Bilingual (Chinese and English) topic-based Information Extraction instruction dataset
   - 300k+ instances
   - Covers 12 themes (characters, vehicles, art, natural science, etc.)
   - Targeted at relation extraction tasks

2. **IEPile**:
   - Large-scale (0.32B tokens) bilingual instruction dataset
   - 2 million+ instances
   - Supports multiple extraction tasks (NER, RE, EE, etc.)
   - High-quality examples with consistent formatting

Sources: [example/llm/README.md:90-97](example/llm/README.md:90-97), [example/llm/InstructKGC/README.md:105-110](example/llm/InstructKGC/README.md:105-110)

## Usage Workflow

### Data Preparation

To use DeepKE-LLM, you first need to prepare your data in the required format. The toolkit provides scripts to convert standard knowledge extraction data into instruction format:

1. Training data conversion:
```bash
python ie2instruction/convert_func.py \
    --src_path data/NER/sample.json \
    --tgt_path data/NER/train.json \
    --schema_path data/NER/schema.json \
    --language zh \
    --task NER \
    --split_num 6 \       
    --random_sort \
    --split train
```

2. Testing data conversion:
```bash
python ie2instruction/convert_func.py \
    --src_path data/NER/sample.json \
    --tgt_path data/NER/test.json \
    --schema_path data/NER/schema.json \
    --language zh \
    --task NER \
    --split_num 6 \
    --split test
```

Sources: [example/llm/InstructKGC/README.md:180-226](example/llm/InstructKGC/README.md:180-226)

### Model Training

DeepKE-LLM provides scripts for training LLMs using different methods. For example, LoRA fine-tuning can be performed as follows:

```bash
CUDA_VISIBLE_DEVICES="0" python3 src/finetune.py \
    --do_train --do_eval \
    --overwrite_output_dir \
    --model_name_or_path 'models/llama2-13b-chat' \
    --stage 'sft' \
    --model_name 'llama' \
    --template 'llama2' \
    --train_file 'data/train.json' \
    --valid_file 'data/dev.json' \
    --output_dir='lora/llama2-13b-chat-v1' \
    --per_device_train_batch_size 2 \
    --per_device_eval_batch_size 2 \
    --gradient_accumulation_steps 4 \
    --preprocessing_num_workers 16 \
    --num_train_epochs 10 \
    --learning_rate 5e-5 \
    --max_grad_norm 0.5 \
    --optim "adamw_torch" \
    --max_source_length 400 \
    --cutoff_len 700 \
    --max_target_length 300 \
    --evaluation_strategy "epoch" \
    --save_strategy "epoch" \
    --save_total_limit 10 \
    --lora_r 16 \
    --lora_alpha 32 \
    --lora_dropout 0.05 \
    --bf16 \
    --bits 4
```

Sources: [example/llm/InstructKGC/README.md:278-320](example/llm/InstructKGC/README.md:278-320)

### Model Inference

After training, you can use the model for knowledge extraction:

```python
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

model_path = "zjunlp/OneKE"  # or your fine-tuned model path
tokenizer = AutoTokenizer.from_pretrained(model_path, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    model_path,
    device_map="auto",
    torch_dtype=torch.bfloat16,
    trust_remote_code=True
)

system_prompt = '<<SYS>>\nYou are a helpful assistant. 你是一个乐于助人的助手。\n<</SYS>>\n\n'
instruction = "{\"instruction\": \"You are an expert in named entity recognition. Please extract entities that match the schema definition from the input. Return an empty list if the entity type does not exist. Please respond in the format of a JSON string.\", \"schema\": [\"person\", \"organization\", \"location\"], \"input\": \"Satya Nadella became the CEO of Microsoft in 2014, succeeding Steve Ballmer.\"}"
prompt = f"[INST] {system_prompt}{instruction}[/INST]"

input_ids = tokenizer.encode(prompt, return_tensors="pt").to(model.device)
outputs = model.generate(input_ids, max_new_tokens=512)
result = tokenizer.decode(outputs[0][input_ids.shape[1]:], skip_special_tokens=True)
print(result)  # Structured JSON output
```

Sources: [example/llm/OneKE.md:52-98](example/llm/OneKE.md:52-98)

## Integration with Traditional DeepKE

DeepKE-LLM complements the traditional supervised learning approaches in DeepKE by offering:

1. **Low-resource extraction**: Extract knowledge with fewer or no labeled examples
2. **Schema flexibility**: Dynamically adapt to new entity types, relations, or event types
3. **Zero-shot capabilities**: Extract information for unseen schemas
4. **Unified architecture**: Handle multiple extraction tasks within a single model
5. **Cross-lingual transfer**: Extract knowledge across different languages

```mermaid
flowchart TD
    Input["Input Text"] --> TraditionalPath & LLMPath
    
    subgraph "Traditional DeepKE"
        TraditionalPath["Supervised Learning Path"]
        TokenizeEmbed["Tokenize & Embed"]
        ClassifyLabel["Classify/Label Tokens"]
        StructuredOutput["Structured Output"]
        
        TraditionalPath --> TokenizeEmbed --> ClassifyLabel --> StructuredOutput
    end
    
    subgraph "DeepKE-LLM"
        LLMPath["LLM-based Path"]
        InstructionConstruction["Instruction Construction"]
        ModelInference["LLM Inference"]
        OutputParsing["Parse Generated Text"]
        
        LLMPath --> InstructionConstruction --> ModelInference --> OutputParsing
    end
    
    StructuredOutput & OutputParsing --> KnowledgeGraph["Knowledge Graph"]
```

Sources: [README.md:32-35](README.md:32-35), [README_CN.md:31-38](README_CN.md:31-38)

## Advantages of LLM-based Knowledge Extraction

DeepKE-LLM offers several advantages over traditional knowledge extraction methods:

1. **Reduced annotation burden**: Requires fewer labeled examples
2. **Schema flexibility**: Can handle dynamic schemas without retraining
3. **Multi-task capability**: One model can handle multiple extraction tasks
4. **Natural language interface**: Instructions in natural language make the system more accessible
5. **Improved generalization**: Better performance on unseen entity and relation types
6. **Cross-lingual capabilities**: Models like OneKE support both Chinese and English extraction
7. **Complex reasoning**: LLMs can leverage world knowledge to resolve ambiguous cases

Sources: [example/llm/README.md:14-55](example/llm/README.md:14-55), [example/llm/README_CN.md:61-85](example/llm/README_CN.md:61-85)

## Future Development

The DeepKE-LLM framework continues to evolve with ongoing developments:

1. Further enhancements to OneKE for multi-domain, multi-task extraction
2. Integration with more LLM architectures and efficient fine-tuning methods
3. Expansion of multilingual capabilities
4. Development of multi-agent knowledge extraction systems
5. Improved evaluation frameworks for LLM-based extraction

Sources: [README.md:616-619](README.md:616-619), [README_CN.md:605-607](README_CN.md:605-607)

---

