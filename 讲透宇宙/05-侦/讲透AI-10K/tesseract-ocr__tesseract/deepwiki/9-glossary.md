<!-- source: DeepWiki mcp.deepwiki.com · repo tesseract-ocr/tesseract · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/combine_tessdata.1.asc](doc/combine_tessdata.1.asc)
- [doc/tesseract.1.asc](doc/tesseract.1.asc)
- [include/tesseract/baseapi.h](include/tesseract/baseapi.h)
- [include/tesseract/capi.h](include/tesseract/capi.h)
- [include/tesseract/export.h](include/tesseract/export.h)
- [include/tesseract/ltrresultiterator.h](include/tesseract/ltrresultiterator.h)
- [include/tesseract/ocrclass.h](include/tesseract/ocrclass.h)
- [include/tesseract/osdetect.h](include/tesseract/osdetect.h)
- [include/tesseract/pageiterator.h](include/tesseract/pageiterator.h)
- [include/tesseract/publictypes.h](include/tesseract/publictypes.h)
- [include/tesseract/renderer.h](include/tesseract/renderer.h)
- [include/tesseract/resultiterator.h](include/tesseract/resultiterator.h)
- [include/tesseract/unichar.h](include/tesseract/unichar.h)
- [src/api/baseapi.cpp](src/api/baseapi.cpp)
- [src/api/capi.cpp](src/api/capi.cpp)
- [src/ccmain/linerec.cpp](src/ccmain/linerec.cpp)
- [src/ccmain/tessedit.cpp](src/ccmain/tessedit.cpp)
- [src/ccmain/tesseractclass.cpp](src/ccmain/tesseractclass.cpp)
- [src/ccmain/tesseractclass.h](src/ccmain/tesseractclass.h)
- [src/dict/dawg.h](src/dict/dawg.h)
- [src/dict/trie.cpp](src/dict/trie.cpp)
- [src/dict/trie.h](src/dict/trie.h)
- [src/lstm/lstmrecognizer.cpp](src/lstm/lstmrecognizer.cpp)
- [src/lstm/lstmrecognizer.h](src/lstm/lstmrecognizer.h)
- [src/training/combine_tessdata.cpp](src/training/combine_tessdata.cpp)
- [tesseract.pc.cmake](tesseract.pc.cmake)
- [tesseract.pc.in](tesseract.pc.in)

</details>



## Purpose and Scope
This document provides a comprehensive technical glossary of codebase-specific terms, domain concepts, abbreviations, and architectural jargon used across the Tesseract OCR engine. It maps high-level optical character recognition (OCR) concepts to their concrete C++ classes, data structures, and subsystems within `libtesseract`. Every entry includes precise file references to assist developers in navigating the source tree.

---

## 1. Engine Modes and Segmentation Configuration

### OCR Engine Mode (OEM)
`OEM` specifies which underlying recognition engine(s) Tesseract invokes during processing [doc/tesseract.1.asc:80-87](). Tesseract supports a legacy character-pattern classifier (Tesseract 3 style), a modern neural network line recognizer (LSTM), or a combined dual-engine mode [README.md:27]().
* **Code Entities:** Defined as `OcrEngineMode` in `include/tesseract/publictypes.h` and `include/tesseract/capi.h:65-70`(). Managed by `tessedit_ocr_engine_mode` in `src/ccmain/tessedit.cpp:150-152]()` and `src/ccmain/tesseractclass.cpp:119-123()`.
* **Modes:**
  * `OEM_TESSERACT_ONLY` (0): Legacy engine only [doc/tesseract.1.asc:83]().
  * `OEM_LSTM_ONLY` (1): Neural net LSTM engine only [doc/tesseract.1.asc:84]().
  * `OEM_TESSERACT_LSTM_COMBINED` (2): Combined legacy and LSTM engines [doc/tesseract.1.asc:85]().
  * `OEM_DEFAULT` (3): Default mode based on available data components [doc/tesseract.1.asc:86]().

### Page Segmentation Mode (PSM)
`PSM` dictates how Tesseract divides an input image into lines, words, or blocks before recognition [doc/tesseract.1.asc:60-79]().
* **Code Entities:** Defined as `PageSegMode` in `include/tesseract/publictypes.h` and `include/tesseract/capi.h:71-87()`. Controlled via the `tessedit_pageseg_mode` parameter in `src/ccmain/tesseractclass.cpp:77-83()`.
* **Common Modes:** `PSM_AUTO` (3) for fully automatic page segmentation without OSD [doc/tesseract.1.asc:67](), `PSM_SINGLE_LINE` (7) for single text lines [doc/tesseract.1.asc:71](), and `PSM_SINGLE_CHAR` (10) for isolated characters [doc/tesseract.1.asc:74]().

```mermaid
graph TD
    UserCLI["CommandLineInput"] -->|"--oem N"| OcrEnum["OcrEngineMode in include/tesseract/publictypes.h"]
    UserCLI -->|"--psm N"| PsmEnum["PageSegMode in include/tesseract/publictypes.h"]
    OcrEnum --> InitEngine["Tesseract::init_tesseract_lang_data in src/ccmain/tessedit.cpp:76"]
    PsmEnum --> TessClass["Tesseract::tessedit_pageseg_mode in src/ccmain/tesseractclass.cpp:77"]
    InitEngine --> BaseAPI["TessBaseAPI::Init in src/api/baseapi.cpp"]
    TessClass --> BaseAPI
```
*Sources: [doc/tesseract.1.asc:60-87](), [include/tesseract/publictypes.h](), [include/tesseract/capi.h:65-87](), [src/ccmain/tessedit.cpp:76-152](), [src/ccmain/tesseractclass.cpp:77-83]()*.

---

## 2. Linguistic and Dictionary Subsystems

### Directed Acyclic Word Graph (DAWG)
A `DAWG` is a compressed finite-state automaton used by Tesseract's language model to represent dictionaries, word lists, punctuation patterns, and numeric structures efficiently [src/dict/dawg.h:4-5]().
* **Code Entities:** Represented by the abstract base class `Dawg` in `src/dict/dawg.h:110`(), with concrete implementations like `SquishedDawg` and `Trie`. Methods include `word_in_dawg()` [src/dict/dawg.h:131-132]() and `edge_char_of()` [src/dict/dawg.h:156-157]() for graph traversal.

### Permuter
The `Permuter` classifies the lexical validity and grammatical role of a recognized word string during decoding.
* **Code Entities:** Represented by `PermuterType` associated with `Dawg` instances [src/dict/dawg.h:125-126](), distinguishing dictionary words, number patterns, punctuation, and fragment sequences.

```mermaid
graph TD
    WordChoice["WERD_CHOICE in include/tesseract/ocrclass.h"] -->|Lookup| DawgBase["Dawg::word_in_dawg in src/dict/dawg.h:131"]
    DawgBase --> SquishedDawg["SquishedDawg (Compressed DAWG)"]
    SquishedDawg --> EdgeTraversal["Dawg::edge_char_of in src/dict/dawg.h:156"]
    EdgeTraversal --> PermuterEval["PermuterType Classification in src/dict/dawg.h:125"]
```
*Sources: [src/dict/dawg.h:4-157]()*.

---

## 3. Data Structures and Image Processing Concepts

### Blob (`C_BLOB`, `PBLOB`)
A `Blob` is a connected component of black pixels extracted from an image, representing a character candidate, diacritic mark, or sub-component.
* **Code Entities:** `C_BLOB` is defined with outline structures (`C_OUTLINE`) in `src/dict/dawg.h` and manipulated via iterator classes like `C_BLOB_IT` [src/api/baseapi.cpp:52]().

### Shirorekha / Devanagari Splitting
`Shirorekha` refers to the horizontal top-line connecting characters in scripts like Devanagari and Hindi. Tesseract splits this line during preprocessing to segment individual character glyphs.
* **Code Entities:** Handled by `ShiroRekhaSplitter` declared in `src/textord/devanagari_processing.h` and included in `src/ccmain/tesseractclass.h:34()`.

### Page Result Hierarchy (`PAGE_RES`)
The top-level container holding all structural analysis and recognition results for an entire document page.
* **Code Entities:** `PAGE_RES` manages hierarchical containment structures [src/ccmain/tesseractclass.h:59](): `BLOCK_RES` (blocks), `ROW_RES` (text lines), `WERD_RES` (words), and `BLOB_CHOICE` (character hypotheses and ratings) [src/api/baseapi.cpp:45]().

### RecodeBeamSearch and RecodeNode
The beam search decoder used in the LSTM recognition engine to translate neural network softmax probability outputs into character sequences while integrating dictionary constraints.
* **Code Entities:** Implemented in `recodebeam.h` and managed within `LSTMRecognizer` [src/lstm/lstmrecognizer.h:27]() and `src/lstm/lstmrecognizer.cpp:35()`.

---

## 4. File Formats and Component Management

### Traineddata
The standard binary container format bundling all language-specific models, dictionaries, unicharsets, and neural network weights into a single file [src/ccmain/tessedit.cpp:87-95]().
* **Code Entities:** Managed by `TessdataManager` [src/ccmain/tessedit.cpp:68-69]() using the suffix `.traineddata` (`kTrainedDataSuffix`) [src/api/baseapi.cpp:53]() and serialized via `TFile`. Component types include `TESSDATA_LSTM` and `TESSDATA_LANG_CONFIG` [src/ccmain/tessedit.cpp:114]().

| Component Constant | Description |
| :--- | :--- |
| `TESSDATA_LANG_CONFIG` | Language-specific configuration variables [src/ccmain/tessedit.cpp:114]() |
| `TESSDATA_LSTM` | Neural network weights and architecture definition [src/lstm/lstmrecognizer.cpp:78]() |
| `TESSDATA_LSTM_RECODER` | Character compression and unicharset mapping [src/lstm/lstmrecognizer.cpp:116]() |

*Sources: [src/api/baseapi.cpp:53](), [src/ccmain/tessedit.cpp:68-116](), [src/lstm/lstmrecognizer.cpp:78-116]()*.