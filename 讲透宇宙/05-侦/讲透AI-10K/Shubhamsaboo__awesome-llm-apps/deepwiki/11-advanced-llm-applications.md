<!-- source: DeepWiki mcp.deepwiki.com · repo Shubhamsaboo/awesome-llm-apps · page 11 Advanced LLM Applications · fetched 2026-11-19 -->

# Advanced LLM Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_arxiv_agent_memory/ai_arxiv_agent_memory.py](advanced_llm_apps/llm_apps_with_memory_tutorials/ai_arxiv_agent_memory/ai_arxiv_agent_memory.py)
- [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py](advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py)
- [advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py](advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py)
- [advanced_llm_apps/llm_apps_with_memory_tutorials/multi_llm_memory/multi_llm_memory.py](advanced_llm_apps/llm_apps_with_memory_tutorials/multi_llm_memory/multi_llm_memory.py)
- [advanced_llm_apps/multimodal_video_moment_finder/.gitignore](advanced_llm_apps/multimodal_video_moment_finder/.gitignore)
- [advanced_llm_apps/multimodal_video_moment_finder/README.md](advanced_llm_apps/multimodal_video_moment_finder/README.md)
- [advanced_llm_apps/multimodal_video_moment_finder/assets/architecture_diagram.png](advanced_llm_apps/multimodal_video_moment_finder/assets/architecture_diagram.png)
- [advanced_llm_apps/multimodal_video_moment_finder/assets/hero_banner.png](advanced_llm_apps/multimodal_video_moment_finder/assets/hero_banner.png)
- [advanced_llm_apps/multimodal_video_moment_finder/backend/requirements.txt](advanced_llm_apps/multimodal_video_moment_finder/backend/requirements.txt)
- [advanced_llm_apps/multimodal_video_moment_finder/backend/server.py](advanced_llm_apps/multimodal_video_moment_finder/backend/server.py)
- [advanced_llm_apps/multimodal_video_moment_finder/backend/video_store.py](advanced_llm_apps/multimodal_video_moment_finder/backend/video_store.py)
- [advanced_llm_apps/multimodal_video_moment_finder/frontend/.gitignore](advanced_llm_apps/multimodal_video_moment_finder/frontend/.gitignore)
- [advanced_llm_apps/multimodal_video_moment_finder/frontend/README.md](advanced_llm_apps/multimodal_video_moment_finder/frontend/README.md)
- [advanced_llm_apps/multimodal_video_moment_finder/frontend/app/favicon.ico](advanced_llm_apps/multimodal_video_moment_finder/frontend/app/favicon.ico)
- [advanced_llm_apps/multimodal_video_moment_finder/frontend/app/globals.css](advanced_llm_apps/multimodal_video_moment_finder/frontend/app/globals.css)
- [advanced_llm_apps/multimodal_video_moment_finder/frontend/app/layout.tsx](advanced_llm_apps/multimodal_video_moment_finder/frontend/app/layout.tsx)

</details>



This section covers sophisticated Large Language Model (LLM) application patterns that extend beyond simple prompt-response cycles or basic agents. These applications leverage persistent memory, multimodal inputs (images and video), and advanced optimization techniques to provide production-grade utility.

## LLM Apps with Memory

Memory-augmented applications solve the "statelessness" of LLMs by providing a persistent storage layer for user preferences, past interactions, and domain-specific knowledge. These apps primarily utilize the `Mem0` framework integrated with `Qdrant` as a vector database to store and retrieve relevant context based on user identity.

### Key Patterns
*   **User-Centric Storage**: Storing memories tied to a specific `user_id` [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:31-40]().
*   **Contextual Injection**: Searching memory for relevant past information before generating a response [advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:36-44]().
*   **Multi-Model Shared Memory**: Maintaining a consistent memory layer even when switching between different LLMs like GPT-4o and Claude 3.5 Sonnet [advanced_llm_apps/llm_apps_with_memory_tutorials/multi_llm_memory/multi_llm_memory.py:30-45]().

**Featured Tutorials:**
*   **AI Travel Agent**: Remembers user vacation preferences and past destinations [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:6-7]().
*   **arXiv Research Agent**: Uses `MultiOn` for web browsing and `Mem0` to remember a researcher's field of interest [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_arxiv_agent_memory/ai_arxiv_agent_memory.py:7-24]().

For implementation details, see **[LLM Apps with Memory](#11.1)**.

Sources: [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:1-102](), [advanced_llm_apps/llm_apps_with_memory_tutorials/multi_llm_memory/multi_llm_memory.py:1-94](), [advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:1-75](), [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_arxiv_agent_memory/ai_arxiv_agent_memory.py:1-65]()

---

## Multimodal and Optimization Tools

The repository includes cutting-edge multimodal applications that process video and images natively, as well as tools for optimizing LLM context and performance.

### Multimodal Video Moment Finder
This application allows users to search through video content using either text descriptions or image screenshots without requiring manual transcription or OCR [advanced_llm_apps/multimodal_video_moment_finder/README.md:7-9](). It uses `gemini-embedding-2-preview` to map both images and text into a shared vector space [advanced_llm_apps/multimodal_video_moment_finder/README.md:14-19]().

**System Architecture:**
The following diagram illustrates the data flow from video ingestion to multimodal retrieval.

**Multimodal Ingestion and Search Flow**
```mermaid
graph TD
    subgraph "Frontend (Next.js)"
        UI["page.tsx"] -- "POST /upload-video" --> API
        UI -- "POST /find-moment" --> API
    end

    subgraph "Backend (FastAPI)"
        API["server.py"] -- "calls" --> VS["VideoStore (video_store.py)"]
        VS -- "ffmpeg" --> Frames["Extracted Frames (1fps)"]
        VS -- "gemini-embedding-2" --> Embeds["Vector Embeddings"]
        Embeds -- "persist" --> DB[("ChromaDB")]
    end

    subgraph "Natural Language & Visual Space"
        UserQuery["Text: 'Person on stage'"] -- "Embed" --> QueryVec["Query Vector"]
        UserImg["Image Screenshot"] -- "Embed" --> QueryVec
        QueryVec -- "Cosine Similarity" --> DB
    end
```
Sources: [advanced_llm_apps/multimodal_video_moment_finder/README.md:11-29](), [advanced_llm_apps/multimodal_video_moment_finder/backend/server.py:52-125]()

### Optimization and Fine-Tuning
Beyond application logic, this section covers:
*   **Context Optimization**: Tools like `Headroom` for managing token limits.
*   **Fine-Tuning**: Tutorials for adapting models like Gemma 3 and Llama 3.2 to specific tasks.
*   **Critique Loops**: Implementing GPT/OSS loops where one model critiques and another improves the output.

For details, see **[Multimodal and Optimization Tools](#11.3)**.

---

## Chat-with-X Tutorials

A suite of specialized RAG (Retrieval-Augmented Generation) applications designed to interact with specific data sources. These tutorials demonstrate how to ingest, chunk, and query various document types.

| Application | Data Source | Key Technology |
| :--- | :--- | :--- |
| **Chat with PDF** | Local PDF files | Vector Embeddings |
| **Chat with YouTube** | Video Transcripts | YouTube Data API |
| **Chat with GitHub** | Source Code | Repository Crawling |
| **Chat with Gmail** | Email Threads | Google Workspace API |
| **Chat with Research** | Academic Papers | arXiv API / PDF parsing |

For details, see **[Chat-with-X Tutorials](#11.2)**.

---

## Code Entity Mapping

The following diagram maps the logical components of a memory-augmented application to the specific code entities used in the repository.

**Memory-Augmented Application Logic**
```mermaid
graph LR
    subgraph "Logic Layer"
        Config["config (dict)"] -- "initializes" --> MemObj["Memory.from_config()"]
        Prompt["full_prompt"] -- "includes" --> Context["relevant_memories"]
    end

    subgraph "Code Entities"
        MemObj -- "search()" --> SearchFunc["memory.search(query, user_id)"]
        MemObj -- "add()" --> AddFunc["memory.add(answer, user_id)"]
        SearchFunc -- "queries" --> Qdrant["qdrant (provider)"]
    end

    subgraph "User Interface"
        ST["Streamlit App"] -- "displays" --> History["st.session_state.messages"]
    end

    SearchFunc [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:70]
    AddFunc [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:98]
    Qdrant [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:19]
```
Sources: [advanced_llm_apps/llm_apps_with_memory_tutorials/ai_travel_agent_memory/travel_agent_memory.py:16-100](), [advanced_llm_apps/llm_apps_with_memory_tutorials/llm_app_personalized_memory/llm_app_memory.py:16-62]()

---

