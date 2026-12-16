<!-- source: DeepWiki mcp.deepwiki.com · repo LAION-AI/Open-Assistant · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/extensions.json](.vscode/extensions.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [backend/README.md](backend/README.md)
- [backend/alembic/versions/2023_01_08_2200-bcc2fe18d214_messagetoxicity.py](backend/alembic/versions/2023_01_08_2200-bcc2fe18d214_messagetoxicity.py)
- [backend/oasst_backend/api/v1/hugging_face.py](backend/oasst_backend/api/v1/hugging_face.py)
- [backend/oasst_backend/utils/hugging_face.py](backend/oasst_backend/utils/hugging_face.py)
- [docker-compose.yaml](docker-compose.yaml)
- [docs/blog/2023-10-25-open-assistant-is-completed/index.mdx](docs/blog/2023-10-25-open-assistant-is-completed/index.mdx)
- [inference/README.md](inference/README.md)
- [inference/tests/locust/locustfile.py](inference/tests/locust/locustfile.py)
- [inlang.config.js](inlang.config.js)
- [scripts/backend-development/README.md](scripts/backend-development/README.md)
- [scripts/backend-development/run-local.sh](scripts/backend-development/run-local.sh)
- [scripts/frontend-development/README.md](scripts/frontend-development/README.md)
- [website/README.md](website/README.md)

</details>



Open Assistant is a comprehensive system designed to create and deploy chat-based large language models through a collaborative, open-source approach. This document provides a technical overview of the system architecture, components, and interactions within the Open Assistant project.

For specific implementation details on individual components, please refer to the respective wiki pages: [Web Frontend](#2), [Backend API](#3), [Inference System](#4), and [Model Training](#5).

**Note:** The Open Assistant project has been completed. The final published dataset (oasst2) is available on HuggingFace at [OpenAssistant/oasst2](https://huggingface.co/datasets/OpenAssistant/oasst2).

## System Architecture

The Open Assistant system consists of several interconnected components that work together to collect user contributions, train models, and provide a chat interface.

### High-Level System Overview

```mermaid
graph TD
    User["Users/Contributors"] --> WebFrontend
    
    subgraph "Core Systems"
        WebFrontend["Web Frontend<br>NextAuth + React"] --> |"API calls"| BackendAPI
        WebFrontend --> |"Chat requests"| InferenceAPI
        BackendAPI["Backend API<br>FastAPI + PostgreSQL"] --> |"Data export"| ModelTraining
        InferenceAPI["Inference API<br>FastAPI + Redis"] --> |"Work distribution"| Workers
        ModelTraining["Model Training<br>SFT/RM/RL Pipelines"]
    end
    
    Workers["Worker Nodes<br>Model Inference"] --> Models[("Trained Models")]
    ModelTraining --> Models
```

Sources: [README.md:38-48](), [docker-compose.yaml:1-343]()

The above diagram illustrates the five major systems in Open Assistant:

1. **Web Frontend**: User interface for data collection and chat interaction
2. **Backend API**: Manages user contributions and conversation data
3. **Inference API**: Handles chat sessions and manages workers
4. **Worker Nodes**: Run models to generate responses
5. **Model Training**: Creates models from collected data

## Key Components and Data Flow

### User Contribution Pipeline

```mermaid
flowchart TD
    User["Contributors"] --> |"Register/Login"| Auth["Authentication<br>NextAuth"]
    Auth --> Dashboard["Dashboard<br>Task Selection"]
    
    subgraph "User Contribution Flow"
        Dashboard --> CreateTasks["Create Tasks<br>Prompts & Replies"]
        Dashboard --> EvaluateTasks["Evaluate Tasks<br>Ranking & Rating"]
        Dashboard --> LabelTasks["Label Tasks<br>Quality Assessment"]
        
        CreateTasks --> |"Store"| MessageTree
        EvaluateTasks --> |"Update"| MessageTree
        LabelTasks --> |"Annotate"| MessageTree
    end
    
    MessageTree["Message Tree<br>Conversations"] --> |"Export"| DataExport["Data Export<br>For Training"]
    DataExport --> Training["Model Training<br>SFT/RM/RL"]
    Training --> Models[("Trained Models")]
    
    User --> |"Chat"| ChatInterface["Chat Interface"]
    ChatInterface --> |"Requests"| InferenceServer["Inference Server"]
    InferenceServer --> |"Distribute work"| Workers["Worker Nodes"]
    Workers --> |"Use"| Models
    Workers --> |"Results"| InferenceServer
    InferenceServer --> ChatInterface
```

Sources: [website/README.md:7-15](), [backend/README.md:97-114](), [README.md:137-157]()

This diagram shows how user contributions flow through the system:

1. Users perform tasks (create prompts/replies, evaluate content, label quality)
2. Contributions are stored in message trees (conversation structures)
3. Data is exported for model training (SFT, RM, RL)
4. Trained models are deployed to worker nodes for the chat interface

## Component Details

### 1. Web Frontend

The web frontend provides the user interface for both data collection and chat interaction. It's built with Next.js and React.

Key features:
- User authentication via NextAuth (Discord, Email, or Debug credentials in development)
- Task system for creating and evaluating content
- Chat interface for interacting with the trained models
- Internationalization support

```mermaid
graph TD
    subgraph "Web Frontend Components"
        NextAuth["Authentication<br>NextAuth.js"] --> Session["Session Provider"]
        Layout["Layout Components"] --> Header["Header & Navigation"]
        Layout --> DashboardLayout["Dashboard Layout"]
        Layout --> ChatLayout["Chat Layout"]
        
        TaskSystem["Task System"] --> TaskPage["Task Pages"]
        TaskSystem --> TaskTypes["Task Types"]
        TaskSystem --> TaskAPI["Task API Client"]
        
        ChatSystem["Chat System"] --> ChatConversation["Chat Conversation"]
        ChatSystem --> ChatMessages["Message Components"]
        ChatSystem --> InferenceClient["Inference API Client"]
        
        Session --> TaskSystem
        Session --> ChatSystem
    end
    
    TaskAPI --> |"API Calls"| BackendAPI["Backend API"]
    InferenceClient --> |"WebSocket/SSE"| InferenceServer["Inference Server"]
```

Sources: [website/README.md:19-32](), [website/README.md:98-107]()

### 2. Backend API

The Backend API is built with FastAPI and manages user contributions, tasks, and conversation data.

Key components:
- FastAPI application with routers for tasks, messages, and users
- Tree Manager for organizing conversation data
- PostgreSQL database for persistent storage
- Celery workers for background tasks (toxicity calculation, embedding computation)

```mermaid
graph TD
    subgraph "Backend API Components"
        FastAPI["FastAPI App"] --> TaskRouter["Tasks Router"]
        FastAPI --> MessageRouter["Messages Router"]
        FastAPI --> UserRouter["Users Router"]
        
        TaskRouter --> TreeManager["Tree Manager"]
        MessageRouter --> TreeManager
        
        TreeManager --> PromptRepo["Prompt Repository"]
        PromptRepo --> Database[("PostgreSQL")]
        UserRepo["User Repository"] --> Database
        TaskRepo["Task Repository"] --> Database
        
        CeleryWorker["Celery Worker"] --> HuggingFaceAPI["HuggingFace API"]
        HuggingFaceAPI --> ToxicityCalculation["Toxicity Calculation"]
        HuggingFaceAPI --> EmbeddingComputation["Embedding Computation"]
    end
```

Sources: [backend/README.md:1-21](), [backend/oasst_backend/utils/hugging_face.py:1-68](), [backend/oasst_backend/api/v1/hugging_face.py:1-33]()

### 3. Inference System

The Inference System handles chat sessions and distributes work to worker nodes.

Key components:
- Inference API for chat handling
- Worker system for model inference
- Redis for work distribution through queues
- WebSockets for real-time communication with workers

```mermaid
graph TD
    subgraph "Inference System"
        InferenceAPI["Inference API"] --> ChatRouter["Chats Router"]
        InferenceAPI --> WorkerRouter["Workers Router"]
        
        ChatRouter --> ChatRepo["Chat Repository"]
        WorkerRouter --> WorkerUtils["Worker Management"]
        
        ChatRepo --> InferenceDB[("PostgreSQL")]
        WorkerUtils --> RedisQueue[("Redis Queues")]
        
        WorkerNodes["Worker Nodes"] <--> |"WebSocket"| WorkerRouter
        WorkerNodes --> ModelServer["Model Server"]
    end
```

Sources: [inference/README.md:1-86](), [docker-compose.yaml:187-246]()

### 4. Model Training Pipeline

The Model Training Pipeline takes exported data and trains language models through several stages.

```mermaid
flowchart TD
    subgraph "Model Training Pipeline"
        Config["Configuration<br>YAML Files"] --> DataLoading["Data Loading<br>get_dataset()"]
        Config --> ModelLoading["Model Loading<br>get_model()"]
        
        DataLoading --> |"Multiple datasets"| DataCollator["Dialog Data Collator"]
        ModelLoading --> ModelPatching["Model Patching<br>flash attention, RoPE"]
        
        DataCollator --> SFTTrainer["SFT Trainer"]
        ModelPatching --> SFTTrainer
        
        SFTTrainer --> |"Supervised<br>Fine-Tuning"| SFTModel["SFT Model"]
        SFTModel --> |"Input for"| RMTrainer["RM Trainer"]
        
        RMTrainer --> |"Reward<br>Modeling"| RMModel["Reward Model"]
        
        SFTModel --> RLTrainer["RL Trainer<br>PPO"]
        RMModel --> RLTrainer
        RLTrainer --> |"Reinforcement<br>Learning"| FinalModel["Final Model"]
    end
```

Sources: [README.md:137-157]()

The training follows the three-step approach outlined in the InstructGPT paper:
1. **Supervised Fine-Tuning (SFT)**: Training on human-generated instruction-fulfillment samples
2. **Reward Modeling (RM)**: Training on human preferences through rankings
3. **Reinforcement Learning (RL)**: Optimization using the reward model

## Deployment Architecture

Open Assistant uses a containerized approach for deployment, with Docker Compose orchestrating the various services.

```mermaid
graph TD
    subgraph "Deployment System"
        GitHubActions["GitHub Actions<br>CI/CD"] --> Ansible["Ansible Playbooks"]
        Ansible --> DockerCompose["Docker Compose"]
        
        DockerCompose --> |"Deploy"| WebContainer["Web Frontend Container"]
        DockerCompose --> |"Deploy"| BackendContainer["Backend API Container"]
        DockerCompose --> |"Deploy"| BackendWorker["Backend Worker Container"]
        DockerCompose --> |"Deploy"| BackendWorkerBeat["Backend Worker Beat Container"]
        DockerCompose --> |"Deploy"| InferenceServer["Inference Server Container"]
        DockerCompose --> |"Deploy"| InferenceWorker["Inference Worker Container"]
        
        DockerCompose --> |"Setup"| PostgresDB[("PostgreSQL Database")]
        DockerCompose --> |"Setup"| WebDB[("Web PostgreSQL Database")]
        DockerCompose --> |"Setup"| InferenceDB[("Inference PostgreSQL Database")]
        DockerCompose --> |"Setup"| Redis[("Redis Cache")]
        DockerCompose --> |"Setup"| InferenceRedis[("Inference Redis")]
    end
```

Sources: [docker-compose.yaml:1-343](), [CONTRIBUTING.md:136-140]()

The deployment system consists of:
- GitHub Actions for CI/CD automation
- Ansible playbooks for server configuration
- Docker Compose for service orchestration
- Multiple PostgreSQL databases and Redis instances for different components

## Development Setup

For local development, Open Assistant provides several Docker Compose profiles:

| Profile | Description | Components |
|---------|-------------|------------|
| `backend-dev` | Backend development | PostgreSQL, Redis, Adminer |
| `frontend-dev` | Frontend development | PostgreSQL, Redis, Backend, Web |
| `inference` | Inference development | Inference DB, Redis, Server, Worker |
| `ci` | CI testing | All components |

The project can be started using:

```bash
docker compose --profile <profile> up --build --attach-dependencies
```

Sources: [README.md:73-104](), [scripts/backend-development/README.md:1-18](), [scripts/frontend-development/README.md:1-9]()

## Current Status

Open Assistant is a completed project. The final dataset (oasst2) has been published on HuggingFace at [OpenAssistant/oasst2](https://huggingface.co/datasets/OpenAssistant/oasst2).

The project achieved its goal of creating an open-source chat-based large language model through a collaborative effort, collecting high-quality human-generated instruction-fulfillment samples, gathering human preference data for responses, and training models using RLHF techniques.

Sources: [README.md:7-8](), [docs/blog/2023-10-25-open-assistant-is-completed/index.mdx:1-20]()

---

