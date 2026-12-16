<!-- source: DeepWiki mcp.deepwiki.com · repo opendataloader-project/opendataloader-pdf · page 4 AI Safety Features · fetched 2026-11-19 -->

# AI Safety Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/FilterConfig.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/FilterConfig.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HiddenTextProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HiddenTextProcessor.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/FilterConfigTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/api/FilterConfigTest.java)
- [java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/CidFontDetectionTest.java](java/opendataloader-pdf-core/src/test/java/org/opendataloader/pdf/processors/CidFontDetectionTest.java)
- [java/pom.xml](java/pom.xml)

</details>



## Purpose and Scope

This document covers the AI safety layer built into the `opendataloader-pdf` system. It is designed to prevent **Indirect Prompt Injection** attacks and other malicious exploits where attackers embed hidden instructions into PDFs that are invisible to humans but readable by Large Language Models (LLMs). The system uses accessibility-inspired heuristics to ensure downstream agents see only what a human reader would see.

For details on specific implementations, see the following child pages:
- [Content Filtering System](#4.1) — Technical details of `hidden-text`, `off-page`, `tiny`, and `sanitize` filters.
- [Tagged PDF and Accessibility](#4.2) — How the system leverages PDF structure trees for semantic integrity and WCAG compliance.

## Overview

LLM-powered workflows are vulnerable to text embedded in "blind spots" like white-on-white text, sub-pixel fonts, or invisible layers. `opendataloader-pdf` implements a defense strategy that analyzes content using heuristics similar to WCAG (Web Content Accessibility Guidelines) techniques to strip or flag invisible content via the `ContentFilterProcessor` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:36-39]().

```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        UserPDF["User PDF Document"]
    end

    subgraph "Code Entity Space (Java Core)"
        direction TB
        Proc["ContentFilterProcessor"]
        Cfg["FilterConfig"]
        TextProc["TextProcessor"]
        HiddenProc["HiddenTextProcessor"]
        
        Proc -- "consults" --> Cfg
        Proc -- "delegates to" --> TextProc
        Proc -- "invokes" --> HiddenProc
    end

    subgraph "Safety Layer Logic"
        direction LR
        HT["HiddenTextProcessor.findHiddenText"]
        OP["filterOutOfPageContents"]
        TF["TextProcessor.filterTinyText"]
        BG["processBackgrounds"]
    end

    UserPDF --> Proc
    Proc --> HT
    Proc --> OP
    Proc --> TF
    Proc --> BG
    HT & OP & TF & BG --> CleanOutput["Safe Markdown/JSON"]
```
**AI Safety Pipeline Overview**

Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:53-87](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HiddenTextProcessor.java:30-41]()

## Common Attack Vectors

The system is configured to defend against the following common PDF-based injection techniques by default in the `FilterConfig` [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/FilterConfig.java:28-34]():

| Vector | Technique | Default Status | Implementation |
| :--- | :--- | :--- | :--- |
| **Whiteout / Transparent** | Text color matches background (Low Contrast) | **Optional** (`filterHiddenText`) | `HiddenTextProcessor` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HiddenTextProcessor.java:31-31]() |
| **Off-page** | Text placed outside the visible `MediaBox` | **Enabled** (`filterOutOfPage`) | `filterOutOfPageContents` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:129-141]() |
| **Tiny text** | Sub-pixel font sizes (e.g. < 1pt) | **Enabled** (`filterTinyText`) | `TextProcessor.filterTinyText` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:60-63]() |
| **Hidden Layers** | Content in Optional Content Groups (OCGs) | **Enabled** (`filterHiddenOCG`) | `FilterConfig.isFilterHiddenOCG` [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/FilterConfig.java:147-150]() |
| **PII Leakage** | Emails, Phones, IP addresses | **Disabled** (`filterSensitiveData`) | `SanitizationRule` regex patterns [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/FilterConfig.java:37-78]() |

Sources: [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/FilterConfig.java:28-78](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:53-87]()

## Configuration and Control

Safety features are managed via the `FilterConfig` class [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/FilterConfig.java:28-28](). This configuration allows fine-grained control over which filters are active during the extraction process.

### CID Font and Extraction Integrity
The system includes safety checks for extraction quality. If more than 30% of characters are detected as "replacement characters" (U+FFFD), typically caused by missing `ToUnicode` mappings in CID fonts, the system logs a warning recommending a switch to hybrid OCR modes [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:77-83]().

### Sanitization Rules
The system provides a built-in set of `SanitizationRule` objects using regex patterns to identify sensitive data like emails, credit card numbers, and IP addresses [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/FilterConfig.java:37-78](). Users can programmatically add or remove rules using `addFilterRule` and `removeFilterRule` [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/FilterConfig.java:193-204]().

Sources: [java/opendataloader-pdf-api/src/main/java/org/opendataloader/pdf/api/FilterConfig.java:189-205](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:75-83]()

## Relationship to Accessibility

The safety layer is intrinsically linked to PDF Accessibility. A "Safe" PDF for an AI is often one that is "Accessible" to a human using assistive technology. The `AutoTaggingProcessor` creates a structure tree that establishes a logical reading order [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java:94-95]().

```mermaid
graph LR
    subgraph "Accessibility Entities"
        TagTree["AutoTaggingProcessor"]
        WCAG["VeraPDF WCAG Algorithms"]
    end

    subgraph "Safety Entities"
        Filter["ContentFilterProcessor"]
        Contrast["ContrastRatioConsumer"]
    end

    TagTree -- "Defines logical flow" --> Filter
    WCAG -- "Provides entity detection" --> Filter
    Filter -- "uses" --> Contrast
    Contrast -- "calculates" --> SafetyCheck["Visibility/Contrast Safety"]
```
**Relationship between Accessibility and Safety**

By leveraging the PDF structure tree (Tagged PDF), the system identifies semantic elements like `ListItem` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java:29-29]() and `TableBorder` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java:31-31](), ensuring that the extraction follows the author's intended hierarchy rather than just visual positioning.

Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java:23-35](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/HiddenTextProcessor.java:45-53]()

## Child Pages

For more detailed technical information, please refer to:

### 4.1 [Content Filtering System](#4.1)
Details the algorithmic implementation of `ContentFilterProcessor`, `HiddenTextProcessor`, and the `SanitizationRule` set used for PII detection. Covers how background detection [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/ContentFilterProcessor.java:95-112]() and bounding box overlaps are calculated.

### 4.2 [Tagged PDF and Accessibility](#4.2)
Explains how native PDF structure tags provide a "ground truth" for extraction via `AutoTaggingProcessor` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/AutoTaggingProcessor.java:80-95](). Covers compliance with PDF/UA and how the system reconstructs document hierarchy.

---

