<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinGPT · page 5 Financial Report Analysis · fetched 2026-11-19 -->

# Financial Report Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fingpt/FinGPT_FinancialReportAnalysis/README.md](fingpt/FinGPT_FinancialReportAnalysis/README.md)
- [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb](fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/__init__.py](fingpt/FinGPT_FinancialReportAnalysis/utils/__init__.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/earning_calls.py](fingpt/FinGPT_FinancialReportAnalysis/utils/earning_calls.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/format_pdf.py](fingpt/FinGPT_FinancialReportAnalysis/utils/format_pdf.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py](fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py)
- [fingpt/readme.md](fingpt/readme.md)

</details>



This document provides a technical overview of the Financial Report Analysis system within the FinGPT ecosystem. This component enables detailed analysis of financial reports (specifically 10-K annual reports) using advanced language models to generate comprehensive insights into a company's financial health and performance. For information about general sentiment analysis capabilities, see [FinGPT Sentiment Analysis](#3).

## Overview

The Financial Report Analysis module provides tools for analyzing financial reports using language models. It extracts information from annual reports (10-K) and generates comprehensive analysis in PDF format, offering insights into a company's financial health and performance over the fiscal year.

The system supports both OpenAI's models (like GPT-4) and locally deployed Large Language Models (LLMs) through Ollama. It features a Retrieval Augmented Generation (RAG) system called RAPTOR for enhanced question-answering and summarization capabilities.

```mermaid
graph TD
    subgraph "User Interaction"
        User["User"]
        Reports["Financial Reports"]
        PDFOutput["PDF Analysis Report"]
    end

    subgraph "FinGPT Financial Report Analysis"
        ReportAnalysis["ReportAnalysis Class"]
        RAGSystem["RAPTOR RAG System"]
        EarningsCalls["Earnings Call Processor"]
        ReportProcessing["Report Processing Pipeline"]
    end

    subgraph "External Systems"
        SEC["SEC API"]
        YF["YFinance API"]
        FMP["Financial Modeling Prep API"]
        LLM["Language Models<br/>(OpenAI GPT/Local LLMs)"]
    end

    User --> ReportAnalysis
    Reports --> ReportProcessing
    ReportAnalysis --> RAGSystem
    ReportAnalysis --> ReportProcessing
    RAGSystem --> LLM
    ReportProcessing --> EarningsCalls
    ReportProcessing --> SEC
    ReportProcessing --> YF
    ReportProcessing --> FMP
    ReportAnalysis --> PDFOutput
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/README.md:1-15]()

## Core Components

### ReportAnalysis Class

The `ReportAnalysis` class is the central component of the system. It manages the entire process from data retrieval to report generation.

Key responsibilities:
- Initialize analysis for a specific ticker symbol
- Retrieve stock information and financial reports
- Coordinate the use of RAG for processing reports
- Generate the final analysis report

```mermaid
classDiagram
    class ReportAnalysis {
        +string ticker_symbol
        +object stock
        +dict info
        +string project_dir
        +string cache_dir
        +object extractor
        +string report_address
        +string system_prompt
        +__init__(ticker_symbol)
        +get_target_price()
        +get_stock_performance()
        +get_sec_report_address()
        +extract_report()
        +generate_report()
    }
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:362-410]()

### RAPTOR RAG System

The RAPTOR (Retrieval Augmented Processing and Text Optimization for Reports) system provides advanced RAG capabilities through the `Raptor` class. It enhances the analysis process by:

1. Chunking large financial documents
2. Embedding text chunks
3. Clustering similar information
4. Generating targeted summaries
5. Providing context-aware responses to specific queries

```mermaid
flowchart TD
    subgraph "RAPTOR RAG Pipeline"
        direction LR
        Doc["Financial Document"]
        Split["Text Splitter"]
        Embed["Embedding Generation"]
        Cluster["Clustering Algorithm"]
        Summary["Text Summarization"]
        Query["Query Answering"]
    end
    
    Doc --> Split
    Split --> Embed
    Embed --> Cluster
    Cluster --> Summary
    Doc & Summary --> Query
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:15-388]()

## Technical Implementation

### Embedding and Clustering Process

The RAPTOR system uses a sophisticated embedding and clustering approach:

1. **Text Splitting**: Large documents are split into manageable chunks using `RecursiveCharacterTextSplitter`
2. **Embedding**: Text chunks are converted to vector embeddings using either OpenAI embeddings or sentence transformers
3. **Global Clustering**: UMAP dimensionality reduction followed by Gaussian Mixture Model clustering
4. **Local Clustering**: Further refinement within global clusters
5. **Hierarchical Summarization**: Summaries generated at multiple levels

```mermaid
flowchart TB
    subgraph "Embedding and Clustering Pipeline"
        InputText["Input Text"]
        TextSplitter["RecursiveCharacterTextSplitter"]
        Embeddings["Vector Embeddings"]
        GlobalDimReduction["UMAP Global Dimensionality Reduction"]
        GlobalClustering["GMM Global Clustering"]
        LocalDimReduction["UMAP Local Dimensionality Reduction"]
        LocalClustering["GMM Local Clustering"]
        HierarchicalSummaries["Hierarchical Summaries"]
    end
    
    InputText --> TextSplitter
    TextSplitter --> Embeddings
    Embeddings --> GlobalDimReduction
    GlobalDimReduction --> GlobalClustering
    GlobalClustering --> LocalDimReduction
    LocalDimReduction --> LocalClustering
    LocalClustering --> HierarchicalSummaries
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:20-180]()

### Data Sources and Retrieval

The system integrates with multiple data sources to obtain comprehensive financial information:

| Data Source | API/Provider | Purpose |
|-------------|-------------|---------|
| SEC Reports | sec-api.io | Retrieve 10-K annual reports |
| Stock Data | YFinance | Historical price data and company info |
| Target Prices | Financial Modeling Prep | Analyst price targets |
| Earnings Calls | discountingcashflows.com | Transcript data |

The `get_earnings_transcript` function retrieves and processes earnings call transcripts:

```mermaid
sequenceDiagram
    participant Client as "ReportAnalysis"
    participant Util as "get_earnings_transcript()"
    participant API as "discountingcashflows.com API"
    
    Client->>Util: Call with quarter, ticker, year
    Util->>API: HTTP GET request
    API-->>Util: JSON response
    Util->>Util: correct_date()
    Util-->>Client: Processed transcript
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/utils/earning_calls.py:40-58]() [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:210-233]()

## Workflow and Output

### Report Generation Process

The overall workflow for generating a financial report analysis:

```mermaid
flowchart LR
    Init["Initialize ReportAnalysis with ticker"]
    GetData["Retrieve Financial Data"]
    GetReport["Extract 10-K Report"]
    ProcessReport["Process with RAPTOR"]
    AnalyzeData["Analyze Financial Metrics"]
    GeneratePDF["Generate PDF Report"]
    
    Init --> GetData
    GetData --> GetReport
    GetReport --> ProcessReport
    ProcessReport --> AnalyzeData
    AnalyzeData --> GeneratePDF
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/README.md:27-48]() [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:362-410]()

### Model Integration

The system supports both OpenAI models and locally deployed models via Ollama:

```mermaid
flowchart TD
    subgraph "Model Selection"
        Config["User Configuration"]
        OpenAICheck{"Use OpenAI?"}
        OpenAIClient["OpenAI Client"]
        OllamaClient["Ollama Client"]
    end
    
    Config --> OpenAICheck
    OpenAICheck -->|Yes| OpenAIClient
    OpenAICheck -->|No| OllamaClient
    
    OpenAIClient --> RAG["RAPTOR RAG System"]
    OllamaClient --> RAG
```

Sources: [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:282-296]()

## System Requirements and Setup

To use the Financial Report Analysis system, you need:

- Python 3.11 or later
- Jupyter Notebook
- SEC API key (obtained from sec-api.io)
- (Optional) Financial Modeling Prep API key
- (Optional) Ollama for local LLM deployment

For local LLM usage, Ollama must be installed and running with desired models loaded. The system can also use OpenAI's API with a valid API key.

Key Python dependencies include:
- reportlab (for PDF generation)
- yfinance (for stock data)
- sec_api (for SEC filings)
- langchain and related components (for RAG implementation)
- sentence-transformers (for embeddings)

Sources: [fingpt/FinGPT_FinancialReportAnalysis/README.md:16-25]() [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:1-198]()

## Integration with FinGPT Ecosystem

The Financial Report Analysis system operates within the FinGPT five-layer architecture:

```mermaid
flowchart TD
    subgraph "FinGPT Layers"
        DSLayer["Data Source Layer"]
        DELayer["Data Engineering Layer"]
        LLMLayer["LLMs Layer"]
        TaskLayer["Task Layer"]
        AppLayer["Application Layer"]
    end
    
    subgraph "Financial Report Analysis"
        DataSources["SEC, YFinance, FMP"]
        TextProcessing["Report Processing"]
        RAGSystem["RAPTOR RAG"]
        ReportAnalysis["Report Analysis Tasks"]
        PDFOutput["PDF Report Generation"]
    end
    
    DSLayer <--> DataSources
    DELayer <--> TextProcessing
    LLMLayer <--> RAGSystem
    TaskLayer <--> ReportAnalysis
    AppLayer <--> PDFOutput
```

Sources: [fingpt/readme.md:1-14]() [fingpt/FinGPT_FinancialReportAnalysis/README.md:1-14]()

## Usage Example

To use the system, users need to:

1. Set up their API keys (SEC API, OpenAI, etc.)
2. Initialize the `ReportAnalysis` class with a ticker symbol
3. Run the analysis process
4. Generate and view the resulting PDF report

The typical initialization code looks like:

```python
ticker_symbol = "TSLA"
report_analysis = ReportAnalysis(ticker_symbol)
# Configure APIs and models
report_analysis.generate_report()
```

The system is designed to be flexible, allowing users to customize their analysis by choosing different LLMs and focusing on specific aspects of financial reports.

Sources: [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:252-297]() [fingpt/FinGPT_FinancialReportAnalysis/README.md:37-48]()

---

