<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/MindSearch · page 7 Troubleshooting · fetched 2026-11-19 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)

</details>



This document provides solutions to common issues you may encounter when installing, configuring, and running the MindSearch system. It covers technical problems across all system components including the backend server, frontend interfaces, language models, and search engines.

For specific information about installation procedures, refer to [Getting Started](#2) and for development-related issues, see [Development Guide](#8).

## Common Issues

### Installation and Setup Issues

#### Dependency Installation Problems

1. **Python Version Compatibility**
   - **Issue**: Installation fails due to Python version incompatibility
   - **Solution**: Ensure you're using Python 3.8 or newer. Check with `python --version`

2. **Package Installation Failures**
   - **Issue**: Errors when running `pip install -r requirements.txt`
   - **Solution**: 
     - Update pip: `pip install --upgrade pip`
     - Install dependencies individually to identify problematic packages
     - Check if specific versions are causing conflicts (especially with lagent==0.5.0rc2)

3. **Transformers Library Issues**
   - **Issue**: Problems with the transformers library
   - **Solution**: Ensure you're using the correct version (4.41.0) as specified in requirements.txt

Sources: [requirements.txt:1-17]()

#### Environment Variable Configuration

1. **Missing Environment Variables**
   - **Issue**: System fails to start due to missing environment variables
   - **Solution**: 
     - Copy `.env.example` to `.env`: `mv .env.example .env`
     - Edit `.env` to add all required API keys and configurations

2. **API Key Configuration**
   - **Issue**: Search engines fail due to missing or invalid API keys
   - **Solution**:
     - For DuckDuckGo: No API key required
     - For other search engines: Set `WEB_SEARCH_API_KEY` in `.env`
     - For Tencent: Set `TENCENT_SEARCH_SECRET_ID` and `TENCENT_SEARCH_SECRET_KEY` in `.env`

Sources: [README.md:36-42]()

### Backend Issues

#### Server Startup Problems

1. **FastAPI Server Won't Start**
   - **Issue**: The backend server fails to start
   - **Solution**:
     - Check if the port is already in use
     - Verify that all dependencies are installed
     - Check the logs for specific error messages
     - Ensure environment variables are properly configured

2. **Asynchronous Mode Errors**
   - **Issue**: Issues when running with the `--asy` flag
   - **Solution**:
     - Verify Lagent version compatibility (should be 0.5.0rc2)
     - Check for event loop conflicts in your code
     - Try running in synchronous mode to isolate the issue

Sources: [README.md:45-65]()

### Frontend Issues

#### React Frontend Problems

1. **Connection Failures**
   - **Issue**: React frontend cannot connect to the backend
   - **Solution**:
     - Verify the backend is running
     - Check the Vite proxy configuration in `vite.config.ts`
     - Ensure the HOST and PORT variables match your backend setup
     - Check browser console for CORS or network errors

2. **Node.js and npm Issues**
   - **Issue**: Problems with Node.js dependencies
   - **Solution**:
     - Ensure Node.js and npm are properly installed
     - Run `npm install` to install all dependencies
     - Check for errors in the npm output

Sources: [README.md:71-95]()

#### Gradio/Streamlit Issues

1. **Interface Loading Problems**
   - **Issue**: Gradio or Streamlit interfaces fail to load
   - **Solution**:
     - Check that you have the correct version of Gradio (5.7.1)
     - Verify backend URL configuration
     - Check for network connectivity issues

Sources: [README.md:98-108](), [requirements.txt:4]()

### Language Model Issues

1. **Model Loading Failures**
   - **Issue**: Language model fails to load
   - **Solution**:
     - Verify model path and accessibility
     - Check for sufficient disk space and RAM
     - Ensure model format matches configuration (`internlm_server`, `gpt4`, etc.)

2. **Out of Memory Errors**
   - **Issue**: System crashes with memory-related errors
   - **Solution**:
     - Use a smaller model
     - Implement model quantization
     - Increase system RAM or use swap space
     - Reduce batch size if applicable

Sources: [README.md:52-56]()

### Search Engine Issues

1. **Empty Search Results**
   - **Issue**: Search queries return no results
   - **Solution**:
     - Verify search engine API is operational
     - Check API key validity and rate limits
     - Try different search queries to isolate the issue
     - Verify search engine configuration

2. **Search Engine Rate Limiting**
   - **Issue**: Receiving rate limit errors from search engines
   - **Solution**:
     - Implement backoff strategies
     - Reduce query frequency
     - Consider upgrading to a higher tier API plan
     - Switch to a different search engine temporarily

Sources: [README.md:110-128]()

### Agent System Issues

1. **Web Search Graph Errors**
   - **Issue**: Issues with the web search graph construction or traversal
   - **Solution**:
     - Check agent configuration
     - Verify search engine integration
     - Debug with terminal interface: `python -m mindsearch.terminal`

2. **Reference Management Problems**
   - **Issue**: Missing or incorrect references in responses
   - **Solution**:
     - Verify the reference extraction logic
     - Check search result processing
     - Ensure the LLM is properly instructed to include references

Sources: [README.md:142-144]()

## Troubleshooting Workflow

Below is a diagnostic flowchart to help identify and resolve issues in MindSearch:

**Troubleshooting Flow Diagram**

```mermaid
flowchart TD
    Start["Issue Detected"] --> IssueType["Identify Issue Category"]
    
    IssueType --> Installation["Installation Issue"]
    IssueType --> Configuration["Configuration Issue"]
    IssueType --> Runtime["Runtime Issue"]
    
    Installation --> DependencyCheck["Check Dependencies"]
    Installation --> PythonCheck["Verify Python Version"]
    
    Configuration --> EnvVars["Check .env File"]
    Configuration --> ApiKeys["Verify API Keys"]
    Configuration --> ModelSetup["Check Model Configuration"]
    
    Runtime --> ComponentIssue["Identify Component"]
    
    ComponentIssue --> BackendIssue["Backend Issue"]
    ComponentIssue --> FrontendIssue["Frontend Issue"]
    ComponentIssue --> LLMIssue["Language Model Issue"]
    ComponentIssue --> SearchIssue["Search Engine Issue"]
    ComponentIssue --> AgentIssue["Agent System Issue"]
    
    BackendIssue --> CheckLogs["Check Server Logs"]
    BackendIssue --> VerifyPort["Check Port Availability"]
    
    FrontendIssue --> CheckProxy["Verify Backend URL Configuration"]
    FrontendIssue --> CheckNetworkCORS["Check for CORS/Network Errors"]
    
    LLMIssue --> VerifyModelPath["Check Model Path"]
    LLMIssue --> CheckMemory["Check System Memory"]
    
    SearchIssue --> TestAPIKey["Test Search API Key"]
    SearchIssue --> CheckRateLimits["Verify Rate Limits"]
    
    AgentIssue --> UseTerminal["Debug with Terminal Interface"]
    AgentIssue --> CheckAgentConfig["Review Agent Configuration"]
    
    DependencyCheck & PythonCheck & EnvVars & ApiKeys & ModelSetup & CheckLogs & VerifyPort & CheckProxy & CheckNetworkCORS & VerifyModelPath & CheckMemory & TestAPIKey & CheckRateLimits & UseTerminal & CheckAgentConfig --> Resolution["Apply Solution"]
    
    Resolution --> TestSolution["Test Solution"]
    TestSolution --> IsResolved{"Issue Resolved?"}
    IsResolved -->|Yes| End["End"]
    IsResolved -->|No| Documentation["Check Documentation or Seek Support"]
```

Sources: [README.md:27-144]()

## Component-Specific Issues

The following diagram maps common issues to specific components in the MindSearch system:

**MindSearch Component Issues Map**

```mermaid
graph TD
    subgraph "MindSearch System Components"
        Backend["FastAPI Backend"]
        Frontend["Frontend Interfaces"]
        SearchEngines["Search Engines"]
        LLMs["Language Models"]
        AgentSystem["MindSearchAgent"]
    end
    
    Backend --> FastAPIServer["FastAPI Server"]
    Backend --> SSEEvents["Server-Sent Events"]
    
    Frontend --> ReactUI["React UI"]
    Frontend --> GradioUI["Gradio Interface"]
    Frontend --> StreamlitApp["Streamlit App"]
    
    SearchEngines --> DuckDuckGoSearch["DuckDuckGoSearch"]
    SearchEngines --> BingSearch["BingSearch"]
    SearchEngines --> BraveSearch["BraveSearch"]
    SearchEngines --> GoogleSerper["GoogleSearch"]
    SearchEngines --> TencentSearch["TencentSearch"]
    
    LLMs --> InternLMServer["InternLM Server"]
    LLMs --> GPT4["GPT-4"]
    LLMs --> OtherModels["Other Models"]
    
    AgentSystem --> WebSearchGraph["Web Search Graph"]
    AgentSystem --> RefManagement["Reference Management"]
    
    subgraph "Common Issues"
        FastAPIServer --> ServerStartIssues["Server Won't Start"]
        FastAPIServer --> AsyncModeErrors["Async Mode Errors"]
        SSEEvents --> StreamingErrors["Streaming Response Errors"]
        
        ReactUI --> ProxyConfigIssues["Proxy Configuration"]
        GradioUI & StreamlitApp --> ConnectionIssues["Backend Connection"]
        
        DuckDuckGoSearch & BingSearch & BraveSearch & GoogleSerper & TencentSearch --> APIKeyIssues["API Key Issues"]
        DuckDuckGoSearch & BingSearch & BraveSearch & GoogleSerper & TencentSearch --> RateLimitIssues["Rate Limiting"]
        DuckDuckGoSearch & BingSearch & BraveSearch & GoogleSerper & TencentSearch --> NoResultsIssues["No Search Results"]
        
        InternLMServer & GPT4 & OtherModels --> ModelLoadingIssues["Model Loading Failures"]
        InternLMServer & GPT4 & OtherModels --> MemoryIssues["Out of Memory Errors"]
        InternLMServer & GPT4 & OtherModels --> PerformanceIssues["Slow Response Times"]
        
        WebSearchGraph --> GraphConstructionIssues["Graph Construction Errors"]
        RefManagement --> ReferencesIssues["Missing References"]
    end
```

Sources: [README.md:16-128]()

## FAQ

### General Usage Questions

1. **Q: How do I switch between different language models?**
   
   **A**: Modify the `--model_format` parameter when starting the API server:
   ```bash
   python -m mindsearch.app --lang en --model_format internlm_server
   ```
   or
   ```bash
   python -m mindsearch.app --lang en --model_format gpt4
   ```

2. **Q: Can I use MindSearch with languages other than English?**
   
   **A**: Yes, MindSearch supports Chinese with the `--lang cn` parameter:
   ```bash
   python -m mindsearch.app --lang cn --model_format internlm_server
   ```

3. **Q: How do I debug MindSearch locally?**
   
   **A**: Use the terminal interface for debugging:
   ```bash
   python -m mindsearch.terminal
   ```

Sources: [README.md:52-65](), [README.md:142-144]()

### Configuration Questions

1. **Q: Which search engines are supported?**
   
   **A**: MindSearch supports multiple search engines:
   - DuckDuckGoSearch (no API key required)
   - BingSearch (requires API key)
   - BraveSearch (requires API key)
   - GoogleSearch (Google Serper, requires API key)
   - TencentSearch (requires secret ID and key)

2. **Q: How do I change the web search API?**
   
   **A**: Specify the search engine when starting the API:
   ```bash
   python -m mindsearch.app --search_engine BingSearch
   ```

3. **Q: What's the difference between synchronous and asynchronous mode?**
   
   **A**: Asynchronous mode (using the `--asy` flag) allows for concurrent processing of queries, improving performance for multiple simultaneous users. Synchronous mode is simpler and may be more stable for single-user deployments.

Sources: [README.md:57-65](), [README.md:110-128]()

### Integration Questions

1. **Q: Can I integrate MindSearch with my own application?**
   
   **A**: Yes, you can use the FastAPI backend directly. See `backend_example.py` for an example of how to send queries to the backend and process responses.

2. **Q: How do I add support for a new frontend?**
   
   **A**: Develop a new frontend that communicates with the FastAPI backend. The backend uses Server-Sent Events (SSE) for streaming responses, so your frontend should support SSE or implement a polling mechanism.

3. **Q: Can I use MindSearch with a different language model?**
   
   **A**: Yes, you can modify the model configuration in `mindsearch/agent/models.py` to add support for additional models.

Sources: [README.md:130-136](), [requirements.txt:12]()

### Performance Questions

1. **Q: Why is MindSearch slow to respond?**
   
   **A**: Response time depends on several factors:
   - Language model size and inference speed
   - Hardware resources (CPU, RAM, GPU)
   - Search engine latency
   - Query complexity (more complex queries require more sub-questions)

2. **Q: How can I improve MindSearch performance?**
   
   **A**: Consider these optimizations:
   - Use a smaller, faster language model
   - Implement model quantization
   - Use a GPU for model inference
   - Configure more efficient search parameters
   - Run in asynchronous mode with the `--asy` flag

3. **Q: What are the typical resource requirements for running MindSearch?**
   
   **A**: Hardware requirements depend on the language model used:
   - For cloud-based models (GPT-4, InternLM Cloud): Standard CPU server
   - For local models: At least 16GB RAM and preferably a GPU with 8GB+ VRAM
   - For production deployments: Consider separate servers for frontend and backend

Sources: [README.md:65]()

### Deployment Questions

1. **Q: Can I deploy MindSearch using Docker?**
   
   **A**: Yes, MindSearch supports Docker deployment. See [Docker Deployment](#6.2) for detailed instructions.

2. **Q: How do I deploy MindSearch for production use?**
   
   **A**: For production deployments, consider:
   - Using asynchronous mode with the `--asy` flag
   - Setting up proper API key management
   - Implementing rate limiting for your service
   - Using a production-grade web server (like Nginx) in front of the FastAPI server

Sources: [README.md:65]()

---

