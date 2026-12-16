<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/WantWords · page 2 System Architecture · fetched 2026-11-19 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [resources/MRD_model.png](resources/MRD_model.png)
- [resources/workflow.png](resources/workflow.png)

</details>



This document provides a comprehensive overview of the WantWords reverse dictionary system architecture. It explains the main components, their relationships, and how data flows through the system to provide word suggestions based on user descriptions. For details about the core multi-channel model, see [Multi-channel Reverse Dictionary Model](#2.1). For workflow specifics, see [System Workflow](#2.2).

## System Architecture Overview

WantWords is structured as a web-based application with both monolingual and cross-lingual reverse dictionary capabilities. The system takes natural language descriptions as input and returns semantically relevant words as output.

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "User Interfaces"
        WebApp["WebApp Interface"]
        MiniProgram["Mini Program Interface"]
    end
    
    subgraph "Django Framework"
        URLRouter["Django URL Router"]
        Views["Django Views"]
    end
    
    subgraph "Core Engine"
        ChRD["ChineseRD"]
        EnRD["EnglishRD"]
        ChRDCluster["ChineseRDCluster"]
        EnRDCluster["EnglishRDCluster"]
        Translation["Translation Service"]
    end
    
    subgraph "Models and Data"
        MRD["MultiChannelRDModel"]
        WordEmb["Word Embeddings"]
        Definitions["Word Definitions"]
        Sememes["Semantic Features"]
    end
    
    WebApp -->|HTTP Request| URLRouter
    MiniProgram -->|HTTP Request| URLRouter
    URLRouter -->|Route to view| Views
    
    Views -->|Chinese query| ChRD
    Views -->|English query| EnRD
    Views -->|Chinese query with clustering| ChRDCluster
    Views -->|English query with clustering| EnRDCluster
    
    ChRD & ChRDCluster & EnRD & EnRDCluster --> MRD
    ChRD & ChRDCluster & EnRD & EnRDCluster -->|Cross-lingual mode| Translation
    
    MRD --> WordEmb
    MRD --> Definitions
    MRD --> Sememes
```

Sources: [README.md:30-43]()

## Key Components

### 1. User Interfaces

WantWords provides multiple interfaces through which users can interact with the reverse dictionary system:

- **Web Application**: A browser-based interface available at wantwords.net
- **Mini Program**: A mobile application accessible through QR code scanning

Both interfaces allow users to input descriptions, select language modes, and view word suggestions.

Sources: [README.md:11-14]()

### 2. Django Web Framework

The system is built on the Django web framework, which handles HTTP requests, routes them to appropriate views, and returns responses to users.

```mermaid
classDiagram
    class URLRouter {
        +route_to_view(request)
    }
    
    class Views {
        +ChineseRD(request)
        +EnglishRD(request)
        +ChineseRDCluster(request)
        +EnglishRDCluster(request)
        +GetChDefis(request)
        +GetEnDefis(request)
        +feedback(request)
    }
    
    URLRouter --> Views : routes to
```

The Django framework provides:
- URL routing
- View handling
- Cross-origin request support (django-cors-headers)
- Response formatting
- Web server integration (uWSGI)

Sources: [README.md:50-63]()

### 3. Core Reverse Dictionary Engine

The core engine consists of several key components that work together to process user descriptions and return relevant words:

#### 3.1 Language-Specific Reverse Dictionary Handlers

These components handle the language-specific processing of user descriptions:

- `ChineseRD`: Processes Chinese descriptions and returns Chinese words
- `EnglishRD`: Processes English descriptions and returns English words
- `ChineseRDCluster`: Similar to ChineseRD but with word clustering
- `EnglishRDCluster`: Similar to EnglishRD but with word clustering

#### 3.2 Cross-lingual Support

For cross-language modes (Chinese-to-English and English-to-Chinese), the system incorporates translation services:

```mermaid
flowchart LR
    UserQuery["User Query"] --> LanguageDetection["Language Detection"]
    
    LanguageDetection -->|Same language| DirectProcessing["Direct Processing"]
    LanguageDetection -->|Different language| Translation["Translation Service"]
    
    Translation --> ProcessingInTargetLanguage["Processing in Target Language"]
    
    DirectProcessing & ProcessingInTargetLanguage --> MRDModel["Multi-channel RD Model"]
    
    MRDModel --> WordRanking["Word Ranking"]
    WordRanking --> Results["Results"]
```

Sources: [README.md:31-35]()

#### 3.3 Word Definition Services

Complementary services that provide definitions for retrieved words:
- `GetChDefis`: Retrieves definitions for Chinese words
- `GetEnDefis`: Retrieves definitions for English words

### 4. Multi-channel Reverse Dictionary Model

The core model that powers the reverse dictionary functionality is the Multi-channel Reverse Dictionary Model (MRD). This model processes input descriptions through multiple channels to capture different aspects of semantics.

```mermaid
flowchart TB
    Input["Input Description"] --> Preprocessing["Text Preprocessing"]
    
    subgraph "Multi-channel RD Model"
        Preprocessing --> WEChannel["Word Embedding Channel"]
        Preprocessing --> SFChannel["Semantic Feature Channel"]
        Preprocessing --> SynChannel["Syntactic Channel"]
        Preprocessing --> CharChannel["Character Channel"]
        
        WEChannel & SFChannel & SynChannel & CharChannel --> Integration["Feature Integration"]
    end
    
    Integration --> WordRanking["Word Ranking"]
    WordRanking --> Output["Candidate Words"]
    
    subgraph "Optional Processing"
        Output --> Clustering["K-means Clustering"]
        Clustering --> ClusteredOutput["Clustered Results"]
    end
```

Sources: [README.md:38-43]()

### 5. Data Layer

The system relies on several pre-trained models and data resources:

| Component | Description | Purpose |
|-----------|-------------|---------|
| Word Embeddings | Vector representations of words | Used to calculate semantic similarity |
| Semantic Features | Sememes and other semantic information | Enhances semantic understanding |
| Word Definitions | Dictionary definitions of words | Provided as additional information to users |
| THULAC Lexical Analyzer | Chinese word segmentation tool | Processes Chinese input descriptions |
| BERT/Transformer Models | Contextual language models | Used for encoding descriptions |

Sources: [README.md:46-48]()

## Data Flow

The following diagram illustrates how data flows through the system from user input to word suggestions:

```mermaid
sequenceDiagram
    actor User
    participant UI as Web Interface
    participant Django as Django Backend
    participant RD as RD Handler
    participant Trans as Translation Service
    participant MRD as Multi-channel RD Model
    participant DB as Word Database
    
    User->>UI: Enter description
    UI->>Django: Send query with language mode
    Django->>RD: Route to appropriate RD handler
    
    alt Cross-language mode
        RD->>Trans: Translate description
        Trans-->>RD: Return translated description
    end
    
    RD->>MRD: Process description
    MRD->>DB: Retrieve word embeddings/features
    DB-->>MRD: Return data
    MRD-->>RD: Return ranked word candidates
    
    alt Clustering enabled
        RD->>RD: Apply K-means clustering
    end
    
    RD-->>Django: Return processed results
    Django-->>UI: Return JSON response
    UI-->>User: Display results to user
```

Sources: [README.md:31-35]()

## Technical Dependencies

The system relies on several key libraries and frameworks:

- **Web Framework**: Django 2.2.5
- **Machine Learning**: PyTorch, scikit-learn
- **NLP Processing**: pytorch-transformers, thulac
- **Web Server**: uWSGI
- **Data Processing**: NumPy, SciPy

A comprehensive list of dependencies includes:

| Dependency | Version | Purpose |
|------------|---------|---------|
| Django | 2.2.5 | Web framework |
| django-cors-headers | 3.5.0 | Cross-origin request handling |
| numpy | 1.17.2 | Numerical computing |
| pytorch-transformers | 1.2.0 | Transformer models |
| requests | 2.22.0 | HTTP requests |
| scikit-learn | 0.22.1 | Machine learning algorithms (K-means) |
| scipy | 1.4.1 | Scientific computing |
| thulac | 0.2.0 | Chinese word segmentation |
| torch | 1.2.0 | Deep learning framework |
| uWSGI | 2.0.18 | Web server gateway interface |

Sources: [README.md:50-63]()

## System Implementation

This section maps architecture components to specific code entities in the WantWords codebase.

```mermaid
classDiagram
    class DjangoViews {
        +ChineseRD
        +EnglishRD
        +ChineseRDCluster
        +EnglishRDCluster
        +GetChDefis
        +GetEnDefis
        +feedback
    }
    
    class MultiChannelModel {
        +WordEmbeddingChannel
        +SemanticFeatureChannel
        +SyntacticChannel
        +CharacterChannel
        +featureIntegration()
        +rankWords()
    }
    
    class ClusteringModule {
        +KMeans
        +clusterWords()
    }
    
    class TranslationService {
        +translateChinese2English()
        +translateEnglish2Chinese()
    }
    
    DjangoViews --> MultiChannelModel : uses
    DjangoViews --> ClusteringModule : uses for clustering
    DjangoViews --> TranslationService : uses for cross-lingual modes
```

The high-level implementation includes:

1. User queries the system through web interfaces
2. Django routes the request to appropriate view handler
3. The handler processes the request using the Multi-channel RD Model
4. Optional clustering organizes results for better presentation
5. Results are returned to the user interface

Sources: [README.md:30-43]()

## Deployment Architecture

The WantWords system is deployed as a web service accessible at wantwords.net and as a Mini Program for mobile users.

```mermaid
flowchart TD
    subgraph "Client Side"
        WebBrowser["Web Browser"]
        MobileApp["Mini Program App"]
    end
    
    subgraph "Server Side"
        WebServer["Web Server (uWSGI)"]
        Django["Django Application"]
        StaticFiles["Static Files"]
        Models["Pre-trained Models"]
    end
    
    WebBrowser -->|HTTP Request| WebServer
    MobileApp -->|HTTP Request| WebServer
    
    WebServer --> Django
    Django --> Models
    Django --> StaticFiles
    
    subgraph "Data Resources"
        WordEmbeddings["Word Embeddings"]
        Definitions["Word Definitions"]
        SememeKB["Sememe Knowledge Base"]
    end
    
    Models --> WordEmbeddings
    Models --> Definitions
    Models --> SememeKB
```

Sources: [README.md:3-7](), [README.md:11-14]()

## Summary

The WantWords system architecture integrates multiple components to provide reverse dictionary functionality in four language modes. The Django web framework serves as the backbone, while the Multi-channel Reverse Dictionary Model forms the core engine for semantic matching. Additional components like translation services and word clustering enhance the functionality and user experience. The system is accessible through both web and mobile interfaces, serving a diverse range of users.

Sources: [README.md:1-85]()

---

