<!-- source: DeepWiki mcp.deepwiki.com · repo ShishirPatil/gorilla · page 4 RAFT Dataset Generation · fetched 2026-11-19 -->

# RAFT Dataset Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [raft/.gitignore](raft/.gitignore)
- [raft/README.md](raft/README.md)
- [raft/azure-ai-studio-ft/howto.md](raft/azure-ai-studio-ft/howto.md)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-01.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-01.png)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-02.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-02.png)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-03.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-03.png)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-04.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-04.png)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-05.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-05.png)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-06.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-06.png)
- [raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-07.png](raft/azure-ai-studio-ft/images/azure-ai-studio-finetuning-07.png)
- [raft/checkpointing.py](raft/checkpointing.py)
- [raft/client_utils.py](raft/client_utils.py)
- [raft/env_config.py](raft/env_config.py)
- [raft/eval.py](raft/eval.py)
- [raft/format.py](raft/format.py)
- [raft/logconf.py](raft/logconf.py)
- [raft/raft.py](raft/raft.py)
- [raft/raft_local.py](raft/raft_local.py)
- [raft/requirements.txt](raft/requirements.txt)
- [raft/sample_data/UC_Berkeley_short.pdf](raft/sample_data/UC_Berkeley_short.pdf)
- [raft/tests/test_format.py](raft/tests/test_format.py)

</details>



RAFT (Retrieval-Augmented Fine-tuning) is a system for generating synthetic question-answer datasets to improve LLM performance on domain-specific RAG tasks. The system takes input documents, chunks them appropriately, and uses LLMs to generate synthetic question-answer pairs with distractor documents to create training data for fine-tuning models.

For detailed information on the processing pipeline, see [RAFT Pipeline and Configuration](#4.1). For information on fine-tuning and deployment, see [RAFT Fine-Tuning and Deployment](#4.2).

## System Architecture

The RAFT system follows a pipeline architecture that processes documents through chunking, question generation, answer generation, and dataset formatting stages.

### RAFT Processing Pipeline

```mermaid
graph TB
    subgraph "Input Processing"
        InputDocs["Input Documents<br/>(PDF, JSON, TXT, API)"]
        Chunker["get_chunks()<br/>raft.py:71"]
        ChunkStore["chunks: list[str]"]
    end
    
    subgraph "Generation Pipeline"
        QGenAPI["generate_chunk_instructions()<br/>raft.py:149"]
        QGenGeneral["generate_instructions_gen()<br/>raft.py:203"]
        AGen["generate_label()<br/>raft.py:293"]
        TripletGen["generate_question_cot_answer()<br/>raft.py:320"]
    end
    
    subgraph "Orchestration"
        StageGen["stage_generate()<br/>raft.py:489"]
        Checkpointing["Checkpointing<br/>checkpointing.py"]
        ThreadPool["ThreadPoolExecutor<br/>raft.py:531"]
    end
    
    subgraph "Output Processing"
        DatasetConv["DatasetConverter<br/>format.py:60"]
        OutputFormats["Output Formats<br/>(HF, completion, chat, eval)"]
    end
    
    InputDocs --> Chunker
    Chunker --> ChunkStore
    ChunkStore --> QGenAPI
    ChunkStore --> QGenGeneral
    QGenAPI --> AGen
    QGenGeneral --> AGen
    AGen --> TripletGen
    TripletGen --> StageGen
    StageGen --> Checkpointing
    StageGen --> ThreadPool
    StageGen --> DatasetConv
    DatasetConv --> OutputFormats
```

Sources: [raft/raft.py:71-114](), [raft/raft.py:489-602](), [raft/format.py:60-90]()

### Core Components and Data Flow

```mermaid
graph LR
    subgraph "Document Processing"
        get_chunks["get_chunks()"]
        SemanticChunker["SemanticChunker<br/>langchain_experimental"]
        PyPDF2["PyPDF2<br/>raft.py:129"]
    end
    
    subgraph "LLM Integration"
        ChatCompleter["ChatCompleter<br/>client_utils.py:150"]
        build_openai_client["build_openai_client()<br/>client_utils.py:16"]
        UsageStats["UsageStats<br/>client_utils.py:96"]
    end
    
    subgraph "Question Generation"
        build_qa_messages["build_qa_messages<br/>raft.py:171"]
        generate_instructions_gen["generate_instructions_gen()"]
        generate_chunk_instructions["generate_chunk_instructions()"]
    end
    
    subgraph "Dataset Creation"
        generate_question_cot_answer["generate_question_cot_answer()"]
        Dataset["HuggingFace Dataset"]
        DatasetConverter["DatasetConverter"]
    end
    
    get_chunks --> SemanticChunker
    get_chunks --> PyPDF2
    build_openai_client --> ChatCompleter
    ChatCompleter --> UsageStats
    ChatCompleter --> generate_instructions_gen
    ChatCompleter --> generate_chunk_instructions
    build_qa_messages --> generate_instructions_gen
    generate_instructions_gen --> generate_question_cot_answer
    generate_chunk_instructions --> generate_question_cot_answer
    generate_question_cot_answer --> Dataset
    Dataset --> DatasetConverter
```

Sources: [raft/raft.py:71-147](), [raft/client_utils.py:150-156](), [raft/raft.py:171-201](), [raft/format.py:42-90]()

## Document Processing

The `get_chunks()` function handles different document types (`pdf`, `json`, `txt`, `api`) with appropriate chunking strategies. For text-heavy documents, it utilizes the `SemanticChunker` from `langchain_experimental` to ensure chunks are split by semantic meaning rather than arbitrary token counts [raft/raft.py:144-145]().

For details on chunking configuration and API document schema, see [RAFT Pipeline and Configuration](#4.1).

Sources: [raft/raft.py:71-147](), [raft/raft.py:86-94]()

## Question and Answer Generation

### Generation Logic
The system generates `x` questions per chunk using a completion model (defaulting to GPT-4) [raft/raft.py:61](). It uses different prompt templates depending on the `system-prompt-key` (either `gpt` or `llama`) to optimize for the target model's instruction-following style [raft/raft.py:171-201]().

Answers are generated with a Chain-of-Thought (CoT) approach via `generate_label()`, ensuring the model provides reasoning before the final answer [raft/raft.py:293-318]().

### Triplet Construction
Each data point is a `{Q, A, D}` triplet. The system injects `distractors` (irrelevant chunks) alongside the "oracle" chunk (the chunk containing the answer) [raft/raft.py:346-375](). The probability of including the oracle chunk is controlled by the `--p` parameter [raft/raft.py:55]().

Sources: [raft/raft.py:171-201](), [raft/raft.py:293-318](), [raft/raft.py:346-375]()

## Orchestration and Performance

The process is orchestrated by `stage_generate()`, which uses a `ThreadPoolExecutor` for parallel processing across document chunks [raft/raft.py:531-532](). 

### Fault Tolerance
A checkpointing system ensures that generation can be resumed if interrupted. The `@checkpointed` decorator in `raft.py` wraps critical generation steps, saving intermediate results to disk [raft/raft.py:502-510]().

For a deep dive into the orchestration logic, see [RAFT Pipeline and Configuration](#4.1).

Sources: [raft/raft.py:489-602](), [raft/checkpointing.py:66-77]()

## Output Formatting and Fine-Tuning

### Format Conversion
The `DatasetConverter` class in `format.py` allows converting the raw HuggingFace dataset into formats suitable for specific fine-tuning tasks, such as OpenAI Chat or Completion formats [raft/format.py:60-78]().

### Fine-Tuning Workflow
Once generated, these datasets are typically used to fine-tune models like Llama-2 or Llama-3. The codebase provides guidance for executing this on Azure AI Studio, including environment variable configurations for different endpoints [raft/azure-ai-studio-ft/howto.md:1-76]().

For detailed fine-tuning steps and deployment guides, see [RAFT Fine-Tuning and Deployment](#4.2).

Sources: [raft/format.py:60-90](), [raft/azure-ai-studio-ft/howto.md:1-76]()

## Local Execution Variant

For users without access to OpenAI/Azure APIs, `raft_local.py` provides a variant that uses local HuggingFace models (e.g., `t5-small` for question generation and `roberta-base-squad2` for answer labeling) [raft/raft_local.py:87-122]().

Sources: [raft/raft_local.py:87-122]()

---

