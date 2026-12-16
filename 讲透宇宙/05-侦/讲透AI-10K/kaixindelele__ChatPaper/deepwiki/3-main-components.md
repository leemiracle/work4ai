<!-- source: DeepWiki mcp.deepwiki.com · repo kaixindelele/ChatPaper · page 3 Main Components · fetched 2026-11-19 -->

# Main Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apikey.ini](apikey.ini)
- [chat_arxiv.py](chat_arxiv.py)
- [chat_paper.py](chat_paper.py)
- [chat_translate.py](chat_translate.py)

</details>



This document provides a detailed overview of the main software components that make up the ChatPaper system. ChatPaper is a comprehensive suite of tools designed to automate the process of summarizing, analyzing, and translating research papers. For information about system architecture and high-level concepts, see [System Architecture](#1.2). For installation and configuration details, see [Installation and Setup](#2).

## Core Components Overview

ChatPaper consists of several specialized scripts that work together to process research papers:

```mermaid
graph TD
    User(["User"])
    
    subgraph "Core Processing Components"
        CP["chat_paper.py<br>Main paper summarizer"]
        CA["chat_arxiv.py<br>ArXiv interface"]
        CT["chat_translate.py<br>Paper translator"]
    end
    
    subgraph "Paper Sources"
        Arxiv["ArXiv API"]
        LocalPDF["Local PDF files"]
    end
    
    subgraph "LLM Integration"
        OAPI["OpenAI API"]
    end
    
    subgraph "Data Classes"
        Paper["Paper Class<br>PDF parsing & structure"]
        Reader["Reader Class<br>API interaction"]
    end
    
    User --> CP
    User --> CA
    User --> CT
    
    CP --> Paper
    CP --> Reader
    CP --> LocalPDF
    
    CA --> Paper
    CA --> Reader
    CA --> Arxiv
    
    CT --> LocalPDF
    
    Reader --> OAPI
    
    Paper --> LocalPDF
```

Sources: [chat_paper.py](), [chat_arxiv.py](), [chat_translate.py]()

The system is built around three main processing scripts that handle different aspects of paper processing, two key data classes that manage paper representation and API interactions, and integrations with external services.

## Data Classes

The ChatPaper system is structured around two main classes that handle different aspects of paper processing:

### Paper Class

The `Paper` class serves as the core data structure for representing and processing a research paper.

```mermaid
classDiagram
    class Paper {
        +String path
        +String title
        +String url
        +String abs
        +List authers
        +Dict section_text_dict
        +PyMuPDF pdf
        +List section_names
        +Dict section_texts
        +Int title_page
        +__init__(path, title, url, abs, authers)
        +parse_pdf()
        +get_paper_info()
        +get_image_path()
        +get_chapter_names()
        +get_title()
        +_get_all_page_index()
        +_get_all_page()
    }
```

Sources: [chat_paper.py:21-278](), [chat_arxiv.py:40-297]()

The Paper class is responsible for:
- Loading and parsing PDF documents using PyMuPDF
- Extracting the paper's title, abstract, and sections
- Identifying section headers and their corresponding content
- Extracting images from the PDF for potential inclusion in summaries

The class implements sophisticated algorithms to identify paper sections based on font sizes and formatting, making it capable of handling various paper formats and structures.

### Reader Class

The `Reader` class manages interactions with external services and handles the overall paper processing workflow.

```mermaid
classDiagram
    class Reader {
        +String user_name
        +String key_word
        +String query
        +SortCriterion sort
        +String language
        +String filter_keys
        +String root_path
        +ConfigParser config
        +List chat_api_list
        +Int cur_api
        +String file_format
        +String gitee_key
        +Int max_token_num
        +Encoding encoding
        +__init__(key_word, query, filter_keys, root_path, gitee_key, sort, user_name, args)
        +get_arxiv(max_results)
        +filter_arxiv(max_results)
        +validateTitle(title)
        +download_pdf(filter_results)
        +try_download_pdf(result, path, pdf_name)
        +upload_gitee(image_path, image_name, ext)
        +summary_with_chat(paper_list)
        +chat_conclusion(text, conclusion_prompt_token)
        +chat_method(text, method_prompt_token)
        +chat_summary(text, summary_prompt_token)
        +export_to_markdown(text, file_name, mode)
        +show_info()
    }
```

Sources: [chat_paper.py:282-724](), [chat_arxiv.py:301-723]()

The Reader class is responsible for:
- Managing API keys and configurations from `apikey.ini`
- Searching and downloading papers from arXiv
- Filtering papers based on user-specified keywords
- Generating summaries by interacting with the OpenAI API
- Handling API rate limits and retries
- Exporting results to markdown or text files

## Processing Pipeline

The following diagram illustrates the end-to-end pipeline for processing a research paper:

```mermaid
flowchart TD
    Start("Start") --> InputType{"Input Type"}
    
    InputType -->|"Local PDF"| ReadPDF["Read local PDF"]
    InputType -->|"ArXiv Search"| SearchArXiv["Search ArXiv"]
    
    SearchArXiv --> FilterResults["Filter by Keywords"]
    FilterResults --> DownloadPDFs["Download PDFs"]
    
    DownloadPDFs --> CreatePaper["Create Paper Object"]
    ReadPDF --> CreatePaper
    
    CreatePaper --> ParsePDF["Parse PDF<br>(Extract sections)"]
    
    ParsePDF --> SummarizeTitle["Summarize Title & Abstract"]
    SummarizeTitle --> SummarizeMethods["Summarize Methods"]
    SummarizeMethods --> SummarizeConclusion["Summarize Conclusion"]
    
    SummarizeConclusion --> ExportResults["Export Results<br>(MD/TXT)"]
    
    ExportResults --> End("End")
```

Sources: [chat_paper.py:452-567](), [chat_arxiv.py:445-561]()

The pipeline consists of several key stages:
1. **Input Acquisition**: Papers can be sourced either from local PDFs or downloaded from ArXiv
2. **PDF Parsing**: The PDF is parsed to extract the title, abstract, sections, and their content
3. **Three-Stage Summarization**:
   - Title and abstract summarization to understand the paper's purpose
   - Methods summarization to capture the technical approach
   - Conclusion summarization and evaluation of the paper's contributions
4. **Export**: Results are formatted and exported as markdown or text files

## LLM Integration

The ChatPaper system relies on Large Language Models (LLMs) through the OpenAI API for summarization and translation tasks:

```mermaid
flowchart TD
    subgraph "LLM Tasks"
        Summary["Paper Summary<br>chat_summary()"]
        Methods["Methods Analysis<br>chat_method()"]
        Conclusion["Conclusion & Evaluation<br>chat_conclusion()"]
        Translation["Paper Translation<br>chat_translate_part()"]
        DomainClassification["Domain Classification<br>chat_check_domain()"]
    end
    
    subgraph "API Management"
        APIKeys["API Keys<br>(apikey.ini)"]
        TokenManagement["Token Management<br>tiktoken"]
        ErrorHandling["Error Handling<br>tenacity retry"]
    end
    
    subgraph "Prompting Strategies"
        TitlePrompt["Title Prompt"]
        AbstractPrompt["Abstract Prompt"]
        MethodsPrompt["Methods Prompt"]
        ConclusionPrompt["Conclusion Prompt"]
        TranslationPrompt["Translation Prompt"]
    end
    
    Summary --> APIKeys
    Methods --> APIKeys
    Conclusion --> APIKeys
    Translation --> APIKeys
    DomainClassification --> APIKeys
    
    Summary --> TokenManagement
    Methods --> TokenManagement
    Conclusion --> TokenManagement
    Translation --> TokenManagement
    
    Summary --> ErrorHandling
    Methods --> ErrorHandling
    Conclusion --> ErrorHandling
    Translation --> ErrorHandling
    
    Summary --> AbstractPrompt
    Methods --> MethodsPrompt
    Conclusion --> ConclusionPrompt
    Translation --> TranslationPrompt
    DomainClassification --> TitlePrompt
```

Sources: [chat_paper.py:569-706](), [chat_arxiv.py:563-710](), [chat_translate.py:44-155]()

Key aspects of the LLM integration include:
- Carefully crafted prompts for different summarization tasks
- Token management to handle long papers
- Error handling and retry logic for API resilience
- Support for multiple API keys with fallback mechanisms

## Script Components

### chat_paper.py

`chat_paper.py` is the primary component for summarizing research papers, capable of processing both local PDFs and papers from arXiv.

**Key Features:**
- Search and download papers from arXiv based on keyword queries
- Filter papers based on user-specified criteria
- Parse and extract structured information from PDFs
- Generate comprehensive summaries using OpenAI's API
- Export summaries in markdown or text format
- Optional image extraction and hosting via Gitee

**Usage Example:**
```
python chat_paper.py --query "chatgpt robot" --filter_keys "chatgpt robot" --max_results 3
```

For local PDF processing:
```
python chat_paper.py --pdf_path "demo.pdf"
```

Sources: [chat_paper.py]()

### chat_arxiv.py

`chat_arxiv.py` specializes in retrieving and processing papers from arXiv, offering more direct and accurate arXiv search capabilities.

**Key Features:**
- Direct web scraping from the arXiv website using BeautifulSoup
- Filtering papers by recency (days parameter)
- More precise control over search results compared to the arxiv API
- Same summarization capabilities as chat_paper.py

**Usage Example:**
```
python chat_arxiv.py --query "chatgpt robot" --page_num 2 --max_results 3 --days 10
```

Sources: [chat_arxiv.py]()

### chat_translate.py

`chat_translate.py` is dedicated to translating research papers using the OpenAI API and the scipdf parser.

**Key Features:**
- Full text translation of PDF papers
- Domain classification for better translation context
- Section-by-section translation
- Support for both translation and summarization tasks
- Automatic handling of different token limits

**Usage Example:**
```
python chat_translate.py
```

Sources: [chat_translate.py]()

## Configuration

The system uses a configuration file (`apikey.ini`) to manage API keys and other settings:

| Section | Key | Description |
|---------|-----|-------------|
| OpenAI | OPENAI_API_KEYS | List of OpenAI API keys |
| OpenAI | OPENAI_API_BASE | Base URL for OpenAI API |
| OpenAI | CHATGPT_MODEL | Model to use (e.g., gpt-3.5-turbo-0301) |
| AzureOpenAI | OPENAI_API_KEYS | Azure OpenAI API key (fallback) |
| AzureOpenAI | OPENAI_API_BASE | Azure OpenAI endpoint |
| AzureOpenAI | OPENAI_API_VERSION | API version for Azure |
| Gitee | api | Gitee API key for image hosting |
| Gitee | owner | Gitee repository owner |
| Gitee | repo | Gitee repository name |
| Gitee | path | Path within repository for images |

Sources: [apikey.ini]()

## Integration Between Components

The following diagram illustrates how the various components interact:

```mermaid
flowchart TD
    User([User]) --> CLI["Command Line Interface"]
    User --> Web["Web Interface<br>(Flask/HuggingFace)"]
    
    CLI --> CP["chat_paper.py"]
    CLI --> CA["chat_arxiv.py"]
    CLI --> CT["chat_translate.py"]
    
    Web --> CP
    Web --> CA
    Web --> CT
    
    CP --> |"Creates"| P["Paper Object"]
    CA --> |"Creates"| P
    CT --> |"Uses"| SciPDF["scipdf_parser"]
    
    P --> |"Parses"| PDF["PDF File"]
    SciPDF --> |"Parses"| PDF
    
    CP --> |"Uses"| OAPI["OpenAI API"]
    CA --> |"Uses"| OAPI
    CT --> |"Uses"| OAPI
    
    CP --> |"Optional"| Gitee["Gitee<br>(Image Hosting)"]
    
    subgraph "Configuration"
        apikey["apikey.ini"]
    end
    
    CP --> apikey
    CA --> apikey
    CT --> apikey
```

Sources: [chat_paper.py](), [chat_arxiv.py](), [chat_translate.py](), [apikey.ini]()

This diagram shows how the main components interact with each other and external services. The system provides multiple entry points (command line and web interface) while components share common functionality but specialize in specific tasks.

For more details on specific components, refer to:
- [chat_paper.py](#3.1) for paper summarization
- [chat_arxiv.py](#3.2) for arXiv integration
- [chat_translate.py](#3.3) for translation functionality
- [ChatReviewer and ChatResponse](#3.4) for paper reviewing and response generation

---

