<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/LLMxMapReduce · page 6 Processing Modules · fetched 2026-11-22 -->

# Processing Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/evaluation/agents/judge.py](LLMxMapReduce_V2/evaluation/agents/judge.py)
- [LLMxMapReduce_V2/scripts/pipeline_start.sh](LLMxMapReduce_V2/scripts/pipeline_start.sh)
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py](LLMxMapReduce_V2/src/decode/decode_pipeline.py)
- [LLMxMapReduce_V2/src/decode/figure_module.py](LLMxMapReduce_V2/src/decode/figure_module.py)
- [LLMxMapReduce_V2/src/decode/orchestra_module.py](LLMxMapReduce_V2/src/decode/orchestra_module.py)
- [LLMxMapReduce_V2/src/encode/encode_pipeline.py](LLMxMapReduce_V2/src/encode/encode_pipeline.py)
- [LLMxMapReduce_V2/src/exceptions.py](LLMxMapReduce_V2/src/exceptions.py)
- [LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py](LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py)

</details>



Processing modules are specialized components that perform specific transformation tasks within the LLMxMapReduce V2 pipeline. Each module encapsulates a discrete processing step, interacting with LLMs through standardized interfaces to transform data from one representation to another. These modules are the atomic units of computation in the Hidden and Decode pipeline stages.

This page documents the architecture pattern used by all processing modules and provides detailed information about the major module implementations. For information about the overall pipeline architecture, see [Architecture](#3). For details about the data structures these modules operate on, see [Data Structures](#5).

## Module Architecture Pattern

All processing modules in the system follow a two-level architecture pattern consisting of a `Module` class that orchestrates processing logic and one or more `Neuron` classes that handle direct LLM interactions.

```mermaid
graph TB
    subgraph ModulePattern["Module/Neuron Pattern"]
        ModuleBase["Module (Base Class)<br/>src/base_method/module.py"]
        NeuronBase["Neuron (Base Class)<br/>src/base_method/module.py"]
        
        ModuleBase -->|"contains"| NeuronBase
    end
    
    subgraph ConcreteImplementations["Concrete Implementations"]
        GroupModule["GroupModule<br/>src/hidden/basic_modules/group_module.py"]
        GroupNeuron["GroupNeuron<br/>src/hidden/basic_modules/group_module.py"]
        
        OrchestraModule["OrchestraModule<br/>src/decode/orchestra_module.py"]
        OrchestraNeuron["OrchestraNeuron<br/>src/decode/orchestra_module.py"]
        PolishNeuron["PolishNeuron<br/>src/decode/orchestra_module.py"]
        
        FigureModule["FigureModule<br/>src/decode/figure_module.py"]
        FigureNeuron["FigureNeuron<br/>src/decode/figure_module.py"]
    end
    
    subgraph Dependencies["Module Dependencies"]
        RequestWrapper["RequestWrapper<br/>request module"]
        PromptSystem["Prompt Templates<br/>src/prompts/"]
        DataStructures["Survey, Digest, ContentNode<br/>src/data_structure/"]
        Exceptions["Custom Exceptions<br/>src/exceptions.py"]
    end
    
    ModuleBase -.extends.-> GroupModule
    ModuleBase -.extends.-> OrchestraModule
    ModuleBase -.extends.-> FigureModule
    
    NeuronBase -.extends.-> GroupNeuron
    NeuronBase -.extends.-> OrchestraNeuron
    NeuronBase -.extends.-> PolishNeuron
    NeuronBase -.extends.-> FigureNeuron
    
    GroupModule -->|"instantiates"| GroupNeuron
    OrchestraModule -->|"instantiates"| OrchestraNeuron
    OrchestraModule -->|"instantiates"| PolishNeuron
    FigureModule -->|"instantiates"| FigureNeuron
    
    GroupNeuron --> RequestWrapper
    OrchestraNeuron --> RequestWrapper
    PolishNeuron --> RequestWrapper
    FigureNeuron --> RequestWrapper
    
    GroupNeuron --> PromptSystem
    OrchestraNeuron --> PromptSystem
    PolishNeuron --> PromptSystem
    FigureNeuron --> PromptSystem
    
    GroupModule --> DataStructures
    OrchestraModule --> DataStructures
    FigureModule --> DataStructures
    
    GroupNeuron --> Exceptions
    OrchestraNeuron --> Exceptions
    FigureNeuron --> Exceptions
```

**Sources:** 
- LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py
- LLMxMapReduce_V2/src/decode/orchestra_module.py
- LLMxMapReduce_V2/src/decode/figure_module.py

### Module Class Responsibilities

The `Module` class serves as the orchestration layer with these responsibilities:

- **Configuration Management**: Initialize module parameters from configuration dictionaries
- **Neuron Instantiation**: Create and manage one or more neuron instances
- **Data Transformation**: Implement the `forward()` method to process input data
- **Error Recovery**: Handle failures and coordinate retry logic

### Neuron Class Responsibilities

The `Neuron` class handles direct LLM interaction with these responsibilities:

- **Request Pool Management**: Initialize `RequestWrapper` with model configuration
- **Prompt Formatting**: Format prompts using templates from the prompt system
- **LLM Communication**: Execute completion requests through the request pool
- **Retry Decoration**: Apply `@retry` decorators for automatic retry on specific exceptions

### Retry and Error Handling

All neuron implementations use the `tenacity` library for declarative retry logic. The standard pattern retries up to 5-10 times on specific exception types:

| Exception Type | Description | Source |
|----------------|-------------|--------|
| `BibkeyNotFoundError` | LLM hallucinated non-existent citation keys | [src/exceptions.py:2-5]() |
| `StructureNotCorrespondingError` | Output structure doesn't match expected format | [src/exceptions.py:7-8]() |
| `MdNotFoundError` | Required markdown code block not found in output | [src/exceptions.py:13-17]() |
| `GroupEmptyError` | Paper grouping resulted in empty groups | [src/exceptions.py:10-11]() |
| `ValueError` | Generic value validation failures | Built-in Python exception |

**Sources:**
- LLMxMapReduce_V2/src/exceptions.py
- LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:1-20
- LLMxMapReduce_V2/src/decode/orchestra_module.py:1-20

## Module Pipeline Integration

Processing modules are integrated into the pipeline at specific stages. The following diagram shows the complete module execution flow from data loading through final output:

```mermaid
graph TB
    subgraph EncodePipeline["Encode Pipeline<br/>src/encode/encode_pipeline.py"]
        LoadNode["load_survey()<br/>Load JSONL data"]
        UnpackNode["unpack()<br/>Extract Survey objects"]
    end
    
    subgraph HiddenPipeline["Hidden Pipeline<br/>(Convolutional Layers)"]
        GroupModule["GroupModule<br/>src/hidden/basic_modules/group_module.py<br/>Paper grouping & digest initialization"]
        SkeletonModules["Skeleton Modules<br/>(Not in provided files)<br/>Outline generation & refinement"]
        DigestModules["Digest Modules<br/>(Not in provided files)<br/>Paper summarization"]
    end
    
    subgraph DecodePipeline["Decode Pipeline<br/>src/decode/decode_pipeline.py"]
        RegisterNode["register_survey()<br/>Initialize ContentNode tree"]
        UnpackSurvey["unpack_survey()<br/>Yield leaf sections"]
        OrchestraModule["OrchestraModule<br/>src/decode/orchestra_module.py<br/>Content generation & polishing"]
        AssembleNode["assemble_survey()<br/>Collect completed sections"]
        CiteNode["change_bibkey_to_index()<br/>Convert bibkeys to indices"]
        FigureModule["FigureModule<br/>src/decode/figure_module.py<br/>Chart generation & embedding"]
        SaveNode["save_survey()<br/>Write to output JSONL"]
    end
    
    LoadNode --> UnpackNode
    UnpackNode --> GroupModule
    GroupModule --> SkeletonModules
    SkeletonModules --> DigestModules
    DigestModules --> RegisterNode
    RegisterNode --> UnpackSurvey
    UnpackSurvey --> OrchestraModule
    OrchestraModule --> AssembleNode
    AssembleNode --> CiteNode
    CiteNode --> FigureModule
    FigureModule --> SaveNode
    
    style GroupModule fill:#e8f5e9
    style OrchestraModule fill:#e8f5e9
    style FigureModule fill:#e8f5e9
```

**Sources:**
- LLMxMapReduce_V2/src/encode/encode_pipeline.py
- LLMxMapReduce_V2/src/decode/decode_pipeline.py
- LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py
- LLMxMapReduce_V2/src/decode/orchestra_module.py
- LLMxMapReduce_V2/src/decode/figure_module.py

### Module Execution Context

Modules execute within a concurrent processing environment managed by the `async_d` library:

- **Encode Stage**: Sequential processing with configurable worker count
- **Hidden Stage**: Module-dependent concurrency (varies by implementation)
- **Decode Stage**: High concurrency (worker_num × 10) for parallel content generation

The decode pipeline uses a producer-consumer pattern where `_get_data_from_registered_survey()` continuously unpacks content nodes and feeds them to the orchestra module for parallel processing [src/decode/decode_pipeline.py:79-89]().

**Sources:**
- LLMxMapReduce_V2/src/encode/encode_pipeline.py:14-36
- LLMxMapReduce_V2/src/decode/decode_pipeline.py:20-71

## Module Configuration

Processing modules are configured through `model_config.json`, which specifies the LLM model and inference type for each neuron. Example configuration structure:

```json
{
  "hidden": {
    "group": {
      "neuron": {
        "model": "gemini-2.0-flash-thinking-exp-01-21",
        "infer_type": "google"
      }
    }
  },
  "decode": {
    "orchestra": {
      "model": "gemini-2.0-flash-thinking-exp-01-21",
      "infer_type": "google"
    },
    "polish": {
      "model": "o3-mini",
      "infer_type": "openai"
    },
    "chart": {
      "model": "gemini-2.0-flash-thinking-exp-01-21",
      "infer_type": "google"
    }
  }
}
```

The configuration allows different models for different operations—for example, using OpenAI's `o3-mini` for polishing while using Google's Gemini for other operations.

**Sources:**
- LLMxMapReduce_V2/scripts/pipeline_start.sh:13
- High-level system diagrams (Diagram 2 and 4)

## Module Data Flow Patterns

The following diagram illustrates how data flows through modules and transforms between different data structure types:

```mermaid
graph LR
    subgraph Input["Input Data"]
        JSONLInput["JSONL File<br/>{survey data}"]
    end
    
    subgraph EncodeStage["Encode Stage"]
        SurveyObj["Survey Object<br/>src/data_structure/survey.py"]
    end
    
    subgraph HiddenStage["Hidden Stage"]
        PaperGroups["Paper Groups<br/>List[List[Paper]]"]
        DigestObjs["Digest Objects<br/>src/data_structure/digest.py"]
        OutlineTree["DigestNode Tree<br/>Hierarchical outline"]
    end
    
    subgraph DecodeStage["Decode Stage"]
        ContentTree["ContentNode Tree<br/>src/data_structure/content.py"]
        FilledContent["Filled Content<br/>w/ citations & figures"]
    end
    
    subgraph Output["Output Data"]
        JSONLOutput["JSONL File<br/>{completed survey}"]
    end
    
    JSONLInput -->|"EncodePipeline"| SurveyObj
    SurveyObj -->|"GroupModule"| PaperGroups
    PaperGroups -->|"DigestModule"| DigestObjs
    DigestObjs -->|"SkeletonModule"| OutlineTree
    OutlineTree -->|"init_content()"| ContentTree
    ContentTree -->|"OrchestraModule"| FilledContent
    FilledContent -->|"FigureModule"| FilledContent
    FilledContent -->|"DecodePipeline"| JSONLOutput
```

**Sources:**
- LLMxMapReduce_V2/src/encode/encode_pipeline.py:38-54
- LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:29-45
- LLMxMapReduce_V2/src/decode/decode_pipeline.py:73-105

## Processing Module Catalog

The following table summarizes all processing modules documented in this section:

| Module | Location | Pipeline Stage | Input Type | Output Type | Primary Function |
|--------|----------|----------------|------------|-------------|------------------|
| `GroupModule` | [src/hidden/basic_modules/]() | Hidden | `Survey` | `Survey` (w/ digests) | Group papers into batches and initialize digest objects |
| Skeleton Modules | [src/hidden/]() (various) | Hidden | `Survey` | `Survey` (w/ outline) | Generate and refine hierarchical outlines |
| Digest Modules | [src/hidden/]() (various) | Hidden | `Survey` | `Survey` (w/ digests) | Create paper summaries with critical analysis |
| `OrchestraModule` | [src/decode/]() | Decode | `ContentNode` | `ContentNode` (w/ content) | Generate content for sections using digests |
| `FigureModule` | [src/decode/]() | Decode | `Survey` | `Survey` (w/ figures) | Extract figure specifications and embed them |

The following subsections provide detailed documentation for each module category.

**Sources:**
- LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py
- LLMxMapReduce_V2/src/decode/orchestra_module.py
- LLMxMapReduce_V2/src/decode/figure_module.py

## GroupModule Implementation

The `GroupModule` is the first processing module in the Hidden pipeline, responsible for organizing papers into batches and initializing digest objects. Located at [src/hidden/basic_modules/group_module.py](), it implements two grouping strategies: random and LLM-based semantic clustering.

### Class Structure

```mermaid
graph TB
    subgraph GroupModuleImpl["GroupModule Implementation"]
        GroupModule["GroupModule<br/>forward(survey: Survey)"]
        GroupNeuron["GroupNeuron<br/>forward(papers_info, survey_title)"]
    end
    
    subgraph Methods["GroupModule Methods"]
        Forward["forward()<br/>Main processing method"]
        RandomGroup["_random_group_papers()<br/>Shuffle & batch papers"]
        LLMGroup["_llm_group_papers()<br/>Semantic clustering"]
        ParseResult["_parse_group_result()<br/>Extract bibkeys from LLM output"]
    end
    
    subgraph NeuronMethods["GroupNeuron Methods"]
        NeuronForward["forward()<br/>LLM completion request"]
    end
    
    subgraph Helpers["Helper Functions"]
        RegroupResult["regroup_result()<br/>Ensure batch sizes"]
    end
    
    subgraph Integration["Integration Points"]
        RequestWrapper["RequestWrapper<br/>LLM API client"]
        Prompts["GROUP_PROMPT<br/>src/prompts/"]
        DigestInit["Digest.__init__()<br/>Create digest objects"]
    end
    
    GroupModule --> Forward
    GroupModule --> GroupNeuron
    
    Forward --> RandomGroup
    Forward --> LLMGroup
    Forward --> DigestInit
    
    LLMGroup --> NeuronForward
    LLMGroup --> ParseResult
    LLMGroup --> RegroupResult
    
    GroupNeuron --> NeuronForward
    NeuronForward --> RequestWrapper
    NeuronForward --> Prompts
```

**Sources:** LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py

### Grouping Modes

The module supports two grouping modes configured at initialization [src/hidden/basic_modules/group_module.py:23-27]():

#### Random Mode

The `_random_group_papers()` method [src/hidden/basic_modules/group_module.py:47-50]() implements simple random shuffling and batching:

1. Shuffle papers randomly using `random.shuffle()`
2. Split into fixed-size batches using the `digest_batch` parameter
3. Yield each batch as a generator

This mode is fast and requires no LLM calls, useful for testing or when semantic grouping is unnecessary.

#### LLM Mode

The `_llm_group_papers()` method [src/hidden/basic_modules/group_module.py:56-116]() uses an LLM to perform semantic clustering:

1. Format paper titles and bibkeys for the LLM prompt
2. Call `GroupNeuron.forward()` to get grouping suggestions
3. Parse the LLM response to extract bibkey groups
4. Handle hallucinated bibkeys (papers the LLM invented)
5. Regroup to ensure batches meet size requirements
6. Handle unclustered papers by random assignment

The `regroup_result()` helper function [src/hidden/basic_modules/group_module.py:63-102]() ensures all groups meet the batch size constraint through a four-step process:

1. Split oversized groups (≥ batch_size) into exactly batch_size chunks
2. Sort remaining groups by size (descending)
3. Combine smaller groups to reach batch_size
4. Fill incomplete groups with papers not assigned by the LLM

**Sources:** LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:47-116

### Retry Logic and Error Handling

The LLM grouping method applies retry logic at two levels:

**Module-Level Retry** [src/hidden/basic_modules/group_module.py:56-60]():
```python
@retry(
    stop=stop_after_attempt(5),
    after=after_log(logger, logging.WARNING),
    retry=retry_if_exception_type(GroupEmptyError),
)
```

This catches the case where LLM grouping produces no valid groups, allowing the system to retry with different random shuffling.

**Neuron-Level Retry** [src/hidden/basic_modules/group_module.py:144-155]():
```python
@retry(
    stop=stop_after_attempt(5),
    after=after_log(logger, logging.WARNING),
    retry=retry_if_exception_type(
        (BibkeyNotFoundError, StructureNotCorrespondingError, 
         MdNotFoundError, ValueError)
    ),
)
```

This handles LLM output parsing failures, retrying with a fresh prompt.

**Sources:** LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:56-155

### Digest Initialization

After grouping, the module creates `Digest` objects for each paper batch [src/hidden/basic_modules/group_module.py:36-39]():

```python
for paper_batch in papers:
    digest = Digest(paper_batch, survey.title)
    bibkeys = digest.bibkeys
    survey.digests[bibkeys] = digest
```

The `Digest` constructor automatically generates a composite bibkey from the paper batch and associates the digest with the survey. The module also sets `survey.digest_batch_size` for downstream reference [src/hidden/basic_modules/group_module.py:41]().

**Sources:** LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:29-45

### GroupNeuron Implementation

The `GroupNeuron` class [src/hidden/basic_modules/group_module.py:136-176]() handles direct LLM interaction:

**Initialization** [src/hidden/basic_modules/group_module.py:137-142]():
- Loads `GROUP_PROMPT` from the prompt system
- Creates a `RequestWrapper` with configured model and inference type

**Forward Method** [src/hidden/basic_modules/group_module.py:156-176]():
1. Format paper information as "Title: {...} Bibkey: {...}" lines
2. Create list of all bibkeys for the prompt
3. Format the `GROUP_PROMPT` template with survey title, formatted papers, and bibkeys
4. Execute completion request through `request_pool.completion()`
5. Return raw LLM response for parsing

The neuron shuffles papers before formatting [src/hidden/basic_modules/group_module.py:158]() to avoid position bias in LLM grouping.

**Sources:** LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py:136-176

## OrchestraModule Implementation

The `OrchestraModule` is the primary content generation module in the Decode pipeline, responsible for generating text content for survey sections using paper digests and hierarchical outlines. Located at [src/decode/orchestra_module.py](), it contains two neurons: `OrchestraNeuron` for content generation and `PolishNeuron` for post-processing.

### Module Architecture

```mermaid
graph TB
    subgraph OrchestraModuleFlow["OrchestraModule Flow"]
        ModuleEntry["OrchestraModule.forward()<br/>Entry point"]
        OrchestraNeuron["OrchestraNeuron.forward()<br/>Generate content"]
        PolishNeuron["PolishNeuron.forward()<br/>Polish & format"]
        QualificationMark["Mark content as qualified"]
    end
    
    subgraph InputData["Input: ContentNode"]
        SurveyTitle["survey_title"]
        SectionTitle["section title"]
        OutlineNode["outline_node (DigestNode)"]
        DigestNodes["digest_nodes"]
        IsLeaf["is_leaf flag"]
        Subcontents["subcontents (if parent)"]
    end
    
    subgraph ProcessingDecision["Processing Logic"]
        LeafCheck{"is_leaf?"}
        OrchestraPrompt["ORCHESTRA_PROMPT<br/>Leaf section generation"]
        SummaryPrompt["SUMMARY_PROMPT<br/>Parent section summarization"]
    end
    
    subgraph OutputData["Output: ContentNode"]
        UpdatedContent["content field updated"]
        QualifiedFlag["is_content_qualified = True"]
    end
    
    ModuleEntry --> OrchestraNeuron
    OrchestraNeuron --> PolishNeuron
    PolishNeuron --> QualificationMark
    
    InputData --> OrchestraNeuron
    
    OrchestraNeuron --> LeafCheck
    LeafCheck -->|"True"| OrchestraPrompt
    LeafCheck -->|"False"| SummaryPrompt
    
    OrchestraPrompt --> UpdatedContent
    SummaryPrompt --> UpdatedContent
    
    QualificationMark --> QualifiedFlag
```

**Sources:** LLMxMapReduce_V2/src/decode/orchestra_module.py:21-31

### Content Generation Strategy

The `OrchestraNeuron` implements hierarchical content generation with different strategies for leaf and parent sections [src/decode/orchestra_module.py:53-90]():

**Leaf Sections** use `ORCHESTRA_PROMPT` [src/decode/orchestra_module.py:66-68]():
- Generate detailed content based on paper digests
- Include critical analysis and comparisons
- Integrate citations from relevant papers
- Create original prose that synthesizes digest information

**Parent Sections** use `SUMMARY_PROMPT` [src/decode/orchestra_module.py:68-69]():
- Summarize content from child sections
- Maintain consistency with subsection content
- Provide transitional text between subsections
- Avoid redundancy with child content

Both strategies receive the same context:
- Survey title and section title
- Hierarchical outline with analysis notes
- Relevant paper digests
- Available bibkeys for citation
- Subsection content (for parent sections)

**Sources:** LLMxMapReduce_V2/src/decode/orchestra_module.py:53-90

### Digest Formatting

The module implements sophisticated digest filtering and formatting through `_format_digests_clean_bibkey()` [src/decode/orchestra_module.py:102-135]():

**Step 1: Split Digests by Citation**
```python
def split_digest(digests, outline: str):
    outline_bibkeys_reg = re.findall(r"\[([^\]]+)\]", outline)
    outline_bibkeys = set()
    for bibkey_str in outline_bibkeys_reg:
        bibkeys = str2list(bibkey_str)
        for bibkey in bibkeys:
            outline_bibkeys.add(bibkey.strip())
    cited_digests = []
    not_cited_digests = []
    for bibkey, digest in digests.items():
        if any(b in outline_bibkeys for b in bibkey):
            cited_digests.append(digest)
        else:
            not_cited_digests.append(digest)
    return cited_digests, not_cited_digests
```

This separates digests into two categories:
- **Cited digests**: Papers referenced in the outline (high priority)
- **Uncited digests**: Papers not mentioned in the outline (lower priority)

**Step 2: Progressive Filtering on Failure**

When content generation fails, the module reduces the uncited digest pool by 10% per retry [src/decode/orchestra_module.py:123-126]():

```python
for _ in range(failure_count):
    not_cited_digests = random.sample(
        not_cited_digests, int(len(not_cited_digests) * 0.9)
    )
```

This progressively focuses the LLM on the most relevant papers, improving success rate on retries.

**Step 3: Randomization and Formatting**

After filtering, digests are randomized to avoid position bias and formatted as a delimited string [src/decode/orchestra_module.py:128-135]():

```python
new_digests = cited_digests + not_cited_digests
random.shuffle(new_digests)
digests_list = [f"{digest.description}" for digest in new_digests]
digest_list_clean_bibkey = []
for digest in digests_list:
    if len(digest) > 0:
        digest_list_clean_bibkey.append(digest)
return "------------------\n".join(digest_list_clean_bibkey)
```

**Sources:** LLMxMapReduce_V2/src/decode/orchestra_module.py:102-135

### Content Update Logic

After generating content, the module updates the `ContentNode` differently based on section type [src/decode/orchestra_module.py:80-84]():

```python
if content.is_leaf:
    content.update_content(result, check_title=False)
else:
    content.update_content(result)
```

For leaf sections, title checking is disabled because the LLM-generated content may not include the exact section title. For parent sections, title checking ensures consistency with the hierarchical structure.

On failure, the module increments `content.failure_count` [src/decode/orchestra_module.py:89]() to enable progressive filtering in subsequent retries.

**Sources:** LLMxMapReduce_V2/src/decode/orchestra_module.py:80-90

### PolishNeuron Implementation

The `PolishNeuron` [src/decode/orchestra_module.py:147-185]() performs post-processing on generated content:

**Initialization** [src/decode/orchestra_module.py:148-153]():
- Creates separate `RequestWrapper` with polish-specific model configuration
- Often uses a different model (e.g., `o3-mini`) for polishing tasks

**Forward Method** [src/decode/orchestra_module.py:167-185]():
1. Extract current content from the `ContentNode`
2. Format `POLISH_PROMPT` with the content
3. Process bibkeys to ensure proper formatting
4. Execute completion request
5. Update the content node with polished text
6. Apply title checking based on section type

The polishing step typically performs:
- Grammar and style improvements
- LaTeX formatting corrections
- Citation format standardization
- Consistency improvements

**Sources:** LLMxMapReduce_V2/src/decode/orchestra_module.py:147-185

### Retry Configuration

Both neurons use identical retry configuration [src/decode/orchestra_module.py:41-51, 155-165]():

```python
@retry(
    stop=stop_after_attempt(10),
    after=after_log(logger, logging.WARNING),
    retry=retry_if_exception_type(
        (BibkeyNotFoundError, StructureNotCorrespondingError,
         MdNotFoundError, ValueError)
    ),
)
```

The higher retry limit (10 attempts vs. 5 for grouping) reflects the importance of successful content generation in the final output.

**Sources:** LLMxMapReduce_V2/src/decode/orchestra_module.py:41-51, 155-165

## FigureModule Implementation

The `FigureModule` generates and embeds charts and diagrams into survey content. Located at [src/decode/figure_module.py](), it analyzes completed survey content to identify opportunities for visual representations and generates mermaid or markdown figures.

### Module Execution Flow

```mermaid
graph TB
    subgraph FigureModuleFlow["FigureModule Processing"]
        ModuleEntry["FigureModule.forward(survey)"]
        GetSections["Extract section_dict from survey.content"]
        NormalizeKeys["Normalize section title keys"]
        CallNeuron["FigureNeuron.forward(all_content, title_list)"]
        ParseCharts["Parse chart specifications from LLM"]
        EmbedCharts["Embed figure-link tags into content"]
    end
    
    subgraph NeuronProcessing["FigureNeuron Processing"]
        FormatPrompt["Format CHART_PROMPT"]
        LLMCall["Execute completion request"]
        RegexParse["Regex parse: Section, Position, Title, Type, Code"]
        BuildDict["Build chart_dict by section"]
    end
    
    subgraph OutputFormat["Figure Link Format"]
        FigureTag["&lt;figure-link<br/>  title='...'<br/>  type='mermaid|markdown'<br/>  content='...'<br/>&gt;&lt;/figure-link&gt;"]
        InsertPosition["Insert before position sentence"]
    end
    
    ModuleEntry --> GetSections
    GetSections --> NormalizeKeys
    NormalizeKeys --> CallNeuron
    CallNeuron --> NeuronProcessing
    
    NeuronProcessing --> FormatPrompt
    FormatPrompt --> LLMCall
    LLMCall --> RegexParse
    RegexParse --> BuildDict
    
    BuildDict --> ParseCharts
    ParseCharts --> EmbedCharts
    EmbedCharts --> FigureTag
    FigureTag --> InsertPosition
```

**Sources:** LLMxMapReduce_V2/src/decode/figure_module.py

### Chart Generation Process

The `FigureModule.forward()` method [src/decode/figure_module.py:27-49]() orchestrates chart generation:

**Step 1: Section Extraction and Normalization** [src/decode/figure_module.py:29-33]()
```python
section_dict = survey.content.section_dict
new_section_dict = {}
for key, value in section_dict.items():
    key = proc_title_to_str(key)
    new_section_dict[key] = value
```

This normalizes section titles to ensure consistent matching when embedding charts.

**Step 2: LLM Chart Generation** [src/decode/figure_module.py:35-36]()
```python
title_list = section_dict.keys()
chart_dict = self.figure_neuron(survey.content.all_content, title_list)
```

The neuron receives the entire survey content and list of section titles, returning a dictionary mapping section titles to chart specifications.

**Step 3: Chart Embedding** [src/decode/figure_module.py:38-47]()
```python
for title, charts in chart_dict.items():
    title = proc_title_to_str(title)
    if title in new_section_dict:
        section_node = new_section_dict[title]
        for pos_sent, fig_title, img_type, code_content in charts:
            safe_code_content = code_content.replace("\n", "\\n")
            figure_link = f"<figure-link title='{fig_title}' type='{img_type}' content='{safe_code_content}'></figure-link>"
            if pos_sent in section_node.content:
                section_node.content = section_node.content.replace(pos_sent,
                                            "\n" + figure_link + "\n" + pos_sent, 1)
```

For each chart, the module:
1. Escapes newlines in the code content
2. Constructs a `<figure-link>` tag with all chart metadata
3. Finds the position sentence in the section content
4. Inserts the figure link before the position sentence

**Sources:** LLMxMapReduce_V2/src/decode/figure_module.py:27-49

### FigureNeuron Implementation

The `FigureNeuron` [src/decode/figure_module.py:52-87]() uses regex parsing to extract structured chart specifications from LLM output:

**Prompt Formatting** [src/decode/figure_module.py:73]()
```python
prompt = CHART_PROMPT.format(content=content, title_list=",".join(title_list))
```

The prompt provides the full survey content and comma-separated section titles, instructing the LLM to identify where charts would enhance understanding.

**Regex Pattern** [src/decode/figure_module.py:77]()
```python
pattern = r"Section Title:\s*(.+?)(?=\n)[\s\n]*Position Sentence:\s*(.+?)(?=\n)[\s\n]*Figure Title:\s*(.+?)(?=\n)[\s\n]*```(mermaid|markdown)\n([\s\S]+?)```"
```

This pattern extracts five components from each chart specification:
1. **Section Title**: Which section the chart belongs to
2. **Position Sentence**: Exact sentence to insert the chart before
3. **Figure Title**: Caption/title for the chart
4. **Image Type**: Either "mermaid" or "markdown"
5. **Code Content**: The actual chart definition code

**Dictionary Construction** [src/decode/figure_module.py:80-86]()
```python
for match in matches:
    section_title = match.group(1).strip()
    pos_sentence = match.group(2).strip()
    fig_title = match.group(3).strip()
    img_type = match.group(4).strip()
    code_content = match.group(5).strip()
    all_sections[section_title].append((pos_sentence, fig_title, img_type, code_content))
```

The method builds a `defaultdict(list)` mapping section titles to lists of chart tuples.

**Sources:** LLMxMapReduce_V2/src/decode/figure_module.py:52-87

### Retry Configuration

The `FigureNeuron` uses a higher retry limit due to the complexity of generating valid chart code [src/decode/figure_module.py:60-70]():

```python
@retry(
    stop=stop_after_attempt(10),
    after=after_log(logger, logging.WARNING),
    retry=retry_if_exception_type(
        (BibkeyNotFoundError, StructureNotCorrespondingError,
         MdNotFoundError, ValueError)
    ),
)
```

Chart generation is more prone to syntax errors in the mermaid/markdown code, justifying the higher retry count.

**Sources:** LLMxMapReduce_V2/src/decode/figure_module.py:60-70

## Citation Processing

While not a standalone module, citation processing is an integral part of the decode pipeline. The `change_bibkey_to_index()` method [src/decode/decode_pipeline.py:115-156]() transforms symbolic bibkeys into numeric citation indices.

### Citation Transformation Process

```mermaid
graph TB
    subgraph Input["Input: Survey with Bibkey Citations"]
        Content["Section content with [bibkey1, bibkey2] citations"]
        Papers["survey.papers dict (bibkey -> paper)"]
    end
    
    subgraph Processing["Citation Processing"]
        ExtractCitations["Extract citations with regex: \\[([^\\]]+)\\]"]
        ParseBibkeys["Parse comma-separated bibkeys"]
        NormalizeBibkeys["Normalize: strip, replace - with _"]
        LookupIndex["Lookup bibkey in papers dict"]
        CountUsage["Increment bibkey_count_dict"]
        BuildIndices["Build sorted list of indices"]
        ReplaceInContent["Replace [bibkey1, bibkey2] -> [1,2]"]
        RemoveIllegal["Remove hallucinated bibkeys"]
    end
    
    subgraph Output["Output: Survey with Numeric Citations"]
        NumericContent["Section content with [1,2,3] citations"]
        CiteRatio["survey.cite_ratio (% of papers cited)"]
        RefSection["survey.ref_str (References section)"]
    end
    
    Input --> Processing
    
    ExtractCitations --> ParseBibkeys
    ParseBibkeys --> NormalizeBibkeys
    NormalizeBibkeys --> LookupIndex
    LookupIndex --> CountUsage
    CountUsage --> BuildIndices
    BuildIndices --> ReplaceInContent
    RemoveIllegal --> ReplaceInContent
    
    Processing --> Output
    
    NumericContent --> CiteRatio
    NumericContent --> RefSection
```

**Sources:** LLMxMapReduce_V2/src/decode/decode_pipeline.py:115-156

### Implementation Details

The citation transformation [src/decode/decode_pipeline.py:115-145]() follows these steps:

**Step 1: Initialize Tracking Structures**
```python
cite_reg = re.compile(r"\[([^\]]+)\]")
bibkeys = list(survey.papers.keys())
bibkey_count_dict = {bibkey: 0 for bibkey in bibkeys}
```

**Step 2: Process Each Section**
```python
for content_section in survey.content.root.all_section:
    def replace_bibkey(match):
        bibkey_str = match.group(1)
        bibkey_list = str2list(bibkey_str)
        indices = []
        for bibkey in bibkey_list:
            bibkey = bibkey.strip().replace("-", "_")
            try:
                bibkey_count_dict[bibkey] += 1
                indices.append(bibkeys.index(bibkey) + 1)
            except Exception as e:
                pass
        indices = list(set(indices))
        indices = sorted(indices)
        indices = [str(index) for index in indices]
        if indices:
            return f"[{','.join(indices)}]"
        else:
            return ""
```

The `replace_bibkey()` closure:
1. Parses the comma-separated bibkey string
2. Normalizes each bibkey (strip whitespace, replace hyphens)
3. Looks up the bibkey index (1-based) in the papers list
4. Tracks usage in `bibkey_count_dict`
5. Returns formatted numeric citation or empty string if all bibkeys are invalid

**Step 3: Apply Transformations**
```python
content_section.content = remove_illegal_bibkeys(
    content_section.content, legal_bibkeys=bibkeys
)
content_section.content = cite_reg.sub(
    replace_bibkey, content_section.content
)
```

First removes any hallucinated bibkeys, then applies the regex substitution to transform all citations.

**Step 4: Generate Metrics and References**
```python
not_cited_count = sum(1 for count in bibkey_count_dict.values() if count == 0)
survey.cite_ratio = 1 - not_cited_count / len(bibkey_count_dict)

ref_sec = "## References\n"
for i, paper in enumerate(survey.papers.values()):
    ref_sec += f"[{i+1}] {paper['title']} {paper.get('url', '')}\n\n"
survey.ref_str = ref_sec
```

Calculates the citation ratio (percentage of papers actually cited) and generates the formatted references section.

**Sources:** LLMxMapReduce_V2/src/decode/decode_pipeline.py:115-156

## Module Integration with Evaluation

Processing modules interact with the evaluation system through the `Judge` agent. While the `Judge` class [evaluation/agents/judge.py]() is not itself a processing module, it consumes module outputs to assess quality.

### Evaluation Integration Points

| Module | Evaluation Metric | Judge Method |
|--------|------------------|--------------|
| Skeleton Modules | Outline Quality | `evaluate_outline()` [evaluation/agents/judge.py:268-277]() |
| OrchestraModule | Language Quality | `evaluate_language()` [evaluation/agents/judge.py:344-345]() |
| OrchestraModule | Critical Analysis | `evaluate_critical()` [evaluation/agents/judge.py:347-348]() |
| Citation Processing | Citation Precision | `citation_quality_new()` [evaluation/agents/judge.py:122-194]() |
| Citation Processing | Citation Density | `citation_quality_new()` (density calc) |
| FigureModule | (No direct eval) | N/A |

The Judge uses NLI (Natural Language Inference) to verify whether citations actually support the claims they're associated with [evaluation/agents/judge.py:93-120](), providing ground-truth evaluation of the citation processing quality.

**Sources:**
- LLMxMapReduce_V2/evaluation/agents/judge.py:122-194
- LLMxMapReduce_V2/evaluation/agents/judge.py:268-348

## Module Performance Characteristics

The following table summarizes typical execution characteristics for each module:

| Module | Concurrency | Typical Retries | Primary Failure Mode | Mitigation Strategy |
|--------|-------------|-----------------|---------------------|---------------------|
| `GroupModule` | Sequential | 0-2 | Empty groups from LLM | Retry with different shuffle |
| Skeleton Modules | Sequential | 1-3 | Invalid outline structure | Template validation |
| Digest Modules | Low (1-5) | 1-2 | Excessive length | Content truncation |
| `OrchestraModule` | High (50-100) | 2-5 | Missing citations | Progressive digest filtering |
| `FigureModule` | Medium (10-20) | 3-7 | Invalid mermaid syntax | Syntax validation & retry |

The high concurrency in `OrchestraModule` is enabled by the stateless nature of content generation—each section can be generated independently, allowing massive parallelization through the decode pipeline's producer-consumer pattern.

**Sources:**
- LLMxMapReduce_V2/src/hidden/basic_modules/group_module.py
- LLMxMapReduce_V2/src/decode/decode_pipeline.py:20-71
- LLMxMapReduce_V2/src/decode/orchestra_module.py
- LLMxMapReduce_V2/src/decode/figure_module.py

---

