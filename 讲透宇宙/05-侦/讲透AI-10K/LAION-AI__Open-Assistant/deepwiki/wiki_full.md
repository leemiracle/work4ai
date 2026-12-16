# Page: Overview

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

# Page: Project Structure

# Project Structure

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



This page provides an overview of the Open-Assistant repository structure, explaining how the different components fit together and where specific functionality is located. For information about specific system components and their interactions, see [System Components](#1.2).

## Repository Overview

Open-Assistant is a comprehensive project designed to build a chat-based large language model assistant. The repository is organized into several major directories, each responsible for a specific aspect of the system.

```mermaid
graph TD
    subgraph "Open-Assistant Repository"
        Root["Root Directory"] --- Website["website/"]
        Root --- Backend["backend/"]
        Root --- Inference["inference/"]
        Root --- Shared["oasst-shared/"]
        Root --- Scripts["scripts/"]
        Root --- Docker["docker/"]
        Root --- Docs["docs/"]
        Root --- Data["data/"]
        Root --- Ansible["ansible/"]
    end

    Website --- WebsiteREADME["README.md"]
    Website --- WebsiteSrc["src/"]
    Website --- WebsitePublic["public/"]
    
    Backend --- BackendREADME["README.md"]
    Backend --- BackendMain["main.py"]
    Backend --- BackendAPI["api/"]
    Backend --- BackendModels["models/"]
    
    Inference --- InferenceServer["server/"]
    Inference --- InferenceWorker["worker/"]
    Inference --- InferenceSafety["safety/"]
    
    Scripts --- BackendDev["backend-development/"]
    Scripts --- FrontendDev["frontend-development/"]
    
    Docker --- DockerBackend["Dockerfile.backend"]
    Docker --- DockerWebsite["Dockerfile.website"]
    Docker --- DockerInference["inference/"]
```

Sources: [README.md](), [docker-compose.yaml](), [website/README.md](), [backend/README.md](), [inference/README.md]()

## Main Components

Open-Assistant consists of five main components that work together to provide the complete system:

```mermaid
flowchart LR
    subgraph "Core Components"
        WebFrontend["Web Frontend
        (Next.js + React)"]
        BackendAPI["Backend API
        (FastAPI + PostgreSQL)"]
        InferenceAPI["Inference API
        (FastAPI + Redis)"]
        Workers["Worker Nodes
        (Model Inference)"]
        ModelTraining["Model Training
        (SFT/RM/RL Pipelines)"]
    end
    
    WebFrontend -->|"API calls"| BackendAPI
    WebFrontend -->|"Chat requests"| InferenceAPI
    BackendAPI -->|"Data export"| ModelTraining
    InferenceAPI -->|"Work distribution"| Workers
    ModelTraining -->|"Produces"| Models[(Trained Models)]
    Workers -->|"Use"| Models
```

Sources: [README.md](), [docker-compose.yaml](), [website/README.md](), [inference/README.md]()

### Web Frontend

The Web Frontend is built with Next.js and React, providing the user interface for both data collection and chat functionalities.

- **Location**: `website/` directory
- **Technologies**: 
  - Next.js - React framework
  - NextAuth.js - Authentication
  - Prisma - ORM for database access
  - TailwindCSS & Chakra-UI - Styling

The frontend has two main functions:
1. Data collection interface for contributing prompts and evaluating responses
2. Chat interface for interacting with the trained models

```mermaid
flowchart TB
    subgraph "website/"
        WebsiteSrc["src/"]
        WebsitePublic["public/"]
        WebsitePrisma["prisma/"]
    end
    
    subgraph "src/"
        Pages["pages/"]
        Components["components/"]
        Lib["lib/"]
    end
    
    subgraph "pages/"
        ApiRoutes["api/"]
        TaskPages["create/"]
        EvaluationPages["evaluate/"]
        ChatPages["chat/"]
    end
    
    WebsiteSrc --> Pages
    WebsiteSrc --> Components
    WebsiteSrc --> Lib
    Pages --> ApiRoutes
    Pages --> TaskPages
    Pages --> EvaluationPages
    Pages --> ChatPages
```

Sources: [website/README.md:98-110]()

### Backend API

The Backend API manages tasks, messages, and users. It handles the collection and organization of training data.

- **Location**: `backend/` directory
- **Technologies**:
  - FastAPI - API framework
  - SQLAlchemy/SQLModel - Database ORM
  - PostgreSQL - Main database
  - Redis - Caching and rate limiting
  - Celery - Task queue for asynchronous processing

```mermaid
flowchart TB
    subgraph "backend/"
        Main["main.py"]
        API["api/"]
        Models["models/"]
        Utils["utils/"]
        Alembic["alembic/"]
    end
    
    subgraph "api/"
        V1["v1/"]
        Deps["deps.py"]
    end
    
    subgraph "v1/"
        Tasks["tasks.py"]
        Messages["messages.py"]
        Users["users.py"]
        HF["hugging_face.py"]
    end
    
    Main --> API
    API --> V1
    API --> Deps
    V1 --> Tasks
    V1 --> Messages
    V1 --> Users
    V1 --> HF
    Main --> Models
    Main --> Utils
```

Sources: [backend/README.md](), [backend/oasst_backend/api/v1/hugging_face.py](), [scripts/backend-development/run-local.sh]()

### Inference System

The Inference System handles chat interactions, deploying and running the trained models.

- **Location**: `inference/` directory
- **Technologies**:
  - FastAPI - API framework
  - Redis - Queue management
  - PostgreSQL - Persistent storage
  - WebSockets - Real-time communication

```mermaid
flowchart TB
    subgraph "inference/"
        Server["server/"]
        Worker["worker/"]
        Safety["safety/"]
        TextClient["text-client/"]
        Tests["tests/"]
    end
    
    subgraph "server/"
        InferenceAPI["main.py"]
        Routes["routes/"]
        Services["services/"]
    end
    
    subgraph "worker/"
        WorkerMain["main.py"]
        Models["models/"]
        Utils["utils/"]
    end
    
    Server --> InferenceAPI
    InferenceAPI --> Routes
    InferenceAPI --> Services
    Worker --> WorkerMain
    WorkerMain --> Models
    WorkerMain --> Utils
```

Sources: [inference/README.md](), [docker-compose.yaml:219-246](), [inference/tests/locust/locustfile.py]()

### Model Training

The Model Training subsystem handles the training of language models using collected data.

- **Location**: Various directories including `model/`, `training/` (not explicitly shown in provided files)
- **Process**: Follows a three-step pipeline:
  1. Supervised Fine-Tuning (SFT)
  2. Reward Modeling (RM)
  3. Reinforcement Learning (RL)

```mermaid
flowchart LR
    DataExport["Backend Data Export"]
    SFT["Supervised Fine-Tuning (SFT)"]
    RM["Reward Modeling (RM)"]
    RL["Reinforcement Learning (RL)"]
    
    DataExport --> SFT
    SFT --> |"SFT Model"| RM
    SFT --> |"SFT Model"| RL
    RM --> |"Reward Model"| RL
    RL --> |"Final Model"| DeployedModel[("Deployed Model")]
```

Sources: [README.md:137-153]()

### Shared Libraries

Common code shared between components.

- **Location**: `oasst-shared/` directory
- **Purpose**: Contains shared code, models, and utilities used across different components

Sources: [docker-compose.yaml:235-236](), [scripts/backend-development/README.md:12-14]()

## Development Environment

Open-Assistant uses Docker to simplify setting up the development environment. Different Docker Compose profiles are available for different development purposes:

```mermaid
flowchart TD
    DockerCompose["docker-compose.yaml"]
    
    subgraph "Development Profiles"
        BackendDev["--profile backend-dev"]
        FrontendDev["--profile frontend-dev"]
        Inference["--profile inference"]
        CI["--profile ci"]
    end
    
    DockerCompose --> BackendDev
    DockerCompose --> FrontendDev
    DockerCompose --> Inference
    DockerCompose --> CI
    
    BackendDev --> DB[("PostgreSQL DB")]
    BackendDev --> Redis[("Redis Cache")]
    BackendDev --> Adminer["Adminer DB UI"]
    
    FrontendDev --> DB
    FrontendDev --> Redis
    FrontendDev --> WebDB[("Web PostgreSQL DB")]
    FrontendDev --> Backend["Backend API"]
    FrontendDev --> MailDev["MailDev (Email Testing)"]
    
    Inference --> InferenceDB[("Inference PostgreSQL DB")]
    Inference --> InferenceRedis[("Inference Redis Cache")]
    Inference --> InferenceServer["Inference Server"]
    Inference --> InferenceWorker["Inference Worker"]
```

Sources: [README.md:73-95](), [docker-compose.yaml](), [website/README.md:44-59](), [backend/README.md:9-17](), [inference/README.md:10-25]()

## File Structure and Dependencies

The following table outlines the key directories and their primary responsibilities:

| Directory | Purpose | Key Files | Dependencies |
|-----------|---------|-----------|-------------|
| `website/` | Web frontend for data collection and chat | `src/`, `public/`, `prisma/` | Next.js, React, NextAuth, Prisma |
| `backend/` | API for tasks, messages, and users | `main.py`, `api/`, `models/` | FastAPI, SQLAlchemy, PostgreSQL, Redis |
| `inference/` | Model serving for chat | `server/`, `worker/`, `safety/` | FastAPI, Redis, WebSockets |
| `oasst-shared/` | Common code and models | - | Used by all components |
| `scripts/` | Development and utility scripts | `backend-development/`, `frontend-development/` | - |
| `docker/` | Docker configuration | `Dockerfile.*` | - |
| `ansible/` | Deployment automation | - | Ansible |

Sources: [README.md](), [website/README.md](), [backend/README.md](), [inference/README.md](), [scripts/backend-development/README.md]()

## Data Flow

This diagram illustrates how data flows through the Open-Assistant system:

```mermaid
flowchart TD
    Users["Users/Contributors"] --> WebFrontend["Web Frontend"]
    
    subgraph "Data Collection Flow"
        WebFrontend --> |"Create Task"| BackendAPI["Backend API"]
        WebFrontend --> |"Evaluate Task"| BackendAPI
        WebFrontend --> |"Label Task"| BackendAPI
        BackendAPI --> |"Store"| DB[("PostgreSQL Database")]
        BackendAPI --> |"Export Dataset"| DataExport["Data Export"]
    end
    
    subgraph "Training Flow"
        DataExport --> |"Training Data"| ModelTraining["Model Training"]
        ModelTraining --> |"SFT/RM/RL"| TrainedModel[("Trained Models")]
    end
    
    subgraph "Inference Flow"
        Users --> |"Chat"| WebFrontend
        WebFrontend --> |"Chat Request"| InferenceAPI["Inference API"]
        InferenceAPI --> |"Queue Work"| Redis[("Redis Queue")]
        Redis --> |"Task Distribution"| Workers["Worker Nodes"]
        Workers --> |"Load"| TrainedModel
        Workers --> |"Response"| InferenceAPI
        InferenceAPI --> |"Chat Response"| WebFrontend
    end
```

Sources: [docker-compose.yaml](), [README.md:135-153](), [inference/README.md]()

## Docker Services Relationships

The following diagram shows how the various Docker services relate to each other:

```mermaid
flowchart TD
    subgraph "Docker Services"
        Web["web"]
        Backend["backend"]
        BackendWorker["backend-worker"]
        BackendWorkerBeat["backend-worker-beat"]
        DB["db"]
        WebDB["webdb"]
        Redis["redis"]
        MailDev["maildev"]
        InferenceServer["inference-server"]
        InferenceWorker["inference-worker"]
        InferenceDB["inference-db"]
        InferenceRedis["inference-redis"]
    end
    
    Web --> Backend
    Web --> WebDB
    Web --> InferenceServer
    Backend --> DB
    Backend --> Redis
    BackendWorker --> DB
    BackendWorker --> Redis
    BackendWorkerBeat --> DB
    BackendWorkerBeat --> Redis
    InferenceServer --> InferenceDB
    InferenceServer --> InferenceRedis
    InferenceWorker --> InferenceServer
```

Sources: [docker-compose.yaml]()

## Development Workflow

The repository is set up to support different development workflows:

1. **Backend Development**:
   ```bash
   docker compose --profile backend-dev up --build --attach-dependencies
   ./scripts/backend-development/run-local.sh
   ```

2. **Frontend Development**:
   ```bash
   docker compose --profile frontend-dev up --build --attach-dependencies
   cd website
   npm ci
   npm run dev
   ```

3. **Inference Development**:
   ```bash
   docker compose --profile inference build
   docker compose --profile inference up -d
   ```

Sources: [scripts/backend-development/README.md](), [website/README.md:43-59](), [inference/README.md:19-25]()

## External Services Integration

Open-Assistant integrates with several external services:

1. **HuggingFace API**: For toxicity classification and embedding computation
   - Implementation: [backend/oasst_backend/utils/hugging_face.py]()
   - Usage: [backend/oasst_backend/api/v1/hugging_face.py]()

2. **Email Service**: For user registration and authentication
   - Configuration: [docker-compose.yaml:78-90]() via MailDev for development

3. **OAuth Providers**: For authentication via third-party services
   - Configuration: [website/README.md:71-88]()

Sources: [backend/oasst_backend/utils/hugging_face.py](), [backend/oasst_backend/api/v1/hugging_face.py](), [docker-compose.yaml:78-90](), [website/README.md:71-88]()

---

# Page: System Components

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.vscode/extensions.json](.vscode/extensions.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [backend/README.md](backend/README.md)
- [backend/alembic/versions/2023_01_08_2200-bcc2fe18d214_messagetoxicity.py](backend/alembic/versions/2023_01_08_2200-bcc2fe18d214_messagetoxicity.py)
- [backend/alembic/versions/2023_01_10_1733-846cc08ac79f_add_enabled_deleted_notes_fields_to_user.py](backend/alembic/versions/2023_01_10_1733-846cc08ac79f_add_enabled_deleted_notes_fields_to_user.py)
- [backend/alembic/versions/2023_01_12_0119-befa42582ea4_remove_accepted_messages_from_message_.py](backend/alembic/versions/2023_01_12_0119-befa42582ea4_remove_accepted_messages_from_message_.py)
- [backend/alembic/versions/2023_02_01_1010-f60958968ff8_add_won_prompt_lottery_date_to_mts.py](backend/alembic/versions/2023_02_01_1010-f60958968ff8_add_won_prompt_lottery_date_to_mts.py)
- [backend/main.py](backend/main.py)
- [backend/oasst_backend/api/deps.py](backend/oasst_backend/api/deps.py)
- [backend/oasst_backend/api/v1/api.py](backend/oasst_backend/api/v1/api.py)
- [backend/oasst_backend/api/v1/frontend_messages.py](backend/oasst_backend/api/v1/frontend_messages.py)
- [backend/oasst_backend/api/v1/frontend_users.py](backend/oasst_backend/api/v1/frontend_users.py)
- [backend/oasst_backend/api/v1/hugging_face.py](backend/oasst_backend/api/v1/hugging_face.py)
- [backend/oasst_backend/api/v1/leaderboards.py](backend/oasst_backend/api/v1/leaderboards.py)
- [backend/oasst_backend/api/v1/messages.py](backend/oasst_backend/api/v1/messages.py)
- [backend/oasst_backend/api/v1/tasks.py](backend/oasst_backend/api/v1/tasks.py)
- [backend/oasst_backend/api/v1/users.py](backend/oasst_backend/api/v1/users.py)
- [backend/oasst_backend/api/v1/utils.py](backend/oasst_backend/api/v1/utils.py)
- [backend/oasst_backend/config.py](backend/oasst_backend/config.py)
- [backend/oasst_backend/database.py](backend/oasst_backend/database.py)
- [backend/oasst_backend/models/db_payload.py](backend/oasst_backend/models/db_payload.py)
- [backend/oasst_backend/models/message.py](backend/oasst_backend/models/message.py)
- [backend/oasst_backend/models/message_tree_state.py](backend/oasst_backend/models/message_tree_state.py)
- [backend/oasst_backend/models/user.py](backend/oasst_backend/models/user.py)
- [backend/oasst_backend/prompt_repository.py](backend/oasst_backend/prompt_repository.py)
- [backend/oasst_backend/task_repository.py](backend/oasst_backend/task_repository.py)
- [backend/oasst_backend/tree_manager.py](backend/oasst_backend/tree_manager.py)
- [backend/oasst_backend/user_repository.py](backend/oasst_backend/user_repository.py)
- [backend/oasst_backend/user_stats_repository.py](backend/oasst_backend/user_stats_repository.py)
- [backend/oasst_backend/utils/hugging_face.py](backend/oasst_backend/utils/hugging_face.py)
- [docker-compose.yaml](docker-compose.yaml)
- [docs/blog/2023-10-25-open-assistant-is-completed/index.mdx](docs/blog/2023-10-25-open-assistant-is-completed/index.mdx)
- [inference/README.md](inference/README.md)
- [inference/server/oasst_inference_server/chat_repository.py](inference/server/oasst_inference_server/chat_repository.py)
- [inference/server/oasst_inference_server/database.py](inference/server/oasst_inference_server/database.py)
- [inference/server/oasst_inference_server/models/chat.py](inference/server/oasst_inference_server/models/chat.py)
- [inference/server/oasst_inference_server/models/worker.py](inference/server/oasst_inference_server/models/worker.py)
- [inference/server/oasst_inference_server/routes/chats.py](inference/server/oasst_inference_server/routes/chats.py)
- [inference/server/oasst_inference_server/routes/workers.py](inference/server/oasst_inference_server/routes/workers.py)
- [inference/server/oasst_inference_server/schemas/chat.py](inference/server/oasst_inference_server/schemas/chat.py)
- [inference/server/oasst_inference_server/user_chat_repository.py](inference/server/oasst_inference_server/user_chat_repository.py)
- [inference/server/oasst_inference_server/worker_utils.py](inference/server/oasst_inference_server/worker_utils.py)
- [inference/tests/locust/locustfile.py](inference/tests/locust/locustfile.py)
- [inference/worker/__main__.py](inference/worker/__main__.py)
- [inference/worker/chat_chain.py](inference/worker/chat_chain.py)
- [inference/worker/chat_chain_prompts.py](inference/worker/chat_chain_prompts.py)
- [inference/worker/chat_chain_utils.py](inference/worker/chat_chain_utils.py)
- [inference/worker/requirements.txt](inference/worker/requirements.txt)
- [inference/worker/settings.py](inference/worker/settings.py)
- [inference/worker/utils.py](inference/worker/utils.py)
- [inference/worker/work.py](inference/worker/work.py)
- [inlang.config.js](inlang.config.js)
- [oasst-shared/oasst_shared/exceptions/oasst_api_error.py](oasst-shared/oasst_shared/exceptions/oasst_api_error.py)
- [oasst-shared/oasst_shared/model_configs.py](oasst-shared/oasst_shared/model_configs.py)
- [oasst-shared/oasst_shared/schemas/inference.py](oasst-shared/oasst_shared/schemas/inference.py)
- [oasst-shared/oasst_shared/schemas/protocol.py](oasst-shared/oasst_shared/schemas/protocol.py)
- [scripts/backend-development/README.md](scripts/backend-development/README.md)
- [scripts/backend-development/run-local.sh](scripts/backend-development/run-local.sh)
- [scripts/frontend-development/README.md](scripts/frontend-development/README.md)
- [website/README.md](website/README.md)

</details>



## Purpose and Scope

This document provides a technical overview of the core system components that make up the Open Assistant platform. It covers the main software subsystems, their interactions, and the key code entities responsible for system functionality. This page focuses on the high-level architecture and main components; for information about specific setup instructions, refer to the [Project Structure](#1.1) page, and for deployment details, see the [Deployment](#6) page.

## System Architecture Overview

```mermaid
graph TD
    User["Users/Contributors"] --> WebFrontend
    
    subgraph "Core Systems"
        WebFrontend["Web Frontend\nNextAuth + React"] --> |"API calls"| BackendAPI
        WebFrontend --> |"Chat requests"| InferenceAPI
        BackendAPI["Backend API\nFastAPI + PostgreSQL"] --> |"Data export"| ModelTraining
        InferenceAPI["Inference API\nFastAPI + Redis"] --> |"Work distribution"| Workers
        ModelTraining["Model Training\nSFT/RM/RL Pipelines"]
    end
    
    BackendAPI --> BackendDB[("PostgreSQL\nDatabase")]
    InferenceAPI --> RedisQueue[("Redis\nWork Queue")]
    InferenceAPI --> InferenceDB[("PostgreSQL\nInference Database")]
    
    Workers["Worker Nodes\nModel Inference"] --> Models[("Trained Models")]
    ModelTraining --> Models
```

Sources:
- [README.md:38-49]()
- [docker-compose.yaml:13-180]()

The Open Assistant platform consists of four major subsystems:

1. **Web Frontend**: NextJS/React application for user interface, data collection, and chat
2. **Backend API**: FastAPI application managing data, tasks, and message trees
3. **Inference System**: API server and workers that handle model inference for chat
4. **Model Training**: Pipelines for training models on collected data

## Backend System

The Backend System is the central data management component that handles user contributions, task distribution, message trees, and data preparation for model training.

### Key Backend Components

```mermaid
graph TD
    subgraph "Backend System Components"
        FastAPI["FastAPI App\n(main.py)"] --> TasksRouter["TasksRouter\n(/api/v1/tasks)"]
        FastAPI --> MessagesRouter["MessagesRouter\n(/api/v1/messages)"]
        FastAPI --> UsersRouter["UsersRouter\n(/api/v1/users)"]
        
        TasksRouter --> TreeManager["TreeManager\n(tree_manager.py)"]
        MessagesRouter --> TreeManager
        
        TreeManager --> PromptRepository["PromptRepository\n(prompt_repository.py)"]
        TreeManager --> UserRepository["UserRepository\n(user_repository.py)"]
        TreeManager --> TaskRepository["TaskRepository\n(task_repository.py)"]
        
        PromptRepository --> PostgreSQL[("PostgreSQL\nDatabase")]
        UserRepository --> PostgreSQL
        TaskRepository --> PostgreSQL
        
        CeleryWorker["Celery Worker\n(celery_worker.py)"] --> PostgreSQL
    end
```

Sources:
- [backend/main.py:35-306]()
- [backend/oasst_backend/tree_manager.py:152-178]()
- [backend/oasst_backend/prompt_repository.py:59-91]()
- [backend/oasst_backend/api/v1/tasks.py:20-98]()

### TreeManager

The `TreeManager` class (in [backend/oasst_backend/tree_manager.py:152-721]()) is the core component responsible for managing message trees (conversations). Its primary functions include:

1. Determining task availability for users
2. Assigning appropriate tasks based on user requests
3. Processing user interactions (messages, ratings, rankings, labels)
4. Managing the lifecycle of message trees through various states

The `TreeManager` uses several task types defined in [oasst-shared/oasst_shared/schemas/protocol.py:10-342]():

| Task Type | Purpose |
|-----------|---------|
| `InitialPromptTask` | Creating new conversation starters |
| `AssistantReplyTask` | Generating assistant responses |
| `PrompterReplyTask` | Generating human responses |
| `RankAssistantRepliesTask` | Ranking multiple assistant responses |
| `RankPrompterRepliesTask` | Ranking multiple prompter responses |
| `LabelInitialPromptTask` | Evaluating initial prompts |
| `LabelAssistantReplyTask` | Evaluating assistant replies |
| `LabelPrompterReplyTask` | Evaluating prompter replies |

Sources:
- [backend/oasst_backend/tree_manager.py:152-225]()
- [backend/oasst_backend/tree_manager.py:373-721]()
- [oasst-shared/oasst_shared/schemas/protocol.py:11-342]()

### Message Tree State Management

Message trees progress through different states during their lifecycle, managed by the `TreeManager`:

```mermaid
stateDiagram-v2
    [*] --> "INITIAL_PROMPT_REVIEW": New prompt created
    "INITIAL_PROMPT_REVIEW" --> "PROMPT_LOTTERY_WAITING": Prompt accepted
    "INITIAL_PROMPT_REVIEW" --> "ABORTED_LOW_GRADE": Prompt rejected
    "PROMPT_LOTTERY_WAITING" --> "GROWING": Prompt wins lottery
    "GROWING" --> "RANKING": Tree reaches goal size
    "GROWING" --> "HALTED_BY_MODERATOR": Moderation intervention
    "RANKING" --> "READY_FOR_SCORING": All nodes ranked
    "READY_FOR_SCORING" --> "READY_FOR_EXPORT": Scoring successful
    "READY_FOR_SCORING" --> "SCORING_FAILED": Scoring failed
    "BACKLOG_RANKING" --> "RANKING": Another tree terminates
```

Sources:
- [backend/oasst_backend/models/message_tree_state.py]()
- [backend/oasst_backend/tree_manager.py:745-913]()

### API Routes and Handlers

The Backend API exposes several key endpoints:

1. **Tasks API** (`/api/v1/tasks`):
   - `POST /`: Request a new task
   - `POST /availability`: Check task availability
   - `POST /{task_id}/ack`: Acknowledge a task
   - `POST /interaction`: Submit task interactions

2. **Messages API** (`/api/v1/messages`):
   - `GET /`: Query messages
   - `GET /{message_id}`: Get message details
   - `POST /{message_id}/emoji`: React to messages
   - `POST /{message_id}/tree/state`: Get message tree state

3. **Users API** (`/api/v1/users`):
   - `GET /by_username`: Query users by username
   - `GET /{user_id}`: Get user details
   - `PUT /{user_id}`: Update user information

Sources:
- [backend/oasst_backend/api/v1/tasks.py:20-198]()
- [backend/oasst_backend/api/v1/messages.py:20-337]()
- [backend/oasst_backend/api/v1/users.py:20-269]()

## Inference System

The Inference System handles the chat functionality, generating responses using the trained models.

### Inference Architecture

```mermaid
graph TD
    WebFrontend["Web Frontend\n(NextJS/React)"] --> |"Chat requests"| InferenceServer
    
    subgraph "Inference System Components"
        InferenceServer["InferenceServer\n(FastAPI)"] --> ChatRouter["ChatRouter\n(routes/chats.py)"]
        InferenceServer --> WorkerRouter["WorkerRouter\n(routes/workers.py)"]
        
        ChatRouter --> UserChatRepository["UserChatRepository\n(user_chat_repository.py)"]
        WorkerRouter --> WorkerUtils["WorkerUtils\n(worker_utils.py)"]
        
        UserChatRepository --> InferenceDB[("PostgreSQL\nInference Database")]
        WorkerUtils --> RedisQueue[("Redis\nWork Queue")]
        
        WorkerNodes["Worker Nodes\n(worker/__main__.py)"] <--> |"WebSocket"| WorkerRouter
        WorkerNodes --> WorkHandler["WorkHandler\n(work.py)"]
        WorkHandler --> ModelInterface["ModelInterface\n(interface.py)"]
    end
```

Sources:
- [inference/server/oasst_inference_server/routes/chats.py:15-317]()
- [inference/server/oasst_inference_server/routes/workers.py:88-312]()
- [inference/worker/__main__.py:24-134]()
- [inference/worker/work.py:98-227]()

### Chat Flow

The chat interaction flow involves several components working together:

```mermaid
sequenceDiagram
    participant User
    participant WebFrontend as "Web Frontend"
    participant InferenceServer as "Inference Server"
    participant Redis as "Redis Queue"
    participant Worker as "Worker Node"
    participant Model as "Model"

    User->>WebFrontend: Send message
    WebFrontend->>InferenceServer: POST /chats/{chat_id}/assistant_message
    InferenceServer->>InferenceServer: Create pending message (UserChatRepository)
    InferenceServer->>Redis: Enqueue work request
    InferenceServer->>WebFrontend: Return message ID
    WebFrontend->>InferenceServer: GET /chats/{chat_id}/messages/{message_id}/events
    
    Worker->>Redis: Poll for work
    Redis->>Worker: Return work request
    Worker->>Model: Generate response
    
    loop For each token
        Model->>Worker: Generate token
        Worker->>InferenceServer: Send token via WebSocket
        InferenceServer->>WebFrontend: Stream token via SSE
        WebFrontend->>User: Display token
    end
    
    Worker->>InferenceServer: Send completed response
    InferenceServer->>InferenceServer: Update message state
    InferenceServer->>WebFrontend: Send completion event
    WebFrontend->>User: Display completed message
```

Sources:
- [inference/server/oasst_inference_server/routes/chats.py:120-179]()
- [inference/server/oasst_inference_server/routes/chats.py:193-301]()
- [inference/worker/work.py:98-227]()

### Worker System

Workers connect to the Inference Server via WebSockets and process work requests using the following flow:

1. Worker connects to server and sends configuration information
2. Server authenticates the worker and starts sending work requests 
3. Worker processes requests using language models and streams responses
4. Server manages message state and sends updates to the frontend

The worker's main processing happens in [inference/worker/work.py:98-227]() with these steps:
- Prepares the prompt based on the conversation history
- Applies safety filters if enabled
- Handles plugins if specified
- Generates the response using the language model
- Streams tokens back to the inference server

Sources:
- [inference/worker/__main__.py:24-134]()
- [inference/worker/work.py:24-227]()
- [inference/server/oasst_inference_server/routes/workers.py:88-312]()

### Work Parameters and Sampling

Work requests include parameters that control the model's response generation:

```typescript
class WorkParameters {
    model_config: ModelConfig     // Configuration for the model
    sampling_parameters: {        // Controls text generation
        temperature: number       // Higher = more random
        top_k: number             // Limits vocabulary to top K tokens
        top_p: number             // Nucleus sampling threshold
        repetition_penalty: number // Penalizes repeated tokens
        max_new_tokens: number    // Maximum response length
    }
    system_prompt: string         // System instructions for the model
    user_profile: string          // Optional user profile information
    plugins: PluginEntry[]        // Optional plugins (like search, tools)
}
```

Sources:
- [oasst-shared/oasst_shared/schemas/inference.py:196-215]()
- [inference/worker/work.py:24-71]()

## Data Model

### Backend Data Model

The backend uses PostgreSQL with these key entities:

```mermaid
erDiagram
    User ||--o{ Message : "creates"
    Message ||--o{ Message : "parent_child"
    Message ||--|{ MessageTreeState : "root_message"
    Message ||--o{ MessageReaction : "receives"
    Message ||--o{ TextLabels : "labeled_with"
    Task ||--o{ Message : "creates"
    Task ||--o{ MessageReaction : "creates"
    ApiClient ||--o{ User : "registers"
    
    User {
        UUID id PK
        UUID api_client_id FK
        string username
        string auth_method
        string display_name
        boolean enabled
        boolean show_on_leaderboard
        datetime created_date
    }
    
    Message {
        UUID id PK
        UUID parent_id FK
        UUID message_tree_id FK
        UUID user_id FK
        string role
        text payload
        string lang
        int depth
        int review_count
        boolean review_result
        boolean deleted
    }
    
    MessageTreeState {
        UUID message_tree_id PK
        string state
        boolean active
        int goal_tree_size
        string lang
    }
    
    Task {
        UUID id PK
        UUID parent_message_id FK
        UUID message_tree_id FK
        UUID user_id FK
        JSON payload
        boolean done
        boolean ack
        datetime expiry_date
    }
```

Sources:
- [backend/oasst_backend/models/message.py:18-137]()
- [backend/oasst_backend/models/user.py]()
- [backend/oasst_backend/models/message_tree_state.py]()

### Inference Data Model

The inference system has its own database with these entities:

```mermaid
erDiagram
    DbUser ||--o{ DbChat : "owns"
    DbChat ||--o{ DbMessage : "contains"
    DbMessage ||--o{ DbReport : "receives"
    DbMessage ||--o{ DbMessageEval : "evaluated_in"
    
    DbUser {
        string id PK
        string display_name
        string auth_method
    }
    
    DbChat {
        string id PK
        string user_id FK
        string title
        boolean hidden
        boolean allow_data_use
        datetime created_at
        datetime modified_at
    }
    
    DbMessage {
        string id PK
        string chat_id FK
        string parent_id FK
        string role
        text content
        string state
        int score
        JSON work_parameters
    }
```

Sources:
- [inference/server/oasst_inference_server/models/chat.py]()
- [inference/server/oasst_inference_server/user_chat_repository.py:11-326]()

## Configuration Management

The system uses multiple configuration files and environment variables:

### Backend Configuration

The backend configuration ([backend/oasst_backend/config.py:8-287]()) includes:

- `TreeManagerConfiguration`: Controls message tree management
  - `max_active_trees`: Maximum active conversations
  - `goal_tree_size`: Target number of messages per tree
  - `num_reviews_initial_prompt`: Reviews needed for prompts
  - `acceptance_threshold_initial_prompt`: Score threshold for acceptance

- `Settings`: General backend configuration
  - Database connection details
  - Authentication settings
  - Rate limiting parameters

Sources:
- [backend/oasst_backend/config.py:8-156]()
- [backend/oasst_backend/config.py:159-287]()

### Inference Configuration

The inference system has separate configurations:

1. **Inference Server**: 
   - Database connections
   - Redis settings 
   - Authentication parameters
   - Chat limits and safety settings

2. **Worker Configuration**:
   - Model settings
   - Connection parameters
   - Prompt formatting options

Sources:
- [inference/server/oasst_inference_server/settings.py]()
- [inference/worker/settings.py:1-14]()

## Docker Deployment Architecture

The system is deployed using Docker Compose with these services:

```mermaid
graph TD
    subgraph "Docker Compose Services"
        DB["db\nPostgreSQL for Backend"]
        Redis["redis\nCaching & Rate Limiting"]
        WebDB["webdb\nPostgreSQL for Web Auth"]
        Backend["backend\nFastAPI Application"]
        BackendWorker["backend-worker\nCelery Worker"]
        BackendWorkerBeat["backend-worker-beat\nCelery Scheduler"]
        Web["web\nNextJS Frontend"]
        InferenceDB["inference-db\nPostgreSQL for Inference"]
        InferenceRedis["inference-redis\nRedis for Inference"]
        InferenceServer["inference-server\nFastAPI Inference API"]
        InferenceWorker["inference-worker\nModel Worker"]
    end
    
    Backend --> DB
    Backend --> Redis
    BackendWorker --> DB
    BackendWorker --> Redis
    BackendWorkerBeat --> Redis
    Web --> WebDB
    Web --> Backend
    Web --> InferenceServer
    InferenceServer --> InferenceDB
    InferenceServer --> InferenceRedis
    InferenceWorker --> InferenceServer
```

Sources:
- [docker-compose.yaml:13-267]()

## System Environment Requirements

The platform is deployed with the following requirements:

1. **Backend**:
   - Python 3.10+
   - PostgreSQL database
   - Redis for caching and queues

2. **Frontend**:
   - Node.js
   - PostgreSQL database for auth

3. **Inference**:
   - CUDA-capable GPU for optimal performance
   - PostgreSQL database
   - Redis for work queue

Sources:
- [backend/README.md:16-28]()
- [website/README.md:34-59]()
- [inference/worker/requirements.txt:1-13]()

---

# Page: Web Frontend

# Web Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/.env](website/.env)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/public/images/logos/redmond_logo.jpg](website/public/images/logos/redmond_logo.jpg)
- [website/public/locales/en/common.json](website/public/locales/en/common.json)
- [website/src/components/Chat/InferencePoweredBy.tsx](website/src/components/Chat/InferencePoweredBy.tsx)
- [website/src/components/CloudflareCaptcha.tsx](website/src/components/CloudflareCaptcha.tsx)
- [website/src/components/Dashboard/SlimFooter.tsx](website/src/components/Dashboard/SlimFooter.tsx)
- [website/src/components/Footer.tsx](website/src/components/Footer.tsx)
- [website/src/components/Header/Header.tsx](website/src/components/Header/Header.tsx)
- [website/src/components/Header/UserMenu.tsx](website/src/components/Header/UserMenu.tsx)
- [website/src/components/Layout.tsx](website/src/components/Layout.tsx)
- [website/src/components/SideMenu.tsx](website/src/components/SideMenu.tsx)
- [website/src/components/SideMenuLayout.tsx](website/src/components/SideMenuLayout.tsx)
- [website/src/components/TeamMember.tsx](website/src/components/TeamMember.tsx)
- [website/src/components/UserDisplayNameCell.tsx](website/src/components/UserDisplayNameCell.tsx)
- [website/src/data/team.json](website/src/data/team.json)
- [website/src/lib/captcha.ts](website/src/lib/captcha.ts)
- [website/src/middleware.ts](website/src/middleware.ts)
- [website/src/pages/_app.tsx](website/src/pages/_app.tsx)
- [website/src/pages/api/auth/[...nextauth].ts](website/src/pages/api/auth/[...nextauth].ts)
- [website/src/pages/auth/signin.tsx](website/src/pages/auth/signin.tsx)
- [website/src/pages/chat/[id].tsx](website/src/pages/chat/[id].tsx)
- [website/src/pages/contributors.tsx](website/src/pages/contributors.tsx)
- [website/src/pages/dashboard.tsx](website/src/pages/dashboard.tsx)
- [website/src/pages/index.tsx](website/src/pages/index.tsx)
- [website/src/pages/team.tsx](website/src/pages/team.tsx)
- [website/src/styles/Theme/index.ts](website/src/styles/Theme/index.ts)
- [website/src/types/Providers.ts](website/src/types/Providers.ts)

</details>



The Web Frontend is the user-facing part of Open Assistant, providing interfaces for users to interact with the assistant, contribute training data through tasks, and manage their accounts. It's built using Next.js, React, and Chakra UI, with additional libraries for authentication, data fetching, and internationalization.

For information about the backend services that the frontend communicates with, see the [Backend API](#3) and [Inference System](#4) documentation pages.

## Architecture Overview

The Web Frontend is a Next.js application that communicates with two main backend services: the Backend API for user management, tasks, and message data, and the Inference API for chat functionality with the assistant.

```mermaid
graph TD
    subgraph "Web Frontend"
        NextApp["Next.js Application"] --> Pages["Pages"]
        NextApp --> Components["Components"]
        NextApp --> LayoutSystem["Layout System"]
        NextApp --> NextAuth["Authentication (NextAuth)"]
        NextApp --> APIClients["API Clients"]
        
        Pages --> Landing["/"]
        Pages --> Dashboard["/dashboard"]
        Pages --> Chat["/chat"]
        Pages --> Auth["/auth/*"]
        Pages --> Tasks["/tasks/*"]
        Pages --> Admin["/admin/*"]
        
        Components --> Header["Header"]
        Components --> SideMenu["SideMenu"]
        Components --> UserMenu["UserMenu"]
        Components --> TaskComponents["Task Components"]
        Components --> ChatComponents["Chat Components"]
        
        LayoutSystem --> DefaultLayout["DefaultLayout"]
        LayoutSystem --> DashboardLayout["DashboardLayout"]
        LayoutSystem --> AdminLayout["AdminLayout"]
        LayoutSystem --> ChatLayout["ChatLayout"]
        
        NextAuth --> EmailAuth["Email Auth"]
        NextAuth --> DiscordAuth["Discord Auth"]
        NextAuth --> GoogleAuth["Google Auth"]
    end
    
    APIClients --> |"HTTP Requests"| BackendAPI["Backend API"]
    APIClients --> |"WebSocket/SSE"| InferenceAPI["Inference API"]
    
    BackendAPI --> DB[(PostgreSQL)]
    InferenceAPI --> WorkerNodes["Worker Nodes"]
```

Sources:
- [website/src/pages/_app.tsx:30-61]()
- [website/package.json:31-90]()
- [website/src/middleware.ts:1-21]()

## Key Components and Pages

### Page Structure

The application consists of several key page types organized in a hierarchical structure:

| Page Type | Route | Purpose | Layout Used |
|-----------|-------|---------|------------|
| Landing | `/` | Introduction for new users | DefaultLayout |
| Dashboard | `/dashboard` | Main hub for authenticated users | DashboardLayout |
| Chat | `/chat`, `/chat/:id` | Assistant interaction | ChatLayout |
| Auth | `/auth/signin`, `/auth/verify` | User authentication | AuthLayout |
| Tasks | `/tasks/*` | Data contribution workflows | DashboardLayout |
| Admin | `/admin/*` | Administrative tools | AdminLayout |

Sources:
- [website/src/pages/index.tsx:13-42]()
- [website/src/pages/dashboard.tsx:19-93]()
- [website/src/pages/chat/[id].tsx:13-38]()
- [website/src/pages/auth/signin.tsx:64-144]()
- [website/src/middleware.ts:6-21]()

### Component Breakdown

```mermaid
graph TD
    subgraph "Key Components"
        Header["Header Component"] --> Logo["Logo"]
        Header --> NavLinks["Navigation Links"]
        Header --> UserMenu["UserMenu"]
        Header --> LanguageSelector["LanguageSelector"]
        Header --> ColorModeToggler["ColorModeToggler"]
        
        UserMenu --> Avatar["User Avatar"]
        UserMenu --> DisplayName["Display Name"]
        UserMenu --> RoleBadge["Role Badge"]
        UserMenu --> MenuOptions["Menu Options"]
        
        SideMenu["SideMenu Component"] --> MenuItems["Menu Items"]
        SideMenu --> ActiveIndicator["Active Route Indicator"]
        
        Dashboard["Dashboard Component"] --> WelcomeCard["WelcomeCard"]
        Dashboard --> TaskOption["TaskOption"]
        Dashboard --> XPBar["XPBar"]
        Dashboard --> LeaderboardWidget["LeaderboardWidget"]
        
        ChatSection["ChatSection Component"] --> ModelSelector["Model Selector"]
        ChatSection --> MessageList["Message List"]
        ChatSection --> MessageInput["Message Input"]
    end
```

Sources:
- [website/src/components/Header/Header.tsx:40-118]()
- [website/src/components/Header/UserMenu.tsx:30-118]()
- [website/src/components/SideMenu.tsx:27-101]()
- [website/src/pages/dashboard.tsx:66-92]()

## Authentication System

The authentication system is built using NextAuth.js with multiple providers and role-based access control.

```mermaid
flowchart TD
    User["User"] --> |"Access protected route"| NextMiddleware["Next.js Middleware"]
    NextMiddleware --> |"Redirect if not authenticated"| SignInPage["/auth/signin"]
    
    SignInPage --> |"Email"| EmailAuth["Email Provider"]
    SignInPage --> |"Discord"| DiscordAuth["Discord OAuth"]
    SignInPage --> |"Google"| GoogleAuth["Google OAuth"]
    SignInPage --> |"Debug (dev only)"| DebugAuth["Debug Provider"]
    
    EmailAuth --> |"Send magic link"| UserEmail["User's Email"]
    UserEmail --> |"Click link"| AuthCallback["Auth Callback"]
    DiscordAuth --> AuthCallback
    GoogleAuth --> AuthCallback
    DebugAuth --> AuthCallback
    
    AuthCallback --> NextAuth["NextAuth.js"]
    NextAuth --> |"Create/Update"| JWT["JWT Token"]
    NextAuth --> |"Create/Update"| Session["User Session"]
    NextAuth --> |"Store"| PrismaAdapter["Prisma Adapter"]
    
    PrismaAdapter --> PostgreSQL[(PostgreSQL)]
    
    JWT --> |"Include role"| FrontendUser["Frontend User"]
    Session --> |"Upsert"| BackendUser["Backend User"]
    
    Session --> ProtectedPage["Protected Page"]
```

The authentication flow includes:
1. User attempts to access a protected route
2. Middleware checks authentication status
3. If not authenticated, user is redirected to sign-in page
4. User selects an authentication provider
5. After successful authentication, user is redirected to the original page
6. User information, including role, is stored in the JWT and session

The system supports three main roles:
- Admin: Full access to all features and admin tools
- Moderator: Access to moderation tools
- General User: Standard access to dashboard and chat

Sources:
- [website/src/pages/api/auth/[...nextauth].ts:17-246]()
- [website/src/pages/auth/signin.tsx:64-144]()
- [website/src/middleware.ts:1-21]()

## Layout System

The frontend uses a flexible layout system with several layout components that provide consistent structure and navigation across different sections of the application.

```mermaid
graph TD
    App["_app.tsx"] --> |"getLayout || DefaultLayout"| PageLayout["Page Layout"]
    
    subgraph "Layout Components"
        DefaultLayout["DefaultLayout"] --> HeaderLayout["HeaderLayout"]
        DefaultLayout --> Content1["Content"]
        DefaultLayout --> Footer["Footer"]
        
        DashboardLayout["DashboardLayout"] --> HeaderLayout
        DashboardLayout --> ToSWrapper["ToSWrapper"]
        DashboardLayout --> SideMenuLayout["SideMenuLayout"]
        DashboardLayout --> Content2["Content"]
        DashboardLayout --> SlimFooter["SlimFooter"]
        
        AdminLayout["AdminLayout"] --> HeaderLayout
        AdminLayout --> AdminSideMenu["SideMenuLayout with Admin Items"]
        AdminLayout --> Content3["Content"]
        
        ChatLayout["ChatLayout"] --> |"Reference"| HeaderLayout
        ChatLayout --> ChatSideMenu["SideMenu with Chat Items"]
        ChatLayout --> Content4["Content"]
    end
```

Each page component can specify its layout using the `getLayout` property:

```typescript
// Example usage of the layout system
SomePage.getLayout = DashboardLayout;
export default SomePage;
```

The layout system provides:
- Consistent header/footer across the application
- Section-specific navigation via the side menu
- Terms of Service acceptance enforcement for authenticated users
- Appropriate spacing and container widths

Sources:
- [website/src/components/Layout.tsx:17-74]()
- [website/src/pages/_app.tsx:30-61]()
- [website/src/components/SideMenuLayout.tsx:6-34]()
- [website/src/pages/dashboard.tsx:95]()
- [website/src/pages/chat/[id].tsx:38]()

## User Experience Flows

### Authentication Flow

The authentication flow uses NextAuth with multiple providers:

1. User clicks "Sign In" in the header
2. User is presented with provider options (Email, Discord, Google)
3. Based on the chosen provider:
   - Email: User enters email, receives magic link, clicks link to authenticate
   - Discord/Google: User is redirected to OAuth flow, grants permissions
4. After successful authentication, user is redirected to the dashboard

```mermaid
sequenceDiagram
    participant User
    participant Frontend as Web Frontend
    participant NextAuth as NextAuth.js
    participant Provider as Auth Provider
    participant Backend as Backend API

    User->>Frontend: Click "Sign In"
    Frontend->>User: Show provider options
    
    alt Email Provider
        User->>Frontend: Enter email
        Frontend->>NextAuth: Submit email
        NextAuth->>User: Send magic link email
        User->>NextAuth: Click magic link
    else OAuth Provider (Discord/Google)
        User->>Frontend: Select provider
        Frontend->>Provider: Redirect to OAuth
        User->>Provider: Grant permissions
        Provider->>NextAuth: Return auth token
    end
    
    NextAuth->>Backend: Create/update user
    NextAuth->>Frontend: Create session
    Frontend->>User: Redirect to dashboard
```

Sources:
- [website/src/pages/auth/signin.tsx:64-144]()
- [website/src/pages/api/auth/[...nextauth].ts:108-246]()
- [website/src/components/Header/Header.tsx:17-32]()

### Dashboard and Task Flow

The dashboard serves as the central hub for authenticated users, providing access to tasks, stats, and the chat interface.

```mermaid
flowchart TD
    Dashboard["/dashboard"] --> WelcomeCard["Welcome Card"]
    Dashboard --> ChatOption["Chat Option"]
    Dashboard --> TaskOptions["Task Options"]
    Dashboard --> XPBar["XP Bar"]
    Dashboard --> Leaderboard["Leaderboard Widget"]
    
    ChatOption --> |"Click"| ChatInterface["/chat"]
    
    TaskOptions --> TaskTypes["Available Task Types"]
    TaskTypes --> |"Select"| TaskPage["/tasks/[type]"]
    
    TaskPage --> |"Complete"| SubmitTask["Submit Task"]
    SubmitTask --> |"Update"| XPBar
    SubmitTask --> |"Update"| Leaderboard
```

Sources:
- [website/src/pages/dashboard.tsx:66-92]()

## Styling and Theme

The frontend uses Chakra UI for component styling with a custom theme configuration:

```mermaid
graph TD
    subgraph "Theme System"
        Theme["theme.ts"] --> ColorModes["Color Modes"]
        Theme --> Components["Component Styles"]
        Theme --> Typography["Typography"]
        Theme --> Breakpoints["Responsive Breakpoints"]
        
        ColorModes --> LightMode["Light Mode Colors"]
        ColorModes --> DarkMode["Dark Mode Colors"]
        
        Components --> BadgeTheme["Badge Theme"]
        Components --> CardTheme["Card Theme"]
        Components --> TableTheme["Table Theme"]
        Components --> ContainerTheme["Container Theme"]
    end
    
    ChakraProvider["ChakraProvider"] --> |"Uses"| Theme
    App["_app.tsx"] --> |"Uses"| ChakraProvider
```

The styling system provides:
- Light and dark mode support with a toggle in the header
- Responsive design using Chakra UI's breakpoint system
- Consistent styling through component themes
- Markdown rendering for content with syntax highlighting

Sources:
- [website/src/styles/Theme/index.ts:1-93]()
- [website/src/pages/_app.tsx:41-57]()
- [website/src/components/Header/Header.tsx:113]()

## Internationalization

The application uses `next-i18next` for internationalization, supporting multiple languages:

```mermaid
graph TD
    subgraph "Internationalization System"
        TranslationFiles["Translation Files"] --> EnglishTranslations["English (Default)"]
        TranslationFiles --> OtherLanguages["Other Languages"]
        
        NextI18next["next-i18next"] --> |"Loads"| TranslationFiles
        NextI18next --> |"Provides"| I18nextProvider["I18nextProvider"]
        
        App["_app.tsx"] --> |"Uses"| AppWithTranslation["appWithTranslation"]
        AppWithTranslation --> |"Uses"| NextI18next
        
        Components["Components"] --> |"Use"| UseTranslation["useTranslation() Hook"]
        UseTranslation --> |"Gets"| Translations["Translations"]
    end
    
    LanguageSelector["LanguageSelector Component"] --> |"Changes"| CurrentLocale["Current Locale"]
    CurrentLocale --> |"Updates"| Translations
```

Translation files are organized by namespaces (common, chat, dashboard) and stored in JSON format in the `public/locales/` directory.

Sources:
- [website/public/locales/en/common.json:1-70]()
- [website/src/pages/_app.tsx:34-63]()
- [website/src/components/Header/Header.tsx:41-42]()

## Data Fetching and API Integration

The frontend uses SWR (Stale-While-Revalidate) for data fetching and caching:

```mermaid
sequenceDiagram
    participant Component as React Component
    participant SWR as SWR Cache
    participant APIClient as API Client
    participant Backend as Backend Service

    Component->>SWR: useSWR('/api/endpoint', get)
    SWR->>Component: Return cached data (if available)
    SWR->>APIClient: Fetch fresh data
    APIClient->>Backend: HTTP Request
    Backend->>APIClient: JSON Response
    APIClient->>SWR: Update cache
    SWR->>Component: Update with fresh data
```

The frontend communicates with two main backend services:
1. Backend API: For user management, tasks, and message data
2. Inference API: For chat functionality with the assistant

For real-time chat interaction, the frontend uses WebSockets or Server-Sent Events (SSE) to stream assistant responses.

Sources:
- [website/src/pages/dashboard.tsx:24-26]()
- [website/src/pages/chat/[id].tsx:17-22]()
- [website/src/lib/api.ts:reference]()
- [website/src/pages/_app.tsx:25-28]()

## Conclusion

The Web Frontend of Open Assistant provides a user-friendly interface for interacting with the assistant, contributing data through tasks, and participating in the community. Its modular architecture, with separate components for different features and a flexible layout system, allows for maintainability and extensibility as the project evolves.

The frontend is built with modern web technologies, including Next.js, React, and Chakra UI, and incorporates best practices for authentication, data fetching, internationalization, and responsive design.

Sources:
- [website/package.json:31-90]()
- [website/src/pages/_app.tsx:30-61]()

---

# Page: Authentication and User Management

# Authentication and User Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/.env](website/.env)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/src/components/CloudflareCaptcha.tsx](website/src/components/CloudflareCaptcha.tsx)
- [website/src/components/Header/Header.tsx](website/src/components/Header/Header.tsx)
- [website/src/components/Header/UserMenu.tsx](website/src/components/Header/UserMenu.tsx)
- [website/src/components/Layout.tsx](website/src/components/Layout.tsx)
- [website/src/components/RoleSelect.tsx](website/src/components/RoleSelect.tsx)
- [website/src/components/SideMenu.tsx](website/src/components/SideMenu.tsx)
- [website/src/components/SideMenuLayout.tsx](website/src/components/SideMenuLayout.tsx)
- [website/src/lib/auth.ts](website/src/lib/auth.ts)
- [website/src/lib/captcha.ts](website/src/lib/captcha.ts)
- [website/src/middleware.ts](website/src/middleware.ts)
- [website/src/pages/_app.tsx](website/src/pages/_app.tsx)
- [website/src/pages/admin/index.tsx](website/src/pages/admin/index.tsx)
- [website/src/pages/admin/manage_user/[id].tsx](website/src/pages/admin/manage_user/[id].tsx)
- [website/src/pages/api/admin/status.ts](website/src/pages/api/admin/status.ts)
- [website/src/pages/api/admin/update_user.ts](website/src/pages/api/admin/update_user.ts)
- [website/src/pages/api/admin/users.ts](website/src/pages/api/admin/users.ts)
- [website/src/pages/api/auth/[...nextauth].ts](website/src/pages/api/auth/[...nextauth].ts)
- [website/src/pages/auth/signin.tsx](website/src/pages/auth/signin.tsx)
- [website/src/pages/chat/[id].tsx](website/src/pages/chat/[id].tsx)
- [website/src/pages/contributors.tsx](website/src/pages/contributors.tsx)
- [website/src/pages/dashboard.tsx](website/src/pages/dashboard.tsx)
- [website/src/pages/index.tsx](website/src/pages/index.tsx)
- [website/src/styles/Theme/index.ts](website/src/styles/Theme/index.ts)

</details>



This document provides an overview of the authentication system and user management capabilities in Open Assistant. It covers the authentication providers, user roles, authentication flow, and admin user management interfaces. For information about the chat interface that authenticated users interact with, see [Chat Interface](#2.2).

## Authentication Architecture

Open Assistant uses NextAuth.js for authentication, which provides a flexible framework for multiple authentication methods while maintaining a consistent user experience. The system is primarily configured in the Next.js API route for authentication.

```mermaid
graph TD
    User["User"] --> |"Accesses"| Frontend["Web Frontend"]
    Frontend --> |"Auth requests"| NextAuth["NextAuth.js"]
    
    subgraph "Authentication Providers"
        NextAuth --> |"Email sign-in"| EmailProvider["Email Provider"]
        NextAuth --> |"OAuth"| DiscordProvider["Discord OAuth"]
        NextAuth --> |"OAuth"| GoogleProvider["Google OAuth"]
        NextAuth --> |"Debug"| DebugProvider["Debug Provider<br>(Development only)"]
    end
    
    EmailProvider --> |"Sends magic link"| UserEmail["User Email"]
    DiscordProvider --> |"Authenticate with"| DiscordAPI["Discord API"]
    GoogleProvider --> |"Authenticate with"| GoogleAPI["Google API"]
    
    NextAuth --> |"Creates/updates"| UserRecord["User Record"]
    UserRecord --> |"Stored in"| Database[(PostgreSQL via<br>PrismaAdapter)]
    NextAuth --> |"Creates"| Session["User Session<br>(JWT Strategy)"]
    Session --> |"Contains"| UserInfo["User ID, Name, Role,<br>ToS Acceptance Date"]
    
    Frontend --> |"Protected routes"| Middleware["Auth Middleware"]
    Middleware --> |"Verifies"| Session
```

Sources: [website/src/pages/api/auth/[...nextauth].ts:1-256](), [website/src/middleware.ts:1-22]()

### Authentication Providers

Open Assistant supports multiple authentication methods configured in the NextAuth setup:

1. **Email Authentication**: Magic link authentication where users receive a login link via email
2. **Discord OAuth**: Authentication using Discord accounts
3. **Google OAuth**: Authentication using Google accounts
4. **Debug Credentials**: A development-only authentication method for testing

Each provider is conditionally registered based on environment configuration:

| Provider | Environment Variable | Purpose |
|----------|---------------------|---------|
| Email | `EMAIL_SERVER_HOST`, `EMAIL_SERVER_PORT`, etc. | Email magic link authentication |
| Discord | `DISCORD_CLIENT_ID`, `DISCORD_CLIENT_SECRET` | Discord OAuth integration |
| Google | `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` | Google OAuth integration |
| Debug | `DEBUG_LOGIN` or development mode | Local development testing |

Sources: [website/src/pages/api/auth/[...nextauth].ts:17-87](), [website/.env:1-29]()

### Session Management

Open Assistant uses JWT-based sessions with a custom session structure that includes:

- User ID, name, and image
- User role
- ToS acceptance date
- Inference authentication status

The session information is used throughout the application to control access to features and display appropriate UI elements.

```mermaid
sequenceDiagram
    participant User
    participant Frontend as Web Frontend
    participant NextAuth
    participant Provider as Auth Provider
    participant Prisma as Database (Prisma)
    participant Backend as Backend API
    
    User->>Frontend: Access protected route
    Frontend->>NextAuth: Check session
    
    alt No valid session
        NextAuth-->>Frontend: No valid session
        Frontend-->>User: Redirect to sign-in page
        User->>Frontend: Select authentication provider
        Frontend->>NextAuth: Initiate authentication
        NextAuth->>Provider: Redirect to provider
        Provider-->>User: Authentication UI
        User->>Provider: Provide credentials
        Provider-->>NextAuth: Authentication callback
        NextAuth->>Prisma: Create/update user record
        NextAuth->>Backend: Sync user with backend (upsert_frontend_user)
        NextAuth->>Prisma: Store session data
        NextAuth-->>Frontend: Set session cookie
        Frontend-->>User: Redirect to original route
    else Valid session
        NextAuth-->>Frontend: Return session data
        Frontend->>Frontend: Check role permissions
        Frontend-->>User: Show protected content
    end
```

Sources: [website/src/pages/api/auth/[...nextauth].ts:108-135](), [website/src/pages/api/auth/[...nextauth].ts:172-246]()

## User Roles and Permissions

Open Assistant implements a role-based access control system with the following roles:

| Role | Description | Access Level |
|------|-------------|--------------|
| `admin` | Full administrative access | All features including user management |
| `moderator` | Content moderation capabilities | Moderation tools and some admin features |
| `general` | Standard user | Regular user features |
| `banned` | Restricted access | No access to application features |

```mermaid
graph TD
    User["User Record"] --> |"Has"| Role["User Role"]
    
    Role --> |"Can be"| AdminRole["admin"]
    Role --> |"Can be"| ModeratorRole["moderator"]
    Role --> |"Can be"| GeneralRole["general (default)"]
    Role --> |"Can be"| BannedRole["banned"]
    
    subgraph "Role Assignment"
        SignIn["Sign-In Event"] --> |"Check if in"| EnvAdmin["ADMIN_USERS env var"]
        SignIn --> |"Check if in"| EnvModerator["MODERATOR_USERS env var"] 
        EnvAdmin --> |"If match"| AssignAdmin["Assign admin role"]
        EnvModerator --> |"If match"| AssignModerator["Assign moderator role"]
    end
    
    subgraph "Protected Resources"
        AdminRole --> |"Access"| AdminPages["/admin/* routes"]
        ModeratorRole --> |"Access"| ModPages["Moderation tools"]
        GeneralRole --> |"Access"| UserFeatures["User features"]
        BannedRole --> |"Blocked from"| AllFeatures["All features"]
    end
```

Sources: [website/src/pages/api/auth/[...nextauth].ts:89-106](), [website/src/pages/api/auth/[...nextauth].ts:154-168](), [website/src/components/RoleSelect.tsx:1-32]()

### Role Assignment

User roles are assigned through two mechanisms:

1. **Environment Configuration**: Admin and moderator users are defined in environment variables
   ```
   ADMIN_USERS = "credentials:admin,discord:root,email:admin@example.com"
   MODERATOR_USERS = "credentials:mod,discord:mod,email:mod@example.com"
   ```

2. **Admin Interface**: Administrators can change user roles through the admin interface

When a user signs in, the system checks if their provider ID matches any entries in these environment variables and assigns the appropriate role.

Sources: [website/.env:1-2](), [website/src/pages/api/auth/[...nextauth].ts:89-106](), [website/src/pages/api/auth/[...nextauth].ts:154-168]()

### Protected Routes

Routes requiring authentication are protected by Next.js middleware. The following routes require authentication:

- `/dashboard` - User dashboard
- `/chat` and `/chat/*` - Chat interfaces
- `/account/*` - User account settings
- `/admin/*` - Admin interfaces
- Various task and contribution routes

Sources: [website/src/middleware.ts:1-22]()

## User Interface Components

### Sign-in Page

The sign-in page presents authentication options to users. It dynamically renders available authentication providers based on the environment configuration.

```mermaid
graph TD
    SignInPage["SignIn Component<br>(auth/signin.tsx)"] --> |"Email Auth"| EmailSignInForm["EmailSignInForm"]
    SignInPage --> |"OAuth Buttons"| DiscordButton["Discord Sign-in Button"]
    SignInPage --> |"OAuth Buttons"| GoogleButton["Google Sign-in Button"]
    SignInPage --> |"For development"| DebugSigninForm["Debug Sign-in Form"]
    
    EmailSignInForm --> |"If enabled"| CloudFlareCaptcha["Cloudflare Turnstile Captcha"]
    EmailSignInForm --> |"Submit"| NextAuth["NextAuth API"]
    DiscordButton --> |"Click"| NextAuth
    GoogleButton --> |"Click"| NextAuth
    DebugSigninForm --> |"Submit"| NextAuth
    
    NextAuth --> |"Success"| RedirectToChat["Redirect to /chat"]
```

Sources: [website/src/pages/auth/signin.tsx:1-275](), [website/src/components/CloudflareCaptcha.tsx:1-30]()

### User Menu

The user menu displays user information and provides navigation options for authenticated users. It shows different options based on the user's role.

```mermaid
graph TD
    UserMenu["UserMenu Component"] --> |"If authenticated"| MenuButton["Menu Button with Avatar"]
    MenuButton --> |"Click"| MenuList["Menu List"]
    
    MenuList --> UserInfo["User Name & Role Badge"]
    MenuList --> UserScore["User Score"]
    MenuList --> NavOptions["Navigation Options"]
    
    NavOptions --> |"For all users"| Dashboard["Dashboard"]
    NavOptions --> |"For all users"| AccountSettings["Account Settings"]
    NavOptions --> |"For all users"| ReportBug["Report a Bug"]
    NavOptions --> |"For admin/moderator"| AdminDashboard["Admin Dashboard"]
    NavOptions --> |"For all users"| SignOut["Sign Out"]
    
    SignOut --> |"Click"| NextAuthSignOut["NextAuth signOut()"]
    NextAuthSignOut --> |"Redirect to"| HomePage["/"]
```

Sources: [website/src/components/Header/UserMenu.tsx:1-121]()

### Admin User Management

Administrators can manage users through the admin interface, which allows:

```mermaid
graph TD
    AdminIndex["/admin Page"] --> UserTable["UserTable Component"]
    UserTable --> |"Fetch users"| AdminAPI["Admin API"]
    UserTable --> |"Select user"| UserDetailsPage["/admin/manage_user/[id]"]
    
    UserDetailsPage --> UserForm["User Management Form"]
    UserForm --> |"Update"| UpdateUserAPI["/api/admin/update_user"]
    
    UserForm --> RoleSelect["RoleSelect (Change Role)"]
    UserForm --> UserNotes["Notes Input"]
    UserForm --> LeaderboardToggle["Show on Leaderboard Toggle"]
    
    UpdateUserAPI --> FrontendDB["Frontend Database<br>(Update role)"]
    UpdateUserAPI --> BackendAPI["Backend API<br>(Update user status)"]
```

Sources: [website/src/pages/admin/index.tsx:1-27](), [website/src/pages/admin/manage_user/[id].tsx:1-204](), [website/src/pages/api/admin/update_user.ts:1-37]()

## Authentication Flow Implementation

The authentication flow is implemented primarily through the NextAuth configuration with custom callbacks:

1. **JWT Callback**: Enriches the JWT token with user role and other information
2. **Session Callback**: Transforms the JWT data into the session structure
3. **SignIn Callback**: Handles additional validation (e.g., captcha) and role assignment
4. **SignIn Event**: Updates user information after successful authentication

During authentication, the system:
1. Creates or updates the user record in the frontend database
2. Synchronizes user data with the backend API
3. Assigns the appropriate role based on configuration
4. Creates a session with the user information

Sources: [website/src/pages/api/auth/[...nextauth].ts:120-135](), [website/src/pages/api/auth/[...nextauth].ts:172-246]()

## User Database Structure

User information is stored across two systems:

1. **Frontend Database (PostgreSQL via Prisma)**:
   - User authentication data
   - Sessions
   - Account connections (OAuth providers)
   - User role

2. **Backend API**:
   - User contributions
   - Leaderboard settings
   - Content moderation status

The systems are synchronized during authentication to ensure consistent data.

Sources: [website/src/pages/api/auth/[...nextauth].ts:109-111](), [website/src/pages/api/auth/[...nextauth].ts:212-220]()

## Authorization Helpers

The system provides helper functions for API route authorization:

- `withRole`: Ensures the user has a specific role
- `withoutRole`: Ensures the user does not have a specific role
- `withAnyRole`: Ensures the user has at least one of the specified roles

These functions are used to protect API routes based on user roles.

Sources: [website/src/lib/auth.ts:1-50]()

---

# Page: Chat Interface

# Chat Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/oasst_backend/models/message_revision.py](backend/oasst_backend/models/message_revision.py)
- [website/public/locales/en/chat.json](website/public/locales/en/chat.json)
- [website/public/locales/en/message.json](website/public/locales/en/message.json)
- [website/src/components/Chat/ChatConversation.tsx](website/src/components/Chat/ChatConversation.tsx)
- [website/src/components/Chat/ChatListBase.tsx](website/src/components/Chat/ChatListBase.tsx)
- [website/src/components/Chat/ChatListItem.tsx](website/src/components/Chat/ChatListItem.tsx)
- [website/src/components/Chat/ChatWarning.tsx](website/src/components/Chat/ChatWarning.tsx)
- [website/src/components/Messages/MessageCreateDate.tsx](website/src/components/Messages/MessageCreateDate.tsx)
- [website/src/components/Messages/MessageHistoryTable.tsx](website/src/components/Messages/MessageHistoryTable.tsx)
- [website/src/components/Messages/MessageTableEntry.tsx](website/src/components/Messages/MessageTableEntry.tsx)
- [website/src/components/Messages/MessageTree.tsx](website/src/components/Messages/MessageTree.tsx)
- [website/src/components/Messages/MessageWithChildren.tsx](website/src/components/Messages/MessageWithChildren.tsx)
- [website/src/hooks/ui/useScrollToElementOnMount.ts](website/src/hooks/ui/useScrollToElementOnMount.ts)
- [website/src/lib/oasst_api_client.ts](website/src/lib/oasst_api_client.ts)
- [website/src/lib/oasst_inference_client.ts](website/src/lib/oasst_inference_client.ts)
- [website/src/lib/routes.ts](website/src/lib/routes.ts)
- [website/src/pages/admin/messages/[id].tsx](website/src/pages/admin/messages/[id].tsx)
- [website/src/pages/api/admin/messages/[id]/history.ts](website/src/pages/api/admin/messages/[id]/history.ts)
- [website/src/pages/api/admin/set_tree_halted/[id].ts](website/src/pages/api/admin/set_tree_halted/[id].ts)
- [website/src/pages/api/chat/events.ts](website/src/pages/api/chat/events.ts)
- [website/src/pages/api/chat/index.ts](website/src/pages/api/chat/index.ts)
- [website/src/pages/api/chat/message.ts](website/src/pages/api/chat/message.ts)
- [website/src/pages/api/chat/models.ts](website/src/pages/api/chat/models.ts)
- [website/src/pages/api/chat/vote.ts](website/src/pages/api/chat/vote.ts)
- [website/src/pages/api/set_label.ts](website/src/pages/api/set_label.ts)
- [website/src/pages/chat/index.tsx](website/src/pages/chat/index.tsx)
- [website/src/pages/messages/[id]/index.tsx](website/src/pages/messages/[id]/index.tsx)
- [website/src/pages/messages/index.tsx](website/src/pages/messages/index.tsx)
- [website/src/types/Chat.ts](website/src/types/Chat.ts)
- [website/src/types/Conversation.ts](website/src/types/Conversation.ts)

</details>



This document details the chat interface of Open Assistant, covering its components, data flow, and interaction patterns. The chat interface enables users to interact with the assistant through a conversational UI, providing features like message display, user input, streaming responses, voting, and message management.

For information about the message components used in both chat and other contexts, see [Message Components](#2.4).

## 1. Overview

The chat interface serves as the primary interaction point between users and the Open Assistant system. It provides a conversational experience where:

- Users can send messages (prompts) to the assistant
- Assistant responses are streamed in real-time
- Users can provide feedback on responses through voting
- Multiple message threads can be managed
- Draft responses can be generated and selected from

The interface is designed to support both simple conversations and more complex interactions involving plugins, drafts, and custom configurations.

```mermaid
graph TD
    subgraph "Chat Interface Components"
        ChatList["Chat List"] --> |"select chat"| ChatConversation
        ChatConversation[ChatConversation] --> |"displays"| Messages["Message Thread"]
        ChatConversation --> |"input"| ChatForm["Message Input"]
        ChatConversation --> |"optional"| DraftPager["Draft Pager"]
        Messages --> |"actions"| MessageActions["Message Actions (vote/retry)"]
    end
    
    subgraph "External Systems"
        ChatConversation --> |"sends via"| InferenceAPI["Inference API"]
        InferenceAPI --> |"processes"| Workers["Worker Nodes"]
        Workers --> |"use"| Models["ML Models"]
    end
```

Sources: 
- [website/src/components/Chat/ChatConversation.tsx:35-100](website/src/components/Chat/ChatConversation.tsx:35-100)
- [website/src/pages/chat/index.tsx:10-46](website/src/pages/chat/index.tsx:10-46)

## 2. Component Architecture

The chat interface is structured as a hierarchy of React components with `ChatConversation` as the main orchestrating component.

```mermaid
graph TD
    CC["ChatConversation"] --> CT["ChatConversationTree"]
    CC --> CF["ChatForm"]
    CC --> CW["ChatWarning"]
    CC --> CADP["ChatAssistantDraftPager"]
    
    CT --> CME["ChatMessageEntry"]
    CME --> PME["PendingMessageEntry"]
    
    subgraph "Message Components"
        MTE["MessageTableEntry"]
        MTE --> MA["MessageActions"]
        MTE --> BME["BaseMessageEntry"]
        MTE --> MIER["MessageInlineEmojiRow"]
    end
    
    CME --> MTE
    PME --> BME
```

### 2.1 Key Components

| Component | Purpose |
|-----------|---------|
| ChatConversation | Main container that manages message state and chat flow |
| ChatConversationTree | Renders the conversation thread with proper hierarchy |
| ChatForm | Input component for user messages |
| ChatAssistantDraftPager | Displays multiple generated drafts for selection |
| MessageTableEntry | Displays individual messages with actions |
| ChatWarning | Displays a warning about AI limitations |

Sources:
- [website/src/components/Chat/ChatConversation.tsx:30-540](website/src/components/Chat/ChatConversation.tsx:30-540)
- [website/src/components/Messages/MessageTableEntry.tsx:55-180](website/src/components/Messages/MessageTableEntry.tsx:55-180)

## 3. Data Flow

The chat interface follows a specific flow for message exchange and processing:

```mermaid
sequenceDiagram
    participant User
    participant ChatConv as ChatConversation
    participant API as Web API
    participant Inference as Inference Server
    
    User->>ChatConv: Enter message in ChatForm
    ChatConv->>API: POST /api/chat/prompter_message
    API->>Inference: Forward request
    Inference-->>API: Return prompter message
    API-->>ChatConv: Return prompter message
    Note over ChatConv: Update UI with user message
    
    ChatConv->>API: POST /api/chat/assistant_message
    API->>Inference: Request assistant message
    Inference-->>API: Return initial message
    API-->>ChatConv: Return initial message
    
    ChatConv->>API: GET /api/chat/events (stream)
    API->>Inference: Stream request
    loop Streaming
        Inference-->>API: Stream token
        API-->>ChatConv: Stream token
        ChatConv->>User: Update UI with token
    end
    
    Note over ChatConv: Update messages state
    ChatConv->>User: Display completed message
```

### 3.1 Message Submission Flow

1. The user enters a message in the `ChatForm` component
2. On submission, `sendPrompterMessage` is called in `ChatConversation`
3. The message is sent to the backend API via `/api/chat/prompter_message`
4. The API returns the created message object
5. The message is added to the conversation state
6. An assistant response is automatically requested

Sources:
- [website/src/components/Chat/ChatConversation.tsx:234-305](website/src/components/Chat/ChatConversation.tsx:234-305)
- [website/src/lib/routes.ts:61-62](website/src/lib/routes.ts:61-62)

### 3.2 Response Streaming Flow

1. After sending a user message, assistant response is requested via `/api/chat/assistant_message`
2. A stream is established via `/api/chat/events`
3. As tokens are generated, they're sent through the stream
4. The `handleChatEventStream` function processes the stream events
5. Tokens are displayed in real-time via the `streamedResponse` state
6. The completed message is added to the conversation state

Sources:
- [website/src/components/Chat/ChatConversation.tsx:76-142](website/src/components/Chat/ChatConversation.tsx:76-142)
- [website/src/lib/routes.ts:65-66](website/src/lib/routes.ts:65-66)

## 4. Message Rendering and Interaction

The chat interface renders messages through several specialized components, supporting a variety of interactions.

### 4.1 Message Components Hierarchy

Messages are displayed using a tree structure to support threaded conversations:

```mermaid
graph TD
    subgraph "Conversation Display"
        CT["ChatConversationTree"] --> |"renders"| MM["Multiple Messages"]
        MM --> |"each message"| CME["ChatMessageEntry"]
    end
    
    subgraph "Message Entry"
        CME --> |"display"| MTE["MessageTableEntry"]
        MTE --> |"content"| BME["BaseMessageEntry"]
        MTE --> |"actions"| MA["MessageActions"]
        MTE --> |"reactions"| MEB["MessageEmojiButton"]
    end
    
    MA --> |"options"| MO["MenuItems (vote/retry/report)"]
```

### 4.2 Message Actions

Each message supports several user interactions:

| Action | Description | Implementation |
|--------|-------------|----------------|
| Vote | Upvote/downvote messages | `handleOnVote` in ChatConversation |
| Retry | Request a new assistant response | `handleOnRetry` in ChatConversation |
| Edit Prompt | Edit and resubmit a prompt | `handleEditPrompt` in ChatConversation |
| Report | Report problematic messages | Opens ReportPopup component |
| Label | Add labels to messages | Opens LabelMessagePopup component |
| Copy | Copy message text or link | Uses clipboard API |

Sources:
- [website/src/components/Chat/ChatConversation.tsx:338-359](website/src/components/Chat/ChatConversation.tsx:338-359)
- [website/src/components/Messages/MessageTableEntry.tsx:203-340](website/src/components/Messages/MessageTableEntry.tsx:203-340)

### 4.3 Draft Messages

The chat interface can generate multiple draft responses and allow users to select from them:

1. Multiple drafts are generated via parallel API calls to `/api/chat/assistant_message`
2. Drafts are displayed in the `ChatAssistantDraftPager` component
3. When a user selects a draft, it's marked as the preferred response
4. Other drafts are marked as inferior via `/api/chat/message_eval`
5. The selected draft becomes part of the conversation

Sources:
- [website/src/components/Chat/ChatConversation.tsx:143-225](website/src/components/Chat/ChatConversation.tsx:143-225)
- [website/src/components/Chat/ChatConversation.tsx:407-447](website/src/components/Chat/ChatConversation.tsx:407-447)

## 5. State Management

The chat interface manages several types of state:

### 5.1 Message State

The primary state is the messages array, which contains the conversation history:

```typescript
const [messages, setMessages] = useState<InferenceMessage[]>([]);
```

This state is updated when:
- A user sends a message
- An assistant message is received
- A draft message is selected
- A message is edited

Sources:
- [website/src/components/Chat/ChatConversation.tsx:40](website/src/components/Chat/ChatConversation.tsx:40)
- [website/src/types/Chat.ts:32-57](website/src/types/Chat.ts:32-57)

### 5.2 Streaming State

Several states manage the streaming process:

```typescript
const [streamedResponse, setResponse] = useState<string | null>(null);
const [queueInfo, setQueueInfo] = useState<QueueInfo | null>(null);
const [isSending, setIsSending] = useBoolean();
```

These states control:
- The currently streaming response text
- Queue position information
- UI loading indicators

Sources:
- [website/src/components/Chat/ChatConversation.tsx:47-51](website/src/components/Chat/ChatConversation.tsx:47-51)

### 5.3 Draft State

For managing multiple draft responses:

```typescript
const [streamedDrafts, setStreamedDrafts] = useState<string[]>([]);
const [draftMessages, setDraftMessages] = useState<InferenceMessage[][]>([]);
const [isAwaitingMessageSelect, setIsAwaitingMessageSelect] = useBoolean();
```

These track:
- Currently streaming draft texts
- Completed draft messages
- Whether user selection is pending

Sources:
- [website/src/components/Chat/ChatConversation.tsx:43-45](website/src/components/Chat/ChatConversation.tsx:43-45)

## 6. API Integration

The chat interface interacts with several backend APIs:

### 6.1 Chat Management Endpoints

| Endpoint | Method | Purpose | File Path |
|----------|--------|---------|-----------|
| `/api/chat` | GET | Fetch chat or chat list | `/website/src/pages/api/chat/index.ts` |
| `/api/chat` | POST | Create new chat | `/website/src/pages/api/chat/index.ts` |
| `/api/chat` | PUT | Update chat properties | `/website/src/pages/api/chat/index.ts` |
| `/api/chat` | DELETE | Delete a chat | `/website/src/pages/api/chat/index.ts` |

### 6.2 Message Endpoints

| Endpoint | Method | Purpose | File Path |
|----------|--------|---------|-----------|
| `/api/chat/prompter_message` | POST | Send user message | `/website/src/lib/routes.ts:61` |
| `/api/chat/assistant_message` | POST | Request assistant response | `/website/src/lib/routes.ts:62` |
| `/api/chat/message` | GET | Get specific message | `/website/src/pages/api/chat/message.ts` |
| `/api/chat/events` | GET | Stream message generation | `/website/src/pages/api/chat/events.ts` |
| `/api/chat/vote` | POST | Vote on a message | `/website/src/pages/api/chat/vote.ts` |
| `/api/chat/message_eval` | POST | Evaluate draft messages | `/website/src/lib/routes.ts:64` |

### 6.3 Data Structures

The main data structures used in the chat interface:

```mermaid
classDiagram
    class ChatItem {
        id: string
        created_at: string
        modified_at: string
        messages: InferenceMessage[]
        allow_data_use: boolean
        title?: string
        hidden?: boolean
        active_thread_tail_message_id?: string
    }
    
    class InferenceMessage {
        id: string
        chat_id: string
        parent_id: string|null
        created_at: string
        content: string|null
        state: string
        role: "assistant"|"prompter"
        score: number
        reports: any[]
        work_parameters?: object
        used_plugin?: object|null
    }
    
    ChatItem "1" o-- "many" InferenceMessage : contains
```

Sources:
- [website/src/types/Chat.ts:19-57](website/src/types/Chat.ts:19-57)
- [website/src/lib/oasst_inference_client.ts:25-95](website/src/lib/oasst_inference_client.ts:25-95)

## 7. Chat List Management

The chat interface includes functionality for managing multiple chats:

### 7.1 Chat List Components

```mermaid
graph TD
    CLB["ChatListBase"] --> |"contains"| CLI["ChatListItem"]
    CLB --> |"filter"| CVS["ChatViewSelection"]
    CLB --> |"create new"| CCB["CreateChatButton"]
    CLI --> |"popup"| CMA["Chat Menu Actions"]
    CMA --> |"options"| DA["Delete/Hide/Edit Actions"]
```

### 7.2 Chat Operations

Users can perform several operations on chats:
- Create new chats
- Rename existing chats
- Hide chats from the list
- Delete chats
- Opt out of using chat data for training

Sources:
- [website/src/components/Chat/ChatListBase.tsx:15-129](website/src/components/Chat/ChatListBase.tsx:15-129)
- [website/src/components/Chat/ChatListItem.tsx:35-175](website/src/components/Chat/ChatListItem.tsx:35-175)

## 8. UX Considerations

The chat interface includes several UX enhancements:

### 8.1 Auto Scrolling

The interface automatically scrolls to new messages, with logic to disable auto-scroll when the user manually scrolls up:

```javascript
const useAutoScroll = (
  messages: InferenceMessage[],
  streamedResponse: string | null,
  draftMessages: InferenceMessage[][],
  streamedDrafts: string[] | null
) => {
  const enableAutoScroll = useRef(true);
  // ... implementation
}
```

Sources:
- [website/src/components/Chat/ChatConversation.tsx:542-591](website/src/components/Chat/ChatConversation.tsx:542-591)

### 8.2 Status Indicators

The interface provides various status indicators:
- Queue position when a message is pending
- Plugin processing information
- Loading indicators
- Warning message about AI limitations

Sources:
- [website/src/components/Chat/ChatConversation.tsx:503-534](website/src/components/Chat/ChatConversation.tsx:503-534)
- [website/src/components/Chat/ChatWarning.tsx:5-12](website/src/components/Chat/ChatWarning.tsx:5-12)

## Summary

The Chat Interface is a sophisticated component of Open Assistant that provides a conversational UI for interacting with AI models. It manages message state, handles streaming responses, supports various user interactions, and integrates with the backend API to facilitate communication. The modular architecture allows for extensibility and feature enhancement while maintaining a clean, usable interface.

---

# Page: Task System

# Task System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/src/components/Dashboard/TaskOption.tsx](website/src/components/Dashboard/TaskOption.tsx)
- [website/src/components/TaskPage/TaskPage.tsx](website/src/components/TaskPage/TaskPage.tsx)
- [website/src/components/Tasks/CreateTask.tsx](website/src/components/Tasks/CreateTask.tsx)
- [website/src/components/Tasks/EvaluateTask.tsx](website/src/components/Tasks/EvaluateTask.tsx)
- [website/src/components/Tasks/LabelTask/LabelTask.tsx](website/src/components/Tasks/LabelTask/LabelTask.tsx)
- [website/src/components/Tasks/Task/Task.tsx](website/src/components/Tasks/Task/Task.tsx)
- [website/src/components/Tasks/TaskHeader/TaskHeader.tsx](website/src/components/Tasks/TaskHeader/TaskHeader.tsx)
- [website/src/components/Tasks/TaskTypes.tsx](website/src/components/Tasks/TaskTypes.tsx)
- [website/src/context/TaskContext.ts](website/src/context/TaskContext.ts)
- [website/src/hooks/tasks/useGenericTaskAPI.tsx](website/src/hooks/tasks/useGenericTaskAPI.tsx)
- [website/src/lib/constants.ts](website/src/lib/constants.ts)
- [website/src/lib/i18n.ts](website/src/lib/i18n.ts)
- [website/src/pages/api/available_tasks.ts](website/src/pages/api/available_tasks.ts)
- [website/src/pages/api/new_task/[task_type].ts](website/src/pages/api/new_task/[task_type].ts)
- [website/src/pages/api/reject_task.ts](website/src/pages/api/reject_task.ts)
- [website/src/pages/api/update_task.ts](website/src/pages/api/update_task.ts)
- [website/src/pages/create/assistant_reply.tsx](website/src/pages/create/assistant_reply.tsx)
- [website/src/pages/create/initial_prompt.tsx](website/src/pages/create/initial_prompt.tsx)
- [website/src/pages/create/user_reply.tsx](website/src/pages/create/user_reply.tsx)
- [website/src/pages/evaluate/rank_assistant_replies.tsx](website/src/pages/evaluate/rank_assistant_replies.tsx)
- [website/src/pages/evaluate/rank_initial_prompts.tsx](website/src/pages/evaluate/rank_initial_prompts.tsx)
- [website/src/pages/evaluate/rank_user_replies.tsx](website/src/pages/evaluate/rank_user_replies.tsx)
- [website/src/pages/label/label_assistant_reply.tsx](website/src/pages/label/label_assistant_reply.tsx)
- [website/src/pages/label/label_initial_prompt.tsx](website/src/pages/label/label_initial_prompt.tsx)
- [website/src/pages/label/label_prompter_reply.tsx](website/src/pages/label/label_prompter_reply.tsx)
- [website/src/pages/tasks/all.tsx](website/src/pages/tasks/all.tsx)
- [website/src/types/Hooks.ts](website/src/types/Hooks.ts)
- [website/src/types/Task.ts](website/src/types/Task.ts)
- [website/src/types/Tasks.ts](website/src/types/Tasks.ts)

</details>



## Purpose and Scope

The Task System is a core component of the Open Assistant web frontend that enables users to contribute to the training dataset by completing various microtasks. These tasks encompass creating prompts, generating replies, evaluating responses, and labeling content for quality assessment. This document explains the architecture, components, and workflow of the Task System within the Open Assistant project.

For information about the Chat Interface used for actual conversations with the assistant, see [Chat Interface](#2.2). For details on how the collected data is exported and used, see [Data Export](#3.3).

## Task System Architecture

The Task System consists of several key components that work together to present tasks to users, collect their responses, and submit the results to the backend for processing.

```mermaid
graph TD
    subgraph "User Interaction"
        User["User"] --> Dashboard["Dashboard Component"]
        Dashboard --> TaskOption["TaskOption Component"]
        TaskOption --> TaskPage["TaskPage Component"]
    end
    
    subgraph "Task Components"
        TaskPage --> TaskComponent["Task.tsx Component"]
        TaskComponent --> TaskControl["TaskControls Component"]
        TaskComponent --> |"Task Type"| TypeComponents["Task Type Components"]
        TypeComponents --> CreateTask["CreateTask Component"]
        TypeComponents --> EvaluateTask["EvaluateTask Component"] 
        TypeComponents --> LabelTask["LabelTask Component"]
    end
    
    subgraph "API Layer"
        TaskComponent <--> |"useTaskContext"| TaskContext["TaskContext"]
        TaskContext <--> TaskHooks["Task API Hooks"]
        TaskHooks --> GenericTaskAPI["useGenericTaskAPI"]
        TaskHooks --> SpecializedHooks["Specialized Task Hooks"]
        GenericTaskAPI <--> |"API calls"| APIEndpoints["Backend API Endpoints"]
        SpecializedHooks <--> |"API calls"| APIEndpoints
    end
    
    subgraph "Backend Integration"
        APIEndpoints --> NewTask["/api/new_task/[task_type]"]
        APIEndpoints --> UpdateTask["/api/update_task"]
        APIEndpoints --> RejectTask["/api/reject_task"]
        APIEndpoints --> AvailableTasks["/api/available_tasks"]
    end
```

Sources:
- [website/src/components/Tasks/Task/Task.tsx:1-243]()
- [website/src/components/TaskPage/TaskPage.tsx:1-55]()
- [website/src/components/Dashboard/TaskOption.tsx:1-108]()
- [website/src/hooks/tasks/useGenericTaskAPI.tsx:1-85]()
- [website/src/context/TaskContext.ts:1-16]()

## Task Categories and Types

The Task System organizes tasks into four main categories, each containing specific task types that users can complete. This hierarchical organization helps users understand and navigate the different ways they can contribute to the dataset.

```mermaid
graph TD
    subgraph "Task Categories"
        TaskCategories["TaskCategory Enum"] --> Random["Random"]
        TaskCategories --> Create["Create"]
        TaskCategories --> Evaluate["Evaluate"]
        TaskCategories --> Label["Label"]
    end
    
    subgraph "Task Types"
        Random --> RandomTask["random"]
        
        Create --> InitialPrompt["initial_prompt"]
        Create --> PrompterReply["prompter_reply"]
        Create --> AssistantReply["assistant_reply"]
        
        Evaluate --> RankInitialPrompts["rank_initial_prompts"] 
        Evaluate --> RankPrompterReplies["rank_prompter_replies"]
        Evaluate --> RankAssistantReplies["rank_assistant_replies"]
        
        Label --> LabelInitialPrompt["label_initial_prompt"]
        Label --> LabelPrompterReply["label_prompter_reply"]
        Label --> LabelAssistantReply["label_assistant_reply"]
    end
    
    subgraph "Update Types"
        InitialPrompt --> TextReplyToMessage["TextReplyToMessage"]
        PrompterReply --> TextReplyToMessage
        AssistantReply --> TextReplyToMessage
        
        RankInitialPrompts --> MessageRanking["MessageRanking"]
        RankPrompterReplies --> MessageRanking
        RankAssistantReplies --> MessageRanking
        
        LabelInitialPrompt --> TextLabels["TextLabels"]
        LabelPrompterReply --> TextLabels
        LabelAssistantReply --> TextLabels
        
        RandomTask --> RandomUpdate["Random"]
    end
```

Sources:
- [website/src/components/Tasks/TaskTypes.tsx:1-127]()
- [website/src/types/Task.ts:1-80]()

### Task Categories

Each task category represents a different way users can contribute to the dataset:

| Category | Purpose | Example Task Types |
|----------|---------|-------------------|
| Random | Assigns a random task from any category | random |
| Create | Creating new content for the dataset | initial_prompt, prompter_reply, assistant_reply |
| Evaluate | Ranking multiple responses for quality | rank_initial_prompts, rank_prompter_replies, rank_assistant_replies |
| Label | Annotating content with quality metrics | label_initial_prompt, label_prompter_reply, label_assistant_reply |

Sources:
- [website/src/components/Tasks/TaskTypes.tsx:3-8]()
- [website/src/types/Task.ts:17-22]()

### Task Types

Each task type corresponds to a specific task that users can perform. The task types are defined in the `TaskType` enum and are mapped to specific UI components and API handlers:

```typescript
export enum TaskType {
  initial_prompt = "initial_prompt",
  assistant_reply = "assistant_reply",
  prompter_reply = "prompter_reply",
  
  rank_initial_prompts = "rank_initial_prompts",
  rank_assistant_replies = "rank_assistant_replies",
  rank_prompter_replies = "rank_prompter_replies",
  
  label_initial_prompt = "label_initial_prompt",
  label_prompter_reply = "label_prompter_reply",
  label_assistant_reply = "label_assistant_reply",
  
  random = "random",
}
```

Sources:
- [website/src/types/Task.ts:1-15]()
- [website/src/components/Tasks/TaskTypes.tsx:10-126]()

## Task Workflow

The Task System implements a detailed workflow for fetching, completing, and submitting tasks. This workflow ensures that users can efficiently contribute to the dataset while maintaining data quality.

```mermaid
sequenceDiagram
    participant User
    participant Dashboard as "Dashboard/TaskOption"
    participant TaskPage as "TaskPage Component"
    participant TaskComponent as "Task Component"
    participant TaskAPI as "useGenericTaskAPI"
    participant Backend as "Backend API"
    
    User->>Dashboard: Select task type
    Dashboard->>TaskPage: Navigate to task page
    TaskPage->>TaskAPI: Initialize task hook
    TaskAPI->>Backend: Request task (/api/new_task/[task_type])
    Backend->>TaskAPI: Return task data
    TaskAPI->>TaskPage: Set task data
    TaskPage->>TaskComponent: Render appropriate task UI
    TaskComponent->>User: Display task interface
    
    User->>TaskComponent: Complete task input
    TaskComponent->>TaskComponent: Validate input (INVALID -> VALID)
    User->>TaskComponent: Click Review button
    TaskComponent->>TaskComponent: Change mode (EDIT -> REVIEW)
    User->>TaskComponent: Click Submit button
    TaskComponent->>TaskAPI: Submit task response
    TaskAPI->>Backend: Send task data (/api/update_task)
    Backend->>TaskAPI: Acknowledge submission
    TaskAPI->>TaskPage: Request new task
    TaskPage->>User: Display new task
```

Sources:
- [website/src/components/Tasks/Task/Task.tsx:30-114]()
- [website/src/hooks/tasks/useGenericTaskAPI.tsx:15-84]()
- [website/src/pages/api/new_task/[task_type].ts:1-54]()
- [website/src/pages/api/update_task.ts:1-62]()

### Task Status States

The Task component uses a state machine to manage the task workflow:

| State | Description |
|-------|-------------|
| EDIT | User is editing their response to the task |
| REVIEW | User is reviewing their response before submission |
| DEFAULT_WARN | Warning shown when user tries to submit without changes |
| SUBMITTED | Task has been submitted to the backend |

The state transitions are controlled by user actions (reviewing, editing, submitting) and validation status.

Sources:
- [website/src/components/Tasks/Task/Task.tsx:16-30]()
- [website/src/components/Tasks/Task/Task.tsx:72-114]()

### Task Validation States

Tasks can have different validation states:

| Validation State | Description |
|------------------|-------------|
| INVALID | User has not provided a valid response |
| DEFAULT | User response is valid but unchanged from default |
| VALID | User has provided a valid, non-default response |

These validation states are used to control when a user can submit a task and whether warnings should be shown.

Sources:
- [website/src/types/Task.ts:77]()
- [website/src/components/Tasks/Task/Task.tsx:116-119]()

## Task Component Implementation

The Task System is implemented using several React components that work together to present tasks to users and collect their responses.

```mermaid
graph TD
    subgraph "Task Component Hierarchy"
        TaskPage["TaskPage Component"]
        TaskPage --> TaskContext["TaskContext Provider"]
        TaskContext --> Task["Task Component"]
        
        Task --> TaskTypeComponent["Task Type Component"]
        Task --> TaskControls["TaskControls Component"]
        Task --> UnchangedWarning["UnchangedWarning Component"]
        
        TaskTypeComponent --> |"Create"| CreateTask["CreateTask"]
        TaskTypeComponent --> |"Evaluate"| EvaluateTask["EvaluateTask"]
        TaskTypeComponent --> |"Label"| LabelTask["LabelTask"]
    end
    
    subgraph "Task Type Components"
        CreateTask --> TwoColumnsWithCards["TwoColumnsWithCards"]
        CreateTask --> TaskHeader["TaskHeader"]
        CreateTask --> MessageConversation["MessageConversation"]
        CreateTask --> TrackedTextarea["TrackedTextarea"]
        
        EvaluateTask --> SurveyCard["SurveyCard"]
        EvaluateTask --> TaskHeader
        EvaluateTask --> MessageConversation
        EvaluateTask --> Sortable["Sortable"]
        
        LabelTask --> TwoColumnsWithCards
        LabelTask --> TaskHeader
        LabelTask --> MessageConversation
        LabelTask --> LabelInputGroup["LabelInputGroup"]
    end
```

Sources:
- [website/src/components/TaskPage/TaskPage.tsx:1-55]()
- [website/src/components/Tasks/Task/Task.tsx:1-243]()
- [website/src/components/Tasks/CreateTask.tsx:1-148]()
- [website/src/components/Tasks/EvaluateTask.tsx:1-83]()
- [website/src/components/Tasks/LabelTask/LabelTask.tsx:1-83]()

### Task Page Routing

Each task type has its own page route in the Next.js application. These pages use the `TaskPage` component to render the appropriate task UI:

```typescript
// Example: website/src/pages/create/assistant_reply.tsx
const AssistantReply = () => <TaskPage type={TaskType.assistant_reply} />;
```

The `TaskPage` component initializes the appropriate task hook, fetches a task from the backend, and renders the Task component with the task data.

Sources:
- [website/src/pages/create/assistant_reply.tsx:1-11]()
- [website/src/pages/create/user_reply.tsx:1-11]()
- [website/src/pages/create/initial_prompt.tsx:1-11]()
- [website/src/pages/evaluate/rank_assistant_replies.tsx:1-11]()
- [website/src/pages/evaluate/rank_user_replies.tsx:1-11]()
- [website/src/pages/evaluate/rank_initial_prompts.tsx:1-11]()
- [website/src/pages/label/label_assistant_reply.tsx:1-11]()
- [website/src/pages/label/label_prompter_reply.tsx:1-11]()
- [website/src/pages/label/label_initial_prompt.tsx:1-11]()
- [website/src/components/TaskPage/TaskPage.tsx:1-55]()

### Task Type Components

Each task category has a specialized component:

1. **CreateTask**: Used for creating initial prompts or replies. Includes a text editor with markdown support.
   
2. **EvaluateTask**: Used for ranking multiple responses. Includes a sortable list of responses.
   
3. **LabelTask**: Used for labeling content with quality metrics. Includes various input widgets (yes/no, Likert scale, flags).

These components implement the `TaskSurveyProps` interface, which includes methods for reporting validity changes and content changes:

```typescript
export interface TaskSurveyProps<TaskType extends BaseTask, ReplyContent> {
  task: TaskType;
  taskType: TaskInfo;
  isEditable: boolean;
  isDisabled?: boolean;
  onReplyChanged: (content: ReplyContent) => void;
  onValidityChanged: (validity: TaskReplyValidity) => void;
  onSubmit?: () => void;
}
```

Sources:
- [website/src/components/Tasks/Task/Task.tsx:57-65]()
- [website/src/components/Tasks/CreateTask.tsx:28-147]()
- [website/src/components/Tasks/EvaluateTask.tsx:14-82]()
- [website/src/components/Tasks/LabelTask/LabelTask.tsx:16-82]()

## Backend Integration

The Task System interacts with the backend API to fetch tasks, submit responses, and reject tasks. This interaction is managed through API hooks and endpoints.

```mermaid
graph TD
    subgraph "Frontend API Hooks"
        GenericTaskAPI["useGenericTaskAPI"]
        CreateReplies["useCreateReply hooks"]
        EvaluateReplies["useEvaluateReplies hooks"]
        LabelingTask["useLabelingTask hooks"]
        
        GenericTaskAPI --> SWR["SWR/Mutation"]
        CreateReplies --> SWR
        EvaluateReplies --> SWR
        LabelingTask --> SWR
    end
    
    subgraph "API Endpoints"
        SWR --> NewTaskAPI["/api/new_task/[task_type]"]
        SWR --> UpdateTaskAPI["/api/update_task"]
        SWR --> RejectTaskAPI["/api/reject_task"]
        SWR --> AvailableTasksAPI["/api/available_tasks"]
    end
    
    subgraph "Backend Processing"
        NewTaskAPI --> OasstApiClient["OasstApiClient.fetchTask()"]
        UpdateTaskAPI --> OasstApiClient["OasstApiClient.interactTask()"]
        RejectTaskAPI --> OasstApiClient["OasstApiClient.nackTask()"]
        AvailableTasksAPI --> OasstApiClient["OasstApiClient.fetch_available_tasks()"]
        
        OasstApiClient --> BackendAPI["Backend API"]
        BackendAPI --> Database["PostgreSQL Database"]
    end
```

Sources:
- [website/src/hooks/tasks/useGenericTaskAPI.tsx:1-85]()
- [website/src/pages/api/new_task/[task_type].ts:1-54]()
- [website/src/pages/api/update_task.ts:1-62]()
- [website/src/pages/api/reject_task.ts:1-25]()
- [website/src/lib/constants.ts:1-31]()

### API Endpoints

The Task System uses the following API endpoints:

| Endpoint | Description |
|----------|-------------|
| `/api/new_task/[task_type]` | Fetches a new task of the specified type |
| `/api/update_task` | Submits a completed task to the backend |
| `/api/reject_task` | Rejects a task (user skips the task) |
| `/api/available_tasks` | Gets counts of available tasks by type |

Each endpoint communicates with the Open Assistant backend API to manage tasks and user interactions.

Sources:
- [website/src/pages/api/new_task/[task_type].ts:1-54]()
- [website/src/pages/api/update_task.ts:1-62]()
- [website/src/pages/api/reject_task.ts:1-25]()
- [website/src/pages/api/available_tasks.ts:1-15]()

### Task API Hooks

The frontend uses a set of specialized hooks to interact with the API endpoints:

```typescript
export const taskApiHooks = {
  [TaskType.random]: useGenericTaskAPI,
  [TaskType.assistant_reply]: useCreateAssistantReply,
  [TaskType.initial_prompt]: useCreateInitialPrompt,
  [TaskType.label_assistant_reply]: useLabelAssistantReplyTask,
  [TaskType.label_initial_prompt]: useLabelInitialPromptTask,
  [TaskType.label_prompter_reply]: useLabelPrompterReplyTask,
  [TaskType.prompter_reply]: useCreatePrompterReply,
  [TaskType.rank_assistant_replies]: useRankAssistantRepliesTask,
  [TaskType.rank_initial_prompts]: useRankInitialPromptsTask,
  [TaskType.rank_prompter_replies]: useRankPrompterRepliesTask,
} as const;
```

These hooks are responsible for:
1. Fetching tasks from the backend
2. Managing task state
3. Submitting completed tasks
4. Handling task rejection
5. Managing loading and error states

The core API hook is `useGenericTaskAPI`, which provides a consistent interface for all task types.

Sources:
- [website/src/lib/constants.ts:19-30]()
- [website/src/hooks/tasks/useGenericTaskAPI.tsx:15-84]()

## Dashboard Integration

The Task System is integrated into the user dashboard, where users can select from available task types. The dashboard displays the number of available tasks for each type.

```mermaid
graph TD
    subgraph "Dashboard Components"
        Dashboard["Dashboard Page"]
        Dashboard --> TaskOption["TaskOption Component"]
        TaskOption --> TaskCategorySection["Task Category Sections"]
        TaskCategorySection --> TaskTypeCard["Individual Task Type Cards"]
    end
    
    subgraph "Task Availability"
        Dashboard --> AvailableTasksAPI["/api/available_tasks"]
        AvailableTasksAPI --> TaskCounts["Task Count Display"]
        TaskCounts --> TaskTypeCard
    end
    
    subgraph "Navigation"
        TaskTypeCard --> |"Click"| TaskRouter["Router"]
        TaskRouter --> TaskPage["Task Page"]
        TaskPage --> TaskSystem["Task System"]
    end
```

Sources:
- [website/src/components/Dashboard/TaskOption.tsx:1-108]()
- [website/src/pages/tasks/all.tsx:1-22]()

### Task Selection UI

The dashboard presents tasks grouped by category, with each task displayed as a card containing:
1. The task label
2. A brief description
3. The number of available tasks
4. A link to the task page

The task options are defined in the `allTaskOptions` constant:

```typescript
export const allTaskOptions: TasksOptionProps["content"] = {
  [TaskCategory.Random]: [{ taskType: TaskType.random, count: 0 }],
  [TaskCategory.Create]: [
    { taskType: TaskType.initial_prompt, count: 0 },
    { taskType: TaskType.prompter_reply, count: 0 },
    { taskType: TaskType.assistant_reply, count: 0 },
  ],
  // ... other categories
};
```

Sources:
- [website/src/components/Dashboard/TaskOption.tsx:90-107]()
- [website/src/components/Dashboard/TaskOption.tsx:29-88]()

## Conclusion

The Task System is a core component of the Open Assistant project that enables users to contribute to the training dataset through microtasks. It provides a flexible, extensible framework for presenting different types of tasks to users, collecting their responses, and submitting the results to the backend.

The system is designed around a clear separation of concerns:
1. Task types define what users can do
2. Task components define how users interact with tasks
3. Task API hooks define how tasks are fetched and submitted
4. Task workflows define the steps users take to complete tasks

This architecture allows for easy addition of new task types and modification of existing task flows while maintaining a consistent user experience.

---

# Page: Message Components

# Message Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/oasst_backend/models/message_revision.py](backend/oasst_backend/models/message_revision.py)
- [website/public/locales/en/message.json](website/public/locales/en/message.json)
- [website/src/components/Messages/MessageCreateDate.tsx](website/src/components/Messages/MessageCreateDate.tsx)
- [website/src/components/Messages/MessageHistoryTable.tsx](website/src/components/Messages/MessageHistoryTable.tsx)
- [website/src/components/Messages/MessageTableEntry.tsx](website/src/components/Messages/MessageTableEntry.tsx)
- [website/src/components/Messages/MessageTree.tsx](website/src/components/Messages/MessageTree.tsx)
- [website/src/components/Messages/MessageWithChildren.tsx](website/src/components/Messages/MessageWithChildren.tsx)
- [website/src/hooks/ui/useScrollToElementOnMount.ts](website/src/hooks/ui/useScrollToElementOnMount.ts)
- [website/src/lib/oasst_api_client.ts](website/src/lib/oasst_api_client.ts)
- [website/src/pages/admin/messages/[id].tsx](website/src/pages/admin/messages/[id].tsx)
- [website/src/pages/api/admin/messages/[id]/history.ts](website/src/pages/api/admin/messages/[id]/history.ts)
- [website/src/pages/api/admin/set_tree_halted/[id].ts](website/src/pages/api/admin/set_tree_halted/[id].ts)
- [website/src/pages/api/set_label.ts](website/src/pages/api/set_label.ts)
- [website/src/pages/messages/[id]/index.tsx](website/src/pages/messages/[id]/index.tsx)
- [website/src/pages/messages/index.tsx](website/src/pages/messages/index.tsx)
- [website/src/types/Conversation.ts](website/src/types/Conversation.ts)

</details>



This document describes the message display and interaction components used in the Open Assistant web frontend. These components are responsible for rendering messages in conversations, visualizing message trees, and enabling user interactions such as reactions, labeling, and reporting.

For information about the complete Chat Interface, see [Chat Interface](#2.2). For information about the Task System which generates message content, see [Task System](#2.3).

## Message Data Structure

At the core of the messaging system is the `Message` interface, which defines the structure of individual messages:

```mermaid
classDiagram
    class MessageEmojis {
        emojis: Map~string, number~
        user_emojis: string[]
    }
    
    class Message {
        id: string
        text: string
        is_assistant: boolean
        lang: string
        created_date: string
        parent_id: string?
        user_id: string
        user_is_author: boolean?
        deleted: boolean?
        edited: boolean?
        synthetic: boolean?
        message_tree_id: string
        review_result: boolean
    }
    
    class MessageWithChildren {
        children: MessageWithChildren[]
    }
    
    MessageEmojis <|-- Message
    Message <|-- MessageWithChildren
```

The `Message` interface contains all the data needed to display a message, including:
- Core content (`text`, `is_assistant`)
- Metadata (`lang`, `created_date`)
- Relationship data (`parent_id`, `message_tree_id`)
- Status flags (`deleted`, `edited`, `synthetic`)
- User relationship (`user_id`, `user_is_author`)
- Reaction data (`emojis`, `user_emojis`)

For tree displays, an extended `MessageWithChildren` type recursively adds a children array.

Sources:
- [website/src/types/Conversation.ts:5-60]()

## Primary Message Display Components

The primary component for rendering messages is `MessageTableEntry`, which displays a message with its content, metadata, and interactive elements.

```mermaid
graph TD
    subgraph "Message Component Hierarchy"
        MessageTableEntry["MessageTableEntry"]
        BaseEntry["BaseMessageEntry"]
        Emoji["MessageEmojiButton"]
        Actions["MessageActions"]
        Date["MessageCreateDate"]
        EmojiRow["MessageInlineEmojiRow"]
        SyntheticBadge["MessageSyntheticBadge"]
        
        MessageTableEntry --> BaseEntry
        MessageTableEntry --> Emoji
        MessageTableEntry --> Actions
        MessageTableEntry --> Date
        MessageTableEntry --> EmojiRow
        MessageTableEntry --> SyntheticBadge
    end
```

### MessageTableEntry Component Structure

The `MessageTableEntry` component is structured as follows:

```mermaid
graph TD
    subgraph "MessageTableEntry Structure"
        BaseEntry["BaseMessageEntry (container)"]
        Content["Message text content"]
        MetadataRow["Metadata & actions row"]
        Badges["Status badges"]
        
        BaseEntry --> Content
        BaseEntry --> MetadataRow
        BaseEntry --> Badges
        
        MetadataRow --> Date["Creation date (optional)"]
        MetadataRow --> Lang["Language badge"]
        MetadataRow --> Emojis["Emoji reaction buttons"]
        MetadataRow --> ActionsMenu["Actions menu (...)"]
        
        Badges --> AuthorBadge["Author badge (conditional)"]
        Badges --> SyntheticBadge["Synthetic badge (conditional)"]
        Badges --> DeletedBadge["Deleted badge (admin-only)"]
        Badges --> SpamBadge["Spam badge (admin-only)"]
    end
```

Key props of the `MessageTableEntry` component:
- `message`: The message data to display
- `enabled`: Whether the message is clickable for navigation
- `highlight`: Whether to visually highlight the message
- `showAuthorBadge`: Whether to show a badge for the message author
- `showCreatedDate`: Whether to display the message creation date

Sources:
- [website/src/components/Messages/MessageTableEntry.tsx:55-177]()

### Message Actions Menu

Each message has an actions menu that provides several operations:

```mermaid
graph TD
    subgraph "Message Actions Menu"
        Menu["MessageActions Component"] 
        
        Menu --> Reactions["Emoji reactions section"]
        Menu --> CoreActions["Core actions section"] 
        Menu --> LinkActions["Link & copy actions"]
        Menu --> AdminActions["Admin actions (conditional)"]
        
        Reactions --> Upvote["+1 reaction"]
        Reactions --> Downvote["-1 reaction"]
        
        CoreActions --> Label["Label message"]
        CoreActions --> Report["Report message"]
        
        LinkActions --> NewTab["Open in new tab"]
        LinkActions --> CopyLink["Copy message link"]
        LinkActions --> CopyText["Copy message text"]
        
        AdminActions --> CopyID["Copy message ID"]
        AdminActions --> ViewAdmin["View in admin area"]
        AdminActions --> ViewUser["View user profile"]
        AdminActions --> Delete["Delete message"]
        AdminActions --> Edit["Edit message"]
        AdminActions --> StopTree["Stop tree growth"]
        AdminActions --> RestartTree["Restart tree growth"]
    end
```

The admin-specific actions are only visible to users with the "admin" or "moderator" roles, enabling message management functionality.

Sources:
- [website/src/components/Messages/MessageTableEntry.tsx:182-339]()

## Message Emoji Reactions

Users can react to messages using emoji reactions, primarily:
- 👍 (+1): Positive reaction
- 👎 (-1): Negative reaction

The emoji system includes:
- `MessageEmojiButton`: Displays an emoji with its count and handles click events
- Emoji state management within `MessageTableEntry`
- API integration to persist emoji reactions to the backend

```typescript
// Emoji reaction state management
const [emojiState, setEmojis] = useState<MessageEmojis>({ 
  emojis: {}, 
  user_emojis: [] 
});

// Sending emoji changes to the backend
const { trigger: sendEmojiChange } = useSWRMutation(
  `/api/messages/${message.id}/emoji`, post, {
    onSuccess: (data) => {
      data.emojis["+1"] = data.emojis["+1"] || 0;
      data.emojis["-1"] = data.emojis["-1"] || 0;
      setEmojis(data);
    },
  }
);
```

Sources:
- [website/src/components/Messages/MessageTableEntry.tsx:37-89]()

## Message Tree Visualization

The `MessageTree` component visualizes hierarchical message relationships, showing conversation threads as parent-child structures.

```mermaid
graph TD
    subgraph "Message Tree Visualization Example"
        Root["Root Message"] 
        Child1["Child Message 1"]
        Child2["Child Message 2"]
        GrandChild1["Grandchild 1.1"]
        GrandChild2["Grandchild 1.2"]
        
        Root --> |"Connection"| Child1
        Root --> |"Connection"| Child2
        Child1 --> |"Connection"| GrandChild1
        Child1 --> |"Connection"| GrandChild2
    end
```

The tree visualization includes:
1. Recursive rendering of messages and their children
2. Visual connection lines between related messages
3. Special handling for highlighting the current message
4. Automatic scrolling to the highlighted message using `useScrollToElementOnMount`

The component uses specialized connection elements:
- `Connection`: Renders vertical connection lines
- `ConnectionCurveBottom`: Renders curved connections at branch points

Sources:
- [website/src/components/Messages/MessageTree.tsx:1-137]()
- [website/src/hooks/ui/useScrollToElementOnMount.ts:1-26]()

## Message API Integration

Message components interact with the backend API for various operations. Here's the typical flow for message interactions:

```mermaid
sequenceDiagram
    participant User as "User"
    participant UI as "Message Components"
    participant API as "API Client"
    participant Backend as "Backend API"
    
    User->>UI: Interacts with message (e.g., emoji)
    UI->>API: Makes appropriate API call
    API->>Backend: Sends request to backend
    Backend->>API: Returns response
    API->>UI: Updates component state
    UI->>User: Shows updated UI
```

Key API endpoints used by message components:

| Action | API Endpoint | Description |
|--------|-------------|-------------|
| Fetch message | `/api/messages/{id}` | Retrieve a single message |
| Fetch tree | `/api/messages/{id}/tree` | Get message with its tree structure |
| Add/remove emoji | `/api/messages/{id}/emoji` | Manage emoji reactions |
| Label message | `/api/set_label` | Apply labels to a message |
| Report message | `/api/v1/text_labels/` | Submit a report about a message |
| Delete message | `/api/v1/messages/{id}` | Mark a message as deleted |
| Undelete message | `/api/v1/messages/{id}/undelete` | Restore a deleted message |
| Edit message | `/api/v1/messages/{id}/edit` | Modify message content |
| Set tree halted | `/api/v1/messages/{id}/tree/state` | Control tree growth |

These operations are implemented using the `OasstApiClient` which handles the communication with the backend.

Sources:
- [website/src/lib/oasst_api_client.ts:175-248]()
- [website/src/pages/api/set_label.ts:1-39]()

## Message Revisions and History

The system tracks message revisions when messages are edited. The `MessageHistoryTable` component displays the complete revision history of a message.

Key features of message revision tracking:
- Original message content is preserved
- Each edit creates a new `MessageRevision` record
- Revision history shows the evolution of a message over time
- Each revision shows timestamp and editor information

```typescript
export interface MessageRevision {
  id: string;
  text: string;
  message_id: string;
  user_id: string;
  created_date: string;
  user_is_author: boolean;
}
```

Sources:
- [website/src/components/Messages/MessageHistoryTable.tsx:1-86]()
- [backend/oasst_backend/models/message_revision.py:1-29]()
- [website/src/pages/api/admin/messages/[id]/history.ts:1-14]()

## Message Components in Different Contexts

Message components are used in several contexts throughout the application:

### Message Detail Page
Displays a single message with its complete tree structure:
```
/messages/[id]
```
Uses `MessageTree` to show the hierarchical view.

### Messages Dashboard
Shows both recent messages and the user's own messages:
```
/messages
```
Uses `MessageConversation` component to display message lists.

### Message Trees in Admin Area
Provides enhanced message information for administrators:
```
/admin/messages/[id]
```
Shows message details, revision history, and tree state information.

Sources:
- [website/src/pages/messages/[id]/index.tsx:1-64]()
- [website/src/pages/messages/index.tsx:1-73]()
- [website/src/pages/admin/messages/[id].tsx:1-141]()

## Key User Interactions

Message components support several key interactions:

1. **Viewing Messages**: Basic display of message content and metadata
2. **Navigation**: Clicking messages to navigate to their detail view
3. **Reactions**: Adding emoji reactions to indicate quality
4. **Labeling**: Adding structured labels for quality assessment
5. **Reporting**: Flagging problematic content for review
6. **Copying**: Copying message text or links
7. **Administrative Actions**: Deletion, editing, and tree management (for admins)

These interactions play a crucial role in the Open Assistant system's data collection, quality control, and content moderation processes.

Sources:
- [website/src/components/Messages/MessageTableEntry.tsx:90-177]()
- [website/public/locales/en/message.json:1-31]()

---

# Page: Error Handling and Empty States

# Error Handling and Empty States

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [website/src/components/EmptyState.tsx](website/src/components/EmptyState.tsx)
- [website/src/pages/404.tsx](website/src/pages/404.tsx)
- [website/src/pages/500.tsx](website/src/pages/500.tsx)
- [website/src/pages/tasks/random.tsx](website/src/pages/tasks/random.tsx)

</details>



## Purpose and Scope

This document details how Open Assistant's web frontend handles error conditions and empty data states. It covers the reusable components used for displaying error messages and empty states, error pages for common HTTP error codes, and how empty states are handled in various UI contexts.

For information about the overall web frontend architecture, see [Web Frontend](#2), and for details about message components that might display error states, see [Message Components](#2.4).

## EmptyState Component Architecture

The Open Assistant frontend includes a reusable `EmptyState` component that provides a consistent way to display error messages and empty data states throughout the application.

```mermaid
flowchart TD
    subgraph "Empty State Components"
        EmptyState["EmptyState Component"]
        TaskEmptyState["TaskEmptyState"]
        
        EmptyState --> |"Specialized implementation"| TaskEmptyState
    end
    
    subgraph "Error Pages"
        NotFound["404 Page"]
        ServerError["500 Page"]
        
        NotFound --> |"uses"| EmptyState
        ServerError --> |"uses"| EmptyState
    end
    
    subgraph "UI Components"
        TaskPage["Task Page"]
        
        TaskPage --> |"may use"| TaskEmptyState
    end
```

### EmptyState Component

The `EmptyState` component is a reusable component that displays:
- A customizable icon
- A text message explaining the empty or error state
- A link back to the dashboard

It serves as the foundation for more specific empty state implementations like `TaskEmptyState` and is used in error pages.

Sources: [website/src/components/EmptyState.tsx:6-28]()

### TaskEmptyState

The `TaskEmptyState` is a specialized implementation of the `EmptyState` component specifically for task-related pages. It displays when there are no more tasks available for the user to complete.

Sources: [website/src/components/EmptyState.tsx:30-34]()

## Error Pages

Open Assistant implements custom error pages for common HTTP error codes to provide users with helpful information and options when errors occur.

```mermaid
flowchart TD
    subgraph "Error Pages Structure"
        ErrorPages["Error Pages"]
        NotFound["404 Page<br>(Not Found)"]
        ServerError["500 Page<br>(Server Error)"]
        
        ErrorPages --> NotFound
        ErrorPages --> ServerError
        
        NotFound --> |"uses"| EmptyState["EmptyState Component"]
        ServerError --> |"uses"| EmptyState
        
        NotFound --> BugReport["Bug Report Link"]
        ServerError --> BugReport
    end
```

### 404 Page (Not Found)

The 404 page is displayed when a user attempts to access a route that doesn't exist. It uses the `EmptyState` component with:
- An `AlertTriangle` icon
- A translated message explaining that the page doesn't exist
- A button to report a bug with a link to GitHub issues

Sources: [website/src/pages/404.tsx:8-44]()

### 500 Page (Server Error)

The 500 page is displayed when the server encounters an error. Similar to the 404 page, it uses the `EmptyState` component with:
- An `AlertTriangle` icon
- A message explaining that a server error occurred
- A button to report a bug with a link to GitHub issues

It also includes additional context explaining that if the user was trying to contribute data when they encountered the error, they should report it as a bug.

Sources: [website/src/pages/500.tsx:7-43]()

## Empty States in UI Components

Throughout the application, various UI components may encounter situations where there is no data to display. The frontend handles these situations consistently using the `EmptyState` component and its specialized variants.

### Task-Related Empty States

When a user completes all available tasks or there are no tasks matching their criteria, the `TaskEmptyState` component is displayed. This provides a clear message that there are no more tasks available and offers a link back to the dashboard.

```mermaid
flowchart TD
    subgraph "Task System Empty States"
        TaskPage["TaskPage Component"]
        TaskType["TaskType Enum"]
        
        TaskPage --> |"renders based on"| TaskType
        TaskPage --> |"may display"| TaskEmptyState["TaskEmptyState"]
        TaskEmptyState --> |"uses"| EmptyState["EmptyState Component"]
    end
```

The TaskPage component, used in various task routes like `/tasks/random`, handles different types of tasks and displays the appropriate empty state when needed.

Sources: [website/src/pages/tasks/random.tsx:1-11](), [website/src/components/EmptyState.tsx:30-34]()

## Implementation Details

### EmptyState Component Props

The `EmptyState` component accepts the following props:

| Prop | Type | Description |
|------|------|-------------|
| text | string | The message to display |
| icon | LucideIcon | The icon to display (from Lucide React) |
| data-cy | string (optional) | Data attribute for Cypress testing |

Sources: [website/src/components/EmptyState.tsx:6-10]()

### Styling and Appearance

The empty state components use Chakra UI for styling and maintain consistency with the application's design system:

- The components use responsive styling with proper padding and border radius
- They adapt to the user's selected color mode (light/dark theme)
- Icons use appropriate warning colors (e.g., "DarkOrange" for the TaskEmptyState)
- Text is sized appropriately for readability

Sources: [website/src/components/EmptyState.tsx:12-27]()

### Error Page Implementation

Both error pages (404 and 500) follow a similar pattern:

1. Set the page title and metadata
2. Render the `EmptyState` component with appropriate text and icon
3. Provide additional context and a bug report button
4. Include appropriate metadata for screen readers and accessibility

This consistent approach ensures users always have a clear understanding of what went wrong and what actions they can take.

Sources: [website/src/pages/404.tsx:8-44](), [website/src/pages/500.tsx:7-43]()

## Integration with the Frontend Architecture

The error handling and empty state components are integrated with the larger frontend architecture, providing a consistent user experience across the application.

```mermaid
flowchart TD
    subgraph "Frontend Error Handling Integration"
        Router["Next.js Router"]
        Pages["Page Components"]
        UIComponents["UI Components"]
        
        Router --> |"404 route"| NotFound["404 Page"]
        Router --> |"500 route"| ServerError["500 Page"]
        
        Pages --> |"may use"| EmptyState["EmptyState Component"]
        UIComponents --> |"may use"| TaskEmptyState["TaskEmptyState"]
        
        NotFound --> |"uses"| EmptyState
        ServerError --> |"uses"| EmptyState
        TaskEmptyState --> |"uses"| EmptyState
    end
```

The error handling system interacts with other frontend components:

1. The Next.js router directs to error pages when appropriate
2. UI components use specialized empty states for their specific contexts
3. The common `EmptyState` component ensures visual and behavioral consistency

Sources: [website/src/pages/404.tsx:8-44](), [website/src/pages/500.tsx:7-43](), [website/src/components/EmptyState.tsx:6-34]()

---

# Page: Backend API

# Backend API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/alembic/versions/2023_01_10_1733-846cc08ac79f_add_enabled_deleted_notes_fields_to_user.py](backend/alembic/versions/2023_01_10_1733-846cc08ac79f_add_enabled_deleted_notes_fields_to_user.py)
- [backend/alembic/versions/2023_01_12_0119-befa42582ea4_remove_accepted_messages_from_message_.py](backend/alembic/versions/2023_01_12_0119-befa42582ea4_remove_accepted_messages_from_message_.py)
- [backend/alembic/versions/2023_02_01_1010-f60958968ff8_add_won_prompt_lottery_date_to_mts.py](backend/alembic/versions/2023_02_01_1010-f60958968ff8_add_won_prompt_lottery_date_to_mts.py)
- [backend/main.py](backend/main.py)
- [backend/oasst_backend/api/deps.py](backend/oasst_backend/api/deps.py)
- [backend/oasst_backend/api/v1/api.py](backend/oasst_backend/api/v1/api.py)
- [backend/oasst_backend/api/v1/frontend_messages.py](backend/oasst_backend/api/v1/frontend_messages.py)
- [backend/oasst_backend/api/v1/frontend_users.py](backend/oasst_backend/api/v1/frontend_users.py)
- [backend/oasst_backend/api/v1/leaderboards.py](backend/oasst_backend/api/v1/leaderboards.py)
- [backend/oasst_backend/api/v1/messages.py](backend/oasst_backend/api/v1/messages.py)
- [backend/oasst_backend/api/v1/tasks.py](backend/oasst_backend/api/v1/tasks.py)
- [backend/oasst_backend/api/v1/users.py](backend/oasst_backend/api/v1/users.py)
- [backend/oasst_backend/api/v1/utils.py](backend/oasst_backend/api/v1/utils.py)
- [backend/oasst_backend/config.py](backend/oasst_backend/config.py)
- [backend/oasst_backend/database.py](backend/oasst_backend/database.py)
- [backend/oasst_backend/models/db_payload.py](backend/oasst_backend/models/db_payload.py)
- [backend/oasst_backend/models/message.py](backend/oasst_backend/models/message.py)
- [backend/oasst_backend/models/message_tree_state.py](backend/oasst_backend/models/message_tree_state.py)
- [backend/oasst_backend/models/user.py](backend/oasst_backend/models/user.py)
- [backend/oasst_backend/prompt_repository.py](backend/oasst_backend/prompt_repository.py)
- [backend/oasst_backend/task_repository.py](backend/oasst_backend/task_repository.py)
- [backend/oasst_backend/tree_manager.py](backend/oasst_backend/tree_manager.py)
- [backend/oasst_backend/user_repository.py](backend/oasst_backend/user_repository.py)
- [backend/oasst_backend/user_stats_repository.py](backend/oasst_backend/user_stats_repository.py)
- [oasst-shared/oasst_shared/exceptions/oasst_api_error.py](oasst-shared/oasst_shared/exceptions/oasst_api_error.py)
- [oasst-shared/oasst_shared/schemas/protocol.py](oasst-shared/oasst_shared/schemas/protocol.py)

</details>



The Backend API is the central component of the Open Assistant system that facilitates communication between the web frontend and the database. It manages users, tasks, message trees, and provides the infrastructure for data collection and model training. This page documents the architecture, key components, and functionality of the backend API.

For information about the Web Frontend, see [Web Frontend](#2), and for the Inference API, see [Inference System](#4).

## Architecture Overview

The Backend API is built with FastAPI and uses PostgreSQL as its database. It serves as the bridge between users interacting with the frontend and the data used for training models.

```mermaid
flowchart TD
    subgraph "Backend API System"
        APIEndpoints["API Endpoints"] --> Repositories
        Repositories --> TreeManager["Tree Manager"]
        TaskFlow["Task Distribution System"]
        Repositories --> Database[("PostgreSQL Database")]
    end

    WebFrontend["Web Frontend"] -->|"REST API calls"| APIEndpoints
    WebFrontend -->|"User Tasks & Responses"| TaskFlow
    TaskFlow --> Repositories
    TreeManager --> Database
    Database --> DataExport["Data Export for Training"]
```

Sources:
- [backend/main.py:34-36]()
- [backend/oasst_backend/api/v1/api.py:1-30]()
- [backend/oasst_backend/database.py:1-15]()

## Core Components

The Backend API consists of several key components that work together to manage data and process requests.

```mermaid
flowchart TD
    subgraph "API Endpoints"
        TasksAPI["Tasks API\n/api/v1/tasks"]
        MessagesAPI["Messages API\n/api/v1/messages"]
        UsersAPI["Users API\n/api/v1/users"]
        LeaderboardAPI["Leaderboard API\n/api/v1/leaderboards"]
        OtherAPIs["Other APIs"]
    end

    subgraph "Repositories"
        PromptRepository["PromptRepository\nManages messages & prompts"]
        UserRepository["UserRepository\nManages users"]
        TaskRepository["TaskRepository\nManages tasks"]
    end

    subgraph "Core Services"
        TreeManager["TreeManager\nManages conversation trees"]
        UserStatsRepository["UserStatsRepository\nHandles statistics & leaderboards"]
    end

    TasksAPI --> TaskRepository
    MessagesAPI --> PromptRepository
    UsersAPI --> UserRepository
    LeaderboardAPI --> UserStatsRepository

    PromptRepository --> TreeManager
    TaskRepository --> TreeManager
    
    TreeManager --> Database[("PostgreSQL")]
    PromptRepository --> Database
    TaskRepository --> Database
    UserRepository --> Database
    UserStatsRepository --> Database
```

Sources:
- [backend/oasst_backend/api/v1/api.py:1-30]()
- [backend/oasst_backend/prompt_repository.py:59-65]()
- [backend/oasst_backend/tree_manager.py:152-164]()
- [backend/oasst_backend/user_repository.py:17-23]()
- [backend/oasst_backend/user_stats_repository.py:95-101]()

### Main Repositories

1. **PromptRepository**: Manages messages and conversation data
   - Stores messages, handles replies, and manages message trees
   - Methods for retrieving conversations and message trees

2. **UserRepository**: Manages user data
   - Creates and updates user records
   - Authenticates users and manages user permissions

3. **TaskRepository**: Manages task distribution
   - Creates tasks for users
   - Tracks task status and completion
   - Handles task expiration

4. **TreeManager**: Core service that manages the lifecycle of conversation trees
   - Controls message tree state transitions
   - Handles task selection logic
   - Manages quality control for conversations

Sources:
- [backend/oasst_backend/prompt_repository.py:59-106]()
- [backend/oasst_backend/user_repository.py:17-23]()
- [backend/oasst_backend/task_repository.py:36-49]()
- [backend/oasst_backend/tree_manager.py:152-164]()

## Database Models

The Backend API uses several key database models to represent and store data.

| Model | Description | Key Fields |
|-------|-------------|------------|
| User | Represents a system user | id, username, auth_method, display_name, enabled, deleted |
| Message | Represents a message in a conversation | id, parent_id, message_tree_id, user_id, role, text, lang |
| MessageTreeState | Tracks the state of a conversation tree | message_tree_id, state, active, goal_tree_size |
| Task | Represents a task assigned to a user | id, user_id, message_tree_id, parent_message_id, done, ack |
| ApiClient | Represents a client application | id, api_key, description, trusted |

Sources:
- [backend/oasst_backend/models/user.py:11-63]()
- [backend/oasst_backend/models/message.py:18-102]()
- [backend/oasst_backend/models/message_tree_state.py:75-89]()
- [backend/oasst_backend/models/db_payload.py:8-49]()

## API Endpoints

### Tasks API

The Tasks API is responsible for distributing and managing tasks for users.

#### Request a Task
```
POST /api/v1/tasks/
```
- Creates a new task based on availability
- Returns a task for the client to complete
- Handled by `request_task()` in tasks.py

#### Check Task Availability
```
POST /api/v1/tasks/availability
```
- Returns a count of available tasks by type
- Handled by `tasks_availability()` in tasks.py

#### Task Acknowledgment
```
POST /api/v1/tasks/{task_id}/ack
```
- Client acknowledges receipt of a task
- Associates a frontend message ID with the task
- Handled by `tasks_acknowledge()` in tasks.py

#### Submit Task Interaction
```
POST /api/v1/tasks/interaction
```
- Client submits an interaction for a task (reply, rating, ranking, label)
- Handled by `tasks_interaction()` in tasks.py

Sources:
- [backend/oasst_backend/api/v1/tasks.py:21-57]()
- [backend/oasst_backend/api/v1/tasks.py:84-103]()
- [backend/oasst_backend/api/v1/tasks.py:106-133]()
- [backend/oasst_backend/api/v1/tasks.py:159-186]()

### Messages API

The Messages API handles retrieval and manipulation of messages and conversations.

#### Query Messages
```
GET /api/v1/messages/
```
- Retrieves messages based on query parameters
- Handled by `query_messages()` in messages.py

#### Get Message
```
GET /api/v1/messages/{message_id}
```
- Retrieves a specific message by ID
- Handled by `get_message()` in messages.py

#### Get Conversation
```
GET /api/v1/messages/{message_id}/conversation
```
- Retrieves a conversation starting from a message
- Handled by `get_conv()` in messages.py

#### Get Message Tree
```
GET /api/v1/messages/{message_id}/tree
```
- Retrieves an entire message tree
- Handled by `get_tree()` in messages.py

#### Delete Message
```
DELETE /api/v1/messages/{message_id}
```
- Marks a message as deleted
- Handled by `mark_message_deleted()` in messages.py

Sources:
- [backend/oasst_backend/api/v1/messages.py:22-56]()
- [backend/oasst_backend/api/v1/messages.py:149-162]()
- [backend/oasst_backend/api/v1/messages.py:165-179]()
- [backend/oasst_backend/api/v1/messages.py:182-200]()
- [backend/oasst_backend/api/v1/messages.py:318-327]()

### Users API

The Users API handles user management operations.

#### Get Users
```
GET /api/v1/users/by_username
GET /api/v1/users/by_display_name
GET /api/v1/users/cursor
```
- Retrieves users based on query parameters
- Handled by various functions in users.py

#### Get User
```
GET /api/v1/users/{user_id}
```
- Retrieves a specific user by ID
- Handled by `get_user()` in users.py

#### Update User
```
PUT /api/v1/users/{user_id}
```
- Updates a user's information
- Handled by `update_user()` in users.py

#### Delete User
```
DELETE /api/v1/users/{user_id}
```
- Marks a user as deleted
- Handled by `delete_user()` in users.py

Sources:
- [backend/oasst_backend/api/v1/users.py:21-47]()
- [backend/oasst_backend/api/v1/users.py:50-76]()
- [backend/oasst_backend/api/v1/users.py:173-185]()
- [backend/oasst_backend/api/v1/users.py:188-203]()
- [backend/oasst_backend/api/v1/users.py:206-217]()

## Authentication and Authorization

The Backend API uses API keys for authentication. Keys are passed either as a query parameter (`api_key`) or as a header (`X-API-Key`).

```mermaid
flowchart TD
    Client["API Client"] -->|"Request with API Key"| APIKeyValidation["API Key Validation"]
    APIKeyValidation -->|"Valid API Key"| APIClientLookup["API Client Lookup"]
    APIClientLookup -->|"Trusted Client"| FullAccess["Full API Access"]
    APIClientLookup -->|"Regular Client"| LimitedAccess["Limited API Access"]
    APIKeyValidation -->|"Invalid API Key"| Error["401 Unauthorized"]
```

The API distinguishes between two types of clients:
- **Trusted clients**: Have full access to all endpoints, including administrative functions
- **Regular clients**: Have limited access to certain endpoints

Authentication is handled by the `api_auth()` function in `deps.py`, which validates the API key and returns the corresponding `ApiClient` record.

The system also implements rate limiting using Redis to prevent abuse.

Sources:
- [backend/oasst_backend/api/deps.py:31-39]()
- [backend/oasst_backend/api/deps.py:92-105]()
- [backend/oasst_backend/api/deps.py:115-126]()
- [backend/main.py:111-132]()

## Task Distribution and Processing

The task distribution system is a core part of the Backend API, responsible for assigning appropriate tasks to users and processing their responses.

```mermaid
sequenceDiagram
    participant WebFrontend as "Web Frontend"
    participant TasksAPI as "Tasks API"
    participant TreeManager as "Tree Manager"
    participant PromptRepo as "Prompt Repository"
    participant Database as "Database"
    
    WebFrontend->>TasksAPI: POST /api/v1/tasks/
    TasksAPI->>TreeManager: next_task()
    TreeManager->>Database: Query available tasks
    Database-->>TreeManager: Task data
    TreeManager->>TreeManager: Determine appropriate task type
    TreeManager-->>TasksAPI: Task object
    TasksAPI-->>WebFrontend: Task object
    
    WebFrontend->>TasksAPI: POST /api/v1/tasks/{task_id}/ack
    TasksAPI->>Database: Update task status
    Database-->>TasksAPI: Confirmation
    TasksAPI-->>WebFrontend: 204 No Content
    
    WebFrontend->>TasksAPI: POST /api/v1/tasks/interaction
    TasksAPI->>TreeManager: handle_interaction()
    TreeManager->>PromptRepo: Store interaction
    PromptRepo->>Database: Update database
    Database-->>PromptRepo: Confirmation
    PromptRepo-->>TreeManager: Success
    TreeManager-->>TasksAPI: Task Done
    TasksAPI-->>WebFrontend: Task Done response
```

The task distribution process includes:

1. **Task Request**: Client requests a task via the Tasks API
2. **Task Selection**: TreeManager determines the appropriate task type based on:
   - Available message trees
   - User's role and capabilities
   - System priorities (e.g., prioritizing ranking tasks)
3. **Task Creation**: A task is created and returned to the client
4. **Task Acknowledgment**: Client acknowledges the task to indicate it's being worked on
5. **Task Interaction**: Client submits a response to the task
6. **Interaction Processing**: The interaction is processed and stored in the database

Sources:
- [backend/oasst_backend/api/v1/tasks.py:56-81]()
- [backend/oasst_backend/tree_manager.py:408-721]()
- [backend/oasst_backend/api/v1/tasks.py:159-186]()
- [backend/oasst_backend/tree_manager.py:723-822]()

## Message Tree Management

Message trees are a fundamental concept in Open Assistant, representing conversations with multiple branches. The TreeManager component manages the lifecycle of these trees.

```mermaid
stateDiagram-v2
    [*] --> INITIAL_PROMPT_REVIEW: "New Prompt Created"
    INITIAL_PROMPT_REVIEW --> PROMPT_LOTTERY_WAITING: "Passed Initial Review"
    INITIAL_PROMPT_REVIEW --> ABORTED_LOW_GRADE: "Failed Review"
    PROMPT_LOTTERY_WAITING --> GROWING: "Selected in Prompt Lottery"
    GROWING --> RANKING: "Sufficient Replies"
    RANKING --> READY_FOR_SCORING: "Sufficient Rankings"
    READY_FOR_SCORING --> READY_FOR_EXPORT: "Scoring Completed"
    READY_FOR_SCORING --> SCORING_FAILED: "Scoring Error"
    GROWING --> ABORTED_LOW_GRADE: "Poor Quality"
    GROWING --> HALTED_BY_MODERATOR: "Moderator Action"
    RANKING --> HALTED_BY_MODERATOR: "Moderator Action"
```

Message tree states include:

1. **INITIAL_PROMPT_REVIEW**: A new prompt is created and awaiting review
2. **PROMPT_LOTTERY_WAITING**: Prompt passed review and is waiting to be selected
3. **GROWING**: The prompt is active and collecting replies
4. **RANKING**: The tree has sufficient replies and is collecting rankings
5. **READY_FOR_SCORING**: The tree has sufficient rankings and is ready for scoring
6. **READY_FOR_EXPORT**: The tree has been scored and is ready for export
7. **ABORTED_LOW_GRADE**: The tree was aborted due to low quality
8. **HALTED_BY_MODERATOR**: The tree was halted by a moderator

The TreeManager handles the logic for transitioning between these states based on user interactions and system criteria.

Sources:
- [backend/oasst_backend/models/message_tree_state.py:11-53]()
- [backend/oasst_backend/tree_manager.py:152-164]()
- [backend/oasst_backend/tree_manager.py:251-347]()

## Configuration and Settings

The Backend API is configured through the `Settings` class in `config.py`, which uses Pydantic's `BaseSettings` for environment variable parsing and validation.

Key configuration areas include:

1. **TreeManagerConfiguration**: Controls tree growth parameters
   - `max_active_trees`: Maximum number of concurrently active trees
   - `max_tree_depth`: Maximum depth of any message tree
   - `max_children_count`: Maximum number of children per message
   - `goal_tree_size`: Target number of messages per tree

2. **Database Configuration**
   - Connection parameters for PostgreSQL
   - Pool sizes and connection limits

3. **Authentication Settings**
   - API key configurations
   - JWT token settings

4. **Rate Limiting**
   - Limits for different API endpoints
   - Redis settings for rate limit enforcement

Sources:
- [backend/oasst_backend/config.py:8-156]()
- [backend/oasst_backend/config.py:159-287]()

## Error Handling

The Backend API implements a comprehensive error handling system using the `OasstError` class and `OasstErrorCode` enum.

```mermaid
flowchart TD
    Request["API Request"] --> Handling["Request Handling"]
    Handling -->|"Error occurs"| ErrorHandler["Error Handler"]
    ErrorHandler --> OasstError["OasstError\nCustom error type"]
    OasstError --> ErrorResponse["JSON Error Response\n{error_code, message}"]
    ErrorResponse --> Client["Client"]
```

Errors are returned as JSON objects with a standardized structure:
```json
{
  "error_code": 2001,
  "message": "Message with ID XYZ not found"
}
```

Common error codes include:
- Generic errors (0-1000): General system errors
- Task errors (1000-2000): Errors related to tasks
- Repository errors (2000-3000): Errors in data manipulation
- User errors (4000-5000): User-related errors

The error handling system ensures consistent error reporting across the API and helps clients handle errors appropriately.

Sources:
- [oasst-shared/oasst_shared/exceptions/oasst_api_error.py:5-109]()
- [backend/main.py:39-58]()

## Integration with Other System Components

The Backend API integrates with other major components of the Open Assistant system:

1. **Web Frontend**: The primary client of the Backend API
   - Requests tasks for users
   - Submits user interactions
   - Retrieves user and conversation data

2. **Model Training System**: Consumes data exported from the Backend API
   - Uses message trees for training models
   - Requires properly formatted and cleaned data

3. **Inference System**: A separate API for chat interactions
   - Shares some database models with the Backend API
   - Operates independently for real-time inference

The Backend API is designed to be the central data management system, providing structured data for both user interactions and model training.

Sources:
- [backend/oasst_backend/api/v1/api.py:1-30]()
- [backend/oasst_backend/tree_manager.py:152-164]()

## Summary

The Backend API is a robust FastAPI-based system that serves as the backbone of the Open Assistant platform. It handles user management, task distribution, and conversation tree management, providing the necessary infrastructure for collecting high-quality conversational data for training language models.

Key aspects include:
- RESTful API design with clear endpoint organization
- Comprehensive data models with PostgreSQL storage
- Sophisticated tree management system for conversation quality
- Authentication and authorization mechanisms
- Error handling and validation
- Integration with other system components

The Backend API is designed to scale and support the data collection and preparation needed for training high-quality assistant models.

---

# Page: Tree Manager

# Tree Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/alembic/versions/2023_01_10_1733-846cc08ac79f_add_enabled_deleted_notes_fields_to_user.py](backend/alembic/versions/2023_01_10_1733-846cc08ac79f_add_enabled_deleted_notes_fields_to_user.py)
- [backend/alembic/versions/2023_01_12_0119-befa42582ea4_remove_accepted_messages_from_message_.py](backend/alembic/versions/2023_01_12_0119-befa42582ea4_remove_accepted_messages_from_message_.py)
- [backend/alembic/versions/2023_02_01_1010-f60958968ff8_add_won_prompt_lottery_date_to_mts.py](backend/alembic/versions/2023_02_01_1010-f60958968ff8_add_won_prompt_lottery_date_to_mts.py)
- [backend/main.py](backend/main.py)
- [backend/oasst_backend/api/deps.py](backend/oasst_backend/api/deps.py)
- [backend/oasst_backend/api/v1/api.py](backend/oasst_backend/api/v1/api.py)
- [backend/oasst_backend/api/v1/frontend_messages.py](backend/oasst_backend/api/v1/frontend_messages.py)
- [backend/oasst_backend/api/v1/frontend_users.py](backend/oasst_backend/api/v1/frontend_users.py)
- [backend/oasst_backend/api/v1/leaderboards.py](backend/oasst_backend/api/v1/leaderboards.py)
- [backend/oasst_backend/api/v1/messages.py](backend/oasst_backend/api/v1/messages.py)
- [backend/oasst_backend/api/v1/tasks.py](backend/oasst_backend/api/v1/tasks.py)
- [backend/oasst_backend/api/v1/users.py](backend/oasst_backend/api/v1/users.py)
- [backend/oasst_backend/api/v1/utils.py](backend/oasst_backend/api/v1/utils.py)
- [backend/oasst_backend/config.py](backend/oasst_backend/config.py)
- [backend/oasst_backend/database.py](backend/oasst_backend/database.py)
- [backend/oasst_backend/models/db_payload.py](backend/oasst_backend/models/db_payload.py)
- [backend/oasst_backend/models/message.py](backend/oasst_backend/models/message.py)
- [backend/oasst_backend/models/message_tree_state.py](backend/oasst_backend/models/message_tree_state.py)
- [backend/oasst_backend/models/user.py](backend/oasst_backend/models/user.py)
- [backend/oasst_backend/prompt_repository.py](backend/oasst_backend/prompt_repository.py)
- [backend/oasst_backend/task_repository.py](backend/oasst_backend/task_repository.py)
- [backend/oasst_backend/tree_manager.py](backend/oasst_backend/tree_manager.py)
- [backend/oasst_backend/user_repository.py](backend/oasst_backend/user_repository.py)
- [backend/oasst_backend/user_stats_repository.py](backend/oasst_backend/user_stats_repository.py)
- [oasst-shared/oasst_shared/exceptions/oasst_api_error.py](oasst-shared/oasst_shared/exceptions/oasst_api_error.py)
- [oasst-shared/oasst_shared/schemas/protocol.py](oasst-shared/oasst_shared/schemas/protocol.py)

</details>



The Tree Manager is a core component of the Open Assistant backend that orchestrates the lifecycle of conversation trees. It manages the states of message trees, controls task distribution, processes user interactions, and ensures quality control through moderation and review mechanisms. The Tree Manager is central to how conversations grow and evolve within the Open Assistant system.

For information about how users interact with the system through API endpoints, see [Backend API](#3). For information about data export for model training, see [Data Export](#3.3).

## Overview

The Tree Manager operates as a coordinator between the frontend users, the conversation data, and the backend services. It implements a state machine for message trees and determines when and how trees transition between states, from initial prompt creation to final export for training data.

```mermaid
graph TD
    subgraph "External Systems"
        Frontend["Web Frontend"]
        TaskAPI["Task API"]
        UserSys["User System"]
    end

    subgraph "Tree Manager System"
        TreeMgr["TreeManager Class"]
        TreeConfig["TreeManagerConfiguration"]
        
        StateMachine["Message Tree State Machine"]
        TaskGen["Task Generation & Selection"]
        InteractionHandler["Interaction Handler"]
        PromptLottery["Prompt Lottery"]
        AutoMod["Auto Moderation"]
        
        TreeMgr --> StateMachine
        TreeMgr --> TaskGen
        TreeMgr --> InteractionHandler
        TreeMgr --> PromptLottery
        TreeMgr --> AutoMod
        TreeConfig --> TreeMgr
    end

    subgraph "Data Storage"
        Database[(PostgreSQL DB)]
        MessageTrees["Message Trees"]
        TreeStates["Tree States"]
        Messages["Messages"]
        TaskRepo["Task Repository"]
        Reviews["Message Reviews"]
    end

    Frontend <--> TaskAPI
    TaskAPI <--> TreeMgr
    UserSys <--> TreeMgr
    
    TreeMgr <--> Database
    Database --> MessageTrees
    Database --> TreeStates
    Database --> Messages
    Database --> TaskRepo
    Database --> Reviews
```

Sources:
- [backend/oasst_backend/tree_manager.py:1-151]()
- [backend/oasst_backend/config.py:8-156]()
- [backend/main.py:230-241]()

## Class Structure and Initialization

The Tree Manager is implemented as a class called `TreeManager` in the backend codebase. It requires a database session and a PromptRepository instance for initialization.

```mermaid
classDiagram
    class TreeManager {
        +__init__(db, prompt_repository, cfg)
        +determine_task_availability(lang)
        +next_task(desired_task_type, lang)
        +handle_interaction(interaction)
        +_prompt_lottery(lang, max_activate)
        +_auto_moderation(lang)
        +query_extendible_parents(lang)
        +query_prompts_need_review(lang)
        +query_replies_need_review(lang)
        +query_incomplete_rankings(lang)
        +query_reviews_for_message(message_id)
        +enter_low_grade_state(message_tree_id)
        +halt_tree(message_id, halt)
        +_calculate_acceptance(reviews)
    }
    
    class TreeManagerConfiguration {
        +max_active_trees: int
        +max_initial_prompt_review: int
        +max_tree_depth: int
        +max_children_count: int
        +num_prompter_replies: int
        +goal_tree_size: int
        +num_reviews_initial_prompt: int
        +num_reviews_reply: int
        +auto_mod_enabled: bool
        +acceptance_threshold_initial_prompt: float
        +acceptance_threshold_reply: float
    }
    
    class PromptRepository {
        +db: Session
        +api_client: ApiClient
        +user: User
        +task_repository: TaskRepository
    }
    
    TreeManager --> TreeManagerConfiguration: uses
    TreeManager --> PromptRepository: uses
```

Sources:
- [backend/oasst_backend/tree_manager.py:152-162]()
- [backend/oasst_backend/config.py:8-156]()
- [backend/oasst_backend/prompt_repository.py:59-91]()

## Message Tree State Machine

The Tree Manager implements a state machine for message trees, with well-defined states and transitions. Each message tree progresses through these states based on user interactions and system decisions.

```mermaid
stateDiagram-v2
    [*] --> INITIAL_PROMPT_REVIEW: New prompt created
    
    INITIAL_PROMPT_REVIEW --> GROWING: Passed reviews 
    INITIAL_PROMPT_REVIEW --> PROMPT_LOTTERY_WAITING: Passed reviews, quota full
    INITIAL_PROMPT_REVIEW --> ABORTED_LOW_GRADE: Failed reviews
    
    PROMPT_LOTTERY_WAITING --> GROWING: Selected in lottery
    
    GROWING --> RANKING: Goal tree size reached
    GROWING --> ABORTED_LOW_GRADE: Too many poor quality messages
    
    RANKING --> READY_FOR_SCORING: Required rankings collected
    
    READY_FOR_SCORING --> READY_FOR_EXPORT: Scoring successful
    READY_FOR_SCORING --> SCORING_FAILED: Scoring exception
    
    ABORTED_LOW_GRADE --> [*]
    HALTED_BY_MODERATOR --> [*]
    READY_FOR_EXPORT --> [*]
    SCORING_FAILED --> [*]
    
    state INITIAL_PROMPT_REVIEW {
        [*] --> GatherReviews
        GatherReviews --> CheckReviews
        CheckReviews --> [*]: num_reviews >= threshold
    }
    
    state GROWING {
        [*] --> CollectReplies
        CollectReplies --> ReviewReplies
        ReviewReplies --> [*]: tree_size >= goal_size
    }
    
    state RANKING {
        [*] --> GatherRankings
        GatherRankings --> [*]: all_nodes_ranked
    }
    
    ANY --> HALTED_BY_MODERATOR: Moderator action
```

Sources:
- [backend/oasst_backend/models/message_tree_state.py:1-72]()
- [backend/oasst_backend/tree_manager.py:210-347]()
- [backend/oasst_backend/tree_manager.py:723-823]()

## Task Generation and Assignment

The Tree Manager is responsible for generating tasks for users based on the current state of the system and user preferences. It determines what types of tasks are available and selects the most appropriate task for a user.

```mermaid
flowchart TD
    Start["next_task()"] --> CheckUser["Check user is enabled"]
    CheckUser --> RunLottery["Run prompt lottery"]
    RunLottery --> CheckPending["Check user's pending tasks"]
    
    CheckPending --> TooMany{"Too many\npending tasks?"} 
    TooMany -->|Yes| Error["Raise OasstError:\nToo many pending tasks"]
    
    TooMany -->|No| QueryData["Query necessary data:\n- prompts needing review\n- replies needing review\n- extendible parents\n- incomplete rankings"]
    
    QueryData --> TypeRequested{"Specific task\ntype requested?"}
    
    TypeRequested -->|Yes| CheckAvailability["Check if requested\ntask type is available"]
    TypeRequested -->|No| RandomSelection["Use weighted random\nselection algorithm"]
    
    CheckAvailability --> Available{"Task type\navailable?"}
    Available -->|No| TypeError["Raise OasstError:\nRequested type not available"]
    Available -->|Yes| SelectTask["Select specific task"]
    
    RandomSelection --> SelectTask
    
    SelectTask --> GenerateTask["Generate appropriate\ntask object"]
    GenerateTask --> Return["Return task"]
```

Sources:
- [backend/oasst_backend/tree_manager.py:408-721]()
- [backend/oasst_backend/tree_manager.py:170-207]()
- [backend/oasst_backend/api/v1/tasks.py:21-81]()

## Task Availability Determination

The Tree Manager determines which tasks are available based on the current state of message trees, user roles, and system configuration.

```mermaid
flowchart TD
    Start["determine_task_availability()"] --> CheckUser["Check user is enabled"]
    CheckUser --> RunLottery["Run prompt lottery"]
    RunLottery --> AutoMod["Run auto moderation"]
    
    AutoMod --> QueryData["Query system state:\n- extendible parents\n- prompts needing review\n- replies needing review\n- incomplete rankings"]
    
    QueryData --> CountTasks["Count available tasks\nby type"]
    
    CountTasks --> InitialPrompts["initial_prompt count"]
    CountTasks --> PrompterReplies["prompter_reply count"]
    CountTasks --> AssistantReplies["assistant_reply count"]
    CountTasks --> RankPrompterReplies["rank_prompter_replies count"]
    CountTasks --> RankAssistantReplies["rank_assistant_replies count"]
    CountTasks --> LabelInitialPrompt["label_initial_prompt count"]
    CountTasks --> LabelAssistantReply["label_assistant_reply count"]
    CountTasks --> LabelPrompterReply["label_prompter_reply count"]
    
    InitialPrompts --> RandomCount["random count\n(sum of all available)"]
    PrompterReplies --> RandomCount
    AssistantReplies --> RandomCount
    RankPrompterReplies --> RandomCount
    RankAssistantReplies --> RandomCount
    LabelInitialPrompt --> RandomCount
    LabelAssistantReply --> RandomCount
    LabelPrompterReply --> RandomCount
    
    RandomCount --> Return["Return counts dictionary"]
```

Sources:
- [backend/oasst_backend/tree_manager.py:373-397]()
- [backend/oasst_backend/tree_manager.py:209-269]()
- [backend/oasst_backend/api/v1/tasks.py:84-103]()

## Interaction Handling

The Tree Manager processes user interactions such as text replies, ratings, rankings, and text labels. It updates the message trees accordingly and may trigger state transitions.

```mermaid
flowchart TD
    Start["handle_interaction()"] --> CheckUser["Check user is enabled"]
    
    CheckUser --> InteractionType{"What type of\ninteraction?"}
    
    InteractionType -->|TextReplyToMessage| HandleTextReply["Store text reply\nUpdate tree if needed"]
    InteractionType -->|MessageRating| HandleRating["Store rating"]
    InteractionType -->|MessageRanking| HandleRanking["Store ranking\nCheck for scoring state"]
    InteractionType -->|TextLabels| HandleLabels["Store text labels\nUpdate message review counts\nCheck for state transitions"]
    
    HandleTextReply --> UpdateFlags["Update feature extraction\nand toxicity flags"]
    HandleRanking --> CheckScoring["Check condition for\nscoring state"]
    HandleLabels --> CalculateAcceptance["Calculate acceptance\nbased on reviews"]
    
    CalculateAcceptance --> EnoughReviews{"Enough\nreviews?"}
    EnoughReviews -->|Yes| AcceptanceCheck{"Meets acceptance\nthreshold?"}
    
    AcceptanceCheck -->|Yes| MarkAccepted["Mark message as accepted"]
    AcceptanceCheck -->|No| MarkRejected["Mark message as rejected"]
    
    MarkAccepted --> CheckStateTransitions["Check for state transitions"]
    MarkRejected --> CheckStateTransitions
    
    CheckStateTransitions --> Return["Return task"]
```

Sources:
- [backend/oasst_backend/tree_manager.py:723-823]()
- [backend/oasst_backend/api/v1/tasks.py:159-186]()
- [backend/oasst_backend/prompt_repository.py:215-334]()
- [backend/oasst_backend/prompt_repository.py:365-465]()
- [backend/oasst_backend/prompt_repository.py:524-638]()

## Prompt Lottery

The Tree Manager implements a "prompt lottery" system to manage which initial prompts get developed into full conversation trees. This helps control the number of active trees and ensures quality.

```mermaid
flowchart TD
    Start["_prompt_lottery()"] --> CheckStats["Get tree counts by state"]
    
    CheckStats --> CalculateQuotas["Calculate:\n- remaining lottery entries\n- remaining prompt review\n- missing growing trees"]
    
    CalculateQuotas --> NeedMore{"Need more\ngrowing trees?"}
    NeedMore -->|No| ReturnCounts["Return count of\nmissing trees"]
    
    NeedMore -->|Yes| SelectAuthors["Query distinct authors\nwith waiting prompts"]
    
    SelectAuthors --> AuthorsFound{"Any authors\nfound?"}
    AuthorsFound -->|No| ReturnCounts
    
    AuthorsFound -->|Yes| WeightAuthors["Calculate weights\nbased on author quality"]
    
    WeightAuthors --> SelectRandomAuthor["Select random author\nbased on weights"]
    
    SelectRandomAuthor --> SelectPrompt["Select random prompt\nfrom author"]
    
    SelectPrompt --> PromptFound{"Prompt\nfound?"}
    PromptFound -->|No| ReturnCounts
    
    PromptFound -->|Yes| ActivateTree["Set tree state to GROWING\nSet active flag to true\nSet won_prompt_lottery_date"]
    
    ActivateTree --> IncrementCount["Increment activated count"]
    
    IncrementCount --> MaxReached{"Reached\nmax_activate?"}
    MaxReached -->|Yes| ReturnCounts
    MaxReached -->|No| NeedMore
```

Sources:
- [backend/oasst_backend/tree_manager.py:251-347]()
- [backend/main.py:230-241]()

## Auto Moderation

The Tree Manager includes an automatic moderation system that can take action on problematic content based on user feedback without requiring human moderator intervention.

```mermaid
flowchart TD
    Start["_auto_moderation()"] --> EnabledCheck{"auto_mod_enabled?"}
    
    EnabledCheck -->|No| End["Return"]
    EnabledCheck -->|Yes| QueryBad["Query messages with\nbad reactions"]
    
    QueryBad --> ProcessEach["For each bad message"]
    
    ProcessEach --> RedFlagCheck{"Red flags >=\nauto_mod_red_flags?"}
    
    RedFlagCheck -->|Yes| IsRootCheck{"Is root\nmessage?"}
    
    IsRootCheck -->|Yes| HaltTree["Halt tree:\nSet state to ABORTED_LOW_GRADE"]
    IsRootCheck -->|No| DeleteMessage["Mark message and\nchildren as deleted"]
    
    RedFlagCheck -->|No| SkipReplyCheck{"Skip replies >=\nauto_mod_max_skip_reply?"}
    
    SkipReplyCheck -->|Yes| HaltSkipTree["Halt tree:\nSet state to HALTED_BY_MODERATOR"]
    SkipReplyCheck -->|No| NextMessage["Process next message"]
    
    HaltTree --> NextMessage
    DeleteMessage --> NextMessage
    HaltSkipTree --> NextMessage
    
    NextMessage --> ProcessEach
    
    ProcessEach --> End
```

Sources:
- [backend/oasst_backend/tree_manager.py:348-372]()
- [backend/oasst_backend/config.py:43-53]()

## Message Review and Acceptance

The Tree Manager evaluates message quality through user reviews and determines if messages meet the quality thresholds to be accepted.

```mermaid
flowchart TD
    Start["_calculate_acceptance()"] --> InitScores["Initialize score categories"]
    
    InitScores --> ProcessReviews["Process each review"]
    
    ProcessReviews --> GetLabels["Extract labels from review"]
    
    GetLabels --> ProcessLabels["Process each label"]
    
    ProcessLabels --> IsSpam{"Is spam\nlabel?"}
    IsSpam -->|Yes| IncrementSpam["Increment spam count"]
    
    IsSpam -->|No| IsQuality{"Is quality\nlabel?"}
    IsQuality -->|Yes| AddQualityScore["Add to quality scores"]
    
    ProcessLabels --> NextLabel["Process next label"]
    IncrementSpam --> NextLabel
    AddQualityScore --> NextLabel
    
    NextLabel --> ProcessLabels
    
    ProcessReviews --> NextReview["Process next review"]
    ProcessLabels --> NextReview
    
    NextReview --> ProcessReviews
    
    ProcessReviews --> CalculateFinal["Calculate final acceptance score:\n1. Spam penalty\n2. Average quality\n3. Lang mismatch check"]
    
    CalculateFinal --> Return["Return acceptance score"]
```

Sources:
- [backend/oasst_backend/tree_manager.py:723-823]()
- [backend/oasst_backend/prompt_repository.py:524-638]()
- [backend/oasst_backend/config.py:63-67]()

## Configuration Parameters

The Tree Manager's behavior is controlled by a comprehensive set of configuration parameters defined in the `TreeManagerConfiguration` class.

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `max_active_trees` | Maximum number of concurrently active message trees | 10 |
| `max_initial_prompt_review` | Maximum number of initial prompts under review | 100 |
| `max_tree_depth` | Maximum depth of message tree | 3 |
| `max_children_count` | Maximum number of reply messages per tree node | 3 |
| `goal_tree_size` | Total number of messages to gather per tree | 12 |
| `num_reviews_initial_prompt` | Number of peer reviews to collect for initial prompts | 3 |
| `num_reviews_reply` | Number of peer reviews to collect per reply | 3 |
| `auto_mod_enabled` | Flag to enable/disable auto moderation | True |
| `auto_mod_max_skip_reply` | Auto-halt threshold for skip replies | 25 |
| `auto_mod_red_flags` | Auto-delete/halt threshold for red flags | 4 |
| `acceptance_threshold_initial_prompt` | Threshold for accepting an initial prompt | 0.6 |
| `acceptance_threshold_reply` | Threshold for accepting a reply | 0.6 |
| `p_lonely_child_extension` | Probability to extend parents with few children | 0.75 |
| `max_pending_tasks_per_user` | Maximum number of pending tasks per user | 8 |

Sources:
- [backend/oasst_backend/config.py:8-156]()
- [backend/oasst_backend/tree_manager.py:152-162]()

## Integration with API Endpoints

The Tree Manager is primarily accessed through the tasks API endpoints provided by the FastAPI router.

```mermaid
flowchart TD
    Client["API Client"] --> TasksRouter["Tasks Router"]
    
    TasksRouter --> RequestTask["/tasks/ (POST)"]
    TasksRouter --> TasksAvailability["/tasks/availability (POST)"]
    TasksRouter --> TasksAcknowledge["/tasks/{task_id}/ack (POST)"]
    TasksRouter --> TasksNack["/tasks/{task_id}/nack (POST)"]
    TasksRouter --> TasksInteraction["/tasks/interaction (POST)"]
    
    RequestTask --> TreeManager["TreeManager.next_task()"]
    TasksAvailability --> TreeManager["TreeManager.determine_task_availability()"]
    TasksInteraction --> TreeManager["TreeManager.handle_interaction()"]
    
    TreeManager --> PromptRepository["PromptRepository"]
    TreeManager --> TaskRepository["TaskRepository"]
    
    PromptRepository --> Database[(PostgreSQL DB)]
    TaskRepository --> Database
```

Sources:
- [backend/oasst_backend/api/v1/tasks.py:1-198]()
- [backend/oasst_backend/api/v1/api.py:1-30]()
- [backend/main.py:305-306]()

## Tree Progression Example

Here's a typical progression of a message tree through the system:

1. A user creates an initial prompt.
2. The prompt enters `INITIAL_PROMPT_REVIEW` state.
3. Other users review the prompt through labeling tasks.
4. If the prompt receives sufficient positive reviews, it enters `PROMPT_LOTTERY_WAITING` state.
5. When selected in the prompt lottery, it transitions to `GROWING` state.
6. Multiple users contribute replies to the conversation, forming a tree structure.
7. When the tree reaches its goal size, it transitions to `RANKING` state.
8. Users rank different replies at each branching point.
9. Once sufficient rankings are collected, it transitions to `READY_FOR_SCORING`.
10. The scoring algorithm computes final quality scores.
11. The tree enters `READY_FOR_EXPORT` state, making it available for training datasets.

This progression ensures that only high-quality, well-structured conversations are used for model training.

Sources:
- [backend/oasst_backend/tree_manager.py:723-823]()
- [backend/oasst_backend/models/message_tree_state.py:11-72]()

## Debugging and Maintenance

The Tree Manager includes several methods for debugging and maintaining the system:

1. `ensure_tree_states()`: Ensures all message trees have a valid state.
2. `retry_scoring_failed_message_trees()`: Retries scoring for trees in the SCORING_FAILED state.
3. `tree_counts_by_state_stats()`: Provides statistics on the number of trees in each state.

There's also a scheduled task in the main application that runs `halt_prompts_of_disabled_users()` periodically to prevent disabled users' prompts from entering the active system.

Sources:
- [backend/main.py:230-241]()
- [backend/main.py:287-304]()
- [backend/oasst_backend/tree_manager.py:125-149]()
- [backend/main.py:312-325]()

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/alembic/versions/2023_01_10_1733-846cc08ac79f_add_enabled_deleted_notes_fields_to_user.py](backend/alembic/versions/2023_01_10_1733-846cc08ac79f_add_enabled_deleted_notes_fields_to_user.py)
- [backend/alembic/versions/2023_01_12_0119-befa42582ea4_remove_accepted_messages_from_message_.py](backend/alembic/versions/2023_01_12_0119-befa42582ea4_remove_accepted_messages_from_message_.py)
- [backend/alembic/versions/2023_02_01_1010-f60958968ff8_add_won_prompt_lottery_date_to_mts.py](backend/alembic/versions/2023_02_01_1010-f60958968ff8_add_won_prompt_lottery_date_to_mts.py)
- [backend/main.py](backend/main.py)
- [backend/oasst_backend/api/deps.py](backend/oasst_backend/api/deps.py)
- [backend/oasst_backend/api/v1/api.py](backend/oasst_backend/api/v1/api.py)
- [backend/oasst_backend/api/v1/frontend_messages.py](backend/oasst_backend/api/v1/frontend_messages.py)
- [backend/oasst_backend/api/v1/frontend_users.py](backend/oasst_backend/api/v1/frontend_users.py)
- [backend/oasst_backend/api/v1/leaderboards.py](backend/oasst_backend/api/v1/leaderboards.py)
- [backend/oasst_backend/api/v1/messages.py](backend/oasst_backend/api/v1/messages.py)
- [backend/oasst_backend/api/v1/tasks.py](backend/oasst_backend/api/v1/tasks.py)
- [backend/oasst_backend/api/v1/users.py](backend/oasst_backend/api/v1/users.py)
- [backend/oasst_backend/api/v1/utils.py](backend/oasst_backend/api/v1/utils.py)
- [backend/oasst_backend/config.py](backend/oasst_backend/config.py)
- [backend/oasst_backend/database.py](backend/oasst_backend/database.py)
- [backend/oasst_backend/models/db_payload.py](backend/oasst_backend/models/db_payload.py)
- [backend/oasst_backend/models/message.py](backend/oasst_backend/models/message.py)
- [backend/oasst_backend/models/message_tree_state.py](backend/oasst_backend/models/message_tree_state.py)
- [backend/oasst_backend/models/user.py](backend/oasst_backend/models/user.py)
- [backend/oasst_backend/prompt_repository.py](backend/oasst_backend/prompt_repository.py)
- [backend/oasst_backend/task_repository.py](backend/oasst_backend/task_repository.py)
- [backend/oasst_backend/tree_manager.py](backend/oasst_backend/tree_manager.py)
- [backend/oasst_backend/user_repository.py](backend/oasst_backend/user_repository.py)
- [backend/oasst_backend/user_stats_repository.py](backend/oasst_backend/user_stats_repository.py)
- [oasst-shared/oasst_shared/exceptions/oasst_api_error.py](oasst-shared/oasst_shared/exceptions/oasst_api_error.py)
- [oasst-shared/oasst_shared/schemas/protocol.py](oasst-shared/oasst_shared/schemas/protocol.py)
- [text-frontend/__main__.py](text-frontend/__main__.py)

</details>



This document provides a comprehensive overview of the API endpoints in the Open Assistant backend. These REST API endpoints serve as the interface between frontend clients and the backend database. The document focuses on the routes, their functionality, authentication mechanisms, and request/response patterns. For specific information about the tree manager system that governs task allocation logic, see [Tree Manager](#3.1).

## Overview

The Open Assistant API is built using FastAPI, with endpoints organized around core functionalities like task management, message trees, user management, and statistics. The API follows RESTful principles with JSON-based communication.

### API Structure

```mermaid
graph TD
    Client["Client Applications"] -->|"HTTP Requests"| API["API Layer (/api/v1/)"]
    
    subgraph "API Endpoints"
        API --> TasksAPI["Tasks API (/tasks)"]
        API --> MessagesAPI["Messages API (/messages)"]
        API --> FrontendMessagesAPI["Frontend Messages API\n(/frontend_messages)"]
        API --> UsersAPI["Users API (/users)"]
        API --> FrontendUsersAPI["Frontend Users API\n(/frontend_users)"]
        API --> StatsAPI["Stats API (/stats)"]
        API --> LeaderboardsAPI["Leaderboards API\n(/leaderboards)"]
    end
    
    subgraph "Service Layer"
        TasksAPI --> TreeManager["TreeManager"]
        MessagesAPI --> PromptRepo["PromptRepository"]
        FrontendMessagesAPI --> PromptRepo
        UsersAPI --> UserRepo["UserRepository"]
        FrontendUsersAPI --> UserRepo
        FrontendUsersAPI --> PromptRepo
        LeaderboardsAPI --> UserStatsRepo["UserStatsRepository"]
        StatsAPI --> CachedStatsRepo["CachedStatsRepository"]
        
        TreeManager --> PromptRepo
        PromptRepo --> TaskRepo["TaskRepository"]
    end
    
    subgraph "Data Layer"
        PromptRepo --> Database[(PostgreSQL)]
        UserRepo --> Database
        TaskRepo --> Database
        UserStatsRepo --> Database
        CachedStatsRepo --> Database
    end
```

Sources: [backend/main.py:35-39](), [backend/oasst_backend/api/v1/api.py:1-30]()

### API Path Structure

The API is organized under `/api/v1/` prefix with the following main route groups:

| Route Group | Path | Purpose |
|-------------|------|---------|
| Tasks | `/api/v1/tasks` | Task creation, acknowledgment, and interaction |
| Messages | `/api/v1/messages` | Message querying and manipulation |
| Frontend Messages | `/api/v1/frontend_messages` | Frontend-specific message operations |
| Users | `/api/v1/users` | User management and statistics |
| Frontend Users | `/api/v1/frontend_users` | Frontend-specific user operations |
| Stats | `/api/v1/stats` | System statistics |
| Leaderboards | `/api/v1/leaderboards` | User ranking data |

Sources: [backend/oasst_backend/api/v1/api.py:1-30]()

## Authentication

All API endpoints require authentication via an API key, which can be provided in two ways:

1. As a query parameter: `?api_key=your_api_key_here`
2. As a header: `X-API-Key: your_api_key_here`

```mermaid
sequenceDiagram
    participant Client
    participant APIEndpoint as "API Endpoint"
    participant APIKeyDep as "API Key Dependency"
    participant ApiAuth as "api_auth() Function"
    participant Database as "PostgreSQL DB"
    
    Client->>APIEndpoint: Request with X-API-Key header
    APIEndpoint->>APIKeyDep: Extract API key
    Note over APIKeyDep: Combines query param & header
    APIKeyDep->>ApiAuth: Validate API key
    ApiAuth->>Database: Query ApiClient table
    Database->>ApiAuth: Return matching client
    
    alt Valid API Key
        ApiAuth->>APIEndpoint: Return ApiClient object
        APIEndpoint->>Client: Successful response
    else Invalid API Key
        ApiAuth->>APIEndpoint: Raise OasstError
        APIEndpoint->>Client: 403 Forbidden
    end
```

Some endpoints require a trusted API client, which is enforced through the `get_trusted_api_client` dependency.

Sources: [backend/oasst_backend/api/deps.py:31-138](), [backend/oasst_backend/config.py:162-171]()

## Task Endpoints

Task endpoints handle task creation, acknowledgment, interaction, and availability. These are central to the human feedback collection process.

### Task Routes

| Method | Path | Description | Rate Limited |
|--------|------|-------------|--------------|
| POST | `/tasks/` | Request a new task | Yes |
| POST | `/tasks/availability` | Check task availability | No |
| POST | `/tasks/{task_id}/ack` | Acknowledge a task | No |
| POST | `/tasks/{task_id}/nack` | Report failure | No |
| POST | `/tasks/interaction` | Submit task interaction | No |
| POST | `/tasks/close` | Close a collective task | No |

### Task Flow

```mermaid
graph TD
    Client["Client"] -->|"1. POST /tasks/"| RequestTask["Request Task"]
    RequestTask -->|"2. Return Task object"| Client
    Client -->|"3. POST /tasks/{id}/ack"| AckTask["Acknowledge Task\n(Frontend creates message)"]
    
    Client -->|"4. POST /tasks/interaction"| SubmitInteraction["Submit Interaction\n(User's response to task)"]
    SubmitInteraction -->|"5. Return TaskDone or new Task"| Client
    
    subgraph "Task Types"
        InitialPrompt["InitialPromptTask"]
        PrompterReply["PrompterReplyTask"]
        AssistantReply["AssistantReplyTask"]
        RankReplies["RankAssistantRepliesTask\nRankPrompterRepliesTask"]
        LabelTask["LabelInitialPromptTask\nLabelAssistantReplyTask\nLabelPrompterReplyTask"]
    end
```

### Task Availability

The `/tasks/availability` endpoint returns a count of available tasks per type:

```json
{
  "random": 150,
  "initial_prompt": 10,
  "prompter_reply": 25,
  "assistant_reply": 35,
  "rank_prompter_replies": 15,
  "rank_assistant_replies": 40,
  "label_initial_prompt": 10,
  "label_assistant_reply": 15
}
```

### Task Rate Limiting

Task endpoints implement rate limiting for the following scenarios:
- General user task limits: 30 requests per 4 minutes
- Assistant reply tasks: 4 tasks per 2 minutes
- Prompter reply tasks: 8 tasks per 2 minutes

Sources: [backend/oasst_backend/api/v1/tasks.py:1-199](), [backend/oasst_backend/config.py:264-276]()

## Message Endpoints

Message endpoints provide access to individual messages, message trees, conversations, and allow operations on messages such as editing, deleting, and adding emoji reactions.

### Message Routes

| Method | Path | Description |
|--------|------|-------------|
| GET | `/messages/` | Query messages with filtering |
| GET | `/messages/cursor` | Paginate through messages |
| GET | `/messages/{message_id}` | Get a specific message |
| GET | `/messages/{message_id}/conversation` | Get conversation leading to message |
| GET | `/messages/{message_id}/tree` | Get full message tree |
| GET | `/messages/{message_id}/tree/state` | Get message tree state |
| PUT | `/messages/{message_id}/tree/state` | Update message tree state |
| GET | `/messages/{message_id}/children` | Get direct children |
| GET | `/messages/{message_id}/descendants` | Get all descendants |
| DELETE | `/messages/{message_id}` | Mark message as deleted |
| PUT | `/messages/{message_id}/undelete` | Undelete a message |
| POST | `/messages/{message_id}/edit` | Edit message content |
| GET | `/messages/{message_id}/history` | Get revision history |
| POST | `/messages/{message_id}/emoji` | Add/remove emoji reaction |

### Message Structure

```mermaid
graph TD
    subgraph "Message Structure"
        Message["Message"] --- MessageID["id: UUID"]
        Message --- ParentID["parent_id: UUID?"]
        Message --- TreeID["message_tree_id: UUID"]
        Message --- UserID["user_id: UUID"]
        Message --- Role["role: 'prompter'|'assistant'"]
        Message --- Text["text: string"]
        Message --- Lang["lang: string"]
        Message --- ReviewInfo["review_count, review_result"]
        Message --- Emojis["emojis: Dictionary"]
    end
    
    subgraph "Message Tree"
        RootMsg["Root Message"] --> Child1["Child Message 1"]
        RootMsg --> Child2["Child Message 2"]
        Child1 --> GrandChild1["Grandchild Message"]
        Child2 --> GrandChild2["Grandchild Message"]
    end
```

### Frontend Message Endpoints

Similar to the regular message endpoints, but use frontend message IDs instead of internal UUIDs:

| Method | Path | Description |
|--------|------|-------------|
| GET | `/frontend_messages/{message_id}` | Get message by frontend ID |
| GET | `/frontend_messages/{message_id}/conversation` | Get conversation by frontend ID |
| GET | `/frontend_messages/{message_id}/tree` | Get message tree by frontend ID |
| GET | `/frontend_messages/{message_id}/children` | Get children by frontend ID |
| GET | `/frontend_messages/{message_id}/descendants` | Get descendants by frontend ID |

Sources: [backend/oasst_backend/api/v1/messages.py:1-390](), [backend/oasst_backend/api/v1/frontend_messages.py:1-86](), [backend/oasst_backend/models/message.py:1-103]()

## User Endpoints

User endpoints manage user accounts, allowing querying, creating, updating, and retrieving user statistics.

### User Routes

| Method | Path | Description |
|--------|------|-------------|
| GET | `/users/by_username` | Get users ordered by username |
| GET | `/users/by_display_name` | Get users ordered by display name |
| GET | `/users/cursor` | Paginate through users |
| GET | `/users/{user_id}` | Get a specific user |
| PUT | `/users/{user_id}` | Update a user |
| DELETE | `/users/{user_id}` | Delete a user |
| GET | `/users/{user_id}/messages` | Get user messages |
| GET | `/users/{user_id}/messages/cursor` | Paginate through user messages |
| DELETE | `/users/{user_id}/messages` | Delete user messages |
| GET | `/users/{user_id}/stats` | Get user statistics |

### Frontend User Routes

| Method | Path | Description |
|--------|------|-------------|
| GET | `/frontend_users/{auth_method}/{username}` | Query frontend user |
| POST | `/frontend_users/` | Create frontend user |
| GET | `/frontend_users/{auth_method}/{username}/messages` | Get frontend user messages |
| GET | `/frontend_users/{auth_method}/{username}/messages/cursor` | Paginate through messages |

### User Structure

```mermaid
graph TD
    subgraph "User Entity"
        User["User"] --- UserID["id: UUID"]
        User --- Username["username: string"]
        User --- AuthMethod["auth_method: string"]
        User --- DisplayName["display_name: string"]
        User --- Enabled["enabled: boolean"]
        User --- Deleted["deleted: boolean"]
        User --- Stats["streak_days, last_activity_date"]
        User --- TOS["tos_acceptance_date: datetime?"]
    end
    
    subgraph "User Stats"
        UserStats["UserStats"] --- UserRef["user_id: UUID"]
        UserStats --- TimeFrame["time_frame: enum"]
        UserStats --- Score["leader_score: int"]
        UserStats --- Counts["prompts, replies, labels, etc."]
    end
    
    User --- UserStats
```

Sources: [backend/oasst_backend/api/v1/users.py:1-328](), [backend/oasst_backend/api/v1/frontend_users.py:1-196](), [backend/oasst_backend/models/user.py:1-77]()

## Statistics and Leaderboard Endpoints

These endpoints provide access to system statistics and user rankings.

### Leaderboard Routes

| Method | Path | Description |
|--------|------|-------------|
| GET | `/leaderboards/{time_frame}` | Get leaderboard for specific time frame |
| POST | `/leaderboards/update/{time_frame}` | Update leaderboard for time frame |

### Stats Routes

| Method | Path | Description |
|--------|------|-------------|
| GET | `/stats/cached/{name}` | Get cached system stats |
| GET | `/stats/system` | Get general system stats |

Sources: [backend/oasst_backend/api/v1/leaderboards.py:1-52](), [backend/oasst_backend/user_stats_repository.py:1-651]()

## Error Handling

The API implements a standardized error handling mechanism through `OasstError` exceptions. All errors return a consistent JSON structure:

```json
{
  "error_code": 1001,
  "message": "Task acknowledgment failed"
}
```

Error codes are defined in the `OasstErrorCode` enum and grouped by category:
- 0-1000: General errors
- 1000-2000: Task-related errors
- 2000-3000: Repository errors
- 3000-4000: External resource errors
- 4000-5000: User-related errors

```mermaid
flowchart TD
    Request["API Request"] --> Endpoint["API Endpoint"]
    
    Endpoint --> ErrorHandler["Exception Handler"]
    ErrorHandler --> OasstError["OasstError"]
    
    OasstError --> |"HTTP Status Code"| HTTPResponse["HTTP Response"]
    OasstError --> |"Error Message"| HTTPResponse
    OasstError --> |"Error Code"| HTTPResponse
    
    HTTPResponse --> Client["Client"]
    
    subgraph "Error Code Categories"
        General["0-1000: General"]
        Tasks["1000-2000: Tasks"]
        Repository["2000-3000: Repository"]
        External["3000-4000: External"]
        User["4000-5000: User"]
    end
```

Sources: [oasst-shared/oasst_shared/exceptions/oasst_api_error.py:1-109](), [backend/main.py:39-58]()

## Authentication Implementation

The API authentication is implemented through FastAPI dependencies. Two approaches are supported:

1. API Key via query parameter (`api_key`)
2. API Key via header (`X-API-Key`)

The API keys are stored in the `api_client` table with an `enabled` flag. For certain endpoints, an additional `trusted` flag is required, which is checked through the `get_trusted_api_client` dependency.

### Types of Authentication Dependencies

1. `get_api_client`: Basic authentication, requires a valid API key
2. `get_trusted_api_client`: Requires a valid API key from a trusted client
3. `get_frontend_user_id`: Extracts frontend user information from headers

Sources: [backend/oasst_backend/api/deps.py:31-138]()

## Task Implementation Details

Tasks are central to the Open Assistant workflow. The task system manages the distribution of work to users, from creating initial prompts to evaluating replies.

### Task Request

When a user requests a task, the system chooses an appropriate task based on availability and user history:

```python
@router.post("/", response_model=protocol_schema.AnyTask, dependencies=[...])
def request_task(*, db: Session, api_key: APIKey, request: protocol_schema.TaskRequest) -> Any:
    """Create new task."""
    # ...implementation...
```

The request includes task type preference and language preference:

```json
{
  "type": "random",  // or specific type like "assistant_reply"
  "lang": "en",
  "collective": false
}
```

### Task Types

The system supports several task types:

1. `initial_prompt`: User creates an initial prompt
2. `prompter_reply`: User replies as the prompter
3. `assistant_reply`: User replies as the assistant
4. `rank_prompter_replies`: User ranks several prompter replies
5. `rank_assistant_replies`: User ranks several assistant replies
6. `label_initial_prompt`: User labels an initial prompt
7. `label_assistant_reply`: User labels an assistant reply
8. `label_prompter_reply`: User labels a prompter reply

### Task Interaction

After receiving and acknowledging a task, users submit their interaction:

```python
@router.post("/interaction", response_model=protocol_schema.TaskDone)
async def tasks_interaction(*, api_key: APIKey, interaction: protocol_schema.AnyInteraction) -> Any:
    """The frontend reports an interaction."""
    # ...implementation...
```

Interaction types include:
- `text_reply_to_message`: User submitted text response
- `message_rating`: User rated a message
- `message_ranking`: User ranked multiple messages
- `text_labels`: User applied labels to a message

Sources: [backend/oasst_backend/api/v1/tasks.py:1-199](), [oasst-shared/oasst_shared/schemas/protocol.py:1-620]()

## Message Management Implementation

The message endpoints leverage the `PromptRepository` class to interact with the message database. Key operations include:

### Message Querying

Messages can be queried with various filters through the `/messages` endpoint:

```python
@router.get("/", response_model=list[protocol.Message])
def query_messages(*, auth_method: Optional[str] = None, username: Optional[str] = None, ...):
    """Query messages."""
    # ...implementation...
```

### Message Trees

Message trees represent entire conversations. Each message has a `message_tree_id` that links it to its conversation tree.

### Message Reactions

Users can react to messages with emojis:

```python
@router.post("/{message_id}/emoji", status_code=HTTP_202_ACCEPTED)
def post_message_emoji(*, message_id: UUID, request: protocol.MessageEmojiRequest, ...):
    """Toggle, add or remove message emoji."""
    # ...implementation...
```

Supported emoji operations:
- `toggle`: Toggle an emoji on/off
- `add`: Add an emoji
- `remove`: Remove an emoji

Sources: [backend/oasst_backend/api/v1/messages.py:1-390](), [backend/oasst_backend/prompt_repository.py:1-746]()

## User Management Implementation

User management is primarily handled through the `UserRepository` class. The API exposes endpoints to find, create, and update users.

### User Creation

```python
@router.post("/", response_model=protocol.FrontEndUser)
def create_frontend_user(*, create_user: protocol.CreateFrontendUserRequest, ...):
    """Create a new frontend user."""
    # ...implementation...
```

The user structure includes fields:
- `id`: UUID (internal ID)
- `username`: String (frontend ID)
- `auth_method`: String (authentication method like "discord", "google", etc.)
- `display_name`: String (user's display name)
- `enabled`: Boolean (whether user is active)
- `tos_acceptance_date`: Optional DateTime (terms of service acceptance)

### User Statistics

Users have statistics that track their contributions:

```python
@router.get("/{user_id}/stats", response_model=dict[str, protocol.UserScore | None])
def query_user_stats(user_id: UUID, ...):
    """Get user statistics."""
    # ...implementation...
```

Statistics include:
- Number of prompts created
- Number of replies provided
- Number of labels contributed
- Number of rankings performed
- Leaderboard scores

Sources: [backend/oasst_backend/api/v1/users.py:1-328](), [backend/oasst_backend/user_repository.py:1-383]()

## Conclusion

The Open Assistant API provides a comprehensive set of endpoints to manage the collection of human feedback data and the training of assistant models. The API is organized around core entities (tasks, messages, users) and implements consistent patterns for authentication, error handling, and data access.

The endpoints are designed to support the human feedback collection process, from initial prompt creation to ranking and labeling responses, which ultimately leads to high-quality training data for assistant models.

---

# Page: Data Export

# Data Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend/alembic/versions/2023_02_14_1756-165b55de5a94_add_text_labels_message_id_index.py](backend/alembic/versions/2023_02_14_1756-165b55de5a94_add_text_labels_message_id_index.py)
- [backend/export.py](backend/export.py)
- [backend/oasst_backend/api/v1/auth.py](backend/oasst_backend/api/v1/auth.py)
- [backend/oasst_backend/utils/tree_export.py](backend/oasst_backend/utils/tree_export.py)
- [backend/requirements.txt](backend/requirements.txt)
- [data/datasets/__init__.py](data/datasets/__init__.py)
- [data/datasets/fa-isna-news/README.md](data/datasets/fa-isna-news/README.md)
- [data/datasets/fa-wikipedia/README.md](data/datasets/fa-wikipedia/README.md)
- [data/datasets/instructional_codesearchnet_python/GenerateOpenAssistantInstructionResponseFormat.ipynb](data/datasets/instructional_codesearchnet_python/GenerateOpenAssistantInstructionResponseFormat.ipynb)
- [data/datasets/instructional_codesearchnet_python/README.md](data/datasets/instructional_codesearchnet_python/README.md)
- [data/datasets/instructional_codesearchnet_python/Summarize_codesearchnet_for_python.ipynb](data/datasets/instructional_codesearchnet_python/Summarize_codesearchnet_for_python.ipynb)
- [data/datasets/tlcv2.0_oa/README.md](data/datasets/tlcv2.0_oa/README.md)
- [data/datasets/tlcv2.0_oa/tlcv2_0_oa.ipynb](data/datasets/tlcv2.0_oa/tlcv2_0_oa.ipynb)
- [model/MESSAGE_AND_TOKEN_FORMAT.md](model/MESSAGE_AND_TOKEN_FORMAT.md)
- [model/README.md](model/README.md)
- [model/model_training/custom_datasets/oasst_dataset.py](model/model_training/custom_datasets/oasst_dataset.py)
- [oasst-data/oasst_data/__init__.py](oasst-data/oasst_data/__init__.py)
- [oasst-data/oasst_data/reader.py](oasst-data/oasst_data/reader.py)
- [oasst-data/oasst_data/schemas.py](oasst-data/oasst_data/schemas.py)
- [oasst-data/pyproject.toml](oasst-data/pyproject.toml)
- [oasst-shared/pyproject.toml](oasst-shared/pyproject.toml)
- [scripts/oasst-shared-development/test.sh](scripts/oasst-shared-development/test.sh)

</details>



This document explains the data export system in Open Assistant, which is responsible for extracting conversation data from the PostgreSQL database and creating formatted datasets suitable for model training. The system supports exporting both complete message trees and individual messages with various filtering options.

For information about the datasets used for training, see [Dataset Management](#5.2).

## Overview of Data Export

The Open Assistant data export system extracts conversation trees (or individual messages) from the database, processes them, and formats them into JSONL (JSON Lines) files. These files can be used for model training, including Supervised Fine-Tuning (SFT), Reward Modeling (RM), and Reinforcement Learning (RL).

```mermaid
flowchart TD
    subgraph "Data Export System"
        DB[(PostgreSQL)] --> |Query| Filter["Filtering Options"]
        Filter --> |Trees/Messages| Process["Data Processing"]
        Process --> |Optional| Anon["Anonymization"]
        Anon --> |Format| Export["JSONL Export"]
        Export --> |Compress| Output["Export Files (.jsonl/.jsonl.gz)"]
    end
    
    subgraph "Training Pipeline"
        Output --> ModelTraining["Model Training"]
        ModelTraining --> |SFT| SFTModel["SFT Model"]
        ModelTraining --> |RM| RMModel["Reward Model"]
        ModelTraining --> |RL| RLModel["RL Model"]
    end
```

Sources: [backend/export.py](), [backend/oasst_backend/utils/tree_export.py](), [model/README.md]()

## Export Script

The primary export functionality is provided by the `export.py` script in the backend. This script offers a command-line interface with extensive filtering and output options.

```mermaid
flowchart TD
    script["export.py"] --> fetch["fetch_tree_ids()"]
    fetch --> export["export_trees()"]
    
    export --> treeMode{"Export Mode"}
    treeMode -->|Tree Mode| buildTree["build_export_tree()"]
    treeMode -->|Message Mode| prepMsg["prepare_export_message_node()"]
    
    buildTree --> writeTrees["write_trees_to_file()"]
    prepMsg --> writeMsg["write_messages_to_file()"]
    
    writeTrees --> output["JSONL/JSONL.GZ File"]
    writeMsg --> output
    
    export --> events["get_events_for_messages()"]
    export --> labels["fetch_tree_messages_and_avg_labels()"]
    export --> anon["Anonymizer"]
```

Sources: [backend/export.py]()

### Command Line Options

The export script provides numerous command-line options for filtering and customizing the export:

| Option | Description |
|--------|-------------|
| `--export-file` | Output file path (if not provided, output goes to STDOUT) |
| `--include-deleted` | Include deleted messages in export |
| `--deleted-only` | Export only deleted messages |
| `--include-spam` | Include messages with negative review results |
| `--spam-only` | Export only messages with negative review results |
| `--include-synthetic` | Include synthetic messages |
| `--synthetic-only` | Export only synthetic messages |
| `--user` | Filter by user ID |
| `--state` | Filter by tree state (e.g., ready_for_export, growing) |
| `--lang` | Filter by language code (BCP 47) |
| `--prompts-only` | Export only initial prompt messages |
| `--export-labels` | Include average label values |
| `--export-events` | Include message events (emoji, ratings, rankings) |
| `--limit` | Maximum number of trees to export |
| `--anonymizer-seed` | Seed for anonymizing user and message IDs |

Sources: [backend/export.py:319-396]()

## Export Data Schema

The export system uses a set of Pydantic models to define the data schema:

```mermaid
classDiagram
    ExportMessageTree "1" --> "1" ExportMessageNode : prompt
    ExportMessageNode "1" --> "*" ExportMessageNode : replies
    ExportMessageNode "1" --> "0..1" LabelValues : labels
    ExportMessageNode "1" --> "*" ExportMessageEvent : events
    
    class ExportMessageTree {
        message_tree_id: str
        tree_state: str
        prompt: ExportMessageNode
    }
    
    class ExportMessageNode {
        message_id: str
        parent_id: str|None
        user_id: str|None
        text: str
        role: str
        lang: str
        review_count: int
        review_result: bool
        deleted: bool
        rank: int
        synthetic: bool
        replies: ExportMessageNode[]
        labels: LabelValues
        events: dict
    }
    
    class LabelValues {
        Dictionary[str, LabelAvgValue]
    }
    
    class ExportMessageEvent {
        type: str
        user_id: str
    }
    
    ExportMessageEvent <|-- ExportMessageEventEmoji
    ExportMessageEvent <|-- ExportMessageEventRating
    ExportMessageEvent <|-- ExportMessageEventRanking
    
    class ExportMessageEventEmoji {
        type: "emoji"
        emoji: str
    }
    
    class ExportMessageEventRating {
        type: "rating"
        rating: str
    }
    
    class ExportMessageEventRanking {
        type: "ranking"
        ranking: int[]
        ranked_message_ids: str[]
    }
```

Sources: [oasst-data/oasst_data/schemas.py]()

## Export Functions

The key functions in the export system are:

1. **fetch_tree_ids**: Queries the database for tree IDs based on filtering criteria
2. **fetch_tree_messages**: Retrieves messages for a specific tree ID
3. **fetch_tree_messages_and_avg_labels**: Retrieves messages with their average label values
4. **get_events_for_messages**: Retrieves events (emojis, ratings, rankings) for messages
5. **export_trees**: Main function that exports trees or messages to a file
6. **build_export_tree**: Constructs a tree structure from messages
7. **prepare_export_message_node**: Prepares a message for export with optional anonymization
8. **write_trees_to_file**: Writes tree structures to a JSONL file
9. **write_messages_to_file**: Writes individual messages to a JSONL file

Sources: [backend/export.py:26-167](), [backend/oasst_backend/utils/tree_export.py:26-172]()

## Export Process Flow

The export process follows these steps:

1. **Query Database**: Fetch tree IDs based on filtering criteria (state, language, etc.)
2. **Process Mode**:
   - **Tree Mode**: Build complete conversation trees
   - **Message Mode**: Export individual messages (used when filtering by user or specific message attributes)
3. **Process Labels & Events**: Optionally include label values and message events
4. **Anonymization**: Optionally anonymize user and message IDs
5. **Serialization**: Convert to JSON and write to file (with optional compression)

Sources: [backend/export.py:169-303]()

## Integration with Model Training

The exported data is used directly in the model training pipeline, which supports three main training paradigms:

```mermaid
flowchart TD
    subgraph "Data Loading"
        LocalFile["Local JSONL File"] --> |input_file_path| LoadData["load_oasst_export()"]
        HFDataset["HuggingFace Dataset"] --> |hf_dataset_name| LoadData
    end
    
    subgraph "Data Processing"
        LoadData --> TreeSplit["Tree-based Split"]
        TreeSplit --> |Random Split| TrainDS["Train Dataset"]
        TreeSplit --> |Random Split| ValDS["Validation Dataset"]
        
        TrainDS --> ProcessThread["process_thread()"]
        ValDS --> ProcessThread
        
        ProcessThread --> |"mode='sft'"| SFTFormat["Conversation Format"]
        ProcessThread --> |"mode='rm'"| RMFormat["Prefix + Ranked Replies"]
        ProcessThread --> |"mode='rl'"| RLFormat["Prefix Only"]
    end
    
    subgraph "Training"
        SFTFormat --> SFTTrainer["SFT Trainer"]
        RMFormat --> RMTrainer["RM Trainer"]
        RLFormat --> RLTrainer["RL Trainer"]
    end
```

Sources: [model/model_training/custom_datasets/oasst_dataset.py:23-164](), [model/README.md:20-123]()

### Training Data Formats

The `load_oasst_export()` function in `oasst_dataset.py` processes the exported data into different formats based on the training mode:

1. **SFT Mode**: Conversations with alternating prompter and assistant roles
2. **RM Mode**: Prompts with multiple ranked assistant replies for comparison
3. **RL Mode**: Conversation prefixes ending with prompter messages

Sources: [model/model_training/custom_datasets/oasst_dataset.py:122-146]()

## Available Datasets

Open Assistant maintains several internal and external datasets that can be used for training:

```
TEXT_DATASETS = {
    "gutenberg_english": "sedthh/gutenberg_english",  # Gutenberg eBooks in English
    "gutenberg_multilang": "sedthh/gutenberg_multilang",  # Gutenberg eBooks in foreign languages
    "tv_dialogue": "sedthh/tv_dialogue",  # TV and Movie dialogues and transcripts
    "fd_dialogue": "sedthh/fd_dialogue",  # TV and Movie dialogues and transcripts from ForeverDreaming
    "tlcv2.0_oa": "pythainlp/tlcv2.0_oa",  # Thai classical literature texts
    "fa-isna-news": "pourmand1376/isna-news",  # Isna Persian News
    "fa-wikipedia": "pourmand1376/fa-wikipedia",  # Farsi Wikipedia texts
}

INSTRUCTION_DATASETS = {
    "humaneval_mbpp_codegen_qa": "OllieStanley/humaneval-mbpp-codegen-qa",
    # Many more instruction datasets...
}
```

Sources: [data/datasets/__init__.py:1-44]()

## Best Practices

- **State Filtering**: By default, only trees with state `READY_FOR_EXPORT` are exported. Use `--state all` to export all trees.
- **Output Format**: Specify an output file with `--export-file`. Use a `.gz` extension for automatic compression.
- **Tree Structure**: When using filters like `--deleted-only` or `--user`, the output will be a list of messages rather than structured trees.
- **Performance**: Use `--limit` when testing to avoid exporting the entire database.
- **Privacy**: Use `--anonymizer-seed` when sharing data outside your organization to protect user identities.

Sources: [backend/export.py:402-449]()

## Example Usage

```bash
# Export ready trees in English to a compressed file
python backend/export.py --export-file data/export.jsonl.gz --lang en

# Export only prompts for a specific user
python backend/export.py --user 123e4567-e89b-12d3-a456-426614174000 --prompts-only --export-file data/user_prompts.jsonl

# Export trees with labels and events for model training
python backend/export.py --export-file data/training_data.jsonl.gz --export-labels --export-events
```

Sources: [backend/export.py:319-396]()

## Conclusion

The data export system is a critical component of the Open Assistant pipeline, bridging the gap between user contributions in the web interface and the data needed for model training. By providing flexible filtering options and supporting various export formats, it enables the creation of high-quality training datasets for developing better assistant models.

---

# Page: Inference System

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference/full-dev-setup.sh](inference/full-dev-setup.sh)
- [inference/server/main.py](inference/server/main.py)
- [inference/server/oasst_inference_server/auth.py](inference/server/oasst_inference_server/auth.py)
- [inference/server/oasst_inference_server/chat_repository.py](inference/server/oasst_inference_server/chat_repository.py)
- [inference/server/oasst_inference_server/database.py](inference/server/oasst_inference_server/database.py)
- [inference/server/oasst_inference_server/deps.py](inference/server/oasst_inference_server/deps.py)
- [inference/server/oasst_inference_server/models/chat.py](inference/server/oasst_inference_server/models/chat.py)
- [inference/server/oasst_inference_server/models/worker.py](inference/server/oasst_inference_server/models/worker.py)
- [inference/server/oasst_inference_server/queueing.py](inference/server/oasst_inference_server/queueing.py)
- [inference/server/oasst_inference_server/routes/auth.py](inference/server/oasst_inference_server/routes/auth.py)
- [inference/server/oasst_inference_server/routes/chats.py](inference/server/oasst_inference_server/routes/chats.py)
- [inference/server/oasst_inference_server/routes/workers.py](inference/server/oasst_inference_server/routes/workers.py)
- [inference/server/oasst_inference_server/schemas/chat.py](inference/server/oasst_inference_server/schemas/chat.py)
- [inference/server/oasst_inference_server/settings.py](inference/server/oasst_inference_server/settings.py)
- [inference/server/oasst_inference_server/user_chat_repository.py](inference/server/oasst_inference_server/user_chat_repository.py)
- [inference/server/oasst_inference_server/worker_utils.py](inference/server/oasst_inference_server/worker_utils.py)
- [inference/server/requirements.txt](inference/server/requirements.txt)
- [inference/text-client/__main__.py](inference/text-client/__main__.py)
- [inference/worker/__main__.py](inference/worker/__main__.py)
- [inference/worker/chat_chain.py](inference/worker/chat_chain.py)
- [inference/worker/chat_chain_prompts.py](inference/worker/chat_chain_prompts.py)
- [inference/worker/chat_chain_utils.py](inference/worker/chat_chain_utils.py)
- [inference/worker/requirements.txt](inference/worker/requirements.txt)
- [inference/worker/settings.py](inference/worker/settings.py)
- [inference/worker/utils.py](inference/worker/utils.py)
- [inference/worker/work.py](inference/worker/work.py)
- [oasst-shared/oasst_shared/model_configs.py](oasst-shared/oasst_shared/model_configs.py)
- [oasst-shared/oasst_shared/schemas/inference.py](oasst-shared/oasst_shared/schemas/inference.py)

</details>



The Inference System is the component of Open Assistant responsible for serving real-time AI-generated responses to user queries. It processes user messages through language models, manages workers that run these models, coordinates chat sessions, and handles streaming of generated responses. This page documents the architecture, components, and flow of the Inference System.

For information about how models are trained, see [Model Training](#5). For details on the web frontend that connects to this system, see [Web Frontend](#2).

## Architecture Overview

The Inference System consists of two main components:

1. **Inference Server**: A FastAPI application that handles client requests, manages chat sessions, and coordinates work distribution.
2. **Worker Nodes**: Processes that run language models to generate responses based on chat history.

These components communicate through WebSockets and use Redis for work distribution and response streaming.

```mermaid
graph TD
    subgraph "Inference System Architecture"
        Client["Client/Frontend"] --> |"Chat API\nRequests"| Server
        
        subgraph "Server Components"
            Server["Inference Server\nFastAPI + Redis"] --> |"Queue\nWork"| WorkQueue["Redis Work Queues"]
            Server --> DB[(PostgreSQL\nDatabase)]
            Server --> MsgQueue["Redis Message Queues"]
        end
        
        WorkQueue --> |"Dequeue\nWork"| Workers
        Workers["Worker Nodes"] --> |"Stream\nTokens"| MsgQueue
        MsgQueue --> |"Stream\nEvents"| Server
        Server --> |"Stream\nSSE Response"| Client
        
        Workers --> |"Generate\nText"| ModelServer["Model Inference\nService"]
        Workers --> |Optional| SafetyServer["Safety\nService"]
    end
```

Sources: 
- [inference/server/main.py:1-151]()
- [inference/worker/__main__.py:1-133]()
- [inference/server/oasst_inference_server/routes/chats.py:1-382]()

## Inference Protocol

The Inference System uses a well-defined protocol for communication between components. This protocol is version-controlled to ensure compatibility between server and workers.

```mermaid
sequenceDiagram
    participant Client as "Web Client"
    participant Server as "Inference Server"
    participant WorkQueue as "Redis Work Queue"
    participant Worker as "Worker Node"
    participant Model as "Model Server"
    participant MsgQueue as "Redis Message Queue"
    
    Client->>Server: POST /chats/{chat_id}/assistant_message
    Server->>DB: Create pending assistant message
    Server->>WorkQueue: Enqueue message_id with compat_hash
    Server->>Client: Return message with pending state
    
    Client->>Server: GET /chats/{chat_id}/messages/{message_id}/events
    Server->>Client: SSE Connection Established
    
    Worker->>WorkQueue: Poll for work
    WorkQueue->>Worker: message_id
    Worker->>Server: Request work details via WebSocket
    Server->>Worker: WorkRequest with thread history
    
    Worker->>Model: Request text generation
    
    loop Token Generation
        Model->>Worker: Generated token
        Worker->>Server: TokenResponse via WebSocket
        Server->>MsgQueue: Enqueue token event
        Server->>Client: Stream token event via SSE
    end
    
    Model->>Worker: Generation complete
    Worker->>Server: GeneratedTextResponse via WebSocket
    Server->>DB: Update message as complete
    Server->>MsgQueue: Enqueue completion event
    Server->>Client: Stream completion event via SSE
```

Sources:
- [oasst-shared/oasst_shared/schemas/inference.py:1-414]()
- [inference/server/oasst_inference_server/routes/workers.py:1-447]()
- [inference/server/oasst_inference_server/routes/chats.py:131-301]()

## Communication Protocol

The system uses a standardized schema-based communication protocol defined in `inference.py`. The protocol version is checked during worker connection to ensure compatibility.

Key message types include:

| Request Type | Description | Source |
|--------------|-------------|--------|
| WorkRequest | Request for a worker to generate text | inference.py:294-301 |
| PingRequest | Health check for workers | inference.py:304-306 |
| TerminateRequest | Signal to shut down worker | inference.py:321-323 |

| Response Type | Description | Source |
|---------------|-------------|--------|
| TokenResponse | Single token from generation | inference.py:351-356 |
| GeneratedTextResponse | Complete generated text | inference.py:358-363 |
| SafePromptResponse | Response after safety filtering | inference.py:334-340 |
| ErrorResponse | Error information | inference.py:377-381 |

Sources:
- [oasst-shared/oasst_shared/schemas/inference.py:13-414]()
- [inference/worker/__main__.py:24-25]()

## Inference Server

The Inference Server is a FastAPI application that handles API requests, manages the database, and coordinates workers.

### Server Components

```mermaid
graph TD
    subgraph "Inference Server Components"
        API["FastAPI Application"]
        API --> Routes
        
        subgraph "Routes"
            ChatRouter["Chats Router\n/chats/*"]
            WorkerRouter["Workers Router\n/workers/*"]
            ConfigRouter["Configs Router"]
            AuthRouter["Auth Router"]
        end
        
        API --> Middleware
        
        subgraph "Middleware"
            CORS["CORS"]
            Session["Session"]
            RateLimiter["Rate Limiter"]
        end
        
        API --> DB[(PostgreSQL\nDatabase)]
        API --> Redis[("Redis\nfor queues")]
        
        ChatRouter --> ChatRepo["Chat Repository"]
        ChatRouter --> UserChatRepo["User Chat Repository"]
        WorkerRouter --> WorkerMgmt["Worker Management"]
        
        ChatRepo --> DB
        UserChatRepo --> ChatRepo
        WorkerMgmt --> Redis
    end
```

Sources:
- [inference/server/main.py:20-144]()
- [inference/server/oasst_inference_server/routes/chats.py:15-381]()
- [inference/server/oasst_inference_server/routes/workers.py:28-447]()

### Server Settings

The server behavior is controlled by numerous settings in `settings.py`, including:

- Redis configuration for queues
- Rate limiting parameters
- Database connection details
- Authentication settings
- Queue and message timeout settings

Sources:
- [inference/server/oasst_inference_server/settings.py:1-132]()

### Database Models

Key database models for the Inference System:

| Model | Description |
|-------|-------------|
| DbChat | Represents a chat session |
| DbMessage | Message in a chat (prompter or assistant) |
| DbWorker | Worker registration information |
| DbUser | User information |

Sources:
- [inference/server/oasst_inference_server/models/chat.py:1-118]()
- [inference/server/oasst_inference_server/models/worker.py:14-66]()

## Chat Processing Flow

### Message States

A message in the system progresses through several states:

```mermaid
stateDiagram-v2
    [*] --> manual: User creates prompter message
    manual --> pending: Create assistant message
    pending --> in_progress: Worker starts processing
    in_progress --> complete: Generation finished
    in_progress --> aborted_by_worker: Error in worker
    pending --> cancelled: User cancels or creates new request
    pending --> timeout: Message times out
```

Sources:
- [oasst-shared/oasst_shared/schemas/inference.py:234-241]()
- [inference/server/oasst_inference_server/chat_repository.py:40-118]()

### Creating Assistant Messages

When a user sends a message, the server:

1. Creates a new assistant message in the `pending` state
2. Determines which worker type can handle it (compatibility hash)
3. Enqueues the message ID in the appropriate work queue
4. Returns the pending message to the client
5. Client opens an SSE connection to stream the response

Sources:
- [inference/server/oasst_inference_server/routes/chats.py:130-168]()
- [inference/server/oasst_inference_server/user_chat_repository.py:168-239]()

### Streaming Message Generation

The message generation flow:

1. Client establishes SSE connection
2. Server sends position in queue
3. Worker dequeues message ID, requests work details
4. Server sends thread history to worker
5. Worker processes the request, streams tokens
6. Server forwards tokens to client
7. Worker sends completion, server updates message state

Sources:
- [inference/server/oasst_inference_server/routes/chats.py:193-301]()
- [inference/server/oasst_inference_server/routes/workers.py:88-273]()

## Worker System

Workers connect to the Inference Server via WebSockets and process inference requests.

### Worker Components

```mermaid
graph TD
    subgraph "Worker Components"
        Main["Worker Main Loop"]
        Main --> WebSocketClient["WebSocket Client"]
        Main --> TokenizerMgmt["Tokenizer Management"]
        
        WebSocketClient <--> Request["Request Handling"]
        WebSocketClient <--> Response["Response Management"]
        
        Request --> WorkHandler["Work Request Handler"]
        WorkHandler --> ModelInterface["Model Interface"]
        WorkHandler --> SafetyCheck["Safety Check\n(Optional)"]
        WorkHandler --> PluginHandler["Plugin Handler\n(Optional)"]
        
        ModelInterface --> TextGeneration["Text Generation\nRequests"]
        
        TokenBuffer["Token Buffer"] --> Response
    end
```

Sources:
- [inference/worker/__main__.py:23-133]()
- [inference/worker/work.py:24-310]()
- [inference/worker/utils.py:37-67]()

### Worker Configuration

Workers are configured with:

- Model settings from `ModelConfig`
- Connection details to the Inference Server
- API keys for authentication
- Safety settings (optional)
- Plugin settings (optional)

Sources:
- [inference/worker/settings.py:1-37]()
- [oasst-shared/oasst_shared/model_configs.py:4-158]()
- [inference/worker/__main__.py:55-76]()

### Work Processing

The work processing flow:

1. Worker receives a `WorkRequest` from the server
2. Worker prepares the prompt based on chat history
3. Worker checks safety if enabled
4. Worker processes plugins if present
5. Worker sends the prompt to the model service
6. Worker streams tokens back to the server
7. Worker sends completion message

Sources:
- [inference/worker/work.py:98-225]()
- [inference/worker/utils.py:108-166]()

### Safety Checking

If safety checking is enabled:

1. Worker sends prompt to safety service
2. Safety service returns a safety label and rule of thumb
3. If safety is triggered, the prompt is modified
4. Worker informs server of the safety intervention

Sources:
- [inference/worker/work.py:125-145]()
- [inference/worker/work.py:74-87]()

## Queue Management

The system uses Redis for queue management with several queue types:

```mermaid
graph TD
    subgraph "Redis Queue System"
        Redis[("Redis Database")]
        
        Redis --> WorkQueues["Work Queues\nwork:{compat_hash}"]
        Redis --> MessageQueues["Message Queues\nmessage:{message_id}"]
        Redis --> SessionStore["Worker Sessions\nworker_session:{id}"]
        Redis --> CounterStore["Counters\nctr_enq/ctr_deq"]
        Redis --> PositionStore["Position Tracking\npos:{message_id}"]
    end
    
    Server["Inference Server"] --> |"Enqueue work"| WorkQueues
    Server --> |"Store/read sessions"| SessionStore
    Server --> |"Dequeue message events"| MessageQueues
    
    Workers["Worker Nodes"] --> |"Dequeue work"| WorkQueues
    Workers --> |"Enqueue message events"| MessageQueues
    
    Client["Client"] --> |"SSE Connection"| Server
```

Sources:
- [inference/server/oasst_inference_server/queueing.py:1-93]()
- [inference/server/oasst_inference_server/routes/workers.py:209-216]()
- [inference/server/oasst_inference_server/routes/chats.py:209-236]()

### Queue Types

| Queue Type | Purpose | Key Format |
|------------|---------|------------|
| Work Queue | Distribute work to compatible workers | `work:{compat_hash}` |
| Message Queue | Stream events for a specific message | `message:{message_id}` |
| Compliance Queue | Handle worker compliance checks | `compliance:{worker_id}` |

Sources:
- [inference/server/oasst_inference_server/queueing.py:74-92]()

## Plugin System

The Inference System supports plugins that provide external capabilities to the language model.

### Plugin Flow

When a plugin is used:

1. Worker receives work request with plugin configuration
2. Worker prepares tools based on plugin OpenAPI spec
3. Worker uses a specialized prompt template for plugin usage
4. Worker executes the language model in a thought-action-observation loop
5. Worker makes HTTP requests to the plugin when needed
6. Worker streams intermediate plugin steps to the client
7. After reaching a conclusion or max depth, worker generates final response

Sources:
- [inference/worker/chat_chain.py:104-307]()
- [inference/worker/chat_chain_utils.py:237-320]()

## Deployment Configuration

The Inference System can be deployed with different model configurations:

```mermaid
graph TD
    subgraph "Deployment Configuration"
        Config["Model Config"] --> |"Controls"| ModelParams["Model Parameters\n- max_input_length\n- max_total_length\n- quantized"]
        
        Config --> |"Determines"| CompatHash["Compatibility Hash\n{model_id}-{max_total_length}-{max_input_length}-{quantization}"]
        
        CompatHash --> |"Used for"| WorkerMatching["Worker-Work Matching"]
        
        Config --> ModelType["Model Type\n- LLaMA\n- Lorem (test)"]
    end
```

Sources:
- [oasst-shared/oasst_shared/model_configs.py:4-21]()
- [oasst-shared/oasst_shared/model_configs.py:23-158]()
- [inference/full-dev-setup.sh:1-48]()

## Development Setup

For development and testing, a script is provided to set up all components:

```bash
export MODEL_CONFIG_NAME=distilgpt2
./inference/full-dev-setup.sh
```

This script starts:
- PostgreSQL database
- Redis instance
- Text generation inference service
- Inference server
- Text client
- Worker instances

Sources:
- [inference/full-dev-setup.sh:1-48]()

## Authentication System

The Inference System includes an authentication system to secure access:

- OAuth-based authentication for users (Discord, GitHub, Google)
- API key authentication for workers
- Token-based auth with refresh capability
- Rate limiting to prevent abuse

Sources:
- [inference/server/oasst_inference_server/auth.py:1-189]()
- [inference/server/oasst_inference_server/routes/auth.py:1-270]()

---

# Page: Inference Server

# Inference Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference/full-dev-setup.sh](inference/full-dev-setup.sh)
- [inference/server/main.py](inference/server/main.py)
- [inference/server/oasst_inference_server/auth.py](inference/server/oasst_inference_server/auth.py)
- [inference/server/oasst_inference_server/deps.py](inference/server/oasst_inference_server/deps.py)
- [inference/server/oasst_inference_server/queueing.py](inference/server/oasst_inference_server/queueing.py)
- [inference/server/oasst_inference_server/routes/auth.py](inference/server/oasst_inference_server/routes/auth.py)
- [inference/server/oasst_inference_server/settings.py](inference/server/oasst_inference_server/settings.py)
- [inference/server/requirements.txt](inference/server/requirements.txt)
- [inference/text-client/__main__.py](inference/text-client/__main__.py)

</details>



## Overview

The Inference Server is a core component of the Open Assistant system responsible for handling chat interactions between users and AI assistants. It manages chat sessions, distributes inference work to worker nodes, and coordinates the real-time streaming of assistant responses back to users.

This document describes the implementation, architecture, and configuration of the Inference Server. For information about the worker implementation itself, see [Worker System](#4.2). For a detailed explanation of how chat requests flow through the entire system, see [Chat Flow](#4.3).

Sources: [inference/server/main.py:1-151]()

## Architecture Overview

### Inference Server Architecture

```mermaid
flowchart TD
    subgraph "Inference Server Components"
        FastAPI["FastAPI App"]
        
        subgraph "Routes"
            ChatRouter["Chat Router<br>manage conversations"]
            WorkerRouter["Worker Router<br>distribute work"]
            AuthRouter["Auth Router<br>authentication"]
            AccountRouter["Account Router<br>user profiles"]
            AdminRouter["Admin Router<br>system management"]
            ConfigRouter["Config Router<br>model configs"]
        end
        
        subgraph "Core Services"
            ChatRepo["Chat Repository<br>conversation storage"]
            UserChatRepo["User Chat Repository<br>user-specific chats"]
            QueueSystem["Redis Queues<br>work distribution"]
            AuthSystem["Authentication<br>token & OAuth"]
        end
        
        FastAPI --> ChatRouter
        FastAPI --> WorkerRouter
        FastAPI --> AuthRouter
        FastAPI --> AccountRouter
        FastAPI --> AdminRouter
        FastAPI --> ConfigRouter
        
        ChatRouter --> ChatRepo
        ChatRouter --> UserChatRepo
        WorkerRouter --> QueueSystem
        AuthRouter --> AuthSystem
    end
    
    WebClient["Web Frontend"] --> |"REST/SSE"| FastAPI
    WorkerNodes["Worker Nodes"] <--> |"WebSocket"| WorkerRouter
    
    ChatRepo --> PostgreSQL[(PostgreSQL)]
    UserChatRepo --> PostgreSQL
    QueueSystem --> Redis[(Redis)]
    AuthSystem --> PostgreSQL
```

The Inference Server is built with FastAPI and serves as the central coordinator for chat functionality. It handles user requests, manages authentication, distributes work to worker nodes, and streams results back to clients.

Sources: [inference/server/main.py:19-31](), [inference/server/main.py:134-140]()

### Request Flow

```mermaid
sequenceDiagram
    participant User as "Web Frontend"
    participant Server as "Inference Server"
    participant Redis as "Redis Queue"
    participant Worker as "Worker Node"
    participant DB as "PostgreSQL"
    
    User->>Server: Authenticate (OAuth/Debug)
    Server->>DB: Verify/Create User
    Server->>User: Return Token
    
    User->>Server: Create Chat
    Server->>DB: Store Chat
    Server->>User: Return Chat ID
    
    User->>Server: Send Message
    Server->>DB: Store User Message
    Server->>Redis: Enqueue Work Item
    Server->>User: Begin SSE Stream
    
    Worker->>Redis: Poll Work Queue
    Redis->>Worker: Return Work Item
    Worker->>Worker: Generate Response
    Worker->>Server: Stream Tokens via WebSocket
    
    Server->>User: Stream Tokens via SSE
    Server->>DB: Store Complete Response
```

This diagram illustrates the complete flow of a chat interaction, from user authentication through message processing to response generation and streaming.

Sources: [inference/text-client/__main__.py:12-41](), [inference/server/oasst_inference_server/queueing.py:1-93]()

## Server Setup and Configuration

The Inference Server is a FastAPI application with the following middleware and configuration:

- CORS middleware for cross-origin requests
- Session middleware for authentication
- Exception logging middleware
- Prometheus metrics for monitoring
- Rate limiting through Redis
- Database connection through SQLModel/SQLAlchemy

Sources: [inference/server/main.py:20-32](), [inference/server/main.py:45-48]()

### Configuration Settings

The server is configured through environment variables defined in the `Settings` class:

| Setting Category | Key Settings | Description |
|------------------|--------------|-------------|
| Redis | `redis_host`, `redis_port`, `redis_db` | Redis connection for queuing |
| Queue Management | `message_queue_expire`, `work_queue_max_size` | Queue configuration parameters |
| Rate Limiting | `rate_limit`, `rate_limit_messages_user_times` | Controls API rate limiting |
| Database | `postgres_host`, `postgres_port`, `database_uri` | PostgreSQL connection settings |
| Authentication | `auth_secret`, `auth_algorithm`, `trusted_client_keys` | Authentication configuration |
| OAuth | `auth_discord_client_id`, `auth_github_client_id`, `auth_google_client_id` | OAuth provider credentials |

Sources: [inference/server/oasst_inference_server/settings.py:1-131]()

### Server Startup Sequence

On startup, the Inference Server performs several initialization steps:

1. Logs the inference protocol version
2. Performs database schema migrations with Alembic if `update_alembic` is true
3. Sets up rate limiting if enabled
4. Adds debug API keys if configured
5. Registers OAuth providers

Sources: [inference/server/main.py:51-149]()

## Queue Management System

The Inference Server uses Redis for queue management, with three primary queue types:

### Queue Types

```mermaid
classDiagram
    class RedisQueue {
        +String queue_id
        +int expire
        +bool with_counter
        +int max_size
        +enqueue(value)
        +dequeue(timeout)
        +get_length()
    }
    
    class MessageQueue {
        +queue_id format: "message:{message_id}"
        +expire: message_queue_expire
    }
    
    class WorkQueue {
        +queue_id format: "work:{worker_compat_hash}"
        +with_counter: true
        +max_size: work_queue_max_size
    }
    
    class ComplianceQueue {
        +queue_id format: "compliance:{worker_id}"
    }
    
    RedisQueue <|-- MessageQueue
    RedisQueue <|-- WorkQueue
    RedisQueue <|-- ComplianceQueue
```

- **Message Queue**: Stores messages for a specific message ID
- **Work Queue**: Distributes work to worker nodes based on compatibility hash
- **Compliance Queue**: Manages compliance checking tasks

Sources: [inference/server/oasst_inference_server/queueing.py:5-93]()

### Work Distribution

When a user sends a message, the server:

1. Creates a message object in the database
2. Enqueues a work item in the appropriate work queue
3. Sets up a message-specific queue for receiving streaming results
4. Starts an SSE stream to send tokens back to the client as they're generated

Sources: [inference/server/oasst_inference_server/queueing.py:26-44](), [inference/server/oasst_inference_server/queueing.py:74-92]()

## Authentication System

The Inference Server supports multiple authentication methods:

### Authentication Flow

```mermaid
flowchart TD
    User["User"] --> |"1. Login Request"| LoginEndpoints["Login Endpoints"]
    
    subgraph "Authentication Methods"
        LoginEndpoints --> |"Discord"| DiscordOAuth["Discord OAuth"]
        LoginEndpoints --> |"GitHub"| GitHubOAuth["GitHub OAuth"]
        LoginEndpoints --> |"Google"| GoogleOAuth["Google OAuth"]
        LoginEndpoints --> |"Debug"| DebugAuth["Debug Auth"]
        LoginEndpoints --> |"Trusted Client"| TrustedAuth["Trusted Client"]
    end
    
    DiscordOAuth --> |"2. Provider Verification"| OAuth
    GitHubOAuth --> |"2. Provider Verification"| OAuth
    GoogleOAuth --> |"2. Provider Verification"| OAuth
    
    OAuth["OAuth Provider"] --> |"3. User Info"| UserCreation
    DebugAuth --> |"Debug User Creation"| UserCreation
    TrustedAuth --> |"Trusted Client Verification"| UserCreation
    
    UserCreation["User Creation/Retrieval"] --> |"4. Create/Get User"| Database[(PostgreSQL)]
    
    UserCreation --> |"5. Generate Tokens"| TokenGeneration["Token Generation"]
    TokenGeneration --> |"Access Token"| JWE["JWE Encryption"]
    TokenGeneration --> |"Refresh Token"| JWE
    
    JWE --> |"6. Return Tokens"| User
```

The server provides several routes for authentication and token management:

- OAuth-based authentication for Discord, GitHub, and Google
- Debug authentication for development environments
- Trusted client authentication for internal services
- Token refresh mechanisms
- Access control for protected endpoints

Sources: [inference/server/oasst_inference_server/routes/auth.py:1-270](), [inference/server/oasst_inference_server/auth.py:1-189]()

### Token Management

The server uses JWE (JSON Web Encryption) for token management:

- **Access Tokens**: Short-lived tokens for API access
- **Refresh Tokens**: Longer-lived tokens stored in the database, used to obtain new access tokens

Sources: [inference/server/oasst_inference_server/auth.py:67-108]()

## API Endpoints

The Inference Server provides several API endpoints organized into routers:

| Router | Purpose |
|--------|---------|
| Account | User account management |
| Auth | Authentication and authorization |
| Admin | Administrative functions |
| Chats | Chat creation and message handling |
| Workers | Worker registration and work distribution |
| Configs | Model configuration management |

Sources: [inference/server/main.py:134-140]()

### Worker Communication

The server communicates with worker nodes via WebSockets and Redis queues:

1. Workers connect to the server via WebSocket
2. Workers poll work queues for new tasks
3. When a task is received, the worker generates a response
4. Generated tokens are streamed back to the server via WebSocket
5. The server forwards tokens to the client via SSE

Sources: [inference/full-dev-setup.sh:30-45](), [inference/server/oasst_inference_server/queueing.py:26-44]()

## Deployment and Development

### Development Setup

The project includes a development setup script that creates a complete environment with:

- PostgreSQL database
- Redis server
- Text Generation Inference service
- Inference Server
- Text client
- Worker nodes

Sources: [inference/full-dev-setup.sh:1-48]()

### Server Dependencies

The server requires several dependencies:

- FastAPI and uvicorn for the web framework
- Redis for queue management
- PostgreSQL for data storage
- OAuth libraries for authentication
- Prometheus for metrics
- Various utility libraries

Sources: [inference/server/requirements.txt:1-28]()

## Rate Limiting

The Inference Server implements rate limiting to prevent abuse:

- Rate limits are configurable through settings
- Redis is used to track request counts
- User-specific rate limits are based on authentication tokens
- Custom error responses are provided when limits are exceeded

Sources: [inference/server/main.py:88-106](), [inference/server/oasst_inference_server/deps.py:61-75]()

## Security Considerations

The server implements several security measures:

- JWT-based authentication with JWE encryption
- Token expiration and refresh mechanisms
- Rate limiting to prevent abuse
- API key validation for worker nodes
- OAuth for secure third-party authentication

Sources: [inference/server/oasst_inference_server/auth.py:1-189](), [inference/server/oasst_inference_server/routes/auth.py:1-270]()

---

# Page: Worker System

# Worker System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference/server/oasst_inference_server/chat_repository.py](inference/server/oasst_inference_server/chat_repository.py)
- [inference/server/oasst_inference_server/database.py](inference/server/oasst_inference_server/database.py)
- [inference/server/oasst_inference_server/models/chat.py](inference/server/oasst_inference_server/models/chat.py)
- [inference/server/oasst_inference_server/models/worker.py](inference/server/oasst_inference_server/models/worker.py)
- [inference/server/oasst_inference_server/routes/chats.py](inference/server/oasst_inference_server/routes/chats.py)
- [inference/server/oasst_inference_server/routes/workers.py](inference/server/oasst_inference_server/routes/workers.py)
- [inference/server/oasst_inference_server/schemas/chat.py](inference/server/oasst_inference_server/schemas/chat.py)
- [inference/server/oasst_inference_server/user_chat_repository.py](inference/server/oasst_inference_server/user_chat_repository.py)
- [inference/server/oasst_inference_server/worker_utils.py](inference/server/oasst_inference_server/worker_utils.py)
- [inference/worker/__main__.py](inference/worker/__main__.py)
- [inference/worker/chat_chain.py](inference/worker/chat_chain.py)
- [inference/worker/chat_chain_prompts.py](inference/worker/chat_chain_prompts.py)
- [inference/worker/chat_chain_utils.py](inference/worker/chat_chain_utils.py)
- [inference/worker/requirements.txt](inference/worker/requirements.txt)
- [inference/worker/settings.py](inference/worker/settings.py)
- [inference/worker/utils.py](inference/worker/utils.py)
- [inference/worker/work.py](inference/worker/work.py)
- [oasst-shared/oasst_shared/model_configs.py](oasst-shared/oasst_shared/model_configs.py)
- [oasst-shared/oasst_shared/schemas/inference.py](oasst-shared/oasst_shared/schemas/inference.py)

</details>



The Worker System is a core component of Open Assistant's Inference System that handles model inference tasks. It bridges user requests from the chat interface to the underlying language models, enabling real-time text generation. This document describes the architecture, components, and workflows of the Worker System.

For information about the overall Inference System architecture, see [Inference System](#4) and for details about the Inference Server implementation, see [Inference Server](#4.1).

## System Overview

The Worker System consists of one or more Worker Nodes that connect to the Inference Server to process work requests. Each worker handles text generation tasks by sending prompts to language models and streaming the generated tokens back to users.

```mermaid
graph TD
    subgraph "User Interface"
        User["User"] --> WebApp["Web Application"]
    end

    subgraph "Inference System"
        WebApp --> |"1. Send message"| InferenceAPI["Inference API"]
        InferenceAPI --> |"2. Create assistant message"| Database[(PostgreSQL)]
        InferenceAPI --> |"3. Enqueue work"| RedisQueue["Redis Queues"]
        
        RedisQueue --> |"4. Dequeue work"| Workers["Worker Nodes"]
        Workers --> |"5. Stream tokens"| MessageQueue["Message Queue (Redis)"]
        MessageQueue --> |"6. Stream to user"| InferenceAPI
        
        Workers --> |"Make inference requests"| ModelServer["Model Inference Server"]
        Workers --> |"Optional safety checks"| SafetyServer["Safety Server"]
    end
```

Sources:
- [inference/server/oasst_inference_server/routes/workers.py]()
- [inference/server/oasst_inference_server/routes/chats.py]()
- [inference/worker/__main__.py]()

## Worker Components

A Worker Node is a process that connects to the Inference Server, receives work requests, and generates responses using language models. Each worker is configured with specific model parameters.

```mermaid
classDiagram
    class WorkerNode {
        model_config
        tokenizer
        inference_client
        websocket_connection
        main()
        handle_work_request()
    }

    class WorkerInfo {
        config: WorkerConfig
        hardware_info: WorkerHardwareInfo
    }

    class WorkerConfig {
        model_config: ModelConfig
        max_parallel_requests: int
        compat_hash: string
    }

    class ModelConfig {
        model_id: string
        max_input_length: int
        max_total_length: int
        quantized: bool
        is_llama: bool
        is_lorem: bool
    }

    class WorkerHardwareInfo {
        uname_sysname: string
        cpu_count_physical: int
        cpu_count_logical: int
        mem_total: int
        gpus: list[WorkerGpuInfo]
    }

    WorkerNode --> WorkerInfo: sends
    WorkerInfo *-- WorkerConfig
    WorkerConfig *-- ModelConfig
    WorkerInfo *-- WorkerHardwareInfo
```

Sources:
- [oasst-shared/oasst_shared/schemas/inference.py:16-115]()
- [oasst-shared/oasst_shared/schemas/inference.py:69-81]()
- [oasst-shared/oasst_shared/model_configs.py:4-20]()
- [inference/worker/__main__.py:18-130]()

## Worker Lifecycle

The worker process follows a defined lifecycle from initialization to termination:

```mermaid
sequenceDiagram
    participant Worker
    participant InferenceServer
    participant WorkerRoute
    participant Redis
    participant Database

    Worker->>Worker: Initialize (load model config)
    Worker->>InferenceServer: Wait for inference server
    Worker->>WorkerRoute: Connect WebSocket with API key
    Worker->>WorkerRoute: Send WorkerInfo
    WorkerRoute->>Database: Record worker connect event
    WorkerRoute->>Redis: Store worker session
    
    loop While connected
        Worker->>WorkerRoute: Poll for work
        alt Work available
            WorkerRoute->>Redis: Dequeue work item
            Redis-->>WorkerRoute: Message ID
            WorkerRoute->>Database: Start work on message
            WorkerRoute->>Worker: Send WorkRequest
            Worker->>InferenceServer: Generate text
            
            loop Until completion
                InferenceServer-->>Worker: Stream tokens
                Worker-->>WorkerRoute: Send TokenResponse
                WorkerRoute->>Redis: Enqueue token to message queue
            end
            
            Worker-->>WorkerRoute: Send GeneratedTextResponse
            WorkerRoute->>Database: Complete work on message
        else No work available
            WorkerRoute-->>Worker: Send PingRequest
            Worker-->>WorkerRoute: Send PongResponse
        end
    end
```

Sources:
- [inference/worker/__main__.py:23-133]()
- [inference/server/oasst_inference_server/routes/workers.py:88-273]()

## Work Request Processing

When a worker receives a work request, it processes it through several stages:

```mermaid
graph TD
    A["Receive WorkRequest"] --> B["Check for plugins"]
    
    B -->|"No plugins"| C["Prepare prompt"]
    B -->|"Plugins enabled"| D["Handle conversation with plugins"]
    
    D --> E["Compose tools from plugin"]
    E --> F["Generate prompt with tools"]
    F --> G["Execute tools based on LLM output"]
    G --> H["Create final prompt with tool results"]
    
    C --> I["Apply safety checks (if enabled)"]
    H --> I
    
    I -->|"Safe"| J["Send to inference server"]
    I -->|"Unsafe"| K["Create safe prompt"]
    K --> J
    
    J --> L["Process streaming tokens"]
    L --> M["Buffer and send tokens"]
    M --> N["Send final response"]
```

Sources:
- [inference/worker/work.py:98-226]()
- [inference/worker/chat_chain.py:104-306]()

## Communication Protocol

The Worker System uses a well-defined protocol for communication between the server and workers:

### Request Types

| Request Type | Purpose |
|-------------|---------|
| `WorkRequest` | Contains a thread of messages and parameters for generating a response |
| `PingRequest` | Used to check if a worker is still connected |
| `ErrorRequest` | Used to send error information to the worker |
| `TerminateRequest` | Signals a worker to shut down |
| `UpgradeProtocolRequest` | Informs worker that protocol version needs upgrading |
| `WrongApiKeyRequest` | Informs worker that API key is invalid |

### Response Types

| Response Type | Purpose |
|--------------|---------|
| `TokenResponse` | Contains a generated token from the model |
| `GeneratedTextResponse` | Contains the complete generated text |
| `ErrorResponse` | Indicates an error during processing |
| `PongResponse` | Response to a ping request, includes worker metrics |
| `SafePromptResponse` | Indicates that a safety intervention was applied |
| `PluginIntermediateResponse` | Contains intermediate results from plugin execution |

Sources:
- [oasst-shared/oasst_shared/schemas/inference.py:290-414]()

## Work Distribution System

The Inference Server distributes work to workers using Redis queues. Each model configuration has a unique compatibility hash that determines which workers can process it.

```mermaid
graph TD
    A["Chat API"] -->|"Create assistant message"| B["UserChatRepository"]
    B -->|"Initiate assistant message"| C["Database"]
    B -->|"Enqueue message ID"| D["Redis Queue"]
    
    subgraph "Workers"
        E["Worker 1 (compat_hash_A)"]
        F["Worker 2 (compat_hash_A)"]
        G["Worker 3 (compat_hash_B)"]
    end
    
    D -->|"Queue A"| E
    D -->|"Queue A"| F
    D -->|"Queue B"| G
    
    E -->|"Stream responses"| H["Message Queue (Redis)"]
    F -->|"Stream responses"| H
    G -->|"Stream responses"| H
    
    H -->|"Server-Sent Events"| I["Client"]
```

Sources:
- [inference/server/oasst_inference_server/routes/workers.py:303-331]()
- [inference/server/oasst_inference_server/routes/chats.py:131-178]()

## Worker Settings and Configuration

Workers can be configured with various settings through environment variables or command-line arguments:

| Setting | Description | Default |
|---------|-------------|---------|
| `model_config_name` | Name of the model configuration | `distilgpt2` |
| `inference_server_url` | URL of the inference server | `http://localhost:8001` |
| `backend_url` | URL of the inference API backend | `ws://localhost:8000` |
| `api_key` | API key for authentication | `0000` |
| `max_parallel_requests` | Maximum number of parallel requests | `1` |
| `retry_on_error` | Whether to retry on error | `True` |
| `enable_safety` | Whether to enable safety features | `False` |

Sources:
- [inference/worker/settings.py:4-36]()
- [oasst-shared/oasst_shared/model_configs.py:23-158]()

## Model Compatibility

Workers use a compatibility hash to determine which work requests they can process. The compatibility hash is derived from the model configuration:

```python
# Compatibility hash calculation
f"{self.model_id}-{self.max_total_length}-{self.max_input_length}-{'q' if self.quantized else 'f'}"
```

For example, a worker using the "distilgpt2" model with max_total_length=1024 and max_input_length=512 would have a compatibility hash of "distilgpt2-1024-512-f".

Sources:
- [oasst-shared/oasst_shared/model_configs.py:19-20]()
- [inference/worker/__main__.py:55-58]()

## Plugin System Integration

The Worker System includes support for plugins that extend the capabilities of the language models. When plugins are enabled, workers use a specialized conversation chain to handle tool usage.

```mermaid
flowchart TD
    A["Receive work request with plugin"] --> B["Parse plugin configuration"]
    B --> C["Create tools from plugin endpoints"]
    C --> D["Initialize conversation memory"]
    D --> E["Generate initial prompt"]
    E --> F["Call LLM with prompt"]
    
    F --> G["Extract tool and input from LLM response"]
    G -->|"Tool selected"| H["Execute tool with input"]
    H --> I["Format tool response"]
    I --> J["Generate new prompt with tool response"]
    J --> F
    
    G -->|"No tool selected"| K["Generate final response"]
    
    subgraph "Plugin Execution Loop"
        F
        G
        H
        I
        J
    end
```

Sources:
- [inference/worker/chat_chain.py:104-306]()
- [inference/worker/chat_chain_utils.py:237-320]()
- [inference/worker/work.py:109-116]()

## Error Handling and Recovery

The Worker System includes several mechanisms for handling errors and recovering from failures:

1. **Message State Tracking**: Messages can be in various states (pending, in_progress, complete, aborted_by_worker, cancelled, timeout)
2. **Worker Disconnection Handling**: If a worker disconnects while processing a message, the message is reset and requeued
3. **Timeout Handling**: Messages that take too long are marked as timed out
4. **Safety Interventions**: Workers can modify unsafe prompts to create safe responses

```mermaid
graph TD
    A["Worker disconnection detected"] --> B["Check messages in flight"]
    
    B --> C{"Any responses received?"}
    C -->|"Yes"| D["Abort message with error"]
    C -->|"No"| E["Reset message to pending state"]
    
    E --> F["Requeue message for processing"]
    D --> G["Send error notification to client"]
    
    H["Message timeout detected"] --> I["Mark message as timed out"]
    I --> J["Send timeout notification to client"]
```

Sources:
- [inference/server/oasst_inference_server/routes/workers.py:236-251]()
- [inference/server/oasst_inference_server/chat_repository.py:40-118]()

## Worker Implementation Details

The Worker Node is implemented as a Python process that connects to the Inference Server via WebSockets. It listens for work requests, processes them, and sends responses back.

```python
# Main worker loop (pseudocode)
while True:
    connect_to_backend()
    send_worker_info()
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_parallel_requests) as executor:
        futures = []
        while connected:
            # Process completed futures
            handle_completed_futures(futures)
            
            # Receive message
            message = receive_message()
            
            # Handle different message types
            if message.type == "work":
                future = executor.submit(handle_work_request, message)
                futures.append(future)
            elif message.type == "ping":
                send_pong_response()
            elif message.type == "terminate":
                exit(0)
```

Sources:
- [inference/worker/__main__.py:78-116]()
- [inference/worker/work.py:98-226]()

## Database Models

The Worker System uses several database models to track workers and their work:

```mermaid
classDiagram
    class DbWorker {
        id: string
        api_key: string
        name: string
        trusted: bool
        events: list[DbWorkerEvent]
    }
    
    class DbWorkerEvent {
        id: string
        worker_id: string
        time: datetime
        event_type: WorkerEventType
        worker_info: WorkerInfo
    }
    
    class DbMessage {
        id: string
        role: string
        content: string
        state: MessageState
        chat_id: string
        parent_id: string
        work_parameters: WorkParameters
        work_begin_at: datetime
        work_end_at: datetime
        worker_id: string
        worker_compat_hash: string
    }
    
    DbWorker "1" -- "*" DbWorkerEvent : has
    DbWorker "1" -- "*" DbMessage : processes
```

Sources:
- [inference/server/oasst_inference_server/models/worker.py:18-66]()
- [inference/server/oasst_inference_server/models/chat.py:11-75]()

## Performance Monitoring

Workers report metrics about their hardware usage, which the server can use to monitor performance:

```mermaid
classDiagram
    class WorkerMetricsInfo {
        created_at: datetime
        cpu_usage: float
        mem_usage: float
        swap_usage: float
        gpus: list[GpuMetricsInfo]
    }
    
    class GpuMetricsInfo {
        gpu_usage: float
        mem_usage: float
    }
    
    WorkerMetricsInfo *-- GpuMetricsInfo
```

Sources:
- [oasst-shared/oasst_shared/schemas/inference.py:83-115]()
- [inference/worker/__main__.py:99-104]()

## Integration with Chat System

The Worker System integrates with the Chat System to provide AI responses to user messages:

```mermaid
sequenceDiagram
    participant User
    participant ChatAPI
    participant UCR as UserChatRepository
    participant Redis
    participant Worker
    participant ModelServer

    User->>ChatAPI: Send message
    ChatAPI->>UCR: Create prompter message
    User->>ChatAPI: Request assistant response
    ChatAPI->>UCR: Initiate assistant message
    UCR->>Redis: Enqueue work
    
    Worker->>Redis: Dequeue work
    Worker->>UCR: Start work on message
    Worker->>ModelServer: Generate text
    
    loop Until completion
        ModelServer-->>Worker: Stream tokens
        Worker-->>Redis: Send token responses
        Redis-->>ChatAPI: Stream tokens to client
        ChatAPI-->>User: Display tokens
    end
    
    Worker-->>UCR: Complete work with full response
    UCR-->>Redis: Send final message
    Redis-->>ChatAPI: Send complete message
    ChatAPI-->>User: Display complete message
```

Sources:
- [inference/server/oasst_inference_server/routes/chats.py:131-178]()
- [inference/server/oasst_inference_server/routes/chats.py:193-301]()
- [inference/server/oasst_inference_server/routes/workers.py:334-447]()

## Security Considerations

The Worker System includes several security features:

1. **API Key Authentication**: Workers must provide a valid API key to connect
2. **Protocol Version Validation**: Workers must use a compatible protocol version
3. **Safety Filtering**: Optional safety filtering to prevent unsafe content
4. **Worker Trust Levels**: Workers can be marked as trusted or untrusted

Sources:
- [inference/server/oasst_inference_server/worker_utils.py:31-50]()
- [inference/worker/work.py:74-87]()
- [inference/server/oasst_inference_server/routes/workers.py:96-110]()

## Conclusion

The Worker System is a critical component of Open Assistant's architecture that enables scalable and efficient model inference. It coordinates work distribution, handles model inference, and ensures responses are delivered to users in real-time.

---

# Page: Chat Flow

# Chat Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inference/server/oasst_inference_server/chat_repository.py](inference/server/oasst_inference_server/chat_repository.py)
- [inference/server/oasst_inference_server/database.py](inference/server/oasst_inference_server/database.py)
- [inference/server/oasst_inference_server/models/chat.py](inference/server/oasst_inference_server/models/chat.py)
- [inference/server/oasst_inference_server/models/worker.py](inference/server/oasst_inference_server/models/worker.py)
- [inference/server/oasst_inference_server/routes/chats.py](inference/server/oasst_inference_server/routes/chats.py)
- [inference/server/oasst_inference_server/routes/workers.py](inference/server/oasst_inference_server/routes/workers.py)
- [inference/server/oasst_inference_server/schemas/chat.py](inference/server/oasst_inference_server/schemas/chat.py)
- [inference/server/oasst_inference_server/user_chat_repository.py](inference/server/oasst_inference_server/user_chat_repository.py)
- [inference/server/oasst_inference_server/worker_utils.py](inference/server/oasst_inference_server/worker_utils.py)
- [inference/worker/__main__.py](inference/worker/__main__.py)
- [inference/worker/chat_chain.py](inference/worker/chat_chain.py)
- [inference/worker/chat_chain_prompts.py](inference/worker/chat_chain_prompts.py)
- [inference/worker/chat_chain_utils.py](inference/worker/chat_chain_utils.py)
- [inference/worker/requirements.txt](inference/worker/requirements.txt)
- [inference/worker/settings.py](inference/worker/settings.py)
- [inference/worker/utils.py](inference/worker/utils.py)
- [inference/worker/work.py](inference/worker/work.py)
- [oasst-shared/oasst_shared/model_configs.py](oasst-shared/oasst_shared/model_configs.py)
- [oasst-shared/oasst_shared/schemas/inference.py](oasst-shared/oasst_shared/schemas/inference.py)
- [website/public/locales/en/chat.json](website/public/locales/en/chat.json)
- [website/src/components/Chat/ChatConversation.tsx](website/src/components/Chat/ChatConversation.tsx)
- [website/src/components/Chat/ChatListBase.tsx](website/src/components/Chat/ChatListBase.tsx)
- [website/src/components/Chat/ChatListItem.tsx](website/src/components/Chat/ChatListItem.tsx)
- [website/src/components/Chat/ChatWarning.tsx](website/src/components/Chat/ChatWarning.tsx)
- [website/src/lib/oasst_inference_client.ts](website/src/lib/oasst_inference_client.ts)
- [website/src/lib/routes.ts](website/src/lib/routes.ts)
- [website/src/pages/api/chat/events.ts](website/src/pages/api/chat/events.ts)
- [website/src/pages/api/chat/index.ts](website/src/pages/api/chat/index.ts)
- [website/src/pages/api/chat/message.ts](website/src/pages/api/chat/message.ts)
- [website/src/pages/api/chat/models.ts](website/src/pages/api/chat/models.ts)
- [website/src/pages/api/chat/vote.ts](website/src/pages/api/chat/vote.ts)
- [website/src/pages/chat/index.tsx](website/src/pages/chat/index.tsx)
- [website/src/types/Chat.ts](website/src/types/Chat.ts)

</details>



This page documents the end-to-end flow of chat interactions in Open Assistant, from the moment a user sends a message through the web interface to the generation of AI responses and their delivery back to the user. It provides a technical overview of how data flows between the various system components during a chat session.

For information about the Inference System architecture, see [Inference System](#4), and for information about the Worker System, see [Worker System](#4.2).

## System Components Overview

The chat flow in Open Assistant involves several key components working together:

```mermaid
graph TD
    User["User"] --> WebFrontend["Web Frontend<br>(React/NextJS)"]
    WebFrontend <--> |"HTTP API"| BackendAPI["Backend API<br>(FastAPI)"]
    WebFrontend <--> |"Server-Sent Events"| InferenceAPI["Inference API<br>(FastAPI)"]
    BackendAPI <--> Database["PostgreSQL<br>Database"]
    InferenceAPI <--> Database
    InferenceAPI <--> |"Enqueue/Dequeue"| Redis["Redis Queues"]
    Redis <--> |"Work Distribution"| Workers["Worker Nodes"]
    Workers --> |"API Calls"| ModelServer["Model Server"]
```

Sources:
- [inference/server/oasst_inference_server/routes/chats.py]()
- [website/src/components/Chat/ChatConversation.tsx]()
- [inference/worker/__main__.py]()

## Chat Flow Sequence

### Chat Initialization and Message Creation

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Web Frontend"
    participant BackendAPI as "Backend API"
    participant Database
    
    User->>Frontend: Create new chat
    Frontend->>BackendAPI: POST /chats
    BackendAPI->>Database: Create chat record
    BackendAPI-->>Frontend: Return chat data
    Frontend-->>User: Display chat interface
    
    User->>Frontend: Send message
    Frontend->>BackendAPI: POST /chats/{chat_id}/prompter_message
    BackendAPI->>Database: Store prompter message
    BackendAPI-->>Frontend: Return message data
    Frontend-->>User: Display user message
```

The process begins when a user creates a chat and sends a message:

1. The user creates a new chat through the UI
2. The frontend makes a POST request to the `/chats` endpoint
3. The backend API creates a new chat record in the database
4. When the user sends a message, the frontend makes a POST request to `/chats/{chat_id}/prompter_message`
5. The backend API stores the user's message in the database with role "prompter"

Sources:
- [website/src/pages/api/chat/index.ts:33-34]()
- [inference/server/oasst_inference_server/routes/chats.py:68-76]()
- [inference/server/oasst_inference_server/routes/chats.py:98-117]()
- [inference/server/oasst_inference_server/user_chat_repository.py:114-166]()

### Assistant Response Initiation

```mermaid
sequenceDiagram
    participant Frontend as "Web Frontend"
    participant BackendAPI as "Backend API"
    participant Database
    participant Redis as "Redis Queue"
    
    Frontend->>BackendAPI: POST /chats/{chat_id}/assistant_message
    Note over BackendAPI: Create work parameters
    BackendAPI->>Database: Create pending assistant message
    BackendAPI->>Redis: Enqueue message ID
    BackendAPI-->>Frontend: Return pending message data
    
    Frontend->>BackendAPI: GET /chats/{chat_id}/messages/{message_id}/events
    Note over Frontend,BackendAPI: Server-Sent Events connection established
    BackendAPI-->>Frontend: Stream: Pending event (queue position)
```

After the user message is stored, the system initiates the assistant's response:

1. The frontend makes a POST request to `/chats/{chat_id}/assistant_message` with model parameters
2. The backend API creates a pending assistant message in the database with role "assistant"
3. The message ID is added to a Redis queue based on the model compatibility hash
4. The frontend establishes a Server-Sent Events (SSE) connection to `/chats/{chat_id}/messages/{message_id}/events`
5. The backend API sends events with queue position information while the message waits for processing

Sources:
- [website/src/components/Chat/ChatConversation.tsx:76-142]()
- [inference/server/oasst_inference_server/routes/chats.py:120-178]()
- [inference/server/oasst_inference_server/routes/chats.py:193-301]()
- [inference/server/oasst_inference_server/user_chat_repository.py:168-239]()

### Worker Processing

```mermaid
sequenceDiagram
    participant Redis as "Redis Queue"
    participant Worker as "Worker Node"
    participant BackendAPI as "Backend API"
    participant ModelServer as "Model Server"
    participant MessageQueue as "Message-specific Queue"
    
    Worker->>Redis: Poll for work
    Redis-->>Worker: Message ID
    Worker->>BackendAPI: Request message thread
    BackendAPI-->>Worker: Thread data
    
    Worker->>Worker: Prepare prompt
    Worker->>ModelServer: Request text generation
    ModelServer-->>Worker: Stream tokens
    
    loop For each token
        Worker-->>MessageQueue: Send token
    end
    
    Worker-->>MessageQueue: Send completion message
```

When a worker picks up the message for processing:

1. The worker polls the Redis queue and receives a message ID
2. The worker requests the message thread from the backend API
3. The worker prepares a prompt based on the message thread
4. The worker sends the prompt to the model server for text generation
5. As tokens are generated, the worker streams them to a message-specific queue
6. When generation is complete, the worker sends a completion message

Sources:
- [inference/worker/__main__.py:78-96]()
- [inference/worker/work.py:98-226]()
- [inference/server/oasst_inference_server/routes/workers.py:88-273]()
- [inference/server/oasst_inference_server/routes/workers.py:303-331]()

### Response Streaming

```mermaid
sequenceDiagram
    participant Frontend as "Web Frontend"
    participant BackendAPI as "Backend API"
    participant MessageQueue as "Message-specific Queue"
    participant Database
    
    Frontend->>BackendAPI: SSE Connection active
    loop Until completion
        MessageQueue-->>BackendAPI: Token event
        BackendAPI-->>Frontend: Stream: Token event
        Frontend-->>User: Update display with token
    end
    
    MessageQueue-->>BackendAPI: Completion event
    BackendAPI->>Database: Update message as complete
    BackendAPI-->>Frontend: Stream: Message complete event
    Frontend-->>User: Display complete message
```

The response is streamed back to the user in real-time:

1. The frontend maintains an active SSE connection to the backend API
2. As tokens are added to the message queue, they are streamed to the frontend
3. The frontend updates the UI to display each token as it arrives
4. When the completion message is received, the backend API updates the message in the database
5. A message complete event is sent to the frontend
6. The frontend finalizes the display of the message

Sources:
- [inference/server/oasst_inference_server/routes/chats.py:193-301]()
- [website/src/components/Chat/ChatConversation.tsx:104-131]()
- [website/src/components/Chat/ChatConversation.tsx:488-507]()

## Message Data Model and States

The database stores messages with the following structure:

```mermaid
erDiagram
    DbChat ||--o{ DbMessage : contains
    DbMessage ||--o{ DbReport : has
    
    DbChat {
        string id PK
        string user_id FK
        datetime created_at
        datetime modified_at
        string title
        bool hidden
        bool allow_data_use
        string active_thread_tail_message_id
    }
    
    DbMessage {
        string id PK
        string chat_id FK
        string role "prompter or assistant"
        string parent_id
        datetime created_at
        string content
        string state
        json work_parameters
        datetime work_begin_at
        datetime work_end_at
        string worker_id
        string worker_compat_hash
        int score
    }
```

Messages can exist in the following states:

| State | Description |
|-------|-------------|
| `manual` | Manually entered message (e.g., user message) |
| `pending` | Assistant message waiting in queue |
| `in_progress` | Message currently being processed by a worker |
| `complete` | Successfully completed message |
| `aborted_by_worker` | Message aborted due to worker error |
| `cancelled` | Message cancelled by user or system |
| `timeout` | Message timed out during processing |

Sources:
- [inference/server/oasst_inference_server/models/chat.py:11-75]()
- [oasst-shared/oasst_shared/schemas/inference.py:234-241]()

## Work Parameters and Model Configuration

When initiating an assistant message, the frontend provides several parameters that control generation:

```typescript
const assistant_arg: InferencePostAssistantMessageParams = {
  chat_id: chatId,
  parent_id: parentId,
  model_config_name: model_config_name,
  sampling_parameters: {
    temperature: temperature,
    top_p: top_p,
    top_k: top_k,
    typical_p: typical_p,
    repetition_penalty: repetition_penalty,
    max_new_tokens: max_new_tokens
  },
  plugins: plugins,
  user_profile: custom_instructions?.user_profile,
  user_response_instructions: custom_instructions?.user_response_instructions,
};
```

These parameters determine:
- Which model is used for generation
- How the model samples tokens (temperature, top_p, etc.)
- Maximum length of the generated response
- Which plugins are available for the model to use
- Custom user instructions that guide the response

Sources:
- [website/src/components/Chat/ChatConversation.tsx:78-87]()
- [oasst-shared/oasst_shared/schemas/inference.py:118-124]()
- [oasst-shared/oasst_shared/model_configs.py:4-21]()

## Queuing System and Worker Distribution

Messages are distributed to workers through Redis queues:

```mermaid
graph TD
    BackendAPI["Backend API"] -->|"enqueue(message_id)"| WorkQueue["Work Queue<br>(model_compat_hash)"]
    
    subgraph "Worker Nodes"
        Worker1["Worker 1<br>(model_config_A)"] -->|"dequeue()"| WorkQueue
        Worker2["Worker 2<br>(model_config_A)"] -->|"dequeue()"| WorkQueue
        Worker3["Worker 3<br>(model_config_B)"] -->|"dequeue()"| WorkQueueB["Work Queue<br>(other_compat_hash)"]
    end
    
    MessageQueue1["Message Queue<br>(message_id_1)"] --> EventStream1["Event Stream 1"]
    MessageQueue2["Message Queue<br>(message_id_2)"] --> EventStream2["Event Stream 2"]
```

Key aspects of the queuing system:

1. Each model has its own work queue identified by a compatibility hash
2. Workers poll only the queues for models they support
3. Each message has its own dedicated queue for streaming tokens
4. The SSE endpoint consumes from the message-specific queue

Sources:
- [inference/server/oasst_inference_server/routes/chats.py:164-167]()
- [inference/server/oasst_inference_server/routes/workers.py:117-135]()
- [inference/server/oasst_inference_server/routes/chats.py:209-240]()

## Error Handling and Recovery

The system includes mechanisms for handling various failure cases:

### Worker Disconnection Recovery

If a worker disconnects while processing a message:

```mermaid
sequenceDiagram
    participant Worker as "Worker Node"
    participant BackendAPI as "Backend API"
    participant Redis as "Redis Queue"
    participant Database
    
    Worker->>Worker: Processing message
    Worker--xBackendAPI: Connection lost
    
    BackendAPI->>Database: Mark message as pending
    BackendAPI->>Redis: Requeue message ID
    
    Note over Redis: Message available for other workers
```

1. The backend API detects the disconnection
2. The message is marked as pending in the database
3. The message ID is requeued in the Redis queue
4. Another worker can pick it up and continue processing

Sources:
- [inference/server/oasst_inference_server/routes/workers.py:236-252]()

### Message Timeout

```mermaid
sequenceDiagram
    participant BackendAPI as "Backend API"
    participant Worker as "Worker Node"
    participant MessageQueue as "Message Queue"
    participant Frontend as "Web Frontend"
    
    BackendAPI->>Worker: Start work (message)
    Note over BackendAPI: Check message age
    BackendAPI->>BackendAPI: Message too old
    BackendAPI->>MessageQueue: Send timeout error
    MessageQueue-->>Frontend: Stream: Error event
    Frontend-->>User: Display timeout message
```

If a message has been waiting too long:

1. When a worker tries to start work on an old message, the backend API checks its age
2. If the message exceeds the timeout threshold, it's marked as timed out
3. An error event is sent to the frontend
4. The user is notified that the message timed out

Sources:
- [inference/server/oasst_inference_server/chat_repository.py:50-56]()
- [inference/server/oasst_inference_server/routes/workers.py:438-447]()

## Plugin Integration

When plugins are enabled, the chat flow includes additional steps:

```mermaid
sequenceDiagram
    participant Worker as "Worker Node"
    participant ModelServer as "Model Server"
    participant Plugin as "External Plugin API"
    participant MessageQueue as "Message Queue"
    participant Frontend as "Web Frontend"
    
    Worker->>ModelServer: Initial prompt
    ModelServer-->>Worker: Initial generation with tool selection
    
    loop Plugin interaction loop
        Worker->>Plugin: API request based on model output
        Plugin-->>Worker: API response
        Worker-->>MessageQueue: Plugin intermediate response
        MessageQueue-->>Frontend: Stream: Plugin thought and action
        
        Worker->>ModelServer: Prompt with tool response
        ModelServer-->>Worker: Next generation step
    end
    
    Worker-->>MessageQueue: Final text generation
```

The plugin flow adds:

1. The model decides whether to use a plugin based on the user query
2. If a plugin is selected, the worker makes API calls to the plugin
3. Intermediate plugin thoughts and actions are streamed to the frontend
4. The model receives the plugin response and generates a final answer
5. The completed response includes information about plugin usage

Sources:
- [inference/worker/work.py:104-116]()
- [inference/worker/chat_chain.py:104-366]()
- [inference/server/oasst_inference_server/routes/workers.py:215-226]()
- [inference/server/oasst_inference_server/routes/chats.py:260-269]()
- [website/src/components/Chat/ChatConversation.tsx:508-534]()

## Message Processing Lifecycle

The complete lifecycle of a message in the system:

```mermaid
stateDiagram-v2
    [*] --> manual: User creates message
    [*] --> pending: System creates assistant message
    pending --> in_progress: Worker picks up message
    pending --> cancelled: User/system cancels
    pending --> timeout: Message wait too long
    in_progress --> complete: Generation successful
    in_progress --> aborted_by_worker: Error during generation
    in_progress --> pending: Worker disconnects
    complete --> [*]
    cancelled --> [*]
    timeout --> [*]
    aborted_by_worker --> [*]
```

This state machine shows all possible transitions for a message in the system.

Sources:
- [inference/server/oasst_inference_server/models/chat.py:43-55]()
- [inference/server/oasst_inference_server/chat_repository.py:40-118]()

## End-to-End Flow Example

To summarize, here's the complete flow for a typical chat interaction:

1. User creates a new chat through the web interface
2. User sends a message, stored as a "prompter" message
3. Frontend requests an assistant message with model parameters
4. Backend creates a pending assistant message and adds it to a work queue
5. Frontend establishes SSE connection to stream the response
6. Worker polls the queue and receives the message ID
7. Worker fetches the message thread and prepares a prompt
8. Worker sends the prompt to the model server for text generation
9. As tokens are generated, they are streamed to the frontend
10. When generation is complete, the message is marked as complete in the database
11. The frontend displays the complete message to the user

Sources:
- [website/src/components/Chat/ChatConversation.tsx]()
- [inference/server/oasst_inference_server/routes/chats.py]()
- [inference/worker/work.py]()
- [inference/server/oasst_inference_server/routes/workers.py]()

---

# Page: Model Training

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/model_training/README.md](model/model_training/README.md)
- [model/model_training/check_dataset_counts.py](model/model_training/check_dataset_counts.py)
- [model/model_training/configs/config.yaml](model/model_training/configs/config.yaml)
- [model/model_training/configs/config_rl.yaml](model/model_training/configs/config_rl.yaml)
- [model/model_training/configs/ppo_config.yaml](model/model_training/configs/ppo_config.yaml)
- [model/model_training/configs/zero3_config_falcon.json](model/model_training/configs/zero3_config_falcon.json)
- [model/model_training/configs/zero_config_sft_65b.json](model/model_training/configs/zero_config_sft_65b.json)
- [model/model_training/custom_datasets/__init__.py](model/model_training/custom_datasets/__init__.py)
- [model/model_training/custom_datasets/dialogue_collator.py](model/model_training/custom_datasets/dialogue_collator.py)
- [model/model_training/custom_datasets/formatting.py](model/model_training/custom_datasets/formatting.py)
- [model/model_training/custom_datasets/instruction.py](model/model_training/custom_datasets/instruction.py)
- [model/model_training/custom_datasets/pretrain_datasets.py](model/model_training/custom_datasets/pretrain_datasets.py)
- [model/model_training/custom_datasets/prompt_dialogue.py](model/model_training/custom_datasets/prompt_dialogue.py)
- [model/model_training/custom_datasets/qa_datasets.py](model/model_training/custom_datasets/qa_datasets.py)
- [model/model_training/custom_datasets/utils.py](model/model_training/custom_datasets/utils.py)
- [model/model_training/models/__init__.py](model/model_training/models/__init__.py)
- [model/model_training/models/patching.py](model/model_training/models/patching.py)
- [model/model_training/models/patching_falcon.py](model/model_training/models/patching_falcon.py)
- [model/model_training/models/patching_utils.py](model/model_training/models/patching_utils.py)
- [model/model_training/models/peft_modeling.py](model/model_training/models/peft_modeling.py)
- [model/model_training/models/prefix_llama.py](model/model_training/models/prefix_llama.py)
- [model/model_training/models/rope.py](model/model_training/models/rope.py)
- [model/model_training/tests/test_formatting.py](model/model_training/tests/test_formatting.py)
- [model/model_training/tests/test_patched_falcon.py](model/model_training/tests/test_patched_falcon.py)
- [model/model_training/tools/model_chat.py](model/model_training/tools/model_chat.py)
- [model/model_training/tools/model_cli.py](model/model_training/tools/model_cli.py)
- [model/model_training/trainer_rl.py](model/model_training/trainer_rl.py)
- [model/model_training/trainer_sft.py](model/model_training/trainer_sft.py)
- [model/model_training/utils/ppo_utils.py](model/model_training/utils/ppo_utils.py)
- [model/model_training/utils/utils.py](model/model_training/utils/utils.py)
- [model/pyproject.toml](model/pyproject.toml)

</details>



This page documents the model training system of Open Assistant, which is responsible for training the large language models (LLMs) that power the assistant. The training system encompasses supervised fine-tuning (SFT), reward modeling (RM), and reinforcement learning from human feedback (RLHF) pipelines that transform pre-trained language models into conversational assistants.

For information about the inference system that serves these models, see [Inference System](#4), and for backend API details, see [Backend API](#3).

## Overview

The model training system takes pre-trained language models (like LLaMA, Pythia, or Falcon) and fine-tunes them on carefully curated datasets through multiple stages:

1. **Supervised Fine-Tuning (SFT)**: Training models to follow instructions and generate helpful responses
2. **Reward Modeling (RM)**: Training models to evaluate response quality
3. **Reinforcement Learning (RLHF)**: Optimizing models based on human preferences using PPO (Proximal Policy Optimization)

```mermaid
flowchart TD
    subgraph "Model Training Pipeline"
        Config["Configuration Files\nYAML Configuration"] --> DataLoading["Data Loading\nget_dataset()"]
        Config --> ModelLoading["Model Loading\nget_model()"]
        
        DataLoading --> |Multiple datasets| DataCollator["Dialog Data Collator"]
        ModelLoading --> ModelPatching["Model Patching\nflash attention, RoPE scaling"]
        
        DataCollator --> SFTTrainer["SFT Trainer"]
        ModelPatching --> SFTTrainer
        
        SFTTrainer --> |"Supervised\nFine-Tuning"| SFTModel["SFT Model"]
        SFTModel --> |"Input for"| RMTrainer["Reward Model Trainer"]
        
        RMTrainer --> |"Reward\nModeling"| RMModel["Reward Model"]
        
        SFTModel --> RLTrainer["RL Trainer\n(PPO)"]
        RMModel --> RLTrainer
        RLTrainer --> |"Reinforcement\nLearning"| FinalModel["Final Trained Model"]
    end
```

Sources: 
- [model/model_training/configs/config.yaml:1-921]()
- [model/model_training/trainer_sft.py:1-482]()
- [model/model_training/trainer_rl.py:1-201]()

## Training Configuration

Training configurations are defined in YAML files that specify hyperparameters, model settings, dataset choices, and optimization options. These configurations can be mixed and combined through command-line arguments.

### Configuration Structure

The configuration system allows for modular definitions that can be combined:

```
python trainer_sft.py --configs galactica-125m webgpt_dataset_only per_digit_tokens
```

This combines the base settings with model-specific and dataset-specific configurations.

Key configuration components include:

| Component Type | Purpose | Examples |
|----------------|---------|----------|
| Base Models | Pre-trained model selection | LLaMA, Pythia, Falcon |
| Training Params | Learning rates, batch sizes | learning_rate, batch_size |
| Dataset Selection | Which datasets to use | oasst_export, alpaca, webgpt |
| Optimization | Training optimizations | flash_attention, residual_dropout |
| Special Tokens | Token handling configuration | use_system_tag, system_prefix |

Sources:
- [model/model_training/configs/config.yaml:1-921]()
- [model/model_training/trainer_sft.py:169-238]()

## Supervised Fine-Tuning

The SFT stage trains a language model to follow instructions and generate helpful responses by learning from human-generated examples.

### SFT Trainer

The core of supervised fine-tuning is implemented in the `SFTTrainer` class, which extends Hugging Face's `Trainer` with custom loss computation and data handling.

```mermaid
classDiagram
    class SFTTrainer {
        +train_collate_fn
        +loss_fct
        +sampler
        +compute_loss()
        +_compute_loss()
        +prediction_step()
        +get_train_dataloader()
    }
    
    SFTTrainer --|> Trainer
    
    class DialogueDataCollator {
        +tokenizer
        +max_length
        +random_offset_probability
        +label_masking
        +samples_mixing
        +process_one()
        +__call__()
    }
    
    SFTTrainer --> DialogueDataCollator : uses
    
    class PerDatasetSampler {
        +dataset_sizes
        +dataset_size_per_epoch
        +seed
        +__iter__()
        +set_epoch()
    }
    
    SFTTrainer --> PerDatasetSampler : optional
```

The SFT training process:
1. Loads and initializes the model and tokenizer
2. Creates dataset loaders and collators
3. Sets up optimizers and learning rate schedulers
4. Runs the training loop with gradient accumulation and checkpointing
5. Evaluates on validation sets and logs metrics
6. Saves the trained model

Sources:
- [model/model_training/trainer_sft.py:51-166]()
- [model/model_training/custom_datasets/dialogue_collator.py:1-209]()
- [model/model_training/utils/utils.py:38-127]()

## Dataset Management

The training pipeline supports numerous datasets that are loaded, processed, and mixed according to the training configuration.

### Dataset Types

```mermaid
graph TD
    subgraph "Dataset Categories"
        QA["QA Datasets\n(squad_v2, trivia_qa, etc.)"]
        Instruction["Instruction Datasets\n(alpaca, humaneval)"]
        Summary["Summarization Datasets\n(xsum, cnn_dailymail)"]
        Dialogue["Dialogue Datasets\n(oasst_export, soda)"]
        Translation["Translation Datasets\n(wmt2019, dive_mt)"]
        Pretrain["Pretrain Datasets\n(red_pajama)"]
    end
    
    QA --> DatasetEntry
    Instruction --> DatasetEntry
    Summary --> DatasetEntry
    Dialogue --> DatasetEntry
    Translation --> DatasetEntry
    Pretrain --> DatasetEntry
    
    subgraph "Format Processing"
        DatasetEntry["DatasetEntry\n(Common Format)"] --> DialogueCollator["DialogueDataCollator"]
        DialogueCollator --> TokenizedBatches["Tokenized Batches"]
    end
```

### Dataset Loading and Mixing

Datasets are loaded via the `get_dataset` function that:

1. Loads individual datasets based on configuration
2. Applies filtering and preprocessing
3. Creates train/validation splits
4. Combines multiple datasets into a single training set

A custom `PerDatasetSampler` enables sophisticated sampling strategies:
- Drawing fixed numbers of samples from each dataset
- Controlling the mixture proportions
- Supporting length-based ordering for optimal batching

Sources:
- [model/model_training/custom_datasets/__init__.py:1-205]()
- [model/model_training/custom_datasets/qa_datasets.py:1-601]()
- [model/model_training/custom_datasets/instruction.py:1-182]()
- [model/model_training/custom_datasets/prompt_dialogue.py:1-255]()

## Data Formatting and Tokenization

Training data must be consistently formatted to teach the model proper dialogue conventions. This is handled through specialized formatting classes.

### Dialogue Formatting System

```mermaid
flowchart LR
    subgraph "Data Formatting Pipeline"
        DatasetEntry["DatasetEntry Classes"] --> Formatting["Formatting Layer"]
        Formatting --> TokenizedInput["Tokenized Input"]
        
        subgraph "Entry Types"
            SFT["DatasetEntrySft\n(Conversation Format)"]
            RM["DatasetEntryRm\n(Ranked Responses)"]
            LM["DatasetEntryLm\n(Language Modeling)"]
        end
        
        subgraph "Special Tokens"
            QA_TOKENS["QA_SPECIAL_TOKENS\n(Question/Answer/System)"]
        end
        
        SFT --> DatasetEntry
        RM --> DatasetEntry
        LM --> DatasetEntry
        QA_TOKENS --> Formatting
    end
```

The formatting system:
1. Defines special tokens for different roles (prompter, assistant, system)
2. Applies consistent formatting to all dataset types
3. Handles conversation history and multi-turn dialogues
4. Supports system messages and metadata

Example conversation format:
```
<|system|>You are a helpful assistant.<|endoftext|>
<|prompter|>What is the capital of France?<|endoftext|>
<|assistant|>The capital of France is Paris.<|endoftext|>
```

Sources:
- [model/model_training/custom_datasets/formatting.py:1-268]()
- [model/model_training/custom_datasets/dialogue_collator.py:1-209]()

## Model Patching and Optimization

Various techniques are applied to enhance model training efficiency and capabilities.

### Model Patching

```mermaid
flowchart TD
    subgraph "Model Patching System"
        Model["Base Model\n(LLaMA, Pythia, Falcon)"] --> FlashAttention["Flash Attention Patching"]
        Model --> RoPEScaling["RoPE Scaling Patching"]
        Model --> ResidualDropout["Residual Dropout Patching"]
        Model --> PEFT["Parameter-Efficient Fine-Tuning\n(LoRA, Prefix Tuning)"]
        
        FlashAttention --> OptimizedModel["Optimized Model"]
        RoPEScaling --> OptimizedModel
        ResidualDropout --> OptimizedModel
        PEFT --> OptimizedModel
    end
```

Key optimization techniques:
1. **Flash Attention**: Faster and more memory-efficient attention computation
2. **RoPE Scaling**: Enhanced position encoding for longer contexts
3. **Residual Dropout**: Improved regularization for better generalization
4. **Parameter-Efficient Fine-Tuning (PEFT)**: LoRA and prefix tuning for efficient adaptation

Sources:
- [model/model_training/models/patching.py:1-255]()
- [model/model_training/models/rope.py:1-65]()
- [model/model_training/models/peft_modeling.py:1-119]()

## Reinforcement Learning from Human Feedback (RLHF)

RLHF uses reinforcement learning to further improve model outputs based on human preference data.

### RL Training Pipeline

```mermaid
flowchart TD
    subgraph "RLHF Training Pipeline"
        SFTModel["SFT Model"] --> PPOTrainer["PPO Trainer"]
        RMModel["Reward Model"] --> PPOTrainer
        
        PPOTrainer --> |"Generate Responses"| Responses["Model Responses"]
        Responses --> |"Score with RM"| ScoredResponses["Scored Responses"]
        ScoredResponses --> |"Compute Advantage"| PPOUpdate["PPO Update"]
        PPOUpdate --> |"Update Policy"| ImprovedModel["Improved Model"]
        
        TritonServer["Triton Inference Server"] --> |"Reward Computation"| PPOTrainer
    end
```

The RLHF process:
1. Starts with a supervised fine-tuned model (policy)
2. Uses a reward model to score generated responses
3. Applies PPO to update the policy based on rewards
4. Balances improvements against divergence from the original model
5. Uses Triton Inference Server for efficient reward computation

Sources:
- [model/model_training/trainer_rl.py:1-201]()
- [model/model_training/configs/config_rl.yaml:1-86]()
- [model/model_training/configs/ppo_config.yaml:1-62]()

## Supported Models and Datasets

The framework supports various models and datasets for training.

### Supported Models

| Model Family | Sizes | Notes |
|--------------|-------|-------|
| LLaMA | 7B, 13B, 30B, 65B | Support for flash attention and RoPE scaling |
| Pythia | 70M, 1B, 6.9B, 12B | Deduped versions recommended |
| Falcon | 7B | With flash attention support |
| GPT-NeoX | Various | With reward modeling support |
| Cerebras | 6.7B, 13B | Default tokenizer from 13B |

### Key Datasets

| Dataset Type | Examples | Purpose |
|--------------|----------|---------|
| Open Assistant | oasst_export | High-quality conversational data |
| Instruction | alpaca, dolly15k | Following general instructions |
| Question-Answering | webgpt, squad_v2 | Factual knowledge |
| Summarization | xsum, cnn_dailymail | Text summarization |
| Code | code_alpaca, humaneval | Programming and code generation |
| Domain-Specific | gsm8k, math_qa | Specialized knowledge |

Sources:
- [model/model_training/configs/config.yaml:1-921]()
- [model/model_training/custom_datasets/__init__.py:39-78]()
- [model/model_training/custom_datasets/qa_datasets.py:104-155]()

## Training Pipeline Execution

The model training system is executed through command-line scripts with modular configuration options.

### SFT Training

```bash
python trainer_sft.py --configs llama-13b oasst_export_eu
```

### RL Training

```bash
python trainer_rl.py --configs defaults defaults_rlhf llama_rlhf oasst_export_latin_cyrillic_rlhf
```

The training pipeline automatically handles:
- Device placement and distributed training
- Gradient accumulation and mixed precision
- Checkpointing and resuming training
- Metrics logging to Weights & Biases

Sources:
- [model/model_training/README.md:24-31]()
- [model/model_training/trainer_sft.py:284-478]()
- [model/model_training/trainer_rl.py:111-197]()

## Testing and Evaluation

Once a model is trained, it can be tested and evaluated using the provided tools.

### Interactive Testing

The repository includes tools for interactively testing models:

```bash
python tools/model_cli.py --model_path saved_model
python tools/model_chat.py --model_path saved_model
```

These tools allow for conversational interaction with the model to assess quality and behaviors.

Sources:
- [model/model_training/README.md:156-174]()
- [model/model_training/tools/model_cli.py:1-122]()
- [model/model_training/tools/model_chat.py:1-151]()

## DeepSpeed Integration

The training system integrates with DeepSpeed for efficient training on multiple GPUs.

```bash
deepspeed trainer_sft.py --configs defaults your-model-name --deepspeed
```

DeepSpeed configuration options in `configs/zero_config.json` support:
- ZeRO-3 optimization for memory efficiency
- Mixed precision training
- Gradient checkpointing
- CPU offloading

Sources:
- [model/model_training/README.md:201-213]()
- [model/model_training/configs/zero3_config_falcon.json:1-51]()
- [model/model_training/configs/zero_config_sft_65b.json:1-59]()

## Dependencies and Requirements

The model training system requires several dependencies, defined in `pyproject.toml`:

- PyTorch and Transformers
- Accelerate and DeepSpeed
- PEFT for parameter-efficient fine-tuning
- Flash-Attention for optimization
- Datasets and Evaluate for data handling
- Wandb for experiment tracking

Custom patches may require additional dependencies like FlashAttention.

Sources:
- [model/pyproject.toml:1-49]()
- [model/model_training/README.md:3-21]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/model_training/README.md](model/model_training/README.md)
- [model/model_training/check_dataset_counts.py](model/model_training/check_dataset_counts.py)
- [model/model_training/configs/config.yaml](model/model_training/configs/config.yaml)
- [model/model_training/configs/config_rl.yaml](model/model_training/configs/config_rl.yaml)
- [model/model_training/configs/ppo_config.yaml](model/model_training/configs/ppo_config.yaml)
- [model/model_training/configs/zero3_config_falcon.json](model/model_training/configs/zero3_config_falcon.json)
- [model/model_training/configs/zero_config_sft_65b.json](model/model_training/configs/zero_config_sft_65b.json)
- [model/model_training/custom_datasets/__init__.py](model/model_training/custom_datasets/__init__.py)
- [model/model_training/custom_datasets/dialogue_collator.py](model/model_training/custom_datasets/dialogue_collator.py)
- [model/model_training/custom_datasets/formatting.py](model/model_training/custom_datasets/formatting.py)
- [model/model_training/custom_datasets/instruction.py](model/model_training/custom_datasets/instruction.py)
- [model/model_training/custom_datasets/pretrain_datasets.py](model/model_training/custom_datasets/pretrain_datasets.py)
- [model/model_training/custom_datasets/prompt_dialogue.py](model/model_training/custom_datasets/prompt_dialogue.py)
- [model/model_training/custom_datasets/qa_datasets.py](model/model_training/custom_datasets/qa_datasets.py)
- [model/model_training/custom_datasets/utils.py](model/model_training/custom_datasets/utils.py)
- [model/model_training/models/__init__.py](model/model_training/models/__init__.py)
- [model/model_training/models/patching.py](model/model_training/models/patching.py)
- [model/model_training/models/patching_falcon.py](model/model_training/models/patching_falcon.py)
- [model/model_training/models/patching_utils.py](model/model_training/models/patching_utils.py)
- [model/model_training/models/peft_modeling.py](model/model_training/models/peft_modeling.py)
- [model/model_training/models/prefix_llama.py](model/model_training/models/prefix_llama.py)
- [model/model_training/models/rope.py](model/model_training/models/rope.py)
- [model/model_training/tests/test_formatting.py](model/model_training/tests/test_formatting.py)
- [model/model_training/tests/test_patched_falcon.py](model/model_training/tests/test_patched_falcon.py)
- [model/model_training/tools/model_chat.py](model/model_training/tools/model_chat.py)
- [model/model_training/tools/model_cli.py](model/model_training/tools/model_cli.py)
- [model/model_training/trainer_rl.py](model/model_training/trainer_rl.py)
- [model/model_training/trainer_sft.py](model/model_training/trainer_sft.py)
- [model/model_training/utils/ppo_utils.py](model/model_training/utils/ppo_utils.py)
- [model/model_training/utils/utils.py](model/model_training/utils/utils.py)
- [model/pyproject.toml](model/pyproject.toml)

</details>



This document explains the model training pipeline in Open Assistant, focusing on how the system trains and fine-tunes large language models. It covers the architecture and workflow of the training pipeline, including dataset preparation, the supervised fine-tuning (SFT) process, reward modeling (RM), and reinforcement learning with human feedback (RLHF).

For information about dataset management specifically, see [Dataset Management](#5.2).

## Pipeline Overview

The training pipeline in Open Assistant consists of three main stages:

1. **Supervised Fine-Tuning (SFT)**: Models are trained on human-generated conversations to improve their ability to follow instructions and generate helpful responses.
2. **Reward Modeling (RM)**: Models are trained to predict which responses are better than others, creating a "reward function" for reinforcement learning.
3. **Reinforcement Learning (RL)**: Using the reward model, we further optimize the policy (language model) through reinforcement learning techniques like Proximal Policy Optimization (PPO).

This sequence follows established best practices in aligning language models with human preferences.

```mermaid
flowchart TD
    subgraph "Training Pipeline Components"
        Config["Configuration\nYAML Files"] --> |Parameters| DataLoading["Dataset Loading\nget_dataset()"]
        Config --> |Parameters| ModelLoading["Model Loading\nget_model()"]
        
        DataLoading --> |Multiple datasets| DataCollator["Dialog Data Collator\nTokenization & Batching"]
        ModelLoading --> ModelPatching["Model Optimization\nFlash attention, RoPE"]
        
        DataCollator --> SFTTrainer["SFT Trainer\nSupervised Fine-Tuning"]
        ModelPatching --> SFTTrainer
        
        SFTTrainer --> |Fine-Tuned\nModel| SFTModel["SFT Model"]
        SFTModel --> |Base Model for| RMTrainer["RM Trainer"]
        
        RMTrainer --> |Preference\nLearning| RMModel["Reward Model"]
        
        SFTModel --> RLTrainer["RL Trainer\nPPO"]
        RMModel --> |Reward\nSignals| RLTrainer
        RLTrainer --> |Optimized\nPolicy| FinalModel["Final Model"]
    end
    
    style SFTTrainer stroke:#000,stroke-width:2px
    style RMTrainer stroke:#000,stroke-width:2px
    style RLTrainer stroke:#000,stroke-width:2px
```

Sources:
- [model/model_training/configs/config.yaml:1-922]()
- [model/model_training/trainer_sft.py:1-482]()
- [model/model_training/trainer_rl.py:1-201]()

## Configuration System

The training pipeline is highly configurable through YAML configuration files. These configurations control everything from model selection and hyperparameters to dataset choices and optimization techniques.

### Core Configuration Structure

The configuration system is based on a layered approach where defaults can be overridden by specific configurations:

```mermaid
flowchart TD
    BaseConfig["Base Configuration\n(defaults)"] --> |Override| ModelConfig["Model-Specific Config\n(e.g., llama-30b)"]
    BaseConfig --> |Override| DatasetConfig["Dataset-Specific Config\n(e.g., oasst_export)"]
    ModelConfig --> |Combine| FinalConfig["Final Training Configuration"]
    DatasetConfig --> |Combine| FinalConfig
    CustomArgs["Command Line Arguments"] --> |Override| FinalConfig
```

### Key Configuration Parameters

Configurations control various aspects of training, including:

| Parameter Category | Examples | Purpose |
|-------------------|----------|---------|
| Model Parameters | `model_name`, `dtype` | Specify which model to load and in what format |
| Training Hyperparameters | `learning_rate`, `batch_size` | Control the training dynamics |
| Optimization Options | `gradient_checkpointing`, `use_flash_attention` | Enable memory and speed optimizations |
| Dataset Selection | `datasets`, `datasets_extra` | Specify which datasets to use for training |
| Pipeline Controls | `save_steps`, `eval_steps` | Control checkpointing and evaluation frequency |

Sources:
- [model/model_training/configs/config.yaml:1-922]()
- [model/model_training/trainer_sft.py:169-238]()

## Dataset Management

The training pipeline supports a wide variety of datasets, which are loaded through a unified interface.

### Dataset Loading Process

```mermaid
flowchart TD
    ConfigData["Dataset Configuration"] --> DatasetRegistry["Dataset Registry\ncustom_datasets/__init__.py"]
    DatasetRegistry --> |Resolve Dataset Type| LoadDataset["get_one_dataset()\nLoad Specific Dataset"]
    LoadDataset --> |For QA Datasets| QADataset["QADataset Class"]
    LoadDataset --> |For Instruction| InstructionDataset["InstructionDataset Class"]
    LoadDataset --> |For Dialogue| DialogueDatasets["Dialogue Datasets\nDolphinMix, Vicuna, etc."]
    LoadDataset --> |For Pretraining| PretrainDataset["PretrainDataset\nRedPajama, FanFics"]
    
    QADataset --> ProcessedDataset["Processed Dataset Entries"]
    InstructionDataset --> ProcessedDataset
    DialogueDatasets --> ProcessedDataset
    PretrainDataset --> ProcessedDataset
    
    ProcessedDataset --> |Optional Sampling| PerDatasetSampler["PerDatasetSampler\nBalance Different Sources"]
    ProcessedDataset --> TrainValSplit["train_val_dataset()\nSplit for Evaluation"]
```

### Supported Dataset Types

The system supports multiple types of datasets:

1. **QA Datasets**: Question-answer pairs from sources like SQuAD, TriviaQA
2. **Instruction Datasets**: Instruction-following data from sources like Alpaca
3. **Dialogue Datasets**: Multi-turn conversations from sources like OASST, Vicuna
4. **Pretraining Datasets**: General text corpora for language modeling

Each dataset is converted into a standard format (`DatasetEntry`) for consistent processing.

Sources:
- [model/model_training/custom_datasets/__init__.py:1-205]()
- [model/model_training/custom_datasets/qa_datasets.py:1-680]()
- [model/model_training/custom_datasets/instruction.py:1-182]()
- [model/model_training/custom_datasets/prompt_dialogue.py:1-254]()
- [model/model_training/custom_datasets/pretrain_datasets.py:1-83]()

## Data Formatting and Collation

Before training, data needs to be properly formatted and collated into batches.

### Dialog Formatting System

```mermaid
flowchart TD
    Entry["DatasetEntry\nConversation Data"] --> |Format| FormattedText["Special Token Formatted Text"]
    
    FormattedText --> |Tokenize| Tokenized["Tokenized Text"]
    Tokenized --> |Create Label Masks| MaskedTokens["Tokens with Training Masks"]
    
    MaskedTokens --> |Batch| Collator["DialogueDataCollator"]
    Collator --> |Create Tensors| BatchedData["Batched Data for Training"]
    
    subgraph "Special Tokens"
        SystemToken["<|system|>\nSystem Message"]
        QuestionToken["<|prompter|>\nHuman Message"]
        AnswerToken["<|assistant|>\nAssistant Message"]
        EOSToken["</s>\nEnd of Sequence"]
    end
```

The `DialogueDataCollator` handles several key functions:
- Adding special tokens to mark different parts of conversations
- Creating attention masks
- Creating label masks (to only train on assistant responses)
- Handling system messages and properties
- Batch padding and truncation

Sources:
- [model/model_training/custom_datasets/dialogue_collator.py:1-209]()
- [model/model_training/custom_datasets/formatting.py:1-268]()

## Supervised Fine-Tuning (SFT)

The SFT training process is the fundamental stage of the pipeline and is managed by the `SFTTrainer` class.

### SFT Training Loop

```mermaid
flowchart TD
    Config["Training Configuration\nfrom YAML + Args"] --> Initialize["Initialize RNG & Tokenizer"]
    Initialize --> LoadDatasets["Load Datasets\nget_dataset()"]
    LoadDatasets --> CreateCollator["Create DialogueDataCollator"]
    
    CreateCollator --> CreateSampler["Create Dataset Sampler\nBalanced Sampling"]
    
    LoadDatasets --> LoadModel["Load Base Model\nget_model()"]
    LoadModel --> PatchModel["Patch Model\nFlash Attention, RoPE, etc."]
    
    PatchModel --> SetupTrainer["Setup SFTTrainer"]
    CreateSampler --> SetupTrainer
    
    SetupTrainer --> TrainLoop["Training Loop\nForward Pass + Loss Calculation"]
    TrainLoop --> ComputeLoss["Compute Loss\nMasked Cross-Entropy"]
    ComputeLoss --> BackwardPass["Backward Pass\nGradient Computation"]
    BackwardPass --> OptimizeStep["Optimizer Step\nUpdate Weights"]
    
    OptimizeStep --> Evaluation["Evaluation"]
    Evaluation --> Checkpointing["Save Checkpoint"]
    Checkpointing --> |Repeat| TrainLoop
```

### Key Components of SFT

1. **SFTTrainer**: The central class that coordinates the training process
2. **DialogueDataCollator**: Handles tokenization and batch creation
3. **PerDatasetSampler**: Provides customized sampling from multiple datasets
4. **Loss Calculation**: Computes masked language modeling loss on assistant responses only

Sources:
- [model/model_training/trainer_sft.py:51-166]()
- [model/model_training/trainer_sft.py:284-478]()
- [model/model_training/utils/utils.py:38-137]()

## Model Optimization Techniques

The training pipeline implements several optimization techniques to improve training efficiency and model performance.

### Model Patching System

```mermaid
flowchart TD
    Model["Base Language Model"] --> |Check Architecture| ArchitectureCheck["Architecture Detection"]
    
    ArchitectureCheck --> |LLaMA| LlamaPatching["LLaMA-Specific Patching"]
    ArchitectureCheck --> |Falcon| FalconPatching["Falcon-Specific Patching"]
    ArchitectureCheck --> |NeoX| NeoXPatching["NeoX-Specific Patching"]
    
    LlamaPatching --> |Flash Attention| FlashAttention["Flash Self-Attention\nMemory-Efficient Attention"]
    FalconPatching --> |Flash Attention| FlashAttention
    NeoXPatching --> |Flash Attention| FlashAttention
    
    LlamaPatching --> |Position Embeddings| RoPEPatching["RoPE Scaling\nHandle Longer Sequences"]
    FalconPatching --> |Position Embeddings| RoPEPatching
    
    LlamaPatching --> |Dropout| ResidualDropout["Residual Dropout\nImproved Generalization"]
    FalconPatching --> |Dropout| ResidualDropout
    NeoXPatching --> |Dropout| ResidualDropout
    
    FlashAttention --> OptimizedModel["Optimized Model for Training"]
    RoPEPatching --> OptimizedModel
    ResidualDropout --> OptimizedModel
```

### Key Optimizations

1. **Flash Attention**: Memory-efficient attention implementation that speeds up training
2. **RoPE Scaling**: Position embedding scaling for better handling of longer sequences
3. **Residual Dropout**: Stochastic depth technique to improve model generalization
4. **Gradient Checkpointing**: Memory optimization to trade computation for reduced memory usage
5. **Mixed Precision Training**: Training in lower precision formats (fp16/bf16) for speed and memory efficiency

Sources:
- [model/model_training/models/patching.py:1-255]()
- [model/model_training/models/patching_utils.py:1-60]()
- [model/model_training/models/rope.py:1-64]()
- [model/model_training/trainer_sft.py:420-426]()

## Parameter-Efficient Fine-Tuning (PEFT)

The training pipeline supports parameter-efficient fine-tuning methods like LoRA (Low-Rank Adaptation) to reduce the number of trainable parameters.

```mermaid
flowchart TD
    Model["Base Language Model"] --> |PEFT Config| PEFTCheck["Check PEFT Type"]
    
    PEFTCheck --> |LoRA| LoRASetup["LoRA Configuration\nr, alpha, target modules"]
    PEFTCheck --> |Prefix Tuning| PrefixSetup["Prefix Tuning Configuration\nvirtual tokens, projection"]
    
    LoRASetup --> |Get Linear Layers| TargetLayers["Identify Target Modules"]
    PrefixSetup --> PEFTModel["PEFT Model Creation"]
    
    TargetLayers --> LoRAModel["Apply LoRA Adapters"]
    LoRAModel --> PEFTModel
    
    PEFTModel --> |Print Stats| TrainableParams["Print Trainable Parameters %"]
    TrainableParams --> OptimizedTraining["Parameter-Efficient Training"]
```

PEFT methods like LoRA add small trainable modules to the model rather than fine-tuning all parameters, providing several advantages:
- Reduced memory requirements
- Faster training
- Easier model distribution (small adapter files)
- Better generalization in some cases

Sources:
- [model/model_training/models/peft_modeling.py:1-119]()
- [model/model_training/trainer_sft.py:427-431]()

## Reinforcement Learning from Human Feedback (RLHF)

The final stage of the training pipeline uses reinforcement learning to further align the model with human preferences.

### RLHF Pipeline

```mermaid
flowchart TD
    SFTModel["SFT Model\nPolicy"] --> RLTrainer["RL Trainer\ntrlx Library"]
    RewardModel["Reward Model\nPreference Predictor"] --> |Generate Rewards| RLTrainer
    
    RLTrainer --> |Sample Responses| ResponseGeneration["Generate Responses"]
    ResponseGeneration --> |Compute Rewards| RewardComputation["Compute Rewards"]
    RewardComputation --> |Compute Advantage| AdvantageEstimation["Advantage Estimation"]
    AdvantageEstimation --> |Update Policy| PPOUpdate["PPO Policy Update"]
    
    PPOUpdate --> |KL Penalty| KLDivergence["KL Divergence from Reference"]
    KLDivergence --> |Optimize| OptimizedPolicy["Optimized Policy Model"]
    
    subgraph "Triton Server Integration"
        TritonRewardServer["Reward Model Triton Server"]
        TritonReferenceServer["Reference Model Triton Server"]
    end
    
    TritonRewardServer --> |Fast Inference| RewardComputation
    TritonReferenceServer --> |Reference Logprobs| KLDivergence
```

The RLHF process uses the trlx library and consists of several key steps:
1. Generate responses using the current policy model
2. Evaluate responses using the reward model
3. Compute advantages and optimize the policy using PPO
4. Apply a KL penalty to prevent divergence from the reference model

Sources:
- [model/model_training/trainer_rl.py:1-201]()
- [model/model_training/configs/config_rl.yaml:1-92]()
- [model/model_training/configs/ppo_config.yaml:1-62]()

## Running the Training Pipeline

To use the training pipeline, users typically:

1. Configure the training settings in a YAML file or override defaults via command line
2. Run the appropriate trainer script based on the training stage (SFT, RM, or RL)
3. Monitor training progress and evaluate the resulting models

### Example Command for SFT

```bash
python trainer_sft.py --configs llama-7b webgpt_dataset_only --deepspeed
```

This command would:
1. Load the llama-7b model configuration (architecture, hyperparameters)
2. Use only the webgpt dataset for training
3. Enable DeepSpeed for distributed training

Sources:
- [model/model_training/README.md:24-32]()
- [model/model_training/trainer_sft.py:169-238]()

## Integration with Distributed Training

The training pipeline supports distributed training through DeepSpeed, which enables training larger models across multiple GPUs and machines.

```mermaid
flowchart TD
    TrainingScript["trainer_sft.py\nMain Script"] --> |Check| DeepSpeedFlag["--deepspeed Flag"]
    
    DeepSpeedFlag --> |Enabled| DSConfig["Load DeepSpeed Config\nZero Optimization"]
    DSConfig --> |Configure| TrainingArgs["Create Training Arguments"]
    
    TrainingArgs --> |Initialize| DSEngine["DeepSpeed Engine"]
    DSEngine --> |Manage| GPUs["Multiple GPUs"]
    
    GPUs --> |Shard Model| ModelSharding["Model Parameter Sharding"]
    GPUs --> |Shard Optimizer| OptimizerSharding["Optimizer State Sharding"]
    
    ModelSharding --> DistributedTraining["Distributed Training"]
    OptimizerSharding --> DistributedTraining
    
    DistributedTraining --> |Synchronize| AllReduce["Gradient All-Reduce"]
    AllReduce --> |Update| GlobalModel["Global Model Update"]
```

DeepSpeed configurations in the system support various optimization levels (Zero-1, Zero-2, Zero-3) with options for:
- Optimizer state offloading to CPU
- Parameter offloading to CPU
- Gradient accumulation
- Mixed precision training

Sources:
- [model/model_training/trainer_sft.py:222-226]()
- [model/model_training/configs/zero_config_sft_65b.json:1-59]()
- [model/model_training/configs/zero3_config_falcon.json:1-51]()

## Conclusion

The Open Assistant training pipeline is a comprehensive system for fine-tuning large language models through supervised learning, reward modeling, and reinforcement learning. Its modular design allows for flexibility in dataset selection, model architecture, and training techniques, while optimizations like Flash Attention and parameter-efficient fine-tuning make it possible to train large models efficiently.

The pipeline integrates with various datasets and model architectures, supports distributed training, and implements modern techniques for aligning language models with human preferences.

---

# Page: Dataset Management

# Dataset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/datasets/__init__.py](data/datasets/__init__.py)
- [data/datasets/fa-isna-news/README.md](data/datasets/fa-isna-news/README.md)
- [data/datasets/fa-wikipedia/README.md](data/datasets/fa-wikipedia/README.md)
- [data/datasets/instructional_codesearchnet_python/GenerateOpenAssistantInstructionResponseFormat.ipynb](data/datasets/instructional_codesearchnet_python/GenerateOpenAssistantInstructionResponseFormat.ipynb)
- [data/datasets/instructional_codesearchnet_python/README.md](data/datasets/instructional_codesearchnet_python/README.md)
- [data/datasets/instructional_codesearchnet_python/Summarize_codesearchnet_for_python.ipynb](data/datasets/instructional_codesearchnet_python/Summarize_codesearchnet_for_python.ipynb)
- [data/datasets/tlcv2.0_oa/README.md](data/datasets/tlcv2.0_oa/README.md)
- [data/datasets/tlcv2.0_oa/tlcv2_0_oa.ipynb](data/datasets/tlcv2.0_oa/tlcv2_0_oa.ipynb)
- [model/model_training/configs/config.yaml](model/model_training/configs/config.yaml)
- [model/model_training/configs/zero3_config_falcon.json](model/model_training/configs/zero3_config_falcon.json)
- [model/model_training/custom_datasets/__init__.py](model/model_training/custom_datasets/__init__.py)
- [model/model_training/custom_datasets/dialogue_collator.py](model/model_training/custom_datasets/dialogue_collator.py)
- [model/model_training/custom_datasets/formatting.py](model/model_training/custom_datasets/formatting.py)
- [model/model_training/custom_datasets/instruction.py](model/model_training/custom_datasets/instruction.py)
- [model/model_training/custom_datasets/pretrain_datasets.py](model/model_training/custom_datasets/pretrain_datasets.py)
- [model/model_training/custom_datasets/prompt_dialogue.py](model/model_training/custom_datasets/prompt_dialogue.py)
- [model/model_training/custom_datasets/qa_datasets.py](model/model_training/custom_datasets/qa_datasets.py)
- [model/model_training/custom_datasets/utils.py](model/model_training/custom_datasets/utils.py)
- [model/model_training/models/__init__.py](model/model_training/models/__init__.py)
- [model/model_training/models/patching.py](model/model_training/models/patching.py)
- [model/model_training/models/patching_falcon.py](model/model_training/models/patching_falcon.py)
- [model/model_training/models/patching_utils.py](model/model_training/models/patching_utils.py)
- [model/model_training/models/rope.py](model/model_training/models/rope.py)
- [model/model_training/tests/test_formatting.py](model/model_training/tests/test_formatting.py)
- [model/model_training/tests/test_patched_falcon.py](model/model_training/tests/test_patched_falcon.py)
- [model/model_training/trainer_sft.py](model/model_training/trainer_sft.py)
- [model/pyproject.toml](model/pyproject.toml)

</details>



This document explains how datasets are managed, processed, and integrated into the Open Assistant training pipeline. It covers dataset configuration, loading, transformation, and how they interface with the model training components. For information about the overall training pipeline, see [Training Pipeline](#5.1).

## Overview

The dataset management system provides a flexible framework for:

1. Loading data from various sources (HuggingFace datasets, local files, etc.)
2. Processing and transforming raw data into training-ready formats
3. Mixing and sampling from multiple datasets
4. Configuring dataset behavior through YAML configurations

This system enables the training pipeline to work with a diverse range of data sources while providing a consistent interface to the model trainers.

```mermaid
graph TD
    subgraph "Dataset Management System"
        Config["Configuration\nYAML Files"] --> DatasetLoading["Dataset Loading\nget_dataset()"]
        DatasetLoading --> DatasetProcessing["Dataset Processing\nDialogueDataCollator"]
        DatasetProcessing --> TrainingIntegration["Training Integration\nSFTTrainer"]
    end
    
    subgraph "External Data Sources"
        HFDatasets["HuggingFace Datasets"] --> DatasetLoading
        LocalFiles["Local Files\n(JSONL, etc.)"] --> DatasetLoading
        ExportedData["OASST Exported Data"] --> DatasetLoading
    end
    
    subgraph "Dataset Types"
        QADatasets["QA Datasets"] --> DatasetLoading
        InstructionDatasets["Instruction Datasets"] --> DatasetLoading
        DialogueDatasets["Dialogue Datasets"] --> DatasetLoading
        PretrainDatasets["Pretrain Datasets"] --> DatasetLoading
    end
    
    TrainingIntegration --> ModelTraining["Model Training"]
```

Sources: [model/model_training/trainer_sft.py](), [model/model_training/custom_datasets/__init__.py](), [model/model_training/configs/config.yaml]()

## Dataset Categories and Registries

Open Assistant organizes datasets into several categories, each with a dedicated registry or mapping to facilitate loading and configuration.

### Dataset Registries

```mermaid
classDiagram
    class DatasetRegistry {
        Dict[str, Any]
    }
    
    class TEXT_DATASETS {
        "gutenberg_english": "sedthh/gutenberg_english"
        "gutenberg_multilang": "sedthh/gutenberg_multilang" 
        "tv_dialogue": "sedthh/tv_dialogue"
        Other text datasets...
    }
    
    class INSTRUCTION_DATASETS {
        "humaneval_mbpp_codegen_qa": {...}
        "grade_school_math_instructions": {...}
        "recipes": {...}
        Other instruction datasets...
    }
    
    class QA_DATASETS {
        "squad_v2": {...}
        "trivia_qa_nocontext": {...}
        "adversarial_qa": {...}
        Other QA datasets...
    }
    
    class SUMMARIZATION_DATASETS {
        "xsum"
        "cnn_dailymail"
        "samsum"
        Other summarization datasets...
    }
    
    DatasetRegistry <|-- TEXT_DATASETS
    DatasetRegistry <|-- INSTRUCTION_DATASETS 
    DatasetRegistry <|-- QA_DATASETS
    DatasetRegistry <|-- SUMMARIZATION_DATASETS
```

Sources: [model/model_training/custom_datasets/__init__.py:1-44](), [model/model_training/custom_datasets/qa_datasets.py:102-154]()

### Dataset Categories

The system supports several types of datasets for different training objectives:

1. **Text Datasets**: Raw text for general language modeling
2. **QA Datasets**: Question-answer pairs for dialogue training
3. **Instruction Datasets**: Instruction-response pairs for supervised fine-tuning
4. **Summarization Datasets**: Article-summary pairs for text summarization
5. **Translation Datasets**: Parallel text for machine translation
6. **Dialogue Datasets**: Multi-turn conversations
7. **Pretrain Datasets**: Large corpora for pretraining language models
8. **RM Datasets**: Datasets formatted for reward modeling
9. **RL Datasets**: Datasets for reinforcement learning

Each category has specialized loading and processing logic tailored to its structure and purpose.

Sources: [model/model_training/custom_datasets/__init__.py:39-78]()

## Dataset Loading Process

The dataset loading process starts from YAML configuration and ends with training-ready dataset objects:

```mermaid
flowchart TD
    Config["YAML Configuration"] --> |"configs['defaults']['datasets']"| DatasetList["List of Dataset Names"]
    
    DatasetList --> get_dataset["get_dataset()"]
    get_dataset --> |"For each dataset"| get_one_dataset["get_one_dataset()"]
    
    subgraph "Dataset Loading Pipeline"
        get_one_dataset --> CheckMode["Check Mode\n(sft, rm, rl)"]
        CheckMode --> LoadDataset["Load Dataset\n(QADataset, InstructionDataset, etc.)"]
        LoadDataset --> |"If no validation set"| SplitTrainVal["Split into Train/Val\ntrain_val_dataset()"]
        LoadDataset --> |"If has validation set"| TrainValSets["Train and Val Sets"]
        SplitTrainVal --> TrainValSets
        TrainValSets --> LimitValSet["Limit Validation Set Size\n(if max_val_set specified)"]
    end
    
    LimitValSet --> FinalDatasets["Final train, eval Datasets"]
```

Sources: [model/model_training/custom_datasets/__init__.py:81-204]()

### Loading Single Datasets

The `get_one_dataset` function is the central component that handles loading from different dataset types:

```mermaid
flowchart TD
    get_one_dataset["get_one_dataset(dataset_name, mode, ...)"] --> CheckDatasetType["Check Dataset Type"]
    
    CheckDatasetType --> |"QA dataset"| LoadQADataset["QADataset(dataset_name, ...)"]
    CheckDatasetType --> |"Summarization dataset"| LoadSummarization["SummarizationDataset(dataset_name, ...)"]
    CheckDatasetType --> |"Instruction dataset"| LoadInstruction["InstructionDataset(dataset_name, ...)"]
    CheckDatasetType --> |"OASST export"| LoadOASST["load_oasst_export(...)"]
    CheckDatasetType --> |"Other specialized dataset"| LoadSpecialized["Specialized Dataset Loader"]
    
    LoadQADataset --> ReturnDatasets["Return train, eval datasets"]
    LoadSummarization --> ReturnDatasets
    LoadInstruction --> SplitDataset["train_val_dataset(dataset, val_split)"]
    LoadOASST --> ReturnDatasets
    LoadSpecialized --> ReturnDatasets
    
    SplitDataset --> ReturnDatasets
```

Sources: [model/model_training/custom_datasets/__init__.py:91-204]()

## Dataset Configuration

Datasets are configured through YAML files, with the primary configuration in `config.yaml`. This enables flexible selection and mixing of datasets for different training scenarios.

### Basic Configuration Structure

```yaml
defaults:
  datasets:
    - webgpt
    - squad_v2
    - adversarial_qa
    - trivia_qa_nocontext
    # Other datasets...
  datasets_extra: [] # For additional datasets
```

### Dataset-Specific Configuration

Some datasets accept additional parameters:

```yaml
soda:
  input_max_length: 1024  # Maximum input length for SODA dataset

oasst_export:
  lang: "bg,ca,cs,da,de,en,es,fr,hr,hu,it,nl,pl,pt,ro,ru,sl,sr,sv,uk"
  hf_dataset_name: "OpenAssistant/oasst1"
  val_split: 0.05
```

### Configuration Profiles

The system supports different dataset configurations for specific models or training scenarios:

```yaml
oasst_only:
  datasets:
    - oasst_export:
        lang: "bg,ca,cs,da,de,en,es,fr,hr,hu,it,nl,pl,pt,ro,ru,sl,sr,sv,uk"
        hf_dataset_name: OpenAssistant/oasst1
        val_split: 0.05
  sort_by_length: false
  use_custom_sampler: false
```

Sources: [model/model_training/configs/config.yaml:1-194](), [model/model_training/configs/config.yaml:197-228]()

## Data Formats and Structures

The system uses several standardized formats to represent different types of dataset entries.

### Core Data Structures

```mermaid
classDiagram
    class Role {
        <<enum>>
        prompter
        assistant
    }
    
    class Mode {
        <<enum>>
        sft
        rm
        rl
    }
    
    class Utterance {
        text: str
        role: Role
        lang: str|None
        quality: float|None
        humor: float|None
        creativity: float|None
        context: str|None
        
        system_tag(eos_token, enabled, property_dropout, add_length) str
    }
    
    class DatasetEntry {
        <<abstract>>
    }
    
    class DatasetEntrySft {
        conversation: List[Utterance]
        system_message: Optional[str]
        
        get_formatted(eos_token, use_system_tag, system_property_dropout, system_add_length) List[str]
    }
    
    class DatasetEntryLm {
        text: str|None
    }
    
    class DatasetEntryRm {
        messages: List[Utterance]|None
        replies: List[Utterance]
        
        get_formatted(eos_token, use_system_tag, system_property_dropout, system_add_length, max_replies) Tuple[str, List[str]]
    }
    
    DatasetEntry <|-- DatasetEntrySft
    DatasetEntry <|-- DatasetEntryLm
    DatasetEntry <|-- DatasetEntryRm
    DatasetEntrySft *-- "many" Utterance
    DatasetEntryRm *-- "many" Utterance
```

Sources: [model/model_training/custom_datasets/formatting.py:10-268]()

### Special Tokens

The system uses special tokens to mark different parts of a conversation:

```python
QA_SPECIAL_TOKENS = {
    "Question": "<|prompter|>",
    "Answer": "<|assistant|>",
    "System": "<|system|>",
    "StartPrefix": "<|prefix_begin|>",
    "EndPrefix": "<|prefix_end|>",
}
```

Sources: [model/model_training/custom_datasets/formatting.py:10-16]()

## Data Transformation Pipeline

Raw datasets are transformed into training-ready format through several processing steps:

```mermaid
flowchart TD
    RawData["Raw Data\n(Various Sources)"] --> DatasetLoading["Dataset Loading\nget_one_dataset()"]
    
    DatasetLoading --> DatasetObject["Dataset Object\n(QADataset, InstructionDataset, etc.)"]
    
    DatasetObject --> |"__getitem__()"| DatasetEntry["DatasetEntry Object\n(DatasetEntrySft, DatasetEntryLm, etc.)"]
    
    DatasetEntry --> |"get_formatted()"| FormattedText["Formatted Text\nwith Special Tokens"]
    
    FormattedText --> DialogueCollator["DialogueDataCollator"]
    
    DialogueCollator --> |"process_one()"| ProcessedItem["Processed Item\n(input_ids, attention_mask, label_masks)"]
    
    DialogueCollator --> |"__call__()"| BatchedData["Batched Data\nfor Training"]
    
    BatchedData --> TrainerModel["SFT Trainer / Model"]
```

Sources: [model/model_training/trainer_sft.py:327-365](), [model/model_training/custom_datasets/dialogue_collator.py:19-209]()

### Dialogue Data Collator

The `DialogueDataCollator` is a critical component that:

1. Processes individual dataset entries into model inputs
2. Handles formatting with special tokens
3. Creates label masks for excluding certain tokens from loss computation
4. Performs batching and padding
5. Optionally mixes shorter sequences to maximize computational efficiency

Sources: [model/model_training/custom_datasets/dialogue_collator.py:19-209]()

## Integration with Training

The dataset management system interfaces with the training system primarily through the `SFTTrainer` class.

```mermaid
flowchart TD
    ArgumentParsing["Argument Parsing\nargument_parsing()"] --> TrainingConf["Training Configuration"]
    
    TrainingConf --> |"get_dataset()"| Datasets["train, evals Datasets"]
    
    TrainingConf --> |"get_tokenizer()"| Tokenizer["Tokenizer"]
    
    Tokenizer --> DialogueCollator["DialogueDataCollator"]
    
    Datasets --> |"If use_custom_sampler"| CustomSampler["Per-Dataset Sampler"]
    CustomSampler --> Trainer["SFTTrainer"]
    
    Datasets --> Trainer
    DialogueCollator --> Trainer
    
    Trainer --> |"train()"| ModelTraining["Model Training"]
```

Sources: [model/model_training/trainer_sft.py:168-246](), [model/model_training/trainer_sft.py:284-478]()

### Dataset Sampling

For multi-dataset training, a custom sampler (`PerDatasetSampler`) can be used to control the sampling probability from each dataset. This allows oversampling or undersampling specific datasets based on their importance or size.

```python
sampler = PerDatasetSampler.build_sampler_from_config(
    training_conf,
    train.datasets,
    rank=training_conf.local_rank,
    world_size=training_conf.world_size,
    samples_length=samples_length,
    verbose=show_dataset_stats,
)
```

Sources: [model/model_training/trainer_sft.py:397-416]()

## Dataset Types in Detail

### Question-Answer Datasets

QA datasets are structured as pairs of questions and answers, and are handled by the `QADataset` class:

```mermaid
classDiagram
    class QADataset {
        DATASET_FORMAT_MAPPING: Dict
        dataset: Dataset
        index_fn: Callable
        no_val: bool
        
        __getitem__(idx) Tuple[str, str]
        __len__() int
    }
    
    class WebGPT {
        mode: str
        rows: List[DatasetEntry]
        
        __getitem__(idx) DatasetEntry
        __len__() int
    }
    
    class SODA {
        mode: str
        pairs: List[DatasetEntry]
        
        process_soda_convo(data, input_max_length) DatasetEntry|None
        __getitem__(idx) DatasetEntry
        __len__() int
    }
    
    QADataset <-- WebGPT
    QADataset <-- SODA
```

Sources: [model/model_training/custom_datasets/qa_datasets.py:103-185](), [model/model_training/custom_datasets/qa_datasets.py:188-230](), [model/model_training/custom_datasets/qa_datasets.py:232-280]()

### Instruction Datasets

Instruction datasets contain instruction-response pairs and are managed by the `InstructionDataset` class:

```mermaid
classDiagram
    class InstructionDataset {
        name: str
        mode: str
        dataset: List[Tuple[List[str], List[str]]]
        instruction_column: str
        response_column: str
        data_files: Optional[str]
        lang: Optional[str]
        
        __getitem__(idx) DatasetEntry
        __len__() int
    }
```

Sources: [model/model_training/custom_datasets/instruction.py:75-152]()

### Dialogue Datasets

Dialogue datasets represent multi-turn conversations and are processed by various specialized classes:

```mermaid
classDiagram
    class Gpt4All {
        mode: str
        rows: List[List[str]]
        
        process_conversation(conv) List[str]|None
        __getitem__(idx) List[str]|Tuple[str]
        __len__() int
    }
    
    class OrcaChat {
        name: str
        dataset: Dataset
        
        __getitem__(idx) DatasetEntrySft
        __len__() int
    }
    
    class DolphinMix {
        name: str
        dataset: Dataset
        conversations: List[Dict]
        max_char_len: int
        
        __getitem__(idx) DatasetEntrySft
        __len__() int
    }
```

Sources: [model/model_training/custom_datasets/prompt_dialogue.py:107-170](), [model/model_training/custom_datasets/prompt_dialogue.py:172-194](), [model/model_training/custom_datasets/prompt_dialogue.py:198-254]()

### Pretraining Datasets

Pretraining datasets provide large volumes of text for language model pretraining:

```mermaid
classDiagram
    class PretrainDataset {
        mode: str
        max_chunk_size: Optional[int]
        dataset: Dataset
        text_column_name: str
        index_map: List[Tuple[int, int, int]]
        
        __getitem__(idx) DatasetEntryLm
        __len__() int
    }
    
    class RedPajama {
        name: str
    }
    
    class FanFics {
        name: str
    }
    
    PretrainDataset <|-- RedPajama
    PretrainDataset <|-- FanFics
```

Sources: [model/model_training/custom_datasets/pretrain_datasets.py:12-44](), [model/model_training/custom_datasets/pretrain_datasets.py:47-63](), [model/model_training/custom_datasets/pretrain_datasets.py:66-82]()

## Creating Custom Datasets

To add a new dataset to the system, you need to:

1. Create a dataset class that inherits from `Dataset` and implements `__getitem__` and `__len__`
2. Register the dataset in the appropriate registry (e.g., `INSTRUCTION_DATASETS`, `QA_DATASETS`)
3. Add handling for the dataset in `get_one_dataset`
4. Optionally configure the dataset in the YAML configuration

### Example: Adding a New QA Dataset

```python
# 1. Define indexing function
def index_new_dataset(example):
    return example["question"], example["answer"]

# 2. Add to DATASET_FORMAT_MAPPING
QADataset.DATASET_FORMAT_MAPPING["new_dataset"] = {
    "index_fn": index_new_dataset,
    "name": "huggingface/new_dataset",
    "params": {"name": "main"},
}

# 3. Use in configuration
# datasets:
#   - new_dataset
```

Sources: [model/model_training/custom_datasets/qa_datasets.py:102-154]()

## Conclusion

The dataset management system in Open Assistant provides a flexible framework for loading, processing, and integrating diverse datasets into the model training pipeline. It supports various dataset types, enables mixing and sampling, and provides a consistent interface for the training components.

Key components include:
- Dataset registries and mappings for different dataset categories
- Loading functions to handle different data sources and formats
- Processing classes to transform raw data into training-ready formats
- Configuration options to control dataset behavior and selection

Understanding this system is crucial for extending the training pipeline with new datasets or modifying the training data mix for improved model performance.

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-frontend.yaml](.github/workflows/build-frontend.yaml)
- [.github/workflows/deploy-to-node.yaml](.github/workflows/deploy-to-node.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [ansible/.gitignore](ansible/.gitignore)
- [ansible/deploy-to-node.yaml](ansible/deploy-to-node.yaml)
- [ansible/inference/deploy-server.yaml](ansible/inference/deploy-server.yaml)
- [ansible/inference/deploy-worker.yaml](ansible/inference/deploy-worker.yaml)
- [ansible/inference/redis.conf](ansible/inference/redis.conf)
- [ansible/inference/test.inventory.ini](ansible/inference/test.inventory.ini)
- [docker/inference/Dockerfile.server](docker/inference/Dockerfile.server)
- [docker/inference/Dockerfile.worker-full](docker/inference/Dockerfile.worker-full)
- [inference/server/server_main.sh](inference/server/server_main.sh)
- [inference/worker/download_model.py](inference/worker/download_model.py)
- [inference/worker/run_worker_container.sh](inference/worker/run_worker_container.sh)
- [inference/worker/worker_full_main.sh](inference/worker/worker_full_main.sh)
- [website/src/flags.ts](website/src/flags.ts)

</details>



This page documents the deployment system for Open Assistant, which manages how all the components of the project are packaged, configured, and deployed to different environments. The deployment system uses Ansible playbooks, Docker containers, and GitHub Actions for continuous integration and deployment (CI/CD).

For information about setting up development and production environments, see [Environment Setup](#6.3).

## Deployment Architecture Overview

The Open Assistant deployment system follows a modern containerized architecture pattern with automated CI/CD pipelines. All components are packaged as Docker containers and deployed using Ansible playbooks, which are triggered either manually or via GitHub Actions workflows.

```mermaid
flowchart TD
    subgraph "CI/CD Pipeline"
        GithubRepo["GitHub Repository"] --> GithubActions["GitHub Actions"]
        GithubActions --> BuildImages["Build Docker Images"]
        GithubActions --> DeployWorkflow["Deploy to Node Workflow"]
    end
    
    DeployWorkflow --> AnsiblePlaybooks["Ansible Playbooks"]
    
    subgraph "Deployment System"
        AnsiblePlaybooks --> CoreDeploy["Core System Playbook"]
        AnsiblePlaybooks --> InferenceDeploy["Inference System Playbook"]
        
        CoreDeploy --> DockerCore["Docker Compose"]
        InferenceDeploy --> DockerInference["Docker Compose"]
    end
    
    subgraph "Hosted Services"
        DockerCore --> WebContainer["Web Frontend Container"]
        DockerCore --> BackendContainer["Backend API Container"]
        DockerCore --> CeleryContainer["Celery Workers Container"]
        DockerCore --> PostgresDB["PostgreSQL Databases"]
        DockerCore --> RedisCache["Redis Cache"]
        
        DockerInference --> InferenceServer["Inference Server Container"]
        DockerInference --> InferenceWorker["Inference Worker Container"]
        DockerInference --> InferenceRedis["Inference Redis Cache"]
        DockerInference --> InferencePostgres["Inference PostgreSQL"]
    end
```

Sources: [.github/workflows/deploy-to-node.yaml:1-154](), [ansible/deploy-to-node.yaml:1-298](), [ansible/inference/deploy-server.yaml:1-169]()

## CI/CD Pipeline

The CI/CD pipeline is implemented using GitHub Actions and consists of several key workflows:

### Release Workflow

The main entry point for the deployment process is the release workflow, which triggers on pushes to the main branch or when a release is created:

```mermaid
flowchart TD
    subgraph "Release Workflow"
        Trigger["Push to main/Release"] --> PreCommit["Pre-commit Checks"]
        PreCommit --> BuildBackend["Build Backend Image"]
        PreCommit --> BuildWebFrontend["Build Web Frontend Image"]
        PreCommit --> BuildInferenceServer["Build Inference Server Image"]
        PreCommit --> BuildWorkers["Build Worker Images"]
        
        BuildBackend --> DeployToNode["Deploy to Node"]
        BuildWebFrontend --> DeployToNode
        BuildInferenceServer --> DeployToNode
        BuildWorkers --> DeployToNode
    end
    
    subgraph "Environment Selection"
        DeployToNode --> |"Push to main"| DevEnvironment["Development Environment"]
        DeployToNode --> |"Release created"| StagingEnvironment["Staging Environment"]
    end
```

The workflow builds multiple Docker images for different components:
- `oasst-backend` - Backend API service
- `oasst-backend-worker` - Background worker for backend
- `oasst-web` - Web frontend
- `oasst-inference-server` - Inference API server
- `oasst-inference-worker-*` - Various worker images for different model serving needs

Sources: [.github/workflows/release.yaml:1-104](), [.github/workflows/build-frontend.yaml:1-30]()

### Deploy to Node Workflow

This workflow handles the actual deployment to target environments:

```mermaid
flowchart TD
    DeployWorkflow["deploy-to-node Workflow"] --> SetEnvironment["Set Environment Variables"]
    SetEnvironment --> RunCorePlaybook["Run Core Deployment Playbook"]
    RunCorePlaybook --> RunInferencePlaybook["Run Inference Deployment Playbook"]
    
    RunCorePlaybook --> |"Uses Ansible"| CorePlaybook["deploy-to-node.yaml"]
    RunInferencePlaybook --> |"Uses Ansible"| InferencePlaybook["inference/deploy-server.yaml"]
```

The workflow uses environment-specific secrets and variables to configure the deployment, including:
- API keys and credentials
- Database connection parameters
- Service URLs and ports
- Feature flags and configuration options

Sources: [.github/workflows/deploy-to-node.yaml:1-154]()

## Core System Deployment

The core system deployment is managed by the main Ansible playbook:

```mermaid
flowchart TD
    DeployPlaybook["deploy-to-node.yaml"] --> CreateNetwork["Create Docker Network"]
    CreateNetwork --> SetupRedis["Set up Redis Cache"]
    SetupRedis --> CreateVolumes["Create PostgreSQL Volumes"]
    CreateVolumes --> SetupPostgres["Set up PostgreSQL Containers"]
    SetupPostgres --> RunBackend["Deploy Backend API"]
    RunBackend --> SetupCelery["Setup Celery Worker"]
    SetupCelery --> SetupCeleryBeat["Setup Celery Beat"]
    SetupCeleryBeat --> RunWebFrontend["Deploy Web Frontend"]
    
    SetupRedis --> RedisContainer["oasst-{stack_name}-redis"]
    SetupPostgres --> PostgresBackend["oasst-{stack_name}-postgres-backend"]
    SetupPostgres --> PostgresWeb["oasst-{stack_name}-postgres-web"]
    RunBackend --> BackendContainer["oasst-{stack_name}-backend"]
    SetupCelery --> CeleryContainer["oasst-{stack_name}-celery-worker"]
    SetupCeleryBeat --> BeatContainer["oasst-{stack_name}-celery-worker-beat"]
    RunWebFrontend --> WebContainer["oasst-{stack_name}-web"]
```

The playbook performs the following steps:

1. Creates a Docker network named `oasst-{stack_name}`
2. Sets up Redis for caching and message queuing
3. Creates PostgreSQL volumes for data persistence (separate for backend and web)
4. Deploys the backend API container with environment-specific configuration
5. Sets up Celery workers and scheduler for background tasks
6. Deploys the web frontend container

All components are configured with appropriate environment variables and connected to the shared Docker network.

Sources: [ansible/deploy-to-node.yaml:1-298]()

## Inference System Deployment

The inference system deployment is handled by a separate Ansible playbook:

```mermaid
flowchart TD
    InferencePlaybook["inference/deploy-server.yaml"] --> CreateNetwork["Create Docker Network"]
    CreateNetwork --> SetupRedis["Set up Inference Redis"]
    SetupRedis --> CreateVolume["Create PostgreSQL Volume"]
    CreateVolume --> SetupPostgres["Set up PostgreSQL Container"]
    SetupPostgres --> DeployServer["Deploy Inference Server"]
    
    SetupRedis --> RedisContainer["oasst-inference-{stack_name}-redis"]
    SetupPostgres --> PostgresContainer["oasst-inference-{stack_name}-postgres"]
    DeployServer --> ServerContainer["oasst-inference-{stack_name}-server"]
```

The inference playbook:

1. Reuses the same Docker network as the core system (`oasst-{stack_name}`)
2. Sets up a dedicated Redis instance for inference tasks
3. Creates a PostgreSQL volume and container for inference data
4. Deploys the inference server container with appropriate configuration

The inference server is responsible for managing model inference requests and distributing tasks to worker nodes.

Sources: [ansible/inference/deploy-server.yaml:1-169]()

## Worker Deployment

Worker nodes handle the actual model execution and can be deployed in several ways:

### Container-based Worker Deployment

Workers can be deployed as Docker containers using either Ansible or a shell script:

```mermaid
flowchart TD
    DeployWorker["Worker Deployment"] --> AnsibleMethod["Via Ansible Playbook"]
    DeployWorker --> ScriptMethod["Via Shell Script"]
    
    AnsibleMethod --> WorkerPlaybook["inference/deploy-worker.yaml"]
    ScriptMethod --> RunScript["run_worker_container.sh"]
    
    WorkerPlaybook --> WorkerContainer1["Worker Container"]
    RunScript --> WorkerContainer2["Worker Container"]
    
    subgraph "Worker Types"
        WorkerFull["Full Worker"]
        WorkerHF["HuggingFace Worker"]
        WorkerStandalone["Standalone Worker"]
    end
```

Workers connect to the inference server via WebSockets and process inference requests. Multiple worker types are available:

- **Full Worker**: Includes an integrated text-generation-inference server
- **HuggingFace Worker**: Optimized for Hugging Face models
- **Standalone Worker**: Connects to an external model server

Sources: [ansible/inference/deploy-worker.yaml:1-40](), [inference/worker/run_worker_container.sh:1-53](), [inference/worker/worker_full_main.sh:1-56]()

## Server Startup and Scaling

The server containers use specific startup scripts to handle initialization and scaling:

### Inference Server Startup

```mermaid
flowchart TD
    ServerStart["server_main.sh"] --> CheckWorkers["Check GUNICORN_WORKERS"]
    CheckWorkers --> |"workers = 1"| SingleWorker["Use uvicorn directly"]
    CheckWorkers --> |"workers > 1"| MultiWorker["Use gunicorn with multiple workers"]
    
    SingleWorker --> DisablePrometheus["Disable Prometheus Multi-processing"]
    MultiWorker --> SetupPrometheus["Setup Prometheus Directory"]
    
    DisablePrometheus --> StartUvicorn["Start uvicorn server"]
    SetupPrometheus --> StartGunicorn["Start gunicorn with uvicorn workers"]
```

The inference server can run in either single-worker mode (using uvicorn directly) or multi-worker mode (using gunicorn with multiple uvicorn workers) for better performance on multi-core systems.

Sources: [inference/server/server_main.sh:1-15](), [docker/inference/Dockerfile.server:1-100]()

### Worker Startup

```mermaid
flowchart TD
    WorkerStart["worker_full_main.sh"] --> SetupHF["Set up HuggingFace cache"]
    SetupHF --> LoadConfig["Load model configuration"]
    LoadConfig --> DownloadModel["Download model files"]
    DownloadModel --> CheckGPUs["Check available CUDA devices"]
    
    CheckGPUs --> |"No GPU"| SingleWorker["Start single worker process"]
    CheckGPUs --> |"Multiple GPUs"| MultiWorker["Start worker per GPU"]
    
    SingleWorker --> StartTGI["Start text-generation-inference server"]
    SingleWorker --> StartWorker["Start worker process"]
    
    MultiWorker --> LoopGPUs["Loop through GPUs"]
    LoopGPUs --> StartTGIPerGPU["Start TGI server on GPU"]
    StartTGIPerGPU --> StartWorkerPerGPU["Start worker process for GPU"]
```

The worker startup script handles model loading, GPU allocation, and launching both the text-generation-inference server and the worker client that connects to the main inference server.

Sources: [inference/worker/worker_full_main.sh:1-56](), [inference/worker/download_model.py:1-22](), [docker/inference/Dockerfile.worker-full:1-35]()

## Environment Configuration

The deployment system uses a comprehensive set of environment variables to configure the components for different deployment environments:

| Category | Environment Variables | Purpose |
|----------|----------------------|---------|
| Authentication | `WEB_DISCORD_CLIENT_ID`, `WEB_DISCORD_CLIENT_SECRET`, `NEXTAUTH_SECRET` | Authentication service configuration |
| Database | `POSTGRES_PASSWORD`, `POSTGRES_HOST` | Database connection parameters |
| Infrastructure | `BACKEND_PORT`, `WEBSITE_PORT`, `INFERENCE_SERVER_PORT` | Network port configuration |
| Feature Flags | `DEBUG_USE_SEED_DATA`, `ENABLE_CHAT`, `MAINTENANCE_MODE` | Feature enablement |
| Performance | `MAX_WORKERS`, `GUNICORN_WORKERS` | Scaling and performance tuning |
| Security | `API_KEY`, `TRUSTED_CLIENT_KEYS`, `AUTH_SECRET` | Security configuration |
| Model Configuration | `ALLOWED_MODEL_CONFIG_NAMES`, `MODEL_CONFIG_NAME` | Model selection and configuration |

These variables are set in GitHub repository secrets and variables, and are passed to the Ansible playbooks during deployment.

Sources: [ansible/deploy-to-node.yaml:6-13](), [.github/workflows/deploy-to-node.yaml:32-112]()

## Deployment Environments

The deployment system supports multiple environments:

1. **Development (dev)**: Used for testing new features and integration
   - Deployed on pushes to the main branch
   - Feature flags set for development (e.g., `DEBUG_USE_SEED_DATA: true`)

2. **Staging**: Used for pre-production verification
   - Deployed when a GitHub release is created
   - More restrictive configuration than development

3. **Production**: Production environment (manual deployment)
   - Strict security settings
   - Performance-optimized configuration

The environment is determined by the `stack_name` variable in the Ansible playbooks and corresponding GitHub Actions workflows.

Sources: [.github/workflows/release.yaml:86-103]()

## Deployment Management

### Adding a New Component

To add a new component to the deployment pipeline:

1. Create a Dockerfile for the component
2. Add a build job to the release workflow
3. Update the relevant Ansible playbook to deploy the component
4. Configure environment variables and networking

### Updating Deployment Configuration

To modify deployment configuration:

1. Update environment variables in GitHub repository settings
2. For structural changes, modify the Ansible playbooks
3. For container changes, update the relevant Dockerfiles
4. For CI/CD changes, update the GitHub Actions workflows

Sources: [ansible/deploy-to-node.yaml:1-298](), [.github/workflows/deploy-to-node.yaml:1-154]()

## Troubleshooting

Common deployment issues and their solutions:

| Issue | Troubleshooting Steps |
|-------|----------------------|
| Container fails to start | Check Docker logs: `docker logs oasst-{stack_name}-{component}` |
| Database connection errors | Verify PostgreSQL container is running and passwords match |
| Redis connection issues | Check Redis container health and network configuration |
| Worker not processing jobs | Verify WebSocket connection to inference server |
| Authentication failures | Check authentication configuration variables |

Sources: [ansible/.gitignore:1-4]()

---

# Page: Ansible and Docker Configuration

# Ansible and Docker Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-frontend.yaml](.github/workflows/build-frontend.yaml)
- [.github/workflows/deploy-to-node.yaml](.github/workflows/deploy-to-node.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [ansible/.gitignore](ansible/.gitignore)
- [ansible/deploy-to-node.yaml](ansible/deploy-to-node.yaml)
- [ansible/inference/deploy-server.yaml](ansible/inference/deploy-server.yaml)
- [ansible/inference/deploy-worker.yaml](ansible/inference/deploy-worker.yaml)
- [ansible/inference/redis.conf](ansible/inference/redis.conf)
- [ansible/inference/test.inventory.ini](ansible/inference/test.inventory.ini)
- [docker/inference/Dockerfile.server](docker/inference/Dockerfile.server)
- [docker/inference/Dockerfile.worker-full](docker/inference/Dockerfile.worker-full)
- [inference/server/server_main.sh](inference/server/server_main.sh)
- [inference/worker/download_model.py](inference/worker/download_model.py)
- [inference/worker/run_worker_container.sh](inference/worker/run_worker_container.sh)
- [inference/worker/worker_full_main.sh](inference/worker/worker_full_main.sh)
- [website/src/flags.ts](website/src/flags.ts)

</details>



This document describes the deployment system for Open Assistant, focusing on the Ansible playbooks and Docker configurations used to deploy and manage the various components of the system. For information about the CI/CD pipeline, see [CI/CD Pipeline](#6.2).

## Deployment Architecture Overview

The Open Assistant deployment system uses Ansible playbooks to automate the deployment of Docker containers across multiple environments. The system supports different deployment stacks (development, staging, production) with appropriate configuration for each environment.

```mermaid
flowchart TD
    subgraph "GitHub Actions CI/CD"
        GithubPush["Push to Repository"] --> GithubWorkflow["GitHub Workflow\n(.github/workflows/release.yaml)"]
        GithubWorkflow --> |"Triggers"| DeployAction["Deploy to Node Action\n(.github/workflows/deploy-to-node.yaml)"]
    end

    subgraph "Ansible Deployment"
        DeployAction --> |"Executes"| AnsibleMain["Main Playbook\n(ansible/deploy-to-node.yaml)"]
        DeployAction --> |"Executes"| AnsibleInference["Inference Playbook\n(ansible/inference/deploy-server.yaml)"]
        
        AnsibleMain --> DockerNetwork["Docker Network Creation\n(oasst-[stack_name])"]
        AnsibleInference --> DockerNetwork
        
        DockerNetwork --> Containers
    end
    
    subgraph "Docker Containers"
        Containers["Container Deployment"]
        
        Containers --> BackendContainer["Backend Container\n(oasst-backend)"]
        Containers --> WebContainer["Web Frontend Container\n(oasst-web)"]
        Containers --> WorkerContainer["Celery Worker Container\n(oasst-celery-worker)"]
        Containers --> BeatContainer["Celery Beat Container\n(oasst-celery-worker-beat)"]
        Containers --> InferenceContainer["Inference Server Container\n(oasst-inference-server)"]
        
        Containers --> DatabaseContainer["PostgreSQL Container\n(oasst-postgres)"]
        Containers --> RedisContainer["Redis Container\n(oasst-redis)"]
    end
    
    WebContainer --> |"Calls API"| BackendContainer
    WebContainer --> |"Chat requests"| InferenceContainer
    BackendContainer --> |"Uses"| DatabaseContainer
    BackendContainer --> |"Uses"| RedisContainer
    WorkerContainer --> |"Uses"| DatabaseContainer
    WorkerContainer --> |"Uses"| RedisContainer
    InferenceContainer --> |"Uses"| DatabaseContainer
    InferenceContainer --> |"Uses"| RedisContainer
```

Sources:
- [ansible/deploy-to-node.yaml:1-296]()
- [.github/workflows/deploy-to-node.yaml:1-154]()
- [.github/workflows/release.yaml:1-104]()
- [ansible/inference/deploy-server.yaml:1-169]()

## Deployment Process

The deployment process begins when changes are pushed to the main branch or a release is created. This triggers the GitHub Actions workflow which:

1. Builds Docker images for all components
2. Triggers the deployment workflow with appropriate configuration
3. Executes Ansible playbooks to deploy the containers on the target nodes

```mermaid
sequenceDiagram
    participant Developer
    participant GitHub as GitHub Actions
    participant Builder as Docker Image Builder
    participant Ansible
    participant Server as Target Server
    
    Developer->>GitHub: Push to main branch or create release
    GitHub->>Builder: Trigger Docker image builds
    Builder->>GitHub: Report build completion
    GitHub->>Ansible: Execute deployment playbooks
    Ansible->>Server: Create Docker network
    Ansible->>Server: Create stack files directory
    Ansible->>Server: Deploy Redis container
    Ansible->>Server: Create PostgreSQL volumes
    Ansible->>Server: Deploy PostgreSQL containers
    Ansible->>Server: Deploy Backend API container
    Ansible->>Server: Deploy Celery worker containers
    Ansible->>Server: Deploy Web frontend container
    Ansible->>Server: Deploy Inference server container
    Server->>Ansible: Report deployment status
    Ansible->>GitHub: Report deployment completion
    GitHub->>Developer: Notify deployment success/failure
```

Sources:
- [.github/workflows/release.yaml:1-104]()
- [.github/workflows/deploy-to-node.yaml:1-154]()
- [ansible/deploy-to-node.yaml:1-296]()

## Ansible Playbooks

The Open Assistant deployment system uses two main Ansible playbooks:

1. **Main Deployment Playbook** ([ansible/deploy-to-node.yaml:1-296]()) - Deploys the core components including web frontend, backend API, and celery workers
2. **Inference Deployment Playbook** ([ansible/inference/deploy-server.yaml:1-169]()) - Deploys the inference server and its dependencies

### Main Deployment Playbook

The main deployment playbook performs the following tasks:

1. Creates a Docker network for the stack (`oasst-[stack_name]`)
2. Creates a stack files directory
3. Sets up Redis for task queuing
4. Creates PostgreSQL volumes for persistent data storage
5. Deploys PostgreSQL containers (for backend and web)
6. Deploys the backend API
7. Sets up Celery worker and beat containers
8. Deploys the web frontend

Key playbook variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `stack_name` | Deployment stack identifier | `dev` |
| `image_tag` | Docker image tag to deploy | `latest` |
| `backend_port` | Backend API port mapping | `8080` |
| `website_port` | Web frontend port mapping | `3000` |
| `postgres_password` | PostgreSQL password | `postgres` |
| `web_api_key` | API key for web to backend communication | `1234` |

Sources:
- [ansible/deploy-to-node.yaml:3-13]()
- [ansible/deploy-to-node.yaml:19-297]()

### Inference Deployment Playbook

The inference deployment playbook performs the following tasks:

1. Creates a Docker network (reuses the main network `oasst-[stack_name]`)
2. Creates a stack files directory
3. Sets up Redis for the inference system
4. Creates PostgreSQL volume for inference data
5. Deploys PostgreSQL container for inference
6. Deploys the inference server

Key playbook variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `stack_name` | Deployment stack identifier | `dev` |
| `image_tag` | Docker image tag to deploy | `latest` |
| `server_port` | Inference server port mapping | `8080` |

Sources:
- [ansible/inference/deploy-server.yaml:3-10]()
- [ansible/inference/deploy-server.yaml:11-169]()

## Docker Container Architecture

The deployment creates a network of interconnected Docker containers. Each container has a specific role in the system:

```mermaid
graph TD
    subgraph "Shared Services"
        Redis["Redis\n(oasst-{stack_name}-redis)"]
        PGBackend["PostgreSQL Backend\n(oasst-{stack_name}-postgres-backend)"]
        PGWeb["PostgreSQL Web\n(oasst-{stack_name}-postgres-web)"]
        PGInference["PostgreSQL Inference\n(oasst-{stack_name}-postgres-inference)"]
    end
    
    subgraph "Core Application"
        Backend["Backend API\n(oasst-{stack_name}-backend)"]
        CeleryWorker["Celery Worker\n(oasst-{stack_name}-celery-worker)"]
        CeleryBeat["Celery Beat\n(oasst-{stack_name}-celery-worker-beat)"]
        WebFrontend["Web Frontend\n(oasst-{stack_name}-web)"]
    end
    
    subgraph "Inference System"
        InferenceServer["Inference Server\n(oasst-{stack_name}-inference-server)"]
        InferenceRedis["Inference Redis\n(oasst-inference-{stack_name}-redis)"]
    end
    
    Backend --> PGBackend
    Backend --> Redis
    CeleryWorker --> PGBackend
    CeleryWorker --> Redis
    CeleryBeat --> PGBackend
    CeleryBeat --> Redis
    WebFrontend --> PGWeb
    WebFrontend --> |"API Calls"| Backend
    WebFrontend --> |"Chat Requests"| InferenceServer
    
    InferenceServer --> PGInference
    InferenceServer --> InferenceRedis
```

Sources:
- [ansible/deploy-to-node.yaml:19-297]()
- [ansible/inference/deploy-server.yaml:11-169]()

## Container Configurations

### Database Containers

PostgreSQL containers are deployed for three separate purposes:
1. Backend data storage
2. Web frontend data storage
3. Inference system data storage

These containers are configured with persistent volumes to ensure data durability across deployments.

Sources:
- [ansible/deploy-to-node.yaml:54-95]()
- [ansible/inference/deploy-server.yaml:47-82]()

### Redis Containers

Redis is used for:
1. Task queueing in the main system
2. Message queueing in the inference system

Each Redis instance is configured with a custom configuration file controlling memory usage.

Sources:
- [ansible/deploy-to-node.yaml:31-52]()
- [ansible/inference/deploy-server.yaml:23-45]()
- [ansible/inference/redis.conf:1-3]()

### Backend API Container

The backend API container runs the FastAPI application that provides the core APIs for the system. It connects to the backend PostgreSQL database and Redis for task queueing.

Key environment variables include:
- Database connection settings
- Redis connection settings
- Tree manager configuration
- Rate limiting settings
- API key configuration

Sources:
- [ansible/deploy-to-node.yaml:97-190]()

### Celery Worker Containers

Two Celery containers are deployed:
1. Worker container - processes background tasks
2. Beat container - schedules periodic tasks

Both containers connect to the same Redis and PostgreSQL instances as the backend API.

Sources:
- [ansible/deploy-to-node.yaml:191-225]()

### Web Frontend Container

The web frontend container runs the Next.js application that provides the user interface. It connects to the web PostgreSQL database for user data and communicates with the backend API for functional tasks.

Key environment variables include:
- Database connection settings
- Backend API URL and key
- Authentication configuration (NextAuth)
- External service credentials (Discord, Google)

Sources:
- [ansible/deploy-to-node.yaml:227-297]()

### Inference Server Container

The inference server container runs the inference API that provides model inference capabilities. It connects to its own PostgreSQL database and Redis instance.

Key environment variables include:
- Database connection settings
- Redis connection settings
- Authentication configuration
- Model configuration settings
- Queue settings

Sources:
- [ansible/inference/deploy-server.yaml:84-168]()
- [docker/inference/Dockerfile.server:1-100]()
- [inference/server/server_main.sh:1-15]()

## Docker Images

The system uses several Docker images that are built and published to GitHub Container Registry (ghcr.io):

| Image Name | Purpose | Dockerfile |
|------------|---------|------------|
| `oasst-backend` | Backend API server | `docker/Dockerfile.backend` |
| `oasst-backend-worker` | Celery worker for background tasks | `docker/Dockerfile.backend-worker` |
| `oasst-web` | Web frontend | `docker/Dockerfile.website` |
| `oasst-inference-server` | Inference server | `docker/inference/Dockerfile.server` |
| `oasst-inference-worker-full` | Complete inference worker | `docker/inference/Dockerfile.worker-full` |
| `oasst-inference-worker-hf` | HuggingFace-based inference worker | `docker/inference/Dockerfile.worker-hf` |
| `oasst-inference-worker-standalone` | Standalone inference worker | `docker/inference/Dockerfile.worker-standalone` |
| `oasst-postgres` | PostgreSQL database with backup capabilities | - |

Sources:
- [.github/workflows/release.yaml:14-85]()
- [docker/inference/Dockerfile.server:1-100]()
- [docker/inference/Dockerfile.worker-full:1-35]()

## Environment Configuration

The system supports different deployment environments through environment-specific configuration:

1. **Development (dev)** - Used for development and testing
   - Debug features enabled
   - Self-labeling allowed
   - Rate limiting disabled

2. **Staging** - Pre-production environment
   - Production-like settings
   - Used for final testing before production release

3. **Production** - Live environment
   - Full security features enabled
   - Rate limiting enabled
   - Debug features disabled

Configuration is provided through environment variables passed from GitHub Actions secrets and variables to the Ansible playbooks and then to the Docker containers.

Sources:
- [.github/workflows/deploy-to-node.yaml:30-112]()
- [.github/workflows/release.yaml:86-103]()
- [ansible/deploy-to-node.yaml:6-12]()

## Worker Configuration

The inference workers are configured separately from the main deployment. They connect to the inference server to process model inference requests.

Key settings include:
- Model configuration name
- Backend URL for connecting to the inference server
- API key for authentication
- GPU configuration

Sources:
- [inference/worker/worker_full_main.sh:1-56]()
- [inference/worker/run_worker_container.sh:1-53]()
- [ansible/inference/deploy-worker.yaml:1-40]()

## Summary

The Ansible and Docker configuration for Open Assistant provides a flexible, scalable deployment system that can be used across different environments. The system uses Docker containers for isolation and portability, and Ansible for automated deployment and configuration management. GitHub Actions integrates with this system to provide a complete CI/CD pipeline.

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-frontend.yaml](.github/workflows/build-frontend.yaml)
- [.github/workflows/deploy-to-node.yaml](.github/workflows/deploy-to-node.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [ansible/.gitignore](ansible/.gitignore)
- [ansible/deploy-to-node.yaml](ansible/deploy-to-node.yaml)
- [ansible/inference/deploy-server.yaml](ansible/inference/deploy-server.yaml)
- [ansible/inference/deploy-worker.yaml](ansible/inference/deploy-worker.yaml)
- [ansible/inference/redis.conf](ansible/inference/redis.conf)
- [ansible/inference/test.inventory.ini](ansible/inference/test.inventory.ini)
- [docker/inference/Dockerfile.server](docker/inference/Dockerfile.server)
- [docker/inference/Dockerfile.worker-full](docker/inference/Dockerfile.worker-full)
- [inference/server/server_main.sh](inference/server/server_main.sh)
- [inference/worker/download_model.py](inference/worker/download_model.py)
- [inference/worker/run_worker_container.sh](inference/worker/run_worker_container.sh)
- [inference/worker/worker_full_main.sh](inference/worker/worker_full_main.sh)
- [pyproject.toml](pyproject.toml)
- [scripts/postprocessing/regex_pii_detector.py](scripts/postprocessing/regex_pii_detector.py)
- [website/src/flags.ts](website/src/flags.ts)

</details>



## Purpose and Scope

This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline used in the Open Assistant project. The CI/CD pipeline automates the process of testing, building, and deploying the various components of Open Assistant, ensuring consistent and reliable releases.

The pipeline covers:
- Code quality checks with pre-commit hooks
- Building Docker images for all system components
- Deploying services to development and staging environments
- Managing releases and environment-specific configurations

For information about the overall deployment system and infrastructure, see [Ansible and Docker Configuration](#6.1). For environment setup details, see [Environment Setup](#6.3).

## CI/CD Pipeline Architecture

The Open Assistant CI/CD pipeline is primarily implemented using GitHub Actions workflows that coordinate with Ansible for deployment. The pipeline automates building and deploying multiple Docker containers that comprise the Open Assistant system.

### CI/CD Workflow Overview

```mermaid
flowchart TD
    Developer["Developer"] --> |"Push Code"| GitHubRepo["GitHub Repository"]
    
    GitHubRepo --> |"Pull Request"| PreCommitCI["Pre-commit CI\n.pre-commit-config.yaml"]
    PreCommitCI --> |"Pass"| PRMerge["Pull Request Merged"]
    
    GitHubRepo --> |"Push to main"| ReleaseWF["Release Workflow\n.github/workflows/release.yaml"]
    GitHubRepo --> |"GitHub Release"| ReleaseWF
    
    ReleaseWF --> PreCommitJob["Pre-commit Job"]
    
    PreCommitJob --> |"Pass"| DockerBuildJobs["Docker Build Jobs\n(multiple components)"]
    DockerBuildJobs --> |"Push to GHCR"| ImageRegistry["GitHub Container Registry"]
    
    DockerBuildJobs --> |"Success"| DeployJob["Deploy to Node Job\n.github/workflows/deploy-to-node.yaml"]
    
    DeployJob --> |"Run"| AnsiblePlaybooks["Ansible Playbooks\ndeploy-to-node.yaml\ninference/deploy-server.yaml"]
    
    AnsiblePlaybooks --> |"Deploy"| Environment["Deployed Environment\n(dev or staging)"]
```

Sources: [.github/workflows/release.yaml](), [.github/workflows/deploy-to-node.yaml](), [.pre-commit-config.yaml]()

## GitHub Actions Workflows

The CI/CD pipeline is orchestrated through GitHub Actions workflows defined in the `.github/workflows/` directory.

### Key Workflows

#### Release Workflow

The main release workflow is defined in [.github/workflows/release.yaml:1-104]() and is triggered on:
- Push to the main branch
- Release creation

It executes the following jobs:
1. Pre-commit checks
2. Building Docker images for all components
3. Deployment to either development or staging environment

```mermaid
flowchart TD
    Trigger["Trigger\n(push to main/release)"] --> PreCommitJob["pre-commit job"]
    
    PreCommitJob --> BuildBackend["build-backend"]
    PreCommitJob --> BuildBackendWorker["build-backend-worker"]
    PreCommitJob --> BuildWeb["build-web"]
    PreCommitJob --> BuildBot["build-bot"]
    PreCommitJob --> BuildInferenceServer["build-inference-server"]
    PreCommitJob --> BuildInferenceWorkers["build-inference-worker-*"]
    
    BuildBackend --> DeployToNode["deploy-to-node job"]
    BuildBackendWorker --> DeployToNode
    BuildWeb --> DeployToNode
    BuildBot --> DeployToNode
    BuildInferenceServer --> DeployToNode
    
    DeployToNode --> Deployed["Deployed Environment"]
```

Sources: [.github/workflows/release.yaml:12-104]()

#### Deploy to Node Workflow

The deployment workflow is defined in [.github/workflows/deploy-to-node.yaml:1-154]() and is called by the release workflow. It:
1. Sets up numerous environment variables and secrets
2. Runs two Ansible playbooks:
   - `ansible/deploy-to-node.yaml` for core services
   - `ansible/inference/deploy-server.yaml` for inference services

The deployment target environment is determined by the event that triggered the workflow:
- Push to main → `dev` environment
- Release created → `staging` environment

Sources: [.github/workflows/deploy-to-node.yaml:28-112](), [.github/workflows/release.yaml:95-103]()

### Environment Variables and Secrets

The deployment process uses numerous environment variables and secrets to configure the deployed services, which are passed from GitHub Actions to Ansible playbooks. Key variables include:

| Category | Examples |
|----------|----------|
| Authentication | `WEB_NEXTAUTH_SECRET`, `WEB_DISCORD_CLIENT_ID`, `INFERENCE_AUTH_SECRET` |
| Database | `POSTGRES_PASSWORD`, `S3_BUCKET_NAME`, `AWS_ACCESS_KEY` |
| Feature flags | `WEB_ENABLE_CHAT`, `INFERENCE_ENABLE_SAFETY`, `MAINTENANCE_MODE` |
| Service configuration | `MAX_WORKERS`, `INFERENCE_GUNICORN_WORKERS`, `GOAL_TREE_SIZE` |

Sources: [.github/workflows/deploy-to-node.yaml:32-112]()

## Deployment Process

The deployment process uses Ansible playbooks to orchestrate Docker containers on target servers.

### Deployment Architecture

```mermaid
flowchart TD
    GitHubActions["GitHub Actions\ndeploy-to-node.yaml"] --> |"Run"| MainPlaybook["Main Ansible Playbook\ndeploy-to-node.yaml"]
    GitHubActions --> |"Run"| InferencePlaybook["Inference Ansible Playbook\ninference/deploy-server.yaml"]
    
    subgraph "Core Services Deployment"
        MainPlaybook --> |"Create"| DockerNetwork["Docker Network\noasst-{stack_name}"]
        MainPlaybook --> |"Deploy"| Redis["Redis Container\noasst-{stack_name}-redis"]
        
        MainPlaybook --> |"Create"| PostgresVolumes["PostgreSQL Volumes"]
        PostgresVolumes --> PostgresBackend["Backend DB\noasst-{stack_name}-postgres-backend"]
        PostgresVolumes --> PostgresWeb["Web DB\noasst-{stack_name}-postgres-web"]
        
        MainPlaybook --> |"Deploy"| BackendContainer["Backend Container\noasst-{stack_name}-backend"]
        MainPlaybook --> |"Deploy"| CeleryWorker["Celery Worker\noasst-{stack_name}-celery-worker"]
        MainPlaybook --> |"Deploy"| CeleryBeat["Celery Beat\noasst-{stack_name}-celery-worker-beat"]
        MainPlaybook --> |"Deploy"| WebContainer["Web Frontend\noasst-{stack_name}-web"]
    end
    
    subgraph "Inference Services Deployment"
        InferencePlaybook --> |"Deploy"| InferenceRedis["Inference Redis\noasst-inference-{stack_name}-redis"]
        InferencePlaybook --> |"Deploy"| InferencePostgres["Inference Postgres\noasst-inference-{stack_name}-postgres"]
        InferencePlaybook --> |"Deploy"| InferenceServer["Inference Server\noasst-inference-{stack_name}-server"]
    end
```

Sources: [ansible/deploy-to-node.yaml:3-298](), [ansible/inference/deploy-server.yaml:3-169]()

### Main Deployment Playbook

The main Ansible playbook [ansible/deploy-to-node.yaml]() performs these key tasks:

1. Cleans up unused Docker images to prevent out-of-memory errors
2. Creates a Docker network for the stack (`oasst-{stack_name}`)
3. Sets up Redis for caching and message queuing
4. Creates and configures PostgreSQL databases for backend and web
5. Deploys the backend API container with extensive configuration
6. Sets up Celery workers for background task processing
7. Deploys the web frontend with authentication configuration

Sources: [ansible/deploy-to-node.yaml:14-296]()

### Inference Deployment Playbook

The inference deployment playbook [ansible/inference/deploy-server.yaml]() handles:

1. Setting up Redis for inference task queuing
2. Creating and configuring a PostgreSQL database for inference
3. Deploying the inference server with model configuration

Sources: [ansible/inference/deploy-server.yaml:11-168]()

## Docker Images

The CI/CD pipeline builds and deploys several Docker images, each representing a different component of the Open Assistant system.

### Service Images

| Image Name | Purpose | Dockerfile Path | Key Components |
|------------|---------|-----------------|----------------|
| `oasst-backend` | Backend API server | docker/Dockerfile.backend | FastAPI, PostgreSQL client |
| `oasst-backend-worker` | Background task processing | docker/Dockerfile.backend-worker | Celery workers |
| `oasst-web` | Web frontend | docker/Dockerfile.website | Next.js, React |
| `oasst-discord-bot` | Discord integration | docker/Dockerfile.discord-bot | Discord API client |
| `oasst-inference-server` | Inference API | docker/inference/Dockerfile.server | FastAPI, Redis client |
| `oasst-inference-worker-full` | Full inference worker | docker/inference/Dockerfile.worker-full | HuggingFace TGI |
| `oasst-inference-worker-hf` | HuggingFace worker | docker/inference/Dockerfile.worker-hf | HuggingFace Transformers |
| `oasst-inference-worker-standalone` | Standalone worker | docker/inference/Dockerfile.worker-standalone | Custom inference |
| `oasst-inference-safety` | Safety checker | docker/inference/Dockerfile.safety | Content moderation |

Sources: [.github/workflows/release.yaml:14-85]()

### Image Building and Tagging

The Docker images are built using GitHub Actions and pushed to GitHub Container Registry (GHCR) with appropriate tags:

- For pushes to the main branch: Tag `latest`
- For releases: Tag with release version (e.g., `v1.0.0`)

The images are then pulled by the Ansible playbooks during deployment based on the specified tag.

### Worker Deployment Strategy

The inference worker containers follow a specific deployment strategy defined in [inference/worker/worker_full_main.sh:1-56](). This script:

1. Sets up HuggingFace authentication
2. Downloads the specified model
3. Starts the text generation server based on available CUDA devices
4. Launches worker processes to connect to the inference server

Sources: [inference/worker/worker_full_main.sh:1-56](), [inference/worker/run_worker_container.sh:1-53]()

## Code Quality Assurance

Code quality is maintained through pre-commit hooks that run automatically in the CI/CD pipeline before deployment.

### Pre-commit Configuration

The pre-commit configuration in [.pre-commit-config.yaml:29-107]() defines several hooks for code quality assurance:

| Category | Tools/Hooks |
|----------|-------------|
| Code formatting | Black, isort, Prettier |
| Linting | Ruff, ESLint (for website) |
| Syntax checking | check-ast, check-yaml, check-json |
| Security checks | detect-private-key, check-merge-conflict |
| General utilities | trailing-whitespace, end-of-file-fixer |

These checks are defined with specific configurations in [pyproject.toml:1-41]() for Python-specific tooling.

Sources: [.pre-commit-config.yaml:41-107](), [pyproject.toml:1-41]()

### Integration with CI/CD

Pre-commit checks are executed:
1. Locally when developers commit code (using pre-commit hooks)
2. In CI via pre-commit.ci service for pull requests
3. As the first job in the release workflow

This ensures code quality at multiple stages of development.

## Release Process

The release process follows different paths depending on the trigger event.

### Continuous Deployment (dev)

When code is pushed to the main branch:
1. Pre-commit checks run
2. Docker images are built with the `latest` tag
3. Images are deployed to the development environment (`stack_name: dev`)
4. Services are exposed on standard ports (backend: 8080, website: 3000, inference: 8085)

### Release Deployment (staging)

When a GitHub release is created:
1. Pre-commit checks run
2. Docker images are built with the release version tag (e.g., `v1.0.0`)
3. Images are deployed to the staging environment (`stack_name: staging`)
4. Services are exposed on alternate ports (backend: 8180, website: 3100, inference: 8185)
5. Manual validation is performed
6. Production deployment can be initiated manually when validated

Sources: [.github/workflows/release.yaml:4-103]()

## Worker Scheduling and Orchestration

The worker containers (both backend workers and inference workers) are scheduled and orchestrated as part of the deployment process.

### Backend Workers

Backend workers are implemented as Celery workers and are deployed in two containers:
- `oasst-{stack_name}-celery-worker`: Main worker processing tasks
- `oasst-{stack_name}-celery-worker-beat`: Scheduled task coordinator

### Inference Workers

Inference workers are more complex and support different deployment models:
- Single-GPU deployment: Workers run on a single GPU
- Multi-GPU deployment: Workers are distributed across available GPUs
- Quantized models: Special configuration for quantized models

The inference worker startup script [inference/worker/worker_full_main.sh]() handles GPU detection and worker distribution automatically.

Sources: [ansible/deploy-to-node.yaml:191-225](), [inference/worker/worker_full_main.sh:25-52]()

## CI/CD Pipeline Outputs

The CI/CD pipeline outputs several deployment artifacts:

1. Docker containers running in the target environment
2. Log outputs from each service for monitoring
3. Deployed services accessible via configured ports
4. Environment-specific configuration applied to each service

This provides a consistent, automated way to deploy and manage the Open Assistant system across different environments.

---

# Page: Environment Setup

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-frontend.yaml](.github/workflows/build-frontend.yaml)
- [.github/workflows/deploy-to-node.yaml](.github/workflows/deploy-to-node.yaml)
- [.github/workflows/release.yaml](.github/workflows/release.yaml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [ansible/.gitignore](ansible/.gitignore)
- [ansible/deploy-to-node.yaml](ansible/deploy-to-node.yaml)
- [ansible/inference/deploy-server.yaml](ansible/inference/deploy-server.yaml)
- [ansible/inference/deploy-worker.yaml](ansible/inference/deploy-worker.yaml)
- [ansible/inference/redis.conf](ansible/inference/redis.conf)
- [ansible/inference/test.inventory.ini](ansible/inference/test.inventory.ini)
- [backend/README.md](backend/README.md)
- [backend/alembic/versions/2023_01_08_2200-bcc2fe18d214_messagetoxicity.py](backend/alembic/versions/2023_01_08_2200-bcc2fe18d214_messagetoxicity.py)
- [backend/oasst_backend/api/v1/hugging_face.py](backend/oasst_backend/api/v1/hugging_face.py)
- [backend/oasst_backend/utils/hugging_face.py](backend/oasst_backend/utils/hugging_face.py)
- [docker-compose.yaml](docker-compose.yaml)
- [docker/inference/Dockerfile.server](docker/inference/Dockerfile.server)
- [docker/inference/Dockerfile.worker-full](docker/inference/Dockerfile.worker-full)
- [docs/blog/2023-10-25-open-assistant-is-completed/index.mdx](docs/blog/2023-10-25-open-assistant-is-completed/index.mdx)
- [inference/README.md](inference/README.md)
- [inference/server/server_main.sh](inference/server/server_main.sh)
- [inference/tests/locust/locustfile.py](inference/tests/locust/locustfile.py)
- [inference/worker/download_model.py](inference/worker/download_model.py)
- [inference/worker/run_worker_container.sh](inference/worker/run_worker_container.sh)
- [inference/worker/worker_full_main.sh](inference/worker/worker_full_main.sh)
- [inlang.config.js](inlang.config.js)
- [scripts/backend-development/README.md](scripts/backend-development/README.md)
- [scripts/backend-development/run-local.sh](scripts/backend-development/run-local.sh)
- [scripts/frontend-development/README.md](scripts/frontend-development/README.md)
- [website/README.md](website/README.md)
- [website/src/flags.ts](website/src/flags.ts)

</details>



This document provides detailed instructions for setting up development and production environments for Open Assistant. It covers local development setup for all system components (backend, frontend, and inference) as well as deployment configurations for production environments. For information about the overall architecture, see [System Components](#1.2).

## Overview

The Open Assistant system can be run in different configurations depending on your development or deployment needs. This guide will walk through:

- Setting up local development environments
- Required dependencies and system prerequisites
- Docker-based development workflows
- Production deployment using Ansible
- Common configuration options and environment variables
- Troubleshooting common setup issues

## System Requirements

Before setting up Open Assistant, ensure your system meets these requirements:

| Requirement | Specification | Notes |
|-------------|---------------|-------|
| Docker | Latest stable version | Required for all development workflows |
| Docker Compose | Compatible with Docker | Used to orchestrate multi-container development |
| Python | Version 3.10 | Required for backend development |
| Node.js | Version 16 | Required for frontend development |
| CUDA (optional) | Compatible GPU drivers | For inference worker performance |
| Ansible (optional) | Latest version | Required only for production deployment |

Sources:
- [README.md:73-102]()
- [website/README.md:33-39]()
- [backend/README.md:5-21]()

## Development Environment Setup

### Using Docker Compose

The simplest way to set up a development environment is using Docker Compose with predefined profiles.

#### Available Profiles

Docker Compose profiles enable you to start specific parts of the system:

| Profile | Purpose | Components Started |
|---------|---------|-------------------|
| `ci` | Full stack development | Backend, frontend, databases, Redis, mail server |
| `backend-dev` | Backend development | Backend database, Redis, adminer |
| `frontend-dev` | Frontend development | Backend API, databases, Redis, mail server |
| `inference` | Inference development | Inference server, workers, database, Redis |
| `observability` | Monitoring tools | Prometheus, Grafana, Netdata |

#### Full Stack Development

To start the complete development environment:

```bash
docker compose --profile ci up --build --attach-dependencies
```

> Note: On M1 Macs, use: `DB_PLATFORM=linux/x86_64 docker compose --profile ci up --build --attach-dependencies`

This gives you:
- Web frontend: http://localhost:3000
- Backend API: http://localhost:8080
- Mail testing server: http://localhost:1080

Sources:
- [README.md:73-102]()
- [docker-compose.yaml:4-11]()
- [docker-compose.yaml:85-185]()

### Development Environment Architecture

```mermaid
graph TD
    subgraph "Docker Services"
        DB[("db - PostgreSQL\nBackend Database")]
        WebDB[("webdb - PostgreSQL\nWeb Authentication")]
        Redis[("redis - Redis Cache\nRate Limiting")]
        Maildev["maildev - Email Testing\nUser Registration"]
        Adminer["adminer - Database UI\nPort 8089"]
    end

    subgraph "Backend Components"
        BackendAPI["backend - FastAPI App\nPort 8080"]
        BackendWorker["backend-worker - Celery\nBackground Tasks"]
        BackendWorkerBeat["backend-worker-beat - Celery\nScheduled Tasks"]
    end

    subgraph "Frontend Components"
        WebServer["web - Next.js\nPort 3000"]
    end

    subgraph "Inference Components"
        InferenceServer["inference-server - FastAPI\nPort 8000"]
        InferenceWorker["inference-worker - Model Service\nText Generation"] 
        InferenceDB[("inference-db - PostgreSQL\nChat Storage")]
        InferenceRedis[("inference-redis - Redis\nWork Queue")]
    end

    Developer -->|"docker compose up"| ComposeCLI["Docker Compose CLI"]
    ComposeCLI -->|"--profile ci"| BackendAPI
    ComposeCLI -->|"--profile ci"| WebServer
    ComposeCLI -->|"--profile ci"| DB
    ComposeCLI -->|"--profile ci"| WebDB
    ComposeCLI -->|"--profile ci"| Redis
    ComposeCLI -->|"--profile ci"| Maildev
    ComposeCLI -->|"--profile ci"| BackendWorker
    ComposeCLI -->|"--profile ci"| BackendWorkerBeat

    ComposeCLI -->|"--profile inference"| InferenceServer
    ComposeCLI -->|"--profile inference"| InferenceWorker
    ComposeCLI -->|"--profile inference"| InferenceDB
    ComposeCLI -->|"--profile inference"| InferenceRedis

    BackendAPI --> DB
    BackendAPI --> Redis
    BackendWorker --> DB
    BackendWorker --> Redis
    BackendWorkerBeat --> Redis

    WebServer --> WebDB
    WebServer -->|"FASTAPI_URL"| BackendAPI
    WebServer -->|"INFERENCE_SERVER_HOST"| InferenceServer

    InferenceServer --> InferenceDB
    InferenceServer --> InferenceRedis
    InferenceWorker -->|"WebSocket"| InferenceServer
```

Sources:
- [docker-compose.yaml:12-246]()
- [docker-compose.yaml:156-178]()
- [docker-compose.yaml:219-262]()

### Backend Development

For focused backend development:

1. Start required services:
   ```bash
   docker compose --profile backend-dev up --build --attach-dependencies
   ```

2. Install Python dependencies:
   ```bash
   pip install -r backend/requirements.txt
   pip install -e ./oasst-shared/.
   pip install -e ./oasst-data/.
   ```

3. Run the backend server:
   ```bash
   ./scripts/backend-development/run-local.sh
   ```

To enable Hugging Face API calls (for toxicity checking and embeddings):
```bash
./scripts/backend-development/run-local.sh hf
```

Sources:
- [backend/README.md:8-30]()
- [scripts/backend-development/run-local.sh:1-24]()
- [scripts/backend-development/README.md:1-17]()

### Frontend Development

For frontend development:

1. Start required services:
   ```bash
   docker compose --profile frontend-dev up --build --attach-dependencies
   ```

2. Set up the website:
   ```bash
   cd website
   npm ci
   npx prisma db push
   npm run dev
   ```

3. The website will be available at http://localhost:3000

4. For email authentication, check http://localhost:1080 for login links

Sources:
- [website/README.md:43-59]()
- [README.md:85-102]()

### Inference Development

To work with the inference system:

1. Build and start the services:
   ```bash
   docker compose --profile inference build
   docker compose --profile inference up -d
   ```

2. Monitor logs:
   ```bash
   docker compose logs -f inference-server inference-worker
   ```

3. Run the text client to test:
   ```bash
   cd text-client
   pip install -r requirements.txt
   python __main__.py
   ```

Sources:
- [inference/README.md:10-61]()
- [docker-compose.yaml:188-262]()

## Production Deployment

Open Assistant is deployed to production environments using Ansible playbooks and Docker.

### Deployment Architecture

```mermaid
graph TD
    subgraph "GitHub Actions CI/CD"
        GitHubAction[".github/workflows/release.yaml"] --> BuildBackend["Build Backend Image"]
        GitHubAction --> BuildWeb["Build Web Image"]
        GitHubAction --> BuildWorker["Build Worker Image"]
        GitHubAction --> BuildInference["Build Inference Images"]
        
        BuildBackend --> DeployProcess["Deploy Process"]
        BuildWeb --> DeployProcess
        BuildWorker --> DeployProcess
        BuildInference --> DeployProcess
        
        DeployProcess --> DeployToNode[".github/workflows/deploy-to-node.yaml"]
    end
    
    subgraph "Ansible Deployment"
        DeployToNode --> ServerConfig["Configure Target Server"]
        ServerConfig --> CreateNetwork["Create Docker Network"]
        CreateNetwork --> DeployRedis["Deploy Redis Container"]
        CreateNetwork --> DeployPostgres["Deploy PostgreSQL Containers"]
        
        DeployPostgres --> DeployBackend["Deploy Backend API"]
        DeployRedis --> DeployBackend
        
        DeployBackend --> DeployCelery["Deploy Celery Workers"]
        
        DeployPostgres --> DeployWeb["Deploy Web Frontend"]
        DeployBackend --> DeployWeb
        
        DeployPostgres --> DeployInferenceServer["Deploy Inference Server"]
        DeployRedis --> DeployInferenceServer
    end
    
    User -->|"Access Website"| DeployWeb
    User -->|"Chat Requests"| DeployInferenceServer
    DeployWeb -->|"API Calls"| DeployBackend
    DeployWeb -->|"Chat API"| DeployInferenceServer
    DeployInferenceServer -->|"Worker Tasks"| InferenceWorkers["Inference Workers"]
```

Sources:
- [.github/workflows/release.yaml:1-104]()
- [.github/workflows/deploy-to-node.yaml:1-154]()
- [ansible/deploy-to-node.yaml:1-298]()
- [ansible/inference/deploy-server.yaml:1-169]()

### GitHub Actions Workflow

The CI/CD pipeline is configured in the GitHub Actions workflows:

1. When code is pushed to main or a release is created, GitHub Actions builds Docker images
2. Images are tagged with release version or 'latest'
3. Ansible playbooks deploy the images to target servers

### Ansible Playbooks

The main deployment playbooks:

- `ansible/deploy-to-node.yaml`: Deploys backend, frontend, and supporting services
- `ansible/inference/deploy-server.yaml`: Deploys inference server and dependencies
- `ansible/inference/deploy-worker.yaml`: Deploys inference workers

Sources:
- [ansible/deploy-to-node.yaml:1-298]()
- [ansible/inference/deploy-server.yaml:1-169]()
- [ansible/inference/deploy-worker.yaml:1-40]()

## Component Configuration

Open Assistant components are configured through environment variables, which can be set directly or through Docker Compose files and Ansible playbooks.

### Backend Configuration

Key backend environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `POSTGRES_HOST` | PostgreSQL database hostname | `db` |
| `POSTGRES_PASSWORD` | Database password | `postgres` |
| `REDIS_HOST` | Redis hostname | `redis` |
| `DEBUG_USE_SEED_DATA` | Populate with sample data | `True` in dev |
| `DEBUG_SKIP_TOXICITY_CALCULATION` | Skip toxicity checks | `True` by default |
| `DEBUG_SKIP_EMBEDDING_COMPUTATION` | Skip embedding generation | `True` by default |
| `HUGGING_FACE_API_KEY` | HF API key for toxicity/embeddings | - |

Sources:
- [docker-compose.yaml:98-107]()
- [ansible/deploy-to-node.yaml:108-121]()
- [backend/oasst_backend/utils/hugging_face.py:1-68]()

### Web Frontend Configuration

Key web frontend environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | Varies by environment |
| `FASTAPI_URL` | Backend API URL | `http://backend:8080` |
| `FASTAPI_KEY` | Backend API key | `1234` in dev |
| `NEXTAUTH_SECRET` | NextAuth.js secret | Generated for security |
| `EMAIL_SERVER_HOST` | SMTP server for auth emails | `maildev` in dev |
| `DEBUG_LOGIN` | Enable debug login | `true` in dev |
| `INFERENCE_SERVER_HOST` | Inference API URL | `http://inference-server:8000` |

Sources:
- [docker-compose.yaml:156-178]()
- [ansible/deploy-to-node.yaml:236-295]()
- [website/README.md:62-72]()

### Inference Configuration

Key inference environment variables:

| Variable | Description | Default |
|----------|-------------|---------|
| `MODEL_CONFIG_NAME` | Model to use for inference | `distilgpt2` in dev |
| `REDIS_HOST` | Redis hostname | `inference-redis` |
| `POSTGRES_HOST` | PostgreSQL hostname | `inference-db` |
| `API_KEY` | Worker API key | `0000` in dev |
| `BACKEND_URL` | WebSocket URL for workers | `ws://inference-server:8000` |
| `PARALLELISM` | Number of parallel requests | `2` |

Sources:
- [docker-compose.yaml:219-262]()
- [ansible/inference/deploy-server.yaml:84-168]()
- [inference/worker/worker_full_main.sh:1-56]()
- [inference/worker/run_worker_container.sh:1-53]()

## Troubleshooting

### Docker Issues

- **BuildKit errors**: Enable Docker BuildKit:
  ```bash
  export DOCKER_BUILDKIT=1
  export COMPOSE_DOCKER_CLI_BUILD=1
  ```

- **M1 Mac compatibility**: Use platform specification:
  ```bash
  DB_PLATFORM=linux/x86_64 docker compose ...
  ```

### Login Issues

- For local development, check emails at http://localhost:1080
- Or use debug login, enabled by default in development mode

### Backend API Issues

- Check database connection by validating PostgreSQL is running
- Verify Redis is available for caching and task queues
- Enable debug environment variables for development

### Inference Issues

- Wait for model to load before testing (check logs for "Connected" message)
- Ensure Redis queues are properly configured
- For GPU acceleration, verify CUDA setup is correct

Sources:
- [README.md:96-102]()
- [website/README.md:62-72]()
- [inference/README.md:52-53]()
- [inference/server/server_main.sh:1-15]()

## Development Workflows

### Backend Development Workflow

```mermaid
graph TD
    Start["Start Docker Services"] --> RunCompose["docker compose --profile backend-dev up"]
    RunCompose --> InstallDeps["Install Python Dependencies"]
    InstallDeps --> RunBackend["Run Backend Server:
    ./scripts/backend-development/run-local.sh"]
    RunBackend --> TestAPI["Test API at http://localhost:8080"]
    TestAPI --> EditCode["Edit Backend Code"]
    EditCode --> RunBackend
```

Sources:
- [backend/README.md:5-30]()
- [scripts/backend-development/run-local.sh:1-24]()

### Frontend Development Workflow

```mermaid
graph TD
    Start["Start Docker Services"] --> RunCompose["docker compose --profile frontend-dev up"]
    RunCompose --> ChangeDir["cd website"]
    ChangeDir --> InstallDeps["Install Dependencies:
    npm ci"]
    InstallDeps --> SyncDB["Sync Database Schema:
    npx prisma db push"]
    SyncDB --> RunDev["Start Development Server:
    npm run dev"]
    RunDev --> OpenBrowser["Access http://localhost:3000"]
    OpenBrowser --> EditCode["Edit Frontend Code"]
    EditCode --> RunDev
```

Sources:
- [website/README.md:43-59]()
- [README.md:85-102]()

## Environment Variables Reference

The table below lists the most important environment variables across all components:

| Component | Variable | Purpose |
|-----------|----------|---------|
| All | `POSTGRES_PASSWORD` | Database password |
| Backend | `DEBUG_USE_SEED_DATA` | Enable sample data |
| Backend | `DEBUG_ALLOW_SELF_LABELING` | Allow self-labeling |
| Web | `NEXTAUTH_SECRET` | Auth encryption key |
| Web | `FASTAPI_URL` | Backend API location |
| Web | `DEBUG_LOGIN` | Enable simpler login |
| Inference | `MODEL_CONFIG_NAME` | Model to load |
| Inference | `API_KEY` | Worker authentication |

Sources:
- [docker-compose.yaml:98-107]()
- [docker-compose.yaml:156-178]()
- [docker-compose.yaml:219-262]()
- [ansible/deploy-to-node.yaml:108-295]()

This documentation provides a comprehensive guide to setting up and configuring Open Assistant environments for both development and production use cases. Follow the relevant sections based on which components you need to work with.