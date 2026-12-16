<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/MindSearch · page 5 Frontend Interfaces · fetched 2026-11-19 -->

# Frontend Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [frontend/css/gradio_front.css](frontend/css/gradio_front.css)
- [frontend/mindsearch_gradio.py](frontend/mindsearch_gradio.py)
- [frontend/mindsearch_streamlit.py](frontend/mindsearch_streamlit.py)

</details>



This page documents the various frontend interfaces available for interacting with the MindSearch system. MindSearch offers multiple user interfaces to accommodate different user preferences and use cases, ranging from web-based interfaces to terminal-based solutions. For information about the backend API that these frontends communicate with, see [FastAPI Backend](#4.1).

## Overview of Frontend Options

MindSearch provides four distinct frontend interfaces:

1. **React Frontend** - A modern, responsive web interface built with React
2. **Gradio Frontend** - A simple yet powerful interface powered by Gradio
3. **Streamlit Frontend** - An interactive web interface using Streamlit
4. **Terminal Interface** - A command-line interface primarily for debugging purposes

Each frontend communicates with the FastAPI backend through HTTP requests and receives real-time updates through Server-Sent Events (SSE).

### Frontend Interfaces Architecture

```mermaid
graph TD
    User(["User"]) --> FrontendInterfaces
    
    subgraph "Frontend Interfaces"
        FrontendInterfaces["Frontend Selection Layer"]
        FrontendInterfaces --> ReactUI["React UI (frontend/React)"]
        FrontendInterfaces --> GradioUI["Gradio UI (mindsearch_gradio.py)"]
        FrontendInterfaces --> StreamlitUI["Streamlit UI (mindsearch_streamlit.py)"]
        FrontendInterfaces --> TerminalUI["Terminal Interface (mindsearch.terminal)"]
    end
    
    FrontendInterfaces --"HTTP POST to /solve"--> BackendAPI["FastAPI Backend"]
    BackendAPI --"Server-Sent Events"--> FrontendInterfaces
    
    subgraph "Backend Services"
        BackendAPI --> Agent["MindSearch Agent"]
        Agent --> WebSearchGraph["Web Search Graph"]
        Agent --> LLM["Language Models"]
    end
```

Sources: [README.md:69-108](), [frontend/mindsearch_gradio.py:162-164](), [frontend/mindsearch_streamlit.py:80-85]()

## Communication Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Frontend Interface"
    participant Backend as "FastAPI Backend (/solve endpoint)"
    participant Agent as "MindSearch Agent"
    
    User->>Frontend: Submit search query
    Frontend->>Backend: POST /solve with query data
    Backend->>Agent: Process query with LLM and search
    
    loop Search Processing
        Agent->>Agent: Generate sub-questions
        Agent->>Agent: Search web for information
        Agent->>Agent: Process results
        Agent-->>Backend: Stream partial results
        Backend-->>Frontend: SSE updates
        Frontend-->>User: Display real-time updates
    end
    
    Agent-->>Backend: Return complete response with search graph
    Backend-->>Frontend: Final response with references
    Frontend-->>User: Display final results and graph
```

Sources: [frontend/mindsearch_gradio.py:130-164](), [frontend/mindsearch_streamlit.py:30-41]()

## React Frontend

The React frontend provides a modern, responsive user interface for MindSearch.

### Setup and Configuration

To set up the React frontend:

1. Configure the backend URL in the Vite proxy settings:
```bash
# Example for localhost
HOST="127.0.0.1" 
PORT=8002
sed -i -r "s/target:\s*\"\"/target: \"${HOST}:${PORT}\"/" frontend/React/vite.config.ts
```

2. Install dependencies and start the frontend:
```bash
cd frontend/React
npm install
npm start
```

### React Frontend Structure

```mermaid
graph TD
    subgraph "React Frontend"
        ReactApp["React Application"]
        ReactApp --> Components["UI Components"]
        Components --> SearchInput["Search Input Component"]
        Components --> ResultsDisplay["Results Display Component"]
        Components --> GraphVisualization["Graph Visualization"]
        ReactApp --> State["Application State"]
        ReactApp --> APIClient["Backend API Client"]
    end
    
    APIClient --"POST /solve"--> BackendAPI["FastAPI Backend"]
    BackendAPI --"Server-Sent Events"--> APIClient
```

Sources: [README.md:71-96]()

## Gradio Frontend

The Gradio frontend provides a straightforward interface that's quick to set up and use.

### Setup and Usage

To launch the Gradio frontend:

```bash
python frontend/mindsearch_gradio.py
```

This starts a local web server on port 7882 (by default) that provides access to the Gradio interface.

### Gradio Interface Components

The Gradio interface consists of the following components:

- Header with MindSearch logo and links
- Two chatbot components:
  - **Planner**: Shows main interaction and final answers
  - **Searcher**: Shows detailed steps of the search process
- Text input field for user queries
- Submit and Clear buttons
- Example queries section

### Gradio Frontend Implementation

```mermaid
graph TD
    subgraph "mindsearch_gradio.py"
        GradioApp["Gradio Application"]
        GradioApp --> Components["UI Components"]
        Components --> PlannerChatbot["AgentChatbot (planner)"]
        Components --> SearcherChatbot["AgentChatbot (searcher)"]
        Components --> UserInput["Textbox (user_input)"]
        Components --> SubmitButton["Button (submitBtn)"]
        Components --> ClearButton["Button (clearBtn)"]
        Components --> Examples["Examples component"]
        
        GradioApp --> Functions["Core Functions"]
        Functions --> Predict["predict() function"]
        Functions --> CreateSearchGraph["create_search_graph()"]
        Functions --> DrawSearchGraph["draw_search_graph()"]
        Functions --> FormatResponse["format_response()"]
    end
    
    UserInput --"Query"--> SubmitButton
    SubmitButton --"Triggers"--> Predict
    Predict --"HTTP Request"--> SolveEndpoint["/solve Endpoint"]
    SolveEndpoint --"Streaming Response"--> Predict
    Predict --"Updates"--> PlannerChatbot
    Predict --"Updates"--> SearcherChatbot
    CreateSearchGraph --"Generates"--> DrawSearchGraph
    DrawSearchGraph --"Displayed in"--> PlannerChatbot
```

Sources: [frontend/mindsearch_gradio.py:22-306](), [frontend/css/gradio_front.css:1-82]()

## Streamlit Frontend

The Streamlit frontend provides an interactive interface with enhanced visualization capabilities.

### Setup and Usage

To launch the Streamlit frontend:

```bash
streamlit run frontend/mindsearch_streamlit.py
```

### Streamlit Interface Components

The Streamlit interface includes:

- Title and header
- Chat interface showing query and responses
- Network graph visualization of the search process
- Node selection dropdown for exploring specific search nodes
- Text input for user queries
- Clear History button

### Streamlit Frontend Implementation

```mermaid
graph TD
    subgraph "mindsearch_streamlit.py"
        StreamlitApp["Streamlit Application"]
        StreamlitApp --> SessionState["Session State"]
        SessionState --> Queries["queries list"]
        SessionState --> Responses["responses list"]
        SessionState --> Graphs["graphs_html list"]
        SessionState --> Nodes["nodes_list"]
        
        StreamlitApp --> Functions["Core Functions"]
        Functions --> UpdateChat["update_chat()"]
        Functions --> DisplayHistory["display_chat_history()"]
        Functions --> CleanHistory["clean_history()"]
        Functions --> CreateGraph["create_network_graph()"]
        Functions --> DrawGraph["draw_graph()"]
        Functions --> Streaming["streaming()"]
        
        StreamlitApp --> UIComponents["UI Components"]
        UIComponents --> ChatInput["chat_input"]
        UIComponents --> ClearButton["Clear History button"]
        UIComponents --> ChatMessages["chat_message container"]
        UIComponents --> GraphExpander["Graph expander"]
        UIComponents --> NodeSelector["Node selector"]
    end
    
    ChatInput --"Query"--> UpdateChat
    UpdateChat --"HTTP Request"--> SolveEndpoint["/solve Endpoint"]
    SolveEndpoint --"Streaming Response"--> Streaming
    Streaming --"Processes"--> UpdateChat
    UpdateChat --"Creates"--> CreateGraph
    CreateGraph --"Generates"--> DrawGraph
    DrawGraph --"Displayed in"--> GraphExpander
    UpdateChat --"Updates"--> ChatMessages
    ClearButton --"Triggers"--> CleanHistory
```

Sources: [frontend/mindsearch_streamlit.py:1-307]()

## Terminal Interface

The Terminal interface provides a command-line method for interacting with MindSearch, primarily intended for debugging.

### Setup and Usage

To launch the Terminal interface:

```bash
python -m mindsearch.terminal
```

### Terminal Interface Purpose

The Terminal interface is specifically designed for debugging the MindSearch system locally. It provides direct access to the core functionality without requiring a web browser or external dependencies.

Sources: [README.md:141-144]()

## Interface Data Flow

All frontend interfaces follow a similar data flow pattern when interacting with the backend:

```mermaid
graph LR
    subgraph "User Interaction"
        Query["User Query"] --> Frontend["Frontend Interface"]
    end
    
    subgraph "HTTP Communication"
        Frontend --"POST /solve
        {inputs: query}"-->  Backend["FastAPI Backend"]
        Backend --"Server-Sent Events 
        (JSON Streaming)"-->  Frontend
    end
    
    subgraph "Response Processing"
        Frontend --> GraphRendering["Search Graph Rendering"]
        Frontend --> ResponseFormatting["Response Formatting"]
        GraphRendering --> UIUpdate["UI Update"]
        ResponseFormatting --> UIUpdate
    end
    
    UIUpdate --> UserDisplay["Display to User"]
```

Sources: [frontend/mindsearch_gradio.py:162-164](), [frontend/mindsearch_streamlit.py:80-85]()

## Customization Options

Each frontend interface can be customized in different ways:

| Frontend | Customization Options | Configuration Location |
|----------|----------------------|------------------------|
| React | Styling, layout, and component behavior | `frontend/React/` directory |
| Gradio | CSS styling, component properties | `frontend/css/gradio_front.css` |
| Streamlit | Layout, colors, component behavior | Directly in `frontend/mindsearch_streamlit.py` |
| Terminal | Output format, debug level | Command-line parameters |

Sources: [frontend/css/gradio_front.css:1-82](), [README.md:71-96]()

## Docker Deployment

All frontend interfaces can be deployed using Docker. The project includes a Dockerfile that sets up the required environment.

```mermaid
graph TD
    subgraph "Docker Deployment"
        DockerContainer["MindSearch Docker Container"]
        DockerContainer --> Conda["Conda Environment"]
        Conda --> PythonDeps["Python Dependencies"]
        DockerContainer --> AppCode["Application Code"]
        DockerContainer --> Ports["Exposed Ports"]
        Ports --> Port8002["Port 8002 (Backend)"]
    end
    
    subgraph "Frontend Access"
        Port8002 --> ReactAccess["React UI"]
        Port8002 --> GradioAccess["Gradio UI (Port 7882)"]
        Port8002 --> StreamlitAccess["Streamlit UI"]
    end
```

Sources: [Dockerfile:1-27]()

## Choosing a Frontend

The choice of frontend depends on specific needs:

- **React Frontend**: Best for production deployment and custom UI integration
- **Gradio Frontend**: Ideal for quick setup and user-friendly interface
- **Streamlit Frontend**: Good for data exploration and visualization
- **Terminal Interface**: Useful for debugging and scripting

Each frontend provides access to the same core MindSearch functionality but with different presentation styles and user experiences.

---

