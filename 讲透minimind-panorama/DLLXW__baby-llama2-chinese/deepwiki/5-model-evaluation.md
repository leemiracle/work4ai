<!-- source: DeepWiki mcp.deepwiki.com · repo DLLXW/baby-llama2-chinese · page 5 Model Evaluation · fetched 2026-11-26 -->

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [eval.py](eval.py)
- [eval_pretrain.py](eval_pretrain.py)

</details>



## Introduction

This document explains the model evaluation processes used in the Baby-Llama2-Chinese project. The evaluation procedures covered here are designed to assess both pre-trained models and fine-tuned models, measuring their text generation capabilities and task-specific performance. For information about training these models, see [Model Training](#4).

## Evaluation Overview

The Baby-Llama2-Chinese project employs two distinct evaluation approaches:

1. **Pre-trained Model Evaluation**: Assesses a model's foundational knowledge and text continuation abilities
2. **Fine-tuned Model Evaluation**: Tests a model's instruction-following capabilities and domain-specific knowledge

```mermaid
flowchart TD
    subgraph "Evaluation Pipeline"
        A["Model Checkpoints"] --> B["Pre-trained Models"]
        A --> C["Fine-tuned Models"]
        
        B --> D["Pre-trained Evaluation"]
        C --> E["Fine-tuned Evaluation"]
        
        D --> F["Text Continuation Assessment"]
        E --> G["Instruction Following Assessment"]
        E --> H["Domain-specific Performance"]
        
        F --> I["Qualitative Assessment"]
        G --> J["Qualitative Assessment"]
        H --> K["Qualitative Assessment"]
    end
    
    classDef models fill:#ddd,stroke:#333,stroke-width:1px;
    classDef eval fill:#ddd,stroke:#333,stroke-width:1px;
    classDef assess fill:#ddd,stroke:#333,stroke-width:1px;
    
    class B,C models;
    class D,E eval;
    class F,G,H,I,J,K assess;
```

Sources: [eval_pretrain.py](), [eval.py]()

## Pre-trained Model Evaluation

Pre-trained model evaluation focuses on assessing a model's ability to continue text based on a given prompt, demonstrating its language understanding and generation capabilities.

### Evaluation Process

The evaluation of pre-trained models is handled by the `eval_pretrain.py` script, which:

1. Loads a pre-trained model from a checkpoint
2. Initializes model parameters based on model size
3. Uses a tokenizer to prepare inputs
4. Generates responses for test prompts
5. Displays and analyzes the results

```mermaid
graph TD
    subgraph "Pre-trained Model Evaluation Flow"
        A["Load Model Configuration"] --> B["Initialize Transformer Model"]
        B --> C["Load Model Weights"]
        C --> D["Load ChatGLM Tokenizer"]
        D --> E["Prepare Test Prompts"]
        E --> F["Generate Text"]
        F --> G["Display Results"]
    end
    
    A --> |"ModelArgs"| H["dim, n_layers, n_heads, vocab_size, etc."]
    E --> |"Example"| I["床前明月光，疑是地上霜。举头望明月，"]
    F --> |"generate() method"| J["Model.generate(x, 2, max_new_tokens, temperature, top_k)"]
```

Sources: [eval_pretrain.py:38-71](), [eval_pretrain.py:87-109]()

### Evaluation Configuration

The evaluation script uses the following key parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `max_new_tokens` | 100 | Maximum number of new tokens to generate |
| `temperature` | 1.0 | Controls randomness (1.0 = standard, <1.0 = less random) |
| `top_k` | 30 | Limits token selection to top K most probable tokens |
| `seed` | 1337 | Random seed for reproducibility |

Sources: [eval_pretrain.py:22-26]()

### Example Test Prompts

The pre-trained model evaluation uses prompts such as:

1. Classical poetry continuation: `"床前明月光，疑是地上霜。举头望明月，"`
2. Story generation: `"请你讲一个童话故事："`
3. Book description continuation: `"《小王子》是一本畅销童话书，它讲述了："`

These prompts test different aspects of the model's text generation capabilities, from structured poetry to open-ended storytelling.

Sources: [eval_pretrain.py:87-91](), [README.md:197-210]()

### Evaluation Results

The output from different pre-trained model versions is compared qualitatively to assess improvements across model iterations. The README includes examples of different model outputs for the same prompts, showing how model size and training corpus affect performance.

Sources: [README.md:176-210]()

## Fine-tuned Model Evaluation

Fine-tuned model evaluation focuses on the model's ability to follow instructions and provide accurate responses, particularly in domain-specific contexts.

### Evaluation Process

The evaluation of fine-tuned models is handled by the `eval.py` script, which follows a similar flow to pre-trained evaluation but with some key differences:

```mermaid
graph TD
    subgraph "Fine-tuned Model Evaluation Flow"
        A["Load Model Configuration"] --> B["Initialize Transformer Model"]
        B --> C["Load SFT Model Weights"]
        C --> D["Load ChatGLM Tokenizer"]
        D --> E["Prepare Test Questions"]
        E --> F["Generate Responses"]
        F --> G["Display Results"]
    end
    
    E --> |"Example Types"| H["General Questions\nMedical Questions"]
    F --> |"Token Format"| I["Question + <bos> + Generated Answer"]
    G --> |"Output"| J["Question and Response Display"]
```

Sources: [eval.py:33-77](), [eval.py:89-113]()

### Key Differences from Pre-trained Evaluation

1. **Input Format**: Fine-tuned evaluation adds a beginning-of-sequence token (`<bos>`) after the input prompt
2. **Test Prompts**: Uses instruction-based prompts rather than text continuation prompts
3. **Domain Focus**: Includes domain-specific questions (e.g., medical) to evaluate specialized knowledge
4. **Top-k Parameter**: Uses a higher top-k value (100 vs 30) for more diverse responses

Sources: [eval.py:24-25](), [eval.py:89-93](), [eval.py:100]()

### Example Test Questions

The fine-tuned model evaluation uses questions such as:

1. Medical questions: `"最近我在办公室坐久了会感到头晕，请问这是什么原因?有什么缓解办法吗？"`
2. Medical questions: `"前列腺囊肿的症状是什么？"`
3. General knowledge: `"请问，世界上最大的动物是什么？"`

These questions test the model's ability to understand instructions and provide helpful responses in different domains.

Sources: [eval.py:89-93](), [README.md:232-267]()

### Evaluation Results

The README contains examples of responses from different fine-tuned models to the same questions, demonstrating how specialized training affects performance on domain-specific tasks. For instance, models fine-tuned on medical data performed better on medical questions but showed some degradation on general knowledge questions.

Sources: [README.md:232-272]()

## Metrics and Analysis

### Current Metrics

The primary evaluation method in the current codebase is qualitative assessment of model outputs. While there is code for computing BLEU scores, it's commented out in both evaluation scripts.

```python
# Commented out BLEU calculation in both evaluation scripts
# import jieba
# target_lst=[jieba.lcut(result.lower()) for result in target_lst]
# preds_lst=[jieba.lcut(result.lower()) for result in ans_lst]
# scores = compute_bleu(preds_lst, target_lst)
# print(scores)
```

Sources: [eval_pretrain.py:111-115](), [eval.py:115-119]()

### Model Comparison Framework

The evaluation system is designed to enable comparison between:

1. Models of different sizes (92M vs 218M parameters)
2. Models trained on different data volumes (82B vs 140B vs 634B tokens)
3. Models with different vocabulary sizes
4. Pre-trained vs fine-tuned models
5. Models fine-tuned for different domains (general vs medical)

This structured comparison allows for analysis of how different factors affect model performance.

Sources: [README.md:176-190](), [README.md:213-225]()

## Evaluation System Architecture

The following diagram shows how the evaluation components interact with the rest of the system:

```mermaid
graph TD
    subgraph "Model Components"
        A["model.py\nTransformer"] --> B["Model Checkpoints"]
    end
    
    subgraph "Tokenization"
        C["ChatGLM Tokenizer"] --> D["tokenize inputs"]
        C --> E["decode outputs"]
    end
    
    subgraph "Evaluation Scripts"
        F["eval_pretrain.py"] --> G["load_pretrained_model"]
        H["eval.py"] --> I["load_finetuned_model"]
        
        G --> J["generate_text"]
        I --> J
        
        J --> K["display_results"]
    end
    
    B --> G
    B --> I
    D --> J
    J --> E
    E --> K
```

Sources: [eval_pretrain.py:63-80](), [eval.py:63-80]()

## Conclusion

The evaluation system in Baby-Llama2-Chinese provides a way to assess both pre-trained and fine-tuned models through text generation tasks. The qualitative assessment approach allows for direct comparison of model outputs, showing how model size, training data volume, and fine-tuning affect performance.

Future improvements to the evaluation system could include:
- Implementation of the commented-out BLEU score calculation
- Addition of other automated metrics (ROUGE, BERTScore, etc.)
- Standardized benchmark datasets for more systematic evaluation
- Structured human evaluation protocols

---

