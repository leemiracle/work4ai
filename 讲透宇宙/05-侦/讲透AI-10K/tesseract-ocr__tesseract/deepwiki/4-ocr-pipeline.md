<!-- source: DeepWiki mcp.deepwiki.com · repo tesseract-ocr/tesseract · page 4 OCR Pipeline · fetched 2026-11-19 -->

# OCR Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccmain/control.cpp](src/ccmain/control.cpp)
- [src/ccmain/docqual.cpp](src/ccmain/docqual.cpp)
- [src/ccmain/fixspace.cpp](src/ccmain/fixspace.cpp)
- [src/ccmain/linerec.cpp](src/ccmain/linerec.cpp)
- [src/ccmain/output.cpp](src/ccmain/output.cpp)
- [src/ccmain/reject.cpp](src/ccmain/reject.cpp)
- [src/ccmain/tessedit.cpp](src/ccmain/tessedit.cpp)
- [src/ccmain/tesseractclass.cpp](src/ccmain/tesseractclass.cpp)
- [src/ccmain/tesseractclass.h](src/ccmain/tesseractclass.h)
- [src/lstm/lstmrecognizer.cpp](src/lstm/lstmrecognizer.cpp)
- [src/lstm/lstmrecognizer.h](src/lstm/lstmrecognizer.h)

</details>



## Purpose and Scope

This document provides a high-level overview of the complete OCR processing pipeline in Tesseract, covering the flow from raw image input to structured text output. It outlines the stages of preprocessing, layout analysis, recognition via dual engines, and result assembly. 

As a parent page, this overview introduces each subsystem and links directly to its detailed child page. For details on public integration APIs, see [Core API](#3).

---

## Pipeline Architecture and Overview

The OCR pipeline consists of a sequence of transformations managed by `TessBaseAPI` [src/api/baseapi.cpp:1-50]() and orchestration methods within `Tesseract` [src/ccmain/tesseractclass.h:78-102](). 

Title: "End-to-End OCR Processing Flow"
```mermaid
graph TD
    Input[""ImageInput""] --> Thresholder[""ImageThresholder<br/>src/ccmain/thresholder.cpp""]
    Thresholder --> Segment[""SegmentPage<br/>src/ccmain/tesseractclass.h""]
    Segment --> Recog[""Recognize<br/>src/ccmain/control.cpp""]
    Recog --> EngineSelect{"OcrEngineMode"}
    EngineSelect -->|"OEM_LSTM_ONLY"| LSTM[""LSTMRecognizer<br/>src/lstm/lstmrecognizer.cpp""]
    EngineSelect -->|"OEM_TESSERACT_ONLY"| Legacy[""AdaptiveClassifier<br/>src/classify/""]
    LSTM --> PageRes[""PAGE_RES Hierarchy<br/>src/ccstruct/pageres.h""]
    Legacy --> PageRes
    PageRes --> Post[""Rejection & Dict<br/>src/ccmain/reject.cpp""]
    Post --> Output[""Output Generation<br/>src/ccmain/output.cpp""]
```
Sources: [src/api/baseapi.cpp:463-477](), [src/ccmain/tesseractclass.h:78-102]()

---

## 4.1 Image Preprocessing

Image preprocessing prepares raw input images for analysis by handling scaling, rotation correction, binarization, and specialized script adjustments like Devanagari shirorekha splitting.

For details, see [Image Preprocessing](#4.1).

Sources: [src/ccmain/tesseractclass.h:34-34](), [src/ccmain/tesseractclass.cpp:84-118]()

---

## 4.2 Page Layout Analysis

Page layout analysis breaks down the binarized image into blocks, paragraphs, text lines, and words. It includes column finding, baseline detection, and table recognition.

For details, see [Page Layout Analysis](#4.2).

### 4.2.1 Paragraph Detection
Paragraph and reading-order detection identify logical text groupings and flow directions.
For details, see [Paragraph Detection](#4.2.1).

### 4.2.2 Orientation, Script and Equation Detection
Orientation and Script Detection (OSD) identifies rotation angles and writing scripts, while equation detection isolates mathematical expressions.
For details, see [Orientation, Script and Equation Detection](#4.2.2).

Sources: [src/ccmain/tesseractclass.h:332-339]()

---

## 4.3 Recognition Engines Overview

Tesseract supports a dual-engine architecture capable of running a legacy pattern-matching engine alongside a modern Long Short-Term Memory (LSTM) neural network engine, controlled via `OcrEngineMode` and orchestrated in `control.cpp`.

For details, see [Recognition Engines Overview](#4.3).

Sources: [src/ccmain/control.cpp:35-88](), [src/ccmain/tesseractclass.h:119-123]()

---

## 4.4 LSTM Recognition Engine

The LSTM recognition engine evaluates line images through a neural network layer hierarchy, performing forward propagation and connectionist temporal classification (CTC) decoding.

Title: "LSTM Line Recognition Bridge"
```mermaid
graph TD
    InputLine[""ImageData<br/>src/textord/""] --> LineRec[""Tesseract::LSTMRecognizeWord<br/>src/ccmain/tesseractclass.h""]
    LineRec --> Recognizer[""LSTMRecognizer::RecognizeLine<br/>src/lstm/lstmrecognizer.cpp""]
    Recognizer --> Fwd[""Network::Forward<br/>src/lstm/network.h""]
    Fwd --> Beam[""RecodeBeamSearch::Decode<br/>src/lstm/recodebeam.cpp""]
    Beam --> WordRes[""WERD_RES Output<br/>src/ccstruct/pageres.h""]
```
Sources: [src/lstm/lstmrecognizer.cpp:223-378](), [src/lstm/lstmrecognizer.h:51-56]()

For details, see [LSTM Recognition Engine](#4.4).

---

## 4.5 RecodeBeamSearch Decoder

The beam search decoder constructs a recognition lattice using `RecodeNode` structures, integrating language models and dictionary constraints to extract optimal text paths.

For details, see [RecodeBeamSearch Decoder](#4.5).

Sources: [src/lstm/recodebeam.cpp:82-110](), [src/lstm/recodebeam.h:85-128]()

---

## 4.6 Adaptive Classifier

The legacy classifier performs feature extraction, class pruning, integer matching against shape tables, and adaptive learning during runtime recognition passes.

For details, see [Adaptive Classifier](#4.6).

Sources: [src/ccmain/tessedit.cpp:35-38]()

---

## 4.7 Result Data Structures

Recognition results are encapsulated in the `PAGE_RES` object hierarchy, containing blocks (`BLOCK_RES`), rows (`ROW_RES`), words (`WERD_RES`), blob choices (`BLOB_CHOICE`), and rejection maps.

For details, see [Result Data Structures](#4.7).

Sources: [src/ccstruct/pageres.h:77-106]()

---

## 4.8 Word Recognition and Chopping

The legacy word recognizer uses chopping algorithms, seam finding, and an associator to segment ambiguous character clusters and evaluate candidate segmentations against training boxes.

For details, see [Word Recognition and Chopping](#4.8).

Sources: [src/ccmain/linerec.cpp:75-127]()

---

## 4.9 Dictionary and Language Model

The language model subsystem (`Dict`) utilizes DAWG/Trie word graphs, custom permutters, stoppers, and ambiguity tables to score and correct recognition hypotheses during segmentation search.

Title: "Dictionary Integration and Search Mapping"
```mermaid
graph TD
    Search[""RecodeBeamSearch::Decode<br/>src/lstm/recodebeam.cpp""] --> DictQuery[""Dict::DawgCheck<br/>src/dict/dict.h""]
    DictQuery --> Permuter[""Dict::Permuter<br/>src/dict/""]
    Permuter --> Stopper[""Dict::Stopper<br/>src/dict/""]
    Stopper --> Ambigs[""UNICHARSET Ambiguities<br/>src/ccutil/unicharset.h""]
    Ambigs --> FinalScore[""Scored WERD_RES<br/>src/ccstruct/pageres.h""]
```
Sources: [src/lstm/lstmrecognizer.cpp:25-26](), [src/ccmain/reject.cpp:30-34]()

For details, see [Dictionary and Language Model](#4.9).

---

