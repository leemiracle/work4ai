<!-- source: DeepWiki mcp.deepwiki.com · repo tesseract-ocr/tesseract · extra page Orientation, Script and Equation Detection · fetched 2026-11-19 -->

# Orientation, Script and Equation Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ccmain/equationdetect.cpp](src/ccmain/equationdetect.cpp)
- [src/ccmain/osdetect.cpp](src/ccmain/osdetect.cpp)
- [src/ccmain/recogtraining.cpp](src/ccmain/recogtraining.cpp)

</details>



This page documents the Orientation, Script and Equation Detection (OSD) subsystem within Tesseract's Page Layout Analysis pipeline. This subsystem is responsible for determining page orientation (0, 90, 180, or 270 degrees), identifying the underlying writing script of text blobs, and detecting mathematical equation regions to segregate them from standard text blocks.

---

## 1. Orientation and Script Detection (OSD)

Orientation and Script Detection analyzes connected components after removing non-text regions (such as horizontal/vertical lines and embedded images) to establish the primary page orientation and script type.

### Core Data Structures and Functions

The primary data structure for OSD is `OSResults`, which accumulates scores for the four possible orientations and various scripts (`src/ccmain/osdetect.cpp:51-143`):

- `orientations[4]`: Stores cumulative evaluation scores for 0, 90, 180, and 270 degrees.
- `scripts_na[4][kMaxNumberOfScripts]`: Two-dimensional array storing script scores across each orientation.
- `update_best_orientation()`: Computes the top orientation and calculates orientation confidence (`oconfidence`) from the difference between the top two scores [src/ccmain/osdetect.cpp:51-71]().
- `update_best_script(int orientation)`: Determines the dominant script for a given orientation and calculates script confidence (`sconfidence`) [src/ccmain/osdetect.cpp:78-99]().

The top-level entry point for OSD execution is `orientation_and_script_detection()` [src/ccmain/osdetect.cpp:176-198](). It relies on `remove_nontext_regions()` to strip lines and pictures via `LineFinder::FindAndRemoveLines` and `ImageFind::FindImages` before component analysis [src/ccmain/osdetect.cpp:147-171]().

### OSD Architecture Diagram

```mermaid
graph TD
    InputImage["Input Image Binary Pix"] --> RemoveNonText["remove_nontext_regions()"]
    RemoveNonText --> LineRemoval["LineFinder::FindAndRemoveLines()"]
    RemoveNonText --> ImageRemoval["ImageFind::FindImages()"]
    RemoveNonText --> CompFind["textord->find_components()"]
    CompFind --> OSDProc["orientation_and_script_detection()"]
    OSDProc --> Results["OSResults Structure"]
    Results --> EvalOrient["OSResults::update_best_orientation()"]
    Results --> EvalScript["OSResults::update_best_script()"]
    
    subclass CodeSpace
        RemoveNonText
        LineRemoval
        ImageRemoval
        OSDProc
        Results
        EvalOrient
        EvalScript
    end
```
Sources: `src/ccmain/osdetect.cpp:51-198`, `include/tesseract/osdetect.h`

---

## 2. Equation Region Detection

Equation region detection identifies mathematical expressions on a page, marking them with specialized bounding block types (`PT_EQUATION`) so that standard text recognition rules do not misinterpret math symbols and special characters.

### Core Class: `EquationDetect`

The equation detection engine is managed by the `EquationDetect` class (`src/ccmain/equationdetect.cpp:98-119`). It instantiates an internal, dedicated Tesseract instance (`equ_tesseract_`) initialized with an equation-specific traineddata component (`equ.traineddata`) [src/ccmain/equationdetect.cpp:107]().

Key methods in `EquationDetect`:
- `EquationDetect(const char *equ_datapath, const char *equ_name)`: Constructor that initializes the internal `equ_tesseract_` with `OEM_TESSERACT_ONLY` [src/ccmain/equationdetect.cpp:98-115]().
- `LabelSpecialText(TO_BLOCK *to_block)`: Resets special text markers (`BSTT_NONE`) for blobs inside a block before specialized classification [src/ccmain/equationdetect.cpp:129-146]().
- `IdentifySpecialText(BLOBNBOX *blobnbox, const int height_th)`: Normalizes individual blobs, passes them to both the language classifier and the equation classifier (`equ_tesseract_.AdaptiveClassifier` vs `lang_tesseract_->AdaptiveClassifier`), and assigns special text types based on rating comparisons [src/ccmain/equationdetect.cpp:148-181]().

### Equation Detection Architecture Diagram

```mermaid
graph TD
    BlockInput["TO_BLOCK Input Data"] --> LabelSpec["EquationDetect::LabelSpecialText()"]
    LabelSpec --> IterateBlobs["Iterate BLOBNBOX_LIST"]
    IterateBlobs --> IdentifySpec["EquationDetect::IdentifySpecialText()"]
    IdentifySpec --> NormalizeBlob["TBLOB::PolygonalCopy & Normalize()"]
    NormalizeBlob --> EquClass["equ_tesseract_.AdaptiveClassifier()"]
    NormalizeBlob --> LangClass["lang_tesseract_->AdaptiveClassifier()"]
    EquClass --> CompareRatings["Compare BLOB_CHOICE Ratings"]
    LangClass --> CompareRatings
    CompareRatings --> MarkEquation["Assign PT_EQUATION / Special Text Type"]

    subclass CodeSpace
        LabelSpec
        IdentifySpec
        NormalizeBlob
        EquClass
        LangClass
        CompareRatings
        MarkEquation
    end
```
Sources: `src/ccmain/equationdetect.cpp:98-181`, `include/tesseract/equationdetect.h`

---

