<!-- source: DeepWiki mcp.deepwiki.com · repo kaixindelele/ChatPaper · page 4 Usage Guides · fetched 2026-11-19 -->

# Usage Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [chat_translate.py](chat_translate.py)
- [source/tutorial/reading_papers.md](source/tutorial/reading_papers.md)

</details>



This document provides practical instructions for using the various features of the ChatPaper system. ChatPaper offers a comprehensive set of tools for automating research paper processing, including paper summarization, translation, reviewing, and generating responses to reviewer comments.

For installation instructions, see [Installation and Setup](#2). For information about the main components and their functionality, see [Main Components](#3).

## Overview of Usage Patterns

ChatPaper offers several ways to interact with the system depending on your needs:

```mermaid
graph TD
    User((User)) --> |"Direct Usage"| CLI["Command Line Interface"]
    User --> |"Browser Access"| Web["Web Interface (Port 5000)"]
    User --> |"Containerized"| Docker["Docker Container (Port 28460)"]
    User --> |"Cloud Access"| HF["HuggingFace Spaces"]
    
    CLI --> |Uses| CP["chat_paper.py"]
    CLI --> |Uses| CA["chat_arxiv.py"]
    CLI --> |Uses| CT["chat_translate.py"]
    CLI --> |Uses| CR["chat_reviewer.py"]
    CLI --> |Uses| CRes["chat_response.py"]
    CLI --> |Uses| GS["google_scholar_spider.py"]
    
    Web --> |Runs| Flask["Flask Server (app.py)"]
    Flask --> CP
    Flask --> CA
    Flask --> CT
    Flask --> CR
    Flask --> CRes
    
    Docker --> |Containerizes| Flask
    HF --> |Hosts| Flask
    
    CP --> |Summarizes| Papers["Local or arXiv PDF Papers"]
    CA --> |Searches & Summarizes| ArXiv["arXiv Papers"]
    CT --> |Translates| Papers
    CR --> |Reviews| Papers
    CRes --> |Responds to| Reviews["Paper Reviews"]
    GS --> |Searches| Scholar["Google Scholar"]
```

Sources: [README.md:5-132](), [source/tutorial/reading_papers.md:12-189]()

## Paper Summarization

ChatPaper's primary functionality is summarizing research papers, which can be used through various interfaces.

### Command-line Summarization

The main summarization process flows as follows:

```mermaid
sequenceDiagram
    participant User
    participant ScriptCP as "chat_paper.py"
    participant ScriptCA as "chat_arxiv.py"
    participant ArXivAPI as "arXiv API"
    participant OpenAIAPI as "OpenAI API"
    participant FileSystem as "Export Files"
    
    alt Local PDF Summarization
        User->>ScriptCP: Run with --pdf_path
        ScriptCP->>ScriptCP: Parse PDF with PyMuPDF
        ScriptCP->>ScriptCP: Extract sections
    else arXiv Search and Summarization
        User->>ScriptCA: Run with query parameters
        ScriptCA->>ArXivAPI: Search papers
        ArXivAPI->>ScriptCA: Return search results
        ScriptCA->>ScriptCA: Filter by keywords
        ScriptCA->>ArXivAPI: Download PDFs
        ArXivAPI->>ScriptCA: Return PDF files
        ScriptCA->>FileSystem: Save to pdf_files/
        ScriptCA->>ScriptCA: Parse PDFs with PyMuPDF
    end
    
    alt Using chat_paper.py
        ScriptCP->>OpenAIAPI: Send title, abstract, intro
        OpenAIAPI->>ScriptCP: Return summary
        ScriptCP->>OpenAIAPI: Send methods with summary
        OpenAIAPI->>ScriptCP: Return method analysis
        ScriptCP->>OpenAIAPI: Send conclusion with previous results
        OpenAIAPI->>ScriptCP: Return conclusion summary
    else Using chat_arxiv.py
        ScriptCA->>OpenAIAPI: Similar summarization process
        OpenAIAPI->>ScriptCA: Return summarized sections
    end
    
    alt chat_paper.py
        ScriptCP->>FileSystem: Write to export/
    else chat_arxiv.py
        ScriptCA->>FileSystem: Write to export/
    end
    
    alt chat_paper.py
        ScriptCP->>User: Display completion message
    else chat_arxiv.py
        ScriptCA->>User: Display completion message
    end
```

For local PDF summarization:
```bash
python chat_paper.py --pdf_path "demo.pdf"
```

For batch summarization of multiple PDFs:
```bash
python chat_paper.py --pdf_path "/path/to/papers/folder"
```

For arXiv search and summarization, use either:
```bash
python chat_paper.py --query "chatgpt robot" --filter_keys "chatgpt robot" --max_results 3
```

Or for more precise control:
```bash
python chat_arxiv.py --query "chatgpt robot" --page_num 2 --max_results 3 --days 10
```

Advanced search options:
```bash
# Search by specific fields
python chat_paper.py --query "all: reinforcement learning robot 2023" --filter_keys "reinforcement robot" --max_results 3

# Search by author
python chat_paper.py --query "au: Sergey Levine" --filter_keys "reinforcement robot" --max_results 3
```

Key parameters for summarization:

| Parameter | Description | Default |
|-----------|-------------|---------|
| --pdf_path | Path to local PDF or folder | (empty) |
| --query | arXiv search query | "all: ChatGPT robot" |
| --filter_keys | Keywords to filter papers | "ChatGPT robot" |
| --max_results | Maximum number of papers | 1 |
| --sort | arXiv sort criteria | Relevance |
| --save_image | Whether to save images | False |
| --file_format | Output format (md/txt) | "md" |
| --language | Output language (en/zh) | "zh" |
| --page_num | Pages to search (chat_arxiv.py) | 1 |
| --days | Recent days filter (chat_arxiv.py) | 7 |

Sources: [README.md:175-296](), [source/tutorial/reading_papers.md:14-90]()

### Web Interface for Summarization

Access the summarization functionality through:
- http://127.0.0.1:5000/arxiv - For arXiv search and summarization
- http://127.0.0.1:5000/paper - For local PDF summarization

Example URL with parameters:
```
http://127.0.0.1:5000/arxiv?query=GPT-4&key_word=GPT+robot&page_num=1&max_results=1&days=1&sort=web&save_image=False&file_format=md&language=zh
```

Sources: [source/tutorial/reading_papers.md:104-154]()

## Paper Translation

ChatPaper can translate academic papers from English to Chinese or vice versa using the `chat_translate.py` script.

### Translation Workflow

```mermaid
sequenceDiagram
    participant User
    participant Script as "chat_translate.py"
    participant SciPDF as "scipdf_parser"
    participant GROBID as "GROBID Service"
    participant OpenAIAPI as "OpenAI API"
    participant FileSystem as "MD Files"
    
    User->>Script: Run with PDF path
    Script->>SciPDF: Call parse_pdf()
    SciPDF->>GROBID: Extract text
    GROBID->>SciPDF: Return structured text
    SciPDF->>Script: Return paper sections
    
    Script->>OpenAIAPI: Determine paper domain with chat_check_domain()
    OpenAIAPI->>Script: Return domain
    
    Script->>OpenAIAPI: Translate title with chat_translate_part()
    OpenAIAPI->>Script: Return translated title
    Script->>FileSystem: Write to MD file
    
    Script->>OpenAIAPI: Translate abstract
    OpenAIAPI->>Script: Return translated abstract
    Script->>FileSystem: Append to MD file
    
    loop For each section
        Script->>OpenAIAPI: Translate section
        OpenAIAPI->>Script: Return translation
        Script->>FileSystem: Append to MD file
    end
    
    Script->>User: Display token usage and completion
```

### Setting Up Full-Text Translation

For PDF full-text translation, you need to configure your environment:

1. Setup must be on Ubuntu or MacOS
2. Install dependencies in the scipdf_parser-master folder
3. Install Java 11.0.19:
   ```bash
   sudo apt-get update
   sudo apt-get install openjdk-11-jdk
   ```
4. Start the scipdf service in the background:
   ```bash
   bash serve_grobid.sh
   # Or run in background:
   nohup bash serve_grobid.sh &
   ```
5. Run the translation script:
   ```bash
   python chat_translate.py
   ```

The translation process leverages GROBID for text extraction and OpenAI's API for translation, with optimization for token usage based on the size of the text.

Sources: [chat_translate.py:1-232](), [README.md:394-407]()

## Paper Reviewing and Response Generation

ChatPaper provides tools for reviewing papers and generating responses to reviewer comments.

### Review and Response Workflow

```mermaid
graph TD
    subgraph "Review Generation"
        User1["User"] -->|"Submits Paper"| CR["chat_reviewer.py"]
        CR -->|"Reads PDF"| ParsePDF["Parse PDF"]
        ParsePDF -->|"Extract Content"| Analysis["Analyze Paper"]
        Analysis -->|"Send to"| OpenAI1["OpenAI API"]
        OpenAI1 -->|"Generate"| Review["Paper Review"]
        Review -->|"Save to"| ReviewFile["Review File"]
        Review -->|"Display to"| User1
    end
    
    subgraph "Response Generation"
        User2["User"] -->|"Submits Review Comments"| CResp["chat_response.py"]
        CResp -->|"Reads Comments"| ParseComments["Parse Comments"]
        ParseComments -->|"Send to"| OpenAI2["OpenAI API"]
        OpenAI2 -->|"Generate"| Response["Review Response"]
        Response -->|"Save to"| ResponseFile["Response File"]
        Response -->|"Display to"| User2
    end
```

### Command-line Usage for Reviewing and Response

For reviewing papers:
```bash
python chat_reviewer.py --paper_path "paper.pdf" --research_fields "machine learning" --language "en"
```

For generating responses to reviewer comments:
```bash
python chat_response.py --comment_path "comments.txt" --language "en"
```

### Web Interface for Reviewing and Response

Access the reviewing and response functionality through:
- http://127.0.0.1:5000/reviewer - For paper reviewing
- http://127.0.0.1:5000/response - For generating responses to reviewer comments

Example URL with parameters:
```
http://127.0.0.1:5000/reviewer?paper_path=path/to/paper.pdf&research_fields=machine+learning&language=en
```

Sources: [README.md:64-73](), [source/tutorial/reading_papers.md:142-154]()

## Google Scholar Integration

ChatPaper integrates with Google Scholar for literature surveys through the `google_scholar_spider.py` script.

```mermaid
graph TD
    User["User"] -->|"Submits Query"| GS["google_scholar_spider.py"]
    GS -->|"Searches"| Scholar["Google Scholar API"]
    Scholar -->|"Returns Results"| GS
    GS -->|"Filters & Processes"| Results["Processed Results"]
    Results -->|"Saves to"| CSV["CSV File"]
    Results -->|"Optional"| Plot["Results Plot"]
    Plot -->|"Displays to"| User
    CSV -->|"Available to"| User
```

Example usage:
```bash
python google_scholar_spider.py --kw "deep learning" --nresults 30 --csvpath "./data" --sortby "cit/year" --plotresults 1
```

Key parameters:

| Parameter | Description | Example |
|-----------|-------------|---------|
| --kw | Search keywords | "deep learning" |
| --nresults | Number of results | 30 |
| --csvpath | Path for CSV output | "./data" |
| --sortby | Sort criteria | "cit/year" |
| --plotresults | Generate plot (0/1) | 1 |

Sources: [README.md:245-254](), [source/tutorial/reading_papers.md:94-102]()

## Advanced Integrations

### ChatPaper2Xmind Integration

ChatPaper integrates with ChatPaper2Xmind to convert papers to XMind notes with images and formulas.

```mermaid
graph TD
    User["User"] -->|"Provides PDF"| CP2X["ChatPaper2Xmind"]
    CP2X -->|"Processes"| PDF["PDF Document"]
    CP2X -->|"Extracts"| Images["Images"]
    CP2X -->|"Extracts"| Formulas["Formulas"]
    CP2X -->|"Summarizes with"| OpenAI["OpenAI API"]
    Images -->|"Incorporated into"| XMind["XMind Notes"]
    Formulas -->|"Incorporated into"| XMind
    OpenAI -->|"Summary added to"| XMind
    XMind -->|"Available to"| User
```

To use this integration:
1. Visit the [ChatPaper2Xmind repository](https://github.com/MasterYip/ChatPaper2Xmind)
2. Follow installation instructions
3. Process your PDF papers to generate XMind notes with images and formulas

Sources: [README.md:8-10](), [README.md:18-19]()

## Deployment Options

### Flask Web Server

To run the Flask web server:

```bash
python app.py
```

Access the web interface at:
- http://127.0.0.1:5000/
- http://127.0.0.1:5000/index

Sources: [source/tutorial/reading_papers.md:104-154]()

### Docker Deployment

To deploy using Docker:

1. Install Docker and docker-compose
2. Edit the `docker-compose.yaml` file to add your OpenAI API key:
   ```yaml
   environment:
     - OPENAI_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx # Your key here
   ```
3. Run the container:
   ```bash
   docker-compose up -d
   ```
4. Access the web interface at https://127.0.0.1:28460/

Sources: [README.md:352-376](), [source/tutorial/reading_papers.md:156-179]()

### HuggingFace Spaces Deployment

To deploy using HuggingFace Spaces:

1. Create a HuggingFace account
2. Visit the [ChatPaper repository](https://huggingface.co/spaces/wangrongsheng/ChatPaper)
3. Click "Duplicate this space"
4. Choose visibility (Private or Public)
5. Optionally modify the API key in `app.py`
6. Click "Duplicate Space"

Sources: [README.md:378-392](), [source/tutorial/reading_papers.md:181-190]()

## Troubleshooting

If you encounter issues when using ChatPaper, here are some common problems and solutions:

### API Connection Issues

If you encounter API connection errors:
1. Ensure your proxy settings are correctly configured
2. Add proxy settings to your script:
   ```python
   import os
   os.environ["http_proxy"] = "http://<proxy-ip>:<proxy-port>"
   os.environ["https_proxy"] = "http://<proxy-ip>:<proxy-port>"
   ```
3. Avoid using proxies in mainland China or Hong Kong

### HTTPS Communication Errors

For HTTPS communication errors, try:
```bash
pip install urllib3==1.25.11
```

### Installation Errors

For pip installation errors, try using a Chinese mirror:
```bash
pip install -r requirements.txt -i http://pypi.douban.com/simple --trusted-host pypi.douban.com
```

Sources: [README.md:815-859]()

## Best Practices and Tips

1. **For summarization**: Use specific filter keys to get the most relevant papers.
2. **For translation**: Ensure you have the proper environment setup (Ubuntu/MacOS) before running translation.
3. **For reviews**: Be aware of academic ethics when using automated review generation.
4. **For performance**: The web interface is recommended for casual users, while the command line offers more flexibility for advanced users.
5. **For batch processing**: Set reasonable limits for `max_results` to avoid API rate limiting.

Sources: [README.md:794-814]()

---

