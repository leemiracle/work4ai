<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/LLMxMapReduce · page 7 Prompts Reference · fetched 2026-11-22 -->

# Prompts Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/requirements.txt](LLMxMapReduce_V2/requirements.txt)
- [LLMxMapReduce_V2/src/logger.py](LLMxMapReduce_V2/src/logger.py)
- [LLMxMapReduce_V2/src/prompts/__init__.py](LLMxMapReduce_V2/src/prompts/__init__.py)
- [LLMxMapReduce_V2/src/prompts/base.py](LLMxMapReduce_V2/src/prompts/base.py)
- [LLMxMapReduce_V2/src/prompts/prompts_en.py](LLMxMapReduce_V2/src/prompts/prompts_en.py)
- [LLMxMapReduce_V2/src/prompts/prompts_zh.py](LLMxMapReduce_V2/src/prompts/prompts_zh.py)

</details>



This page provides a comprehensive reference for all LLM prompts used in the LLMxMapReduce V2 system. Each prompt is designed to guide language models through specific tasks in the survey generation pipeline, from grouping papers to generating final content. This reference documents the purpose, structure, inputs, and outputs of each prompt template.

For information about how prompts are invoked through processing modules, see [Processing Modules](#6). For details on the prompt management infrastructure, see [Prompt Management System](#4.6).

## Prompt Management Architecture

The prompt system is organized through a singleton `PromptManager` class that dynamically loads language-specific prompt modules based on the `PROMPT_LANGUAGE` environment variable. All prompts conform to the `PromptsProtocol` interface, ensuring type safety and completeness across language implementations.

**Prompt Management System Architecture**

```mermaid
graph TB
    subgraph Modules["Processing Modules"]
        Group["GroupModule"]
        Skeleton["SkeletonModule"]
        Digest["DigestModule"]
        Orchestra["OrchestraModule"]
        Polish["PolishModule"]
        Figure["FigureModule"]
        Search["LLM_search"]
        Crawler["AsyncCrawler"]
    end
    
    subgraph Interface["Import Interface"]
        Init["src/prompts/__init__.py<br/>Direct prompt imports"]
    end
    
    subgraph Core["Core Management"]
        Manager["PromptManager<br/>(Singleton)<br/>Language selection via<br/>PROMPT_LANGUAGE env var"]
        Protocol["PromptsProtocol<br/>Type contract for<br/>20+ required prompts"]
    end
    
    subgraph Languages["Language Modules"]
        EN["prompts_en.py<br/>English prompts"]
        ZH["prompts_zh.py<br/>Chinese prompts"]
    end
    
    Modules --> Init
    Init --> Manager
    Manager --> Protocol
    Protocol -.implements.-> EN
    Protocol -.implements.-> ZH
    Manager -.dynamic import.-> EN
    Manager -.dynamic import.-> ZH
```

**Sources:** [LLMxMapReduce_V2/src/prompts/__init__.py:1-42](), [LLMxMapReduce_V2/src/prompts/base.py:9-91]()

### Accessing Prompts in Code

Prompts are imported directly from the `src.prompts` package. The `PromptManager` singleton handles language selection transparently:

```python
from src.prompts import GROUP_PROMPT, INIT_OUTLINE_PROMPT, ORCHESTRA_PROMPT
```

The manager reads the `PROMPT_LANGUAGE` environment variable at initialization (defaulting to `"en"`) and loads the corresponding `prompts_{language}.py` module. If the specified language is unavailable, it falls back to English.

**Sources:** [LLMxMapReduce_V2/src/prompts/__init__.py:1-42](), [LLMxMapReduce_V2/src/prompts/base.py:56-77]()

## Prompt Categories and Pipeline Mapping

The 20+ prompts in the system are organized into six functional categories that align with the processing stages of the Hidden and Decode pipelines:

**Prompt Categories Mapped to Pipeline Stages**

```mermaid
graph TB
    subgraph EncodePipeline["Encode Pipeline"]
        LoadData["Load survey data<br/>from JSONL"]
    end
    
    subgraph HiddenPipeline["Hidden Pipeline"]
        GroupStage["Grouping Stage"]
        SkeletonStage["Outline Generation"]
        DigestStage["Digest Creation"]
        RefinementStage["Refinement Cycle"]
    end
    
    subgraph DecodePipeline["Decode Pipeline"]
        OrchestraStage["Content Generation"]
        PostProcess["Post-Processing"]
    end
    
    subgraph ExternalData["Data Acquisition"]
        SearchStage["Web Search"]
        CrawlStage["Page Crawling"]
    end
    
    subgraph PromptCategories["Prompt Categories"]
        GroupPrompts["GROUP<br/>Category: 1 prompt"]
        OutlinePrompts["OUTLINE<br/>Category: 6 prompts<br/>INIT, CONCAT, MODIFY<br/>CONVOLUTION, ENTROPY<br/>RESIDUAL"]
        DigestPrompts["DIGEST<br/>Category: 3 prompts<br/>SINGLE, BASE, FREE"]
        OrchestraPrompts["ORCHESTRA<br/>Category: 4 prompts<br/>ORCHESTRA, SUMMARY<br/>POLISH, CHART"]
        SearchPrompts["SEARCH<br/>Category: 4 prompts<br/>QUERY_EXPAND (2)<br/>LLM_CHECK, SNIPPET_FILTER"]
        CrawlPrompts["CRAWL<br/>Category: 2 prompts<br/>PAGE_REFINE<br/>SIMILARITY"]
    end
    
    LoadData --> GroupStage
    GroupStage --> SkeletonStage
    SkeletonStage --> DigestStage
    DigestStage --> RefinementStage
    RefinementStage --> OrchestraStage
    OrchestraStage --> PostProcess
    
    SearchStage --> CrawlStage
    CrawlStage --> LoadData
    
    GroupPrompts -.guides.-> GroupStage
    OutlinePrompts -.guides.-> SkeletonStage
    OutlinePrompts -.guides.-> RefinementStage
    DigestPrompts -.guides.-> DigestStage
    DigestPrompts -.guides.-> RefinementStage
    OrchestraPrompts -.guides.-> OrchestraStage
    OrchestraPrompts -.guides.-> PostProcess
    SearchPrompts -.guides.-> SearchStage
    CrawlPrompts -.guides.-> CrawlStage
```

**Sources:** [LLMxMapReduce_V2/src/prompts/base.py:9-43](), [LLMxMapReduce_V2/src/prompts/__init__.py:5-40]()

## Group Category Prompts

### GROUP_PROMPT

**Purpose:** Instructs the LLM to group reference papers into logical clusters representing general research directions.

**Usage:** Invoked by `GroupModule` during the grouping stage when LLM-based semantic clustering is enabled (as opposed to random grouping).

**Input Variables:**
- `{survey_title}`: The topic of the survey
- `{titles}`: Formatted string containing paper titles with their bibkeys

**Output Format:** Markdown-delimited group assignments with explanations:
```markdown
Group 1:
Papers: ["BIBKEY1", "BIBKEY2"]
Reason: Explanation of grouping rationale
```

**Key Requirements:**
- Each bibkey can only appear in one group
- Groups should represent substantial research directions
- Small groups should be merged into related clusters
- Output must use `["bibkey1", "bibkey2"]` citation format

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:1-38]()

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:1-38]()

| Aspect | Details |
|--------|---------|
| **Function Call** | Used in `GroupNeuron` class during semantic grouping |
| **Retry Logic** | Inherits retry from `RequestWrapper` (up to 100 attempts for OpenAI) |
| **Typical Model** | `gemini-2.0-flash-thinking` (from model_config.json) |
| **Output Parsing** | Extracts markdown code block, parses group assignments |

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:1-38]()

## Outline Category Prompts

The outline category contains six prompts that guide the iterative refinement of survey structure through convolutional layers. These prompts implement the core "entropy-driven convolutional test-time scaling" mechanism.

### INIT_OUTLINE_PROMPT

**Purpose:** Generates initial survey outlines from paper abstracts. Each section includes `Digest Construction` (what to extract) and `Digest Analysis` (how to analyze) instructions.

**Input Variables:**
- `{title}`: Survey topic
- `{abstracts}`: Formatted paper abstracts with bibkeys

**Output Structure:**
```markdown
# {title}
## Section A
Digest Construction: Extraction instructions [cited papers]
Digest Analysis: Analysis methodology [cited papers]
### Subsection A.1
Digest Construction: ...
Digest Analysis: ...
```

**Key Principles:**
- **Systematic:** Comprehensive topic coverage with clear hierarchical structure
- **Targeted:** Each item closely related to survey topic
- **Objective:** Fair representation of different viewpoints

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:40-103]()

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:40-103]()

### CONCAT_OUTLINE_PROMPT

**Purpose:** Merges multiple initial outlines into a unified master outline, resolving overlaps and conflicts while preserving diverse perspectives.

**Input Variables:**
- `{title}`: Survey topic
- `{outlines}`: Multiple initial outlines from different paper groups

**Output Requirements:**
- Distill common elements across provided outlines
- Include all sections from initial outlines (not emphasize single outline)
- Maintain same two-part section description format (Digest Construction + Digest Analysis)

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:105-163]()

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:105-163]()

### MODIFY_OUTLINE_PROMPT

**Purpose:** Applies integrated modification suggestions to generate a new outline version. This prompt executes the actual outline changes after suggestions have been generated and evaluated.

**Input Variables:**
- `{title}`: Survey topic
- `{old_outline}`: Current outline version
- `{outlines}`: Modification suggestions from refinement cycle

**Key Behavior:**
- Focus on presenting the new outline structure only
- No rationale or justification in output
- Integrate all suggestions with appropriate citations
- Maintain complete outline with all three parts (Structure, Digest Construction, Digest Analysis)

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:379-442]()

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:379-442]()

### OUTLINE_CONVOLUTION_PROMPT

**Purpose:** Integrates multiple independent suggestions into comprehensive refinement proposals. This implements the "convolution" operation in the convolutional test-time scaling mechanism.

**Input Variables:**
- `{title}`: Survey topic
- `{outline}`: Current outline version
- `{suggestions}`: Multiple suggestions with evaluation scores

**Key Integration Principles:**
- **Systematic Integration:** Merge similar suggestions, analyze from multiple perspectives
- **Hierarchical Structure:** Categorize into high-level (strategic) and low-level (operational) suggestions
- **Weight by Score:** Higher-scored suggestions receive greater emphasis
- **Preserve Conflicts:** Retain academic differences and contrasting viewpoints

**Output Format:** Single `suggestion` block with grouped, prioritized recommendations.

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:332-378]()

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:332-378]()

### OUTLINE_ENTROPY_PROMPT

**Purpose:** Evaluates outline quality from an information entropy perspective, providing a 0-10 score with detailed justification.

**Evaluation Dimensions:**

1. **Structure Information Entropy:**
   - Intra-chapter logic and generality
   - Inter-chapter redundancy and complementarity
   - Overall topic coverage and coherence

2. **Section Description Entropy:**
   - Single paper extraction quality (Digest Construction)
   - Cross-paper relationship analysis (Digest Analysis)

**Input Variables:**
- `{title}`: Survey topic
- `{outline}`: Outline to evaluate

**Output Format:**
```
Rationale: Step-by-step analysis of outline deficiencies
Final Score: <SCORE>3</SCORE>
```

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:444-499]()

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:444-499]()

### RESIDUAL_MODIFY_OUTLINE_PROMPT

**Purpose:** Alternative outline modification prompt that uses numbered section hierarchies (e.g., "1.2.3") instead of markdown heading levels. Used in specific refinement contexts.

**Input Variables:**
- `{title}`: Survey topic
- `{old_outline}`: Current outline
- `{outlines}`: Modification suggestions

**Distinguishing Features:**
- Sections numbered with Arabic numerals (1, 1.1, 1.2.3)
- Requires explicit rationale before presenting new outline
- More structured hierarchy representation

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_zh.py:650-696]()

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_zh.py:650-696]()

**Outline Prompt Flow Through Refinement Cycle**

```mermaid
graph TB
    InitPhase["INIT_OUTLINE_PROMPT<br/>Generate from abstracts"]
    ConcatPhase["CONCAT_OUTLINE_PROMPT<br/>Merge multiple outlines"]
    
    subgraph RefinementCycle["Iterative Refinement Cycle"]
        DigestBased["DIGEST_BASE_PROMPT<br/>Suggestions from digests"]
        FreeBased["DIGEST_FREE_PROMPT<br/>Suggestions from evaluation"]
        Convolution["OUTLINE_CONVOLUTION_PROMPT<br/>Integrate suggestions"]
        Entropy["OUTLINE_ENTROPY_PROMPT<br/>Evaluate quality"]
        Modify["MODIFY_OUTLINE_PROMPT<br/>Apply changes"]
    end
    
    FinalOutline["Final Outline"]
    
    InitPhase --> ConcatPhase
    ConcatPhase --> RefinementCycle
    
    DigestBased --> Convolution
    FreeBased --> Convolution
    Convolution --> Entropy
    Entropy --> Modify
    Modify -->|Score below threshold| DigestBased
    Modify -->|Score acceptable| FinalOutline
```

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:40-499]()

## Digest Category Prompts

Digest prompts guide the extraction and summarization of individual papers and the generation of refinement suggestions.

### SINGLE_DIGEST_PROMPT

**Purpose:** Creates paper digests by extracting relevant information following the outline's `Digest Construction` instructions and provides critical analysis.

**Input Variables:**
- `{paper_bibkey}`: Bibkey of the reference paper
- `{survey_outline}`: Current survey outline
- `{paper_content}`: Full text of the paper
- `{outline_example}`: Example format for digest structure

**Output Components:**

1. **Paper Digest:** Markdown document following outline structure with relevant sections filled in
2. **Suggestions:** Recommendations for outline modifications (in `suggestion` block)

**Key Principles:**
- **Identify Relevant Sections:** Not all outline sections apply to every paper
- **Condense Content:** Follow outline's `Digest Construction` guidance strictly
- **Faithfulness:** No hallucinations; extract actual experimental results and formulas
- **Critical Analysis:** Evaluate methodology, limitations, generalizability

**Formula Handling:** LaTeX format with `$...$` for inline and `$$...$$` for block formulas.

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:165-218]()

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:165-218]()

### DIGEST_BASE_PROMPT

**Purpose:** Generates comprehensive outline refinement suggestions by analyzing the initial outline and all paper digests collectively. This prompt implements digest-driven refinement in the convolutional layers.

**Input Variables:**
- `{title}`: Survey topic
- `{outline}`: Current outline
- `{digests}`: All paper digests with individual suggestions

**Refinement Principles:**

1. **Content Check:**
   - Verify all essential theoretical aspects are covered
   - Ensure all papers can be incorporated
   - Confirm all important digest information is utilized
   - Check guidance for identifying paper limitations

2. **Integration:**
   - Seamlessly integrate digest findings into analysis structure
   - Establish clear themes for each section
   - Create hierarchical narrative (parent chapters lay foundation, child chapters provide detail)

3. **Challenge and Solution:**
   - Integrate challenges across sub-fields
   - Systematically organize proposed solutions
   - Predict future research directions

**Output Format:** Single `suggestion` block with grouped, evidence-based recommendations.

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:220-276]()

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:220-276]()

### DIGEST_FREE_PROMPT

**Purpose:** Generates outline refinement suggestions based solely on the outline structure and quality evaluation results, without referencing paper digests. This provides abstract structural improvements.

**Input Variables:**
- `{title}`: Survey topic
- `{outline}`: Current outline
- `{eval_detail}`: Quality evaluation results

**Focus Areas:**

1. **Logical Coherence:**
   - Balance content distribution across chapters
   - Add transitional phrases
   - Merge similar chapters, split overly large ones
   - Rearrange chapter order for better narrative flow

2. **Systematic:**
   - Improve analysis frameworks within sections
   - Integrate extracted but unused information
   - Identify knowledge gaps

3. **Challenge and Solution:**
   - Address sub-field challenges systematically
   - Propose innovative, interdisciplinary solutions

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:278-330]()

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:278-330]()

| Digest Prompt | Input Source | Refinement Type | Usage in Cycle |
|---------------|--------------|-----------------|----------------|
| `SINGLE_DIGEST_PROMPT` | Single paper | Paper-level insights | Initial digest creation |
| `DIGEST_BASE_PROMPT` | All digests | Content-driven suggestions | Digest-based refinement path |
| `DIGEST_FREE_PROMPT` | Evaluation results | Structure-driven suggestions | Free-style refinement path |

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:165-330]()

## Orchestra Category Prompts

Orchestra prompts guide the hierarchical content generation process in the Decode pipeline, transforming digests and outlines into final survey text.

### ORCHESTRA_PROMPT

**Purpose:** Generates content for leaf sections (lowest-level subsections) by integrating information from paper digests according to section description guidance.

**Input Variables:**
- `{title}`: Survey topic
- `{section_title}`: Current subsection title
- `{outline}`: Section description with Digest Construction and Digest Analysis
- `{digest}`: Relevant excerpts from paper digests

**Content Generation Principles:**

1. **Integrate Digests into Organic Section:**
   - Follow section description's systematic organization
   - Extract evidence (experimental results, critical analysis)
   - Add transitions for coherence
   - Synthesize viewpoints, don't just list

2. **Language Style:**
   - Formal, rigorous, objective academic tone
   - Clear sentence structure, avoid excessive complexity
   - Neutral presentation with precise terminology
   - Every claim supported by evidence

**Output Format:**
```markdown
### {section_title}
Integrated content synthesizing digest excerpts with proper citations ["BIBKEY1", "BIBKEY2"].
```

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:502-542]() (English), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:502-542]() (Chinese)

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:502-542]()

### SUMMARY_PROMPT

**Purpose:** Generates content for parent sections by synthesizing information from both child subsections and paper digests. This implements bottom-up hierarchical assembly.

**Input Variables:**
- `{title}`: Survey topic
- `{section_title}`: Parent section title
- `{outline}`: Section description
- `{subcontents}`: Already-generated child subsection content
- `{digest}`: Relevant digest excerpts

**Integration Approach:**

1. **Comprehensive Review:** Identify core themes and key findings from each subsection
2. **Discover Connections:** Find common ground and interrelationships
3. **Structured Clarity:** Establish hierarchy (general to specific)
4. **Meaningful Synthesis:** Not simple compilation; explain how each subsection contributes to overall understanding

**Output:** Section introduction before first subsection heading (not including subsection content itself).

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:544-592]() (English), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:544-592]() (Chinese)

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:544-592]()

### POLISH_PROMPT

**Purpose:** Post-processes generated content to normalize citations, convert languages, and ensure LaTeX formula compatibility with KaTeX renderer.

**Processing Tasks:**

1. **Citation Normalization:**
   - Convert `([BIBKEY1], [BIBKEY2])` or `([BIBKEY1, BIBKEY2])` to `["BIBKEY1", "BIBKEY2"]`
   - Remove redundant parentheses and brackets
   - Consolidate multiple citations
   - No new citations added

2. **Language Conversion:**
   - Convert all languages to Chinese (for Chinese version)
   - Preserve technical terms and abbreviations
   - Maintain meaning and completeness

3. **Formula Validation:**
   - Check LaTeX syntax and bracket completeness
   - Convert to KaTeX-compatible format
   - Remove unsupported macro packages

**Input Variables:**
- `{content}`: Raw generated content

**Output Format:** Content wrapped in `markdown` delimiters.

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:594-604]() (English), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:594-604]() (Chinese)

**Special Note:** According to `model_config.json`, this is the only operation that uses the `o3-mini` model, while others use `gemini-2.0-flash-thinking`.

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:594-604]()

### CHART_PROMPT

**Purpose:** Analyzes complete survey content to create Markdown tables and Mermaid diagrams that enhance readability and information presentation.

**Input Variables:**
- `{content}`: Complete survey content

**Requirements:**

1. **Balance and Distribution:**
   - Appropriate width/length balance for each chart
   - One or two charts per section (not all sections need charts)
   - Charts dispersed evenly throughout article

2. **Chart Quality:**
   - Accurate keywords summarizing sections
   - Appropriate chart type for information
   - Single core idea connecting all parts of each chart

**Output Specifications:**

Each chart includes:
- **Section Title:** Where chart will be placed
- **Position Sentence:** Exact sentence before which chart appears
- **Figure Title:** Chart caption
- **Code:** Either Mermaid diagram or Markdown table

**Mermaid Requirements:**
- Strict syntax compliance
- Node labels quoted with `""`
- Valid bracket usage

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:606-648]() (English), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:606-648]() (Chinese)

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:606-648]()

**Content Generation Flow Through Orchestra Prompts**

```mermaid
graph TB
    Digests["Paper Digests<br/>(from SINGLE_DIGEST_PROMPT)"]
    Outline["Final Outline<br/>(from refinement cycle)"]
    
    subgraph Decode["Decode Pipeline: Bottom-Up Generation"]
        LeafLevel["ORCHESTRA_PROMPT<br/>Generate leaf sections<br/>(lowest-level subsections)"]
        ParentLevel["SUMMARY_PROMPT<br/>Generate parent sections<br/>(synthesize children)"]
        Hierarchy["Hierarchical Assembly<br/>(repeat for each level)"]
    end
    
    subgraph PostProcess["Post-Processing"]
        Polish["POLISH_PROMPT<br/>Normalize citations<br/>Convert language<br/>Fix formulas"]
        Charts["CHART_PROMPT<br/>Generate figures<br/>Create tables"]
    end
    
    RawSurvey["Raw Survey Content"]
    FinalSurvey["Final Polished Survey"]
    
    Digests --> LeafLevel
    Outline --> LeafLevel
    LeafLevel --> ParentLevel
    ParentLevel --> Hierarchy
    Hierarchy -->|Continue up tree| ParentLevel
    Hierarchy -->|Complete| RawSurvey
    
    RawSurvey --> Polish
    Polish --> Charts
    Charts --> FinalSurvey
```

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:502-648]()

## Search Category Prompts

Search prompts guide the LLM-powered web search system used during data acquisition when topic-based input is provided.

### QUERY_EXPAND_PROMPT_WITH_ABSTRACT

**Purpose:** Generates diverse search queries based on survey topic and abstract to retrieve comprehensive information for report writing.

**Input Variables:**
- `{topic}`: Survey topic
- `{abstract}`: Survey requirements and guidelines

**Key Strategy:** Decompose vague concepts into specific sub-concepts. For example, "foreign" becomes specific countries/regions relevant to the topic domain.

**Output Format:**
```markdown
query_content;
query_content;
```

Semicolon-delimited queries in markdown code block.

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:698-706]() (English), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:698-706]() (Chinese)

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:698-706]()

### QUERY_EXPAND_PROMPT_WITHOUT_ABSTRACT

**Purpose:** Same as `QUERY_EXPAND_PROMPT_WITH_ABSTRACT` but without abstract guidance, used when only topic is provided.

**Input Variables:**
- `{topic}`: Survey topic

**Output Format:** Identical to the "with abstract" variant.

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:707-714]() (English), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:707-714]() (Chinese)

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:707-714]()

### LLM_CHECK_PROMPT

**Purpose:** Performs self-verification of generated search queries, checking for topic relevance, domain overlap, and opportunities for further decomposition.

**Input Variables:**
- `{queries}`: Previously generated query list

**Verification Criteria:**
- Is each query closely related to report topic?
- Are query domains non-overlapping?
- Can queries be further decomposed into specific technologies, companies, or experts?

**Output Format (if modifications needed):**
```
AI's judgment: "{modification rationale}"
Current round output queries: query_1,query_2,...,query_n
```

**Output Format (if acceptable):**
```
AI's judgment: No modification needed.
Current round output queries: query_1,query_2,...,query_n
```

**Stop Condition:** `QUERY_REFINE_STOP_FLAG = "无需修改"` (Chinese: "No modification needed")

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:720-721]() (English), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:720-721]() (Chinese)

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:720-721]()

### SNIPPET_FILTER_PROMPT

**Purpose:** Evaluates relevance between search result snippets and survey topic to filter out irrelevant pages before full crawling.

**Input Variables:**
- `{topic}`: Survey topic
- `{snippet}`: Web page snippet from search results

**Scoring:** 0-100 relevance score where:
- 0 = Completely irrelevant
- 100 = Completely relevant

**Output Format:**
```
Rationale: ...
Relevance Score: <SCORE>89</SCORE>
```

**Usage:** Filters search results before passing URLs to `AsyncCrawler`, reducing unnecessary crawling operations.

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:723-735]() (English), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:723-735]() (Chinese)

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:723-735]()

## Crawl Category Prompts

Crawl prompts guide content extraction and quality assessment during asynchronous web crawling operations.

### PAGE_REFINE_PROMPT

**Purpose:** Extracts and cleans main content from raw crawled web pages, removing noise like images, ads, and repetitive characters while preserving topic-relevant information.

**Input Variables:**
- `{topic}`: Survey topic
- `{raw_content}`: Raw HTML content from crawler

**Processing Requirements:**
- Output main body text only
- Remove image links, URL links, advertisements
- Remove meaningless repetitive characters
- **No summarization:** Preserve all topic-relevant information

**Output Format:**
```
Title: <TITLE>extracted title</TITLE>
Filtered text: <CONTENT>cleaned content</CONTENT>
```

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:739-747]() (English), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:739-747]() (Chinese)

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:739-747]()

### SIMILARITY_PROMPT

**Purpose:** Assesses quality of crawled content along two dimensions to determine its value for survey writing.

**Input Variables:**
- `{topic}`: Survey topic
- `{content}`: Extracted page content

**Evaluation Dimensions:**

1. **Relevance to Topic:**
   - Can content be considered a sub-topic for expansion?

2. **Content Quality:**
   - Text length (very short = lower value)
   - Presence of garbled text
   - Overall text quality

**Scoring:** 0-100 for each dimension, then averaged for final score.

**Output Format:**
```
Rationale: ...
Similarity Score: <SCORE>89</SCORE>
```

**Usage:** Final quality gate before adding crawled content to survey input data. Low-scoring pages are discarded.

**Code Location:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:749-766]() (English), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:749-766]() (Chinese)

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:749-766]()

**Search and Crawl Prompt Flow**

```mermaid
graph TB
    Topic["Survey Topic<br/>+ Optional Abstract"]
    
    subgraph Search["Search Phase (LLM_search)"]
        Expand1["QUERY_EXPAND_PROMPT_WITH_ABSTRACT<br/>or<br/>QUERY_EXPAND_PROMPT_WITHOUT_ABSTRACT"]
        Check["LLM_CHECK_PROMPT<br/>Verify and refine queries"]
        SearchAPI["Execute web search<br/>(Google/Baidu/Bing)"]
        FilterSnippet["SNIPPET_FILTER_PROMPT<br/>Score snippet relevance"]
    end
    
    subgraph Crawl["Crawl Phase (AsyncCrawler)"]
        FetchPage["Fetch page content<br/>(10 concurrent workers)"]
        Refine["PAGE_REFINE_PROMPT<br/>Extract clean content"]
        Score["SIMILARITY_PROMPT<br/>Quality assessment"]
    end
    
    FilteredURLs["Filtered URLs<br/>(high relevance)"]
    QualityContent["Quality Content<br/>(high similarity)"]
    
    Topic --> Expand1
    Expand1 --> Check
    Check -->|Needs refinement| Expand1
    Check -->|Queries OK| SearchAPI
    SearchAPI --> FilterSnippet
    FilterSnippet --> FilteredURLs
    
    FilteredURLs --> FetchPage
    FetchPage --> Refine
    Refine --> Score
    Score --> QualityContent
```

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:698-766]()

## Prompt Format Specifications

All prompts in the system follow consistent formatting conventions to ensure reliable LLM output parsing.

### Citation Format

All prompts enforce strict citation formatting:
- Bibkeys enclosed in brackets: `["BIBKEY1", "BIBKEY2"]`
- No parentheses: `([BIBKEY1])` is incorrect
- No separation: `[BIBKEY1], [BIBKEY2]` should be `["BIBKEY1", "BIBKEY2"]`
- Specific citations required: Generic terms like "all papers" prohibited

### Delimiter Patterns

Prompts use consistent delimiters for output extraction:

| Delimiter Pattern | Usage | Example Prompts |
|------------------|-------|-----------------|
| ` ```markdown\n...\n``` ` | Structured outline/content | `INIT_OUTLINE_PROMPT`, `ORCHESTRA_PROMPT` |
| ` ```suggestion\n...\n``` ` | Refinement suggestions | `DIGEST_BASE_PROMPT`, `OUTLINE_CONVOLUTION_PROMPT` |
| ` ```mermaid\n...\n``` ` | Chart code in figures | `CHART_PROMPT` |
| `<SCORE>value</SCORE>` | Numeric scores | `OUTLINE_ENTROPY_PROMPT`, `SIMILARITY_PROMPT` |
| `<TITLE>text</TITLE>` | Extracted titles | `PAGE_REFINE_PROMPT` |
| `<CONTENT>text</CONTENT>` | Extracted content | `PAGE_REFINE_PROMPT` |

### Formula Format

LaTeX formulas must be KaTeX-compatible:
- Inline: `$y = x^2$`
- Block: `$$y = x^2$$`
- No `<FORMULA>` wrapper tags
- Must pass KaTeX syntax validation

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:1-766]()

## Language Support

The system provides full prompt localization through parallel language modules:

### Available Languages

| Language | Module | Environment Value |
|----------|--------|-------------------|
| English | `prompts_en.py` | `PROMPT_LANGUAGE=en` (default) |
| Chinese | `prompts_zh.py` | `PROMPT_LANGUAGE=zh` |

### Language Selection

Set the `PROMPT_LANGUAGE` environment variable before running the pipeline:

```bash
export PROMPT_LANGUAGE=zh
python start_pipeline.py --topic "Your Topic"
```

If `PROMPT_LANGUAGE` is not set or specifies an unavailable language, the system defaults to English with a warning logged.

### Localization Consistency

Both language modules implement identical `PromptsProtocol` interfaces, ensuring:
- Same prompt names across languages
- Same input variables
- Same output formats
- Same delimiter patterns

The Chinese prompts maintain semantic equivalence while adapting to Chinese academic writing conventions.

**Sources:** [LLMxMapReduce_V2/src/prompts/base.py:45-91](), [LLMxMapReduce_V2/src/prompts/prompts_en.py:1-766](), [LLMxMapReduce_V2/src/prompts/prompts_zh.py:1-766]()

## Prompt Usage Summary

The following table maps each prompt to its primary usage context in the processing pipeline:

| Prompt | Module | Stage | Model (typical) | Concurrency |
|--------|--------|-------|-----------------|-------------|
| `GROUP_PROMPT` | `GroupModule` | Hidden: Grouping | gemini-2.0-flash-thinking | Sequential |
| `INIT_OUTLINE_PROMPT` | `SkeletonModule` | Hidden: Outline Init | gemini-2.0-flash-thinking | Parallel (per group) |
| `CONCAT_OUTLINE_PROMPT` | `SkeletonModule` | Hidden: Outline Concat | gemini-2.0-flash-thinking | Sequential |
| `SINGLE_DIGEST_PROMPT` | `DigestModule` | Hidden: Digest Creation | gemini-2.0-flash-thinking | Parallel (per paper) |
| `DIGEST_BASE_PROMPT` | `RefinementModule` | Hidden: Refinement | gemini-2.0-flash-thinking | Sequential |
| `DIGEST_FREE_PROMPT` | `RefinementModule` | Hidden: Refinement | gemini-2.0-flash-thinking | Sequential |
| `OUTLINE_CONVOLUTION_PROMPT` | `RefinementModule` | Hidden: Convolution | gemini-2.0-flash-thinking | Sequential |
| `OUTLINE_ENTROPY_PROMPT` | `RefinementModule` | Hidden: Evaluation | gemini-2.0-flash-thinking | Sequential |
| `MODIFY_OUTLINE_PROMPT` | `RefinementModule` | Hidden: Modification | gemini-2.0-flash-thinking | Sequential |
| `RESIDUAL_MODIFY_OUTLINE_PROMPT` | `RefinementModule` | Hidden: Modification | gemini-2.0-flash-thinking | Sequential |
| `ORCHESTRA_PROMPT` | `OrchestraModule` | Decode: Content Gen | gemini-2.0-flash-thinking | Parallel (per leaf) |
| `SUMMARY_PROMPT` | `OrchestraModule` | Decode: Summarization | gemini-2.0-flash-thinking | Parallel (per parent) |
| `POLISH_PROMPT` | `PolishModule` | Decode: Post-process | o3-mini | Parallel (per section) |
| `CHART_PROMPT` | `FigureModule` | Decode: Figures | gemini-2.0-flash-thinking | Sequential |
| `QUERY_EXPAND_PROMPT_*` | `LLM_search` | Pre-process: Search | gemini-2.0-flash-thinking | Sequential |
| `LLM_CHECK_PROMPT` | `LLM_search` | Pre-process: Validation | gemini-2.0-flash-thinking | Sequential |
| `SNIPPET_FILTER_PROMPT` | `LLM_search` | Pre-process: Filtering | gemini-2.0-flash-thinking | Parallel (per snippet) |
| `PAGE_REFINE_PROMPT` | `AsyncCrawler` | Pre-process: Extraction | gemini-2.0-flash-thinking | Parallel (per page) |
| `SIMILARITY_PROMPT` | `AsyncCrawler` | Pre-process: Scoring | gemini-2.0-flash-thinking | Parallel (per page) |

**Sources:** [LLMxMapReduce_V2/src/prompts/prompts_en.py:1-766](), [LLMxMapReduce_V2/src/prompts/__init__.py:1-42]()

## Adding New Prompts

To add a new prompt to the system:

1. **Update Protocol:** Add the prompt name to `PromptsProtocol` in [LLMxMapReduce_V2/src/prompts/base.py:9-43]()

2. **Implement in Languages:** Add the prompt string constant to both:
   - [LLMxMapReduce_V2/src/prompts/prompts_en.py:1-766]()
   - [LLMxMapReduce_V2/src/prompts/prompts_zh.py:1-766]()

3. **Export in __init__.py:** Add import/export statement to [LLMxMapReduce_V2/src/prompts/__init__.py:1-42]()

4. **Use in Module:** Import and use the prompt in processing modules:
   ```python
   from src.prompts import NEW_PROMPT
   ```

The type checking system will ensure all language implementations provide the new prompt.

**Sources:** [LLMxMapReduce_V2/src/prompts/base.py:1-91](), [LLMxMapReduce_V2/src/prompts/__init__.py:1-42]()

---

