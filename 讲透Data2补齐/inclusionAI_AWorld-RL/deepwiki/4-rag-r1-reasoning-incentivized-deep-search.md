<!-- source: DeepWiki mcp.deepwiki.com · repo inclusionAI/AWorld-RL · page 4 RAG-R1: Reasoning-Incentivized Deep Search · fetched 2026-11-22 -->

# RAG-R1: Reasoning-Incentivized Deep Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RAG-R1/README.md](RAG-R1/README.md)
- [RAG-R1/assets/RAG-R1.png](RAG-R1/assets/RAG-R1.png)
- [RAG-R1/data/SFT/SFT_train_data.json](RAG-R1/data/SFT/SFT_train_data.json)
- [RAG-R1/data/SFT/SFT_train_data_mq.json](RAG-R1/data/SFT/SFT_train_data_mq.json)
- [RAG-R1/requirements.txt](RAG-R1/requirements.txt)

</details>



**RAG-R1** is a specialized training framework designed to enhance the reasoning and search capabilities of Large Language Models (LLMs) through **Multi-Query Parallelism**. Unlike traditional RAG systems that often rely on a single, brittle retrieval step, RAG-R1 incentivizes the model to adaptively use internal knowledge and external search tools in a parallelized, multi-turn reasoning loop [RAG-R1/README.md:18-21]().

The framework integrates a tag-based reasoning protocol—utilizing `"]
        A["<answer> Final Result </answer>"]
    end

    subgraph "Code Entity Space (RAG-R1)"
        GM["generation_mq.py (LLMGenerationManager)"]
        RR["retrieval_request.py"]
        SR["start_retrieval.py (Flask Server)"]
        FI["FAISS Index (BGE Embeddings)"]
    end

    Q --> GM
    GM --> T
    T -- "Missing Knowledge" --> RR
    RR -- "POST /search" --> SR
    SR -- "Vector Search" --> FI
    FI -- "Documents" --> SR
    SR -- "<information>" --> GM
    GM --> A
```

**Sources:** [RAG-R1/README.md:69-75](), [RAG-R1/data/SFT/SFT_train_data_mq.json:3-15](), [RAG-R1/requirements.txt:18-21]()

---

