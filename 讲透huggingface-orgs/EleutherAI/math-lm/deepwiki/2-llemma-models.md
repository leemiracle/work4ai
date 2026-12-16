<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/math-lm · page 2 Llemma Models · fetched 2026-11-18 -->

# Llemma Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides an overview of the Llemma language models for mathematics, their capabilities, and available versions. Llemma models are specialized language models designed specifically for mathematical reasoning and content generation. For information about the training process, see [Training Process](#2.2), and for details about the model architecture, see [Model Architecture](#2.1).

## Overview of Llemma Models

Llemma (Language Learning Models for Mathematics) is a family of open language models specifically designed for mathematical reasoning. These models were trained on the Proof-Pile-2 dataset, which contains a diverse collection of mathematical content from various sources.

Currently, there are two primary variants of Llemma models:

| Model | Parameters | HF Hub Link |
|-------|------------|-------------|
| Llemma 7b | 7 billion | [EleutherAI/llemma_7b](https://huggingface.co/EleutherAI/llemma_7b) |
| Llemma 34b | 34 billion | [EleutherAI/llemma_34b](https://huggingface.co/EleutherAI/llemma_34b) |

Sources: [README.md:11-14]()

## Model Capabilities and Focus

Llemma models specialize in:

1. Mathematical reasoning
2. Theorem proving
3. Understanding formal mathematics
4. Processing mathematical notation
5. Mathematical content generation

The models were designed to demonstrate strong performance on mathematical tasks while maintaining general language capabilities.

```mermaid
graph TD
    subgraph "Llemma_Model_Family"
        llemma["Llemma Models"]
        llemma7b["Llemma 7b"]
        llemma34b["Llemma 34b"]
        
        llemma --> llemma7b
        llemma --> llemma34b
    end
    
    subgraph "Key_Capabilities"
        cap1["Mathematical Reasoning"]
        cap2["Formal Theorem Proving"]
        cap3["Mathematical Content Generation"]
        cap4["Mathematical Notation Understanding"]
    end
    
    llemma7b --> cap1
    llemma7b --> cap2
    llemma7b --> cap3
    llemma7b --> cap4
    
    llemma34b --> cap1
    llemma34b --> cap2
    llemma34b --> cap3
    llemma34b --> cap4
```

Sources: [README.md:1-7]()

## Model Ecosystem and Integration

Llemma models operate within a broader ecosystem of tools and datasets focused on mathematical language modeling. The diagram below illustrates how the Llemma models connect with other components of the math-lm repository:

```mermaid
graph TD
    subgraph "Model_Components"
        llemma["Llemma Models"]
        llemma7b["llemma_7b"]
        llemma34b["llemma_34b"]
        
        llemma --> llemma7b
        llemma --> llemma34b
    end
    
    subgraph "Training_Infrastructure"
        gpt_neox["gpt-neox"]
        proof_pile["Proof-Pile-2 Dataset"]
    end
    
    subgraph "Evaluation_Components"
        eval_harness["lm-evaluation-harness"]
        formal2formal["llemma_formal2formal"]
        overlap["overlap"]
    end
    
    subgraph "Fine-tuning_Components"
        metamath["finetunes/MetaMath"]
    end
    
    gpt_neox --> llemma
    proof_pile --> gpt_neox
    
    llemma --> eval_harness
    llemma --> formal2formal
    llemma --> overlap
    llemma --> metamath
```

Sources: [README.md:20-30]()

## Model Access and Usage

The Llemma models are available on the Hugging Face Hub and can be accessed using standard Hugging Face Transformers interfaces. The models are distributed under open licenses, allowing for academic and commercial use.

### Basic Usage Example

To use the models with the Hugging Face Transformers library:

```python
from transformers import AutoTokenizer, AutoModelForCausalLM

# For the 7B parameter model
tokenizer = AutoTokenizer.from_pretrained("EleutherAI/llemma_7b")
model = AutoModelForCausalLM.from_pretrained("EleutherAI/llemma_7b")

# For the 34B parameter model
# tokenizer = AutoTokenizer.from_pretrained("EleutherAI/llemma_34b")
# model = AutoModelForCausalLM.from_pretrained("EleutherAI/llemma_34b")

# Example usage
input_text = "Prove that the sum of two even numbers is even."
inputs = tokenizer(input_text, return_tensors="pt")
outputs = model.generate(**inputs, max_length=200)
result = tokenizer.decode(outputs[0], skip_special_tokens=True)
print(result)
```

## Applications

Llemma models can be applied to various mathematical tasks:

1. **Mathematical Problem Solving**: Generating solutions to mathematical problems across various domains.

2. **Theorem Proving**: Assisting with formal theorem proving, particularly through the llemma_formal2formal component.

3. **Educational Assistance**: Explaining mathematical concepts and providing step-by-step solutions.

4. **Research Aid**: Supporting mathematical research by generating conjectures, lemmas, or exploring proof ideas.

5. **Code Generation**: Creating mathematical code in various programming and theorem-proving languages.

```mermaid
graph LR
    subgraph "Llemma_Models"
        llemma7b["llemma_7b"]
        llemma34b["llemma_34b"]
    end
    
    subgraph "Applications"
        app1["Problem Solving"]
        app2["Theorem Proving"]
        app3["Educational Aid"]
        app4["Research Support"]
        app5["Code Generation"]
    end
    
    llemma7b --> app1
    llemma7b --> app2
    llemma7b --> app3
    llemma7b --> app4
    llemma7b --> app5
    
    llemma34b --> app1
    llemma34b --> app2
    llemma34b --> app3
    llemma34b --> app4
    llemma34b --> app5
```

Sources: [README.md:7-19]()

## Related Systems and Components

The Llemma models are closely related to several other components in the math-lm repository:

1. **Training Data**: The models are trained on the [Proof-Pile-2 Dataset](#3), which includes mathematical content from various sources.

2. **Model Architecture**: Based on the GPT-NeoX architecture with specific adaptations for mathematical content. See [Model Architecture](#2.1) for details.

3. **Evaluation**: Performance is measured using customized benchmarks in the lm-evaluation-harness.

4. **Fine-tuning**: The models can be further specialized using the MetaMath approach in the finetunes submodule.

5. **Theorem Proving**: Formal mathematics capabilities are extended through the llemma_formal2formal submodule.

Sources: [README.md:21-28]()

## Citation

When using Llemma models in research, please cite the original paper:

```
@article{azerbayev2023llemma,
  title={Llemma: An Open Language Model For Mathematics}, 
  author={Azerbayev, Zhangir and Schoelkopf, Hailey and Paster, Keiran and Dos Santos, Marco and McAleer, Stephen and Jiang, Albert Q. and Deng, Jia and Biderman, Stella and Welleck, Sean},
  journal={arXiv preprint arXiv:2310.06786},
  year={2023}
}
```

Sources: [README.md:32-41]()

---

