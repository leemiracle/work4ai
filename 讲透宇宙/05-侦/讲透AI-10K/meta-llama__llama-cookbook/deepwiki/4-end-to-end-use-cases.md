<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama-cookbook · page 4 End-to-End Use Cases · fetched 2026-11-19 -->

# End-to-End Use Cases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3p-integrations/crusoe/vllm-fp8/README.md](3p-integrations/crusoe/vllm-fp8/README.md)
- [3p-integrations/langchain/README.md](3p-integrations/langchain/README.md)
- [3p-integrations/llama_on_prem.md](3p-integrations/llama_on_prem.md)
- [3p-integrations/llamaindex/dlai_agentic_rag/README.md](3p-integrations/llamaindex/dlai_agentic_rag/README.md)
- [3p-integrations/tgi/README.md](3p-integrations/tgi/README.md)
- [3p-integrations/togetherai/README.md](3p-integrations/togetherai/README.md)
- [end-to-end-use-cases/Multi-Modal-RAG/README.md](end-to-end-use-cases/Multi-Modal-RAG/README.md)
- [end-to-end-use-cases/Multi-Modal-RAG/notebooks/Part_1_Data_Preparation.ipynb](end-to-end-use-cases/Multi-Modal-RAG/notebooks/Part_1_Data_Preparation.ipynb)
- [end-to-end-use-cases/NotebookLlama/README.md](end-to-end-use-cases/NotebookLlama/README.md)
- [end-to-end-use-cases/RAFT-Chatbot/README.md](end-to-end-use-cases/RAFT-Chatbot/README.md)
- [end-to-end-use-cases/README.md](end-to-end-use-cases/README.md)
- [end-to-end-use-cases/benchmarks/inference/on_prem/README.md](end-to-end-use-cases/benchmarks/inference/on_prem/README.md)
- [end-to-end-use-cases/benchmarks/llm_eval_harness/meta_eval/README.md](end-to-end-use-cases/benchmarks/llm_eval_harness/meta_eval/README.md)
- [end-to-end-use-cases/coding/text2sql/quickstart.ipynb](end-to-end-use-cases/coding/text2sql/quickstart.ipynb)
- [end-to-end-use-cases/customerservice_chatbots/messenger_chatbot/messenger_llama3.md](end-to-end-use-cases/customerservice_chatbots/messenger_chatbot/messenger_llama3.md)
- [end-to-end-use-cases/customerservice_chatbots/whatsapp_chatbot/whatsapp_llama3.md](end-to-end-use-cases/customerservice_chatbots/whatsapp_chatbot/whatsapp_llama3.md)
- [end-to-end-use-cases/github_triage/README.md](end-to-end-use-cases/github_triage/README.md)
- [end-to-end-use-cases/multilingual/README.md](end-to-end-use-cases/multilingual/README.md)
- [getting-started/README.md](getting-started/README.md)
- [getting-started/finetuning/README.md](getting-started/finetuning/README.md)
- [getting-started/finetuning/datasets/README.md](getting-started/finetuning/datasets/README.md)
- [getting-started/finetuning/finetune_vision_model.md](getting-started/finetuning/finetune_vision_model.md)
- [getting-started/finetuning/multigpu_finetuning.md](getting-started/finetuning/multigpu_finetuning.md)
- [getting-started/finetuning/singlegpu_finetuning.md](getting-started/finetuning/singlegpu_finetuning.md)
- [getting-started/inference/README.md](getting-started/inference/README.md)
- [getting-started/inference/local_inference/README.md](getting-started/inference/local_inference/README.md)

</details>



This page provides an overview of complete, production-ready applications built with Llama models in the cookbook. Unlike the introductory examples in the [Getting Started](#1.2) section that focus on individual techniques, these use cases demonstrate how to combine multiple capabilities to create functional applications that solve real-world problems.

Each application includes all necessary components from data preparation to deployment, demonstrating the entire workflow required to build a successful Llama-powered solution. These examples serve as reference implementations that developers can adapt for their own needs.

## Overview of End-to-End Use Cases

The Llama Cookbook provides several production-ready applications showcasing different capabilities:

| Use Case | Description | Key Features |
|----------|-------------|-------------|
| Multi-Modal RAG | Image labeling and recommendation system using vision models | Image captioning, vector DB integration, visual search |
| RAFT Chatbot | Domain-specific chatbot using Retrieval Augmented Fine Tuning | Document relevance learning, hallucination reduction |
| Text-to-SQL/Code | Natural language querying of structured data | Database schema understanding, SQL generation |
| NotebookLlama | PDF-to-podcast conversion workflow | Multi-model pipeline, text-to-speech integration |
| Commercial Chatbots | Integration with WhatsApp and Messenger | Business API integration, webhook configuration |
| GitHub Triage | Automated analysis of repository issues | Issue categorization, insight generation |
| Multilingual Extensions | Techniques for adapting Llama to new languages | Tokenizer extension, pre-training methodologies |
| Benchmark Tools | Performance measurement for different deployments | Throughput testing, comparison frameworks |

```mermaid
graph TD
    subgraph "CoreCapabilities"
        Inference --> LocalInference["Local Inference"]
        Inference --> MultiModalInference["Multi-modal Inference"]
        Finetuning --> SingleGPU["Single-GPU"]
        Finetuning --> MultiGPU["Multi-GPU (FSDP)"]
        Finetuning --> PEFTMethods["PEFT Methods (LoRA, QLoRA)"]
        RAG --> VectorDBs["Vector Databases"]
        RAG --> RetrievalMethods["Retrieval Methods"]
    end

    subgraph "EndToEndUseCases"
        MultiModalRAG["Multi-Modal RAG"] --> ImageLabeling["Image Labeling"]
        MultiModalRAG --> VectorDBPipeline["Vector DB + RAG Pipeline"]
        RAFTChatbot["RAFT Chatbot"] --> DomainRAG["Domain-Specific RAG"]
        RAFTChatbot --> RAGFinetuning["Fine-tuning with RAG"]
        TextToSQL["Text-to-SQL/Code"] --> StructuredQueries["Structured Data Queries"]
        TextToSQL --> CodeGen["Code Generation"]
        NotebookLlama --> PDFProcessing["PDF Processing"]
        NotebookLlama --> PodcastGen["Podcast Generation"]
        CommercialChatbots["Commercial Chatbots"] --> WhatsApp["WhatsApp Integration"]
        CommercialChatbots --> Messenger["Messenger Integration"]
        GitHubTriage["GitHub Triage"] --> IssueAnalysis["Issue Analysis"]
        GitHubTriage --> ReportGen["Report Generation"]
        Multilingual --> LangExtension["Language Extension"]
        Benchmarks --> PerfTesting["Performance Testing"]
    end

    LocalInference --> RAFTChatbot
    LocalInference --> TextToSQL
    LocalInference --> GitHubTriage
    MultiModalInference --> MultiModalRAG
    MultiModalInference --> NotebookLlama
    SingleGPU --> RAFTChatbot
    MultiGPU --> Multilingual
    PEFTMethods --> RAFTChatbot
    VectorDBs --> MultiModalRAG
    VectorDBs --> RAFTChatbot
    RetrievalMethods --> MultiModalRAG
    RetrievalMethods --> RAFTChatbot
```

Sources:
- [end-to-end-use-cases/README.md]()
- [getting-started/README.md]()

## Key End-to-End Applications

### Multi-Modal RAG

The Multi-Modal RAG application demonstrates building a complete retrieval-augmented generation system using Llama 3.2 Vision models. This application processes, labels, and retrieves images based on their content, particularly focused on clothing items.

#### Workflow Overview:

```mermaid
graph TD
    RawImages["Raw Image Dataset"] --> DataLabeling["Data Labeling (Llama-3.2-11B-Vision)"]
    DataLabeling --> DataCleaning["Data Cleaning & Preparation"]
    DataCleaning --> VectorDBCreation["Vector Database Creation"]
    VectorDBCreation --> RAGPipeline["RAG Pipeline Setup"]
    RAGPipeline --> UserInterface["Gradio UI"]
    
    subgraph "ModelComponents"
        VisionModel["Llama-3.2-11B-Vision-Instruct Model"]
        EmbeddingModel["BAAI/bge-large-en-v1.5"]
        VectorDB["LanceDB for Vector Storage"]
    end
    
    VisionModel --> DataLabeling
    VisionModel --> RAGPipeline
    EmbeddingModel --> VectorDBCreation
    VectorDB --> VectorDBCreation
    VectorDB --> RAGPipeline
```

The implementation consists of three main phases:

1. **Data Labeling**: The Llama 3.2 Vision model analyzes approximately 5,000 clothing images, generating detailed descriptions and categorizations for each item.

2. **Data Cleaning**: After labeling, the data is cleaned and processed to ensure consistency in categorization and to prepare it for vector database storage.

3. **RAG Pipeline**: The system builds a vector database using the processed data and implements a retrieval pipeline that can suggest complementary clothing items based on an uploaded image.

The final application allows users to:
- Upload clothing images
- Receive detailed descriptions from the Llama 3.2 Vision model
- Retrieve complementary clothing items based on the description
- Have interactive conversations about the recommendations

This end-to-end example showcases both the vision capabilities of Llama 3.2 and practical RAG implementation for e-commerce applications.

Sources:
- [end-to-end-use-cases/Multi-Modal-RAG/README.md]()
- [end-to-end-use-cases/Multi-Modal-RAG/notebooks/Part_1_Data_Preparation.ipynb]()

### RAFT Chatbot

The RAFT (Retrieval Augmented Fine Tuning) Chatbot demonstrates a sophisticated approach to building domain-specific chatbots that can accurately answer questions about custom domain text data while minimizing hallucinations.

```mermaid
graph TD
    DomainDocs["Domain Documents"] --> TextChunking["Text Chunking"]
    TextChunking --> QuestionGen["Question Generation"]
    QuestionGen --> COTAnswerGen["Chain-of-Thought Answer Generation"]
    COTAnswerGen --> DatasetCreation["Dataset Creation with Distractors"]
    DatasetCreation --> ModelFinetuning["Model Fine-tuning"]
    ModelFinetuning --> Deployment["RAFT Chatbot Deployment"]
    
    subgraph "RAFTComponents"
        QuestionGenerator["Question Generator (Llama 3 70B)"]
        AnswerGenerator["Answer Generator (Llama 3 70B)"]
        RAFTModel["RAFT Model (Llama 3 8B)"]
    end
    
    QuestionGenerator --> QuestionGen
    AnswerGenerator --> COTAnswerGen
    RAFTModel --> ModelFinetuning
    RAFTModel --> Deployment
```

RAFT differs from standard RAG by teaching the model to distinguish between:
- **Oracle documents**: Documents containing information needed to answer the question
- **Distractor documents**: Documents that don't help answer the question

The training process involves:

1. **Document Processing**: Breaking domain documents into manageable text chunks (1000 characters)
2. **Question Generation**: Using Llama 3 70B to generate relevant questions for each chunk
3. **Answer Generation**: Creating Chain-of-Thought style answers for each question
4. **Dataset Creation**: Building training samples that include both relevant documents and distractors
5. **Model Fine-tuning**: Training a Llama 3 8B model on this dataset

A key innovation in this implementation is the addition of refusal examples (5% of cases) where the model is taught to respond with "Sorry, I don't know the answer" when no relevant documents are available. This increases answer precision and reduces hallucinations.

The RAFT approach has been shown to produce more factual models compared to standard fine-tuning, which can sometimes lead to increased hallucinations when updating a model's knowledge.

Sources:
- [end-to-end-use-cases/RAFT-Chatbot/README.md]()

### Text-to-SQL and Code Generation

The Text-to-SQL application enables users to query structured data using natural language, with Llama models translating questions into valid SQL queries.

```mermaid
graph TD
    UserQuestion["User Question"] --> PromptConstruction["Prompt Construction with Schema"]
    PromptConstruction --> LlamaModel["Llama 3 Model"]
    LlamaModel --> SQLGeneration["SQL Query Generation"]
    SQLGeneration --> SQLExecution["SQL Execution"]
    SQLExecution --> ResultPresentation["Result Presentation"]
    
    subgraph "DatabaseComponents"
        SQLiteDB["SQLite Database"]
        DBSchema["Database Schema"]
    end
    
    DBSchema --> PromptConstruction
    SQLiteDB --> SQLExecution
```

The implementation follows these steps:

1. A natural language question is received from the user (e.g., "What team is Stephen Curry on?")
2. The question is combined with the database schema in a prompt
3. Llama 3 generates a SQL query that addresses the question
4. The query is executed against the database
5. Results are presented to the user

The application also handles follow-up questions by maintaining context:
- When a follow-up question is asked (e.g., "What's his salary?")
- The system provides the previous question, query, and results as context
- Llama 3 generates a new SQL query addressing the follow-up question
- This enables natural conversational interactions with databases

This implementation showcases Llama's ability to understand database structures and generate syntactically correct SQL, making structured data accessible through natural language.

Sources:
- [end-to-end-use-cases/coding/text2sql/quickstart.ipynb]()

### NotebookLlama (PDF to Podcast)

NotebookLlama demonstrates a creative workflow that converts PDF documents into engaging podcast-style audio content using a pipeline of specialized Llama models.

```mermaid
graph TD
    PDFDocument["PDF Document"] --> TextExtraction["Text Extraction & Cleaning"]
    TextExtraction --> TranscriptGen["Podcast Transcript Generation"]
    TranscriptGen --> DramaticConversion["Dramatic Conversation Conversion"]
    DramaticConversion --> AudioGeneration["Multi-Speaker Audio Generation"]
    AudioGeneration --> FinalPodcast["Final Podcast Audio"]
    
    subgraph "ModelPipeline"
        PreprocessModel["Llama-3.2-1B-Instruct"]
        TranscriptModel["Llama-3.1-70B-Instruct"]
        DramatizationModel["Llama-3.1-8B-Instruct"]
        TTSModels["Parler TTS & Bark/Suno"]
    end
    
    PreprocessModel --> TextExtraction
    TranscriptModel --> TranscriptGen
    DramatizationModel --> DramaticConversion
    TTSModels --> AudioGeneration
```

The workflow consists of four distinct steps, each handled by a specialized model:

1. **PDF Pre-processing** (Llama-3.2-1B-Instruct):
   - Extracts and cleans text from PDF documents
   - Removes encoding artifacts and formatting issues
   - Preserves the original content without summarization

2. **Transcript Generation** (Llama-3.1-70B-Instruct):
   - Converts the cleaned text into a podcast-style transcript
   - Structures content for conversational presentation
   - Creates an engaging narrative flow

3. **Dramatic Enhancement** (Llama-3.1-8B-Instruct):
   - Adds conversational elements like interruptions and reactions
   - Creates a natural dialogue between speakers
   - Formats output as a tuple of conversations for TTS processing

4. **Audio Generation** (Parler-TTS & Bark/Suno):
   - Converts the transcript into natural-sounding speech
   - Uses different voices for different speakers
   - Creates the final podcast audio

This application demonstrates an effective model pipeline architecture where each model is chosen for its specific strengths. The lightweight 1B model handles preprocessing, the powerful 70B model manages the creative transformation, and the 8B model handles conversational enhancement.

Sources:
- [end-to-end-use-cases/NotebookLlama/README.md]()

### Commercial Chatbots (WhatsApp/Messenger)

The commercial chatbot implementations demonstrate how to integrate Llama models with WhatsApp and Messenger platforms for business applications.

```mermaid
graph TD
    UserApp["User on WhatsApp/Messenger"] --> PlatformAPI["Platform API"]
    PlatformAPI --> Webhook["Webhook"]
    Webhook --> WebServer["Web Server"]
    WebServer --> LlamaModel["Llama 3 Model"]
    LlamaModel --> ResponseGen["Response Generation"]
    ResponseGen --> PlatformAPI2["Platform API"]
    PlatformAPI2 --> UserAppReturn["User on WhatsApp/Messenger"]
    
    subgraph "IntegrationComponents"
        BusinessApp["Facebook Business App"]
        WebhookConfig["Webhook Configuration"]
        APIAuth["API Authentication"]
    end
    
    BusinessApp --> PlatformAPI
    WebhookConfig --> Webhook
    APIAuth --> PlatformAPI2
```

Both WhatsApp and Messenger implementations follow a similar architecture:

1. **Business Account Setup**:
   - Creating a Facebook/Meta developer account
   - Setting up a business application
   - Adding the WhatsApp/Messenger product to the application

2. **Webhook Configuration**:
   - Creating a webhook endpoint using a service like Glitch
   - Configuring the webhook to receive message notifications
   - Setting up authentication with verify tokens

3. **Llama Integration**:
   - Developing a web server that receives messages from the webhook
   - Using LangChain to interact with a Llama 3 model (via Replicate or other providers)
   - Sending the model's responses back to the user through the platform API

4. **Deployment**:
   - Running the web server with Gunicorn for production reliability
   - Ensuring proper port configurations for external access
   - Testing the full communication flow

These implementations provide businesses with cost-effective, 24/7 customer service capabilities powered by Llama models.

Sources:
- [end-to-end-use-cases/customerservice_chatbots/whatsapp_chatbot/whatsapp_llama3.md]()
- [end-to-end-use-cases/customerservice_chatbots/messenger_chatbot/messenger_llama3.md]()

### GitHub Triage

The GitHub Triage tool automatically analyzes repository issues to generate insights and create comprehensive reports for repository maintainers.

```mermaid
graph TD
    GitHubAPI["GitHub API"] --> IssueFetching["Issue Fetching"]
    IssueFetching --> IssueAnalysis["Issue Analysis"]
    IssueAnalysis --> CategoryAssign["Category Assignment"]
    CategoryAssign --> ChallengeID["Challenge Identification"]
    ChallengeID --> ReportGen["Report Generation"]
    
    subgraph "LlamaTasks"
        ParseIssue["Parse Issue Content"]
        AssignCategory["Assign Category"]
        GenerateOverview["Generate Overview"]
    end
    
    ParseIssue --> IssueAnalysis
    AssignCategory --> CategoryAssign
    GenerateOverview --> ReportGen
```

The tool performs several analytical tasks:

1. **Issue Collection**: Fetches issue threads from a specified repository within a date range
2. **Annotation Generation**: Analyzes each issue to determine:
   - Category (e.g., bug, feature request, documentation)
   - Severity level
   - Component affected
   - Root cause
   - User impact

3. **Theme Categorization**: Groups issues by common themes to identify patterns
4. **Challenge Synthesis**: Identifies key challenges faced by users, along with probable causes and potential remediations
5. **Executive Summary**: Generates a high-level report with insights for improving developer experience

The implementation uses JSON-structured outputs to ensure consistent data formats and includes visualization capabilities for creating graphs of repository traffic and maintenance activity.

This tool serves as a reference implementation for using Llama in data analysis and insight generation applications.

Sources:
- [end-to-end-use-cases/github_triage/README.md]()

## Implementation Patterns and Best Practices

Several common patterns emerge across the end-to-end use cases that can guide developers in building their own Llama-powered applications:

### Model Selection and Specialization

```mermaid
graph TD
    ModelNeeds["Application Requirements"] --> ModelSelection["Model Selection"]
    ModelSelection --> LargeModels["Large Models (70B)"]
    ModelSelection --> MediumModels["Medium Models (8B)"]
    ModelSelection --> SmallModels["Small Models (1B)"]
    
    subgraph "UseCases"
        LargeModels --> ComplexReasoning["Complex Reasoning & Generation"]
        LargeModels --> HighQualityOutput["High-Quality Content Creation"]
        MediumModels --> BalancedTasks["Balanced Performance/Efficiency"]
        MediumModels --> Deployment["Production Deployment"]
        SmallModels --> SimpleTasks["Simple Text Processing"]
        SmallModels --> ResourceConstrained["Resource-Constrained Environments"]
    end
```

Many applications use different Llama models for different tasks:
- **Large models (70B)** excel at complex reasoning, creative content generation, and high-quality outputs
- **Medium models (8B)** offer a good balance of performance and efficiency for most production use cases
- **Small models (1B-3B)** handle simpler tasks efficiently and work well in resource-constrained environments

For example, NotebookLlama uses a strategic combination of 70B, 8B, and 1B models to optimize both quality and efficiency across its pipeline.

### Integration Architecture Patterns

The end-to-end applications demonstrate several approaches to Llama integration:

| Pattern | Description | Example Use Cases |
|---------|-------------|------------------|
| **API Integration** | Using LangChain, LlamaIndex, or direct API calls to cloud-hosted models | Commercial chatbots, lighter-weight applications |
| **Local Inference** | Running models on-premises for greater control and privacy | GitHub Triage, Multi-Modal RAG |
| **Pipeline Architecture** | Chaining multiple models together, each handling a specialized task | NotebookLlama, RAFT Chatbot |
| **Hybrid Systems** | Combining Llama with traditional algorithms or other ML models | Multi-Modal RAG (with vector databases) |

### Deployment Considerations

For production deployments, the examples highlight several important considerations:

1. **Serving Options**:
   - vLLM for high-throughput, multi-GPU deployments
   - Text Generation Inference (TGI) for open-source hosting
   - Commercial APIs for simplicity and scalability

2. **Scaling Strategies**:
   - Tensor parallelism for distributing large models across GPUs
   - Multiple model replicas for maximizing throughput
   - Batch processing for efficiency when real-time responses aren't required

3. **Memory Optimization**:
   - Quantization (8-bit, 4-bit) for reducing memory requirements
   - Streaming responses to improve perceived latency
   - Efficient context management to maximize throughput

4. **Application Architecture**:
   - Asynchronous processing for non-blocking operations
   - Load balancing for distributing requests across model instances
   - Caching frequently requested information to reduce model calls

By studying these patterns across the end-to-end applications, developers can build more robust and efficient Llama-powered solutions for their own use cases.

Sources:
- [3p-integrations/llama_on_prem.md]()
- [end-to-end-use-cases/benchmarks/inference/on_prem/README.md]()
- [getting-started/inference/local_inference/README.md]()

---

