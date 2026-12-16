<!-- source: DeepWiki mcp.deepwiki.com · repo kaixindelele/ChatPaper · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chat_translate.py](chat_translate.py)
- [readme_en.md](readme_en.md)
- [source/_static/ChatPaper.png](source/_static/ChatPaper.png)
- [source/index.rst](source/index.rst)
- [source/tutorial/getting_started.md](source/tutorial/getting_started.md)

</details>



ChatPaper is a comprehensive tool for automating academic paper processing using AI. It enables researchers to efficiently extract key information from papers by providing automated summaries, translations, reviews, and analyses. ChatPaper aims to reduce the time needed to screen relevant research publications and make academic knowledge more accessible, especially across language barriers.

For information about installation and configuration, see [Installation and Setup](#2).

## Core Functionality

ChatPaper provides a suite of features designed to accelerate the research workflow:

1. **Paper Summarization** - Extracts key information from papers into a structured format
2. **Paper Translation** - Translates papers between languages while maintaining technical terminology
3. **Paper Review** - Analyzes strengths and weaknesses of papers and suggests improvements
4. **Review Response Generation** - Assists in crafting responses to reviewer comments
5. **Google Scholar Integration** - Searches and organizes papers from Google Scholar

### System Components Diagram

```mermaid
graph TD
    User((User)) --> |"Interacts with"| CLI["Command Line Interface"]
    User --> |"Interacts with"| Web["Web Interface"]
    
    CLI --> |"Main paper summarizer"| ChatPaper["chat_paper.py"]
    CLI --> |"ArXiv specialized"| ChatArxiv["chat_arxiv.py"]
    CLI --> |"Translates papers"| ChatTranslate["chat_translate.py"]
    CLI --> |"Reviews papers"| ChatReviewer["chat_reviewer.py"]
    CLI --> |"Responds to reviews"| ChatResponse["chat_response.py"]
    CLI --> |"Google Scholar interface"| GSSpider["google_scholar_spider.py"]
    
    Web --> |"Uses"| Flask["Flask Web Server"]
    Web --> |"Deploys on"| HF["HuggingFace Spaces"]
    Web --> |"Containerized with"| Docker["Docker"]
    
    ChatPaper --> |"Fetches papers from"| ArXiv["arXiv API"]
    ChatArxiv --> |"Fetches papers from"| ArXiv
    GSSpider --> |"Fetches papers from"| GoogleScholar["Google Scholar"]
    
    ChatPaper --> |"Uses"| OpenAI["OpenAI API"]
    ChatArxiv --> |"Uses"| OpenAI
    ChatTranslate --> |"Uses"| OpenAI
    ChatReviewer --> |"Uses"| OpenAI
    ChatResponse --> |"Uses"| OpenAI
    
    ChatTranslate --> |"Uses"| SciPDF["scipdf_parser"]
    SciPDF --> |"Uses"| Grobid["GROBID Service"]
```

Sources: [README.md:65-93](), [readme_en.md:22-37]()

## Paper Processing Workflow

The system processes papers through a series of well-defined steps, from retrieval to final output.

### Paper Summarization Workflow

```mermaid
sequenceDiagram
    participant User
    participant ChatPaper as "chat_paper.py"
    participant ArXiv
    participant Paper as "Paper Class"
    participant OpenAI
    participant Export as "Export File"

    alt "Local PDF path provided"
        User->>ChatPaper: "Run with --pdf_path"
        ChatPaper->>Paper: "Create Paper object"
    else "ArXiv search"
        User->>ChatPaper: "Run with --query"
        ChatPaper->>ArXiv: "Search papers"
        ArXiv->>ChatPaper: "Return search results"
        ChatPaper->>ChatPaper: "Filter by keywords"
        ChatPaper->>ArXiv: "Download PDFs"
        ArXiv->>ChatPaper: "Return PDF files"
        ChatPaper->>Paper: "Create Paper objects"
    end

    Paper->>Paper: "parse_pdf()"
    Paper->>Paper: "Extract sections"
    Paper->>ChatPaper: "Return paper data"

    ChatPaper->>OpenAI: "Send title, abstract, intro"
    OpenAI->>ChatPaper: "Return summary"
    
    ChatPaper->>OpenAI: "Send methods with summary"
    OpenAI->>ChatPaper: "Return method analysis"
    
    ChatPaper->>OpenAI: "Send conclusion with previous results"
    OpenAI->>ChatPaper: "Return conclusion summary"
    
    ChatPaper->>Export: "Write markdown/text summary"
    ChatPaper->>User: "Display completion message"
```

Sources: [README.md:147-173](), [readme_en.md:38-41]()

## Translation Functionality

The translation feature in ChatPaper is implemented in the `chat_translate.py` module, which processes PDFs and translates their content using the OpenAI API.

### Translation Process

```mermaid
graph TD
    Start["Start Translation"] --> ParsePDF["Parse PDF with scipdf_parser"]
    ParsePDF --> IdentifyDomain["Identify Paper Domain"]
    IdentifyDomain --> TranslateTitle["Translate Title"]
    TranslateTitle --> TranslateAbstract["Translate Abstract"]
    TranslateAbstract --> TranslateSections["Translate Each Section"]
    TranslateSections --> Output["Output Markdown Document"]
    
    IdentifyDomain --> |"Uses"| ApiCall1["chat_check_domain()"]
    TranslateTitle --> |"Uses"| ApiCall2["chat_translate_part()"]
    TranslateAbstract --> |"Uses"| ApiCall2
    TranslateSections --> |"Uses"| ApiCall2
    
    ApiCall1 --> |"Calls"| OpenAI["OpenAI API"]
    ApiCall2 --> |"Calls"| OpenAI
    
    ParsePDF --> |"Uses"| SciPDF["scipdf_parser.parse_pdf_to_dict()"]
```

Sources: [chat_translate.py:1-44](), [chat_translate.py:126-156](), [chat_translate.py:157-233]()

## Deployment Options

ChatPaper supports multiple deployment methods to accommodate different user needs:

### Deployment Options Diagram

```mermaid
graph TD
    subgraph "LocalDeployment"
        CLI["Command Line Interface"]
        Flask["Flask Web Server"]
        PythonDeps["Python Dependencies"]
        ApiKey["apikey.ini"]
    end
    
    subgraph "DockerDeployment"
        DockerCompose["docker-compose.yml"]
        Dockerfile
        Container["Docker Container"]
        ApiKeyDocker["OpenAI Key in docker-compose"]
        Grobid["GROBID Service"]
    end
    
    subgraph "CloudDeployment"
        HF["HuggingFace Spaces"]
        Website["chatpaper.org"]
    end
    
    User((User)) --> CLI
    User --> Flask
    User --> DockerCompose
    User --> HF
    User --> Website
    
    CLI --> PythonDeps
    CLI --> ApiKey
    Flask --> PythonDeps
    Flask --> ApiKey
    
    DockerCompose --> Dockerfile
    Dockerfile --> Container
    Container --> Grobid
    ApiKeyDocker --> Container
```

Sources: [README.md:182-345](), [readme_en.md:54-147](), [source/tutorial/getting_started.md:1-22]()

## OpenAI API Integration

ChatPaper relies heavily on OpenAI's API for its core functionality. The interaction with the API is designed to be resilient and efficient through several important mechanisms:

1. **Retry Mechanism**: Uses the `tenacity` library to handle API failures with exponential backoff
2. **Token Management**: Uses `tiktoken` to count tokens and manage API usage
3. **Context Splitting**: Handles long documents by selecting appropriate models based on content length

### API Interaction Example

```mermaid
graph TD
    TranslateFunction["chat_translate_part()"] --> |"1. Count tokens"| TokenCounter["tiktoken encoder"]
    TokenCounter --> |"2. Select model based on length"| ModelSelection["gpt-3.5-turbo or gpt-3.5-turbo-16k"]
    ModelSelection --> |"3. Prepare messages"| MessagePrep["Format system, assistant, user messages"]
    MessagePrep --> |"4. API call with retry"| ApiCall["OpenAI ChatCompletion.create()"]
    ApiCall --> |"5. Process response"| ResponseProcessing["Extract content, count tokens, measure time"]
    
    subgraph "Tenacity Decorator"
        RetryLogic["@tenacity.retry"]
        RetryParams["wait_exponential, stop_after_attempt(8)"]
    end
    
    RetryLogic --> TranslateFunction
    RetryParams --> RetryLogic
```

Sources: [chat_translate.py:44-124](), [chat_translate.py:10-28]()

## Usage Examples

ChatPaper can be used in various scenarios. Here are some common command-line examples:

### Command-Line Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `--pdf_path` | Path to local PDF file | `''` (empty) |
| `--query` | ArXiv search query | `'all: ChatGPT robot'` |
| `--key_word` | User research field keywords | `'reinforcement learning'` |
| `--filter_keys` | Keywords to filter papers by | `'ChatGPT robot'` |
| `--max_results` | Maximum number of results | `1` |
| `--sort` | ArXiv sorting criterion | `arxiv.SortCriterion.Relevance` |
| `--save_image` | Whether to save images | `False` |
| `--file_format` | Output file format | `'md'` |
| `--language` | Output language | `'zh'` (or `'en'`) |

### Example Commands

```bash
# Search and summarize papers from ArXiv
python chat_paper.py --query "chatgpt robot" --filter_keys "chatgpt robot" --max_results 3 --language en

# Process local PDF
python chat_paper.py --pdf_path "path/to/paper.pdf"

# Translate a paper
python chat_translate.py --pdf_path "path/to/paper.pdf" --task "翻译"

# Specialized ArXiv search with time constraints
python chat_arxiv.py --query "chatgpt robot" --page_num 2 --max_results 3 --days 10
```

Sources: [README.md:207-216](), [README.md:277-297](), [readme_en.md:68-72](), [readme_en.md:74-84]()

For more detailed usage instructions and examples, please refer to the [Usage Guides](#4) section.

---

