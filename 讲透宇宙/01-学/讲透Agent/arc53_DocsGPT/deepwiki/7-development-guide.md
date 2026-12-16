<!-- source: DeepWiki mcp.deepwiki.com · repo arc53/DocsGPT · page 7 Development Guide · fetched 2026-11-13 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.md](docs/README.md)
- [docs/next.config.js](docs/next.config.js)
- [docs/package-lock.json](docs/package-lock.json)
- [docs/package.json](docs/package.json)
- [docs/pages/Extensions/chat-widget.mdx](docs/pages/Extensions/chat-widget.mdx)
- [docs/pages/_app.mdx](docs/pages/_app.mdx)
- [docs/pages/index.mdx](docs/pages/index.mdx)
- [docs/pages/quickstart.mdx](docs/pages/quickstart.mdx)
- [docs/theme.config.jsx](docs/theme.config.jsx)
- [package-lock.json](package-lock.json)

</details>



This guide provides comprehensive information for developers who want to contribute to DocsGPT. It covers setting up a development environment, understanding the project structure, following coding standards, and the workflow for submitting contributions.

For information about deploying DocsGPT, see [Deployment and CI/CD](#6.3). For documentation on available integrations, see [Extensions and Integrations](#5).

## Development Environment Setup

### Prerequisites

To develop for DocsGPT, you'll need:

- Node.js (v14+)
- Python (v3.9+)
- Git
- Docker (optional, for containerized development)

### Setting Up the Development Environment

```mermaid
flowchart TD
    subgraph "Setup Process"
        A["Clone Repository"] --> B["Setup Frontend"]
        A --> C["Setup Backend"]
        B --> D["Start Development Server"]
        C --> E["Start API Server"]
        D --> F["Development Environment Ready"]
        E --> F
    end
```

#### 1. Clone the Repository

```bash
git clone https://github.com/arc53/DocsGPT.git
cd DocsGPT
```

#### 2. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

The frontend development server will start at `http://localhost:5173`.

#### 3. Backend Setup

```bash
# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the backend server
python -m application.app
```

The backend API will be available at `http://localhost:7091`.

Sources: 
- [frontend/package.json:6-14]()
- [CONTRIBUTING.md:28-30]()

## Project Structure

The DocsGPT codebase is organized into several key areas:

```mermaid
flowchart TD
    subgraph "Project Structure"
        ROOT["DocsGPT Repository"] --- FRONT["frontend/"]
        ROOT --- BACK["application/"]
        ROOT --- DOCS["docs/"]
        ROOT --- TESTS["tests/"]
        
        FRONT --- COMPONENTS["src/components/"]
        FRONT --- HOOKS["src/hooks/"]
        FRONT --- PAGES["src/conversation/"]
        FRONT --- STORE["src/store/"]
        
        BACK --- CORE["core/"]
        BACK --- API["api/"]
        BACK --- INGEST["ingest/"]
        BACK --- LLMS["llm/"]
        BACK --- VECTOR["vectorstore/"]
    end
```

### Frontend Structure

The frontend is a React application built with TypeScript and Vite. Key directories include:

- `src/components/`: Reusable UI components
- `src/conversation/`: Main conversation interface
- `src/hooks/`: Custom React hooks
- `src/store/`: Redux state management
- `src/settings/`: Application settings UI

### Backend Structure

The backend is a Flask application with several key modules:

- `core/`: Core RAG functionality
- `api/`: REST API endpoints
- `ingest/`: Document ingestion and processing
- `llm/`: LLM provider integrations
- `vectorstore/`: Vector database integrations

Sources:
- [frontend/src/App.tsx:1-75]()
- [frontend/package.json:1-70]()

## Development Workflow

```mermaid
flowchart LR
    subgraph "Development Workflow"
        A["Fork Repository"] --> B["Clone Locally"]
        B --> C["Create Feature Branch"]
        C --> D["Make Changes"]
        D --> E["Run Tests & Linting"]
        E --> F["Commit Changes"]
        F --> G["Push to Fork"]
        G --> H["Create Pull Request"]
        H --> I["Code Review"]
        I --> J["Merge to Main"]
    end
```

### Git Workflow

DocsGPT follows a standard fork and pull request workflow:

1. Fork the repository on GitHub
2. Clone your fork locally
3. Create a feature branch
4. Make your changes
5. Test your changes
6. Commit and push to your fork
7. Create a pull request against the main repository

### Code Style and Linting

#### Frontend

The frontend codebase uses ESLint and Prettier for code formatting and linting:

- Run linting: `npm run lint`
- Fix linting issues: `npm run lint-fix`
- Format code: `npm run format`

The project uses Husky for pre-commit hooks to ensure code quality.

#### Backend

The backend follows PEP 8 style guidelines and uses `ruff` for linting:

- All Python code should include type hints
- Docstrings should follow Google style format
- Code must pass all linting checks before submission

Sources:
- [frontend/package.json:10-13]()
- [CONTRIBUTING.md:80-141]()

## Component Architecture

The following diagram shows the key components and their relationships in the frontend application:

```mermaid
classDiagram
    class App {
        -Routes
        -MainLayout
        -AuthWrapper
    }
    
    class MainLayout {
        -Navigation
        -Outlet
    }
    
    class Navigation {
        -NavOpen: boolean
        -setNavOpen()
    }
    
    class Conversation {
        -Messages
        -MessageInput
        -Upload
    }
    
    class Setting {
        -Documents
        -APIKeys
        -General
        -Tools
    }
    
    class Agents {
        -AgentSettings
        -AgentList
    }
    
    class ReduxStore {
        -conversationSlice
        -preferenceSlice
        -sharedConversationSlice
    }
    
    App --> MainLayout
    MainLayout --> Navigation
    MainLayout --> Conversation
    MainLayout --> Setting
    MainLayout --> Agents
    Conversation --> ReduxStore
    Navigation --> ReduxStore
    Setting --> ReduxStore
```

Sources:
- [frontend/src/App.tsx:16-75]()
- [frontend/src/hooks/index.ts:1-134]()

## Frontend Development

The frontend is built with React, TypeScript, and uses Vite as the build tool. It follows a component-based architecture with Redux for state management.

### Key Technologies

| Technology | Purpose |
|------------|---------|
| React | UI library |
| TypeScript | Type safety |
| Vite | Build tool |
| Redux | State management |
| React Router | Application routing |
| Tailwind CSS | Styling |
| i18next | Internationalization |

### Development Commands

| Command | Description |
|---------|-------------|
| `npm run dev` | Start development server |
| `npm run build` | Build for production |
| `npm run preview` | Preview production build |
| `npm run lint` | Run linter |
| `npm run lint-fix` | Fix linting issues |
| `npm run format` | Format code with Prettier |

Sources:
- [frontend/package.json:5-14]()
- [frontend/package.json:21-40]()

## Backend Development

The backend is built with Python and Flask, with Celery for background tasks. It integrates with various vector stores and LLM providers.

### Key Libraries

| Library | Purpose |
|---------|---------|
| Flask | Web framework |
| Celery | Background tasks |
| FAISS/Elasticsearch/MongoDB | Vector storage |
| Langchain | LLM operations |
| pytest | Testing |

### Testing

Backend tests are written using pytest. To run tests:

```bash
python -m pytest
```

All new code should be covered with appropriate unit tests in the `/tests` directory.

Sources:
- [CONTRIBUTING.md:45-72]()
- [CONTRIBUTING.md:73-78]()

## LLM Integration Development

DocsGPT has a modular LLM integration system that allows for easy addition of new LLM providers. The following diagram shows the class structure:

```mermaid
classDiagram
    class BaseLLM {
        <<abstract>>
        +gen(model, messages, stream, tools)
        +gen_stream(model, messages, stream, tools)
        #_raw_gen(model, messages, stream, tools)
        #_raw_gen_stream(model, messages, stream, tools)
    }
    
    class LLMCreator {
        +create_llm(type, api_key, user_api_key, decoded_token)
    }
    
    BaseLLM <|-- OpenAILLM
    BaseLLM <|-- GoogleLLM
    BaseLLM <|-- AnthropicLLM
    BaseLLM <|-- HuggingFaceLLM
    BaseLLM <|-- LlamaCpp
    BaseLLM <|-- DocsGPTAPILLM
    BaseLLM <|-- AzureOpenAILLM
    BaseLLM <|-- GroqLLM
    BaseLLM <|-- NovitaLLM
    BaseLLM <|-- PremAILLM
    BaseLLM <|-- SagemakerAPILLM
    
    LLMCreator --> BaseLLM : creates
```

To add a new LLM provider:

1. Create a new class that extends `BaseLLM`
2. Implement the required methods
3. Add the provider to the `LLMCreator` factory

Sources:
- Derived from system architecture diagrams and LLM integration architecture

## Localization

DocsGPT supports multiple languages through i18next. The localization system is set up in the frontend.

### Localization Structure

```mermaid
flowchart TD
    subgraph "Localization System"
        A["i18next Configuration"] --> B["Language Detection"]
        B --> C["Translation Files"]
        C --> D["Component Translation"]
        A --> E["Language Switching"]
        E --> D
    end
```

### Adding a New Language

To add a new language:

1. Create a new translation file in `frontend/src/locale/translations/`
2. Add language code to the supported languages list
3. Translate all strings in the new file
4. Update language selector component

Sources:
- [frontend/package.json:24-25]()
- [frontend/src/App.tsx:1-1]()

## Contributing Guidelines

### Code Standards

#### Frontend

- Follow the established code style enforced by ESLint and Prettier
- Use functional components and hooks over class components
- Create small, reusable components
- Use Redux for state management
- Follow the Figma design guidelines

#### Backend

- Follow PEP 8 style guidelines
- Use type hints for all function arguments and return values
- Include Google-style docstrings for all functions and classes
- Ensure all code passes linting checks

### Pull Request Process

1. Ensure your code follows the project's style guidelines
2. Add tests for new functionality
3. Update documentation if needed
4. Create a pull request with a clear description of changes
5. Be responsive to review comments

Sources:
- [CONTRIBUTING.md:15-37]()
- [CONTRIBUTING.md:38-72]()

## Conclusion

This guide provides an overview of the development process for DocsGPT. By following these guidelines, you can contribute effectively to the project. Remember to join the Discord community for questions and collaboration.

For more information about the project structure, see [Project Structure](#6.1). For details on localization, see [Localization](#6.2).

Sources:
- [CONTRIBUTING.md:149-151]()

---

