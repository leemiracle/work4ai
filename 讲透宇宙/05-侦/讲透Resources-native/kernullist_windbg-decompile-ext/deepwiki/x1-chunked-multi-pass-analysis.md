<!-- source: DeepWiki mcp.deepwiki.com · repo kernullist/windbg-decompile-ext · extra page Chunked Multi-Pass Analysis · fetched 2026-11-16 -->

# Chunked Multi-Pass Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decomp.llm.json.example](decomp.llm.json.example)
- [src/extension/llm_chunk_prompt_facts.cpp](src/extension/llm_chunk_prompt_facts.cpp)
- [src/extension/llm_chunk_prompt_facts.h](src/extension/llm_chunk_prompt_facts.h)

</details>



## Purpose and Scope

When analyzing large or complex functions that exceed standard LLM context or token output limits, `windbg-decompile-ext` activates a chunked multi-pass analysis pipeline. This mechanism breaks down the control flow graph (CFG) of a function into overlapping basic block chunks, queries the LLM independently for each chunk, and synthesizes the results via a final merge pass. 

The implementation resides primarily in `src/extension/llm_chunk_prompt_facts.cpp` and `src/extension/llm_chunk_prompt_facts.h`, governed by thresholds defined in configuration files like `decomp.llm.json.example`.

Sources: `src/extension/llm_chunk_prompt_facts.h`, `src/extension/llm_chunk_prompt_facts.cpp`, `decomp.llm.json.example`

---

## Chunk Triggers and Configuration Limits

The extension decides whether to engage the chunked analyzer based on configuration options and function complexity metrics (instruction count and basic block count). 

Configuration parameters defined in `decomp.llm.json.example` dictate these boundaries:
- `force_chunked`: Explicit override to force chunking regardless of size [`decomp.llm.json.example:8-8`]().
- `chunk_trigger_instructions`: Instruction count threshold that triggers chunking [`decomp.llm.json.example:9-9`]().
- `chunk_trigger_blocks`: Basic block count threshold that triggers chunking [`decomp.llm.json.example:10-10`]().
- `chunk_block_limit`: Maximum number of basic blocks assigned to a single chunk plan [`decomp.llm.json.example:11-11`]().
- `chunk_count_limit`: Maximum number of chunks allowed per function [`decomp.llm.json.example:12-12`]().
- `chunk_completion_tokens` and `merge_completion_tokens`: Token allocation limits for per-chunk and merge completions [`decomp.llm.json.example:13-14`]().
- `kChunkOverlapBlocks`: Fixed overlap size (`2` blocks) between adjacent chunks to maintain context across boundaries [`src/extension/llm_chunk_prompt_facts.h:12-12`]().

Sources: `decomp.llm.json.example`, `src/extension/llm_chunk_prompt_facts.h`

---

## Chunk Planning and Data Flow

Before prompt generation, the analyzer partitions the function's basic blocks into a sequence of `ChunkPlan` objects. Each plan tracks its slot index, total chunks, and assigned block indices [`src/extension/llm_chunk_prompt_facts.h:22-28`]().

```mermaid
graph TD
    AnalyzeRequest["AnalyzeRequest"] --> CheckLimits{"Exceeds Triggers?"}
    CheckLimits -- Yes --> ChunkPlanner["Chunk Planner"]
    ChunkPlanner --> Plan1["ChunkPlan Slot 0"]
    ChunkPlanner --> Plan2["ChunkPlan Slot 1 (with kChunkOverlapBlocks)"]
    Plan1 --> BuildChunkFacts["BuildChunkFactsJson"]
    Plan2 --> BuildChunkFacts
    BuildChunkFacts --> LLMPerChunk["Per-Chunk LLM Prompt"]
    LLMPerChunk --> ChunkAnalysis["ChunkAnalysis Structs"]
    ChunkAnalysis --> MergePass["BuildMergeFactsJson"]
```
*Figure 1: Chunk Planning and Per-Chunk Data Flow (Code Entity Space)*

Sources: `src/extension/llm_chunk_prompt_facts.h`, `src/extension/llm_chunk_prompt_facts.cpp`

---

## Per-Chunk Prompt Construction

For each individual chunk plan, `BuildChunkFactsJson` builds a dedicated JSON payload containing serialized facts relevant to that subset of instructions and blocks [`src/extension/llm_chunk_prompt_facts.h:64-66`]().

Key helper functions involved in per-chunk preparation include:
- `CollectInstructionsForBlocks()`: Gathers all disassembly instructions corresponding to a set of block indices [`src/extension/llm_chunk_prompt_facts.cpp:61-92`]().
- `FindMiddleInterestingInstructionIndex()`: Locates focal points such as calls, conditional branches, or memory dereferences near the middle of a chunk window [`src/extension/llm_chunk_prompt_facts.cpp:94-131`]().
- `BuildInstructionWindowFromPointers()`: Generates limited instruction sliding windows using `kPromptInstructionWindowLimit` [`src/extension/llm_chunk_prompt_facts.cpp:133-197`]().
- `BuildChunkAnalyzerSkeletonPseudoC()`: Constructs a partial pseudo-C function shell (`_chunk`) to guide the LLM on state preservation and cross-chunk references [`src/extension/llm_chunk_prompt_facts.cpp:199-233`]().

Sources: `src/extension/llm_chunk_prompt_facts.h`, `src/extension/llm_chunk_prompt_facts.cpp`

---

## Merge Pass and Policy Enforcement

Once all individual chunks are processed into `ChunkAnalysis` results, the merge pass combines them into a cohesive final output [`src/extension/llm_chunk_prompt_facts.h:30-41`]().

```mermaid
graph TD
    ChunkAnalyses["std::vector<ChunkAnalysis>"] --> BuildMerge["BuildMergeFactsJson"]
    BuildMerge --> MergePrompt["Merge LLM Prompt"]
    MergePrompt --> MergeResponse["Synthesized Pseudo-C Output"]
    MergeResponse --> PostPolicy["BuildMergeOutputPostPolicy"]
    PostPolicy --> PolicyCheck["MergeOutputPostPolicy Validation"]
    PolicyCheck --> ApplyPolicy["ApplyMergeOutputPostPolicy"]
    ApplyPolicy --> FinalResponse["Final AnalyzeResponse"]
```
*Figure 2: Merge Pass Architecture and Policy Pipeline (Code Entity Space)*

### Merge Policies and Post-Processing

The merge pass enforces structural and confidence guarantees via policy structures defined in `src/extension/llm_chunk_prompt_facts.h`:
- `MergeConfidencePolicy`: Establishes a `RecommendedConfidenceCeiling` (e.g., `0.90`) along with `CeilingReasons` when coverage gaps or uncertainties exist [`src/extension/llm_chunk_prompt_facts.h:43-47`]().
- `MergeAcceptancePolicy`: Evaluates blocking issues, coverage statements, and evidence rewrites [`src/extension/llm_chunk_prompt_facts.h:49-55`]().
- `MergeOutputPostPolicy`: Combines confidence and acceptance policies to modulate the final response [`src/extension/llm_chunk_prompt_facts.h:57-62`]().
- `ApplyMergeOutputPostPolicy()`: Mutates the `AnalyzeResponse` to enforce policy ceilings and attach review requirements [`src/extension/llm_chunk_prompt_facts.h:78-80`]().
- Coverage tracking helpers (`BuildMergeCoveredBlockIndexSet`, `CountValidMergeCoveredBlocks`, `CountMergeUncoveredBlocks`) ensure that all basic blocks in the original request are properly accounted for across the chunk plans [`src/extension/llm_chunk_prompt_facts.cpp:20-60`]().

Sources: `src/extension/llm_chunk_prompt_facts.h`, `src/extension/llm_chunk_prompt_facts.cpp`

---

