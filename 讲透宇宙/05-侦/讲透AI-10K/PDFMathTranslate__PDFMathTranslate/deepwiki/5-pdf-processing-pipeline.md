<!-- source: DeepWiki mcp.deepwiki.com · repo PDFMathTranslate/PDFMathTranslate · page 5 PDF Processing Pipeline · fetched 2026-11-19 -->

# PDF Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pdf2zh/converter.py](pdf2zh/converter.py)
- [pdf2zh/high_level.py](pdf2zh/high_level.py)

</details>



## Purpose and Scope

This document describes the complete PDF processing pipeline in PDFMathTranslate, covering the journey of a PDF document from initial parsing through layout detection, content classification, translation, and final reconstruction. This page provides an overview of the entire pipeline and its five main stages.

For detailed information about translation service integration, see [Translation Services](#4). For information about configuration options, see [Advanced Configuration](#6). For the alternative BabelDOC pipeline implementation, see [BabelDOC Backend](#5.5).

## Pipeline Overview

The PDF processing pipeline is implemented primarily in three core modules working together: the high-level orchestration layer, the conversion layer, and the interpretation layer.

```mermaid
graph TB
    subgraph Input["Input Stage"]
        PDFFile["PDF File/Stream"]
        URLDownload["URL Download<br/>(requests)"]
    end
    
    subgraph Stage1["Stage 1: Document Loading"]
        PyMuPDFLoad["Document(stream)<br/>PyMuPDF"]
        FontInjection["Font Injection<br/>insert_font()"]
        XrefSetup["XRef Setup<br/>get_new_xref()"]
    end
    
    subgraph Stage2["Stage 2: Layout Analysis"]
        PageRender["get_pixmap()<br/>PyMuPDF"]
        ONNXModel["OnnxModel.predict()<br/>DocLayout-YOLO"]
        LayoutMatrix["Layout Classification Matrix<br/>np.ndarray[h,w]"]
    end
    
    subgraph Stage3["Stage 3: Content Parsing"]
        PDFParser["PDFParser<br/>pdfminer"]
        PDFPageCreate["PDFPage.create_pages()"]
        PDFPageInterpreterEx["PDFPageInterpreterEx<br/>process_page()"]
        PDFConverterEx["PDFConverterEx<br/>receive_layout()"]
    end
    
    subgraph Stage4["Stage 4: Content Classification"]
        CharLoop["LTChar iteration<br/>vflag() check"]
        ParagraphStack["sstk/pstk<br/>Paragraph stacks"]
        FormulaStack["vstk/var<br/>Formula stacks"]
    end
    
    subgraph Stage5["Stage 5: Translation"]
        ThreadPool["ThreadPoolExecutor<br/>max_workers=thread"]
        TranslatorWorker["worker(s)<br/>@retry decorator"]
        BaseTranslator["BaseTranslator.translate()"]
        Cache["TranslationCache<br/>SQLite"]
    end
    
    subgraph Stage6["Stage 6: Reconstruction"]
        OpGeneration["gen_op_txt()<br/>gen_op_line()"]
        StreamUpdate["update_stream()<br/>PyMuPDF"]
        FontSubset["subset_fonts()"]
        OutputGen["write() -> bytes"]
    end
    
    subgraph Output["Output Stage"]
        MonoPDF["Mono PDF<br/>(translated only)"]
        DualPDF["Dual PDF<br/>(interleaved pages)"]
    end
    
    PDFFile --> PyMuPDFLoad
    URLDownload --> PyMuPDFLoad
    PyMuPDFLoad --> FontInjection
    FontInjection --> XrefSetup
    XrefSetup --> PageRender
    
    PageRender --> ONNXModel
    ONNXModel --> LayoutMatrix
    
    LayoutMatrix --> PDFParser
    PDFParser --> PDFPageCreate
    PDFPageCreate --> PDFPageInterpreterEx
    PDFPageInterpreterEx --> PDFConverterEx
    
    PDFConverterEx --> CharLoop
    CharLoop --> ParagraphStack
    CharLoop --> FormulaStack
    
    ParagraphStack --> ThreadPool
    ThreadPool --> TranslatorWorker
    TranslatorWorker --> BaseTranslator
    BaseTranslator --> Cache
    Cache --> ThreadPool
    
    ThreadPool --> OpGeneration
    OpGeneration --> StreamUpdate
    StreamUpdate --> FontSubset
    FontSubset --> OutputGen
    
    OutputGen --> MonoPDF
    OutputGen --> DualPDF
```

**Sources**: [pdf2zh/high_level.py:171-250](), [pdf2zh/converter.py:49-528](), [pdf2zh/pdfinterp.py:1-48]()

## Entry Points

The pipeline has two primary entry points:

| Function | Location | Purpose | Return Type |
|----------|----------|---------|-------------|
| `translate()` | [pdf2zh/high_level.py:302-397]() | High-level file-based translation | `list[tuple[str, str]]` (paths to mono/dual PDFs) |
| `translate_stream()` | [pdf2zh/high_level.py:171-250]() | Low-level stream-based translation | `tuple[bytes, bytes]` (mono/dual PDF bytes) |

The `translate()` function handles file I/O, URL downloading, and optional PDF/A conversion, while `translate_stream()` performs the core translation pipeline on in-memory byte streams.

**Sources**: [pdf2zh/high_level.py:171-397]()

## Stage 1: Document Loading and Font Preparation

The first stage loads the PDF document and prepares it for translation by injecting necessary fonts into the document structure.

```mermaid
graph LR
    subgraph FontSelection["Font Selection"]
        LangOut["lang_out parameter"]
        LangMap["LANG_NAME_MAP<br/>noto_list mapping"]
        FontPath["download_remote_fonts()"]
    end
    
    subgraph FontTypes["Font Types"]
        Tiro["'tiro'<br/>(built-in Latin)"]
        NotoFont["NOTO_NAME='noto'<br/>(multilingual)"]
        SourceHan["SourceHanSerif<br/>(CJK languages)"]
        GoNoto["GoNotoKurrent<br/>(other languages)"]
    end
    
    subgraph DocPrep["Document Preparation"]
        LoadOriginal["Document(stream=stream)<br/>doc_en"]
        CloneDoc["doc_en.save(stream)<br/>Document(stream=stream)<br/>doc_zh"]
        InsertFonts["page.insert_font()<br/>for each font"]
        FontID["font_id dict<br/>xref mapping"]
        InjectXref["xref_get_key()<br/>font resource injection"]
    end
    
    LangOut --> LangMap
    LangMap --> FontPath
    FontPath --> NotoFont
    FontPath --> SourceHan
    FontPath --> GoNoto
    
    NotoFont --> InsertFonts
    SourceHan --> InsertFonts
    GoNoto --> InsertFonts
    Tiro --> InsertFonts
    
    LoadOriginal --> CloneDoc
    CloneDoc --> InsertFonts
    InsertFonts --> FontID
    FontID --> InjectXref
```

The font selection logic maps target languages to appropriate font files. For details, see [Font Management](#6.2).

The font injection process ([pdf2zh/high_level.py:202-227]()) iterates through all XRefs in the document and injects font references into the `/Font` resource dictionary, ensuring fonts are available for later text rendering.

**Sources**: [pdf2zh/high_level.py:189-227](), [pdf2zh/high_level.py:400-425]()

## Stage 2: Layout Detection and Analysis

This stage uses a YOLO-based neural network to detect document layout regions and classify them into translatable and non-translatable areas. For details, see [PDF Parsing and Layout Analysis](#5.1).

The layout detection process ([pdf2zh/high_level.py:130-159]()) generates a 2D classification matrix where each pixel is labeled:

- **0**: Preserve regions (formulas, figures, tables)
- **1**: Background/unused
- **2+**: Translatable text regions (numbered sequentially)

The layout matrix is stored in the `layout` dictionary and later consulted during content classification to determine whether each character should be translated or preserved.

**Sources**: [pdf2zh/high_level.py:130-159]()

## Stage 3: Content Parsing and Interpretation

The parsing stage extends Pdfminer.six's architecture with custom interpreter and converter classes that extract enhanced character-level information.

```mermaid
graph TB
    subgraph InterpreterLayer["Interpreter Layer"]
        PDFPageInterpreterEx["PDFPageInterpreterEx<br/>(pdfinterp.py)"]
        ProcessPage["process_page()"]
        ObjPatch["obj_patch dict<br/>(xref -> ops mapping)"]
    end
    
    subgraph ConverterLayer["Converter Layer"]
        PDFConverterEx["PDFConverterEx<br/>(converter.py:49-116)"]
        ReceiveLayout["receive_layout()<br/>returns ops string"]
        BeginPage["begin_page()<br/>LTPage creation"]
        RenderChar["render_char()<br/>LTChar enhancement"]
    end
    
    subgraph EnhancedData["Enhanced Character Data"]
        LTCharBase["LTChar<br/>(pdfminer base)"]
        CIDField["item.cid<br/>(character ID)"]
        FontField["item.font<br/>(font object)"]
    end
    
    subgraph ContentStreams["Content Streams"]
        OriginalStream["Original page content"]
        NewXref["page.page_xref<br/>(new xref for translated)"]
        UpdateStream["doc_zh.update_stream()"]
    end
    
    ProcessPage --> PDFConverterEx
    PDFConverterEx --> BeginPage
    BeginPage --> RenderChar
    RenderChar --> LTCharBase
    
    RenderChar --> CIDField
    RenderChar --> FontField
    
    RenderChar --> ReceiveLayout
    ReceiveLayout --> ObjPatch
    ObjPatch --> NewXref
    NewXref --> UpdateStream
```

### Key Modifications to Pdfminer

The `PDFConverterEx` class ([pdf2zh/converter.py:49-116]()) extends `PDFConverter` with several critical modifications:

1. **Character Enhancement** ([pdf2zh/converter.py:82-116]()): The `render_char()` method injects two additional fields into each `LTChar` object:
   - `item.cid`: The character's CID (Character ID) from the font encoding
   - `item.font`: Reference to the font object for later font matching

2. **Layout Return** ([pdf2zh/converter.py:64-80]()): Both `end_page()` and `end_figure()` methods return the processed layout, enabling the converter to both parse and render in a single pass.

3. **Page XRef Injection** ([pdf2zh/high_level.py:161-165]()): A new XRef is created for each page to hold translated content streams, keeping original and translated content separate.

**Sources**: [pdf2zh/converter.py:49-116](), [pdf2zh/pdfinterp.py:1-48](), [pdf2zh/high_level.py:110-168]()

## Stage 4: Content Classification and Extraction

The most complex stage processes the parsed layout to classify content into translatable text segments and preserved formula segments. For details, see [Content Classification](#5.2).

```mermaid
graph TB
    subgraph MainLoop["Character Iteration Loop"]
        ChildIter["for child in ltpage:<br/>LTChar/LTLine/LTFigure"]
        ReadLayout["cls = layout[cy, cx]"]
        VFlag["vflag(font, char)<br/>formula detection"]
    end
    
    subgraph TextStacks["Text/Paragraph Stacks"]
        SStack["sstk: list[str]<br/>(paragraph text)"]
        PStack["pstk: list[Paragraph]<br/>(paragraph attributes)"]
        ParagraphObj["Paragraph(y,x,x0,x1,<br/>y0,y1,size,brk)"]
    end
    
    subgraph FormulaStacks["Formula Stacks"]
        VStack["vstk: list[LTChar]<br/>(current formula chars)"]
        VLStack["vlstk: list[LTLine]<br/>(current formula lines)"]
        Var["var: list[list[LTChar]]<br/>(all formulas)"]
        VarL["varl: list[list[LTLine]]<br/>(all formula lines)"]
        VarF["varf: list[float]<br/>(vertical offsets)"]
    end
    
    subgraph Classification["Classification Logic"]
        ClsCheck["cls == 0<br/>(preserve region)"]
        SubscriptCheck["child.size < pstk[-1].size * 0.79<br/>(subscript)"]
        VFlagCheck["vflag() == True<br/>(formula font)"]
        VerticalCheck["matrix[0]==0 && matrix[3]==0<br/>(vertical text)"]
        BracketCheck["vbkt counter<br/>(bracket groups)"]
    end
    
    subgraph Output["Segmented Output"]
        TextSegments["Text segments:<br/>'hello world {v0} text'"]
        FormulaPlaceholders["{vN} placeholders"]
        FormulaData["Formula char arrays<br/>var[N]"]
    end
    
    ChildIter --> ReadLayout
    ReadLayout --> ClsCheck
    ChildIter --> VFlag
    VFlag --> VFlagCheck
    
    ClsCheck --> Classification
    SubscriptCheck --> Classification
    VFlagCheck --> Classification
    VerticalCheck --> Classification
    BracketCheck --> Classification
    
    Classification -->|Text| SStack
    Classification -->|Text| PStack
    PStack --> ParagraphObj
    
    Classification -->|Formula| VStack
    Classification -->|Formula| VLStack
    VStack --> Var
    VLStack --> VarL
    
    SStack --> TextSegments
    TextSegments --> FormulaPlaceholders
    Var --> FormulaData
```

### Formula Detection Logic

The `vflag()` function ([pdf2zh/converter.py:191-224]()) implements multi-criteria formula detection based on font patterns and Unicode categories.

### Paragraph Assembly

The paragraph assembly logic ([pdf2zh/converter.py:282-315]()) tracks boundaries, font properties, and line wrap status to ensure structural integrity during translation.

**Sources**: [pdf2zh/converter.py:170-341]()

## Stage 5: Multi-threaded Translation

Once text is segmented, the translation stage dispatches segments to the configured translation service using concurrent execution. For details, see [Translation Engine](#5.3).

```mermaid
graph LR
    subgraph InputQueue["Input Queue"]
        SStack["sstk: list[str]<br/>(text segments)"]
        EmptyCheck["Empty/formula check"]
    end
    
    subgraph ThreadPool["ThreadPoolExecutor"]
        MaxWorkers["max_workers=thread"]
        MapExecution["executor.map(worker, sstk)"]
        WorkerFunc["worker(s: str)<br/>@retry(wait_fixed=1)"]
    end
    
    subgraph Translation["Translation Layer"]
        TranslatorCall["translator.translate(s)"]
        CacheCheck["TranslationCache<br/>SQLite lookup"]
        APICall["Service API call<br/>(BaseTranslator impl)"]
        CacheStore["Cache.set(key, value)"]
    end
    
    subgraph ErrorHandling["Error Handling"]
        RetryDecorator["@retry decorator<br/>tenacity"]
        ExceptionLog["log.exception()"]
        Reraise["raise e"]
    end
    
    subgraph OutputQueue["Output Queue"]
        News["news: list[str]<br/>(translated segments)"]
    end
    
    SStack --> EmptyCheck
    EmptyCheck -->|skip| News
    EmptyCheck -->|translate| MapExecution
    MapExecution --> WorkerFunc
    
    WorkerFunc --> TranslatorCall
    TranslatorCall --> CacheCheck
    CacheCheck -->|miss| APICall
    CacheCheck -->|hit| News
    APICall --> CacheStore
    CacheStore --> News
    
    WorkerFunc --> RetryDecorator
    RetryDecorator --> ExceptionLog
    ExceptionLog --> Reraise
```

The `worker()` function ([pdf2zh/converter.py:347-363]()) implements translation with automatic retry using the `@retry` decorator from `tenacity`.

**Sources**: [pdf2zh/converter.py:344-363]()

## Stage 6: Document Reconstruction

The final stage reassembles the translated document, preserving layout while replacing text content with translations. For details, see [Document Reconstruction](#5.4).

```mermaid
graph TB
    subgraph InputData["Input Data"]
        News["news: list[str]<br/>(translations)"]
        PStack["pstk: list[Paragraph]<br/>(layout info)"]
        Var["var: list[list[LTChar]]<br/>(formulas)"]
        VarL["varl: list[list[LTLine]]<br/>(formula lines)"]
        VarF["varf: list[float]<br/>(offsets)"]
    end
    
    subgraph Rendering["Rendering Loop"]
        SegmentIter["for id, new in enumerate(news)"]
        CharIter["for ptr in range(len(new))"]
        VyRegex["re.match(r'{v(\\d+)}')<br/>formula placeholder"]
    end
    
    subgraph FontSelection["Font Selection"]
        TiroCheck["fontmap['tiro'].to_unichr(ord(ch))<br/>Latin font"]
        NotoFallback["self.noto_name<br/>universal fallback"]
        AdvCalc["adv = font.char_lengths()<br/>character width"]
    end
    
    subgraph OpGeneration["Operation Generation"]
        GenOpTxt["gen_op_txt(font,size,x,y,rtxt)<br/>text operator"]
        GenOpLine["gen_op_line(x,y,xlen,ylen,lw)<br/>line operator"]
        RawString["raw_string(fcur,cstk)<br/>hex encoding"]
    end
    
    subgraph LineWrapping["Line Wrapping"]
        BoundaryCheck["x + adv > x1 + 0.1*size"]
        LineHeight["LANG_LINEHEIGHT_MAP<br/>language-specific"]
        HeightAdjust["while (lidx+1)*size*lh > height<br/>line_height -= 0.05"]
        LidxIncrement["lidx += 1"]
    end
    
    subgraph Output["PDF Operations"]
        OpsList["ops_list: list[str]"]
        BTPair["'BT ... ET'<br/>text block"]
        UpdateStream["doc_zh.update_stream(xref, ops)"]
    end
    
    News --> SegmentIter
    PStack --> SegmentIter
    SegmentIter --> CharIter
    CharIter --> VyRegex
    
    CharIter --> TiroCheck
    TiroCheck --> NotoFallback
    NotoFallback --> AdvCalc
    
    VyRegex -->|formula| Var
    VyRegex -->|formula| VarL
    Var --> GenOpTxt
    VarL --> GenOpLine
    
    CharIter -->|text| GenOpTxt
    GenOpTxt --> RawString
    RawString --> OpsList
    GenOpLine --> OpsList
    
    AdvCalc --> BoundaryCheck
    BoundaryCheck --> LineHeight
    LineHeight --> HeightAdjust
    HeightAdjust --> LidxIncrement
    
    OpsList --> BTPair
    BTPair --> UpdateStream
```

The reconstruction logic generates standard PDF content stream operators ([pdf2zh/converter.py:384-388]()) and adjusts line height dynamically to fit translated text ([pdf2zh/converter.py:514-515]()).

**Sources**: [pdf2zh/converter.py:366-528]()

## Integration with Translation Services

The `TranslateConverter` constructor ([pdf2zh/converter.py:133-169]()) dynamically instantiates the appropriate translator based on the service parameter. This enables seamless switching between 24+ translation service implementations.

**Sources**: [pdf2zh/converter.py:133-169]()

## Output Generation

After all pages are processed, the pipeline generates two output variants:

1. **Monolingual PDF** ([pdf2zh/high_level.py:248]()): Contains only translated content.
2. **Bilingual PDF** ([pdf2zh/high_level.py:241-249]()): Interleaves original and translated pages.

Optional font subsetting ([pdf2zh/high_level.py:244-246]()) reduces file size by removing unused glyphs from embedded fonts.

**Sources**: [pdf2zh/high_level.py:241-250]()

---

