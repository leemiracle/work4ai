<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/WantWords · page 3 Web Application · fetched 2026-11-19 -->

# Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website_RD/settings.py](website_RD/settings.py)
- [website_RD/urls.py](website_RD/urls.py)
- [website_RD/views.py](website_RD/views.py)

</details>



This document provides a detailed technical overview of the WantWords web application, which serves as the primary user interface for accessing the reverse dictionary functionality. The web application is built on the Django framework and connects user inputs to the underlying multi-channel reverse dictionary models for both Chinese and English languages.

For information about the overall system architecture, see [System Architecture](#2). For details about the backend implementation specifically, see [Backend Implementation](#3.1).

## Web Application Overview

The WantWords web application provides a user interface that allows users to search for words by entering descriptions. It supports four language modes:

1. Chinese to Chinese (CC)
2. English to English (EE)
3. Chinese to English (CE)
4. English to Chinese (EC)

The application processes user descriptions, leverages the underlying reverse dictionary models, and returns semantically matching words. It also supports optional clustering of results to organize similar words together.

```mermaid
flowchart TD
    subgraph "User Interface"
        description["Description Input"]
        languageMode["Language Mode Selection"]
        results["Results Display"]
        clustering["Clustering Toggle"]
        feedback["Feedback Mechanism"]
    end

    subgraph "Django Views"
        homeView["home()"]
        chineseRDView["ChineseRD()"]
        englishRDView["EnglishRD()"]
        chineseRDClusterView["ChineseRDCluster()"]
        englishRDClusterView["EnglishRDCluster()"]
        getChDefisView["GetChDefis()"]
        getEnDefisView["GetEnDefis()"]
        feedbackView["feedback()"]
    end

    subgraph "Translation Layer"
        baiduAPI["Baidu Translation API"]
    end

    subgraph "Reverse Dictionary Models"
        chineseModel["Chinese RD Model"]
        englishModel["English RD Model"]
    end

    subgraph "Data Storage"
        wordEmbeddings["Word Embeddings"]
        definitions["Word Definitions"]
        modelFeatures["Model Features"]
    end

    description --> homeView
    languageMode --> homeView
    homeView --> chineseRDView
    homeView --> englishRDView
    homeView --> chineseRDClusterView
    homeView --> englishRDClusterView
    
    chineseRDView --> chineseModel
    englishRDView --> englishModel
    chineseRDClusterView --> chineseModel
    englishRDClusterView --> englishModel
    
    chineseRDView -.Cross-language mode.-> baiduAPI
    englishRDView -.Cross-language mode.-> baiduAPI
    chineseRDClusterView -.Cross-language mode.-> baiduAPI
    englishRDClusterView -.Cross-language mode.-> baiduAPI
    
    chineseModel --> wordEmbeddings
    englishModel --> wordEmbeddings
    chineseModel --> modelFeatures
    englishModel --> modelFeatures
    
    results --> getChDefisView
    results --> getEnDefisView
    feedback --> feedbackView
    
    chineseRDView --> results
    englishRDView --> results
    chineseRDClusterView --> results
    englishRDClusterView --> results
    
    getChDefisView --> definitions
    getEnDefisView --> definitions
```

Sources: [website_RD/views.py:148-601](), [website_RD/urls.py:16-39]()

## Web Application Components

### Django Framework and URL Routing

The web application is built using the Django web framework, which handles HTTP requests, processes user input, and returns results. The URL routing system maps URLs to specific view functions:

| URL Path | View Function | Purpose |
|----------|--------------|---------|
| `/`, `/home/` | `home()` | Renders the home page |
| `/ChineseRD/` | `ChineseRD()` | Processes Chinese reverse dictionary queries |
| `/EnglishRD/` | `EnglishRD()` | Processes English reverse dictionary queries |
| `/ChineseRDCluster/` | `ChineseRDCluster()` | Processes Chinese queries with clustering |
| `/EnglishRDCluster/` | `EnglishRDCluster()` | Processes English queries with clustering |
| `/GetChDefis/` | `GetChDefis()` | Returns Chinese word definitions |
| `/GetEnDefis/` | `GetEnDefis()` | Returns English word definitions |
| `/feedback/` | `feedback()` | Handles user feedback |
| `/about/`, `/about_en/` | `about()`, `about_en()` | Information pages |
| `/papers/` | `papers()` | Research papers information |
| `/help/` | `help()` | Help documentation |

Sources: [website_RD/urls.py:16-39](), [website_RD/views.py:148-184]()

### Request Processing Workflow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Django
    participant BaiduAPI as "Baidu Translation API"
    participant RDModel as "Reverse Dictionary Model"
    participant Database

    User->>Frontend: Enter description + Select language mode
    Frontend->>Django: GET request to ChineseRD/EnglishRD
    
    alt Cross-language mode (CE/EC)
        Django->>BaiduAPI: Translate description
        BaiduAPI-->>Django: Translated description
    end
    
    Django->>Django: Process description (tokenize, encode)
    Django->>RDModel: Find semantically matching words
    RDModel->>Database: Retrieve word embeddings/features
    Database-->>RDModel: Return data
    RDModel-->>Django: Return scored words
    
    alt Clustering enabled
        Django->>Django: Apply K-means clustering
    end
    
    Django-->>Frontend: Return JSON with ranked words
    Frontend-->>User: Display results
    
    opt User requests definitions
        User->>Frontend: Click word
        Frontend->>Django: GET request to GetChDefis/GetEnDefis
        Django->>Database: Retrieve definitions
        Database-->>Django: Return definitions
        Django-->>Frontend: Return JSON with definitions
        Frontend-->>User: Display definitions
    end
    
    opt User provides feedback
        User->>Frontend: Submit feedback
        Frontend->>Django: GET request to feedback
        Django->>Database: Log feedback
    end
```

Sources: [website_RD/views.py:197-600]()

## Core Functionality

### Reverse Dictionary Processing

The core functionality is implemented in four main view functions: `ChineseRD()`, `EnglishRD()`, `ChineseRDCluster()`, and `EnglishRDCluster()`. These functions handle:

1. **Description Processing**: The user's input description is processed differently depending on language:
   - For Chinese: Uses THULAC for word segmentation
   - For English: Uses simple string operations and tokenization

2. **Cross-language Translation**: For CE/EC modes, the application uses the Baidu Translation API to translate descriptions.

3. **Model Inference**: Descriptions are encoded and passed to the appropriate reverse dictionary model.

4. **Result Ranking**: Words are ranked by semantic similarity to the description.

5. **Optional Clustering**: In the clustered versions, K-means clustering is applied to organize similar words.

Sources: [website_RD/views.py:197-384](), [website_RD/views.py:387-481](), [website_RD/views.py:484-567]()

### Technical Implementation Details

```mermaid
flowchart LR
    subgraph "Input Processing"
        description["User Description"]
        
        subgraph "Chinese Processing"
            thulac["THULAC Lexical Analyzer"]
            chSegmentation["Word Segmentation"]
        end
        
        subgraph "English Processing"
            punctuationRemoval["Punctuation Removal"]
            lowercase["Lowercase Conversion"]
            tokenization["Word Tokenization"]
        end
        
        translation["Baidu Translation API"]
    end
    
    subgraph "Model Processing"
        bertTokenizer["BERT Tokenizers"]
        modelEncoding["Model Encoding"]
        similarityComputation["Similarity Computation"]
        wordRanking["Word Ranking"]
        kmeansClustering["K-means Clustering"]
    end
    
    subgraph "Response Formatting"
        jsonResponse["JSON Response Generation"]
        colorCoding["Score to Hex Conversion"]
        definitionRetrieval["Definition Retrieval"]
    end
    
    description --> thulac
    description --> punctuationRemoval
    description --> translation
    
    thulac --> chSegmentation
    punctuationRemoval --> lowercase
    lowercase --> tokenization
    
    chSegmentation --> bertTokenizer
    tokenization --> bertTokenizer
    translation -.Cross-language mode.-> chSegmentation
    translation -.Cross-language mode.-> tokenization
    
    bertTokenizer --> modelEncoding
    modelEncoding --> similarityComputation
    similarityComputation --> wordRanking
    wordRanking --> kmeansClustering
    
    wordRanking --> colorCoding
    kmeansClustering --> jsonResponse
    colorCoding --> jsonResponse
    definitionRetrieval --> jsonResponse
```

Sources: [website_RD/views.py:197-384](), [website_RD/views.py:387-481](), [website_RD/views.py:484-567]()

### Data Loading and Preprocessing

The application loads several data resources during initialization:

1. **Word Embeddings**: Pre-trained word embeddings for similarity computation
2. **Semantic Features**: Sememes, lexical names, and root/affix information
3. **Word Definitions**: Definitions for display in the UI
4. **Synsets**: Synonym sets for recommendation enhancement

This data is loaded into memory when the application starts and used for all subsequent requests.

Sources: [website_RD/views.py:34-146]()

## API Endpoints

The web application exposes several API endpoints that can be accessed via HTTP requests:

### Reverse Dictionary Endpoints

1. **ChineseRD**
   - URL: `/ChineseRD/`
   - Method: GET
   - Parameters:
     - `description`: The input description (text)
     - `mode`: Language mode ('CC' or 'EC')
   - Response: JSON array of word objects with scores

2. **EnglishRD**
   - URL: `/EnglishRD/`
   - Method: GET
   - Parameters:
     - `description`: The input description (text)
     - `mode`: Language mode ('EE' or 'CE')
   - Response: JSON array of word objects with scores

3. **ChineseRDCluster**
   - URL: `/ChineseRDCluster/`
   - Method: GET
   - Parameters: Same as ChineseRD
   - Response: JSON array of word objects with scores and cluster assignments

4. **EnglishRDCluster**
   - URL: `/EnglishRDCluster/`
   - Method: GET
   - Parameters: Same as EnglishRD
   - Response: JSON array of word objects with scores and cluster assignments

### Definition Retrieval Endpoints

1. **GetChDefis**
   - URL: `/GetChDefis/`
   - Method: GET/POST
   - Parameters:
     - `w`: Space-separated list of words
   - Response: JSON array of definitions

2. **GetEnDefis**
   - URL: `/GetEnDefis/`
   - Method: GET/POST
   - Parameters:
     - `w`: Space-separated list of words
   - Response: JSON array of definitions

### Feedback Endpoint

1. **feedback**
   - URL: `/feedback/`
   - Method: GET
   - Parameters:
     - `content`: Feedback content
     - `mode`: Feedback mode ('FBS' for suggestions, 'FBW' for word descriptions)
   - Response: Empty response

Sources: [website_RD/views.py:197-600](), [website_RD/urls.py:16-39]()

## Response Format

The reverse dictionary endpoints return JSON responses with the following structure:

For non-clustered results:
```json
[
  {
    "w": "word",           // The actual word
    "P": ["pos"],          // Part of speech
    "c": "colorcode",      // Score as hex color code
    ... additional properties depending on language ...
  },
  ...
]
```

For clustered results:
```json
[
  {
    "w": "word",           // The actual word
    "P": ["pos"],          // Part of speech
    "c": "colorcode",      // Score as hex color code
    "C": 0-5,              // Cluster assignment (0-5)
    "d": "definition",     // Word definition
    ... additional properties depending on language ...
  },
  ...
]
```

Additional properties in Chinese results include pinyin, stroke count, and other language-specific information.

Sources: [website_RD/views.py:267-277](), [website_RD/views.py:359-384](), [website_RD/views.py:454-480](), [website_RD/views.py:546-566]()

## Configuration and Deployment

The web application is configured in `settings.py` with the following key settings:

- Debug mode is set to False (production mode)
- Allowed hosts set to '*' (accepts connections from any host)
- Uses Django's template system with templates stored in the `/templates` directory
- Static files are served from the `/static` directory
- Uses SQLite as the database backend

Sources: [website_RD/settings.py:1-129]()

## Conclusion

The WantWords web application provides a user-friendly interface to access powerful reverse dictionary functionality across multiple languages. It integrates Django's web framework with advanced natural language processing models to help users find words based on descriptions. The application's modular design allows for multiple language modes and additional features like word clustering and definition retrieval.

---

