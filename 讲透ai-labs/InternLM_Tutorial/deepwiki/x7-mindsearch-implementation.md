<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Tutorial · extra page MindSearch Implementation · fetched 2026-11-19 -->

# MindSearch Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L2/MindSearch/readme.md](docs/L2/MindSearch/readme.md)
- [docs/L2/MindSearch/task.md](docs/L2/MindSearch/task.md)

</details>



This document covers the implementation and deployment of MindSearch, an open-source AI search engine framework comparable to Perplexity.ai Pro. It explains how to set up MindSearch locally and deploy it to Hugging Face Spaces.

## 1. Introduction to MindSearch

MindSearch is an AI search engine framework that allows users to build their own search engines powered by large language models (LLMs). It can work with both closed-source LLMs (such as GPT and Claude) and open-source models like InternLM2.5, which has been specially optimized for the MindSearch framework.

### Key Features

- Comprehensive question answering through web search integration
- Deep knowledge exploration by processing hundreds of web pages
- Transparent solution paths showing thinking process and search keywords
- Multiple user interface options (React, Gradio, Streamlit, local debugging)
- Dynamic graph construction that breaks queries into sub-problems

```mermaid
flowchart TD
    subgraph "MindSearch Framework"
        UI["User Interfaces"]
        BE["Backend Engine"]
        GC["Graph Constructor"]
    end
    
    subgraph "External Services"
        LLM["Large Language Models"]
        SE["Search Engines"]
    end
    
    User --> UI
    UI --> BE
    BE --> GC
    GC --> BE
    BE --> LLM
    BE --> SE
    SE --> BE
    BE --> UI
    
    UI --> |"Multiple Options"| UI1["React UI"]
    UI --> |"Multiple Options"| UI2["Gradio UI"]
    UI --> |"Multiple Options"| UI3["Streamlit UI"]
    
    SE --> |"Multiple Options"| SE1["DuckDuckGoSearch"]
    SE --> |"Multiple Options"| SE2["BingSearch"]
    SE --> |"Multiple Options"| SE3["TencentSearch"]
    SE --> |"Multiple Options"| SE4["GoogleSearch"]
    
    LLM --> |"Multiple Options"| LLM1["InternLM2.5"]
    LLM --> |"Multiple Options"| LLM2["GPT/Claude"]
```

Sources: [docs/L2/MindSearch/readme.md:12-26]()

## 2. System Architecture

MindSearch uses a client-server architecture with a clear separation between frontend and backend components. The backend handles the LLM integration, search engine queries, and dynamic graph construction, while the frontend provides the user interface.

### 2.1 Component Interaction

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Frontend (Gradio)"
    participant Backend as "Backend Engine"
    participant GraphConstructor as "Graph Constructor"
    participant LLM as "LLM API (InternLM2.5)"
    participant SearchEngine as "Search Engine API"
    
    User->>Frontend: Submit query
    Frontend->>Backend: Forward query
    Backend->>GraphConstructor: Break down query
    GraphConstructor->>Backend: Return subproblems
    
    loop For each subproblem
        Backend->>SearchEngine: Request search results
        SearchEngine->>Backend: Return search results
        Backend->>LLM: Generate analysis with context
        LLM->>Backend: Return response
    end
    
    Backend->>Frontend: Return complete answer
    Frontend->>User: Display results
```

Sources: [docs/L2/MindSearch/readme.md:24-26]()

### 2.2 Dynamic Graph Construction

One of MindSearch's key features is its ability to break down complex queries into subproblems represented as a graph structure. This approach allows for more comprehensive and accurate responses.

```mermaid
graph TD
    subgraph "Dynamic Graph Construction"
        Root["Root Query Node"] --> Sub1["Subproblem 1"]
        Root --> Sub2["Subproblem 2"]
        Root --> Sub3["Subproblem 3"]
        
        Sub1 --> Sub1_1["Sub-subproblem 1.1"]
        Sub1 --> Sub1_2["Sub-subproblem 1.2"]
        
        Sub3 --> Sub3_1["Sub-subproblem 3.1"]
    end
    
    subgraph "Web Search Integration"
        Sub1_1 --> |"Search Results"| Res1_1["Web Results 1.1"]
        Sub1_2 --> |"Search Results"| Res1_2["Web Results 1.2"]
        Sub2 --> |"Search Results"| Res2["Web Results 2"]
        Sub3_1 --> |"Search Results"| Res3_1["Web Results 3.1"]
        Sub3 --> |"Search Results"| Res3["Web Results 3"]
    end
    
    subgraph "Answer Synthesis"
        Res1_1 --> Answer["Final Synthesized Answer"]
        Res1_2 --> Answer
        Res2 --> Answer
        Res3 --> Answer
        Res3_1 --> Answer
    end
```

Sources: [docs/L2/MindSearch/readme.md:25]()

## 3. Implementation Options

MindSearch can be implemented either locally using GitHub CodeSpace or deployed on Hugging Face Spaces. Both methods leverage SiliconFlow's API to access the InternLM2.5-7B-Chat model without requiring GPU resources.

### 3.1 Local Implementation with GitHub CodeSpace

This method allows you to run MindSearch locally for development and testing.

| Step | Description |
|------|-------------|
| 1 | Create a Blank CodeSpace template |
| 2 | Set up conda environment with Python 3.10 |
| 3 | Clone MindSearch repository and install dependencies |
| 4 | Obtain SiliconFlow API key |
| 5 | Start backend with appropriate configuration |
| 6 | Start frontend (Gradio interface) |
| 7 | Access the application via port forwarding |

Sources: [docs/L2/MindSearch/readme.md:28-134]()

### 3.2 Deployment to Hugging Face Spaces

For sharing your MindSearch instance with others, deployment to Hugging Face Spaces provides a simple solution.

| Step | Description |
|------|-------------|
| 1 | Visit the official MindSearch Spaces application |
| 2 | Select "Duplicate this Space" |
| 3 | Configure with hardware options (2vCPU is sufficient) |
| 4 | Add your SiliconFlow API key as an environment variable |
| 5 | Wait for deployment to complete |
| 6 | Test with example queries |
| 7 | Restart Space if necessary |

Sources: [docs/L2/MindSearch/readme.md:150-212]()

## 4. Backend Configuration Options

When starting the MindSearch backend, several configuration options can be specified to customize its behavior.

### 4.1 Language Options

The `--lang` parameter sets the language mode:
- `en`: English mode
- `cn`: Chinese mode

### 4.2 Model Format Options

The `--model_format` parameter specifies which LLM to use:
- `internlm_silicon`: InternLM2.5-7b-chat via SiliconFlow API

### 4.3 Search Engine Options

The `--search_engine` parameter selects the search engine:
- `DuckDuckGoSearch`: DuckDuckGo search engine
- `BingSearch`: Bing search engine
- `BraveSearch`: Brave search engine
- `GoogleSearch`: Google Serper search engine
- `TencentSearch`: Tencent search engine

### 4.4 Backend Startup Command Structure

```
python -m mindsearch.app --lang [LANGUAGE] --model_format [MODEL] --search_engine [SEARCH_ENGINE] --asy
```

Sources: [docs/L2/MindSearch/readme.md:80-101]()

## 5. Frontend Options

MindSearch supports multiple frontend interfaces, though the examples focus on the Gradio implementation.

### 5.1 Starting the Gradio Frontend

To start the Gradio interface, run:

```
python frontend/mindsearch_gradio.py
```

The frontend connects to the backend API and provides a user-friendly interface for submitting queries and viewing results.

Sources: [docs/L2/MindSearch/readme.md:107-111]()

## 6. Usage Examples and Testing

After deployment, you can test MindSearch with various queries. Some example queries include:

- "Find legal precedents in contract law."
- "What are the top 10 e-commerce websites?"

The system will process these queries by breaking them down into subproblems, searching for relevant information online, and synthesizing a comprehensive answer.

```mermaid
graph TB
    subgraph "Example Query Flow"
        Query["Query: 'What are the top 10 e-commerce websites?'"]
        
        Query --> |"Graph Construction"| Sub1["Market Leaders"]
        Query --> |"Graph Construction"| Sub2["Regional Players"]
        Query --> |"Graph Construction"| Sub3["Specialty Retailers"]
        
        Sub1 --> |"Web Search"| Data1["Search Results"]
        Sub2 --> |"Web Search"| Data2["Search Results"]
        Sub3 --> |"Web Search"| Data3["Search Results"]
        
        Data1 --> Synthesis["Answer Synthesis"]
        Data2 --> Synthesis
        Data3 --> Synthesis
        
        Synthesis --> Response["Comprehensive Response with Citations"]
    end
```

Sources: [docs/L2/MindSearch/readme.md:129-207]()

## 7. Troubleshooting

Common issues and their solutions:

| Issue | Solution |
|-------|----------|
| Frontend page stuck loading | Check backend logs for errors |
| Syntax errors in graph construction | Restart the Space (for Hugging Face deployment) |
| Search engine errors | Try an alternative search engine (BingSearch, TencentSearch) |
| "Running" status not showing | Refresh the page after restart completes |

Sources: [docs/L2/MindSearch/readme.md:194-207]()

## 8. Task Completion Requirements

For the InternLM Camp challenge task, you need to:

1. Deploy MindSearch to your own Hugging Face Spaces
2. Include "MindSearch" in the Space name
3. Take screenshots of key steps and successful dialogue test results
4. Publish your work on a social media platform (Zhihu, CSDN, etc.)
5. Submit the work link to the required questionnaire

Upon successful review by teaching assistants, you will receive 100 computing power points as a reward.

Sources: [docs/L2/MindSearch/task.md:1-11]()

---

