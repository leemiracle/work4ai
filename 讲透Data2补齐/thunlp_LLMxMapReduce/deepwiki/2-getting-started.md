<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/LLMxMapReduce · page 2 Getting Started · fetched 2026-11-22 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LLMxMapReduce_V2/evaluation/agents/judge.py](LLMxMapReduce_V2/evaluation/agents/judge.py)
- [LLMxMapReduce_V2/requirements.txt](LLMxMapReduce_V2/requirements.txt)
- [LLMxMapReduce_V2/scripts/pipeline_start.sh](LLMxMapReduce_V2/scripts/pipeline_start.sh)
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py](LLMxMapReduce_V2/src/decode/decode_pipeline.py)
- [LLMxMapReduce_V2/src/logger.py](LLMxMapReduce_V2/src/logger.py)
- [LLMxMapReduce_V2/src/prompts/__init__.py](LLMxMapReduce_V2/src/prompts/__init__.py)
- [LLMxMapReduce_V2/src/prompts/base.py](LLMxMapReduce_V2/src/prompts/base.py)
- [README.md](README.md)

</details>



This page provides step-by-step instructions for setting up and running **LLMxMapReduce V2** for the first time. It covers dependency installation, environment configuration, and executing your first survey generation pipeline.

**Scope**: This guide focuses exclusively on LLMxMapReduce V2, the convolutional test-time scaling implementation. For V1 (structured information protocol), see the V1-specific documentation. For V3 (multi-agent system with MCP servers), see [Multi-Agent System](#3.4).

---

## Installation and Requirements

### Prerequisites

LLMxMapReduce V2 requires:
- Python 3.11
- Conda or Miniconda for environment management
- Access to LLM APIs (OpenAI-compatible or Google Gemini)
- Internet connection for web search and crawling (optional, for topic-based generation)

### Environment Setup

**Step 1: Create and Activate Python Environment**

```bash
cd LLMxMapReduce_V2
conda create -n llm_mr_v2 python=3.11
conda activate llm_mr_v2
```

**Step 2: Install Python Dependencies**

All required packages are listed in `requirements.txt`:

```bash
pip install -r requirements.txt
```

The core dependencies include:

| Package | Purpose |
|---------|---------|
| `openai` | OpenAI API client for LLM requests |
| `google-genai` | Google Gemini API client |
| `tenacity` | Retry logic with exponential backoff |
| `crawl4ai==0.4.248` | Web crawling framework |
| `gevent` | Asynchronous I/O and greenlet-based concurrency |
| `nest_asyncio` | Nested asyncio event loop support |
| `nltk` | Natural language processing for evaluation |
| `transformers` | Tokenization utilities |

**Step 3: Install Playwright Browser**

The `AsyncCrawler` component requires Playwright's Chromium browser for web page rendering:

```bash
python -m playwright install --with-deps chromium
```

**Step 4: Download NLTK Data**

Required for the evaluation system's sentence tokenization:

```python
import nltk
nltk.download('punkt_tab')
```

**Step 5: Configure Library Path**

Set `LD_LIBRARY_PATH` to ensure CUDA libraries are found (required for some dependencies):

```bash
# For standard Anaconda
export LD_LIBRARY_PATH=${HOME}/anaconda3/envs/llm_mr_v2/lib/python3.11/site-packages/nvidia/nvjitlink/lib:${LD_LIBRARY_PATH}

# For Miniconda, replace 'anaconda3' with 'miniconda3'
export LD_LIBRARY_PATH=${HOME}/miniconda3/envs/llm_mr_v2/lib/python3.11/site-packages/nvidia/nvjitlink/lib:${LD_LIBRARY_PATH}
```

**Step 6: Set Python Path**

Ensure the project root is in `PYTHONPATH` for module imports:

```bash
export PYTHONPATH=$(pwd):${PYTHONPATH}
```

```mermaid
flowchart TD
    Start["Start Installation"]
    CreateEnv["conda create -n llm_mr_v2 python=3.11"]
    ActivateEnv["conda activate llm_mr_v2"]
    PipInstall["pip install -r requirements.txt"]
    Playwright["python -m playwright install --with-deps chromium"]
    NLTK["Python: nltk.download('punkt_tab')"]
    EnvVars["Export LD_LIBRARY_PATH<br/>Export PYTHONPATH"]
    Complete["Installation Complete"]
    
    Start --> CreateEnv
    CreateEnv --> ActivateEnv
    ActivateEnv --> PipInstall
    PipInstall --> Playwright
    Playwright --> NLTK
    NLTK --> EnvVars
    EnvVars --> Complete
```

**Installation Flow Diagram**: Shows the sequential steps from environment creation through final configuration.

**Sources**: 
- [README.md:32-49]()
- [LLMxMapReduce_V2/requirements.txt:1-13]()

---

## Configuration

### Environment Variables

LLMxMapReduce V2 requires several environment variables for API access and system configuration. These must be set before running the pipeline.

**Required API Keys:**

```bash
# OpenAI API (required when using infer_type="openai")
export OPENAI_API_KEY="sk-your-openai-key-here"
export OPENAI_API_BASE="https://api.openai.com/v1"  # Or your custom endpoint

# Google API (required when using infer_type="google")
export GOOGLE_API_KEY="your-google-api-key-here"

# SERP API (required for topic-based generation with web search)
export SERP_API_KEY="your-serpapi-key-here"
```

The `SERP_API_KEY` enables web search functionality through SerpAPI. Obtain a key from [https://serpapi.com](https://serpapi.com). This is only required if you plan to use topic-based generation; file-based generation does not need it.

**Optional Configuration:**

```bash
# Prompt language selection (default: "en")
export PROMPT_LANGUAGE="zh"  # Use Chinese prompts
export PROMPT_LANGUAGE="en"  # Use English prompts
```

The `PromptManager` singleton loads language-specific prompts based on this variable [LLMxMapReduce_V2/src/prompts/base.py:45-77](). Supported values: `"en"` (English), `"zh"` (Chinese).

```mermaid
flowchart LR
    subgraph EnvVars["Environment Variables"]
        OPENAI_KEY["OPENAI_API_KEY"]
        OPENAI_BASE["OPENAI_API_BASE"]
        GOOGLE_KEY["GOOGLE_API_KEY"]
        SERP_KEY["SERP_API_KEY"]
        PROMPT_LANG["PROMPT_LANGUAGE"]
    end
    
    subgraph Components["System Components"]
        OpenAIReq["OpenAIRequest"]
        GoogleReq["GoogleRequest"]
        LLMSearch["LLM_search"]
        PromptMgr["PromptManager"]
    end
    
    OPENAI_KEY --> OpenAIReq
    OPENAI_BASE --> OpenAIReq
    GOOGLE_KEY --> GoogleReq
    SERP_KEY --> LLMSearch
    PROMPT_LANG --> PromptMgr
    
    PromptMgr --> PromptsEN["prompts_en.py"]
    PromptMgr --> PromptsZH["prompts_zh.py"]
```

**Environment Variable Usage**: Shows how different environment variables are consumed by system components.

### Model Configuration

The `model_config.json` file specifies which LLM models to use for each processing stage. Located at `LLMxMapReduce_V2/config/model_config.json`, it defines models for three pipeline stages:

**Configuration Structure:**

```json
{
  "encode": {},
  "hidden": {
    "group": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "init_outline": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "concat_outline": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "single_digest": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "digest_base": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "digest_free": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "modify_outline": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "outline_convolution": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "outline_entropy": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "residual_modify_outline": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"}
  },
  "decode": {
    "orchestra": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "summary": {"infer_type": "google", "model": "gemini-2.0-flash-thinking"},
    "polish": {"infer_type": "openai", "model": "o3-mini"}
  }
}
```

**Configuration Parameters:**

| Parameter | Values | Description |
|-----------|--------|-------------|
| `infer_type` | `"openai"`, `"google"` | Selects API provider |
| `model` | Model name string | Specific model identifier |

**Supported `infer_type` Values:**

- `"openai"`: Uses `OpenAIRequest` client [src/utils/openai.py](). Supports OpenAI models (GPT-4, o3-mini) and OpenAI-compatible APIs (vLLM, custom endpoints).
- `"google"`: Uses `GoogleRequest` client [src/utils/google.py](). Supports Google Gemini models (gemini-2.0-flash-thinking, gemini-flash).

**Important Notes:**

⚠️ **Strongly recommended**: Use `gemini-2.0-flash-thinking` for all operations except `polish`, which should use `o3-mini`. The system has been tested primarily with these models, and other configurations may encounter compatibility issues.

⚠️ **API consumption**: This framework makes hundreds of concurrent API calls. Local model deployments are not recommended due to high throughput requirements.

**Crawling Configuration:**

The web crawling process also requires LLM configuration, specified directly in code at [LLMxMapReduce_V2/src/start_pipeline.py](). Modify the `infer_type` and `model` parameters in the `LLM_search` and `AsyncCrawler` initialization calls to match your preferred API provider.

**Sources**:
- [README.md:46-67]()
- [LLMxMapReduce_V2/src/prompts/base.py:45-91]()
- [LLMxMapReduce_V2/src/prompts/__init__.py:1-42]()

---

## Quick Start Guide

### Command-Line Interface

The primary entry point is the `pipeline_start.sh` script, which wraps `start_pipeline.py` with logging and environment setup.

**Basic Syntax:**

```bash
cd LLMxMapReduce_V2
bash scripts/pipeline_start.sh <TOPIC_OR_INPUT> <OUTPUT_FILE>
```

### Topic-Based Generation

Generate a survey from web-crawled papers based on a research topic.

**Example: Generate AI Safety Survey**

```bash
bash scripts/pipeline_start.sh \
  "AI Safety and Alignment" \
  output/ai_safety_survey.jsonl
```

**What Happens:**

1. **Query Expansion** [src/LLM_search.py](): LLM generates 3-5 search queries from the topic
2. **Web Search**: Queries sent to SERP API (Google/Bing/Baidu)
3. **Snippet Filtering**: LLM filters search snippets for relevance
4. **Async Crawling** [src/async_crawl.py](): 10 concurrent workers fetch paper content
5. **Pipeline Processing**: Papers flow through Encode → Hidden → Decode stages
6. **Output**: Survey written to `output/ai_safety_survey.jsonl`

**Command-Line Arguments (Topic Mode):**

| Argument | Example | Description |
|----------|---------|-------------|
| `--topic` | `"AI Safety"` | Research topic (triggers web search) |
| `--output_file` | `output/survey.jsonl` | Output file path |
| `--config_file` | `config/model_config.json` | Model configuration (default shown) |
| `--block_count` | `1` | Number of refinement iterations |
| `--data_num` | `1` | Number of surveys to generate |

### File-Based Generation

Generate a survey from pre-collected papers (bypasses web search).

**Example: Generate from Custom Papers**

```bash
bash scripts/pipeline_start.sh \
  --input_file data/my_papers.jsonl \
  --output_file output/custom_survey.jsonl
```

**Input File Format:**

The input JSONL file must contain one JSON object per line with this structure:

```json
{
  "title": "Survey on Large Language Models",
  "papers": [
    {
      "title": "Attention Is All You Need",
      "abstract": "The dominant sequence transduction models...",
      "txt": "Full paper text content here..."
    },
    {
      "title": "BERT: Pre-training of Deep Bidirectional Transformers",
      "abstract": "We introduce a new language representation model...",
      "txt": "Full paper text..."
    }
  ]
}
```

**Field Requirements:**

| Field | Required | Description |
|-------|----------|-------------|
| `title` | Yes | Survey title to generate |
| `papers` | Yes | Array of reference papers |
| `papers[].title` | Yes | Paper title |
| `papers[].txt` | Yes | Full paper content |
| `papers[].abstract` | No | Paper abstract (if missing, extracted from `txt`) |

**Command-Line Arguments (File Mode):**

| Argument | Example | Description |
|----------|---------|-------------|
| `--input_file` | `data/papers.jsonl` | Input file with papers |
| `--output_file` | `output/survey.jsonl` | Output file path |
| `--config_file` | `config/model_config.json` | Model configuration |
| `--block_count` | `1` | Refinement iterations |
| `--data_num` | `1` | Number of input surveys to process |

**Important**: When using `--input_file`, do NOT specify `--topic`. These are mutually exclusive modes.

```mermaid
flowchart TD
    Start["pipeline_start.sh"]
    
    CheckMode{"Mode?"}
    
    subgraph TopicMode["Topic-Based Generation"]
        QueryExp["Query Expansion<br/>(LLM_search)"]
        WebSearch["Web Search<br/>(SERP API)"]
        SnippetFilter["Snippet Filtering<br/>(LLM)"]
        AsyncCrawl["Async Crawling<br/>(10 workers)"]
        DataAcq["Papers Collected"]
    end
    
    subgraph FileMode["File-Based Generation"]
        LoadJSON["Load JSONL File"]
        ParsePapers["Extract Papers"]
        FileData["Papers Loaded"]
    end
    
    subgraph Pipeline["Core Pipeline"]
        Encode["EncodePipeline"]
        Hidden["HiddenPipeline<br/>(Grouping, Skeleton, Digest)"]
        Decode["DecodePipeline<br/>(Orchestra, Polish, Chart)"]
    end
    
    Output["Output JSONL<br/>(./output/*)"]
    MD["Markdown Files<br/>(output_to_md.py)"]
    
    Start --> CheckMode
    CheckMode -->|"--topic"| QueryExp
    CheckMode -->|"--input_file"| LoadJSON
    
    QueryExp --> WebSearch
    WebSearch --> SnippetFilter
    SnippetFilter --> AsyncCrawl
    AsyncCrawl --> DataAcq
    
    LoadJSON --> ParsePapers
    ParsePapers --> FileData
    
    DataAcq --> Encode
    FileData --> Encode
    
    Encode --> Hidden
    Hidden --> Decode
    Decode --> Output
    Output --> MD
```

**Pipeline Execution Flow**: Shows the two entry paths (topic-based vs file-based) merging into the unified processing pipeline.

### Understanding Outputs

**Primary Output: JSONL File**

The pipeline writes survey data to the specified output file in JSONL format (one JSON object per line). Each line contains:

```json
{
  "title": "Survey on AI Safety and Alignment",
  "papers": [...],  // Original reference papers
  "content": {
    "root": {
      "title": "Survey Title",
      "sections": [...]  // Hierarchical content tree
    }
  },
  "ref_str": "## References\n[1] Paper Title URL\n...",
  "cite_ratio": 0.95  // Fraction of papers cited
}
```

**Convert to Markdown:**

Use the provided conversion script to generate readable `.md` files:

```bash
python scripts/output_to_md.py output/survey.jsonl output/md/
```

This creates one markdown file per survey in the `output/md/` directory.

**Logging:**

Execution logs are automatically saved to `./output/log/` with timestamps:

```
./output/log/20250115_143022_survey.jsonl.log
```

Log files contain detailed progress information for debugging and monitoring.

**Directory Structure After Execution:**

```
LLMxMapReduce_V2/
├── output/
│   ├── survey.jsonl           # JSONL output
│   ├── md/
│   │   └── survey_001.md      # Converted markdown
│   └── log/
│       └── 20250115_143022_survey.jsonl.log
```

**Sources**:
- [README.md:69-92]()
- [LLMxMapReduce_V2/scripts/pipeline_start.sh:1-17]()
- [LLMxMapReduce_V2/src/decode/decode_pipeline.py:158-163]()

---

## Common Issues and Troubleshooting

### API Key Errors

**Symptom**: `openai.error.AuthenticationError` or `google.api_core.exceptions.PermissionDenied`

**Solution**: Verify environment variables are set correctly:
```bash
echo $OPENAI_API_KEY
echo $GOOGLE_API_KEY
```

### Playwright Installation Issues

**Symptom**: `playwright._impl._api_types.Error: Executable doesn't exist`

**Solution**: Ensure Playwright installed with dependencies:
```bash
python -m playwright install --with-deps chromium
```

### Import Errors

**Symptom**: `ModuleNotFoundError: No module named 'src'`

**Solution**: Ensure `PYTHONPATH` is set before running:
```bash
export PYTHONPATH=$(pwd):${PYTHONPATH}
```

### SERP API Rate Limits

**Symptom**: Web search fails with HTTP 429 errors

**Solution**: Check SERP API account limits at serpapi.com. Consider reducing concurrent search queries or upgrading plan.

### Model Not Found Errors

**Symptom**: `openai.error.InvalidRequestError: The model 'xyz' does not exist`

**Solution**: Verify `model` names in `config/model_config.json` match available models from your API provider. Use `gemini-2.0-flash-thinking` for Google API or `o3-mini` for OpenAI API.

**Sources**:
- [README.md:46-60]()
- [LLMxMapReduce_V2/src/logger.py:1-27]()

---

## Next Steps

After successfully running your first pipeline:

1. **Understand the Architecture**: See [System Overview](#3.1) for detailed explanation of Encode/Hidden/Decode stages
2. **Customize Processing**: See [Processing Modules](#6) to understand and modify grouping, refinement, and generation logic
3. **Evaluate Results**: See [Evaluation System](#8) to assess survey quality using the Judge agent
4. **Optimize Prompts**: See [Prompt Management System](#4.6) to customize or translate prompts
5. **Advanced Configuration**: See [Outline Refinement Strategy](#9.3) to tune the convolutional scaling mechanism

**Sources**: 
- [README.md:29-92]()

---

