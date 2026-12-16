<!-- source: DeepWiki mcp.deepwiki.com · repo AI4Finance-Foundation/FinGPT · page 6 FinGPT RAG · fetched 2026-11-12 -->

# FinGPT RAG

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fingpt/FinGPT_FinancialReportAnalysis/README.md](fingpt/FinGPT_FinancialReportAnalysis/README.md)
- [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb](fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/__init__.py](fingpt/FinGPT_FinancialReportAnalysis/utils/__init__.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/earning_calls.py](fingpt/FinGPT_FinancialReportAnalysis/utils/earning_calls.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/format_pdf.py](fingpt/FinGPT_FinancialReportAnalysis/utils/format_pdf.py)
- [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py](fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/README.md](fingpt/FinGPT_RAG/multisource_retrieval/README.md)
- [fingpt/FinGPT_RAG/multisource_retrieval/__init__.py](fingpt/FinGPT_RAG/multisource_retrieval/__init__.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/data/sent_valid_scraped.csv](fingpt/FinGPT_RAG/multisource_retrieval/data/sent_valid_scraped.csv)
- [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py](fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/__init__.py](fingpt/FinGPT_RAG/multisource_retrieval/scrapers/__init__.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/SeekingAlpha_Content.ipynb](fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/SeekingAlpha_Content.ipynb)
- [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/__init__.py](fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/__init__.py)
- [fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/seeking_alpha_scraping.py](fingpt/FinGPT_RAG/multisource_retrieval/scrapers/seeking_alpha/seeking_alpha_scraping.py)
- [fingpt/FinGPT_RAG/requirements.txt](fingpt/FinGPT_RAG/requirements.txt)
- [fingpt/readme.md](fingpt/readme.md)

</details>



FinGPT RAG is a Retrieval Augmented Generation system designed to enhance financial language models by providing external knowledge context from diverse financial sources. This system serves as a critical component bridging the LLMs Layer and Task Layer within the FinGPT ecosystem, enabling more accurate and contextually-rich financial analysis.

For information about financial report analysis using RAG, see [FinGPT Financial Report Analysis](#5).

## Overview

FinGPT RAG improves the capabilities of language models by retrieving relevant financial information from multiple sources and using this information to augment model responses. The system addresses a fundamental limitation of traditional language models: their inability to access recent or specialized financial information not included in their training data.

```mermaid
flowchart TD
    subgraph "FinGPT RAG System"
        direction LR
        
        subgraph "Retrieval Components"
            MR["Multisource Retrieval"]
            NC["News Context Enhancement"]
        end
        
        subgraph "Processing Components"
            Raptor["RAPTOR System"]
            Clustering["Embedding Clustering"]
            Summarization["Hierarchical Summarization"]
        end
        
        subgraph "Integration Components"
            LangchainInt["Langchain Integration"]
            EmbeddingInt["Embedding Models"]
            LLMInt["LLM Interface"]
        end
        
        MR --> Raptor
        NC --> Raptor
        Raptor --> Clustering
        Clustering --> Summarization
        Raptor --> LangchainInt
        EmbeddingInt --> Raptor
        LangchainInt --> LLMInt
    end
    
    FIN["Financial Data"] --> MR
    NEWS["News Sources"] --> NC
    LLMInt --> OUTPUT["Enhanced LLM Responses"]
    
```

Sources: 
- [fingpt/readme.md:7-7]()
- [fingpt/FinGPT_FinancialReportAnalysis/README.md:11-11]()
- [fingpt/FinGPT_RAG/multisource_retrieval/README.md:1-47]()

## Architecture and Components

FinGPT RAG consists of two primary components:

1. **RAPTOR System** - A sophisticated RAG implementation that handles embedding, clustering, and hierarchical summarization of financial text
2. **Multisource Retrieval** - A component for collecting financial information from various news sources and financial reports

### RAPTOR System

RAPTOR (Retrieval Augmented Processing and Text Organization for Reporting) is the core RAG implementation used in FinGPT. It processes financial text through clustering and summarization techniques to provide relevant context to language models.

```mermaid
flowchart TD
    subgraph "RAPTOR System"
        direction TB
        
        Input["Input Text"] --> TextSplitter["text_spliter()"]
        TextSplitter --> EmbedCluster["embed_cluster_texts()"]
        
        subgraph "Clustering Pipeline"
            EmbedCluster --> GlobalClustering["global_cluster_embeddings()"]
            GlobalClustering --> GMMCluster["GMM_cluster()"]
            GMMCluster --> LocalClustering["local_cluster_embeddings()"]
        end
        
        subgraph "Summarization Pipeline"
            EmbedCluster --> EmbedSummarize["embed_cluster_summarize_texts()"]
            EmbedSummarize --> RecursiveSummarize["recursive_embed_cluster_summarize()"]
        end
        
        RecursiveSummarize --> EnhancedText["Enhanced Context"]
        EnhancedText --> LLMPrompt["LLM Prompt Augmentation"]
    end
```

Sources:
- [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:15-389]()
- [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:283-286]()

The RAPTOR system works by:

1. **Text Splitting**: Dividing long financial texts into manageable chunks
2. **Embedding Generation**: Converting text chunks to vector embeddings
3. **Clustering**: Grouping related information using dimensionality reduction and Gaussian Mixture Models
4. **Hierarchical Summarization**: Creating multi-level summaries of clustered content
5. **Context Integration**: Combining original text with summaries to enhance LLM prompts

#### Key Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `text_spliter()` | Splits text and processes through recursive embedding, clustering, and summarization | [utils/rag.py:352-388]() |
| `recursive_embed_cluster_summarize()` | Performs hierarchical processing of text at multiple levels | [utils/rag.py:314-350]() |
| `embed_cluster_summarize_texts()` | Embeds, clusters, and summarizes text collections | [utils/rag.py:242-311]() |
| `perform_clustering()` | Orchestrates the overall clustering process | [utils/rag.py:111-180]() |
| `global_cluster_embeddings()` | Performs global dimensionality reduction | [utils/rag.py:20-44]() |
| `local_cluster_embeddings()` | Performs local dimensionality reduction within clusters | [utils/rag.py:47-64]() |

Sources:
- [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:15-389]()

### Multisource Retrieval

The Multisource Retrieval component is responsible for gathering financial information from various sources, including news websites, financial reports, and social media. This component enhances the context available to language models by providing recent and relevant financial information.

```mermaid
flowchart TD
    subgraph "Multisource Retrieval System"
        direction TB
        
        Query["Financial Query/Topic"] --> GoogleScraper["scrape_google()"]
        Query --> NewsSources["News Source Selection"]
        
        NewsSources --> YahooScraper["scrape_yahoo_finance_article_page()"]
        NewsSources --> CNBCScraper["scrape_cnbc_article_page()"]
        NewsSources --> ReutersScraper["scrape_reuters()"]
        NewsSources --> BloombergScraper["scrape_bloomberg_article_page()"]
        NewsSources --> SeekingAlphaScraper["scrape_seeking_alpha_article_page()"]
        NewsSources --> MarketScreenerScraper["scrape_market_screener_article_page()"]
        
        YahooScraper --> ContextExtraction["similarity_score()"]
        CNBCScraper --> ContextExtraction
        ReutersScraper --> ContextExtraction
        BloombergScraper --> ContextExtraction
        SeekingAlphaScraper --> ContextExtraction
        MarketScreenerScraper --> ContextExtraction
        
        ContextExtraction --> ContextEnhancement["Contextualized Financial Information"]
    end
```

Sources:
- [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:50-571]()
- [fingpt/FinGPT_RAG/multisource_retrieval/README.md:21-35]()

The Multisource Retrieval system works by:

1. **Source Selection**: Determining which financial news sources to query
2. **Web Scraping**: Extracting financial information from various websites
3. **Relevance Assessment**: Using similarity scoring to identify relevant information
4. **Context Enhancement**: Adding retrieved information to financial statements

#### Supported News Sources

| News Source | Scraper Function | Implementation |
|-------------|------------------|----------------|
| Yahoo Finance | `scrape_yahoo_finance_article_page()` | [news_scraper.py:110-111]() |
| CNBC | `scrape_cnbc_article_page()` | [news_scraper.py:122-123]() |
| Reuters | `scrape_reuters()` | [news_scraper.py:183-234]() |
| Bloomberg | `scrape_bloomberg_article_page()` | [news_scraper.py:149-181]() |
| Seeking Alpha | `scrape_seeking_alpha_article_page()` | [news_scraper.py:395-427]() |
| Market Screener | `scrape_market_screener_article_page()` | [news_scraper.py:100-102]() |

Sources:
- [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:64-427]()

## Integration with FinGPT Ecosystem

FinGPT RAG serves as a bridge between the data sources and language models in the FinGPT framework, enhancing various financial analysis tasks.

```mermaid
flowchart TB
    subgraph "FinGPT Ecosystem Integration"
        direction TB
        
        subgraph "Data Source Layer"
            FinNews["Financial News"]
            FinReports["Financial Reports"]
            EarningsCalls["Earnings Calls"]
            MarketData["Market Data"]
        end
        
        subgraph "FinGPT RAG Layer"
            MSR["Multisource Retrieval"]
            RAPTOR["RAPTOR System"]
            
            MSR --> RAPTOR
        end
        
        subgraph "LLMs Layer"
            LLama["LLama Models"]
            FinGPT["FinGPT Models"]
        end
        
        subgraph "Task Layer"
            SentAnalysis["Sentiment Analysis"]
            ReportAnalysis["Report Analysis"]
            Forecasting["Forecasting"]
            QA["Question Answering"]
        end
        
        FinNews --> MSR
        FinReports --> MSR
        EarningsCalls --> MSR
        
        RAPTOR --> LLama
        RAPTOR --> FinGPT
        
        LLama --> SentAnalysis
        LLama --> ReportAnalysis
        FinGPT --> Forecasting
        FinGPT --> QA
    end
```

Sources:
- [fingpt/readme.md:1-17]()
- [fingpt/FinGPT_FinancialReportAnalysis/README.md:1-53]()
- [fingpt/FinGPT_RAG/multisource_retrieval/README.md:1-47]()

## Implementation Details

### Embedding and Clustering

The RAPTOR system uses multiple embedding and clustering techniques to process financial text effectively:

1. **Dimensionality Reduction**: UMAP (Uniform Manifold Approximation and Projection) is used for both global and local dimensionality reduction of embeddings.

2. **Cluster Optimization**: Gaussian Mixture Models with Bayesian Information Criterion are used to determine the optimal number of clusters.

3. **Hierarchical Processing**: Text is processed at multiple levels, with each level building on the summaries from previous levels.

```python
def perform_clustering(
    self,
    embeddings: np.ndarray,
    dim: int,
    threshold: float,
) -> List[np.ndarray]:
    # Global dimensionality reduction
    reduced_embeddings_global = self.global_cluster_embeddings(embeddings, dim)
    # Global clustering
    global_clusters, n_global_clusters = self.GMM_cluster(
        reduced_embeddings_global, threshold
    )
    
    # Local clustering within each global cluster...
```

Sources:
- [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:111-180]()

### Langchain Integration

FinGPT RAG integrates with the Langchain framework to connect with language models and create prompt templates:

```python
template = """Here is a sub-set of LangChain Expression Langauge doc. 
        
LangChain Expression Langauge provides a way to compose chain in LangChain.
        
Give a detailed summary of the documentation provided.
        
Documentation:
{context}
"""
prompt = ChatPromptTemplate.from_template(template)
chain = prompt | self.model | StrOutputParser()
```

Sources:
- [fingpt/FinGPT_FinancialReportAnalysis/utils/rag.py:283-293]()
- [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:221-230]()

### Similarity Assessment for Relevance

The Multisource Retrieval component uses a similarity scoring function to determine if retrieved content is relevant to the original query:

```python
def similarity_score(a, b):
    words_a = a.split()
    words_b = b.split()
    matching_words = 0

    for word_a in words_a:
        for word_b in words_b:
            if word_a in word_b or word_b in word_a:
                matching_words += 1
                break

    similarity = matching_words / min(len(words_a), len(words_b))
    return similarity
```

Sources:
- [fingpt/FinGPT_RAG/multisource_retrieval/news_scraper.py:50-62]()

## Use Cases and Applications

### Financial Report Analysis

FinGPT RAG is used in the Financial Report Analysis project to provide enhanced context for analyzing financial reports like annual reports (10-K). The RAPTOR system processes these reports to enable more accurate and insightful analysis.

Sources:
- [fingpt/FinGPT_FinancialReportAnalysis/README.md:5-11]()
- [fingpt/FinGPT_FinancialReportAnalysis/reportanalysis.ipynb:283-286]()

### Sentiment Analysis Enhancement

FinGPT RAG improves sentiment analysis of financial statements by providing additional context. Experiments show that RAG-enhanced sentiment classification achieves higher accuracy (81.3%) compared to non-RAG approaches (78.8%).

Sources:
- [fingpt/FinGPT_RAG/multisource_retrieval/README.md:37-40]()

### News Context Enhancement

The Multisource Retrieval component enriches financial statements with relevant context from financial news sources, providing a more comprehensive view for analysis.

Sources:
- [fingpt/FinGPT_RAG/multisource_retrieval/README.md:29-35]()

## Performance and Benchmarks

Experiments comparing RAG-enhanced sentiment classification with non-RAG approaches show an improvement in accuracy:

| Approach | Accuracy |
|----------|----------|
| Non-RAG | 78.77% |
| RAG-enhanced | 81.31% |

This demonstrates the value of providing additional context through the RAG system for financial analysis tasks.

Sources:
- [fingpt/FinGPT_RAG/multisource_retrieval/README.md:37-40]()

## Conclusion

FinGPT RAG is a key component of the FinGPT ecosystem that enhances language models with external financial knowledge. By integrating sophisticated retrieval, clustering, and summarization techniques, it enables more accurate and contextually rich financial analysis across various tasks. The system's modular design allows it to be used with different language models and applied to different financial analysis scenarios.

---

