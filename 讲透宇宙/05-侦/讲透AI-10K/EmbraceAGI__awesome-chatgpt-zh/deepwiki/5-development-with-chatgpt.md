<!-- source: DeepWiki mcp.deepwiki.com · repo EmbraceAGI/awesome-chatgpt-zh · page 5 Development with ChatGPT · fetched 2026-11-19 -->

# Development with ChatGPT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ChatGPT_dev.md](docs/ChatGPT_dev.md)
- [imgs/vectordb_chroma.jpg](imgs/vectordb_chroma.jpg)

</details>



This document provides comprehensive resources and guidance for developers building applications with ChatGPT and related large language models. It covers official development tools, frameworks, vector databases, API options, deployment strategies, and other essential components for creating AI-powered applications.

For information about implementing Retrieval-Augmented Generation specifically, see [RAG Implementation Guide](#5.1).

## Development Ecosystem Overview

ChatGPT development encompasses multiple components that work together to create functional AI applications. The ecosystem includes APIs for model access, development frameworks for building applications, vector databases for knowledge storage, and various deployment options.

```mermaid
graph TD
    Dev["Development with ChatGPT"] --> API["OpenAI API"]
    Dev --> Frameworks["Development Frameworks"]
    Dev --> Storage["Vector Databases"]
    Dev --> Resources["Learning Resources"]
    Dev --> Deployment["Deployment Options"]
    
    API --> SDK["OpenAI SDK"]
    API --> Cookbook["OpenAI Cookbook"]
    API --> Alternatives["API Alternatives"]
    
    Frameworks --> LangChain["LangChain"]
    Frameworks --> LlamaIndex["LlamaIndex"]
    Frameworks --> RAG["RAG Systems"]
    Frameworks --> StructuredOutput["Structured Output"]
    
    Storage --> Pinecone["Pinecone"]
    Storage --> Chroma["Chroma"]
    Storage --> Milvus["Milvus"]
    Storage --> Qdrant["Qdrant"]
    
    RAG --> DataExtraction["Data Extraction"]
    RAG --> Embedding["Embedding Models"]
    RAG --> Retrieval["Retrieval Systems"]
    RAG --> Integration["LLM Integration"]
    
    Deployment --> Vercel["Vercel"]
    Deployment --> CloudOptions["Cloud Options"]
    Deployment --> SelfHosted["Self-hosted Solutions"]
```

Sources: [docs/ChatGPT_dev.md:14-24](). [docs/ChatGPT_dev.md:35-46](). [docs/ChatGPT_dev.md:48-60]().

## OpenAI Official Development Resources

OpenAI provides several official resources to help developers work effectively with the API:

| Resource | Description | GitHub Stars |
|----------|-------------|-------------|
| [openai-cookbook](https://github.com/openai/openai-cookbook) | Examples and guides for using the OpenAI API | ![GitHub Repo stars](https://badgen.net/github/stars/openai/openai-cookbook) |
| [openai-python](https://github.com/openai/openai-python) | The OpenAI Python library for accessing the API | ![GitHub Repo stars](https://badgen.net/github/stars/openai/openai-python) |
| [OpenAI Plugins Quick Start](https://github.com/openai/plugins-quickstart) | Get a ChatGPT plugin up and running in under 5 minutes | ![GitHub Repo stars](https://badgen.net/github/stars/openai/plugins-quickstart) |
| [Azure OpenAI Samples](https://github.com/Azure-Samples/openai) | Repository for Azure OpenAI Samples | ![GitHub Repo stars](https://badgen.net/github/stars/Azure-Samples/openai) |
| [Prompt Engineering Best Practices](https://help.openai.com/en/articles/6654000-best-practices-for-prompt-engineering-with-openai-api) | Official guidance on prompt engineering | - |
| [GPT Best Practices](https://platform.openai.com/docs/guides/gpt-best-practices) | Best practices for using GPT models | - |

Sources: [docs/ChatGPT_dev.md:14-24]().

## Prompt Engineering for Developers

Prompt engineering is a crucial skill for developers working with language models like ChatGPT. These resources help developers craft effective prompts:

```mermaid
graph TD
    Prompt["Prompt Engineering"] --> Structure["Structured Prompting"]
    Prompt --> Techniques["Prompting Techniques"]
    Prompt --> Tools["Prompting Tools"]
    Prompt --> Courses["Learning Resources"]
    
    Structure --> LangGPT["LangGPT"]
    Structure --> SystemMessages["System Messages"]
    
    Techniques --> FewShot["Few-Shot Learning"]
    Techniques --> ChainOfThought["Chain-of-Thought"]
    Techniques --> ReAct["ReAct Prompting"]
    
    Tools --> Guidance["Microsoft Guidance"]
    Tools --> Instructor["Instructor"]
    Tools --> Outlines["Outlines"]
    
    Courses --> DeepLearningAI["DeepLearning.AI Course"]
    Courses --> MicrosoftTutorial["Microsoft Tutorial"]
    Courses --> AIChatbotCourse["AI Chatbot Course"]
```

### Key Prompt Engineering Resources

| Resource | Description | GitHub Stars |
|----------|-------------|-------------|
| [Microsoft Guidance](https://github.com/microsoft/guidance) | A guidance language for controlling large language models | ![GitHub Repo stars](https://badgen.net/github/stars/microsoft/guidance) |
| [Mr. Ranedeer AI Tutor](https://github.com/JushBJJ/Mr.-Ranedeer-AI-Tutor) | High-quality tutor prompt template | ![GitHub Repo stars](https://badgen.net/github/stars/JushBJJ/Mr.-Ranedeer-AI-Tutor) |
| [LangGPT](https://github.com/yzfly/LangGPT) | Structured prompt engineering framework | ![GitHub Repo stars](https://badgen.net/github/stars/yzfly/LangGPT) |
| [ChatGPT Prompt Engineering for Developers](https://learn.deeplearning.ai/chatgpt-prompt-eng/lesson/1/introduction) | Course by Andrew Ng and OpenAI | - |
| [Microsoft Prompt Engineering Techniques](https://learn.microsoft.com/en-us/azure/cognitive-services/openai/concepts/advanced-prompt-engineering) | Advanced prompt engineering concepts | - |

Sources: [docs/ChatGPT_dev.md:26-33]().

## LangChain Development Framework

LangChain is a popular framework for building applications with language models, offering components for chaining LLM calls, document handling, and vector store integration.

```mermaid
graph TD
    LangChain["LangChain Framework"] --> Components["Core Components"]
    LangChain --> Integrations["Integrations"]
    LangChain --> Tools["Ecosystem Tools"]
    
    Components --> Chains["Chains"]
    Components --> Agents["Agents"]
    Components --> Memory["Memory"]
    Components --> PromptTemplates["Prompt Templates"]
    
    Integrations --> LLMApis["LLM APIs"]
    Integrations --> VectorStores["Vector Stores"]
    Integrations --> DocumentLoaders["Document Loaders"]
    
    Tools --> LangFlow["LangFlow UI"]
    Tools --> AIPlugin["LangChain AI Plugin"]
    Tools --> Tutorials["Tutorials/Examples"]
    
    LLMApis --> OpenAI["OpenAI"]
    LLMApis --> Anthropic["Anthropic"]
    LLMApis --> HuggingFace["HuggingFace"]
    
    VectorStores --> Pinecone["Pinecone"]
    VectorStores --> Chroma["Chroma"]
    VectorStores --> Milvus["Milvus"]
    VectorStores --> FAISS["FAISS"]
```

### LangChain Resources

| Resource | Description | GitHub Stars |
|----------|-------------|-------------|
| [langchain](https://github.com/hwchase17/langchain) | Main LangChain repository | ![GitHub Repo stars](https://badgen.net/github/stars/hwchase17/langchain) |
| [langchain-aiplugin](https://github.com/langchain-ai/langchain-aiplugin) | LangChain AI plugin | ![GitHub Repo stars](https://badgen.net/github/stars/langchain-ai/langchain-aiplugin) |
| [LangFlow](https://github.com/logspace-ai/langflow) | UI for LangChain using react-flow | ![GitHub Repo stars](https://badgen.net/github/stars/logspace-ai/langflow) |
| [langchain-tutorials](https://github.com/gkamradt/langchain-tutorials) | Tutorials and examples | ![GitHub Repo stars](https://badgen.net/github/stars/gkamradt/langchain-tutorials) |
| [LangChain Chinese Guide](https://github.com/liaokongVFX/LangChain-Chinese-Getting-Started-Guide) | Chinese getting started guide | ![GitHub Repo stars](https://badgen.net/github/stars/liaokongVFX/LangChain-Chinese-Getting-Started-Guide) |
| [langchain-ChatGLM](https://github.com/imClumsyPanda/langchain-ChatGLM) | Local knowledge-based ChatGLM with LangChain | ![GitHub Repo stars](https://badgen.net/github/stars/imClumsyPanda/langchain-ChatGLM) |
| [awesome-langchain](https://github.com/kyrolabs/awesome-langchain) | Curated list of LangChain tools and projects | ![GitHub Repo stars](https://badgen.net/github/stars/kyrolabs/awesome-langchain) |

Sources: [docs/ChatGPT_dev.md:35-46]().

## Vector Databases

Vector databases are essential for storing embeddings that enable semantic search capabilities in LLM applications, particularly for RAG (Retrieval-Augmented Generation) systems.

```mermaid
graph TD
    VectorDB["Vector Databases"] --> Storage["Embedding Storage"]
    VectorDB --> Search["Vector Search"]
    VectorDB --> Integration["LLM Integration"]
    
    Storage --> Embeddings["Text Embeddings"]
    Storage --> MultiModal["Multi-modal Vectors"]
    Storage --> Metadata["Metadata Storage"]
    
    Search --> SemanticSearch["Semantic Search"]
    Search --> Filtering["Metadata Filtering"]
    Search --> kNN["k-Nearest Neighbors"]
    
    Integration --> LangchainIntegration["LangChain Connectors"]
    Integration --> LlamaIndexIntegration["LlamaIndex Connectors"]
    Integration --> CustomCode["Custom API Integration"]
    
    subgraph "Popular Vector Databases"
        Pinecone["Pinecone"]
        Chroma["Chroma"]
        Qdrant["Qdrant"]
        Milvus["Milvus"]
        Weaviate["Weaviate"]
        txtai["txtai"]
    end
```

### Vector Database Comparison

| Database | Description | Type | Notable Features |
|----------|-------------|------|-----------------|
| [Pinecone](https://www.pinecone.io/) | Vector database solution for embeddings | Cloud | Production-ready, managed service |
| [Chroma](https://github.com/chroma-core/chroma) | Local vector database for Python/JS | Local/Self-hosted | In-memory fast access |
| [Qdrant](https://github.com/qdrant/qdrant) | Vector search engine for AI applications | Self-hosted/Cloud | 1GB free cloud tier |
| [Milvus](https://github.com/milvus-io/milvus) | Open-source vector database | Self-hosted/Cloud | Multiple deployment options |
| [Weaviate](https://github.com/weaviate/weaviate) | Vector database with GraphQL interface | Self-hosted/Cloud | Native GraphQL interface |
| [txtai](https://github.com/neuml/txtai) | All-in-one embeddings database | Self-hosted | Semantic search and LLM orchestration |

Sources: [docs/ChatGPT_dev.md:48-60](). [imgs/vectordb_chroma.jpg]().

## Chinese LLM Development Resources

For developers working with Chinese language applications, several Chinese LLMs and resources are available:

| Model | Description | GitHub Stars |
|-------|-------------|-------------|
| [ChatGLM-6B](https://github.com/THUDM/ChatGLM-6B) | Open bilingual dialogue model | ![GitHub Repo stars](https://badgen.net/github/stars/THUDM/ChatGLM-6B) |
| [baichuan-7B](https://github.com/baichuan-inc/baichuan-7B) | Large-scale model by Baichuan | ![GitHub Repo stars](https://badgen.net/github/stars/baichuan-inc/baichuan-7B) |
| [Huatuo-Llama-Med-Chinese](https://github.com/SCIR-HI/Huatuo-Llama-Med-Chinese) | Chinese medical knowledge tuned model | ![GitHub Repo stars](https://badgen.net/github/stars/SCIR-HI/Huatuo-Llama-Med-Chinese) |
| [ChatYuan](https://github.com/clue-ai/ChatYuan) | Lightweight dialogue model in Chinese and English | ![GitHub Repo stars](https://badgen.net/github/stars/clue-ai/ChatYuan) |
| [langchain-ChatGLM](https://github.com/imClumsyPanda/langchain-ChatGLM) | Local knowledge-based ChatGLM with LangChain | ![GitHub Repo stars](https://badgen.net/github/stars/imClumsyPanda/langchain-ChatGLM) |
| [wenda](https://github.com/wenda-LLM/wenda) | Platform supporting multiple LLMs | ![GitHub Repo stars](https://badgen.net/github/stars/wenda-LLM/wenda) |

Sources: [docs/ChatGPT_dev.md:61-71]().

## OpenAI API Alternatives

These services provide alternative APIs to OpenAI's offerings:

| Service | Description | Notes |
|---------|-------------|-------|
| [Claude API](https://docs.anthropic.com/claude/docs/introduction-to-prompt-design) | API from Anthropic, founded by former OpenAI members | Strong competitor to OpenAI |
| [Cohere](https://docs.cohere.com/docs) | Provides cutting-edge language processing APIs | - |
| [AI21](https://docs.ai21.com/) | Offers Jurassic-1 models with 175B parameters | Includes AI21 Studio platform |
| [智谱AI开放平台](https://open.bigmodel.cn/) | Chinese GLM-130B based API | Bilingual Chinese-English model |

Sources: [docs/ChatGPT_dev.md:72-79]().

## API Resources

Third-party and unofficial API resources for accessing various LLMs:

| Resource | Description | GitHub Stars |
|----------|-------------|-------------|
| [gpt4free](https://github.com/xtekky/gpt4free) | Free ChatGPT API alternatives | ![GitHub Repo stars](https://badgen.net/github/stars/xtekky/gpt4free) |
| [gpt4free-ts](https://github.com/xiangsx/gpt4free-ts) | TypeScript version of gpt4free | ![GitHub Repo stars](https://badgen.net/github/stars/xiangsx/gpt4free-ts) |
| [claude-to-chatgpt](https://github.com/jtsang4/claude-to-chatgpt) | Convert Claude API format to ChatGPT API format | ![GitHub Repo stars](https://badgen.net/github/stars/jtsang4/claude-to-chatgpt) |
| [Bard-API](https://github.com/dsdanielpark/Bard-API) | Unofficial Google Bard API wrapper | ![GitHub Repo stars](https://badgen.net/github/stars/dsdanielpark/Bard-API) |
| [claude-in-slack-api](https://github.com/yokonsan/claude-in-slack-api) | Use Claude via Slack API | ![GitHub Repo stars](https://badgen.net/github/stars/yokonsan/claude-in-slack-api) |
| [yiyan-api](https://github.com/zhuweiyou/yiyan-api) | Baidu Wenxin Yiyan web API | ![GitHub Repo stars](https://badgen.net/github/stars/zhuweiyou/yiyan-api) |

Sources: [docs/ChatGPT_dev.md:81-90]().

## One-Click Deployment Resources

Tools and platforms for quickly deploying ChatGPT-powered applications:

| Resource | Description | GitHub Stars |
|----------|-------------|-------------|
| [vercel-labs/ai](https://github.com/vercel-labs/ai) | Build AI applications with React, Svelte, and Vue | ![GitHub Repo stars](https://badgen.net/github/stars/vercel-labs/ai) |
| [ChatGPT-Next-Web](https://github.com/Yidadaa/ChatGPT-Next-Web) | Deploy ChatGPT web UI on Vercel with one click | ![GitHub Repo stars](https://badgen.net/github/stars/Yidadaa/ChatGPT-Next-Web) |
| [ChatGPT-Midjourney](https://github.com/Licoy/ChatGPT-Midjourney) | Own ChatGPT+Midjourney web service with one click | ![GitHub Repo stars](https://badgen.net/github/stars/Licoy/ChatGPT-Midjourney) |
| [novel](https://github.com/steven-tey/novel) | Notion-style editor with AI-powered autocompletions | ![GitHub Repo stars](https://badgen.net/github/stars/steven-tey/novel) |
| [ai-chatbot](https://github.com/vercel-labs/ai-chatbot) | Full-featured, hackable Next.js AI chatbot | ![GitHub Repo stars](https://badgen.net/github/stars/vercel-labs/ai-chatbot) |

Sources: [docs/ChatGPT_dev.md:92-100]().

## ChatGPT Application Architecture

A typical ChatGPT-powered application follows this architecture pattern:

```mermaid
flowchart TD
    User["User"] --> Frontend["Frontend Interface"]
    Frontend --> Backend["Backend API"]
    Backend --> LLMLayer["LLM Integration Layer"]
    
    LLMLayer --> OpenAIAPI["OpenAI API Service"]
    LLMLayer --> VectorDB["Vector Database"]
    
    Documents["Document Source"] --> DataPipeline["Data Processing Pipeline"]
    
    subgraph "Data Processing Pipeline"
        TextExtraction["Text Extraction"] --> TextChunking["Text Chunking"]
        TextChunking --> EmbeddingGeneration["Embedding Generation"]
        EmbeddingGeneration --> VectorStorage["Vector Storage"]
    end
    
    subgraph "Query Pipeline"
        UserQuery["User Query"] --> QueryEmbedding["Query Embedding"]
        QueryEmbedding --> VectorSearch["Vector Search"]
        VectorSearch --> RelevantChunks["Retrieval of Relevant Chunks"]
        RelevantChunks --> PromptConstruction["Prompt Construction with Context"]
        PromptConstruction --> LLMInference["LLM Inference"]
        LLMInference --> Response["Response to User"]
    end
    
    VectorDB --> VectorSearch
    VectorStorage --> VectorDB
    DataPipeline --> VectorStorage
```

Sources: [docs/ChatGPT_dev.md:35-46](). [docs/ChatGPT_dev.md:48-60](). [docs/ChatGPT_dev.md:119-141]().

## Structured Output Tools

Tools for formatting and structuring LLM outputs:

| Tool | Description | GitHub Stars |
|------|-------------|-------------|
| [instructor](https://github.com/jxnl/instructor) | Structured outputs for LLMs as Python objects | ![GitHub Repo stars](https://badgen.net/github/stars/jxnl/instructor) |
| [outlines](https://github.com/outlines-dev/outlines) | Structured text generation from model logits | ![GitHub Repo stars](https://badgen.net/github/stars/outlines-dev/outlines) |

Sources: [docs/ChatGPT_dev.md:102-107]().

## Data Extraction and Processing

Tools for extracting structured data from various document formats:

| Tool | Description | GitHub Stars |
|------|-------------|-------------|
| [MinerU](https://github.com/opendatalab/MinerU) | One-stop data extraction tool for PDF/webpage/e-books | ![GitHub Repo stars](https://badgen.net/github/stars/opendatalab/MinerU) |
| [gptpdf](https://github.com/CosmosShadow/gptpdf) | Using GPT to parse PDF documents | ![GitHub Repo stars](https://badgen.net/github/stars/CosmosShadow/gptpdf) |
| [ragflow](https://github.com/infiniflow/ragflow) | Open-source RAG engine for deep document understanding | ![GitHub Repo stars](https://badgen.net/github/stars/infiniflow/ragflow) |
| [deepdoctection](https://github.com/deepdoctection/deepdoctection) | Repo for Document AI | ![GitHub Repo stars](https://badgen.net/github/stars/deepdoctection/deepdoctection) |
| [360LayoutAnalysis](https://github.com/360AILAB-NLP/360LayoutAnalysis) | Document layout analysis tools by 360 AI Research | ![GitHub Repo stars](https://badgen.net/github/stars/360AILAB-NLP/360LayoutAnalysis) |

Sources: [docs/ChatGPT_dev.md:109-117]().

## Other Development Resources

Additional tools and resources for ChatGPT development:

| Resource | Description | GitHub Stars |
|----------|-------------|-------------|
| [LlamaIndex](https://github.com/jerryjliu/llama_index) | Central interface to connect LLMs with external data | ![GitHub Repo stars](https://img.shields.io/github/stars/jerryjliu/llama_index.svg?style=social) |
| [dspy](https://github.com/stanfordnlp/dspy) | Framework for programming—not prompting—foundation models | ![GitHub Repo stars](https://img.shields.io/github/stars/stanfordnlp/dspy) |
| [llm-numbers](https://github.com/ray-project/llm-numbers) | Numbers every LLM developer should know | ![GitHub Repo stars](https://badgen.net/github/stars/ray-project/llm-numbers) |
| [gptcache](https://github.com/zilliztech/gptcache) | Semantic cache for LLMs | ![GitHub Repo stars](https://badgen.net/github/stars/zilliztech/gptcache) |
| [dify](https://github.com/langgenius/dify) | Platform for creating AI applications | ![GitHub Repo stars](https://badgen.net/github/stars/langgenius/dify) |
| [OpenChat](https://github.com/openchatai/OpenChat) | Run and create custom ChatGPT-like bots | ![GitHub Repo stars](https://badgen.net/github/stars/openchatai/OpenChat) |
| [privateGPT](https://github.com/imartinez/privateGPT) | Local private document assistant based on Llama | ![GitHub Repo stars](https://badgen.net/github/stars/imartinez/privateGPT) |
| [rebuff](https://github.com/woop/rebuff) | Prompt injection detector | ![GitHub Repo stars](https://badgen.net/github/stars/woop/rebuff) |
| [embedchain](https://github.com/embedchain/embedchain) | Framework to create LLM-powered bots over any dataset | ![GitHub Repo stars](https://badgen.net/github/stars/embedchain/embedchain) |
| [LLMStack](https://github.com/trypromptly/LLMStack) | No-code platform to build LLM agents and applications | ![GitHub Repo stars](https://badgen.net/github/stars/trypromptly/LLMStack) |

Sources: [docs/ChatGPT_dev.md:119-141]().

## Development Workflow for ChatGPT Applications

This diagram illustrates the typical workflow for developing applications with ChatGPT:

```mermaid
flowchart LR
    Start["Start Project"] --> DefineUseCase["Define Use Case"]
    DefineUseCase --> ChooseFramework["Choose Framework/Tools"]
    ChooseFramework --> SetupEnv["Setup Development Environment"]
    
    SetupEnv --> ImplementRag["Implement RAG Pipeline"]
    SetupEnv --> ImplementAPI["Implement Direct API Use"]
    
    ImplementRag --> DataExtraction["Extract Data from Sources"]
    DataExtraction --> TextProcessing["Process & Chunk Text"]
    TextProcessing --> GenerateEmbeddings["Generate Embeddings"]
    GenerateEmbeddings --> StoreVectors["Store in Vector Database"]
    StoreVectors --> BuildRetrieval["Build Retrieval System"]
    BuildRetrieval --> OptimizePrompts["Optimize Prompts"]
    
    ImplementAPI --> PromptDesign["Design Effective Prompts"]
    PromptDesign --> APIIntegration["Integrate with API"]
    APIIntegration --> ResponseHandling["Handle API Responses"]
    ResponseHandling --> OptimizePrompts
    
    OptimizePrompts --> BuildFrontend["Build User Interface"]
    BuildFrontend --> TestRefine["Test & Refine"]
    TestRefine --> DeployApplication["Deploy Application"]
    
    classDef phase1 fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef phase2 fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef phase3 fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class Start,DefineUseCase,ChooseFramework,SetupEnv phase1;
    class ImplementRag,ImplementAPI,DataExtraction,TextProcessing,GenerateEmbeddings,StoreVectors,BuildRetrieval,PromptDesign,APIIntegration,ResponseHandling phase2;
    class OptimizePrompts,BuildFrontend,TestRefine,DeployApplication phase3;
```

Sources: [docs/ChatGPT_dev.md:35-46](). [docs/ChatGPT_dev.md:92-100](). [docs/ChatGPT_dev.md:119-141]().

---

