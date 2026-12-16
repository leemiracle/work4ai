<!-- source: DeepWiki mcp.deepwiki.com · repo zjunlp/SkillX · page 4 Skill Refinement: Clustering, Merging, and Filtering · fetched 2026-11-22 -->

# Skill Refinement: Clustering, Merging, and Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [clustering/__init__.py](clustering/__init__.py)
- [filtering/__init__.py](filtering/__init__.py)

</details>



The **Skill Refinement** stage is the second pillar of the SkillX architecture. After the [Skill Extraction Pipeline](#3) transforms raw trajectories into structured skills, the refinement process ensures the resulting Skill Knowledge Base (KB) remains lightweight, high-quality, and free of redundancies [README.md:120-125](). 

This stage addresses the issue of "isolated learning," where agents might rediscover and extract similar behaviors multiple times across different tasks [README.md:94-97](). By clustering similar skills, merging them into comprehensive subroutines, and applying a rigorous two-stage quality filter, SkillX produces a "plug-and-play" library that is more robust than raw trajectories or abstract reflections [README.md:168-173]().

### Refinement Workflow

The refinement process follows a linear pipeline managed by modules in the `clustering/` and `filtering/` directories:

1.  **Clustering**: Grouping functionally similar skills using vector embeddings.
2.  **Merging**: Consolidating clusters into single, high-quality skills using an LLM.
3.  **Filtering**: Removing brittle, hallucinated, or non-portable skills through a two-stage validation process.

### Code Entity Map: Refinement Pipeline
The following diagram illustrates how the refinement modules interact to transform a raw `SkillLibrary` into a refined one.

```mermaid
graph TD
    subgraph "Natural Language Space (Embeddings)"
        A["SkillLibrary (Raw)"] --> B["EmbeddingService"]
        B --> C["DBSCANClustering"]
    end

    subgraph "Code Entity Space (Refinement Logic)"
        C -- "Clusters" --> D["SkillMerger"]
        D -- "Consolidated Skills" --> E["TwoStageFilterPipeline"]
        
        subgraph "filtering/pipeline.py"
            E --> F["GeneralFilter"]
            F --> G["ToolSchemaFilter"]
        end
    end

    G -- "Refined Skills" --> H["SkillLibrary (Final)"]

    %% Class References
    style B stroke-dasharray: 5 5
    style D stroke-width:2px
    style E stroke-width:2px
```
**Sources:** [clustering/__init__.py:3-11](), [filtering/__init__.py:3-11]()

---

### 4.1 Skill Clustering: Embeddings and DBSCAN
To handle redundancy, SkillX first identifies groups of similar skills. The `EmbeddingService` converts skill documentation and content into vector representations, which are then processed by the `DBSCANClustering` algorithm. This density-based approach allows the system to discover an arbitrary number of clusters without pre-defining the count, effectively grouping duplicate or near-duplicate extractions.

For details on the embedding models and clustering parameters, see **[Skill Clustering: Embeddings and DBSCAN](#4.1)**.

**Key Components:**
*   `EmbeddingService`: Manages vector generation (typically using `Qwen3-Embedding-8B`) [clustering/embedding.py]().
*   `DBSCANClustering`: Implements the clustering logic using cosine distance [clustering/dbscan.py]().

---

### 4.2 Skill Merging
Once clusters are identified, the `SkillMerger` uses LLM prompts to synthesize a single, optimized skill from each group. This process does more than just pick the "best" version; it consolidates different tool usage patterns and failure-handling logic found across the cluster members into a comprehensive functional or atomic skill.

For details on the merging prompts and the difference between functional and atomic merging, see **[Skill Merging](#4.2)**.

**Key Components:**
*   `SkillMerger`: The primary class responsible for cluster-wise consolidation [clustering/merger.py]().
*   `merge_clusters()`: The high-level method that iterates through detected groups to produce the refined skill set [clustering/merger.py]().

---

### 4.3 Two-Stage Skill Filtering
The final step in refinement is quality control. The `TwoStageFilterPipeline` ensures that only portable and valid skills enter the final KB. 

*   **Stage 1 (General Filter)**: Evaluates the skill for domain-specific hardcoding, improper imports, and general reusability.
*   **Stage 2 (Tool Schema Filter)**: Validates that the skill's code correctly interacts with the underlying tool schemas (e.g., correct parameter names and types).

For details on the filter criteria and skip flags, see **[Two-Stage Skill Filtering](#4.3)**.

**Key Components:**
*   `TwoStageFilterPipeline`: Orchestrates the sequence of filters [filtering/pipeline.py:4]().
*   `GeneralFilter` & `ToolSchemaFilter`: Individual validation logic for semantic and syntactic correctness [filtering/base.py:3]().

---

### System Interconnectivity
The refinement stage bridges the gap between the high-variance output of the `Extraction Pipeline` and the high-precision requirements of the `Inference` stage.

```mermaid
graph LR
    subgraph "extraction/"
        Ext["Skill Extraction"]
    end

    subgraph "Refinement (Current Module)"
        direction TB
        Clust["Clustering"]
        Merg["Merging"]
        Filt["Filtering"]
        Clust --> Merg --> Filt
    end

    subgraph "inference/"
        Retr["Skill Retrieval"]
    end

    Ext --> Clust
    Filt --> Retr
```
**Sources:** [README.md:112-131](), [clustering/__init__.py:1-11](), [filtering/__init__.py:1-11]()

---

