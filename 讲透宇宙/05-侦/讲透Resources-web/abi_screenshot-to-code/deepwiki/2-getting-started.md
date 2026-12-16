<!-- source: DeepWiki mcp.deepwiki.com · repo abi/screenshot-to-code · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [backend/poetry.lock](backend/poetry.lock)
- [backend/pyproject.toml](backend/pyproject.toml)
- [frontend/package.json](frontend/package.json)
- [frontend/src/lib/stacks.ts](frontend/src/lib/stacks.ts)
- [frontend/vite.config.ts](frontend/vite.config.ts)
- [frontend/yarn.lock](frontend/yarn.lock)

</details>



This page provides instructions for setting up and running the screenshot-to-code application on your local machine or via Docker. It covers prerequisites, installation steps for both frontend and backend components, environment configuration, and verification procedures.

For information about the system's overall architecture and how components interact, see [System Architecture](#3). For development-specific setup including testing and advanced configuration, see [Development Setup](#7.1).

## Prerequisites

Before setting up the application, ensure you have the following:

### Required Tools

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| Python | 3.10+ | Backend runtime |
| Poetry | Latest | Python dependency management |
| Node.js | 14.18.0+ | Frontend runtime |
| Yarn | Latest | Frontend dependency management |

### API Keys

The application requires at least one AI provider API key:

| Provider | Required | Purpose |
|----------|----------|---------|
| OpenAI | Recommended | Access to GPT-4o, GPT-4 Turbo models |
| Anthropic | Optional | Access to Claude 3.7 Sonnet, Claude 4.5 models |
| Google GenAI | Optional | Access to Gemini 2.0 Flash models |

**Sources:** [README.md:41-46](), [backend/pyproject.toml:9-26]()

---

## Local Installation

### Backend Setup

The backend uses FastAPI with Python and is managed through Poetry for reproducible builds.

#### Installation Steps

```bash
# Navigate to backend directory
cd backend

# Create environment file with API keys
echo "OPENAI_API_KEY=sk-your-key" > .env
echo "ANTHROPIC_API_KEY=your-key" >> .env

# Install Poetry if not already installed
pip install --upgrade poetry

# Install dependencies
poetry install

# Activate virtual environment
poetry shell

# Start the FastAPI server
poetry run uvicorn main:app --reload --port 7001
```

The backend server will start on `http://localhost:7001` with hot-reload enabled.

**Sources:** [README.md:48-57](), [backend/pyproject.toml:1-36]()

#### Backend Configuration Options

The backend accepts several environment variables in the `.env` file:

| Variable | Purpose | Default |
|----------|---------|---------|
| `OPENAI_API_KEY` | OpenAI authentication | None |
| `ANTHROPIC_API_KEY` | Anthropic authentication | None |
| `OPENAI_BASE_URL` | Custom OpenAI proxy URL | Official API |
| `MOCK` | Use pre-recorded responses | `false` |

**Sources:** [README.md:74-77](), [README.md:94-95]()

---

### Frontend Setup

The frontend uses React with Vite for fast development and builds, TypeScript for type safety, and Yarn for package management.

#### Installation Steps

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
yarn

# Start development server
yarn dev
```

The frontend development server will start on `http://localhost:5173` with hot module replacement (HMR) enabled.

**Sources:** [README.md:61-67](), [frontend/package.json:6-7]()

#### Frontend Port Configuration

If you need to run the backend on a different port, update the WebSocket and HTTP backend URLs:

1. Create or modify `frontend/.env.local`
2. Set the following variables:
   - `VITE_WS_BACKEND_URL` - WebSocket endpoint (default: `ws://localhost:7001`)
   - `VITE_HTTP_BACKEND_URL` - HTTP endpoint (default: `http://localhost:7001`)

**Sources:** [README.md:71](), [frontend/vite.config.ts:8-9]()

---

## Development Topology

```mermaid
graph TB
    subgraph "Local Development Environment"
        Browser["Browser<br/>http://localhost:5173"]
        
        subgraph "Frontend Process"
            Vite["Vite Dev Server<br/>Port 5173<br/>yarn dev"]
            React["React App<br/>src/"]
        end
        
        subgraph "Backend Process"
            Uvicorn["Uvicorn Server<br/>Port 7001<br/>uvicorn main:app"]
            FastAPI["FastAPI App<br/>backend/main.py"]
        end
        
        subgraph "Configuration Files"
            FrontendEnv[".env.local<br/>VITE_*_BACKEND_URL"]
            BackendEnv["backend/.env<br/>API Keys"]
            PyProject["pyproject.toml<br/>Dependencies"]
            PackageJSON["package.json<br/>Dependencies"]
        end
    end
    
    Browser -->|"HTTP GET /"| Vite
    Vite --> React
    React -->|"WebSocket /generate-code"| Uvicorn
    React -->|"HTTP REST /models, /evals"| Uvicorn
    Uvicorn --> FastAPI
    
    FrontendEnv -.->|"Configures"| React
    BackendEnv -.->|"Configures"| FastAPI
    PyProject -.->|"poetry install"| Uvicorn
    PackageJSON -.->|"yarn install"| Vite
    
    style Vite fill:#f9f9f9
    style Uvicorn fill:#f9f9f9
```

**Sources:** [README.md:39-77](), [frontend/vite.config.ts:1-33](), [backend/pyproject.toml:1-36]()

---

## Docker Installation

For simplified setup without managing individual dependencies, use Docker Compose.

### Prerequisites

- Docker installed and running
- Docker Compose installed

### Setup Steps

```bash
# From the repository root directory
# Create environment file with API key
echo "OPENAI_API_KEY=sk-your-key" > .env

# Build and start containers
docker-compose up -d --build
```

The application will be available at `http://localhost:5173`.

**Note:** File changes will not trigger automatic rebuilds in Docker mode. This setup is intended for running the application, not active development.

**Sources:** [README.md:79-88]()

---

## Verification

After completing either local or Docker installation, verify the setup:

### Backend Health Check

```bash
# Check if backend is running
curl http://localhost:7001/docs
```

This should return the FastAPI automatic documentation page (Swagger UI).

### Frontend Access

1. Open browser to `http://localhost:5173`
2. You should see the screenshot-to-code application interface
3. The settings dialog (gear icon) should show your configuration options

### End-to-End Test

1. Upload a test screenshot or enter text description
2. Select a generation stack (e.g., HTML + Tailwind)
3. Select an AI model
4. Click generate
5. Observe streaming code generation in the preview pane

If code generation fails, check:
- Backend logs for API key errors
- Browser console for WebSocket connection errors
- Network tab for failed HTTP requests

**Sources:** [README.md:69]()

---

## Configuration Files Reference

```mermaid
graph LR
    subgraph "Repository Root"
        RootEnv[".env<br/>Docker API keys"]
    end
    
    subgraph "Backend Directory"
        BackendEnv["backend/.env<br/>Local API keys"]
        PyProject["backend/pyproject.toml<br/>Python dependencies<br/>Version: 0.1.0"]
        PoetryLock["backend/poetry.lock<br/>Locked versions"]
    end
    
    subgraph "Frontend Directory"
        FrontendEnv["frontend/.env.local<br/>Backend URLs<br/>(optional)"]
        PackageJSON["frontend/package.json<br/>Node dependencies<br/>Version: 0.0.0"]
        YarnLock["frontend/yarn.lock<br/>Locked versions"]
        ViteConfig["frontend/vite.config.ts<br/>Build configuration"]
    end
    
    RootEnv -->|"Used by"| DockerCompose["docker-compose.yml"]
    BackendEnv -->|"Loaded by"| MainPy["backend/main.py"]
    PyProject -->|"poetry install"| PoetryLock
    PackageJSON -->|"yarn install"| YarnLock
    ViteConfig -->|"Imports"| FrontendEnv
```

**Sources:** [README.md:48-88](), [frontend/package.json:1-80](), [backend/pyproject.toml:1-36](), [frontend/vite.config.ts:1-33]()

---

## Mock Mode (Development)

For testing without consuming API credits, run the backend in mock mode:

```bash
# From backend directory
MOCK=true poetry run uvicorn main:app --reload --port 7001
```

In mock mode, the backend streams a pre-recorded response instead of calling actual LLM APIs. This is useful for:
- Frontend development without API costs
- Testing UI behavior with predictable responses
- Debugging WebSocket streaming logic

**Sources:** [README.md:74-77]()

---

## Supported Technology Stacks

The application can generate code in multiple technology stacks:

| Stack | Components | Status |
|-------|------------|--------|
| HTML + Tailwind | HTML, Tailwind CSS | Stable |
| HTML + CSS | HTML, vanilla CSS | Stable |
| React + Tailwind | React, Tailwind CSS | Stable |
| Bootstrap | Bootstrap framework | Stable |
| Vue + Tailwind | Vue, Tailwind CSS | Beta |
| Ionic + Tailwind | Ionic, Tailwind CSS | Beta |
| SVG | Scalable Vector Graphics | Beta |

**Sources:** [README.md:7-15](), [frontend/src/lib/stacks.ts:1-24]()

---

## Troubleshooting

### Common Issues

**"Cannot connect to backend"**
- Verify backend is running on port 7001
- Check `VITE_WS_BACKEND_URL` in frontend configuration
- Ensure no firewall blocking WebSocket connections

**"API key error"**
- Confirm `.env` file exists in backend directory
- Verify API key format (OpenAI keys start with `sk-`)
- Check backend logs for authentication errors

**"Poetry command not found"**
- Install Poetry: `pip install --upgrade poetry`
- Add Poetry to PATH or use full path to executable

**"Port already in use"**
- Change backend port: `--port 7002` in uvicorn command
- Update `VITE_WS_BACKEND_URL` and `VITE_HTTP_BACKEND_URL` accordingly

**"UTF-8 encoding errors on Windows"**
- Open `.env` file in Notepad++
- Navigate to Encoding → Select UTF-8
- Save and restart backend

**Sources:** [README.md:90-98]()

---

## Next Steps

After successfully setting up the application:

1. **Explore the UI**: Familiarize yourself with the interface components described in [Core UI Components](#4.2)
2. **Understand code generation**: Learn how the [Code Generation Workflow](#4.5) processes your inputs
3. **Try different models**: Compare output quality across [LLM providers](#5.2)
4. **Run evaluations**: Use the [Evaluation System](#6) to benchmark model performance
5. **Contribute**: Review [Development Setup](#7.1) for advanced development configuration

**Sources:** README.md file structure

---

