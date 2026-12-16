<!-- source: DeepWiki mcp.deepwiki.com · repo binary-husky/gpt_academic · page 5 Document Processing · fetched 2026-11-19 -->

# Document Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crazy_functions/Conversation_To_File.py](crazy_functions/Conversation_To_File.py)
- [crazy_functions/Latex_Function.py](crazy_functions/Latex_Function.py)
- [crazy_functions/Latex_Function_Wrap.py](crazy_functions/Latex_Function_Wrap.py)
- [crazy_functions/crazy_utils.py](crazy_functions/crazy_utils.py)
- [crazy_functions/latex_fns/latex_actions.py](crazy_functions/latex_fns/latex_actions.py)
- [crazy_functions/pdf_fns/parse_pdf.py](crazy_functions/pdf_fns/parse_pdf.py)
- [docs/plugin_with_secondary_menu.md](docs/plugin_with_secondary_menu.md)
- [shared_utils/fastapi_server.py](shared_utils/fastapi_server.py)
- [tests/test_latex_auto_correct.py](tests/test_latex_auto_correct.py)

</details>



## Purpose and Scope

This document covers the document processing subsystem responsible for handling academic papers in PDF and LaTeX formats. The system provides end-to-end workflows for parsing, translating, and recompiling academic documents, with specialized support for mathematical notation, bibliography management, and LaTeX compilation.

For information about the multi-threaded LLM request execution used throughout these pipelines, see [Multi-threaded Request Execution](#3.3). For plugin registration and execution context, see [Plugin System Architecture](#2.3).

The document processing subsystem encompasses four major capabilities:

| Capability | Primary Files | Key Functions |
|------------|--------------|---------------|
| PDF Parsing & Extraction | `crazy_functions/crazy_utils.py`<br/>`crazy_functions/pdf_fns/parse_pdf.py` | `read_and_clean_pdf_text()`<br/>`parse_pdf()` |
| LaTeX Decomposition | `crazy_functions/latex_fns/latex_actions.py` | `Latex精细分解与转化()`<br/>`LatexPaperSplit.split()` |
| Text Segmentation | `crazy_functions/pdf_fns/breakdown_txt.py` | `breakdown_text_to_satisfy_token_limit()` |
| LaTeX Compilation | `crazy_functions/latex_fns/latex_actions.py` | `编译Latex()`<br/>`compile_latex_with_timeout()` |

Sources: [crazy_functions/crazy_utils.py:359-539](), [crazy_functions/latex_fns/latex_actions.py:1-507](), [crazy_functions/pdf_fns/parse_pdf.py:1-172]()

---

## Document Processing Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        ArxivID["ArxivID/URL Input"]
        LocalPDF["Local PDF File"]
        LocalLatex["Local LaTeX Project"]
    end
    
    subgraph "Download & Cache Layer"
        ArxivDownload["arxiv_download()<br/>Latex_Function.py:91-178"]
        CloudCheck["check_gptac_cloud()<br/>latex_actions.py:547-573"]
        ArxivCache["ARXIV_CACHE_DIR<br/>/{arxiv_id}/"]
    end
    
    subgraph "Format Conversion"
        PDF2Tex["pdf2tex_project()<br/>Latex_Function.py:181-244"]
        Mathpix["Mathpix API<br/>PDF→LaTeX"]
        Doc2X["Doc2X API<br/>parse_pdf_via_doc2x()"]
    end
    
    subgraph "PDF Processing Pipeline"
        GrobidParse["parse_pdf()<br/>parse_pdf.py:30-40<br/>GROBID extraction"]
        PDFClean["read_and_clean_pdf_text()<br/>crazy_utils.py:359-539"]
        PDFTranslate["translate_pdf()<br/>parse_pdf.py:75-172"]
    end
    
    subgraph "LaTeX Processing Pipeline"
        FindMain["find_main_tex_file()<br/>latex_toolbox.py"]
        MergeTeX["merge_tex_files()<br/>latex_toolbox.py"]
        LatexSplit["LatexPaperSplit.split()<br/>latex_actions.py:150-168"]
        CreateMask["split_subprocess()<br/>latex_actions.py:19-82<br/>PRESERVE/TRANSFORM mask"]
    end
    
    subgraph "Text Segmentation"
        TokenCount["get_token_num()<br/>using tiktoken encoder"]
        Breakdown["breakdown_text_to_satisfy_token_limit()<br/>breakdown_txt.py"]
        FileGroup["LatexPaperFileGroup<br/>latex_actions.py:171-215"]
    end
    
    subgraph "LLM Translation"
        MultiThread["request_gpt_model_multi_threads<br/>crazy_utils.py:187-355"]
        InputClip["input_clipping()<br/>crazy_utils.py:7-66"]
    end
    
    subgraph "Compilation & Output"
        Compile["编译Latex()<br/>latex_actions.py:347-478"]
        ErrorRecovery["remove_buggy_lines()<br/>latex_actions.py:320-344"]
        LatexDiff["latexdiff<br/>comparison PDF"]
        MergePDF["merge_pdfs()<br/>side-by-side"]
    end
    
    ArxivID --> ArxivDownload
    ArxivDownload --> CloudCheck
    CloudCheck -->|Cache Hit| ArxivCache
    CloudCheck -->|Cache Miss| ArxivDownload
    ArxivDownload --> ArxivCache
    
    LocalPDF --> PDF2Tex
    PDF2Tex --> Mathpix
    PDF2Tex --> Doc2X
    Mathpix --> LocalLatex
    Doc2X --> LocalLatex
    
    LocalPDF --> PDFClean
    LocalPDF --> GrobidParse
    GrobidParse --> PDFTranslate
    PDFTranslate --> MultiThread
    
    LocalLatex --> FindMain
    ArxivCache --> FindMain
    FindMain --> MergeTeX
    MergeTeX --> LatexSplit
    LatexSplit --> CreateMask
    CreateMask --> FileGroup
    
    FileGroup --> TokenCount
    TokenCount --> Breakdown
    Breakdown --> MultiThread
    
    MultiThread --> InputClip
    InputClip --> MultiThread
    
    MultiThread --> Compile
    Compile --> ErrorRecovery
    ErrorRecovery -->|Retry| Compile
    Compile --> LatexDiff
    Compile --> MergePDF
```

**Architecture Overview**: The document processing system implements three primary entry points: ArXiv paper identifiers, local PDF files, and local LaTeX projects. ArXiv papers benefit from a three-tier caching strategy (cloud, local disk, in-memory) to avoid redundant downloads and translations. PDF files can be converted to LaTeX via Mathpix or Doc2X APIs before translation. The LaTeX processing pipeline performs sophisticated decomposition using a character-level mask array to distinguish preservable content (equations, figures) from translatable text, followed by multi-threaded LLM translation and compilation with intelligent error recovery.

Sources: [crazy_functions/Latex_Function.py:91-178](), [crazy_functions/latex_fns/latex_actions.py:1-507](), [crazy_functions/pdf_fns/parse_pdf.py:1-172]()

---

## PDF Processing Pipeline

### PDF Text Extraction

The `read_and_clean_pdf_text()` function implements a sophisticated multi-stage PDF parsing algorithm using the PyMuPDF (`fitz`) library:

```mermaid
graph TB
    OpenPDF["Open PDF with fitz.open()"]
    Stage1["Stage 1: Collect Initial Info<br/>Extract text blocks, fonts, bboxes"]
    Stage2["Stage 2: Identify Main Font<br/>Statistical analysis of font sizes"]
    Stage3["Stage 3: Segment & Merge<br/>Apply font filtering<br/>Paragraph detection"]
    Stage4["Stage 4: Post-processing<br/>Remove short blocks<br/>Merge lowercase starts"]
    
    OpenPDF --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    
    Stage1 -.->|"meta_txt[]<br/>meta_font[]<br/>meta_line[]<br/>meta_span[]"| Stage2
    Stage2 -.->|"main_fsize<br/>give_up_fize_threshold"| Stage3
    Stage3 -.->|"mega_sec[]<br/>sec[]"| Stage4
```

**Stage 1 - Information Collection** [crazy_functions/crazy_utils.py:410-433](): Extracts all text blocks from each page, recording text content, font sizes, and bounding boxes in parallel arrays (`meta_txt`, `meta_font`, `meta_line`, `meta_span`).

**Stage 2 - Main Font Detection** [crazy_functions/crazy_utils.py:434-444](): Performs statistical analysis to identify the main body font size by counting character occurrences per font size. Content with font sizes below `main_fsize * REMOVE_FOOT_FFSIZE_PERCENT` (default 0.95) is classified as footnotes/references and filtered.

**Stage 3 - Segmentation** [crazy_functions/crazy_utils.py:446-478](): Applies `ffsize_same()` comparison (2% tolerance) to merge consecutive blocks with similar font sizes. Implements paragraph detection: blocks ending with `.` and having width <70% of previous block trigger paragraph breaks.

**Stage 4 - Post-processing** [crazy_functions/crazy_utils.py:488-532](): 
- Removes blocks with <100 characters
- Clears redundant newlines  
- Merges blocks starting with lowercase letters (broken paragraphs)
- Converts single newlines to double newlines for Markdown compatibility

| Function | Lines | Purpose |
|----------|-------|---------|
| `primary_ffsize()` | 388-396 | Extract dominant font size from text span |
| `ffsize_same()` | 398-402 | Compare font sizes with 2% tolerance |
| `把字符太少的块清除为回车()` | 488-492 | Remove blocks with <100 chars |
| `清理多余的空行()` | 495-500 | Remove consecutive newlines |
| `合并小写开头的段落块()` | 502-523 | Merge broken paragraphs |

Sources: [crazy_functions/crazy_utils.py:359-539]()

### GROBID-Based PDF Parsing

For academic papers requiring structured extraction (title, abstract, sections, references), the system integrates with GROBID:

```mermaid
sequenceDiagram
    participant Plugin
    participant ParsePDF["parse_pdf()<br/>parse_pdf.py:30"]
    participant AvailCheck["get_avail_grobid_url()<br/>parse_pdf.py:16"]
    participant GROBID["GROBID Service<br/>/api/isalive"]
    participant SciPDF["scipdf.parse_pdf_to_dict()"]
    
    Plugin->>ParsePDF: parse_pdf(pdf_path, grobid_url)
    ParsePDF->>AvailCheck: Check service availability
    AvailCheck->>GROBID: GET /api/isalive
    GROBID-->>AvailCheck: "true"
    AvailCheck-->>ParsePDF: grobid_url
    
    ParsePDF->>SciPDF: with ProxyNetworkActivate
    SciPDF->>GROBID: POST /processFulltextDocument
    GROBID-->>SciPDF: Structured XML
    SciPDF-->>ParsePDF: article_dict
    
    ParsePDF-->>Plugin: {title, authors, abstract, sections[]}
```

**GROBID URL Configuration**: The system supports load-balanced GROBID instances via `GROBID_URLS` config array. The `get_avail_grobid_url()` function [crazy_functions/pdf_fns/parse_pdf.py:16-27]() randomly selects an available instance and validates it with `/api/isalive`.

**Structured Output**: Returns `article_dict` with keys: `title`, `authors`, `abstract`, `sections[]` (each section contains `heading` and `text`).

**Error Handling**: Raises `GROBID_OFFLINE_EXCEPTION` if no services are available, or generic `RuntimeError` for corrupted PDFs.

Sources: [crazy_functions/pdf_fns/parse_pdf.py:16-40]()

### PDF Translation Workflow

The `translate_pdf()` function [crazy_functions/pdf_fns/parse_pdf.py:75-172]() orchestrates the complete translation pipeline:

1. **Meta Information Translation** [lines 81-99](): Single-threaded request translates title and abstract
2. **Section Segmentation** [lines 121-132](): Breaks sections into fragments satisfying token limits using `break_down()` 
3. **Multi-threaded Translation** [lines 134-142](): Parallel translation of all fragments
4. **Report Generation**: Produces both Markdown [lines 43-73]() and HTML [lines 146-171]() outputs with side-by-side comparison

Sources: [crazy_functions/pdf_fns/parse_pdf.py:75-172]()

---

## LaTeX Translation and Compilation

### LaTeX Decomposition System

The `LatexPaperSplit` class implements a sophisticated decomposition algorithm that creates a character-level mask distinguishing preservable content (equations, figures, tables, references) from translatable text:

```mermaid
graph TB
    Input["Merged LaTeX File"]
    InitMask["Initialize mask array<br/>np.zeros(len(txt)) + TRANSFORM"]
    
    subgraph "Mask Generation - Ordered Application"
        Preamble["1. Mark Preamble<br/>set_forbidden_text()<br/>^.*?\\maketitle<br/>^.*?\\begin{document}"]
        Comments["2. Mark Comments<br/>\\iffalse...\\fi"]
        Environments["3. Mark Environments<br/>set_forbidden_text_begin_end()<br/>figure, table, equation, algorithm"]
        Equations["4. Mark Equations<br/>$$...$$, \\[...\\]"]
        Commands["5. Mark Commands<br/>\\section, \\cite, \\label, etc."]
        Reverse["6. Reverse Operations<br/>reverse_forbidden_text_careful_brace()<br/>\\caption{...}, \\abstract{...}"]
    end
    
    LinkedList["convert_to_linklist()<br/>Create doubly-linked list"]
    PostProcess["post_process()<br/>Enhance robustness"]
    HTMLDebug["Generate debug_log.html<br/>Red: PRESERVE<br/>Black: TRANSFORM"]
    
    Input --> InitMask
    InitMask --> Preamble
    Preamble --> Comments
    Comments --> Environments
    Environments --> Equations
    Equations --> Commands
    Commands --> Reverse
    Reverse --> LinkedList
    LinkedList --> PostProcess
    PostProcess --> HTMLDebug
```

**Mask Array Strategy**: The algorithm uses a NumPy array where `mask[i]` indicates whether character `i` should be preserved (`PRESERVE=0`) or transformed (`TRANSFORM=1`). This enables precise control at character-level granularity.

**Key Masking Functions** [crazy_functions/latex_fns/latex_actions.py:19-57]():

| Function | Purpose | Example Patterns |
|----------|---------|------------------|
| `set_forbidden_text()` | Mark simple regex matches as PRESERVE | `\\section\{(.*?)\}`, `\\cite\{(.*?)\}` |
| `set_forbidden_text_begin_end()` | Mark begin-end blocks with line limit | `\\begin\{figure\}(.*?)\\end\{figure\}`, limit 42 lines |
| `set_forbidden_text_careful_brace()` | Handle nested braces correctly | `\\hl\{(.*?)\}` with brace counting |
| `reverse_forbidden_text_careful_brace()` | Mark wrapper as PRESERVE, content as TRANSFORM | `\\caption\{...\}`, `\\abstract\{...\}` |

**Reverse Operations** [lines 55-57](): The `reverse_forbidden_text*` functions are crucial for extracting translatable text from wrapper commands. For example, `\caption{This is a figure caption}` marks the `\caption{}` wrapper as PRESERVE but the inner text as TRANSFORM, allowing translation of the caption while preserving LaTeX structure.

**Linked List Conversion** [line 58](): After masking, `convert_to_linklist()` transforms the flat character array into a doubly-linked list where each node contains:
- `node.string`: Text content
- `node.preserve`: Boolean flag (PRESERVE or TRANSFORM)
- `node.next`: Link to next node

**Debug Output** [lines 64-77](): Generates `debug_log.html` with color-coded visualization: red text shows preserved regions (equations, figures), black text shows translatable regions.

Sources: [crazy_functions/latex_fns/latex_actions.py:19-82](), [crazy_functions/latex_fns/latex_toolbox.py]()

### Multi-File LaTeX Project Handling

```mermaid
graph LR
    FindMain["find_main_tex_file()<br/>Heuristic search"]
    MergeFiles["merge_tex_files()<br/>Recursively inline \\input, \\include"]
    CopyBBL["Copy .bbl file<br/>if exists"]
    WriteMerge["Write merge.tex"]
    
    FindMain --> MergeFiles
    MergeFiles --> CopyBBL
    CopyBBL --> WriteMerge
    
    FindMain -.->|"Heuristics:<br/>1. Has \\documentclass<br/>2. Has \\begin{document}<br/>3. Filename contains 'main'"| MergeFiles
```

**Main File Detection** [crazy_functions/latex_fns/latex_toolbox.py]: Uses heuristic scoring:
- +10 points for `\documentclass`
- +5 points for `\begin{document}`
- +3 points if filename contains 'main'
- Selects `.tex` file with highest score

**File Merging**: Recursively processes `\input{}` and `\include{}` commands, replacing them with file contents to create a single monolithic `merge.tex` file.

**Bibliography Handling** [crazy_functions/Latex_Function.py:233-237](): If `{main_file_name}.bbl` exists, copies it to `merge.bbl` to preserve compiled bibliography.

Sources: [crazy_functions/Latex_Function.py:223-244](), [crazy_functions/latex_fns/latex_toolbox.py]()

### Translation Prompt Generation

The `switch_prompt()` function [crazy_functions/Latex_Function.py:14-41]() generates mode-specific prompts:

| Mode | System Prompt | Input Template | Notes |
|------|---------------|----------------|-------|
| `proofread_en` | "You are a professional academic paper writer." | "Below is a section... proofread... Do not modify any latex command..." | Preserves LaTeX commands, focuses on grammar |
| `translate_zh` | "You are a professional translator." | "Below is a section... translate it into Chinese... Do not modify any latex command..." | Translates to Chinese, preserves structure |

**Advanced Arguments** [line 28, 34](): Both modes support `more_requirement` parameter for custom translation instructions, e.g., terminology specifications: `'If the term "agent" is used, translate to "智能体"'`.

Sources: [crazy_functions/Latex_Function.py:14-41]()

### Merge Result Algorithm

After LLM translation, `LatexPaperSplit.merge_result()` [crazy_functions/latex_fns/latex_actions.py:110-147]() reconstructs the complete LaTeX file:

```mermaid
graph TB
    Start["Start: nodes[], translated_arr[]"]
    InitVars["line_cnt = 0<br/>node_cnt = 0<br/>result_string = ''"]
    
    LoopNodes{"For each node"}
    CheckPreserve{"node.preserve?"}
    
    AppendPreserve["result_string += node.string<br/>line_cnt += count('\\n')"]
    
    TranslateFix["translated_txt = fix_content(translated_arr[node_cnt])<br/>Calculate begin_line, end_line"]
    CheckBuggy{"Line in buggy_lines<br/>±buggy_line_surgery_n_lines?"}
    Revert["translated_txt = node.string<br/>(Revert to original)"]
    AppendTranslate["result_string += translated_txt<br/>node_cnt += 1<br/>line_cnt += count('\\n')"]
    
    AddWarning["Insert warning message<br/>after \\begin{abstract}"]
    Return["Return result_string"]
    
    Start --> InitVars
    InitVars --> LoopNodes
    LoopNodes -->|Yes| CheckPreserve
    CheckPreserve -->|Yes| AppendPreserve
    CheckPreserve -->|No| TranslateFix
    TranslateFix --> CheckBuggy
    CheckBuggy -->|Yes| Revert
    CheckBuggy -->|No| AppendTranslate
    Revert --> LoopNodes
    AppendTranslate --> LoopNodes
    AppendPreserve --> LoopNodes
    LoopNodes -->|No| AddWarning
    AddWarning --> Return
```

**Buggy Line Surgery** [lines 128-129](): If a line number falls within `buggy_line ± buggy_line_surgery_n_lines`, the translated text is reverted to the original. This mechanism is used during compilation error recovery (see below).

**Warning Insertion** [lines 135-146](): For `translate_zh` mode, inserts a warning message after the abstract stating the document was translated by GPT-Academic and should not be considered authoritative.

Sources: [crazy_functions/latex_fns/latex_actions.py:110-147]()

### LaTeX Compilation with Error Recovery

The `编译Latex()` function [crazy_functions/latex_fns/latex_actions.py:347-478]() implements a sophisticated 32-iteration error recovery loop:

```mermaid
graph TB
    Start["Start Compilation"]
    CheckXelatex["check_if_need_xelatex()<br/>Detect fontspec, xeCJK, etc."]
    SetCompiler{"Need xelatex?"}
    
    CompileOrig["Compile Original<br/>pdflatex/xelatex main.tex"]
    CompileTrans["Compile Translated<br/>pdflatex/xelatex merge_translate_zh.tex"]
    
    CheckSuccess{"PDF exists?"}
    CompileBib["Compile BibTeX<br/>bibtex main.aux"]
    CompileCross["Compile Cross-refs<br/>2x pdflatex"]
    
    LatexDiff["latexdiff --flatten<br/>Generate merge_diff.tex"]
    CompileDiff["Compile Diff PDF"]
    
    MergePDFs["merge_pdfs()<br/>Side-by-side comparison"]
    Success["Promote to download zone<br/>Return True"]
    
    CheckRetry{"n_fix < max_try<br/>(32)?"}
    ParseLog["remove_buggy_lines()<br/>Parse .log for error lines"]
    RevertLines["Revert buggy lines<br/>Progressively: 5, 10, 15... lines"]
    Retry["n_fix += 1"]
    Fail["Return False"]
    
    Start --> CheckXelatex
    CheckXelatex --> SetCompiler
    SetCompiler -->|Yes| CompileOrig
    SetCompiler -->|No| CompileOrig
    
    CompileOrig --> CompileTrans
    CompileTrans --> CheckSuccess
    
    CheckSuccess -->|Yes| CompileBib
    CompileBib --> CompileCross
    CompileCross --> LatexDiff
    LatexDiff --> CompileDiff
    CompileDiff --> MergePDFs
    MergePDFs --> Success
    
    CheckSuccess -->|No| CheckRetry
    CheckRetry -->|Yes| ParseLog
    ParseLog --> RevertLines
    RevertLines --> Retry
    Retry --> CompileTrans
    CheckRetry -->|No| Fail
```

**Compiler Detection** [lines 356-389](): Checks first 5000 characters of `.tex` file for packages requiring XeLaTeX (`fontspec`, `xeCJK`, `xetex`, etc.). Validates XeLaTeX installation before switching.

**Compilation Sequence** [lines 399-417]():
1. Compile original: `pdflatex main.tex`
2. Compile translated: `pdflatex merge_translate_zh.tex`
3. If successful: Run BibTeX on both
4. Recompile both twice for cross-references

**Error Recovery Algorithm** [lines 463-476]():
1. Parse `.log` file with regex: `{tex_name}:([0-9]{1,5}):`
2. Extract error line numbers
3. Call `remove_buggy_lines()` [lines 320-344]() which:
   - Loads `merge_result.pkl` (contains original text nodes)
   - Calls `lps.merge_result()` with `buggy_lines` and `buggy_line_surgery_n_lines = 5*n_fix`
   - Progressively increases reversion radius: 5 lines (1st attempt), 10 lines (2nd), 15 lines (3rd)...
   - Writes `merge_translate_zh_fix_{n_fix}.tex`

**LatexDiff Integration** [lines 420-428](): Generates visual comparison using `latexdiff --encoding=utf8 --append-safecmd=subfile original.tex translated.tex --flatten > merge_diff.tex`, highlighting additions (underline) and deletions (strikethrough).

**PDF Merging** [lines 451-461](): Uses `merge_pdfs()` to create side-by-side comparison with original on left, translation on right.

Sources: [crazy_functions/latex_fns/latex_actions.py:347-478](), [crazy_functions/latex_fns/latex_toolbox.py]()

---

## Text Segmentation and Token Limits

### Token-Based Text Breakdown

The `breakdown_text_to_satisfy_token_limit()` function implements a multi-stage segmentation algorithm to split text into chunks satisfying token constraints:

```mermaid
graph TB
    Input["Input: txt, limit, llm_model"]
    GetTokenizer["Get tokenizer from model_info"]
    
    Stage1["Stage 1: Sentence Split<br/>Split by '. ' and '! ' and '? '"]
    CheckStage1{"All fragments<br/>< limit?"}
    Stage2["Stage 2: Comma Split<br/>Split by ', '"]
    CheckStage2{"All fragments<br/>< limit?"}
    Stage3["Stage 3: Token Split<br/>Direct token-based split"]
    
    MergeSmall["Merge small fragments<br/>Keep merged < limit"]
    Return["Return res[]"]
    
    Input --> GetTokenizer
    GetTokenizer --> Stage1
    Stage1 --> CheckStage1
    CheckStage1 -->|Yes| MergeSmall
    CheckStage1 -->|No| Stage2
    Stage2 --> CheckStage2
    CheckStage2 -->|Yes| MergeSmall
    CheckStage2 -->|No| Stage3
    Stage3 --> MergeSmall
    MergeSmall --> Return
```

**Stage 1 - Sentence Boundaries** [crazy_functions/pdf_fns/breakdown_txt.py:~30-50](): Splits on `. `, `! `, `? ` while avoiding common abbreviations (Dr., Mr., etc.). Validates each fragment doesn't exceed token limit.

**Stage 2 - Comma Boundaries** [~50-70](): If Stage 1 produces oversized fragments, further splits on `, `. This is useful for long sentences with complex clause structure.

**Stage 3 - Token-Level Split** [~70-90](): If fragments still exceed limit, performs direct tokenization and splits at token boundaries. This is the fallback for pathologically long sentences without punctuation.

**Fragment Merging** [~90-110](): After splitting, merges consecutive small fragments to maximize token utilization while maintaining `merged_tokens < limit`.

**Maintain Storage Optimization**: The `maintain_storage` parameter (used in ArXiv translation [crazy_functions/Latex_Function.py:258]()) enables caching of intermediate results in `temp.pkl` to avoid re-splitting on retry.

Sources: [crazy_functions/pdf_fns/breakdown_txt.py](), [crazy_functions/latex_fns/latex_actions.py:187-203]()

### LatexPaperFileGroup Token Management

The `LatexPaperFileGroup` class [crazy_functions/latex_fns/latex_actions.py:171-215]() manages token-based segmentation for LaTeX fragments:

```mermaid
graph TB
    Init["__init__()<br/>Initialize tokenizer<br/>from model_info"]
    
    AddFiles["Populate:<br/>file_paths[]<br/>file_contents[]"]
    
    RunSplit["run_file_split(max_token_limit)"]
    
    LoopFiles{"For each file_content"}
    CheckSize{"tokens < limit?"}
    KeepWhole["sp_file_contents.append(content)<br/>sp_file_index.append(index)<br/>sp_file_tag.append(path)"]
    
    BreakDown["breakdown_text_to_satisfy_token_limit()"]
    AddSegments["For each segment:<br/>sp_file_contents.append(segment)<br/>sp_file_index.append(index)<br/>sp_file_tag.append(path + '.part-{j}.tex')"]
    
    MergeResult["merge_result()<br/>Recombine by sp_file_index"]
    WriteResult["write_result()<br/>Write .polish.tex files"]
    
    Init --> AddFiles
    AddFiles --> RunSplit
    RunSplit --> LoopFiles
    LoopFiles -->|Yes| CheckSize
    CheckSize -->|Yes| KeepWhole
    CheckSize -->|No| BreakDown
    BreakDown --> AddSegments
    KeepWhole --> LoopFiles
    AddSegments --> LoopFiles
    LoopFiles -->|No| MergeResult
    MergeResult --> WriteResult
```

**Token Counting** [lines 182-185](): Uses the same tokenizer as `input_clipping()` from `crazy_utils.py` - typically the `gpt-3.5-turbo` tokenizer for consistency.

**File Splitting Logic** [lines 187-202]():
- Files under `max_token_limit` (default 1900): Kept whole
- Files over limit: Segmented using `breakdown_text_to_satisfy_token_limit()`, each segment tagged as `.part-{j}.tex`

**Result Merging** [lines 204-207](): After translation, uses `sp_file_index` to group segments by original file index and concatenates them.

**Output Writing** [lines 209-215](): Writes each reconstructed file as `{original_path}.polish.tex`.

Sources: [crazy_functions/latex_fns/latex_actions.py:171-215]()

---

## ArXiv Integration and Caching

### Three-Tier Cache Architecture

```mermaid
graph TB
    UserInput["User Input:<br/>ArxivID or URL"]
    
    subgraph "Cache Layer 1: GPTAC Cloud"
        CheckCloud["check_gptac_cloud(arxiv_id)<br/>latex_actions.py:547-573"]
        CloudURL["https://cloud-2.agent-matrix.com/arxiv_tf_paper_normal_exist"]
        CloudDownload["Download translate_zh.pdf<br/>comparison.pdf"]
    end
    
    subgraph "Cache Layer 2: Local Disk"
        CheckLocal["Check ARXIV_CACHE_DIR/<br/>{arxiv_id}/translation/"]
        LocalFile["translate_zh.pdf exists?"]
        PromoteLocal["promote_file_to_downloadzone()"]
    end
    
    subgraph "Cache Layer 3: Source Download"
        ArxivAPI["ArXiv /src/ or /e-print/<br/>{arxiv_id}.tar"]
        ExtractTar["extract_archive()<br/>Extract .tar to ARXIV_CACHE_DIR"]
        ProcessLatex["Full Translation Pipeline"]
    end
    
    subgraph "Cloud Upload (Opt-in)"
        CheckAllow{"allow_cloudio?"}
        Upload["upload_to_gptac_cloud_if_user_allow()<br/>latex_actions.py:509-545"]
        CloudUpload["POST https://cloud-2.agent-matrix.com/<br/>arxiv_tf_paper_normal_upload"]
    end
    
    UserInput --> CheckCloud
    CheckCloud -->|Hit| CloudDownload
    CloudDownload --> Return
    
    CheckCloud -->|Miss| CheckLocal
    CheckLocal --> LocalFile
    LocalFile -->|Hit| PromoteLocal
    PromoteLocal --> Return
    
    LocalFile -->|Miss| ArxivAPI
    ArxivAPI --> ExtractTar
    ExtractTar --> ProcessLatex
    ProcessLatex --> CheckAllow
    
    CheckAllow -->|Yes| Upload
    CheckAllow -->|No| Return
    Upload --> CloudUpload
    CloudUpload --> Return
```

**Cloud Cache Benefits**: The GPTAC Cloud (agent-matrix.com) provides community-shared translations. When `--allow-cloudio` flag is set [crazy_functions/Latex_Function.py:345-346](), the system:
1. Checks cloud before downloading source
2. Uploads successful translations for community benefit ("人人为我，我为人人" - "from each according to ability, to each according to need")

**Local Cache Structure** [crazy_functions/Latex_Function.py:141-144]():
```
ARXIV_CACHE_DIR/
  {arxiv_id}/
    e-print/         # Downloaded .tar source
    extract/         # Extracted LaTeX files
    workfolder/      # Working directory for compilation
    translation/     # Final translated PDFs
      translate_zh.pdf
      comparison.pdf
```

**Cache Control**: Users can bypass cache with `--no-cache` flag [line 342-343](), forcing fresh translation. This is useful for testing prompt modifications.

**Security Validation**: ArXiv cache directory is whitelisted in `validate_path_safety()` [shared_utils/fastapi_server.py:65]() using pseudo-user `'arxiv_cache'` to allow cross-user access to community-shared papers.

Sources: [crazy_functions/Latex_Function.py:91-178](), [crazy_functions/latex_fns/latex_actions.py:509-573](), [shared_utils/fastapi_server.py:50-70]()

### ArXiv Download Implementation

The `arxiv_download()` function [crazy_functions/Latex_Function.py:91-178]() handles multiple ArXiv URL formats:

| Input Format | Example | Parsing Logic |
|-------------|---------|---------------|
| ArXiv ID | `2203.01927` | Prepend `https://arxiv.org/abs/` |
| ArXiv ID with version | `2203.01927v2` | Strip version, use base ID |
| PDF URL | `https://arxiv.org/pdf/2203.01927v2.pdf` | Extract ID, strip version |
| Abstract URL | `https://arxiv.org/abs/2203.01927` | Direct use |

**Download Strategy** [lines 147-164](): Attempts two endpoints:
1. `/src/{arxiv_id}` (LaTeX source)
2. `/e-print/{arxiv_id}` (fallback)

**Extraction** [lines 172-177](): Uses `extract_archive()` from `toolbox.py` which handles `.tar`, `.tar.gz`, `.zip` formats automatically.

Sources: [crazy_functions/Latex_Function.py:91-178]()

---

## Markdown Rendering

The markdown rendering system is covered in detail in [Markdown Rendering](#5.4). Key integration points for document processing:

**HTML Report Generation**: Both PDF translation [crazy_functions/pdf_fns/parse_pdf.py:146-171]() and LaTeX translation [crazy_functions/latex_fns/latex_actions.py:481-506]() use `construct_html()` to generate side-by-side HTML reports with MathML rendering.

**Markdown Export**: PDF translation produces `.md` files [lines 43-73]() with original and translated sections for version control and editing.

Sources: [crazy_functions/pdf_fns/parse_pdf.py:43-171](), [crazy_functions/latex_fns/latex_actions.py:481-506]()

---

## File Management and Security

### Upload and Download Workflow

```mermaid
graph TB
    Upload["on_file_uploaded()<br/>toolbox.py"]
    UserFolder["PATH_PRIVATE_UPLOAD/<br/>{user}/"]
    ExtractCheck{"Archive file?"}
    Extract["extract_archive()"]
    
    PluginExec["Plugin Execution"]
    WorkFolder["Create temp work folder<br/>gpt_log/{timestamp}/"]
    MoveProject["move_project()<br/>Copy to ARXIV_CACHE_DIR or temp"]
    
    Validate["validate_path_safety()<br/>fastapi_server.py:50"]
    CheckSensitive{"Sensitive path?"}
    CheckUser{"User authorized?"}
    
    Process["Document Processing"]
    Output["promote_file_to_downloadzone()"]
    DownloadZone["gpt_log/downloadzone/"]
    
    Upload --> UserFolder
    UserFolder --> ExtractCheck
    ExtractCheck -->|Yes| Extract
    ExtractCheck -->|No| PluginExec
    Extract --> PluginExec
    
    PluginExec --> WorkFolder
    WorkFolder --> MoveProject
    MoveProject --> Validate
    
    Validate --> CheckSensitive
    CheckSensitive -->|Yes| CheckUser
    CheckSensitive -->|No| Process
    CheckUser -->|Yes| Process
    CheckUser -->|No| Deny["FriendlyException:<br/>Access Denied"]
    
    Process --> Output
    Output --> DownloadZone
```

**Security Validation** [shared_utils/fastapi_server.py:50-70]():
- Validates file paths are in allowed directories: `PATH_PRIVATE_UPLOAD`, `PATH_LOGGING`, `tests/`, `build/`
- For user-specific directories, checks path contains user's name
- Special whitelist: `'autogen'`, `'arxiv_cache'`, `default_user_name`

**File Upload** [toolbox.py]: Moves uploaded files to `PATH_PRIVATE_UPLOAD/{user}/`, automatically extracts archives (`.zip`, `.tar`, `.tar.gz`), cleans up files older than 1 hour.

**Download Zone**: Final results promoted to `gpt_log/downloadzone/` for public download, with unique timestamped filenames to prevent conflicts.

Sources: [shared_utils/fastapi_server.py:50-70](), [crazy_functions/Latex_Function.py:60-88, 291-296]()

---

