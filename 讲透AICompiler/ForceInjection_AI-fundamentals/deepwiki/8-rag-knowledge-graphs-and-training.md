<!-- source: DeepWiki mcp.deepwiki.com · repo ForceInjection/AI-fundamentals · page 8 RAG, Knowledge Graphs and Training · fetched 2026-11-17 -->

# RAG, Knowledge Graphs and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_hardware_architecture/nvidia/GPGPU_vs_NPU_大模型推理训练对比.md](01_hardware_architecture/nvidia/GPGPU_vs_NPU_大模型推理训练对比.md)
- [05_model_training_and_fine_tuning/README.md](05_model_training_and_fine_tuning/README.md)
- [05_model_training_and_fine_tuning/ai_ops_design/README.md](05_model_training_and_fine_tuning/ai_ops_design/README.md)
- [05_model_training_and_fine_tuning/ai_ops_design/aiops_post_training.md](05_model_training_and_fine_tuning/ai_ops_design/aiops_post_training.md)
- [05_model_training_and_fine_tuning/ai_ops_design/kubernetes_aiops_benchmark_generation_framework.md](05_model_training_and_fine_tuning/ai_ops_design/kubernetes_aiops_benchmark_generation_framework.md)
- [05_model_training_and_fine_tuning/sft_example/README.md](05_model_training_and_fine_tuning/sft_example/README.md)
- [05_model_training_and_fine_tuning/sft_example/train_qwen2.ipynb](05_model_training_and_fine_tuning/sft_example/train_qwen2.ipynb)
- [05_model_training_and_fine_tuning/sft_example/一文入门垂域模型SFT微调.md](05_model_training_and_fine_tuning/sft_example/一文入门垂域模型SFT微调.md)
- [07_rag_and_tools/README.md](07_rag_and_tools/README.md)
- [07_rag_and_tools/graph_rag/README.md](07_rag_and_tools/graph_rag/README.md)
- [07_rag_and_tools/graph_rag/graph_rag_learning_guide.md](07_rag_and_tools/graph_rag/graph_rag_learning_guide.md)
- [07_rag_and_tools/knowledge_graph/README.md](07_rag_and_tools/knowledge_graph/README.md)
- [07_rag_and_tools/knowledge_graph/neo4j_handson_guide.md](07_rag_and_tools/knowledge_graph/neo4j_handson_guide.md)
- [07_rag_and_tools/pdf_tools/README.md](07_rag_and_tools/pdf_tools/README.md)
- [07_rag_and_tools/pdf_tools/marker_zh_cn.md](07_rag_and_tools/pdf_tools/marker_zh_cn.md)
- [07_rag_and_tools/pdf_tools/markitdown/README.md](07_rag_and_tools/pdf_tools/markitdown/README.md)
- [07_rag_and_tools/rag_basics/README.md](07_rag_and_tools/rag_basics/README.md)
- [07_rag_and_tools/rag_basics/chinese_rag_embedding_model_selection.md](07_rag_and_tools/rag_basics/chinese_rag_embedding_model_selection.md)
- [07_rag_and_tools/rag_basics/rag_comparison.md](07_rag_and_tools/rag_basics/rag_comparison.md)
- [07_rag_and_tools/synergized_llms_kgs/README.md](07_rag_and_tools/synergized_llms_kgs/README.md)
- [07_rag_and_tools/synergized_llms_kgs/anti_fraud_design.md](07_rag_and_tools/synergized_llms_kgs/anti_fraud_design.md)
- [07_rag_and_tools/synergized_llms_kgs/demo/README.md](07_rag_and_tools/synergized_llms_kgs/demo/README.md)

</details>



This page provides a high-level overview of retrieval-augmented generation (RAG) tooling, knowledge graph integrations, document parsing engines, model fine-tuning (SFT), and reinforcement learning (RL) alignment [07_rag_and_tools/README.md:1-44, 05_model_training_and_fine_tuning/README.md:1-32](). For detailed guides, code implementations, and execution pipelines, refer to the child pages linked below.

---

## 8.1 RAG Basics, GraphRAG and PDF Tooling

Retrieval-augmented generation bridges the gap between static model weights and external, dynamic domain knowledge. Effective RAG requires robust token chunking, accurate embedding model selection, structured knowledge graph representations (GraphRAG), and high-fidelity document parsing [07_rag_and_tools/README.md:1-37](). 

The ecosystem covers dense/sparse embedding comparisons, Neo4j-backed graph traversal for multi-hop reasoning, an end-to-end anti-fraud LLM+KG demo, and containerized document ingestion tools [07_rag_and_tools/README.md:1-37]().

Title: "RAG and Knowledge Graphs Natural Language to Code Mapping"
```mermaid
graph TD
    A["UserQuery"] --> B["EmbeddingSelection" "07_rag_and_tools/rag_basics/chinese_rag_embedding_model_selection.md:1-35"]
    A --> C["GraphTraversal" "07_rag_and_tools/graph_rag/graph_rag_learning_guide.md:1-35"]
    B --> D["MilvusQdrantANN"]
    C --> E["Neo4jDB" "07_rag_and_tools/knowledge_graph/neo4j_handson_guide.md:1-50"]
    E --> F["AntiFraudServer" "07_rag_and_tools/synergized_llms_kgs/demo/README.md:54-68"]
```

For comprehensive implementation details, benchmark tables, and hands-on notebooks, see [RAG Basics, GraphRAG and PDF Tooling](#8.1).

Sources:
- `07_rag_and_tools/README.md:1-37`
- `07_rag_and_tools/rag_basics/chinese_rag_embedding_model_selection.md:1-35`
- `07_rag_and_tools/graph_rag/graph_rag_learning_guide.md:1-35`
- `07_rag_and_tools/knowledge_graph/neo4j_handson_guide.md:1-50`
- `07_rag_and_tools/synergized_llms_kgs/demo/README.md:54-68`

---

## 8.2 Training, SFT and RL Alignment

Open-source foundation models require domain-specific post-training, supervised fine-tuning (SFT), and reinforcement learning (RL) alignment to perform reliably in enterprise production environments [05_model_training_and_fine_tuning/README.md:1-31](). 

This domain spans method guides for adapting models to specialized workloads (such as AIOps and Kubernetes diagnosis), fully executable fine-tuning notebooks using parameter-efficient techniques (LoRA/QLoRA), and systems-level considerations for training-rollout alignment to prevent policy drift between inference engines and training frameworks [05_model_training_and_fine_tuning/README.md:1-31]().

Title: "Model Training and Alignment Natural Language to Code Mapping"
```mermaid
graph TD
    A["BaseModelSelection"] --> B["AIOpsPostTraining" "05_model_training_and_fine_tuning/ai_ops_design/README.md:1-20"]
    B --> C["SFTNotebook" "05_model_training_and_fine_tuning/sft_example/README.md:1-40"]
    C --> D["PEFTLoRAConfig" "05_model_training_and_fine_tuning/sft_example/一文入门垂域模型SFT微调.md:157-168"]
    D --> E["MilesTrainRolloutAlignment" "05_model_training_and_fine_tuning/README.md:29-32"]
```

For step-by-step code execution, benchmark generation frameworks, and numerical case studies, see [Training, SFT and RL Alignment](#8.2).

Sources:
- `05_model_training_and_fine_tuning/README.md:1-32`
- `05_model_training_and_fine_tuning/ai_ops_design/README.md:1-20`
- `05_model_training_and_fine_tuning/sft_example/README.md:1-40`
- `05_model_training_and_fine_tuning/sft_example/一文入门垂域模型SFT微调.md:157-168`

---

