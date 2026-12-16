<!-- source: DeepWiki mcp.deepwiki.com · repo HandsOnLLM/Hands-On-Large-Language-Models · page 3 Foundational Concepts · fetched 2026-11-19 -->

# Foundational Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter01/Chapter 1 - Introduction to Language Models.ipynb](chapter01/Chapter 1 - Introduction to Language Models.ipynb)
- [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb](chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb)
- [chapter03/Chapter 3 - Looking Inside LLMs.ipynb](chapter03/Chapter 3 - Looking Inside LLMs.ipynb)

</details>



This page provides a high-level overview of the core concepts that form the foundation of Large Language Models (LLMs). These concepts are the essential building blocks for understanding how LLMs process information and how to interact with them programmatically.

For detailed implementation and in-depth technical explanations, refer to the child pages:
- **[Introduction to Language Models](#3.1)** — Basic concepts, loading models, and the Hugging Face pipeline.
- **[Tokens and Embeddings](#3.2)** — Text representation, tokenization algorithms, and vector spaces.
- **[Transformer Architecture](#3.3)** — Internal mechanics, attention heads, and hidden states.

## Core LLM Framework

The transition from raw text to model-generated output involves several distinct stages, moving from the "Natural Language Space" into the "Code Entity Space" where models operate on numerical tensors.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        RawText["Raw Text (String)"]
        OutputText["Generated Text (String)"]
    end
    
    subgraph "Code Entity Space (transformers library)"
        Tokenizer["AutoTokenizer.from_pretrained()"]
        Model["AutoModelForCausalLM.from_pretrained()"]
        Pipe["pipeline('text-generation')"]
        
        InputIDs["input_ids (Tensor)"]
        Logits["logits / hidden_states"]
    end
    
    RawText --> Tokenizer
    Tokenizer --> InputIDs
    InputIDs --> Model
    Model --> Logits
    Logits --> OutputText
    
    RawText -.-> Pipe
    Pipe -.-> OutputText
```
Sources: [chapter01/Chapter 1 - Introduction to Language Models.ipynb:78-118](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:60-63]()

## Language Model Paradigms

The codebase categorizes models based on their primary architectural orientation and intended use case. For a deep dive into these differences, see **[Introduction to Language Models](#3.1)**.

| Paradigm | Architecture | Primary Use Cases | Key Class Example |
| :--- | :--- | :--- | :--- |
| **Representation** | Encoder-only (BERT, RoBERTa) | Classification, Semantic Search, Clustering | `SentenceTransformer` |
| **Generation** | Decoder-only (GPT, Phi-3) | Chat, Reasoning, Text Completion | `AutoModelForCausalLM` |
| **Translation** | Encoder-Decoder (T5, BART) | Summarization, Translation | `AutoModelForSeq2SeqLM` |

Sources: [chapter01/Chapter 1 - Introduction to Language Models.ipynb:81-87](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:50-51]()

## From Code to Execution: The Load-Wrap-Execute Pattern

The repository consistently follows a specific pattern for running inference with models like `microsoft/Phi-3-mini-4k-instruct`. This bridges the gap between raw model weights and interactive applications.

```mermaid
flowchart LR
    subgraph "1. Load (Code Entities)"
        AM["AutoModelForCausalLM"]
        AT["AutoTokenizer"]
    end
    
    subgraph "2. Wrap (Abstraction)"
        P["pipeline()"]
    end
    
    subgraph "3. Execute (Logic)"
        M["messages = [{'role': 'user', ...}]"]
        G["generator(messages)"]
    end
    
    AM & AT --> P
    P --> G
    M --> G
```

### Implementation Example
The initialization of a generation pipeline involves configuring parameters such as `device_map` for GPU utilization and `max_new_tokens` for output control.

```python
# Load & Wrap
model = AutoModelForCausalLM.from_pretrained("microsoft/Phi-3-mini-4k-instruct", device_map="cuda")
tokenizer = AutoTokenizer.from_pretrained("microsoft/Phi-3-mini-4k-instruct")
generator = pipeline("text-generation", model=model, tokenizer=tokenizer)

# Execute
output = generator([{"role": "user", "content": "..."}])
```
Sources: [chapter01/Chapter 1 - Introduction to Language Models.ipynb:81-118](), [chapter01/Chapter 1 - Introduction to Language Models.ipynb:145-152]()

## Tokens and Embeddings

Before a Transformer can process text, the text must be converted into a numerical format. This is a two-step process:
1. **Tokenization**: Breaking text into discrete units (tokens) and mapping them to integer IDs.
2. **Embedding**: Mapping those integer IDs to high-dimensional vectors that capture semantic meaning.

For details on algorithms like BPE and WordPiece, see **[Tokens and Embeddings](#3.2)**.

Sources: [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:9-10](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:60-63]()

## Transformer Architecture

The Transformer is the underlying engine for all models in this repository. It utilizes a "Self-Attention" mechanism to allow tokens to "attend" to other tokens in a sequence, building a contextual understanding.

| Component | Role | Code Visibility |
| :--- | :--- | :--- |
| **Attention Heads** | Determine token relationships | Found in `hidden_states` / attention maps |
| **Feed-Forward Layers** | Transform token representations | Internal layers of `AutoModel` |
| **KV Cache** | Optimizes generation speed | Used during `model.generate()` |

For a dive into the internal layers and attention mechanisms, see **[Transformer Architecture](#3.3)**.

Sources: [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:9-10](), [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:59-60]()

---

