<!-- source: DeepWiki mcp.deepwiki.com · repo Liquid4All/cookbook · extra page Korean-English Translation · fetched 2026-11-26 -->

# Korean-English Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/lfm2-english-to-korean/.python-version](examples/lfm2-english-to-korean/.python-version)
- [examples/lfm2-english-to-korean/README.md](examples/lfm2-english-to-korean/README.md)
- [examples/lfm2-english-to-korean/linkedin_post.txt](examples/lfm2-english-to-korean/linkedin_post.txt)
- [examples/lfm2-english-to-korean/main.py](examples/lfm2-english-to-korean/main.py)
- [examples/lfm2-english-to-korean/pyproject.toml](examples/lfm2-english-to-korean/pyproject.toml)
- [examples/lfm2-english-to-korean/uv.lock](examples/lfm2-english-to-korean/uv.lock)
- [finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb](finetuning/notebooks/cpt_text_completion_with_unsloth.ipynb)
- [finetuning/notebooks/cpt_translation_with_unsloth.ipynb](finetuning/notebooks/cpt_translation_with_unsloth.ipynb)
- [finetuning/notebooks/grpo_with_unsloth.ipynb](finetuning/notebooks/grpo_with_unsloth.ipynb)
- [finetuning/notebooks/sft_with_trl.ipynb](finetuning/notebooks/sft_with_trl.ipynb)
- [finetuning/notebooks/sft_with_unsloth.ipynb](finetuning/notebooks/sft_with_unsloth.ipynb)

</details>



## Purpose and Scope

This document describes the Korean-English translation example, a specialized bidirectional translation system built with a fine-tuned LFM2 1.2B model. This example demonstrates how domain-specific training can produce a 1.2B parameter model that outperforms generic 4B parameter models on translation tasks through a combination of supervised fine-tuning and reinforcement learning.

For general fine-tuning techniques and training approaches, see [Fine-Tuning Guide](). For other specialized applications, see [Example Applications]().

Sources: [examples/lfm2-english-to-korean/README.md:1-116]()

---

## Overview

The Korean-English translation system provides efficient bidirectional translation between Korean and English with automatic language detection. The system achieves CHrF++ 34.61 / BLEU 13.21 on the Flores-200 benchmark, outperforming Google's Gemma-3 4B (CHrF++ 32.83) and Alibaba's Qwen3 4B (CHrF++ 25.62) despite being 3x smaller.

### Key Features

| Feature | Implementation |
|---------|----------------|
| Automatic Language Detection | Regex pattern matching for Hangul characters |
| Translation Quality | CHrF++ 34.61 / BLEU 13.21 (Flores-200) |
| Model Size | 1.2B parameters |
| Training Approach | SFT (280K samples) + GRPO RL (10K samples) |
| Inference Optimization | Merged adapters for reduced overhead |
| Interface | CLI via `fire` framework |

Sources: [examples/lfm2-english-to-korean/README.md:5-16](), [examples/lfm2-english-to-korean/README.md:83-93]()

---

## Translation Pipeline Architecture

### End-to-End Flow

Title: "Translation Pipeline Flow"
```mermaid
graph TB
    INPUT["UserInputText"]
    DETECT["detect_language()<br/>Regex Pattern Matching"]
    DECISION{"Korean<br/>Detected?"}
    
    DIRECTION_KO["Direction: korean_to_english<br/>System: 'Translate to English'"]
    DIRECTION_EN["Direction: english_to_korean<br/>System: 'Translate to Korean'"]
    
    TOKENIZER["AutoTokenizer.from_pretrained()<br/>apply_chat_template()"]
    
    MODEL_LOAD["Base: AutoModelForCausalLM<br/>Adapter: PeftModel"]
    MERGE["model.merge_and_unload()<br/>Inference optimization"]
    
    GENERATE["model.generate()<br/>max_new_tokens, temperature<br/>min_p, repetition_penalty"]
    
    STREAMER["TextStreamer<br/>skip_prompt=True<br/>skip_special_tokens=True"]
    
    OUTPUT["Translated Text<br/>Streaming output"]
    
    INPUT --> DETECT
    DETECT --> DECISION
    DECISION -->|"Contains \\uac00-\\ud7af"| DIRECTION_KO
    DECISION -->|"No Korean"| DIRECTION_EN
    
    DIRECTION_KO --> TOKENIZER
    DIRECTION_EN --> TOKENIZER
    
    MODEL_LOAD --> MERGE
    MERGE --> GENERATE
    
    TOKENIZER --> GENERATE
    GENERATE --> STREAMER
    STREAMER --> OUTPUT
```

Sources: [examples/lfm2-english-to-korean/main.py:1-88]()

---

## Language Detection Mechanism

The system uses regex-based pattern matching to automatically detect the input language and select the appropriate translation direction.

### Detection Logic

Title: "Language Detection Flow"
```mermaid
graph LR
    TEXT["Input Text"]
    PATTERN["korean_pattern<br/>[\\uac00-\\ud7af\\u1100-\\u11ff\\u3130-\\u318f]"]
    SEARCH["pattern.search(text)"]
    RESULT{"Match<br/>Found?"}
    
    KO_TO_EN["Return:<br/>'korean_to_english'"]
    EN_TO_KO["Return:<br/>'english_to_korean'"]
    
    TEXT --> PATTERN
    PATTERN --> SEARCH
    SEARCH --> RESULT
    RESULT -->|Yes| KO_TO_EN
    RESULT -->|No| EN_TO_KO
```

The `detect_language()` function at [examples/lfm2-english-to-korean/main.py:5-16]() uses three Unicode ranges to identify Korean text:
- `\uac00-\ud7af`: Hangul syllables (complete Korean characters)
- `\u1100-\u11ff`: Hangul Jamo (consonants and vowels)
- `\u3130-\u318f`: Hangul compatibility Jamo

Sources: [examples/lfm2-english-to-korean/main.py:5-16]()

---

## Two-Stage Training Architecture

The model achieves superior performance through a progressive training approach combining supervised fine-tuning with reinforcement learning.

### Training Pipeline

Title: "Two-Stage Training Pipeline"
```mermaid
graph TB
    subgraph "Stage1: SupervisedFineTuning"
        BASE["LFM2 1.2B Base Model<br/>Foundation capabilities"]
        SFT_DATA["280K Parallel Samples<br/>High-quality Korean-English pairs"]
        SFT_TRAIN["Full Fine-tuning<br/>Supervised learning"]
        SFT_MODEL["gyung/lfm2-1.2b-koen-mt-v6.4-merged<br/>SFT checkpoint"]
        
        BASE --> SFT_TRAIN
        SFT_DATA --> SFT_TRAIN
        SFT_TRAIN --> SFT_MODEL
    end
    
    subgraph "Stage2: ReinforcementLearning"
        GRPO_DATA["10K Additional Samples<br/>RL training set"]
        GRPO_TRAIN["GRPO Training<br/>LoRA adapter<br/>Policy optimization"]
        ADAPTER["gyung/lfm2-1.2b-koen-mt-v8-rl-10k-adapter<br/>LoRA weights"]
        
        SFT_MODEL --> GRPO_TRAIN
        GRPO_DATA --> GRPO_TRAIN
        GRPO_TRAIN --> ADAPTER
    end
    
    subgraph "InferencePath"
        LOAD_BASE["Load SFT model<br/>AutoModelForCausalLM"]
        LOAD_ADAPTER["Load LoRA adapter<br/>PeftModel.from_pretrained()"]
        MERGE["Merge and unload<br/>model.merge_and_unload()"]
        FINAL["Final model<br/>Optimized for inference"]
        
        SFT_MODEL --> LOAD_BASE
        ADAPTER --> LOAD_ADAPTER
        LOAD_BASE --> LOAD_ADAPTER
        LOAD_ADAPTER --> MERGE
        MERGE --> FINAL
    end
```

**Performance Gains**:
- **SFT Stage**: Established the foundation with 280K high-quality parallel datasets [examples/lfm2-english-to-korean/README.md:40-40](). This stage pulled CHrF++ scores up by 4.3 points over baseline [examples/lfm2-english-to-korean/linkedin_post.txt:30-30]().
- **RL Stage**: Used GRPO (Generative Reinforcement Policy Optimization) with 10K additional samples to refine the LoRA adapter [examples/lfm2-english-to-korean/README.md:41-41](). This yielded an additional 1.5 point gain [examples/lfm2-english-to-korean/linkedin_post.txt:33-33]().

Sources: [examples/lfm2-english-to-korean/README.md:36-49](), [examples/lfm2-english-to-korean/linkedin_post.txt:25-34]()

---

## Model Components and Loading

### Component Specifications

| Component | Identifier | Type | Purpose |
|-----------|-----------|------|---------|
| Base Model | `gyung/lfm2-1.2b-koen-mt-v6.4-merged` | Full checkpoint | SFT-trained translation model |
| Adapter | `gyung/lfm2-1.2b-koen-mt-v8-rl-10k-adapter` | LoRA weights | GRPO-optimized refinements |

### Model Loading Process

The implementation at [examples/lfm2-english-to-korean/main.py:36-54]() follows a three-step loading sequence:

1. **Base Model Loading**: `AutoModelForCausalLM.from_pretrained` loads the SFT-merged model with `device_map="auto"` and `torch_dtype="auto"` [examples/lfm2-english-to-korean/main.py:39-43]().
2. **Adapter Application**: `PeftModel.from_pretrained` attaches the RL-trained LoRA adapter to the base model [examples/lfm2-english-to-korean/main.py:52-52]().
3. **Adapter Merging**: `model.merge_and_unload()` merges the LoRA weights into the base model to improve inference speed [examples/lfm2-english-to-korean/main.py:53-53]().

Sources: [examples/lfm2-english-to-korean/main.py:36-54]()

---

## Text Generation and Streaming

### Generation Configuration

The generation process uses a chat template with role-based messages to guide translation behavior.

#### Message Structure

Title: "Chat Template Routing"
```mermaid
graph LR
    DETECT["LanguageDetection"]
    SYSTEM{"SystemMessage"}
    
    MSG_KO["System: 'Translate to English'<br/>User: [Korean text]"]
    MSG_EN["System: 'Translate to Korean'<br/>User: [English text]"]
    
    TEMPLATE["tokenizer.apply_chat_template()<br/>add_generation_prompt=True"]
    
    DETECT --> SYSTEM
    SYSTEM -->|korean_to_english| MSG_KO
    SYSTEM -->|english_to_korean| MSG_EN
    
    MSG_KO --> TEMPLATE
    MSG_EN --> TEMPLATE
```

Sources: [examples/lfm2-english-to-korean/main.py:58-71]()

### Generation Parameters

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `max_new_tokens` | 256 | Maximum translation length |
| `temperature` | 0.3 | Low randomness for accuracy |
| `min_p` | 0.15 | Minimum probability threshold |
| `repetition_penalty` | 1.05 | Reduce repetitive translations |
| `do_sample` | True | Enable sampling-based generation |

The `TextStreamer` at [examples/lfm2-english-to-korean/main.py:73]() provides real-time output during generation with `skip_prompt=True` and `skip_special_tokens=True` to display only the translated text.

Sources: [examples/lfm2-english-to-korean/main.py:73-84](), [examples/lfm2-english-to-korean/README.md:52-64]()

---

## CLI Interface

### Command Structure

The CLI uses the `fire` framework for argument parsing at [examples/lfm2-english-to-korean/main.py:88]().

```bash
uv run python main.py --text TEXT [OPTIONS]
```

### Available Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--text` | str | (required) | Text to translate |
| `--model-name` | str | `gyung/lfm2-1.2b-koen-mt-v6.4-merged` | HuggingFace base model ID |
| `--adapter-name` | str | `gyung/lfm2-1.2b-koen-mt-v8-rl-10k-adapter` | HuggingFace adapter ID |
| `--max-new-tokens` | int | 256 | Maximum output length |
| `--temperature` | float | 0.3 | Sampling temperature |
| `--min-p` | float | 0.15 | Min probability threshold |
| `--repetition-penalty` | float | 1.05 | Penalty for repetition |

Sources: [examples/lfm2-english-to-korean/README.md:51-81](), [examples/lfm2-english-to-korean/main.py:19-27]()

---

## Performance Benchmarks

### Flores-200 Results

Evaluation on 1,012 test samples demonstrates that specialized training outperforms model size:

| Model | Parameters | CHrF++ | BLEU |
|-------|------------|--------|------|
| **LFM2-KoEn-v8-rl** | **1.2B** | **34.61** | **13.21** |
| Gemma-3-4B | 4B | 32.83 | 11.36 |
| Qwen3-4B | 4B | 25.62 | 7.46 |

### Performance Analysis

Title: "Model Performance Analysis"
```mermaid
graph TB
    subgraph "ModelComparison"
        LFM2["LFM2-KoEn-v8-rl<br/>1.2B params<br/>CHrF++ 34.61"]
        GEMMA["Gemma-3-4B<br/>4B params<br/>CHrF++ 32.83"]
        QWEN["Qwen3-4B<br/>4B params<br/>CHrF++ 25.62"]
    end
    
    subgraph "KeyInsights"
        SPEC["Domain Specialization<br/>280K SFT + 10K GRPO"]
        SIZE["Parameter Count<br/>1.2B vs 4B"]
        RESULT["CHrF++ Advantage<br/>+1.78 vs Gemma<br/>+8.99 vs Qwen"]
    end
    
    LFM2 --> RESULT
    GEMMA --> RESULT
    QWEN --> RESULT
    
    SPEC --> LFM2
    SIZE -.->|"Less important"| RESULT
```

**Key Findings**:
- **vs Gemma-3 4B**: +1.78 CHrF++ points with 3.3x fewer parameters [examples/lfm2-english-to-korean/README.md:89-90]().
- **vs Qwen3 4B**: +8.99 CHrF++ points, demonstrating significant quality gap [examples/lfm2-english-to-korean/README.md:89-91]().
- **Training strategy** matters more than raw parameter count for specialized tasks [examples/lfm2-english-to-korean/README.md:93-93]().

Sources: [examples/lfm2-english-to-korean/README.md:83-93]()

---

## Dependencies

### Package Requirements

The project uses minimal dependencies managed through `pyproject.toml` [examples/lfm2-english-to-korean/pyproject.toml:1-11]():

| Package | Version | Purpose |
|---------|---------|---------|
| `fire` | >=0.7.1 | CLI argument parsing |
| `peft` | >=0.18.0 | LoRA adapter loading and merging |
| `transformers` | >=4.57.3 | Model and tokenizer loading |

Additional runtime dependencies like `accelerate`, `torch`, and `safetensors` are managed in the `uv.lock` file [examples/lfm2-english-to-korean/uv.lock:5-18]().

Sources: [examples/lfm2-english-to-korean/pyproject.toml:1-11](), [examples/lfm2-english-to-korean/uv.lock:1-18]()

---

## Future Improvements

The README outlines several optimization opportunities for enhanced performance:

### Speed Optimization

| Technique | Benefit | Implementation |
|-----------|---------|----------------|
| Quantization | Reduced memory, faster inference | GGUF, AWQ, GPTQ formats |
| llama.cpp integration | CPU-optimized inference | Convert to GGUF format |
| Streaming inference | Real-time translation | Token-by-token generation |
| Batch processing | Large document efficiency | Multi-sample batching |

### Training Enhancements

- **Extended dataset**: Increasing training data to 200K SFT and 25K RL samples [examples/lfm2-english-to-korean/README.md:103-103]().
- **Full Parameter RL**: Moving from LoRA adapters to full parameter training [examples/lfm2-english-to-korean/README.md:101-101]().
- **Length Normalization**: Removing length normalization in GRPO based on recent findings to improve mathematical simplicity and performance [examples/lfm2-english-to-korean/linkedin_post.txt:39-39]().

Sources: [examples/lfm2-english-to-korean/README.md:95-112](), [examples/lfm2-english-to-korean/linkedin_post.txt:35-40]()

---

## Project Context

This translation system was developed by [Kiwoong Yeom](https://www.linkedin.com/in/kiwoong-yeom/) with support from [Maxime Labone](https://www.linkedin.com/in/maxime-labonne/) [examples/lfm2-english-to-korean/README.md:15-15](). The work demonstrates that efficient domain-specific fine-tuning can produce compact models that outperform much larger general-purpose models.

Sources: [examples/lfm2-english-to-korean/README.md:15-16]()

---

