<!-- source: DeepWiki mcp.deepwiki.com · repo HandsOnLLM/Hands-On-Large-Language-Models · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [bonus/README.md](bonus/README.md)
- [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb](chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb)
- [chapter08/Chapter 8 - Semantic Search.ipynb](chapter08/Chapter 8 - Semantic Search.ipynb)
- [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb](chapter10/Chapter 10 - Creating Text Embedding Models.ipynb)
- [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb](chapter11/Chapter 11 - Fine-Tuning BERT.ipynb)
- [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb](chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb)
- [images/bonus_overview.png](images/bonus_overview.png)
- [requirements.txt](requirements.txt)
- [requirements_min.txt](requirements_min.txt)

</details>



This glossary provides technical definitions and code references for the core concepts, model architectures, and training methodologies implemented in the [Hands-On Large Language Models](https://github.com/HandsOnLLM/Hands-On-Large-Language-Models) repository. It serves as a bridge between the mathematical theory of Large Language Models and their practical implementation using libraries such as `transformers`, `sentence-transformers`, and `trl`.

## 1. Tokenization and Embeddings

Concepts related to how text is transformed into numerical formats that neural networks can process.

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Token** | The basic unit of text processed by an LLM, which can be a word, subword, or character. | [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:62-63]() |
| **Vocabulary** | The fixed set of unique tokens a model was trained to recognize. | [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:161-163]() |
| **Embedding** | A high-dimensional vector representation of a token or sequence that captures semantic meaning. | [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:10-11]() |
| **Contextualized Embedding** | Embeddings where the vector for a token changes based on surrounding words (e.g., BERT outputs). | [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:62-63]() |
| **Pooling** | The process of collapsing multiple token embeddings into a single vector (e.g., Mean Pooling). | [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:187-188]() |

**Sources:** [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:1-200](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:180-200]()

## 2. Model Architectures and Components

This section defines the structural elements of the Transformer models used throughout the codebase.

### Transformer Logic Flow: Text to Hidden States
The following diagram illustrates the data flow from raw text input to the final hidden states using `transformers` library components.

**Diagram: Input Processing Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        InputText["Raw Text String"]
    end

    subgraph "Code Entity Space"
        Tokenizer["AutoTokenizer.from_pretrained()"]
        Model["AutoModel.from_pretrained()"]
        EmbedLayer["model.get_input_embeddings()"]
        HiddenStates["last_hidden_state"]
    end

    InputText --> Tokenizer
    Tokenizer -->|"input_ids"| EmbedLayer
    EmbedLayer -->|"token_embeddings"| Model
    Model --> HiddenStates
```
**Sources:** [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:60-63](), [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:1-50]()

### Key Architectural Terms
*   **Attention Head**: A component of the Multi-Head Attention mechanism that allows the model to focus on different parts of the input sequence simultaneously [chapter03/Chapter 3 - Looking Inside LLMs.ipynb:34-35]().
*   **Causal LM**: A generative model (like Phi-3) that predicts the next token based only on previous tokens [chapter01/Chapter 1 - Introduction to Language Models.ipynb:32-33]().
*   **Representation Model**: An encoder-only model (like BERT or RoBERTa) used for extracting semantic features rather than generating text [chapter11/Chapter 11 - Fine-Tuning BERT.ipynb:9-10]().

## 3. Training and Fine-tuning Techniques

The codebase focuses on efficient adaptation of pre-trained models.

*   **SFT (Supervised Fine-Tuning)**: The first stage of instruction tuning where a model is trained on prompt-response pairs [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:59-60]().
*   **QLoRA (Quantized LoRA)**: An efficient fine-tuning technique using 4-bit quantization via `bitsandbytes` and Low-Rank Adapters via `peft` [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:43-50]().
*   **DPO (Direct Preference Optimization)**: A technique to align LLMs with human preferences without the complexity of RLHF [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:43-45]().
*   **MNR Loss (Multiple Negatives Ranking Loss)**: A loss function used in `sentence-transformers` for training embedding models with only positive pairs [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:41-43]().

**Sources:** [chapter12/Chapter 12 - Fine-tuning Generation Models.ipynb:40-60](), [chapter10/Chapter 10 - Creating Text Embedding Models.ipynb:40-52]()

## 4. Retrieval and Search (RAG)

Concepts used in Chapter 8 for building Retrieval-Augmented Generation systems.

### RAG System Architecture
This diagram maps the RAG workflow to the specific classes and libraries used in the `Chapter 8` implementation.

**Diagram: RAG Data Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserQuery["User Question"]
        Context["Retrieved Documents"]
    end

    subgraph "Code Entity Space"
        VectorDB["faiss.IndexFlatL2"]
        Retriever["langchain_community.vectorstores.FAISS"]
        Embedder["cohere.Client.embed"]
        LLM["llama_cpp.Llama"]
    end

    UserQuery --> Embedder
    Embedder -->|"query_vector"| VectorDB
    VectorDB --> Retriever
    Retriever --> Context
    Context --> LLM
    UserQuery --> LLM
    LLM -->|"Final Answer"| Output["Response"]
```
**Sources:** [chapter08/Chapter 8 - Semantic Search.ipynb:48-54](), [chapter08/Chapter 8 - Semantic Search.ipynb:82-90](), [chapter08/Chapter 8 - Semantic Search.ipynb:163-170]()

### Retrieval Terms
*   **Dense Retrieval**: Using vector embeddings and similarity metrics (like Cosine Similarity) to find relevant documents [chapter08/Chapter 8 - Semantic Search.ipynb:62-63]().
*   **BM25**: A lexical search algorithm that ranks documents based on the appearance of query terms [chapter08/Chapter 8 - Semantic Search.ipynb:50-51]().
*   **Reranking**: A second-stage retrieval process where a more powerful model (e.g., Cohere Rerank) scores the top-K results from the first stage [chapter08/Chapter 8 - Semantic Search.ipynb:50-51]().

## 5. Abbreviations and Jargon

| Abbreviation | Full Term | Context |
| :--- | :--- | :--- |
| **BPE** | Byte Pair Encoding | A subword tokenization method used by GPT models [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:33-34](). |
| **PEFT** | Parameter-Efficient Fine-Tuning | Methods to tune models by updating only a small subset of parameters [requirements.txt:40-40](). |
| **TRL** | Transformer Reinforcement Learning | The library used for SFT and DPO training [requirements.txt:39-39](). |
| **MTEB** | Massive Text Embedding Benchmark | The standard evaluation suite for embedding models [requirements.txt:43-43](). |
| **FAISS** | Facebook AI Similarity Search | A library for efficient similarity search and clustering of dense vectors [requirements.txt:27-27](). |

**Sources:** [requirements.txt:1-44](), [chapter02/Chapter 2 - Tokens and Token Embeddings.ipynb:30-40]()