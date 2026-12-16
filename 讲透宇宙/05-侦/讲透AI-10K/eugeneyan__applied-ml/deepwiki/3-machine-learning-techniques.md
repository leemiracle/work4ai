<!-- source: DeepWiki mcp.deepwiki.com · repo eugeneyan/applied-ml · page 3 Machine Learning Techniques · fetched 2026-11-19 -->

# Machine Learning Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides an overview of core machine learning techniques used in production systems. It serves as a guide to the fundamental algorithms and approaches that form the backbone of applied machine learning across various domains.

For specific applications of these techniques in domains like NLP, computer vision, etc., see [ML Applications](#4). For details on the infrastructure required to support these techniques, see [Data Infrastructure](#2).

## Overview of ML Techniques

Machine learning techniques can be broadly categorized based on their learning paradigm, problem type, and application area. The applied-ml repository organizes these techniques based on their function and use cases in production systems.

### Taxonomy of ML Techniques

```mermaid
flowchart TD
    A["ML Techniques"] --> B["Supervised Learning"]
    A --> C["Unsupervised Learning"]
    A --> D["Reinforcement Learning"]
    
    B --> E["Classification"]
    B --> F["Regression"]
    B --> G["Forecasting"]
    
    C --> H["Embeddings"]
    C --> I["Clustering"]
    
    A --> J["Information Retrieval"]
    J --> K["Search & Ranking"]
    J --> L["Recommendation"]
    
    A --> M["Sequence Modeling"]
    M --> N["Time Series Analysis"]
    M --> O["Sequential Pattern Mining"]
    
    classDef default font-size:12px;
```

Sources: [README.md:17-49]()

### Common Production ML Techniques

The following table outlines the most frequently used ML techniques in production systems based on the applied-ml repository:

| Technique | Primary Use Case | Common Algorithms | Example Applications |
|-----------|------------------|-------------------|----------------------|
| Classification | Categorizing items into predefined classes | Decision Trees, Random Forests, Neural Networks | Product categorization, content moderation, fraud detection |
| Regression | Predicting continuous values | Linear/Logistic Regression, Gradient Boosting | Price prediction, demand forecasting, risk assessment |
| Forecasting | Predicting future values based on time series | ARIMA, Prophet, RNNs | Financial forecasting, demand prediction, event prediction |
| Recommendation | Suggesting relevant items to users | Collaborative Filtering, Matrix Factorization, Deep Learning | Product recommendations, content suggestions, personalization |
| Search & Ranking | Retrieving and ordering relevant items | Learning to Rank, BERT, Vector Search | Search engines, feed ranking, information retrieval |
| Embeddings | Creating dense vector representations | Word2Vec, BERT, Autoencoders | Semantic search, recommendation, feature representation |
| Sequence Modeling | Analyzing sequential data | RNNs, LSTMs, Transformers | User behavior analysis, text generation, time series |

Sources: [README.md:123-383]()

## Supervised Learning Techniques

Supervised learning techniques form the foundation of many production ML systems, where models learn from labeled examples to make predictions on new data.

### Classification and Regression

Classification and regression are the two primary supervised learning techniques:

```mermaid
graph TD
    A["Supervised Learning"] --> B["Classification"]
    A --> C["Regression"]
    
    B --> D["Binary Classification"]
    B --> E["Multi-class Classification"]
    B --> F["Multi-label Classification"]
    
    C --> G["Linear Regression"]
    C --> H["Non-linear Regression"]
    
    D --> I["Fraud Detection<br>Spam Filtering"]
    E --> J["Product Categorization<br>Document Classification"]
    F --> K["Image Tagging<br>Topic Assignment"]
    
    G --> L["Price Prediction<br>Value Estimation"]
    H --> M["Demand Forecasting<br>Risk Assessment"]
    
    classDef default font-size:12px;
```

Sources: [README.md:123-148]()

#### Classification Applications

Classification is widely used in production systems for categorizing data:

- **E-commerce Product Categorization**: Classifying products into hierarchical category structures
- **Content Moderation**: Identifying abusive or inappropriate content
- **Customer Segmentation**: Grouping customers based on behavior and attributes
- **Bug Triage**: Automatically routing software issues to appropriate teams

Notable classification implementations in the repository include:

- Walmart's product categorization using deep learning
- LinkedIn's high-precision phrase-based document classification
- Airbnb's message intent classification
- Mozilla's bug triage system

Sources: [README.md:123-141]()

#### Regression Applications

Regression techniques predict continuous values and are used in:

- **Price Prediction**: Estimating property values (Airbnb), ad request values (Twitter)
- **Risk Quantification**: Quantifying financial and operational risks (Netflix's RiskQuant)
- **Unobserved Data Modeling**: Handling missing data in regression models (DoorDash)

Sources: [README.md:144-148]()

## Time Series Techniques

### Forecasting

Forecasting techniques extend regression to predict future values based on time-dependent patterns:

```mermaid
graph LR
    A["Forecasting Techniques"] --> B["Statistical Methods"]
    A --> C["Machine Learning Methods"]
    A --> D["Deep Learning Methods"]
    
    B --> E["ARIMA/SARIMA"]
    B --> F["Exponential Smoothing"]
    
    C --> G["Prophet"]
    C --> H["Gradient Boosting"]
    
    D --> I["RNN/LSTM"]
    D --> J["Transformer-based"]
    
    E --> K["Seasonal Analysis"]
    F --> L["Short-term Forecasting"]
    G --> M["Business Metrics"]
    H --> N["Multi-variable Forecasting"]
    I --> O["Sequential Patterns"]
    J --> P["Long-range Dependencies"]
    
    classDef default font-size:12px;
```

Sources: [README.md:150-164]()

Key forecasting applications include:

- **Demand Forecasting**: Predicting order volume (Grubhub), supply needs (DoorDash)
- **Financial Forecasting**: Budget and revenue projection (Uber) 
- **ETA Prediction**: Travel time estimation (Uber's DeepETA)
- **Event Prediction**: Forecasting extreme events (Uber)

Notable frameworks and approaches include:

- Orbit: Uber's open-source time series inference and forecasting package
- Prophet: Facebook's forecasting tool used by companies like Atlassian
- Greykite: LinkedIn's flexible forecasting library
- Causal Forecasting: Lyft's approach to incorporate causal factors

Sources: [README.md:150-164]()

### Sequence Modeling

Sequence modeling focuses on understanding patterns in sequential data:

- **Health Outcome Prediction**: Doctor AI and heart failure prediction (Sutter Health)
- **Consumer Behavior Analysis**: Understanding user histories (Zalando)
- **Notification Engagement**: Predicting user interactions with notifications (Telefonica)
- **Abuse Detection**: Identifying sequences of abusive user activity (LinkedIn)

Notable implementations include:

- Electronic Health Records analysis using deep learning (Google)
- Sequential user interest modeling for CTR prediction (Alibaba)
- Social interaction modeling for integrity enforcement (Facebook)

Sources: [README.md:373-383]()

## Information Retrieval and Recommendation

### Recommendation Systems

Recommendation systems suggest relevant items to users based on various signals:

```mermaid
graph TD
    A["Recommendation Systems"] --> B["Content-based Filtering"]
    A --> C["Collaborative Filtering"]
    A --> D["Hybrid Approaches"]
    A --> E["Deep Learning Methods"]
    
    C --> F["User-based"]
    C --> G["Item-based"]
    
    E --> H["Neural Collaborative Filtering"]
    E --> I["Sequential Models"]
    E --> J["Multi-task Learning"]
    
    B --> K["Item Features"]
    F --> L["User Similarity"]
    G --> M["Item Similarity"]
    H --> N["Representation Learning"]
    I --> O["Session-based Recommendation"]
    J --> P["Multi-objective Optimization"]
    
    classDef default font-size:12px;
```

Sources: [README.md:166-253]()

Key recommendation applications include:

- **E-commerce Product Recommendations**: Amazon's item-to-item collaborative filtering
- **Content Recommendations**: Netflix's personalization system, Spotify's music recommendations
- **Search Results Personalization**: LinkedIn's personalized job search
- **Feed Personalization**: Pinterest, Instagram, TikTok's algorithmic feeds

Notable approaches include:

- Deep learning for YouTube recommendations
- Two-tower neural networks (Google)
- Embedding-based retrieval (Pinterest's Pixie, Facebook)
- Session-based recommendations (Telefonica)
- Multi-interest network with dynamic routing (Alibaba)

Sources: [README.md:166-253]()

### Search and Ranking

Search and ranking techniques retrieve and order items based on relevance to queries:

- **Product Search**: Amazon, Airbnb, Etsy's search ranking systems
- **Job Search**: LinkedIn's talent search and recommendation
- **Food Search**: Uber Eats, DoorDash's query understanding engines
- **Content Discovery**: Pinterest's Shop The Look, Google Search

Key techniques include:

- Learning to Rank: Yahoo, LinkedIn, DoorDash
- Vector-based semantic search: Amazon, Tokopedia
- BERT-based retrieval: Google, Seznam
- Query understanding: Traveloka, Spotify, Netflix
- Embedding-based retrieval: Facebook, JD

Sources: [README.md:256-321]()

## Representation Learning

### Embeddings

Embeddings convert high-dimensional, sparse features into dense, low-dimensional vectors that capture semantic relationships:

```mermaid
graph TD
    A["Embeddings Applications"] --> B["Item Representation"]
    A --> C["User Representation"]
    A --> D["Query Representation"]
    A --> E["Context Representation"]
    
    B --> F["Product Embeddings"]
    B --> G["Document Embeddings"]
    
    C --> H["User Behavior Embeddings"]
    C --> I["Preference Embeddings"]
    
    D --> J["Search Query Embeddings"]
    
    E --> K["Contextual Embeddings"]
    
    F --> L["Similar Item Recommendations"]
    G --> M["Document Clustering/Retrieval"]
    H --> N["User Targeting"]
    I --> O["Personalization"]
    J --> P["Query Understanding"]
    K --> Q["Contextual Recommendations"]
    
    classDef default font-size:12px;
```

Sources: [README.md:322-337]()

Key embedding applications include:

- **E-commerce**: Billion-scale commodity embeddings (Alibaba)
- **Search**: Listing embeddings for recommendations (Airbnb)
- **Recommendations**: Vector representation of items and customers (Sears)
- **Social Media**: User and tweet embeddings (Twitter)
- **Developer Tools**: Code embeddings for better developer experience (Netflix)

Notable techniques include:

- ScaNN: Google's efficient vector similarity search
- Embeddings with content-based inference for cold-start problems (Coveo)
- BERT-based product representations (Coveo)
- Multi-objective hyper-parameter optimization for song embeddings (Apple)

Sources: [README.md:322-337]()

## ML Pipeline Patterns

Most production ML systems follow similar patterns for training and inference:

```mermaid
graph TD
    A["Data Sources"] --> B["Feature Engineering"]
    B --> C["Model Training"]
    C --> D["Model Evaluation"]
    D --> E["Model Deployment"]
    E --> F["Inference"]
    F --> G["Monitoring"]
    G --> |"Feedback Loop"| A
    
    A --> A1["Raw Data Collection"]
    A --> A2["Data Cleaning"]
    
    B --> B1["Feature Selection"]
    B --> B2["Feature Transformation"]
    B --> B3["Feature Storage"]
    
    C --> C1["Algorithm Selection"]
    C --> C2["Hyperparameter Tuning"]
    C --> C3["Training Infrastructure"]
    
    D --> D1["Offline Evaluation"]
    D --> D2["A/B Testing"]
    
    E --> E1["Model Serving"]
    E --> E2["Versioning"]
    
    F --> F1["Real-time Inference"]
    F --> F2["Batch Inference"]
    
    G --> G1["Performance Monitoring"]
    G --> G2["Drift Detection"]
    
    classDef default font-size:12px;
```

Sources: [README.md:123-383]()

### Common ML Implementation Patterns

Most production ML techniques share similar implementation patterns:

1. **Data Collection and Preparation**
   - Feature extraction from raw data
   - Feature normalization and transformation
   - Handling missing values and outliers

2. **Model Training**
   - Hyperparameter optimization
   - Cross-validation
   - Ensemble methods

3. **Evaluation and Validation**
   - Offline evaluation metrics
   - A/B testing in production
   - Monitoring model drift

4. **Production Deployment**
   - Model serving architectures
   - Feature stores for online/offline consistency
   - Performance optimization

Sources: [README.md:123-383]()

## Related Sections

For more detailed information on specific ML techniques, refer to:

- [Classification & Regression](#3.1) - Detailed resources on these fundamental supervised learning techniques
- [Forecasting](#3.2) - In-depth coverage of time series forecasting approaches
- [Recommendation Systems](#3.3) - Detailed resources on recommendation algorithms
- [Search & Ranking](#3.4) - Resources on search algorithms and ranking techniques
- [Embeddings](#3.5) - Resources on representation learning and embeddings

For information on how these techniques are applied to specific domains:
- [ML Applications](#4) - Applications of ML techniques in NLP, computer vision, etc.

For operational aspects:
- [MLOps & Infrastructure](#5) - How to deploy and manage ML systems in production

Sources: [README.md:17-50]()

---

