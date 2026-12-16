<!-- source: DeepWiki mcp.deepwiki.com · repo mayooear/ai-pdf-chatbot-langchain · page 5 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [backend/demo.ts](backend/demo.ts)
- [turbo.json](turbo.json)

</details>



This guide provides comprehensive instructions for developers working with the AI PDF Chatbot & Agent project. It covers setting up your development environment, running the application, testing, and extending the system with new features. For system architecture details, please refer to the [Architecture](#2) page.

## Development Environment Setup

Before you begin development, ensure you have all prerequisites installed and properly configured.

### Prerequisites

```mermaid
flowchart TD
    dev["Developer Workstation"] --> node["Node.js v18+"]
    dev --> yarn["Yarn Package Manager"]
    dev --> git["Git"]
    dev --> api_keys["API Keys"]
    
    api_keys --> openai["OpenAI API Key"]
    api_keys --> supabase["Supabase Credentials"]
    api_keys --> langchain["LangChain API Key (optional)"]
    
    node --> backend["Backend Server"]
    node --> frontend["Frontend Server"]
    
    backend --> langgraph["LangGraph Studio"]
    
    subgraph "Development Tools"
        git
        yarn
    end
    
    subgraph "Runtime Environment"
        backend
        frontend
        langgraph
    end
```

* **Node.js v18+** (v20 recommended)
* **Yarn** package manager (pre-configured in this monorepo)
* **Supabase project** with vector store setup
* **OpenAI API Key** (or another supported LLM provider)
* **LangChain API Key** (optional, but recommended for debugging)

Sources: [README.md:74-84]()

### Installation Steps

1. Clone the repository and install dependencies:

```bash
git clone https://github.com/mayooear/ai-pdf-chatbot-langchain.git
cd ai-pdf-chatbot-langchain
yarn install
```

2. Configure environment variables by copying example files:

```bash
# For backend
cp backend/.env.example backend/.env

# For frontend
cp frontend/.env.example frontend/.env
```

3. Update the environment variables with your API keys and service URLs

Sources: [README.md:88-151]()

### Environment Configuration

The project relies on specific environment variables in both the backend and frontend components:

| Component | Key Variable | Description |
|-----------|-------------|-------------|
| Backend | `OPENAI_API_KEY` | Your OpenAI API key |
| Backend | `SUPABASE_URL` | Supabase project URL |
| Backend | `SUPABASE_SERVICE_ROLE_KEY` | Supabase service role key |
| Frontend | `NEXT_PUBLIC_LANGGRAPH_API_URL` | URL to backend LangGraph server |
| Frontend | `LANGGRAPH_INGESTION_ASSISTANT_ID` | ID for ingestion graph (default: `ingestion_graph`) |
| Frontend | `LANGGRAPH_RETRIEVAL_ASSISTANT_ID` | ID for retrieval graph (default: `retrieval_graph`) |

Optional LangSmith tracing variables:
- `LANGCHAIN_API_KEY` - For LangSmith debugging
- `LANGCHAIN_TRACING_V2=true` - Enable tracing
- `LANGCHAIN_PROJECT="pdf-chatbot"` - Project name in LangSmith

Sources: [README.md:103-151]()

## Local Development Workflow

The project uses Turborepo to manage the monorepo structure with separate backend and frontend applications.

```mermaid
flowchart TB
    subgraph "Project Structure"
        root["Root Directory"]
        backend["Backend Workspace"]
        frontend["Frontend Workspace"]
        turbo["turbo.json"]
    end
    
    subgraph "Development Commands"
        be_dev["yarn langgraph:dev"]
        fe_dev["yarn dev"]
        lint["yarn lint"]
        format["yarn format"]
        test["yarn test"]
    end
    
    subgraph "Development Flow"
        code["Write Code"]
        run["Run Locally"]
        debug["Debug in LangGraph Studio"]
        iterate["Iterate"]
    end
    
    root --> backend
    root --> frontend
    root --> turbo
    
    backend -- "cd backend" --> be_dev
    frontend -- "cd frontend" --> fe_dev
    
    be_dev --> debug
    
    code --> run
    run --> debug
    debug --> iterate
    iterate --> code
```

Sources: [README.md:154-193](), [turbo.json:1-16]()

### Running the Backend

1. Navigate to the backend directory:
```bash
cd backend
```

2. Start the LangGraph development server:
```bash
yarn langgraph:dev
```

This launches a local LangGraph server on port 2024 and opens the LangGraph Studio UI for visualization and debugging of your graph workflows.

Sources: [README.md:158-174]()

### Running the Frontend

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Start the Next.js development server:
```bash
yarn dev
```

This starts a local Next.js server (usually on port 3000). Access the UI at http://localhost:3000.

Sources: [README.md:176-192]()

### Using the Demo Script

The project includes a demo script that demonstrates how to programmatically interact with the LangGraph backend:

```bash
cd backend
ts-node demo.ts
```

This script shows how to:
1. Initialize a LangGraph client
2. Create a new thread
3. Send a query to the retrieval graph
4. Process streaming responses

Sources: [backend/demo.ts:1-87]()

## Code Quality and Standards

The project uses automated checks for code quality via GitHub Actions:

```mermaid
flowchart LR
    pr["Pull Request"] --> actions["GitHub Actions"]
    
    actions --> format["Check Formatting"]
    actions --> lint["Run Linting"]
    
    format -- "yarn format:check" --> results1["Pass/Fail"]
    lint -- "yarn lint:all" --> results2["Pass/Fail"]
    
    results1 --> merge{Merge Decision}
    results2 --> merge
    
    merge -- "All checks pass" --> merged["Merged to main"]
    merge -- "Checks fail" --> fix["Fix Issues"]
    fix --> pr
```

### Code Formatting and Linting

The project enforces consistent code style through automated checks:

1. **Formatting**: Use `yarn format` to format code or `yarn format:check` to verify formatting
2. **Linting**: Use `yarn lint:all` to run linting checks across all packages

All pull requests are automatically checked for formatting and linting issues.

Sources: [.github/workflows/ci.yml:1-47](), [turbo.json:9-14]()

## Testing the Application

While testing is not extensively documented in the provided files, here's a recommended approach for testing the system:

```mermaid
flowchart TD
    subgraph "Testing Approach"
        unit["Unit Tests"]
        integration["Integration Tests"]
        e2e["End-to-End Tests"]
    end
    
    subgraph "Test Components"
        graph_nodes["Graph Node Tests"]
        api_routes["API Route Tests"]
        ui_components["UI Component Tests"]
        full_flow["Full System Flow"]
    end
    
    unit --> graph_nodes
    unit --> ui_components
    
    integration --> api_routes
    
    e2e --> full_flow
    
    graph_nodes -- "Test individual nodes" --> retrieval_node["Retrieval Graph Nodes"]
    graph_nodes -- "Test individual nodes" --> ingestion_node["Ingestion Graph Nodes"]
    
    api_routes -- "Test API endpoints" --> ingest_api["/api/ingest Route"]
    api_routes -- "Test API endpoints" --> chat_api["/api/chat Route"]
    
    ui_components -- "Test components" --> chat_ui["Chat UI Components"]
    ui_components -- "Test components" --> file_upload["File Upload Component"]
```

### Testing Backend Components

1. Test individual graph nodes for expected behavior
2. Test the entire graph workflow with mocked dependencies
3. Integration tests for the LangGraph client interactions

### Testing Frontend Components

1. Unit tests for UI components (Chat interface, file upload)
2. API route tests with mocked LangGraph client
3. End-to-end tests for complete user flows

Sources: [README.md:274-276]()

## Extending the System

The system is designed to be customizable and extensible. Here are the key extension points:

```mermaid
flowchart TB
    subgraph "Extension Points"
        backend_ext["Backend Extensions"]
        frontend_ext["Frontend Extensions"]
    end
    
    subgraph "Backend Customization"
        config["Configuration System"]
        prompts["System Prompts"]
        retrieval["Retrieval Methods"]
        vector_store["Vector Store Providers"]
        llm_models["LLM Providers"]
    end
    
    subgraph "Frontend Customization"
        ui["UI Components"]
        api_routes["API Routes"]
        graph_config["Graph Configuration"]
        upload_limits["File Upload Limits"]
    end
    
    backend_ext --> config
    backend_ext --> prompts
    backend_ext --> retrieval
    backend_ext --> vector_store
    backend_ext --> llm_models
    
    frontend_ext --> ui
    frontend_ext --> api_routes
    frontend_ext --> graph_config
    frontend_ext --> upload_limits
    
    config -- "Shared configuration" --> "src/shared/configuration.ts"
    prompts -- "Modify prompts" --> "src/retrieval_graph/prompts.ts"
    retrieval -- "Change retrieval" --> "src/shared/retrieval.ts"
    
    ui -- "Customize" --> "app/"
    api_routes -- "Modify API" --> "app/api/"
    graph_config -- "Configure defaults" --> "constants/graphConfigs.ts"
    upload_limits -- "Change limits" --> "app/api/ingest"
```

Sources: [README.md:237-252]()

### Backend Customization

1. **Configuration System**: Modify the base configuration in `src/shared/configuration.ts` to change default settings for the vector store, k-value, and filter keywords.

2. **System Prompts**: Customize the prompts used by the retrieval graph in `src/retrieval_graph/prompts.ts` to change how responses are generated.

3. **Retrieval Methods**: Extend the retrieval functionality in `src/shared/retrieval.ts` by adding new retriever functions or modifying the existing ones.

4. **LLM Providers**: Change or add new language model providers by updating the configuration system and relevant graph nodes.

### Frontend Customization

1. **UI Components**: Modify the frontend UI components to add new features or change the appearance.

2. **API Routes**: Adjust the API routes in `app/api/` to modify how the frontend interacts with the backend.

3. **Graph Configuration**: Update the default configurations in `constants/graphConfigs.ts` that are sent to the ingestion and retrieval graphs.

4. **File Upload Limits**: Change upload restrictions in the `app/api/ingest` route for file size, count, and other parameters.

Sources: [README.md:237-252]()

## Deployment

### Deploying the Backend

There are two main options for deploying the LangGraph backend:

1. **LangGraph Cloud**: Follow the [official guide](https://langchain-ai.github.io/langgraph/cloud/quick_start/?h=studio#deploy-to-langgraph-cloud) to deploy to LangGraph's managed cloud service.

2. **Self-hosted**: Follow the [self-hosted guide](https://langchain-ai.github.io/langgraph/how-tos/deploy-self-hosted/) to deploy on your own infrastructure.

### Deploying the Frontend

The Next.js frontend can be deployed to any hosting service that supports Next.js applications, such as:

- Vercel
- Netlify
- AWS Amplify
- Custom servers

When deploying the frontend, ensure you set all required environment variables, particularly `NEXT_PUBLIC_LANGGRAPH_API_URL` pointing to your deployed backend URL.

Sources: [README.md:228-236]()

## Troubleshooting

Here are solutions to common development issues:

| Issue | Solution |
|-------|----------|
| Environment variables not loading | Ensure you've copied `.env.example` to `.env` in both backend and frontend. Restart servers after changes. |
| Supabase vector store errors | Verify your Supabase instance has the required `documents` table and `match_documents` function. |
| OpenAI API errors | Check your API key is valid and you have sufficient credits. |
| LangGraph server not starting | Confirm you're using Node.js v18+ and all dependencies are installed. |
| Network errors in frontend | Verify `NEXT_PUBLIC_LANGGRAPH_API_URL` points to the correct backend URL. |

Sources: [README.md:254-269]()

## Contributing Guidelines

If you want to contribute to this project:

1. Fork the repository and create a feature branch
2. Make your changes following the project's code style
3. Ensure all existing tests pass and add new tests for your features
4. Submit a pull request with a clear description of your changes
5. Ensure CI checks pass for your PR (formatting and linting)

Sources: [README.md:271-275](), [.github/workflows/ci.yml:1-47]()

---

