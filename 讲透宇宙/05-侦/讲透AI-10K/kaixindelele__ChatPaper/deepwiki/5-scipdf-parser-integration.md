<!-- source: DeepWiki mcp.deepwiki.com · repo kaixindelele/ChatPaper · page 5 SciPDF Parser Integration · fetched 2026-11-19 -->

# SciPDF Parser Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scipdf_parser-master/README.md](scipdf_parser-master/README.md)
- [scipdf_parser-master/requirements.txt](scipdf_parser-master/requirements.txt)
- [scipdf_parser-master/scipdf/features/text_utils.py](scipdf_parser-master/scipdf/features/text_utils.py)
- [scipdf_parser-master/scipdf/pdf/__init__.py](scipdf_parser-master/scipdf/pdf/__init__.py)
- [scipdf_parser-master/scipdf/pdf/parse_pdf.py](scipdf_parser-master/scipdf/pdf/parse_pdf.py)

</details>



This document describes the integration and usage of the SciPDF Parser within the ChatPaper system. SciPDF Parser is a Python library that extracts structured information from scientific PDFs, serving as a critical component for the paper analysis capabilities in ChatPaper. For information about the PDF processing pipeline specifically, see [PDF Processing Pipeline](#5.1).

## Overview

SciPDF Parser provides the underlying capabilities to extract structured information from scientific papers in PDF format, enabling the ChatPaper system to analyze, summarize, and translate academic literature. The parser leverages GROBID (GeneRation Of BIbliographic Data) to convert PDFs to structured XML and provides utilities to extract meaningful components like titles, abstracts, sections, references, and figures.

```mermaid
graph TD
    subgraph "SciPDF Parser Core Components"
        GROBID["GROBID Service"]
        PDFFigures["PDFFigures2"]
        ParsePDF["parse_pdf_to_dict()"]
        ParseFigures["parse_figures()"]
        TextUtils["text_utils.py"]
    end
    
    subgraph "ChatPaper Components"
        ChatTranslate["chat_translate.py"]
    end
    
    ChatTranslate --> ParsePDF
    ParsePDF --> GROBID
    ParseFigures --> PDFFigures
    ParsePDF --> TextUtils
```

Sources: [scipdf_parser-master/scipdf/pdf/parse_pdf.py](), [scipdf_parser-master/scipdf/features/text_utils.py]()

## Architecture and Integration

SciPDF Parser integrates with the ChatPaper system primarily through the ChatTranslate module, which uses it to process scientific papers before translation. The parser consists of two main components:

1. **PDF Processing Module**: Handles conversion of PDFs to structured XML and extraction of components
2. **Text Utilities Module**: Provides functions for text analysis and post-processing

```mermaid
sequenceDiagram
    participant User
    participant ChatTranslate as "chat_translate.py"
    participant SciPDF as "SciPDF Parser"
    participant GROBID as "GROBID Service"
    
    User->>ChatTranslate: Request paper translation
    ChatTranslate->>SciPDF: parse_pdf_to_dict(pdf_path)
    SciPDF->>GROBID: Send PDF for processing
    GROBID->>SciPDF: Return structured XML
    SciPDF->>SciPDF: Convert XML to structured dictionary
    SciPDF->>ChatTranslate: Return parsed article
    ChatTranslate->>User: Deliver translated paper
```

Sources: [scipdf_parser-master/scipdf/pdf/parse_pdf.py:369-401]()

## Core Functions

The SciPDF Parser exposes several key functions that enable paper analysis within the ChatPaper system:

| Function | Purpose | File Location |
|----------|---------|---------------|
| `parse_pdf` | Parses PDF to XML or BeautifulSoup using GROBID | parse_pdf.py |
| `parse_pdf_to_dict` | Converts PDF to structured dictionary | parse_pdf.py |
| `parse_sections` | Extracts paper sections from processed XML | parse_pdf.py |
| `parse_references` | Extracts references from processed XML | parse_pdf.py |
| `parse_figure_caption` | Extracts figures and captions from processed XML | parse_pdf.py |
| `parse_figures` | Uses PDFFigures2 to extract figures from PDFs | parse_pdf.py |

Sources: [scipdf_parser-master/scipdf/pdf/__init__.py](), [scipdf_parser-master/scipdf/pdf/parse_pdf.py]()

## Data Structure

When a PDF is processed through SciPDF Parser, it returns a structured dictionary containing the following components:

```
{
    'title': 'Paper Title',
    'abstract': 'Paper Abstract',
    'authors': 'Author1; Author2; ...',
    'pub_date': 'Publication Year',
    'sections': [
        {'heading': 'Section Heading', 'text': 'Section Text'},
        ...
    ],
    'references': [
        {'title': 'Reference Title', 'year': 'Year', 'journal': 'Journal', 'authors': 'Authors'},
        ...
    ],
    'figures': [
        {'figure_label': 'Figure Label', 'figure_type': 'Type', 'figure_id': 'ID', 'figure_caption': 'Caption'},
        ...
    ],
    'formulas': [
        {'formula_id': 'ID', 'formula_text': 'Formula Text', 'formula_coordinates': [x1, y1, x2, y2]},
        ...
    ],
    'doi': 'DOI'
}
```

Sources: [scipdf_parser-master/scipdf/pdf/parse_pdf.py:315-366]()

## Text Analysis Capabilities

SciPDF Parser includes text analysis utilities that process the extracted content:

1. **Readability Statistics**: Computes metrics like Flesch reading ease, SMOG index, and Gunning fog
2. **Text Statistics**: Extracts part-of-speech information, sentence structures, and word counts
3. **Journal Analysis**: Analyzes reference patterns and citation statistics

```mermaid
graph TD
    subgraph "Text Analysis Functions"
        compute_readability["compute_readability_stats()"]
        compute_text["compute_text_stats()"]
        compute_journal["compute_journal_features()"]
        merge_section["merge_section_list()"]
    end
    
    subgraph "External Libraries"
        textstat["textstat"]
        spacy["spacy (en_core_web_sm)"]
        pandas["pandas"]
        numpy["numpy"]
    end
    
    compute_readability --> textstat
    compute_text --> spacy
    compute_journal --> pandas
    compute_journal --> numpy
    merge_section --> SECTIONS_MAPS["Section Mapping Dictionary"]
```

Sources: [scipdf_parser-master/scipdf/features/text_utils.py]()

## GROBID Integration

SciPDF Parser relies heavily on GROBID, an open-source tool for extracting structured information from scholarly documents. By default, it connects to a local GROBID service running on port 8070.

Key aspects of the GROBID integration:

1. **Service Connection**: The parser connects to a GROBID service at a configurable URL
2. **Processing Options**: Supports both header-only and full-text processing
3. **Coordinate Extraction**: Can retrieve layout coordinates for elements like figures and formulas
4. **Flexible Input**: Accepts PDF files as paths, URLs, or byte strings

Sources: [scipdf_parser-master/scipdf/pdf/parse_pdf.py:12-16](), [scipdf_parser-master/scipdf/pdf/parse_pdf.py:42-110]()

## Usage Within ChatPaper

SciPDF Parser is primarily utilized in the ChatTranslate component for paper processing before translation. When a user requests a paper translation, the following flow occurs:

1. The PDF is submitted to SciPDF Parser via `parse_pdf_to_dict`
2. GROBID processes the PDF and returns structured XML
3. SciPDF Parser extracts components like abstract, sections, and references
4. ChatTranslate uses the structured information for translation
5. The translated paper is returned to the user

This integration enables accurate translation by providing structured content rather than raw text, preserving the paper's organization and meaning.

Sources: [scipdf_parser-master/README.md]()

## Dependencies and Requirements

The SciPDF Parser has several important dependencies:

| Dependency | Purpose | Installation |
|------------|---------|-------------|
| GROBID | PDF to XML conversion | External service (via Docker) |
| PDFFigures2 | Figure extraction | JAR file included |
| Spacy | Text analysis | `pip install spacy` |
| en_core_web_sm | Spacy language model | `python -m spacy download en_core_web_sm` |
| BeautifulSoup | XML parsing | Via requirements.txt |
| Requests | HTTP communication | Via requirements.txt |

A complete list of Python dependencies is available in the requirements.txt file.

Sources: [scipdf_parser-master/requirements.txt](), [scipdf_parser-master/README.md]()

## Limitations and Considerations

When working with the SciPDF Parser integration, users should be aware of the following limitations:

1. **GROBID Dependency**: Requires a running GROBID service (local or remote)
2. **Processing Time**: PDF parsing can be time-intensive for large or complex documents
3. **Language Support**: Primary focus on English-language papers
4. **PDF Quality**: Extraction quality depends on the PDF's structure and clarity
5. **Figure Extraction**: Complete figure extraction requires PDFFigures2

Understanding these limitations is important when troubleshooting issues with the paper processing pipeline.

Sources: [scipdf_parser-master/README.md]()

---

