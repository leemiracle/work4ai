<!-- source: DeepWiki mcp.deepwiki.com · repo binary-husky/gpt_academic · page 6 Built-in Plugins · fetched 2026-11-19 -->

# Built-in Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.py](config.py)
- [crazy_functional.py](crazy_functional.py)
- [crazy_functions/crazy_utils.py](crazy_functions/crazy_utils.py)
- [crazy_functions/pdf_fns/parse_pdf.py](crazy_functions/pdf_fns/parse_pdf.py)
- [main.py](main.py)
- [requirements.txt](requirements.txt)
- [toolbox.py](toolbox.py)

</details>



This page documents the built-in plugin ecosystem in GPT Academic, which provides specialized functions beyond basic conversation capabilities. Built-in plugins extend the system with domain-specific workflows for academic research, code analysis, document processing, and intelligent agent tasks.

For information about creating custom plugins, see [Plugin Development](#4). For details on plugin execution mechanics and multi-threading, see [Multi-threaded Request Execution](#3.3).

---

## Plugin Registry and Organization

All built-in plugins are registered through the `get_crazy_functions()` function in [crazy_functional.py](), which returns a dictionary mapping plugin names to their metadata and implementation.

**Plugin Metadata Structure:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `Group` | string | Yes | Category membership (e.g., "对话", "编程", "学术", "智能体") |
| `Color` | string | No | Button variant ("stop", "secondary", "primary") |
| `AsButton` | boolean | No | Whether to show as button (default: True) |
| `Info` | string | No | Description shown in UI tooltips |
| `Function` | callable | Conditional | Legacy function-based implementation |
| `Class` | class | Conditional | Advanced class-based implementation |
| `AdvancedArgs` | boolean | No | Whether plugin requires advanced parameter input |
| `ArgsReminder` | string | No | Hint text for advanced parameter field |

### Plugin Registration Flow

```mermaid
graph TB
    GetCrazyFunctions["get_crazy_functions()"]
    PluginDict["function_plugins dict"]
    Imports["Import plugin modules"]
    
    Imports --> GetCrazyFunctions
    GetCrazyFunctions --> PluginDict
    
    subgraph "Plugin Entries"
        Entry1["'解析整个Python项目': {...}"]
        Entry2["'Arxiv论文翻译': {...}"]
        Entry3["'查互联网后回答': {...}"]
    end
    
    PluginDict --> Entry1
    PluginDict --> Entry2
    PluginDict --> Entry3
    
    subgraph "Metadata Fields"
        Group["Group: '编程' | '学术' | '对话'"]
        Func["Function: HotReload(fn)"]
        Class["Class: AdvancedPluginClass"]
        AsBtn["AsButton: True/False"]
    end
    
    Entry1 --> Group
    Entry1 --> Func
    Entry2 --> Class
    Entry3 --> AsBtn
    
    MainPy["main.py: load plugins"]
    PluginDict --> MainPy
```

**Sources:** [crazy_functional.py:5-762](), [main.py:71-74]()

---

## Plugin Categories

The system organizes plugins into four primary categories:

### Category Distribution

| Category | Chinese Name | Focus Area | Example Plugins |
|----------|--------------|------------|-----------------|
| **Conversation** | 对话 | Chat and general queries | 虚空终端, 查互联网后回答, 保存当前的对话 |
| **Programming** | 编程 | Code analysis and generation | 解析整个Python项目, 注释Python项目, 翻译README或MD |
| **Academic** | 学术 | Research paper workflows | Arxiv论文翻译, PDF论文翻译, 批量总结PDF文档 |
| **Agents** | 智能体 | Advanced autonomous tasks | 多媒体智能体, 动态代码解释器 |

### Category Selection Interface

```mermaid
graph LR
    UI["Plugin Group Selector"]
    
    subgraph "DEFAULT_FN_GROUPS"
        Sel1["'对话'"]
        Sel2["'编程'"]
        Sel3["'学术'"]
        Sel4["'智能体'"]
    end
    
    UI --> Sel1
    UI --> Sel2
    UI --> Sel3
    UI --> Sel4
    
    subgraph "Visible Buttons"
        Btn1["解析整个Python项目"]
        Btn2["Arxiv论文翻译"]
        Btn3["查互联网后回答"]
    end
    
    Sel2 --> Btn1
    Sel3 --> Btn2
    Sel1 --> Btn3
    
    Match["match_group(plugin['Group'], selected_groups)"]
    Sel1 --> Match
    Match --> Visibility["Button Visibility"]
```

**Sources:** [config.py:158](), [main.py:147-158](), [crazy_functional.py:752-761]()

---

## Plugin Types

GPT Academic supports two plugin architectures:

### 1. Legacy Function-Based Plugins

Simple plugins implemented as decorated functions with standardized signatures:

**Signature Pattern:**
```python
@HotReload
def plugin_function(txt, llm_kwargs, plugin_kwargs, chatbot_with_cookie, history, system_prompt, request):
    # Implementation
    yield from update_ui(...)
```

**Examples:**
- `解析一个Python项目` - Analyzes Python source files [crazy_functional.py:9-78]()
- `批量翻译PDF文档` - Batch PDF translation [crazy_functional.py:32]()
- `Markdown英译中` - Markdown translation [crazy_functional.py:30]()

### 2. Advanced Class-Based Plugins

Plugins inheriting from `GptAcademicPluginTemplate` with custom UI generation:

**Required Methods:**
- `get_main_input()` - Define input field configuration
- `get_advanced_input()` - Define advanced parameter fields
- `get_js_code_for_generating_menu()` - Generate JavaScript for secondary UI

**Examples:**
- `Arxiv_Localize` - ArXiv paper translation with custom options [crazy_functional.py:115-122]()
- `NetworkGPT_Wrap` - Internet search integration [crazy_functional.py:245-252]()
- `PDF_Tran` - PDF translation with UI workflow [crazy_functional.py:261-268]()

### Plugin Architecture Comparison

```mermaid
graph TB
    subgraph "Legacy Plugin Flow"
        LegacyBtn["Plugin Button Click"]
        LegacyExec["Direct Function Execution"]
        LegacyFn["@HotReload decorated function"]
        
        LegacyBtn --> LegacyExec
        LegacyExec --> LegacyFn
    end
    
    subgraph "Advanced Plugin Flow"
        AdvBtn["Plugin Button Click"]
        JsMenu["JavaScript Menu Generation"]
        SecondUI["Secondary UI Panel"]
        UserInput["User Confirms Parameters"]
        ClassMethod["Class method execution"]
        
        AdvBtn --> JsMenu
        JsMenu --> SecondUI
        SecondUI --> UserInput
        UserInput --> ClassMethod
    end
    
    subgraph "Common Execution Path"
        ArgsWrapper["ArgsGeneralWrapper"]
        CrazyUtils["crazy_utils.py multi-threading"]
        LLMBridge["bridge_all.py predict()"]
    end
    
    LegacyFn --> ArgsWrapper
    ClassMethod --> ArgsWrapper
    ArgsWrapper --> CrazyUtils
    CrazyUtils --> LLMBridge
```

**Sources:** [crazy_functional.py:247-258](), [main.py:280-297](), [toolbox.py:91-156]()

---

## Academic Document Plugins

### PDF Processing Pipeline

The system provides comprehensive PDF processing capabilities:

| Plugin Name | Function | Input | Output |
|------------|----------|-------|--------|
| **PDF论文翻译** | Translate PDF to Chinese | PDF file path | Translated markdown + HTML |
| **批量总结PDF文档** | Summarize multiple PDFs | Directory path | Summary report |
| **理解PDF文档内容** | Q&A over PDF | PDF + question | Answer based on content |
| **Arxiv论文翻译** | Translate from ArXiv ID | ArXiv ID (e.g., 1812.10695) | Bilingual PDF + markdown |

### PDF Translation Workflow

```mermaid
graph TD
    Input["User Input: ArXiv ID or PDF path"]
    
    Check{{"Input Type?"}}
    Input --> Check
    
    ArxivDownload["arxiv_download()"]
    Check -->|"ArXiv ID"| ArxivDownload
    
    CloudCache["check_gptac_cloud()"]
    ArxivDownload --> CloudCache
    
    CacheHit{{"Cache Hit?"}}
    CloudCache --> CacheHit
    
    LocalFile["Local PDF File"]
    Check -->|"PDF Path"| LocalFile
    
    GrobidParse["parse_pdf() via GROBID"]
    CacheHit -->|"No"| GrobidParse
    LocalFile --> GrobidParse
    
    ArticleDict["article_dict structure"]
    GrobidParse --> ArticleDict
    
    Breakdown["breakdown_text_to_satisfy_token_limit()"]
    ArticleDict --> Breakdown
    
    MultiThread["request_gpt_model_multi_threads()"]
    Breakdown --> MultiThread
    
    Translate["Parallel Translation"]
    MultiThread --> Translate
    
    Markdown["produce_report_markdown()"]
    Translate --> Markdown
    
    HTML["construct_html()"]
    Translate --> HTML
    
    Download["promote_file_to_downloadzone()"]
    Markdown --> Download
    HTML --> Download
    
    Upload["upload_to_gptac_cloud()"]
    CacheHit -->|"Yes"| Download
    Download --> Upload
```

**Sources:** [crazy_functions/pdf_fns/parse_pdf.py:75-172](), [crazy_functional.py:261-268]()

### LaTeX Translation Plugins

| Plugin Name | Capability | Special Features |
|------------|------------|------------------|
| **📚Arxiv论文精细翻译** | Full LaTeX project translation | Cloud caching, side-by-side PDF |
| **📚本地Latex论文精细翻译** | Local LaTeX translation | Custom terminology support |
| **Latex英文纠错+高亮修正位置** | English proofreading | latexdiff integration |
| **英文Latex项目全文润色** | English polishing | Multi-file project support |
| **中文Latex项目全文润色** | Chinese polishing | Preserves LaTeX commands |

**Key Feature - Mask Array System:**

LaTeX plugins use a sophisticated mask array to distinguish translatable text from preservable LaTeX commands:

- `PRESERVE` flag: Keep equations, figures, citations
- `TRANSFORM` flag: Translate body text
- Token-aware splitting maintains mask boundaries

**Sources:** [crazy_functional.py:350-384]()

---

## Code Analysis Plugins

### Source Code Processing

```mermaid
graph TB
    subgraph "Language-Specific Parsers"
        Python["解析整个Python项目"]
        Java["解析整个Java项目"]
        Cpp["解析整个C++项目"]
        Go["解析整个Go项目"]
        Rust["解析整个Rust项目"]
        Frontend["解析整个前端项目"]
    end
    
    subgraph "File Discovery"
        GlobSearch["glob.glob() recursive search"]
        FilterExt["Filter by extension"]
    end
    
    Python --> GlobSearch
    Java --> GlobSearch
    Cpp --> GlobSearch
    
    GlobSearch --> FilterExt
    
    subgraph "Code Analysis Pipeline"
        ReadFiles["Read source files"]
        InputClipping["input_clipping()"]
        MultiThread["request_gpt_model_multi_threads()"]
        Analysis["Parallel LLM analysis"]
    end
    
    FilterExt --> ReadFiles
    ReadFiles --> InputClipping
    InputClipping --> MultiThread
    MultiThread --> Analysis
    
    subgraph "Output Formats"
        MarkdownReport["Markdown report"]
        FunctionComments["Docstring generation"]
    end
    
    Analysis --> MarkdownReport
    Analysis --> FunctionComments
```

### Code Analysis Plugin Matrix

| Plugin | Target | File Extensions | Special Processing |
|--------|--------|-----------------|-------------------|
| **解析整个Python项目** | Python | `.py` | AST-aware splitting |
| **解析整个Java项目** | Java | `.java` | Package structure |
| **解析整个C++项目** | C/C++ | `.cpp, .hpp, .c, .h` | Header-first analysis |
| **解析整个Go项目** | Go | `.go` | Module-aware |
| **解析整个Rust项目** | Rust | `.rs` | Crate structure |
| **解析整个前端项目** | Web | `.js, .ts, .css, .html` | Framework detection |
| **解析Jupyter Notebook** | Jupyter | `.ipynb` | Cell-by-cell processing |

**Sources:** [crazy_functional.py:72-198]()

### Code Comment Generation

The `注释Python项目` plugin demonstrates advanced code modification:

1. **Upload**: User uploads Python source files or zip
2. **Parse**: Extract function/class definitions
3. **Generate**: LLM creates docstrings
4. **Inject**: Insert docstrings into source files
5. **Download**: Provide modified files in download zone

**Sources:** [crazy_functional.py:79-86]()

---

## Internet Search and Web Integration

### Internet_GPT Architecture

The `查互联网后回答` plugin integrates web search with LLM reasoning:

```mermaid
graph TD
    UserQ["User Question"]
    
    OptimizeQ["optimize_search_query()"]
    UserQ --> OptimizeQ
    
    Searxng["Searxng API Search"]
    OptimizeQ --> Searxng
    
    Results["Search Results"]
    Searxng --> Results
    
    Scrape["Web Scraping"]
    Results --> Scrape
    
    JinaAPI{{"JINA_API_KEY?"}}
    Scrape --> JinaAPI
    
    JinaClean["Jina Reader API"]
    JinaAPI -->|"Yes"| JinaClean
    
    BeautifulSoup["BeautifulSoup Parsing"]
    JinaAPI -->|"No"| BeautifulSoup
    
    CleanText["Clean Markdown"]
    JinaClean --> CleanText
    BeautifulSoup --> CleanText
    
    TokenLimit["breakdown_text_to_satisfy_token_limit()"]
    CleanText --> TokenLimit
    
    Context["Assembled Context"]
    TokenLimit --> Context
    
    LLM["predict() with context"]
    Context --> LLM
    
    Answer["Final Answer"]
    LLM --> Answer
```

**Configuration Dependencies:**

- `SEARXNG_URLS`: Array of Searxng instance URLs (load balanced) [config.py:314]()
- `JINA_API_KEY`: Optional Jina Reader for clean markdown extraction [config.py:355]()

**Search Query Optimization:**

The plugin first optimizes the user's question into a search-friendly query using an LLM call, then executes parallel searches across multiple Searxng instances.

**Sources:** [crazy_functional.py:245-252](), [config.py:314](), [config.py:355]()

---

## Conversation Management Plugins

### Conversation Persistence

| Plugin | Function | Storage Format |
|--------|----------|----------------|
| **保存当前的对话** | Export conversation | Markdown file |
| **载入对话历史存档** | Import conversation | Read from markdown |
| **删除所有本地对话历史记录** | Clear all conversations | Delete from `PATH_LOGGING` |

### Conversation Export Flow

```mermaid
graph LR
    Chatbot["chatbot: List[Tuple]"]
    History["history: List[str]"]
    
    Wrapper["Conversation_To_File_Wrap.main()"]
    Chatbot --> Wrapper
    History --> Wrapper
    
    WriteHistory["write_history_to_file()"]
    Wrapper --> WriteHistory
    
    Markdown["Markdown formatted output"]
    WriteHistory --> Markdown
    
    LogFolder["PATH_LOGGING/{user}/"]
    Markdown --> LogFolder
    
    Promote["promote_file_to_downloadzone()"]
    LogFolder --> Promote
    
    Download["Download Zone"]
    Promote --> Download
```

**File Naming Convention:**
- Format: `GPT-Academic-YYYY-MM-DD-HH-MM-SS.md`
- Location: `PATH_LOGGING/{username}/` [config.py:330]()

**Sources:** [crazy_functional.py:230-237](), [toolbox.py:314-346]()

---

## Image Generation Plugins

### DALL-E Integration

The system provides three DALL-E plugins:

| Plugin | Model | Capability |
|--------|-------|------------|
| **🎨图片生成 (DALLE2/DALLE3)** | DALL-E 2/3 | Generate images from text |
| **🎨图片修改_DALLE2** | DALL-E 2 | Edit existing images |

**Prerequisites:**
- Switch to GPT-series model (gpt-3.5-turbo, gpt-4, etc.)
- Valid OpenAI API key with DALL-E access

### Image Generation Workflow

```mermaid
graph TB
    Input["Text prompt from user"]
    
    ClassMenu["ImageGen_Wrap menu"]
    Input --> ClassMenu
    
    SelectModel["Select DALL-E 2 or 3"]
    ClassMenu --> SelectModel
    
    SelectSize["Select image size"]
    SelectModel --> SelectSize
    
    APICall["OpenAI Images API"]
    SelectSize --> APICall
    
    URL["Temporary image URL"]
    APICall --> URL
    
    Download["Download to local"]
    URL --> Download
    
    PromoteFile["promote_file_to_downloadzone()"]
    Download --> PromoteFile
    
    Chatbot["Display in chatbot"]
    PromoteFile --> Chatbot
```

**Advanced Options:**
- `ImageGen_Wrap` provides dropdown for model selection
- Size options: 256x256, 512x512, 1024x1024 (DALL-E 2); 1024x1024, 1792x1024, 1024x1792 (DALL-E 3)
- Quality settings for DALL-E 3: standard, hd

**Sources:** [crazy_functional.py:398-420]()

---

## Multimedia and Specialized Plugins

### Audio Processing

| Plugin | Input | Processing | Output |
|--------|-------|-----------|--------|
| **批量总结音视频** | Audio/video files (mp3, mp4, m4a, wav) | Whisper-1 transcription | Text summary |
| **实时语音对话** | Microphone stream | Real-time ASR + TTS | Voice conversation |

**Audio Dependencies:**

When `ENABLE_AUDIO = True` in config:
- `ALIYUN_TOKEN`, `ALIYUN_APPKEY`: Alibaba Cloud ASR [config.py:238-241]()
- `TTS_TYPE`: Edge TTS, GPT-SoVITS, or disabled [config.py:245]()

**Sources:** [crazy_functional.py:488-506](), [crazy_functional.py:604-621]()

### Knowledge Base Plugins

Vector database integration for persistent knowledge:

| Plugin | Operation | Storage |
|--------|-----------|---------|
| **构建知识库** | Index documents into vectorstore | Persistent vector DB |
| **知识库文件注入** | Query indexed knowledge | RAG retrieval |
| **Rag智能召回** | Conversational RAG | Context-aware answers |

**Storage Location:** Knowledge bases are stored with unique IDs (default: "default")

**Sources:** [crazy_functional.py:546-581]()

### Multi-Model Query

The `询问多个GPT模型` plugin enables parallel querying:

```mermaid
graph TB
    Question["User Question"]
    
    ModelSel["MULTI_QUERY_LLM_MODELS"]
    Question --> ModelSel
    
    Split["Split by '&'"]
    ModelSel --> Split
    
    subgraph "Parallel Execution"
        Thread1["Thread: gpt-3.5-turbo"]
        Thread2["Thread: gpt-4"]
        Thread3["Thread: chatglm3"]
    end
    
    Split --> Thread1
    Split --> Thread2
    Split --> Thread3
    
    Collect["Collect all responses"]
    Thread1 --> Collect
    Thread2 --> Collect
    Thread3 --> Collect
    
    Compare["Side-by-side comparison"]
    Collect --> Compare
```

**Configuration:** [config.py:162]()

**Sources:** [crazy_functional.py:269-274](), [crazy_functional.py:467-484]()

---

## Plugin Execution Mechanics

### Hot Reload System

The `@HotReload` decorator enables plugin code updates without server restart:

**Mechanism:**
1. `PLUGIN_HOT_RELOAD = True` in config [config.py:343]()
2. `importlib.reload()` reloads module on each call [toolbox.py:254-275]()
3. `inspect.getmodule()` retrieves fresh function reference

### Multi-threading Integration

Plugins leverage `request_gpt_model_multi_threads_with_very_awesome_ui_and_high_efficiency()`:

**Key Features:**
- Configurable worker pool (`DEFAULT_WORKER_NUM`, default: 8) [config.py:87]()
- Watchdog timeout detection (5 seconds) [crazy_functions/crazy_utils.py:243]()
- Automatic token overflow handling [crazy_functions/crazy_utils.py:263-283]()
- Visual progress indicators with scrolling text [crazy_functions/crazy_utils.py:329]()

### Plugin Execution Context

```mermaid
graph TB
    UI["User clicks plugin button"]
    
    CheckClass{{"Has 'Class'?"}}
    UI --> CheckClass
    
    JSLaunch["JavaScript: run_advanced_plugin_launch_code()"]
    CheckClass -->|"Yes"| JSLaunch
    
    SecondMenu["Secondary menu UI"]
    JSLaunch --> SecondMenu
    
    DirectExec["JavaScript: run_classic_plugin_via_id()"]
    CheckClass -->|"No"| DirectExec
    
    ArgsWrapper["ArgsGeneralWrapper()"]
    SecondMenu --> ArgsWrapper
    DirectExec --> ArgsWrapper
    
    LockCheck{{"cookies['lock_plugin']?"}}
    ArgsWrapper --> LockCheck
    
    LockedExec["Execute locked plugin"]
    LockCheck -->|"Set"| LockedExec
    
    NormalExec["Execute requested plugin"]
    LockCheck -->|"None"| NormalExec
    
    PluginFn["Plugin function/method"]
    NormalExec --> PluginFn
    LockedExec --> PluginFn
    
    UpdateUI["yield from update_ui()"]
    PluginFn --> UpdateUI
    
    ReportGen["on_report_generated()"]
    UpdateUI --> ReportGen
```

**Lock Plugin Feature:**

Some plugins set `cookies['lock_plugin']` to maintain state across multiple interactions. This prevents accidentally invoking other plugins when the current workflow requires multi-step interaction.

**Sources:** [toolbox.py:134-155](), [main.py:247-297]()

---

## Advanced Plugin Features

### Custom Advanced Arguments

Plugins with `AdvancedArgs = True` display an additional input field:

**Example - Jupyter Notebook Parser:**
```python
"解析Jupyter Notebook文件": {
    "AdvancedArgs": True,
    "ArgsReminder": "若输入0，则不解析notebook中的Markdown块",
    ...
}
```

**Use Cases:**
- Custom translation instructions (LaTeX plugins) [crazy_functional.py:355-369]()
- File type filters (code analysis) [crazy_functional.py:458]()
- Model selection (multi-model query) [crazy_functional.py:477]()

### Plugin-Specific Configuration

Some plugins require dedicated config variables:

| Plugin | Config Variables |
|--------|------------------|
| PDF Translation | `GROBID_URLS`, `MATHPIX_APPID`, `DOC2X_API_KEY` |
| Internet Search | `SEARXNG_URLS`, `JINA_API_KEY` |
| Audio | `ENABLE_AUDIO`, `ALIYUN_TOKEN`, `TTS_TYPE` |
| Multi-model | `MULTI_QUERY_LLM_MODELS` |
| ArXiv Translation | `ARXIV_CACHE_DIR` |

**Sources:** [config.py:284-360]()

### Cloud Caching Integration

ArXiv and LaTeX translation plugins support community caching:

**Flow:**
1. Check `check_gptac_cloud()` for existing translation
2. If miss, translate and upload via `upload_to_gptac_cloud()`
3. Philosophy: "人人为我，我为人人" (everyone for me, me for everyone)

**Cache Location:** `https://agent-matrix.com` (external service)

**Sources:** [crazy_functional.py:115-122]()

---

## Plugin Categorization Reference

### Complete Plugin List by Category

**对话 (Conversation):**
- 虚空终端, 查互联网后回答, 询问多个GPT模型, 保存当前的对话, 载入对话历史存档, 删除所有本地对话历史记录, 清除所有缓存文件, 生成多种Mermaid图表, Rag智能召回, 实时语音对话, 交互功能模板Demo函数, 🎨图片生成, 🎨图片修改_DALLE2

**编程 (Programming):**
- 解析整个Python项目, 注释Python项目, 翻译README或MD, 批量Markdown中译英, 解析整个Matlab项目, 解析整个C++项目, 解析整个Go项目, 解析整个Rust项目, 解析整个Java项目, 解析整个前端项目, 解析整个Lua项目, 解析整个CSharp项目, 解析Jupyter Notebook文件, 批量生成函数注释, 解析项目源代码

**学术 (Academic):**
- Arxiv论文翻译, PDF论文翻译, 批量总结Word文档, 批量总结PDF文档, 理解PDF文档内容, 英文Latex项目全文润色, 中文Latex项目全文润色, Latex英文纠错+高亮修正位置, 📚Arxiv论文精细翻译, 📚本地Latex论文精细翻译, PDF翻译中文并重新编译PDF, 批量文件询问, 读Tex论文写摘要, 谷歌学术检索助手, 精准翻译PDF文档（NOUGAT）, 一键下载arxiv论文并翻译摘要, 速读论文

**智能体 (Agents):**
- 多媒体智能体, 动态代码解释器, 数学动画生成

**Sources:** [crazy_functional.py:57-762]()

---

