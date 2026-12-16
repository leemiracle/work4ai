# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [mcp_ai_agents/github_mcp_agent/main.py](mcp_ai_agents/github_mcp_agent/main.py)

</details>



## Purpose and Scope

The awesome-ai-apps repository is a comprehensive collection of practical AI applications, tutorials, and examples that demonstrate how to build production-ready LLM-powered systems using various frameworks and tools. This documentation covers the complete ecosystem of applications ranging from simple starter templates to sophisticated multi-agent systems, all powered by [Nebius AI Studio](https://dub.sh/AIStudio).

For specific implementation details of individual systems, see the following sections: [Advanced AI Agents](#2) for sophisticated applications, [MCP Agents](#3) for Model Context Protocol implementations, [RAG Applications](#4) for document processing systems, [Simple AI Agents](#5) for framework examples, and [Starter Templates](#6) for getting-started guides.

## Repository Architecture

### High-Level System Organization

```mermaid
graph TB
    subgraph "awesome-ai-apps Repository"
        subgraph "Advanced_Systems" ["🔥 Advanced AI Agents"]
            CandidateAnalyser["candidate_analyser"]
            JobFinderAgent["job_finder_agent"]
        end
        
        subgraph "MCP_Systems" ["🔧 MCP AI Agents"]
            GitHubMCPAgent["github_mcp_agent"]
            LangChainMCP["langchain_langgraph_mcp"]
            CouchbaseMCP["couchbase_mcp_server"]
        end
        
        subgraph "RAG_Systems" ["📊 RAG Applications"]
            PDFRAGAnalyser["pdf_rag_analyser"]
            ResumeOptimizer["resume_optimizer"]
            LlamaIndexStarter["llamaindex_rag_starter"]
        end
        
        subgraph "Simple_Agents" ["🤖 Simple AI Agents"]
            AgnoExamples["agno_examples"]
            HumanInLoop["human_in_the_loop_agent"]
            NewsletterAgent["newsletter_agent"]
            ReasoningAgent["reasoning_agent"]
            CalendarAgent["calendar_agent"]
        end
        
        subgraph "Starter_Templates" ["🚀 Starter Templates"]
            AgnoStarter["agno_starter"]
            CrewAIStarter["crewai_starter"]
            LlamaIndexTaskAgent["llamaindex_task_agent"]
            OpenAISDK["openai_agents_sdk"]
        end
    end
```

**Application Complexity Distribution**

| Category | Applications | Complexity Level | Key Features |
|----------|-------------|------------------|--------------|
| Advanced AI Agents | 2 | High | Multi-tool integration, external APIs, complex workflows |
| MCP Agents | 3 | Medium-High | Protocol standardization, external system integration |
| RAG Applications | 3 | Medium | Document processing, vector storage, retrieval systems |
| Simple AI Agents | 5 | Medium | Framework demonstrations, specialized workflows |
| Starter Templates | 4 | Low-Medium | Getting-started examples, basic integrations |

Sources: [README.md:1-95]()

### Core Technology Stack

```mermaid
graph TB
    subgraph "AI_Infrastructure" ["🧠 AI Infrastructure"]
        NebiusAI["Nebius AI Studio"]
        LLMModels["LLM Models:<br/>• Meta-Llama-3.1-8B-Instruct<br/>• Meta-Llama-3.1-70B-Instruct<br/>• Llama-3.3-70B-Instruct<br/>• Qwen3-30B-A3B"]
    end
    
    subgraph "AI_Frameworks" ["🏗️ AI Frameworks"]
        Agno["Agno Framework"]
        LangChain["LangChain/LangGraph"]
        LlamaIndex["LlamaIndex"]
        CrewAI["CrewAI"]
        OpenAISDK["OpenAI Agents SDK"]
        PydanticAI["Pydantic AI"]
        GoogleADK["Google ADK"]
    end
    
    subgraph "External_APIs" ["🔌 External APIs & Tools"]
        GitHub["GitHub API"]
        Exa["Exa Search"]
        Tavily["Tavily Search"]
        Firecrawl["Firecrawl"]
        BrightData["Bright Data"]
        Resend["Resend Email"]
        CalCom["Cal.com"]
    end
    
    subgraph "UI_Frameworks" ["📱 UI Frameworks"]
        Streamlit["Streamlit"]
        CLI["Command Line"]
        Jupyter["Jupyter Notebooks"]
    end
    
    NebiusAI --> LLMModels
    AI_Frameworks --> NebiusAI
    External_APIs --> AI_Frameworks
    UI_Frameworks --> AI_Frameworks
```

Sources: [README.md:11-40]()

## Framework Ecosystem and Integration Patterns

### Framework Usage Distribution

The repository demonstrates integration patterns across multiple AI frameworks, each serving different use cases and complexity levels:

**Primary Frameworks:**
- **Agno**: 8+ applications including the highest-complexity systems
- **LangChain/LangGraph**: 3 applications focusing on RAG and MCP integration
- **LlamaIndex**: 3 applications for document processing and task management
- **CrewAI**: Multi-agent research systems
- **OpenAI Agents SDK**: Email integration examples

### Model Context Protocol (MCP) Integration

```mermaid
graph LR
    subgraph "MCP_Architecture" ["Model Context Protocol Architecture"]
        subgraph "MCP_Clients" ["MCP Clients"]
            AgentFrameworks["Agent Frameworks:<br/>• Agno<br/>• LangChain<br/>• Custom Clients"]
        end
        
        subgraph "MCP_Protocol" ["MCP Protocol Layer"]
            StdioClient["stdio_client"]
            ClientSession["ClientSession"]
            MCPTools["MCPTools"]
        end
        
        subgraph "MCP_Servers" ["MCP Servers"]
            GitHubServer["GitHub MCP Server<br/>(Docker Container)"]
            CouchbaseServer["Couchbase MCP Server"]
            CustomServers["Custom MCP Servers"]
        end
        
        AgentFrameworks --> MCPTools
        MCPTools --> ClientSession
        ClientSession --> StdioClient
        StdioClient --> GitHubServer
        StdioClient --> CouchbaseServer
        StdioClient --> CustomServers
    end
```

**MCP Implementation Example:**
The GitHub MCP agent demonstrates the protocol integration pattern using `MCPTools` from Agno framework:

```python
# MCP initialization pattern
mcp_tools = MCPTools(session=session)
await mcp_tools.initialize()

# Agent configuration with MCP tools
agent = Agent(
    tools=[mcp_tools],
    model=Nebius(id="Qwen/Qwen3-30B-A3B")
)
```

Sources: [mcp_ai_agents/github_mcp_agent/main.py:114-146]()

## Development Environment and Setup

### Prerequisites and Installation

**System Requirements:**
- Python 3.10 or higher
- Git version control
- pip package manager
- Docker (for MCP server containers)

**Standard Setup Pattern:**
1. Repository cloning: `git clone https://github.com/Arindam200/awesome-ai-apps.git`
2. Project navigation: `cd awesome-ai-apps/{project_directory}`
3. Dependency installation: `pip install -r requirements.txt`
4. Project-specific configuration via individual README files

**Environment Configuration:**
All applications use environment variables for API key management:
- `NEBIUS_API_KEY`: Primary LLM provider authentication
- Service-specific keys: `GITHUB_PERSONAL_ACCESS_TOKEN`, `BRIGHT_DATA_API_KEY`, etc.

Sources: [README.md:47-78]()

### Code Structure and Organization

```mermaid
graph TB
    subgraph "Repository_Structure" ["Repository File Structure"]
        RootLevel["Repository Root"]
        
        subgraph "Application_Categories" ["Application Categories"]
            AdvancedAgents["advanced_ai_agents/"]
            MCPAgents["mcp_ai_agents/"]
            RAGApps["rag_applications/"]
            SimpleAgents["simple_ai_agents/"]
            StarterTemplates["starter_ai_agents/"]
        end
        
        subgraph "Shared_Resources" ["Shared Resources"]
            Assets["assets/"]
            Documentation["README.md"]
            License["LICENSE"]
            GitIgnore[".gitignore"]
            PRTemplate[".github/pull_request_template.md"]
        end
        
        RootLevel --> Application_Categories
        RootLevel --> Shared_Resources
    end
```

**Application Structure Pattern:**
Each application follows a consistent structure:
- `main.py` or primary entry point
- `requirements.txt` for dependencies
- Individual `README.md` with setup instructions
- `.env.example` for environment variable templates

Sources: [README.md:75-77](), [.gitignore:1]()

## Integration Capabilities and External Services

### Primary Service Integrations

The repository demonstrates integration with 20+ external services and APIs, categorized by functionality:

**Data Sources:**
- GitHub API for repository analysis
- LinkedIn profiles for professional data
- Y Combinator job listings
- HackerNews for tech content
- Financial data via YFinance

**AI-Enhanced Services:**
- Exa and Tavily for AI-powered search
- Firecrawl for intelligent web scraping
- Bright Data for advanced data extraction

**Communication & Productivity:**
- Resend API for email automation
- Cal.com for calendar management
- Newsletter generation systems

### Authentication and Security

All applications implement secure authentication patterns:
- API key management via environment variables
- Token-based authentication for external services
- Secure credential handling in Streamlit interfaces

Example authentication pattern from GitHub MCP agent:
```python
# Secure API key handling
if api_key:
    os.environ["NEBIUS_API_KEY"] = api_key
    
github_token = st.text_input("GitHub Token", type="password")
if github_token:
    os.environ["GITHUB_PERSONAL_ACCESS_TOKEN"] = github_token
```

Sources: [mcp_ai_agents/github_mcp_agent/main.py:44-55]()

## Learning Resources and Community

### Educational Content

The repository provides comprehensive learning materials:

**Video Tutorials:**
- Build with MCP playlist
- Build AI Agents tutorials  
- AI Agents, MCP and more comprehensive series

**Documentation Structure:**
- Individual project READMEs with detailed setup instructions
- Contribution guidelines for community participation
- Pull request templates for standardized contributions

**Community Engagement:**
The repository welcomes contributions through:
- Pull request submissions with new AI application examples
- Detailed documentation requirements
- Best practices sharing
- Experience documentation

Sources: [README.md:41-87]()

---

# Page: Advanced AI Agents

# Advanced AI Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advance_ai_agents/candidate_analyser/README.md](advance_ai_agents/candidate_analyser/README.md)
- [advance_ai_agents/candidate_analyser/hiring_prompts.yaml](advance_ai_agents/candidate_analyser/hiring_prompts.yaml)
- [advance_ai_agents/candidate_analyser/main.py](advance_ai_agents/candidate_analyser/main.py)
- [advance_ai_agents/candidate_analyser/requirements.txt](advance_ai_agents/candidate_analyser/requirements.txt)
- [advance_ai_agents/job_finder_agent/app.py](advance_ai_agents/job_finder_agent/app.py)
- [advance_ai_agents/job_finder_agent/job_agents.py](advance_ai_agents/job_finder_agent/job_agents.py)
- [advance_ai_agents/job_finder_agent/mcp_server.py](advance_ai_agents/job_finder_agent/mcp_server.py)

</details>



This document covers the most sophisticated and feature-rich AI agent applications in the awesome-ai-apps repository. These systems demonstrate complex multi-agent architectures, external API integrations, and advanced reasoning capabilities that go beyond simple AI interactions.

The advanced AI agents represent the highest-complexity implementations in the repository, featuring multi-tool integration, sophisticated prompt engineering, and production-ready user interfaces. For simpler agent examples and framework demonstrations, see [Simple AI Agents and Framework Examples](#5). For MCP-specific implementations, see [Model Context Protocol (MCP) Agents](#3).

## System Architecture Overview

The advanced AI agents implement sophisticated architectures combining multiple AI frameworks, external APIs, and specialized tools for complex analysis tasks.

```mermaid
graph TB
    subgraph "Candidate Analyser System"
        CandMain["main.py<br/>Streamlit UI"]
        CandAgent["Agent<br/>StrictCandidateEvaluator"]
        CandPrompts["hiring_prompts.yaml<br/>Multi/Single Analysis"]
        
        CandMain --> CandAgent
        CandPrompts --> CandAgent
    end
    
    subgraph "Job Finder Agent System"  
        JobApp["app.py<br/>Streamlit UI"]
        JobAgents["job_agents.py<br/>Agent Chain"]
        MCPServer["mcp_server.py<br/>MCPServerStdio"]
        
        JobApp --> JobAgents
        JobAgents --> MCPServer
    end
    
    subgraph "AI Models & APIs"
        Nebius["Nebius API<br/>DeepSeek Model"]
        GitHub["GitHub API"]
        Exa["Exa Search API"]
        BrightData["Bright Data MCP<br/>Web Scraping"]
    end
    
    subgraph "Agno Framework Tools"
        GithubTools["GithubTools"]
        ExaTools["ExaTools"] 
        ThinkingTools["ThinkingTools"]
        ReasoningTools["ReasoningTools"]
    end
    
    CandAgent --> Nebius
    CandAgent --> GithubTools
    CandAgent --> ExaTools
    CandAgent --> ThinkingTools
    CandAgent --> ReasoningTools
    
    JobAgents --> Nebius
    MCPServer --> BrightData
    
    GithubTools --> GitHub
    ExaTools --> Exa
```

Sources: [advance_ai_agents/candidate_analyser/main.py:1-192](), [advance_ai_agents/job_finder_agent/app.py:1-99](), [advance_ai_agents/job_finder_agent/job_agents.py:1-296](), [advance_ai_agents/job_finder_agent/mcp_server.py:1-44]()

## Candidate Analyser System

The Candidate Analyser System (`Candilyzer`) is the highest-importance advanced AI agent, implementing forensic-level technical candidate evaluation using GitHub and LinkedIn data analysis.

### Core Architecture

```mermaid
graph TB
    subgraph "Streamlit Application"
        MainApp["main.py<br/>StreamlitApp"]
        MultiForm["multi_candidate_form"]
        SingleForm["single_candidate_form"]
        
        MainApp --> MultiForm
        MainApp --> SingleForm
    end
    
    subgraph "Agent Configuration"
        YAMLPrompts["hiring_prompts.yaml"]
        MultiDesc["description_for_multi_candidates"]
        MultiInst["instructions_for_multi_candidates"] 
        SingleDesc["description_for_single_candidate"]
        SingleInst["instructions_for_single_candidate"]
        
        YAMLPrompts --> MultiDesc
        YAMLPrompts --> MultiInst
        YAMLPrompts --> SingleDesc  
        YAMLPrompts --> SingleInst
    end
    
    subgraph "Agno Agent Framework"
        Agent["Agent<br/>StrictCandidateEvaluator"]
        NebiusModel["Nebius<br/>DeepSeek Model"]
        
        Agent --> NebiusModel
    end
    
    subgraph "Specialized Tools"
        ThinkingTool["ThinkingTools<br/>think=True"]
        GitHubTool["GithubTools<br/>access_token"]
        ExaTool["ExaTools<br/>LinkedIn Domain"]
        ReasonTool["ReasoningTools<br/>add_instructions=True"]
    end
    
    MultiForm --> Agent
    SingleForm --> Agent
    MultiDesc --> Agent
    MultiInst --> Agent
    SingleDesc --> Agent
    SingleInst --> Agent
    
    Agent --> ThinkingTool
    Agent --> GitHubTool
    Agent --> ExaTool
    Agent --> ReasonTool
```

Sources: [advance_ai_agents/candidate_analyser/main.py:67-103](), [advance_ai_agents/candidate_analyser/main.py:118-161](), [advance_ai_agents/candidate_analyser/hiring_prompts.yaml:1-156]()

### Agent Instantiation and Tool Configuration

The system creates specialized `Agent` instances with different configurations for multi-candidate and single-candidate analysis:

**Multi-Candidate Agent Configuration:**
- Name: `StrictCandidateEvaluator`
- Tools: `ThinkingTools(think=True)`, `GithubTools(access_token)`, `ExaTools(include_domains=["github.com"])`, `ReasoningTools(add_instructions=True)`
- Prompts: Loaded from `description_for_multi_candidates` and `instructions_for_multi_candidates` [advance_ai_agents/candidate_analyser/main.py:87-103]()

**Single-Candidate Agent Configuration:**  
- Name: `Candilyzer`
- Tools: `ThinkingTools(add_instructions=True)`, `GithubTools(access_token)`, `ExaTools(include_domains=["linkedin.com", "github.com"], text_length_limit=2000)`, `ReasoningTools(add_instructions=True)`
- Features: `markdown=True`, `show_tool_calls=True`, `add_datetime_to_instructions=True` [advance_ai_agents/candidate_analyser/main.py:138-161]()

### Evaluation Workflow

```mermaid
flowchart TD
    Input["User Input<br/>GitHub usernames + Job role"]
    FormValidation["Form Validation<br/>API keys + inputs"]
    AgentCreation["Agent Creation<br/>Nebius + Tools"]
    
    QueryExecution["agent.run(query, stream=True)"]
    StreamProcessing["Stream Processing<br/>chunk.content"]
    OutputRendering["Markdown Rendering<br/>st.markdown()"]
    ScoreExtraction["Score Extraction<br/>regex: ([1-9]?\\d|100)/100"]
    
    Input --> FormValidation
    FormValidation --> AgentCreation
    AgentCreation --> QueryExecution
    QueryExecution --> StreamProcessing
    StreamProcessing --> OutputRendering
    OutputRendering --> ScoreExtraction
```

Sources: [advance_ai_agents/candidate_analyser/main.py:105-116](), [advance_ai_agents/candidate_analyser/main.py:169-185]()

### YAML-Based Prompt Engineering

The system uses sophisticated YAML-based prompt configuration for different analysis modes:

| Configuration Key | Purpose | Usage |
|------------------|---------|--------|
| `description_for_multi_candidates` | Agent persona for multi-candidate analysis | Forensic-grade technical hiring agent |
| `instructions_for_multi_candidates` | Detailed evaluation criteria | Repository audit, activity analysis, code review |
| `description_for_single_candidate` | Agent persona for single-candidate analysis | Ruthless technical hiring evaluator |
| `instructions_for_single_candidate` | Scoring rubric and validation framework | GitHub (45pts), LinkedIn (30pts), Resume (25pts) |

Sources: [advance_ai_agents/candidate_analyser/hiring_prompts.yaml:1-156](), [advance_ai_agents/candidate_analyser/main.py:26-42]()

## Job Finder Agent System

The Job Finder Agent implements a sophisticated multi-agent pipeline for LinkedIn profile analysis and Y Combinator job matching using the Model Context Protocol (MCP) for web scraping integration.

### Multi-Agent Pipeline Architecture

```mermaid
graph TD
    StreamlitUI["app.py<br/>Streamlit Interface"]
    RunAnalysis["run_analysis()<br/>job_agents.py"]
    
    subgraph "Agent Chain Pipeline"
        LinkedInAgent["LinkedIn Profile Analyzer<br/>Agent"]
        JobSuggestionsAgent["Job Suggestions<br/>Agent"] 
        URLGeneratorAgent["URL Generator<br/>Agent"]
        JobSearchAgent["Job Finder<br/>Agent"]
        URLParserAgent["URL Parser<br/>Agent"]
        SummaryAgent["Summary Agent<br/>Agent"]
    end
    
    subgraph "MCP Integration"
        MCPServerStdio["MCPServerStdio<br/>mcp_server.py"]
        BrightDataMCP["@brightdata/mcp<br/>npx command"]
    end
    
    subgraph "Data Sources"
        LinkedIn["LinkedIn Profiles"]
        YCombinator["Y Combinator Jobs<br/>ycombinator.com/jobs"]
        WorkAtStartup["workatastartup.com/jobs<br/>Direct URLs"]
    end
    
    StreamlitUI --> RunAnalysis
    RunAnalysis --> LinkedInAgent
    LinkedInAgent --> JobSuggestionsAgent
    JobSuggestionsAgent --> URLGeneratorAgent
    URLGeneratorAgent --> JobSearchAgent
    JobSearchAgent --> URLParserAgent
    URLParserAgent --> SummaryAgent
    
    LinkedInAgent --> MCPServerStdio
    JobSearchAgent --> MCPServerStdio
    MCPServerStdio --> BrightDataMCP
    
    BrightDataMCP --> LinkedIn
    BrightDataMCP --> YCombinator
    URLParserAgent --> WorkAtStartup
```

Sources: [advance_ai_agents/job_finder_agent/job_agents.py:15-296](), [advance_ai_agents/job_finder_agent/mcp_server.py:9-36](), [advance_ai_agents/job_finder_agent/app.py:29-42]()

### MCP Server Integration

The system initializes an MCP server for Bright Data web scraping integration:

**MCP Server Configuration:**
- Protocol: `MCPServerStdio` with `cache_tools_list=False`
- Command: `npx -y @brightdata/mcp`
- Environment: `API_TOKEN`, `WEB_UNLOCKER_ZONE`, `BROWSER_AUTH`
- Timeout: 10 seconds for initialization [advance_ai_agents/job_finder_agent/mcp_server.py:17-32]()

**Initialization Flow:**
```mermaid
sequenceDiagram
    participant App as "app.py"
    participant MCP as "mcp_server.py" 
    participant BrightData as "@brightdata/mcp"
    
    App->>MCP: wait_for_initialization()
    MCP->>MCP: initialize_mcp_server()
    MCP->>BrightData: npx -y @brightdata/mcp
    BrightData-->>MCP: server.__aenter__()
    MCP-->>App: server instance
    App->>App: run_analysis(server, url)
```

Sources: [advance_ai_agents/job_finder_agent/mcp_server.py:38-44](), [advance_ai_agents/job_finder_agent/app.py:29-85]()

### Agent Chain Implementation

The job finder implements six specialized agents in a sequential pipeline:

| Agent | Model | Purpose | Key Instructions |
|-------|--------|---------|------------------|
| `linkedin_agent` | `meta-llama/Llama-3.3-70B-Instruct` | Profile analysis | Extract experience, education, skills, current role |
| `job_suggestions_agent` | `meta-llama/Llama-3.3-70B-Instruct` | Domain classification | Select primary domain from 7 categories |
| `url_generator_agent` | `meta-llama/Llama-3.3-70B-Instruct` | URL mapping | Map domains to Y Combinator job URLs |
| `Job_search_agent` | `meta-llama/Llama-3.3-70B-Instruct` | Job extraction | Extract top 5 job listings with structured data |
| `url_parser_agent` | `meta-llama/Llama-3.3-70B-Instruct` | URL transformation | Convert auth URLs to direct job URLs |
| `summary_agent` | `meta-llama/Llama-3.3-70B-Instruct` | Report generation | Create comprehensive markdown career analysis |

Sources: [advance_ai_agents/job_finder_agent/job_agents.py:22-243]()

### Domain Classification and URL Mapping

The system implements structured domain classification with precise URL mapping:

**Domain Categories:**
- Software Engineering → `ycombinator.com/jobs/role/software-engineer`
- Design & UI/UX → `ycombinator.com/jobs/role/designer`  
- Product Management → `ycombinator.com/jobs/role/product-manager`
- Recruiting & HR → `ycombinator.com/jobs/role/recruiting-hr`
- Sales → `ycombinator.com/jobs/role/sales-manager`
- Science → `ycombinator.com/jobs/role/science`
- Marketing → `ycombinator.com/jobs/role/marketing`

**URL Transformation Logic:**
The `url_parser_agent` extracts `job_id` from authentication URLs and converts them to direct URLs:
- Input: `...signup_job_id=75187...`
- Output: `https://www.workatastartup.com/jobs/75187` [advance_ai_agents/job_finder_agent/job_agents.py:156-194]()

### Runner Execution Pattern

Both systems use the `Runner.run()` pattern for agent execution with different approaches:

**Candidate Analyser - Stream Processing:**
```python
stream = agent.run(query, stream=True)
for chunk in stream:
    if hasattr(chunk, "content") and isinstance(chunk.content, str):
        output += chunk.content
```

**Job Finder - Sequential Pipeline:**
```python 
linkedin_result = await Runner.run(starting_agent=linkedin_agent, input=query)
suggestions_result = await Runner.run(starting_agent=job_suggestions_agent, input=linkedin_result.final_output)
# ... continue pipeline
```

Sources: [advance_ai_agents/candidate_analyser/main.py:108-115](), [advance_ai_agents/job_finder_agent/job_agents.py:251-292]()

---

# Page: Candidate Analyser System

# Candidate Analyser System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advance_ai_agents/candidate_analyser/README.md](advance_ai_agents/candidate_analyser/README.md)
- [advance_ai_agents/candidate_analyser/hiring_prompts.yaml](advance_ai_agents/candidate_analyser/hiring_prompts.yaml)
- [advance_ai_agents/candidate_analyser/main.py](advance_ai_agents/candidate_analyser/main.py)
- [advance_ai_agents/candidate_analyser/requirements.txt](advance_ai_agents/candidate_analyser/requirements.txt)

</details>



## Purpose and Scope

The Candidate Analyser System, branded as "Candilyzer", is an AI-powered technical candidate screening application that performs forensic-level analysis of GitHub repositories and LinkedIn profiles. The system uses the Agno agent framework with Nebius AI to conduct strict, data-driven evaluations of software engineering candidates, providing scored assessments and hiring recommendations.

This document covers the system architecture, component interactions, user interface modes, and integration patterns. For information about other Agno framework implementations, see [Agno Framework Examples](#5.1). For details on other AI agent systems in the repository, see [Advanced AI Agents](#2).

## System Architecture Overview

The Candidate Analyser System implements a multi-agent architecture built on the Agno framework, integrating multiple external services for comprehensive candidate evaluation.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Streamlit Application Layer"
        UI["main.py<br/>Streamlit UI"]
        CONFIG["hiring_prompts.yaml<br/>YAML Configuration"]
    end
    
    subgraph "Agno Agent Framework"
        AGENT["Agent<br/>StrictCandidateEvaluator"]
        MODEL["Nebius<br/>DeepSeek LLM"]
    end
    
    subgraph "Tool Ecosystem"
        GITHUB["GithubTools<br/>Repository Analysis"]
        EXA["ExaTools<br/>LinkedIn Scraping"]
        THINKING["ThinkingTools<br/>Reasoning Chain"]
        REASONING["ReasoningTools<br/>Decision Logic"]
    end
    
    subgraph "External APIs"
        GITHUB_API["GitHub API<br/>Repository Data"]
        EXA_API["Exa Search API<br/>LinkedIn Profiles"]
        NEBIUS_API["Nebius AI Studio<br/>LLM Inference"]
    end
    
    UI --> AGENT
    CONFIG --> AGENT
    AGENT --> MODEL
    AGENT --> GITHUB
    AGENT --> EXA
    AGENT --> THINKING
    AGENT --> REASONING
    
    GITHUB --> GITHUB_API
    EXA --> EXA_API
    MODEL --> NEBIUS_API
```

Sources: [advance_ai_agents/candidate_analyser/main.py:1-192](), [advance_ai_agents/candidate_analyser/README.md:1-153]()

### Core Component Architecture

```mermaid
graph LR
    subgraph "Agent Configuration"
        AGENT_MULTI["Agent<br/>name: StrictCandidateEvaluator<br/>description: description_multi<br/>instructions: instructions_multi"]
        AGENT_SINGLE["Agent<br/>name: Candilyzer<br/>description: description_single<br/>instructions: instructions_single"]
    end
    
    subgraph "Model Configuration"
        NEBIUS_MODEL["Nebius<br/>id: session_state.model_id<br/>api_key: session_state.Nebius_api_key"]
    end
    
    subgraph "Tool Stack"
        TOOLS_MULTI["ThinkingTools<br/>GithubTools<br/>ExaTools<br/>ReasoningTools"]
        TOOLS_SINGLE["ThinkingTools<br/>GithubTools<br/>ExaTools<br/>ReasoningTools"]
    end
    
    AGENT_MULTI --> NEBIUS_MODEL
    AGENT_SINGLE --> NEBIUS_MODEL
    AGENT_MULTI --> TOOLS_MULTI
    AGENT_SINGLE --> TOOLS_SINGLE
```

Sources: [advance_ai_agents/candidate_analyser/main.py:87-103](), [advance_ai_agents/candidate_analyser/main.py:138-161]()

## Core Components

### Agent Implementation

The system implements two distinct `Agent` configurations for different analysis modes:

| Component | Multi-Candidate Mode | Single-Candidate Mode |
|-----------|---------------------|----------------------|
| **Agent Name** | `StrictCandidateEvaluator` | `Candilyzer` |
| **Description Source** | `description_multi` from YAML | `description_single` from YAML |
| **Instructions Source** | `instructions_multi` from YAML | `instructions_single` from YAML |
| **Tool Configuration** | Standard tool set with keyword search | Enhanced tool set with extended domains |

Sources: [advance_ai_agents/candidate_analyser/main.py:87-103](), [advance_ai_agents/candidate_analyser/main.py:138-161]()

### Tool Integration Pattern

```mermaid
graph TB
    subgraph "Tool Initialization"
        THINKING_TOOL["ThinkingTools<br/>think=True/add_instructions=True<br/>instructions='Strict GitHub candidate evaluation'"]
        GITHUB_TOOL["GithubTools<br/>access_token=github_api_key"]
        EXA_TOOL["ExaTools<br/>api_key=exa_api_key<br/>include_domains=['github.com', 'linkedin.com']<br/>type='keyword'<br/>text_length_limit=2000"]
        REASONING_TOOL["ReasoningTools<br/>add_instructions=True"]
    end
    
    subgraph "Agent Tools Array"
        TOOLS_ARRAY["tools=[<br/>ThinkingTools(),<br/>GithubTools(),<br/>ExaTools(),<br/>ReasoningTools()<br/>]"]
    end
    
    THINKING_TOOL --> TOOLS_ARRAY
    GITHUB_TOOL --> TOOLS_ARRAY
    EXA_TOOL --> TOOLS_ARRAY
    REASONING_TOOL --> TOOLS_ARRAY
```

Sources: [advance_ai_agents/candidate_analyser/main.py:96-99](), [advance_ai_agents/candidate_analyser/main.py:144-155]()

### Configuration Management

The system uses YAML-based configuration loaded through a cached function:

```mermaid
graph LR
    subgraph "Configuration Loading"
        YAML_FILE["hiring_prompts.yaml"]
        LOAD_FUNC["load_yaml()<br/>@st.cache_data<br/>yaml.safe_load()"]
        CONFIG_VARS["description_multi<br/>instructions_multi<br/>description_single<br/>instructions_single"]
    end
    
    YAML_FILE --> LOAD_FUNC
    LOAD_FUNC --> CONFIG_VARS
```

Sources: [advance_ai_agents/candidate_analyser/main.py:26-42]()

## Data Flow and Processing Pipeline

### Multi-Candidate Analysis Flow

```mermaid
sequenceDiagram
    participant User
    participant StreamlitUI as "Streamlit UI"
    participant Agent as "StrictCandidateEvaluator"
    participant Tools as "Agent Tools"
    participant APIs as "External APIs"
    
    User->>StreamlitUI: Submit usernames + job_role
    StreamlitUI->>StreamlitUI: Parse usernames.split("\n")
    StreamlitUI->>Agent: agent.run(query, stream=True)
    Note over StreamlitUI,Agent: query = f"Evaluate GitHub candidates for role '{job_role}': {', '.join(usernames)}"
    
    Agent->>Tools: Execute tool chain
    Tools->>APIs: GitHub/LinkedIn API calls
    APIs-->>Tools: Repository/Profile data
    Tools-->>Agent: Processed results
    
    Agent-->>StreamlitUI: Stream response chunks
    StreamlitUI->>StreamlitUI: Accumulate output += chunk.content
    StreamlitUI->>User: Real-time markdown display
```

Sources: [advance_ai_agents/candidate_analyser/main.py:105-116]()

### Single-Candidate Analysis Flow

```mermaid
sequenceDiagram
    participant User
    participant StreamlitUI as "Streamlit UI"
    participant Agent as "Candilyzer Agent"
    participant RegexParser as "Score Parser"
    
    User->>StreamlitUI: github_username + linkedin_url + job_role
    StreamlitUI->>StreamlitUI: Build input_text string
    Note over StreamlitUI: input_text = f"GitHub: {github_username}, Role: {job_role}"<br/>if linkedin_url: input_text += f", LinkedIn: {linkedin_url}"
    
    StreamlitUI->>Agent: agent.run(analysis_query, stream=True)
    Agent-->>StreamlitUI: Stream response chunks
    StreamlitUI->>StreamlitUI: Accumulate full_response
    
    StreamlitUI->>RegexParser: re.search(r"\b([1-9]?\d|100)/100\b", full_response)
    RegexParser-->>StreamlitUI: Extracted score
    StreamlitUI->>User: Display score + full analysis
```

Sources: [advance_ai_agents/candidate_analyser/main.py:164-185]()

## User Interface Modes

### Session State Management

The application maintains API keys and configuration in Streamlit session state:

```mermaid
graph TB
    subgraph "Session State Keys"
        NEBIUS_KEY["session_state.Nebius_api_key<br/>Type: password"]
        MODEL_ID["session_state.model_id<br/>Type: text"]
        GITHUB_KEY["session_state.github_api_key<br/>Type: password"]
        EXA_KEY["session_state.exa_api_key<br/>Type: password"]
    end
    
    subgraph "UI Components"
        SIDEBAR["st.sidebar<br/>API Key Inputs"]
        MAIN_PAGE["st.radio<br/>Page Selection"]
    end
    
    SIDEBAR --> NEBIUS_KEY
    SIDEBAR --> MODEL_ID
    SIDEBAR --> GITHUB_KEY
    SIDEBAR --> EXA_KEY
    MAIN_PAGE --> NEBIUS_KEY
    MAIN_PAGE --> MODEL_ID
    MAIN_PAGE --> GITHUB_KEY
    MAIN_PAGE --> EXA_KEY
```

Sources: [advance_ai_agents/candidate_analyser/main.py:53-65]()

### Form Validation Logic

Both analysis modes implement comprehensive validation before agent execution:

| Validation Check | Multi-Candidate | Single-Candidate |
|------------------|-----------------|------------------|
| **Input Fields** | `github_usernames` and `job_role` | `github_username` and `job_role` |
| **API Keys** | All 4 keys required | All 4 keys required |
| **Username Processing** | `usernames.split("\n")` filtering | Direct usage |
| **Error Handling** | `st.error()` for validation failures | Try-catch with specific exceptions |

Sources: [advance_ai_agents/candidate_analyser/main.py:77-86](), [advance_ai_agents/candidate_analyser/main.py:131-136]()

## Prompt Engineering Architecture

### YAML Configuration Structure

The system uses structured prompts defined in YAML format:

```mermaid
graph TB
    subgraph "YAML Prompt Structure"
        DESC_MULTI["description_for_multi_candidates<br/>Forensic-grade technical hiring agent"]
        INSTR_MULTI["instructions_for_multi_candidates<br/>7-step evaluation framework"]
        DESC_SINGLE["description_for_single_candidate<br/>Elite technical hiring evaluator"]
        INSTR_SINGLE["instructions_for_single_candidate<br/>Tool usage + scoring rubric"]
    end
    
    subgraph "Agent Configuration Mapping"
        AGENT_MULTI_CONFIG["Agent(description=description_multi,<br/>instructions=instructions_multi)"]
        AGENT_SINGLE_CONFIG["Agent(description=description_single,<br/>instructions=instructions_single)"]
    end
    
    DESC_MULTI --> AGENT_MULTI_CONFIG
    INSTR_MULTI --> AGENT_MULTI_CONFIG
    DESC_SINGLE --> AGENT_SINGLE_CONFIG
    INSTR_SINGLE --> AGENT_SINGLE_CONFIG
```

Sources: [advance_ai_agents/candidate_analyser/hiring_prompts.yaml:1-156]()

### Evaluation Framework Structure

The multi-candidate evaluation follows a 7-step forensic analysis framework:

1. **Comprehensive Repository Audit** - Quality, originality, architecture assessment
2. **Engineering Activity & Contribution Recency** - 6-12 month activity analysis  
3. **In-Depth Code Review** - Readability, maintainability, technical concepts
4. **Open Source Influence & Leadership** - Community engagement metrics
5. **Technical Stack Breadth and Depth** - Role requirement alignment
6. **External Profile Verification** - LinkedIn consistency validation
7. **Scoring, Ranking & Final Recommendations** - 0-100 scoring with evidence

Sources: [advance_ai_agents/candidate_analyser/hiring_prompts.yaml:12-47]()

## Dependencies and Integration

### Python Package Requirements

The system has minimal external dependencies focused on core functionality:

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `streamlit` | `>=1.45.0,<2.0.0` | Web UI framework |
| `openai` | `>=1.57.1,<2.0.0` | AI model integration |
| `pandas` | `>=2.2.3,<3.0.0` | Data manipulation |
| `groq` | `>=0.13.0,<1.0.0` | Alternative AI provider |
| `pydantic` | `>=2.10.11,<3.0.0` | Data validation |
| `pyyaml` | `>=6.0.1,<7.0.0` | Configuration parsing |

Sources: [advance_ai_agents/candidate_analyser/requirements.txt:1-7]()

### External API Integration Points

```mermaid
graph LR
    subgraph "API Requirements"
        NEBIUS_STUDIO["Nebius AI Studio<br/>studio.nebius.com<br/>LLM Inference"]
        GITHUB_TOKEN["GitHub API<br/>github.com/settings/tokens<br/>Repository Access"]
        EXA_SEARCH["Exa Search API<br/>exa.ai<br/>LinkedIn Profile Data"]
    end
    
    subgraph "Agent Tool Mapping"
        NEBIUS_MODEL["Nebius(api_key=...)"]
        GITHUB_TOOLS["GithubTools(access_token=...)"]
        EXA_TOOLS["ExaTools(api_key=...)"]
    end
    
    NEBIUS_STUDIO --> NEBIUS_MODEL
    GITHUB_TOKEN --> GITHUB_TOOLS  
    EXA_SEARCH --> EXA_TOOLS
```

Sources: [advance_ai_agents/candidate_analyser/README.md:76-81]()

---

# Page: Job Finder Agent

# Job Finder Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advance_ai_agents/job_finder_agent/README.md](advance_ai_agents/job_finder_agent/README.md)
- [advance_ai_agents/job_finder_agent/app.py](advance_ai_agents/job_finder_agent/app.py)
- [advance_ai_agents/job_finder_agent/assets/job-search-agent.gif](advance_ai_agents/job_finder_agent/assets/job-search-agent.gif)
- [advance_ai_agents/job_finder_agent/job_agents.py](advance_ai_agents/job_finder_agent/job_agents.py)
- [advance_ai_agents/job_finder_agent/mcp_server.py](advance_ai_agents/job_finder_agent/mcp_server.py)

</details>



## Purpose and Scope

The Job Finder Agent is an AI-powered job search system that analyzes LinkedIn profiles and matches users with relevant job opportunities from Y Combinator's job board. This system demonstrates a multi-agent AI pipeline that combines web scraping, natural language processing, and intelligent job matching capabilities.

The system uses Bright Data for web scraping LinkedIn profiles and job listings, Nebius AI Studio for AI model inference, and provides a Streamlit-based web interface for user interaction. For information about other advanced AI agent systems, see [Candidate Analyser System](#2.1).

## System Architecture Overview

The Job Finder Agent implements a multi-agent architecture where specialized AI agents work in sequence to transform a LinkedIn profile URL into personalized job recommendations.

```mermaid
graph TB
    subgraph "External Services"
        LD["LinkedIn Profiles"]
        YC["Y Combinator Job Board"]
        BD["Bright Data MCP Server"]
        NAI["Nebius AI Studio"]
    end
    
    subgraph "Job Finder Agent System"
        WEB["Streamlit Web Interface<br/>app.py"]
        MCP["MCP Server Manager<br/>mcp_server.py"]
        
        subgraph "AI Agent Pipeline"
            LA["LinkedIn Profile Analyzer<br/>linkedin_agent"]
            JSA["Job Suggestions Agent<br/>job_suggestions_agent"]
            UGA["URL Generator Agent<br/>url_generator_agent"]
            JFA["Job Finder Agent<br/>Job_search_agent"]
            UPA["URL Parser Agent<br/>url_parser_agent"]
            SA["Summary Agent<br/>summary_agent"]
        end
    end
    
    WEB --> MCP
    MCP --> BD
    LA --> BD
    JFA --> BD
    LA --> NAI
    JSA --> NAI
    UGA --> NAI
    JFA --> NAI
    UPA --> NAI
    SA --> NAI
    
    LA --> JSA
    JSA --> UGA
    UGA --> JFA
    JFA --> UPA
    UPA --> SA
    
    BD --> LD
    BD --> YC
```

Sources: [advance_ai_agents/job_finder_agent/README.md:41-51](), [advance_ai_agents/job_finder_agent/job_agents.py:1-296](), [advance_ai_agents/job_finder_agent/app.py:1-99]()

## Agent Pipeline Workflow

The system processes LinkedIn profiles through a six-stage agent pipeline, where each agent performs a specific transformation step.

```mermaid
sequenceDiagram
    participant User
    participant app.py
    participant linkedin_agent
    participant job_suggestions_agent
    participant url_generator_agent
    participant Job_search_agent
    participant url_parser_agent
    participant summary_agent
    participant MCP as "Bright Data MCP"
    
    User->>app.py: "LinkedIn URL + API Key"
    app.py->>linkedin_agent: "Analyze LinkedIn profile"
    linkedin_agent->>MCP: "Fetch profile data"
    MCP-->>linkedin_agent: "Profile HTML content"
    linkedin_agent-->>job_suggestions_agent: "Profile analysis"
    
    job_suggestions_agent-->>url_generator_agent: "Domain classification JSON"
    url_generator_agent-->>Job_search_agent: "Y Combinator URL"
    Job_search_agent->>MCP: "Fetch job listings"
    MCP-->>Job_search_agent: "Job listings HTML"
    Job_search_agent-->>url_parser_agent: "Raw job matches"
    
    url_parser_agent-->>summary_agent: "Parsed job URLs"
    summary_agent-->>app.py: "Final markdown report"
    app.py-->>User: "Career analysis + job matches"
```

Sources: [advance_ai_agents/job_finder_agent/job_agents.py:245-296](), [advance_ai_agents/job_finder_agent/app.py:29-42]()

## Core Components

### LinkedIn Profile Analyzer Agent

The `linkedin_agent` extracts comprehensive professional information from LinkedIn profiles using Bright Data's web scraping capabilities.

| Component | Details |
|-----------|---------|
| **Agent Name** | `LinkedIn Profile Analyzer` |
| **Model** | `meta-llama/Llama-3.3-70B-Instruct` |
| **MCP Integration** | Uses Bright Data MCP server for profile scraping |
| **Analysis Focus** | Professional experience, education, skills, industry reputation |

The agent follows strict guidelines to avoid fabricating information and only reports data actually present in the LinkedIn profile.

Sources: [advance_ai_agents/job_finder_agent/job_agents.py:22-44]()

### Job Domain Classification Agent

The `job_suggestions_agent` classifies LinkedIn profiles into one of seven professional domains using structured JSON output.

**Supported Domains:**
- Software Engineering
- Design & UI/UX  
- Product Management
- Recruiting & HR
- Sales
- Science
- Marketing

The agent returns a JSON response with `selected_domain`, `confidence_score`, and `selection_reason` fields.

Sources: [advance_ai_agents/job_finder_agent/job_agents.py:46-76]()

### URL Generator Agent

The `url_generator_agent` maps classified domains to specific Y Combinator job board URLs.

**Domain to URL Mapping:**
```
Software Engineering → ycombinator.com/jobs/role/software-engineer
Design & UI/UX → ycombinator.com/jobs/role/designer
Product Management → ycombinator.com/jobs/role/product-manager
Recruiting & HR → ycombinator.com/jobs/role/recruiting-hr
Sales → ycombinator.com/jobs/role/sales-manager
Science → ycombinator.com/jobs/role/science
Marketing → ycombinator.com/jobs/role/marketing
```

Sources: [advance_ai_agents/job_finder_agent/job_agents.py:78-113]()

### Job Finder Agent

The `Job_search_agent` scrapes Y Combinator job listings and extracts structured job information.

**Extracted Fields:**
- Company name
- Job title  
- Job type (Full-time/Part-time/Contract)
- Location (including remote status)
- Apply URL

The agent limits results to the first 5 most relevant job listings and uses Bright Data MCP for web scraping.

Sources: [advance_ai_agents/job_finder_agent/job_agents.py:115-154]()

### URL Parser Agent

The `url_parser_agent` transforms Y Combinator authentication URLs into direct job application URLs by extracting job IDs and creating direct links.

**URL Transformation:**
```
Input:  https://www.ycombinator.com/signup?job_id=75187&...
Output: https://www.workatastartup.com/jobs/75187
```

Sources: [advance_ai_agents/job_finder_agent/job_agents.py:156-194]()

### Summary Agent

The `summary_agent` generates comprehensive career analysis reports in markdown format, combining all previous agent outputs into a structured professional summary.

**Report Structure:**
- Profile Summary
- Top Skills
- Suggested Roles
- Current Job Matches
- Skills to Develop
- Career Development Suggestions

Sources: [advance_ai_agents/job_finder_agent/job_agents.py:196-243]()

## MCP Server Integration

The system uses the Model Context Protocol (MCP) to integrate with Bright Data's web scraping infrastructure.

```mermaid
graph LR
    subgraph "MCP Server Management"
        INIT["initialize_mcp_server()"]
        WAIT["wait_for_initialization()"]
        GET["get_mcp_server()"]
    end
    
    subgraph "MCP Configuration"
        CMD["npx -y @brightdata/mcp"]
        ENV["Environment Variables"]
        CACHE["cache_tools_list=False"]
    end
    
    subgraph "Bright Data Integration"
        API["API_TOKEN"]
        ZONE["WEB_UNLOCKER_ZONE"]
        AUTH["BROWSER_AUTH"]
    end
    
    INIT --> CMD
    INIT --> ENV
    INIT --> CACHE
    ENV --> API
    ENV --> ZONE
    ENV --> AUTH
```

**MCP Server Configuration:**
- **Command**: `npx -y @brightdata/mcp`
- **Environment Variables**: `API_TOKEN`, `WEB_UNLOCKER_ZONE`, `BROWSER_AUTH`
- **Timeout**: 10 seconds for initialization
- **Cache**: Disabled for real-time data

Sources: [advance_ai_agents/job_finder_agent/mcp_server.py:9-44]()

## Web Interface Implementation

The Streamlit application provides a user-friendly interface for the job finder system with real-time processing and error handling.

### Key Interface Components

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| **API Key Input** | `st.text_input(type="password")` | Secure Nebius API key entry |
| **LinkedIn URL Input** | `st.text_input()` | Profile URL submission |
| **Analysis Button** | `st.button(disabled=is_analyzing)` | Trigger analysis with state management |
| **Progress Indicator** | `st.spinner()` | Real-time processing feedback |
| **Results Display** | `st.markdown()` | Formatted analysis output |

### Asynchronous Processing

The application uses `nest_asyncio` and custom event loops to handle the asynchronous agent pipeline within Streamlit's synchronous environment.

```python
# Key async processing pattern
loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)
try:
    loop.run_until_complete(analyze_profile(linkedin_url))
finally:
    loop.close()
```

Sources: [advance_ai_agents/job_finder_agent/app.py:16-97]()

## Data Flow Architecture

The system processes data through multiple transformation stages, maintaining data integrity and error handling throughout the pipeline.

```mermaid
flowchart TD
    INPUT["LinkedIn Profile URL"]
    
    subgraph "Stage 1: Profile Extraction"
        SCRAPE["Web Scraping via MCP"]
        PROFILE["LinkedIn Profile Data"]
    end
    
    subgraph "Stage 2: Domain Classification"
        CLASSIFY["AI Domain Analysis"]
        DOMAIN["Domain JSON Response"]
    end
    
    subgraph "Stage 3: Job Matching"
        URLGEN["Y Combinator URL Generation"]
        JOBSCRAPE["Job Listings Extraction"]
        JOBS["Raw Job Data"]
    end
    
    subgraph "Stage 4: URL Processing"
        URLPARSE["Authentication URL Parsing"]
        DIRECT["Direct Job URLs"]
    end
    
    subgraph "Stage 5: Report Generation"
        SUMMARY["Comprehensive Analysis"]
        REPORT["Markdown Career Report"]
    end
    
    INPUT --> SCRAPE
    SCRAPE --> PROFILE
    PROFILE --> CLASSIFY
    CLASSIFY --> DOMAIN
    DOMAIN --> URLGEN
    URLGEN --> JOBSCRAPE
    JOBSCRAPE --> JOBS
    JOBS --> URLPARSE
    URLPARSE --> DIRECT
    DIRECT --> SUMMARY
    SUMMARY --> REPORT
```

**Data Transformation Steps:**
1. **LinkedIn URL** → **Profile HTML** (via Bright Data MCP)
2. **Profile HTML** → **Structured Analysis** (via LinkedIn Agent)
3. **Structured Analysis** → **Domain Classification JSON** (via Job Suggestions Agent)
4. **Domain JSON** → **Y Combinator URL** (via URL Generator Agent)
5. **Y Combinator URL** → **Job Listings HTML** (via Job Finder Agent + MCP)
6. **Job Listings** → **Direct Application URLs** (via URL Parser Agent)
7. **All Data** → **Formatted Career Report** (via Summary Agent)

Sources: [advance_ai_agents/job_finder_agent/job_agents.py:245-296]()

## Technical Implementation Details

### Environment Configuration

The system requires three environment variables for external service integration:

| Variable | Service | Purpose |
|----------|---------|---------|
| `NEBIUS_API_KEY` | Nebius AI Studio | LLM model access |
| `BRIGHT_DATA_API_KEY` | Bright Data | Web scraping authentication |
| `BROWSER_AUTH` | Bright Data | Browser-based scraping credentials |

### Model Configuration

All agents use the same LLM configuration:
- **Model**: `meta-llama/Llama-3.3-70B-Instruct`
- **Provider**: Nebius AI Studio
- **Base URL**: `https://api.studio.nebius.ai/v1`
- **Client**: `AsyncOpenAI`

### Error Handling

The system implements comprehensive error handling at multiple levels:
- **MCP Server**: 10-second initialization timeout with fallback
- **Agent Pipeline**: Exception catching with detailed logging
- **Web Interface**: User-friendly error messages and state management
- **Async Processing**: Proper event loop cleanup

Sources: [advance_ai_agents/job_finder_agent/job_agents.py:15-21](), [advance_ai_agents/job_finder_agent/mcp_server.py:34-36](), [advance_ai_agents/job_finder_agent/app.py:37-42]()

---

# Page: Model Context Protocol (MCP) Agents

# Model Context Protocol (MCP) Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mcp_ai_agents/github_mcp_agent/main.py](mcp_ai_agents/github_mcp_agent/main.py)
- [mcp_ai_agents/langchain_langgraph_mcp_agent/README.md](mcp_ai_agents/langchain_langgraph_mcp_agent/README.md)

</details>



This section covers the Model Context Protocol (MCP) based agents that provide standardized communication between AI systems and external data sources. MCP agents in this repository demonstrate how to build AI applications that can seamlessly interact with various external systems through a unified protocol interface.

For advanced AI agent implementations using other frameworks, see [Advanced AI Agents](#2). For RAG-based document processing applications, see [RAG Applications](#4).

## Purpose and Architecture

The Model Context Protocol (MCP) is an open standard designed to standardize how AI assistants and applications connect to and interact with external data sources, tools, and systems. MCP serves as a universal adapter that allows AI models to seamlessly access contextual information needed for more relevant, accurate, and actionable responses.

### MCP Client-Server Architecture

```mermaid
graph TB
    subgraph "MCP_CLIENT_SPACE" ["MCP Client Applications"]
        STREAMLIT_APP["GitHub MCP Agent<br/>(Streamlit + Agno)"]
        LANGCHAIN_APP["LangChain ReAct Agent<br/>(Jupyter Notebook)"]
        CLIENT_SESSION["mcp.ClientSession"]
        STDIO_CLIENT["mcp.client.stdio.stdio_client"]
    end
    
    subgraph "MCP_PROTOCOL" ["MCP Protocol Layer"]
        STDIO_PARAMS["StdioServerParameters"]
        MCP_TOOLS["agno.tools.mcp.MCPTools"]
        PROTOCOL_STANDARD["Model Context Protocol<br/>Standard Interface"]
    end
    
    subgraph "MCP_SERVER_SPACE" ["MCP Server Implementations"]
        GITHUB_SERVER["ghcr.io/github/github-mcp-server<br/>(Docker Container)"]
        COUCHBASE_SERVER["mcp-server-couchbase<br/>(Database Integration)"]
    end
    
    subgraph "EXTERNAL_SERVICES" ["External Data Sources"]
        GITHUB_API["GitHub API<br/>(Repositories, Issues, PRs)"]
        COUCHBASE_DB["Couchbase Database<br/>(Vector Storage)"]
    end
    
    STREAMLIT_APP --> CLIENT_SESSION
    LANGCHAIN_APP --> CLIENT_SESSION
    CLIENT_SESSION --> STDIO_CLIENT
    STDIO_CLIENT --> STDIO_PARAMS
    MCP_TOOLS --> CLIENT_SESSION
    STDIO_PARAMS --> PROTOCOL_STANDARD
    
    PROTOCOL_STANDARD --> GITHUB_SERVER
    PROTOCOL_STANDARD --> COUCHBASE_SERVER
    
    GITHUB_SERVER --> GITHUB_API
    COUCHBASE_SERVER --> COUCHBASE_DB
```

**Sources:** [mcp_ai_agents/github_mcp_agent/main.py:1-189](), [mcp_ai_agents/langchain_langgraph_mcp_agent/README.md:1-22]()

### Core MCP Components

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **MCP Client** | AI application requesting data/tools | `agno.Agent` with `MCPTools`, LangChain ReAct agents |
| **MCP Server** | Exposes external systems via MCP | Docker containers, standalone processes |
| **Protocol Interface** | Standardized communication layer | `mcp.ClientSession`, `stdio_client` |
| **Server Parameters** | Configuration for server connection | `StdioServerParameters` with command args |

## Technical Implementation Pattern

### MCP Connection Flow

```mermaid
sequenceDiagram
    participant USER as "User Interface<br/>(Streamlit/Jupyter)"
    participant AGENT as "Agent<br/>(Agno/LangChain)"
    participant MCP_TOOLS as "MCPTools"
    participant CLIENT_SESSION as "ClientSession"
    participant MCP_SERVER as "MCP Server<br/>(Docker/Process)"
    participant EXTERNAL_API as "External System<br/>(GitHub/Couchbase)"
    
    USER->>AGENT: "Query about repository"
    AGENT->>MCP_TOOLS: "initialize()"
    MCP_TOOLS->>CLIENT_SESSION: "create session"
    CLIENT_SESSION->>MCP_SERVER: "establish connection"
    MCP_SERVER->>EXTERNAL_API: "authenticate & connect"
    
    AGENT->>MCP_TOOLS: "tool_call(parameters)"
    MCP_TOOLS->>CLIENT_SESSION: "request data"
    CLIENT_SESSION->>MCP_SERVER: "execute MCP command"
    MCP_SERVER->>EXTERNAL_API: "API call"
    EXTERNAL_API-->>MCP_SERVER: "response data"
    MCP_SERVER-->>CLIENT_SESSION: "MCP response"
    CLIENT_SESSION-->>MCP_TOOLS: "structured data"
    MCP_TOOLS-->>AGENT: "tool result"
    AGENT-->>USER: "formatted response"
```

**Sources:** [mcp_ai_agents/github_mcp_agent/main.py:85-167](), [mcp_ai_agents/langchain_langgraph_mcp_agent/README.md:19-22]()

### Server Configuration Pattern

The MCP agents use `StdioServerParameters` to configure external server connections:

```python
server_params = StdioServerParameters(
    command="docker",
    args=[
        "run", "-i", "--rm", "-e", "GITHUB_PERSONAL_ACCESS_TOKEN",
        "ghcr.io/github/github-mcp-server"
    ],
    env={"GITHUB_PERSONAL_ACCESS_TOKEN": os.getenv("GITHUB_PERSONAL_ACCESS_TOKEN")}
)
```

**Sources:** [mcp_ai_agents/github_mcp_agent/main.py:93-106]()

## MCP Agent Implementations

### GitHub MCP Agent Architecture

```mermaid
graph TB
    subgraph "UI_LAYER" ["Streamlit Interface"]
        REPO_INPUT["Repository Input<br/>(owner/repo format)"]
        QUERY_TYPE["Query Type Selector<br/>(Info, Issues, PRs, Custom)"]
        API_KEY_INPUT["Nebius API Key Input"]
        GITHUB_TOKEN["GitHub Token Input"]
    end
    
    subgraph "AGENT_LAYER" ["Agno Agent Framework"]
        NEBIUS_MODEL["Nebius Model<br/>(Qwen/Qwen3-30B-A3B)"]
        AGENT_INSTRUCTIONS["Agent Instructions<br/>(GitHub Assistant Behavior)"]
        MCP_TOOLS_AGNO["agno.tools.mcp.MCPTools"]
    end
    
    subgraph "MCP_LAYER" ["MCP Protocol Implementation"]
        STDIO_CLIENT_GITHUB["stdio_client connection"]
        CLIENT_SESSION_GITHUB["ClientSession management"]
        DOCKER_SERVER["Docker MCP Server<br/>(ghcr.io/github/github-mcp-server)"]
    end
    
    subgraph "GITHUB_SERVICES" ["GitHub Integration"]
        GITHUB_API_ENDPOINT["GitHub API"]
        REPO_DATA["Repository Data"]
        ISSUES_DATA["Issues & PRs"]
        ACTIVITY_DATA["Repository Activity"]
    end
    
    REPO_INPUT --> AGENT_LAYER
    QUERY_TYPE --> AGENT_LAYER
    API_KEY_INPUT --> NEBIUS_MODEL
    GITHUB_TOKEN --> DOCKER_SERVER
    
    NEBIUS_MODEL --> MCP_TOOLS_AGNO
    MCP_TOOLS_AGNO --> STDIO_CLIENT_GITHUB
    STDIO_CLIENT_GITHUB --> CLIENT_SESSION_GITHUB
    CLIENT_SESSION_GITHUB --> DOCKER_SERVER
    
    DOCKER_SERVER --> GITHUB_API_ENDPOINT
    GITHUB_API_ENDPOINT --> REPO_DATA
    GITHUB_API_ENDPOINT --> ISSUES_DATA
    GITHUB_API_ENDPOINT --> ACTIVITY_DATA
```

**Sources:** [mcp_ai_agents/github_mcp_agent/main.py:16-83](), [mcp_ai_agents/github_mcp_agent/main.py:119-147]()

### LangChain MCP Integration Pattern

The LangChain implementation demonstrates MCP integration with database systems through ReAct agents:

```mermaid
graph LR
    subgraph "LANGCHAIN_STACK" ["LangChain Framework"]
        REACT_AGENT["ReAct Agent<br/>(Reasoning & Acting)"]
        LANGGRAPH["LangGraph<br/>(Agent Orchestration)"]
        LANGCHAIN_TOOLS["LangChain Tool Interface"]
    end
    
    subgraph "MCP_INTEGRATION" ["MCP Database Integration"]
        MCP_CLIENT_LC["MCP Client"]
        COUCHBASE_MCP["mcp-server-couchbase"]
        DATABASE_TOOLS["Database Operation Tools"]
    end
    
    subgraph "COUCHBASE_LAYER" ["Couchbase Database"]
        VECTOR_STORAGE["Vector Storage"]
        DOCUMENT_STORE["Document Store"]
        QUERY_ENGINE["N1QL Query Engine"]
    end
    
    REACT_AGENT --> LANGCHAIN_TOOLS
    LANGCHAIN_TOOLS --> MCP_CLIENT_LC
    MCP_CLIENT_LC --> COUCHBASE_MCP
    COUCHBASE_MCP --> DATABASE_TOOLS
    
    DATABASE_TOOLS --> VECTOR_STORAGE
    DATABASE_TOOLS --> DOCUMENT_STORE
    DATABASE_TOOLS --> QUERY_ENGINE
```

**Sources:** [mcp_ai_agents/langchain_langgraph_mcp_agent/README.md:1-22]()

## MCP Benefits and Design Principles

### Standardization Advantages

| Benefit | Traditional Integration | MCP Integration |
|---------|------------------------|-----------------|
| **Connection Method** | Custom API clients per service | Unified MCP client interface |
| **Authentication** | Service-specific auth patterns | Standardized MCP auth flow |
| **Data Format** | Varied response formats | Consistent MCP message structure |
| **Error Handling** | Custom error handling per API | Standardized MCP error responses |
| **Tool Discovery** | Manual tool registration | Automatic MCP tool discovery |

### Context Management Features

The MCP protocol addresses several key challenges in AI application development:

- **Limited Context Windows**: Efficient context management for LLMs
- **Secure Data Access**: Controlled exposure of enterprise data
- **Tool Interoperability**: Standardized tool interfaces across different AI frameworks
- **Action Capabilities**: Beyond data retrieval to system interactions

**Sources:** [mcp_ai_agents/langchain_langgraph_mcp_agent/README.md:9-17]()

## Error Handling and Robustness

The MCP agents implement comprehensive error handling at multiple levels:

```python
async def run_github_agent(message):
    try:
        # Server parameter setup
        server_params = StdioServerParameters(...)
        try:
            # Client connection
            async with stdio_client(server_params) as (read, write):
                try:
                    # Session management
                    async with ClientSession(read, write) as session:
                        try:
                            # MCP tools initialization
                            await mcp_tools.initialize()
                            try:
                                # Agent execution
                                response = await agent.arun(message)
                                return response.content
                            except Exception as agent_error:
                                return f"Error running agent: {str(agent_error)}"
```

**Sources:** [mcp_ai_agents/github_mcp_agent/main.py:85-167]()

This multi-level error handling ensures graceful degradation and provides clear error messages for debugging MCP connection issues, server startup problems, and agent execution failures.

---

# Page: GitHub MCP Agent

# GitHub MCP Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mcp_ai_agents/github_mcp_agent/main.py](mcp_ai_agents/github_mcp_agent/main.py)

</details>



## Purpose and Scope

The GitHub MCP Agent is a Streamlit-based application that enables natural language interaction with GitHub repositories using the Model Context Protocol (MCP). This system bridges human queries with GitHub's API through an AI agent powered by the Agno framework and Nebius AI models.

For broader MCP integration patterns, see [LangChain LangGraph MCP Integration](#3.2). For other advanced AI agents, see [Advanced AI Agents](#2).

## System Architecture

The GitHub MCP Agent operates as a multi-layered system that translates natural language queries into GitHub API calls through the MCP protocol:

### High-Level Architecture Flow

```mermaid
graph TD
    User["User Interface"] --> Streamlit["Streamlit Frontend"]
    Streamlit --> Agent["Agno Agent"]
    Agent --> MCPTools["MCPTools Session"]
    MCPTools --> Docker["Docker MCP Server"]
    Docker --> GitHub["GitHub API"]
    
    Agent --> Nebius["Nebius AI Model"]
    
    subgraph "Authentication Layer"
        GHToken["GitHub Token"]
        NebiusKey["Nebius API Key"]
    end
    
    GHToken --> Docker
    NebiusKey --> Nebius
```

Sources: [mcp_ai_agents/github_mcp_agent/main.py:1-189]()

### Component Integration

```mermaid
graph TB
    subgraph "Frontend Layer"
        main_py["main.py"]
        streamlit_ui["Streamlit UI Components"]
    end
    
    subgraph "Agent Layer" 
        agno_agent["Agent Class"]
        nebius_model["Nebius Model"]
        mcp_tools["MCPTools"]
    end
    
    subgraph "MCP Protocol Layer"
        client_session["ClientSession"]
        stdio_client["stdio_client"]
        server_params["StdioServerParameters"]
    end
    
    subgraph "External Services"
        docker_container["GitHub MCP Server Container"]
        github_api["GitHub API"]
    end
    
    main_py --> streamlit_ui
    streamlit_ui --> agno_agent
    agno_agent --> mcp_tools
    agno_agent --> nebius_model
    mcp_tools --> client_session
    client_session --> stdio_client
    stdio_client --> server_params
    server_params --> docker_container
    docker_container --> github_api
```

Sources: [mcp_ai_agents/github_mcp_agent/main.py:85-167]()

## Core Components

### Streamlit Frontend Interface

The main interface is implemented in `main.py` with several key UI components:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| Repository Input | Accepts GitHub repo in `owner/repo` format | `st.text_input` with default "Arindam200/awesome-ai-apps" |
| Query Type Selector | Predefined query templates | `st.selectbox` with ["Info", "Issues", "Pull Requests", "Repository Activity", "Custom"] |
| Authentication Sidebar | API key and token inputs | Secure text inputs with `type="password"` |
| Query Text Area | Custom query input | `st.text_area` with dynamic templates |

The frontend loads assets including the Agno logo and Nebius branding for visual consistency.

Sources: [mcp_ai_agents/github_mcp_agent/main.py:16-83]()

### Agno Agent Configuration

The core AI agent is configured with specific instructions for GitHub analysis:

```mermaid
graph LR
    agent_init["Agent Initialization"] --> tools["MCPTools Integration"]
    agent_init --> instructions["GitHub Instructions"]
    agent_init --> model["Nebius Model"]
    
    tools --> mcp_session["MCP Session"]
    instructions --> markdown_format["Markdown Output"]
    model --> qwen_model["Qwen/Qwen3-30B-A3B"]
```

The agent uses detailed instructions for handling different query types and formatting responses with tables and links.

Sources: [mcp_ai_agents/github_mcp_agent/main.py:119-147]()

### MCP Protocol Implementation

The MCP integration follows this initialization pattern:

```mermaid
sequenceDiagram
    participant Agent as "Agno Agent"
    participant MCP as "MCPTools"
    participant Docker as "Docker Container"
    participant GitHub as "GitHub API"
    
    Agent->>MCP: Initialize MCPTools(session)
    MCP->>Docker: Start GitHub MCP Server
    Docker->>GitHub: Authenticate with Token
    GitHub-->>Docker: Connection Established
    Docker-->>MCP: MCP Server Ready
    MCP-->>Agent: Tools Available
    Agent->>MCP: Execute GitHub Query
    MCP->>Docker: Forward MCP Request
    Docker->>GitHub: API Call
    GitHub-->>Docker: Response Data
    Docker-->>MCP: MCP Response
    MCP-->>Agent: Structured Data
```

Sources: [mcp_ai_agents/github_mcp_agent/main.py:93-106](), [mcp_ai_agents/github_mcp_agent/main.py:110-117]()

## Authentication and Configuration

### Environment Variables

The system requires two authentication tokens:

| Variable | Purpose | Source |
|----------|---------|--------|
| `GITHUB_PERSONAL_ACCESS_TOKEN` | GitHub API access with repo scope | User input via sidebar |
| `NEBIUS_API_KEY` | Nebius AI model authentication | User input via sidebar |

Both tokens are passed through environment variables to maintain security.

Sources: [mcp_ai_agents/github_mcp_agent/main.py:46-56]()

### Docker MCP Server Parameters

The GitHub MCP server runs in a Docker container with these parameters:

```mermaid
graph TD
    server_params["StdioServerParameters"] --> command["docker"]
    server_params --> args["Container Args"]
    server_params --> env["Environment"]
    
    args --> run_flags["-i --rm"]
    args --> env_flag["-e GITHUB_PERSONAL_ACCESS_TOKEN"]
    args --> image["ghcr.io/github/github-mcp-server"]
    
    env --> github_token["GITHUB_PERSONAL_ACCESS_TOKEN"]
```

Sources: [mcp_ai_agents/github_mcp_agent/main.py:93-106]()

## Query Processing Pipeline

### Query Type Templates

The system provides predefined query templates based on user selection:

| Query Type | Template | Purpose |
|------------|----------|---------|
| Info | "Tell me all about {repo}" | Repository overview and README analysis |
| Issues | "Find recent issues in {repo}" | Current issues analysis |
| Pull Requests | "Show me recent merged PRs in {repo}" | Recent PR activity |
| Repository Activity | "Analyze code quality trends in {repo}" | Development metrics |
| Custom | User-defined | Flexible queries |

Sources: [mcp_ai_agents/github_mcp_agent/main.py:69-82]()

### Agent Execution Flow

```mermaid
graph TD
    query_input["User Query"] --> validation["Input Validation"]
    validation --> repo_check["Repository Context Check"]
    repo_check --> agent_run["agent.arun()"]
    
    agent_run --> mcp_call["MCP Tool Execution"]
    mcp_call --> github_api["GitHub API Request"]
    github_api --> response["API Response"]
    response --> formatting["Markdown Formatting"]
    formatting --> display["Streamlit Display"]
    
    subgraph "Error Handling"
        auth_error["Authentication Error"]
        api_error["API Error"] 
        mcp_error["MCP Connection Error"]
    end
    
    validation -.-> auth_error
    mcp_call -.-> mcp_error
    github_api -.-> api_error
```

Sources: [mcp_ai_agents/github_mcp_agent/main.py:169-189](), [mcp_ai_agents/github_mcp_agent/main.py:150-155]()

## Error Handling and Resilience

The system implements comprehensive error handling at multiple levels:

### Exception Hierarchy

```mermaid
graph TD
    main_error["Main Execution"] --> server_error["Server Setup Error"]
    main_error --> client_error["Client Creation Error"]
    main_error --> session_error["Session Error"]
    main_error --> init_error["MCP Init Error"]
    main_error --> agent_error["Agent Execution Error"]
    
    server_error --> param_error["StdioServerParameters Error"]
    client_error --> stdio_error["stdio_client Error"]
    session_error --> client_session_error["ClientSession Error"]
    init_error --> mcp_tools_error["MCPTools.initialize() Error"]
    agent_error --> arun_error["agent.arun() Error"]
```

Each error level provides specific error messages to help users diagnose issues with authentication, Docker connectivity, or GitHub API access.

Sources: [mcp_ai_agents/github_mcp_agent/main.py:153-167]()

## Integration Points

### Framework Dependencies

The GitHub MCP Agent integrates with several key frameworks:

| Framework | Component | Purpose |
|-----------|-----------|---------|
| Agno | `Agent`, `MCPTools` | AI agent orchestration and MCP protocol handling |
| Streamlit | UI components | Web interface and user interaction |
| MCP Client | `ClientSession`, `stdio_client` | Protocol-level GitHub communication |
| Nebius | `Nebius` model | Language model for query understanding and response generation |

Sources: [mcp_ai_agents/github_mcp_agent/main.py:5-12]()

### External Service Communication

```mermaid
graph LR
    subgraph "Local System"
        streamlit_app["Streamlit App"]
        agno_agent["Agno Agent"] 
        mcp_client["MCP Client"]
    end
    
    subgraph "Container Layer"
        docker_runtime["Docker Runtime"]
        mcp_server["GitHub MCP Server"]
    end
    
    subgraph "External APIs"
        github_rest["GitHub REST API"]
        nebius_api["Nebius AI API"]
    end
    
    streamlit_app --> agno_agent
    agno_agent --> mcp_client
    agno_agent --> nebius_api
    mcp_client --> docker_runtime
    docker_runtime --> mcp_server
    mcp_server --> github_rest
```

This architecture allows for standardized GitHub interaction through the MCP protocol while maintaining separation between the AI processing and external API calls.

Sources: [mcp_ai_agents/github_mcp_agent/main.py:85-167](), [README.md:1-95]()

---

# Page: LangChain LangGraph MCP Integration

# LangChain LangGraph MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_ai_agents/langchain_langgraph_mcp_agent/LangChain_MCP_Adapter_Tutorial.ipynb](mcp_ai_agents/langchain_langgraph_mcp_agent/LangChain_MCP_Adapter_Tutorial.ipynb)
- [mcp_ai_agents/langchain_langgraph_mcp_agent/README.md](mcp_ai_agents/langchain_langgraph_mcp_agent/README.md)

</details>



This document covers the integration of LangChain and LangGraph with the Model Context Protocol (MCP) to create ReAct agents that can interact with external data sources, specifically demonstrated through Couchbase database integration. The system enables natural language queries to be converted into database operations through standardized MCP communication.

For standalone MCP server implementations, see [Couchbase MCP Server](#3.3). For GitHub-specific MCP integration, see [GitHub MCP Agent](#3.1).

## System Architecture

The LangChain LangGraph MCP integration follows a client-server architecture where the LangChain application acts as an MCP client, communicating with external MCP servers to access data sources and tools.

### High-Level Architecture Diagram

```mermaid
graph TB
    subgraph "LangChain Application Client"
        Agent["create_react_agent"]
        Tools["load_mcp_tools"]
        Memory["InMemorySaver"]
        Model["ChatLiteLLM"]
    end
    
    subgraph "MCP Communication Layer"
        Client["stdio_client"]
        Session["ClientSession"]
        Params["StdioServerParameters"]
    end
    
    subgraph "External MCP Server"
        Server["mcp-server-couchbase"]
        Database["Couchbase Database"]
    end
    
    subgraph "External Services"
        LLM["Nebius AI Studio"]
    end
    
    Agent --> Tools
    Agent --> Memory
    Agent --> Model
    Tools --> Session
    Session --> Client
    Client --> Params
    Params --> Server
    Server --> Database
    Model --> LLM
```

**Sources:** [mcp_ai_agents/langchain_langgraph_mcp_agent/LangChain_MCP_Adapter_Tutorial.ipynb:122-133](), [mcp_ai_agents/langchain_langgraph_mcp_agent/LangChain_MCP_Adapter_Tutorial.ipynb:287-306](), [mcp_ai_agents/langchain_langgraph_mcp_agent/LangChain_MCP_Adapter_Tutorial.ipynb:330-354]()

## Core Components

### LangChain Agent Framework

| Component | Implementation | Purpose |
|-----------|----------------|----------|
| **Agent** | `create_react_agent` | Creates ReAct (Reasoning and Acting) agent |
| **Model** | `ChatLiteLLM` | Provides LLM interface to Nebius AI |
| **Memory** | `InMemorySaver` | Maintains conversation context |
| **Tools** | `load_mcp_tools` | Loads MCP-exposed tools into LangChain |

### MCP Communication Components

| Component | Class/Function | Role |
|-----------|----------------|------|
| **Server Parameters** | `StdioServerParameters` | Configures MCP server connection |
| **Client** | `stdio_client` | Establishes stdio communication with MCP server |
| **Session** | `ClientSession` | Manages MCP protocol session |
| **Tool Loader** | `load_mcp_tools` | Converts MCP tools to LangChain format |

**Sources:** [mcp_ai_agents/langchain_langgraph_mcp_agent/LangChain_MCP_Adapter_Tutorial.ipynb:287-306](), [mcp_ai_agents/langchain_langgraph_mcp_agent/LangChain_MCP_Adapter_Tutorial.ipynb:330-354]()

## MCP Integration Details

### Server Configuration

The `StdioServerParameters` configuration defines how the LangChain client connects to the external MCP server:

```mermaid
graph LR
    subgraph "StdioServerParameters Configuration"
        Command["command: uv"]
        Args["args: --directory, /path/to/mcp-server-couchbase, run, src/mcp_server.py"]
        Env["env: CB_CONNECTION_STRING, CB_USERNAME, CB_PASSWORD, CB_BUCKET_NAME"]
    end
    
    subgraph "MCP Server Process"
        Server["mcp-server-couchbase"]
        Script["src/mcp_server.py"]
    end
    
    Command --> Server
    Args --> Script
    Env --> Server
```

**Sources:** [mcp_ai_agents/langchain_langgraph_mcp_agent/LangChain_MCP_Adapter_Tutorial.ipynb:292-306]()

### Tool Loading Process

The system converts MCP-exposed tools into LangChain-compatible tools through the `load_mcp_tools` function:

```mermaid
sequenceDiagram
    participant LC as "LangChain Agent"
    participant Session as "ClientSession"
    participant Loader as "load_mcp_tools"
    participant Server as "MCP Server"
    
    LC->>Session: initialize()
    Session->>Server: Connect via stdio
    LC->>Loader: load_mcp_tools(session)
    Loader->>Session: Request available tools
    Session->>Server: List tools
    Server-->>Session: Tool definitions
    Session-->>Loader: Tool metadata
    Loader-->>LC: LangChain tool objects
```

**Sources:** [mcp_ai_agents/langchain_langgraph_mcp_agent/LangChain_MCP_Adapter_Tutorial.ipynb:330-354]()

## System Configuration

### Environment Variables

The system requires the following environment configuration:

| Variable | Purpose | Example |
|----------|---------|----------|
| `NEBIUS_API_KEY` | LLM provider authentication | API key from Nebius AI Studio |
| `CB_CONNECTION_STRING` | Couchbase cluster connection | Capella connection string |
| `CB_USERNAME` | Database authentication | Couchbase user credentials |
| `CB_PASSWORD` | Database authentication | Couchbase password |
| `CB_BUCKET_NAME` | Target data bucket | `travel-sample` |

### Model Configuration

The system uses `ChatLiteLLM` with the Nebius AI Studio model:

```python
model = ChatLiteLLM(model="nebius/Qwen/Qwen3-235B-A22B")
```

**Sources:** [mcp_ai_agents/langchain_langgraph_mcp_agent/LangChain_MCP_Adapter_Tutorial.ipynb:63-75](), [mcp_ai_agents/langchain_langgraph_mcp_agent/LangChain_MCP_Adapter_Tutorial.ipynb:287-290]()

## Data Source Integration

### Couchbase Hierarchy Understanding

The system includes a comprehensive system prompt that explains Couchbase's data hierarchy to the LLM:

```mermaid
graph TD
    Cluster["Cluster: Overall container"]
    Bucket["Bucket: Database equivalent"]
    Scope["Scope: Namespace within bucket"]
    Collection["Collection: Table equivalent"]
    Document["Document: JSON data unit"]
    
    Cluster --> Bucket
    Bucket --> Scope
    Scope --> Collection
    Collection --> Document
    
    subgraph "Travel Sample Structure"
        InventoryScope["inventory scope"]
        RouteCollection["route collection"]
        HotelCollection["hotel collection"]
        AirportCollection["airport collection"]
        AirlineCollection["airline collection"]
        LandmarkCollection["landmark collection"]
    end
    
    Scope --> InventoryScope
    InventoryScope --> RouteCollection
    InventoryScope --> HotelCollection
    InventoryScope --> AirportCollection
    InventoryScope --> AirlineCollection
    InventoryScope --> LandmarkCollection
```

**Sources:** [mcp_ai_agents/langchain_langgraph_mcp_agent/LangChain_MCP_Adapter_Tutorial.ipynb:215-255]()

## Implementation Workflow

### Main Execution Flow

The `main` function orchestrates the entire system initialization and execution:

```mermaid
flowchart TD
    Start["async def main()"]
    StdioClient["stdio_client(server_params)"]
    Session["ClientSession(read, write)"]
    Initialize["session.initialize()"]
    LoadTools["load_mcp_tools(session)"]
    CreateAgent["create_react_agent(model, tools, prompt, checkpointer)"]
    RunQA["qna(agent)"]
    
    Start --> StdioClient
    StdioClient --> Session
    Session --> Initialize
    Initialize --> LoadTools
    LoadTools --> CreateAgent
    CreateAgent --> RunQA
```

### Query Processing Flow

The system processes natural language queries through the following workflow:

```mermaid
sequenceDiagram
    participant User as "User Query"
    participant Agent as "ReAct Agent"
    participant Tools as "MCP Tools"
    participant DB as "Couchbase"
    
    User->>Agent: "List top 5 hotels by rating"
    Agent->>Agent: Reasoning step
    Agent->>Tools: Execute database query tool
    Tools->>DB: SQL++ query execution
    DB-->>Tools: Query results
    Tools-->>Agent: Formatted results
    Agent->>Agent: Format natural language response
    Agent-->>User: Structured hotel recommendations
```

**Sources:** [mcp_ai_agents/langchain_langgraph_mcp_agent/LangChain_MCP_Adapter_Tutorial.ipynb:330-354](), [mcp_ai_agents/langchain_langgraph_mcp_agent/LangChain_MCP_Adapter_Tutorial.ipynb:156-187]()

## Query Examples and Capabilities

### Supported Query Types

The system demonstrates several query capabilities:

| Query Type | Example | Implementation |
|------------|---------|----------------|
| **Database Introspection** | "Tell me about the database" | Uses MCP tools to explore schema |
| **Aggregated Queries** | "Top 5 hotels by rating" | SQL++ with UNNEST and AVG functions |
| **Recommendation Queries** | "Flight and hotel from NY to SF" | Multi-collection queries |
| **Contextual Search** | "UK sightseeing spots with prices" | Location-based filtering |
| **Budget-based Filtering** | "Hotels under £30/night" | Price range queries |

### Query Response Format

The agent provides structured responses with:
- Clear section headers
- Bullet-pointed information
- Price formatting with currency symbols
- Location details with addresses
- Rating displays with star symbols

**Sources:** [mcp_ai_agents/langchain_langgraph_mcp_agent/LangChain_MCP_Adapter_Tutorial.ipynb:156-187]()

## Dependencies and Requirements

### Required Python Packages

| Package | Version | Purpose |
|---------|---------|----------|
| `langchain` | 0.3.25 | Core LangChain framework |
| `langgraph` | 0.4.0 | Graph-based agent execution |
| `langchain-openai` | 0.3.14 | OpenAI compatibility layer |
| `langchain-mcp-adapters` | 0.0.9 | MCP integration for LangChain |
| `python-dotenv` | 1.1.0 | Environment variable management |

### External Dependencies

- **uv**: Python package manager for MCP server execution
- **mcp-server-couchbase**: External MCP server project
- **Nebius AI Studio**: LLM provider service
- **Couchbase Capella**: Database service

**Sources:** [mcp_ai_agents/langchain_langgraph_mcp_agent/LangChain_MCP_Adapter_Tutorial.ipynb:79-85](), [mcp_ai_agents/langchain_langgraph_mcp_agent/LangChain_MCP_Adapter_Tutorial.ipynb:56-76]()

---

# Page: Couchbase MCP Server

# Couchbase MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mcp_ai_agents/couchbase_mcp_server/README.md](mcp_ai_agents/couchbase_mcp_server/README.md)

</details>



This document covers the Couchbase MCP Server implementation, which demonstrates integration between Large Language Models and Couchbase databases using the Model Context Protocol (MCP). The system enables AI agents to execute natural language queries against Couchbase's `travel-sample` database containing hotel, airport, airline, route, and landmark data through standardized MCP communication.

For GitHub repository interactions via MCP, see [GitHub MCP Agent](#3.1). For LangChain integration with MCP protocols, see [LangChain LangGraph MCP Integration](#3.2).

## Architecture Overview

The system implements a client-server architecture where an AI agent communicates with a Couchbase database through the MCP protocol standard.

```mermaid
graph TB
    subgraph "AI Agent Layer"
        JupyterNotebook["main.ipynb"]
        AgentsLib["agents library"]
        Runner["Runner class"]
        Agent["Agent class"]
    end
    
    subgraph "MCP Protocol Layer"
        MCPServerStdio["agents.mcp.MCPServerStdio"]
        MCPProtocol["MCP Communication Protocol"]
    end
    
    subgraph "Database Server Layer"
        MCPServerCouchbase["mcp-server-couchbase"]
        MCPServerPy["mcp_server.py"]
    end
    
    subgraph "Couchbase Database"
        TravelSample["travel-sample bucket"]
        InventoryScope["inventory scope"]
        Collections["Collections: hotel, airport, airline, route, landmark"]
    end
    
    JupyterNotebook --> AgentsLib
    AgentsLib --> Runner
    AgentsLib --> Agent
    Agent --> MCPServerStdio
    MCPServerStdio --> MCPProtocol
    MCPProtocol --> MCPServerCouchbase
    MCPServerCouchbase --> MCPServerPy
    MCPServerPy --> TravelSample
    TravelSample --> InventoryScope
    InventoryScope --> Collections
```

Sources: [mcp_ai_agents/couchbase_mcp_server/README.md:1-119]()

## Core Components and Code Entities

The system consists of several key code entities that work together to enable MCP-based database interactions.

```mermaid
graph TD
    subgraph "Jupyter Environment"
        MainNotebook["main.ipynb"]
        QnaFunction["qna() async function"]
        GenTraceId["gen_trace_id()"]
        TraceFunction["trace()"]
    end
    
    subgraph "Agent Framework"
        AgentClass["Agent class"]
        RunnerClass["Runner class"]
        SystemPrompt["System Instructions"]
        LlamaModel["meta-llama/Meta-Llama-3.1-8B-Instruct"]
    end
    
    subgraph "MCP Server Management"
        MCPServerStdioClass["MCPServerStdio class"]
        UvCommand["uv run command"]
        EnvFile[".env configuration"]
    end
    
    subgraph "Couchbase MCP Tools"
        SqlPlusPlusQuery["mcp_couchbase_run_sql_plus_plus_query"]
        ScopesCollections["mcp_couchbase_get_scopes_and_collections_in_bucket"]
        FetchDocuments["mcp_couchbase_fetch_documents"]
    end
    
    MainNotebook --> QnaFunction
    QnaFunction --> RunnerClass
    RunnerClass --> AgentClass
    AgentClass --> SystemPrompt
    AgentClass --> LlamaModel
    AgentClass --> MCPServerStdioClass
    MCPServerStdioClass --> UvCommand
    MCPServerStdioClass --> EnvFile
    AgentClass --> SqlPlusPlusQuery
    AgentClass --> ScopesCollections
    AgentClass --> FetchDocuments
```

Sources: [mcp_ai_agents/couchbase_mcp_server/README.md:36-51](), [mcp_ai_agents/couchbase_mcp_server/README.md:60-68](), [mcp_ai_agents/couchbase_mcp_server/README.md:76-78]()

## MCP Protocol Implementation

The Model Context Protocol enables standardized communication between the AI agent and the Couchbase database server through a client-server architecture.

### MCP Server Configuration

The system uses `MCPServerStdio` to launch and manage the external `mcp-server-couchbase` process:

| Component | Description | Configuration |
|-----------|-------------|---------------|
| `MCPServerStdio` | Manages stdio communication with MCP server | Configured with `uv` executable path |
| `mcp-server-couchbase` | External Python MCP server implementation | Located via `--directory` flag |
| Environment Variables | Database connection credentials | Loaded via `--env-file` argument |

The MCP server exposes Couchbase operations as standardized tools that the AI agent can discover and invoke.

### Available MCP Tools

The `mcp-server-couchbase` exposes these database operations as MCP tools:

- `mcp_couchbase_run_sql_plus_plus_query` - Execute SQL++ (N1QL) queries
- `mcp_couchbase_get_scopes_and_collections_in_bucket` - Retrieve database schema information  
- `mcp_couchbase_fetch_documents` - Fetch specific documents by key

Sources: [mcp_ai_agents/couchbase_mcp_server/README.md:46-51](), [mcp_ai_agents/couchbase_mcp_server/README.md:76-78]()

## Database Interaction Workflow

The system follows a structured workflow for processing natural language queries and translating them into database operations.

```mermaid
sequenceDiagram
    participant User
    participant "main.ipynb" as Main
    participant "Agent" as Agent
    participant "MCPServerStdio" as MCP
    participant "mcp-server-couchbase" as Server
    participant "Couchbase DB" as DB
    
    User->>Main: Natural language query
    Main->>Agent: Runner.run(starting_agent=agent, input=message)
    Agent->>Agent: Process query with system instructions
    Agent->>MCP: Request MCP tool (e.g., run_sql_plus_plus_query)
    MCP->>Server: Forward MCP request via stdio
    Server->>DB: Execute SQL++ query on inventory scope
    DB->>Server: Return query results
    Server->>MCP: MCP response with data
    MCP->>Agent: Tool execution results
    Agent->>Agent: Generate natural language response
    Agent->>Main: Formatted response
    Main->>User: Display answer
```

Sources: [mcp_ai_agents/couchbase_mcp_server/README.md:69-83]()

## Agent Instructions and SQL++ Query Generation

The AI agent receives detailed system instructions for interacting with the Couchbase database structure and generating proper SQL++ queries.

### Database Schema Understanding

The agent is configured with knowledge of:

- **Hierarchical Structure**: Cluster → Bucket → Scope → Collection → Document
- **Target Scope**: Primary focus on `inventory` scope
- **Collections**: `airport`, `airline`, `route`, `landmark`, `hotel`
- **Query Language**: SQL++ (N1QL) for Couchbase

### SQL++ Query Rules

The system instructions specify strict formatting requirements:

- Collection names only in `FROM` clause (not full paths)
- All identifiers enclosed in backticks: `` `collection_name` ``
- Focus queries on `inventory` scope collections

Example query structure for hotel ratings:
```sql
SELECT `name`, `ratings` FROM `hotel` WHERE `ratings` IS NOT NULL ORDER BY `ratings` DESC LIMIT 5
```

Sources: [mcp_ai_agents/couchbase_mcp_server/README.md:62-66](), [mcp_ai_agents/couchbase_mcp_server/README.md:87-90]()

## Configuration and Environment Setup

The system requires specific environment configuration for both the Jupyter notebook environment and the MCP server.

### Required Environment Variables

The `.env` file must contain:

| Variable | Purpose | Example |
|----------|---------|---------|
| `COUCHBASE_HOST` | Database server endpoint | `your_couchbase_host` |
| `COUCHBASE_BUCKET_NAME` | Target bucket name | `travel-sample` |
| `COUCHBASE_USERNAME` | Database authentication | `your_couchbase_username` |
| `COUCHBASE_PASSWORD` | Database authentication | `your_couchbase_password` |
| `NEBIUS_API_KEY` | LLM service authentication | `your_nebius_api_key` |
| `OPENAI_API_KEY` | Alternative LLM service | `your_openai_api_key` |

### Prerequisites and Dependencies

- Python environment with Jupyter Notebook support
- `agents` library with MCP support
- Access to running Couchbase Server with `travel-sample` data
- `mcp-server-couchbase` project available at configured path
- `uv` Python project manager for MCP server execution

Sources: [mcp_ai_agents/couchbase_mcp_server/README.md:94-111](), [mcp_ai_agents/couchbase_mcp_server/README.md:112-119]()

---

# Page: RAG Applications

# RAG Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rag_apps/pdf_rag_analyser/README.md](rag_apps/pdf_rag_analyser/README.md)
- [rag_apps/pdf_rag_analyser/app.py](rag_apps/pdf_rag_analyser/app.py)
- [rag_apps/pdf_rag_analyser/requirements.txt](rag_apps/pdf_rag_analyser/requirements.txt)
- [rag_apps/resume_optimizer/README.md](rag_apps/resume_optimizer/README.md)
- [rag_apps/resume_optimizer/demo.gif](rag_apps/resume_optimizer/demo.gif)
- [rag_apps/resume_optimizer/main.py](rag_apps/resume_optimizer/main.py)

</details>



This document covers the Retrieval-Augmented Generation (RAG) applications in the awesome-ai-apps repository. RAG applications combine document retrieval with large language models to provide contextual answers based on uploaded documents. The repository contains three main RAG implementations: a PDF financial analysis system, a resume optimization tool, and a foundational LlamaIndex starter template.

For information about simple AI agents that don't use document retrieval, see [Simple AI Agents and Framework Examples](#5). For MCP-based document processing, see [Model Context Protocol Agents](#3).

## Application Overview

The repository contains three distinct RAG applications with different use cases and technology stacks:

| Application | Primary Use Case | Framework | Vector Store | LLM Provider |
|-------------|------------------|-----------|--------------|--------------|
| PDF RAG Analyser | Financial document analysis | LangChain | FAISS | Google Gemini |
| Resume Optimizer | Resume enhancement | LlamaIndex | Built-in | Nebius AI |
| LlamaIndex RAG Starter | General RAG template | LlamaIndex | Built-in | Nebius AI |

## PDF RAG Analyser

The PDF RAG Analyser is a Streamlit-based application specialized for analyzing financial documents, particularly annual reports of Indian stock market companies. It processes multiple PDF files and provides detailed financial analysis capabilities.

### Core Architecture

```mermaid
graph TB
    subgraph "PDF RAG Analyser Flow"
        UI["Streamlit UI (app.py)"]
        
        subgraph "Document Processing"
            PDF_UPLOAD["PDF Upload"]
            PDF_TEXT["get_pdf_text()"]
            TEXT_CHUNKS["get_text_chunks()"]
        end
        
        subgraph "Vector Storage"
            EMBEDDINGS["GoogleGenerativeAIEmbeddings"]
            FAISS_DB["FAISS Vector Store"]
            VECTOR_STORE["get_vector_store()"]
        end
        
        subgraph "Query Processing"
            USER_QUERY["User Question"]
            SIMILARITY_SEARCH["similarity_search()"]
            QA_CHAIN["get_conversational_chain()"]
            GEMINI["ChatGoogleGenerativeAI"]
        end
        
        subgraph "Output"
            RESPONSE["Formatted Response"]
            HISTORY["Conversation History"]
            CSV_EXPORT["CSV Export"]
        end
    end
    
    UI --> PDF_UPLOAD
    PDF_UPLOAD --> PDF_TEXT
    PDF_TEXT --> TEXT_CHUNKS
    TEXT_CHUNKS --> VECTOR_STORE
    VECTOR_STORE --> EMBEDDINGS
    EMBEDDINGS --> FAISS_DB
    
    USER_QUERY --> SIMILARITY_SEARCH
    SIMILARITY_SEARCH --> FAISS_DB
    FAISS_DB --> QA_CHAIN
    QA_CHAIN --> GEMINI
    GEMINI --> RESPONSE
    RESPONSE --> HISTORY
    HISTORY --> CSV_EXPORT
```

**Sources:** [rag_apps/pdf_rag_analyser/app.py:1-278]()

### Key Components

The application uses several core functions for processing:

- **Document Processing**: `get_pdf_text()` extracts text from uploaded PDFs using PyPDF2
- **Text Chunking**: `get_text_chunks()` splits documents using `RecursiveCharacterTextSplitter` with configurable chunk sizes
- **Vector Storage**: `get_vector_store()` creates FAISS indices with Google AI embeddings
- **Question Answering**: `get_conversational_chain()` implements a specialized QA chain for financial analysis

### Financial Analysis Specialization

The application includes a specialized prompt template for financial document analysis:

```mermaid
graph LR
    subgraph "Financial Analysis Prompt"
        CONTEXT["Document Context"]
        PROMPT["Specialized Prompt Template"]
        
        subgraph "Analysis Areas"
            FINANCIAL["Financial Statements"]
            RELATED_PARTY["Related Party Transactions"]
            IMPROPRIETIES["Financial Improprieties"]
            MANAGEMENT["Management Remuneration"]
        end
    end
    
    CONTEXT --> PROMPT
    PROMPT --> FINANCIAL
    PROMPT --> RELATED_PARTY
    PROMPT --> IMPROPRIETIES
    PROMPT --> MANAGEMENT
```

**Sources:** [rag_apps/pdf_rag_analyser/app.py:63-84]()

### Technical Configuration

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| Text Splitter | `chunk_size=10000, chunk_overlap=1000` | Document segmentation |
| Embeddings | `models/embedding-001` | Vector representation |
| LLM | `gemini-1.5-flash, temperature=0.3` | Response generation |
| Vector Store | FAISS with local persistence | Similarity search |

**Sources:** [rag_apps/pdf_rag_analyser/app.py:32-44](), [rag_apps/pdf_rag_analyser/app.py:46-59]()

## Resume Optimizer

The Resume Optimizer is a LlamaIndex-based application that provides AI-powered resume enhancement based on specific job requirements. It offers multiple optimization strategies and uses Nebius AI for processing.

### Application Architecture

```mermaid
graph TB
    subgraph "Resume Optimizer Components"
        STREAMLIT["Streamlit UI (main.py)"]
        
        subgraph "Document Processing"
            PDF_UPLOAD["PDF Resume Upload"]
            TEMP_DIR["Temporary Directory"]
            SIMPLE_READER["SimpleDirectoryReader"]
        end
        
        subgraph "LlamaIndex Processing"
            NEBIUS_EMBED["NebiusEmbedding"]
            NEBIUS_LLM["NebiusLLM"]
            VECTOR_INDEX["VectorStoreIndex"]
            QUERY_ENGINE["Query Engine"]
        end
        
        subgraph "Optimization Types"
            ATS["ATS Keyword Optimizer"]
            EXPERIENCE["Experience Enhancer"]
            SKILLS["Skills Hierarchy"]
            SUMMARY["Summary Crafter"]
            EDUCATION["Education Optimizer"]
            TECHNICAL["Technical Skills"]
            GAPS["Career Gap Framing"]
        end
        
        subgraph "Output"
            ANALYSIS["Resume Analysis"]
            SUGGESTIONS["Optimization Suggestions"]
            PREVIEW["PDF Preview"]
        end
    end
    
    STREAMLIT --> PDF_UPLOAD
    PDF_UPLOAD --> TEMP_DIR
    TEMP_DIR --> SIMPLE_READER
    SIMPLE_READER --> VECTOR_INDEX
    
    NEBIUS_EMBED --> VECTOR_INDEX
    NEBIUS_LLM --> QUERY_ENGINE
    VECTOR_INDEX --> QUERY_ENGINE
    
    QUERY_ENGINE --> ANALYSIS
    ANALYSIS --> SUGGESTIONS
    PDF_UPLOAD --> PREVIEW
```

**Sources:** [rag_apps/resume_optimizer/main.py:1-232]()

### Core RAG Function

The `run_rag_completion()` function implements a two-step RAG process:

1. **Resume Analysis**: Analyzes skills, experience, education, and career progression
2. **Optimization Generation**: Provides specific, actionable improvements based on job requirements

**Sources:** [rag_apps/resume_optimizer/main.py:16-88]()

### Optimization Strategies

The application offers seven distinct optimization types:

| Strategy | Focus Area | Prompt Template |
|----------|------------|-----------------|
| ATS Keyword Optimizer | Keyword matching | "Identify and optimize ATS keywords..." |
| Experience Section Enhancer | Quantifiable achievements | "Enhance experience section..." |
| Skills Hierarchy Creator | Skill organization | "Organize skills based on job requirements..." |
| Professional Summary Crafter | Summary optimization | "Create a targeted professional summary..." |
| Education Optimizer | Education relevance | "Optimize education section..." |
| Technical Skills Showcase | Technical competencies | "Organize technical skills..." |
| Career Gap Framing | Gap addressing | "Address career gaps professionally..." |

**Sources:** [rag_apps/resume_optimizer/main.py:176-206]()

### Model Configuration

The application supports multiple Nebius AI models:

- **Embedding Model**: `BAAI/bge-en-icl` for document embeddings
- **Generative Models**: `Qwen/Qwen3-235B-A22B` and `deepseek-ai/DeepSeek-V3` for text generation

**Sources:** [rag_apps/resume_optimizer/main.py:21-23](), [rag_apps/resume_optimizer/main.py:123-127]()

## LlamaIndex RAG Starter

The LlamaIndex RAG Starter provides a foundational template for building RAG applications with Nebius AI integration. This starter template demonstrates basic RAG patterns and serves as a reference implementation.

**Sources:** [rag_apps/resume_optimizer/README.md:1-90]()

## Common RAG Patterns

### Document Processing Pipeline

```mermaid
graph LR
    subgraph "Common RAG Processing Pattern"
        UPLOAD["Document Upload"]
        EXTRACT["Text Extraction"]
        CHUNK["Text Chunking"]
        EMBED["Embedding Generation"]
        STORE["Vector Storage"]
        QUERY["Query Processing"]
        RETRIEVE["Document Retrieval"]
        GENERATE["Response Generation"]
    end
    
    UPLOAD --> EXTRACT
    EXTRACT --> CHUNK
    CHUNK --> EMBED
    EMBED --> STORE
    QUERY --> RETRIEVE
    RETRIEVE --> STORE
    RETRIEVE --> GENERATE
```

### Technology Stack Comparison

| Component | PDF RAG Analyser | Resume Optimizer |
|-----------|------------------|------------------|
| UI Framework | Streamlit | Streamlit |
| RAG Framework | LangChain | LlamaIndex |
| PDF Processing | PyPDF2 | PyPDF2 |
| Text Splitting | RecursiveCharacterTextSplitter | Built-in |
| Embeddings | GoogleGenerativeAIEmbeddings | NebiusEmbedding |
| Vector Store | FAISS | Built-in |
| LLM | ChatGoogleGenerativeAI | NebiusLLM |
| Persistence | Local FAISS index | Temporary processing |

**Sources:** [rag_apps/pdf_rag_analyser/requirements.txt:1-11](), [rag_apps/resume_optimizer/main.py:1-14]()

### Configuration Dependencies

Both applications require specific dependency configurations:

**PDF RAG Analyser Dependencies:**
- `faiss-cpu==1.10.0` for vector storage
- `langchain==0.3.45` for RAG framework
- `langchain-google-genai==2.1.0` for Google AI integration

**Resume Optimizer Dependencies:**
- LlamaIndex core components
- Nebius AI integration packages
- Streamlit for UI components

**Sources:** [rag_apps/pdf_rag_analyser/requirements.txt:1-11]()

---

# Page: PDF RAG Analyser

# PDF RAG Analyser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rag_apps/pdf_rag_analyser/README.md](rag_apps/pdf_rag_analyser/README.md)
- [rag_apps/pdf_rag_analyser/app.py](rag_apps/pdf_rag_analyser/app.py)
- [rag_apps/pdf_rag_analyser/requirements.txt](rag_apps/pdf_rag_analyser/requirements.txt)

</details>



## Purpose and Scope

The PDF RAG Analyser is a Streamlit-based application that implements Retrieval-Augmented Generation (RAG) for analyzing PDF documents, with specialized focus on financial document analysis. The system enables users to upload multiple PDF files and ask questions about their content using natural language, with responses generated by Google's Gemini AI model enhanced with document context from FAISS vector search.

This system is specifically optimized for analyzing annual reports and financial statements of Indian stock market companies, providing specialized prompts for financial analysis, related party transactions, and key management personnel remuneration evaluation.

For general RAG applications using LlamaIndex, see [4.2](#4.2) and [4.3](#4.3). For document processing in other contexts, see the MCP integration systems in [3.1](#3.1) and [3.2](#3.2).

## System Architecture

The PDF RAG Analyser follows a typical RAG architecture with document ingestion, vector storage, and retrieval-augmented generation components.

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI["Streamlit UI"]
        FILE_UPLOAD["File Upload Component"]
        CHAT_INTERFACE["Chat Interface"]
        SIDEBAR["Sidebar Controls"]
    end
    
    subgraph "Document Processing Layer"
        PDF_READER["get_pdf_text()"]
        TEXT_SPLITTER["get_text_chunks()"]
        EMBEDDINGS["GoogleGenerativeAIEmbeddings"]
    end
    
    subgraph "Vector Storage Layer"
        FAISS_STORE["FAISS Vector Store"]
        FAISS_INDEX["faiss_index/ Directory"]
    end
    
    subgraph "AI Processing Layer"
        GEMINI_MODEL["ChatGoogleGenerativeAI"]
        QA_CHAIN["load_qa_chain()"]
        PROMPT_TEMPLATE["Financial Analysis Prompt"]
    end
    
    subgraph "Session Management"
        CONVERSATION_HISTORY["st.session_state.conversation_history"]
        PDF_STORAGE["Uploaded PDF Storage"]
        API_KEY_STORAGE["Google API Key"]
    end
    
    UI --> FILE_UPLOAD
    FILE_UPLOAD --> PDF_READER
    PDF_READER --> TEXT_SPLITTER
    TEXT_SPLITTER --> EMBEDDINGS
    EMBEDDINGS --> FAISS_STORE
    FAISS_STORE --> FAISS_INDEX
    
    CHAT_INTERFACE --> GEMINI_MODEL
    FAISS_STORE --> QA_CHAIN
    GEMINI_MODEL --> QA_CHAIN
    PROMPT_TEMPLATE --> QA_CHAIN
    QA_CHAIN --> CONVERSATION_HISTORY
    CONVERSATION_HISTORY --> CHAT_INTERFACE
    
    SIDEBAR --> API_KEY_STORAGE
    SIDEBAR --> PDF_STORAGE
```

Sources: [rag_apps/pdf_rag_analyser/app.py:1-278]()

## Core Components

### Document Processing Components

The system processes PDF documents through a sequential pipeline of text extraction, chunking, and embedding generation.

| Component | Function | Implementation |
|-----------|----------|----------------|
| PDF Reader | `get_pdf_text()` | PyPDF2.PdfReader for text extraction |
| Text Splitter | `get_text_chunks()` | RecursiveCharacterTextSplitter with 10000 chunk size |
| Embeddings | `get_vector_store()` | GoogleGenerativeAIEmbeddings model "models/embedding-001" |
| Vector Store | FAISS integration | FAISS.from_texts() with local persistence |

The `get_pdf_text()` function iterates through all uploaded PDF files and extracts text from each page [rag_apps/pdf_rag_analyser/app.py:24-30](). Text chunking uses a default chunk size of 10000 characters with 1000 character overlap [rag_apps/pdf_rag_analyser/app.py:34-35]().

### AI Processing Components

```mermaid
graph LR
    subgraph "Question Processing Flow"
        USER_QUESTION["User Question Input"]
        SIMILARITY_SEARCH["new_db.similarity_search()"]
        RETRIEVED_DOCS["Retrieved Documents"]
        CHAIN_EXECUTION["chain() execution"]
        RESPONSE_OUTPUT["Response Generation"]
    end
    
    subgraph "Model Configuration"
        GEMINI_FLASH["gemini-1.5-flash"]
        PROMPT_TEMPLATE_FINANCIAL["Financial Analysis Prompt"]
        TEMPERATURE_03["temperature=0.3"]
    end
    
    USER_QUESTION --> SIMILARITY_SEARCH
    SIMILARITY_SEARCH --> RETRIEVED_DOCS
    RETRIEVED_DOCS --> CHAIN_EXECUTION
    GEMINI_FLASH --> CHAIN_EXECUTION
    PROMPT_TEMPLATE_FINANCIAL --> CHAIN_EXECUTION
    TEMPERATURE_03 --> CHAIN_EXECUTION
    CHAIN_EXECUTION --> RESPONSE_OUTPUT
```

The conversational chain uses Google's Gemini 1.5 Flash model with a temperature setting of 0.3 for consistent responses [rag_apps/pdf_rag_analyser/app.py:81](). The system performs similarity search using FAISS to retrieve relevant document chunks [rag_apps/pdf_rag_analyser/app.py:97]().

Sources: [rag_apps/pdf_rag_analyser/app.py:61-84](), [rag_apps/pdf_rag_analyser/app.py:94-104]()

## Data Processing Pipeline

The data processing pipeline transforms uploaded PDF files into a queryable knowledge base through multiple stages.

```mermaid
flowchart TD
    subgraph "Input Stage"
        PDF_UPLOAD["PDF File Upload"]
        MULTIPLE_FILES["accept_multiple_files=True"]
    end
    
    subgraph "Extraction Stage"
        PDF_READER_PROCESS["PdfReader(pdf)"]
        PAGE_EXTRACTION["page.extract_text()"]
        TEXT_CONCATENATION["Text Concatenation"]
    end
    
    subgraph "Chunking Stage"
        TEXT_SPLITTER_CONFIG["RecursiveCharacterTextSplitter"]
        CHUNK_SIZE_10K["chunk_size=10000"]
        CHUNK_OVERLAP_1K["chunk_overlap=1000"]
        CHUNKS_OUTPUT["Text Chunks Array"]
    end
    
    subgraph "Embedding Stage"
        GOOGLE_EMBEDDINGS["GoogleGenerativeAIEmbeddings"]
        EMBEDDING_MODEL["models/embedding-001"]
        VECTOR_GENERATION["Vector Generation"]
    end
    
    subgraph "Storage Stage"
        FAISS_CREATION["FAISS.from_texts()"]
        LOCAL_PERSISTENCE["vector_store.save_local()"]
        FAISS_INDEX_DIR["faiss_index/ directory"]
    end
    
    PDF_UPLOAD --> PDF_READER_PROCESS
    MULTIPLE_FILES --> PDF_READER_PROCESS
    PDF_READER_PROCESS --> PAGE_EXTRACTION
    PAGE_EXTRACTION --> TEXT_CONCATENATION
    
    TEXT_CONCATENATION --> TEXT_SPLITTER_CONFIG
    CHUNK_SIZE_10K --> TEXT_SPLITTER_CONFIG
    CHUNK_OVERLAP_1K --> TEXT_SPLITTER_CONFIG
    TEXT_SPLITTER_CONFIG --> CHUNKS_OUTPUT
    
    CHUNKS_OUTPUT --> GOOGLE_EMBEDDINGS
    EMBEDDING_MODEL --> GOOGLE_EMBEDDINGS
    GOOGLE_EMBEDDINGS --> VECTOR_GENERATION
    
    VECTOR_GENERATION --> FAISS_CREATION
    FAISS_CREATION --> LOCAL_PERSISTENCE
    LOCAL_PERSISTENCE --> FAISS_INDEX_DIR
```

The pipeline handles error cases by validating PDF content and providing user feedback for empty or unprocessable files [rag_apps/pdf_rag_analyser/app.py:260-267]().

Sources: [rag_apps/pdf_rag_analyser/app.py:24-59](), [rag_apps/pdf_rag_analyser/app.py:256-269]()

## User Interface

### Streamlit Interface Components

The application uses Streamlit for the web interface with custom CSS styling for chat messages and a sidebar for controls.

| UI Component | Implementation | Purpose |
|--------------|----------------|---------|
| Page Configuration | `st.set_page_config()` | Sets title and icon |
| File Uploader | `st.file_uploader()` | Multiple PDF upload |
| Text Input | `st.text_input()` | Question input field |
| Sidebar Controls | `st.sidebar` | API key, model selection, controls |
| Chat Interface | Custom HTML/CSS | Styled conversation display |

### Session State Management

The application maintains conversation history and user state through Streamlit's session state:

```python
# Session state initialization
if 'conversation_history' not in st.session_state:
    st.session_state.conversation_history = []
```

The conversation history stores tuples containing question, answer, model name, timestamp, and PDF names [rag_apps/pdf_rag_analyser/app.py:103]().

### Chat Interface Styling

The system implements a custom chat interface with user and bot avatars using HTML and CSS styling [rag_apps/pdf_rag_analyser/app.py:108-158](). The interface includes:

- User messages with user avatar
- Bot responses with LangChain logo
- Conversation history display
- CSV export functionality for conversation data

Sources: [rag_apps/pdf_rag_analyser/app.py:197-276](), [rag_apps/pdf_rag_analyser/app.py:187-196]()

## Financial Analysis Features

### Specialized Prompt Template

The system includes a specialized prompt template designed for financial analysis of Indian stock market companies:

```python
prompt_template = """
Answer the question as detailed as possible from the provided context. Make sure to:

1. Provide all relevant information with proper structure
2. If the answer is not available in the provided context, clearly state that
3. Do not provide incorrect information

You are primarily analyzing annual reports of companies listed in the Indian stock market. Please:
- Perform financial analysis based on the financial statements
- Evaluate related party transactions
- Identify any potential financial improprieties
- Analyze increases in the remuneration of key management personnel

Context:\n {context}?\n
Question:\n {question}?\n

Answer:
"""
```

### Financial Analysis Capabilities

The system is optimized for specific financial analysis tasks:

| Analysis Type | Description | Implementation |
|---------------|-------------|----------------|
| Financial Statements | Balance sheet, P&L analysis | Context-aware prompting |
| Related Party Transactions | Unusual transaction detection | Specialized prompt guidance |
| Financial Improprieties | Red flag identification | LLM-based pattern recognition |
| Management Remuneration | KMP compensation analysis | Structured financial evaluation |

Sources: [rag_apps/pdf_rag_analyser/app.py:63-80]()

## Technical Implementation

### Dependencies and Requirements

The system requires specific versions of key libraries for optimal performance:

| Library | Version | Purpose |
|---------|---------|---------|
| `faiss-cpu` | 1.10.0 | Vector similarity search |
| `langchain` | 0.3.45 | RAG pipeline orchestration |
| `langchain-google-genai` | 2.1.0 | Google AI integration |
| `streamlit` | 1.43.2 | Web interface framework |
| `PyPDF2` | 3.0.1 | PDF text extraction |
| `pandas` | 2.2.3 | Data export functionality |

### API Integration

The system integrates with Google AI services through the Google Generative AI API:

- **Embeddings**: Uses `models/embedding-001` for document vectorization
- **LLM**: Uses `gemini-1.5-flash` for response generation
- **API Key Management**: Stored in session state and passed to all Google AI calls

### Error Handling and Validation

The application implements comprehensive error handling:

- PDF validation before processing [rag_apps/pdf_rag_analyser/app.py:260-267]()
- API key validation [rag_apps/pdf_rag_analyser/app.py:221-223]()
- Empty document detection [rag_apps/pdf_rag_analyser/app.py:262-263]()
- Processing error catch blocks [rag_apps/pdf_rag_analyser/app.py:266-267]()

### File Structure

```
rag_apps/pdf_rag_analyser/
├── app.py               # Main Streamlit application
├── requirements.txt     # Python dependencies
├── README.md           # Documentation
└── faiss_index/        # Vector store persistence directory
```

Sources: [rag_apps/pdf_rag_analyser/requirements.txt:1-11](), [rag_apps/pdf_rag_analyser/app.py:86-104](), [rag_apps/pdf_rag_analyser/README.md:75-82]()

---

# Page: Resume Optimizer

# Resume Optimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rag_apps/resume_optimizer/README.md](rag_apps/resume_optimizer/README.md)
- [rag_apps/resume_optimizer/demo.gif](rag_apps/resume_optimizer/demo.gif)
- [rag_apps/resume_optimizer/main.py](rag_apps/resume_optimizer/main.py)

</details>



This document covers the Resume Optimizer system, an AI-powered resume enhancement tool that uses LlamaIndex and Nebius AI to provide job-specific optimization suggestions. The system processes PDF resumes and generates targeted improvements based on job requirements and selected optimization types.

For general PDF analysis capabilities, see [PDF RAG Analyser](#4.1). For foundational LlamaIndex integration patterns, see [LlamaIndex RAG Starter](#4.3).

## System Architecture

The Resume Optimizer implements a RAG-based optimization pipeline that analyzes resume content against job requirements to generate targeted improvement suggestions.

### Core RAG Pipeline Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        PDF["PDF Resume Upload"]
        JOB_INFO["Job Title & Description"]
        OPT_TYPE["Optimization Type Selection"]
    end
    
    subgraph "Document Processing"
        SIMPLE_DIR_READER["SimpleDirectoryReader"]
        TEMP_DIR["Temporary Directory Storage"]
        VECTOR_INDEX["VectorStoreIndex"]
    end
    
    subgraph "Nebius AI Integration"
        NEBIUS_LLM["NebiusLLM"]
        NEBIUS_EMBED["NebiusEmbedding"]
        SETTINGS["Settings Configuration"]
    end
    
    subgraph "RAG Analysis Pipeline"
        ANALYSIS_PROMPT["Resume Analysis Prompt"]
        OPTIMIZATION_PROMPT["Optimization Prompt"]
        QUERY_ENGINE["Query Engine"]
    end
    
    subgraph "Output Generation"
        STRUCTURED_RESPONSE["Structured Response"]
        STREAMLIT_UI["Streamlit Interface"]
    end
    
    PDF --> SIMPLE_DIR_READER
    SIMPLE_DIR_READER --> TEMP_DIR
    TEMP_DIR --> VECTOR_INDEX
    
    VECTOR_INDEX --> QUERY_ENGINE
    JOB_INFO --> OPTIMIZATION_PROMPT
    OPT_TYPE --> OPTIMIZATION_PROMPT
    
    NEBIUS_LLM --> SETTINGS
    NEBIUS_EMBED --> SETTINGS
    SETTINGS --> VECTOR_INDEX
    
    ANALYSIS_PROMPT --> QUERY_ENGINE
    OPTIMIZATION_PROMPT --> QUERY_ENGINE
    QUERY_ENGINE --> STRUCTURED_RESPONSE
    STRUCTURED_RESPONSE --> STREAMLIT_UI
```

Sources: [rag_apps/resume_optimizer/main.py:16-88](), [rag_apps/resume_optimizer/README.md:67-76]()

## Core Components

### RAG Completion Engine

The `run_rag_completion` function serves as the core processing engine that orchestrates the entire optimization workflow.

```mermaid
graph TB
    subgraph "run_rag_completion Function"
        FUNC_PARAMS["Function Parameters:<br/>• documents<br/>• query_text<br/>• job_title<br/>• job_description<br/>• embedding_model<br/>• generative_model"]
        
        NEBIUS_INIT["Nebius Model Initialization"]
        SETTINGS_CONFIG["Settings Configuration"]
        ANALYSIS_STEP["Step 1: Resume Analysis"]
        OPTIMIZATION_STEP["Step 2: Optimization Generation"]
        
        subgraph "Model Configuration"
            LLM_INIT["NebiusLLM(model=generative_model)"]
            EMBED_INIT["NebiusEmbedding(model_name=embedding_model)"]
        end
        
        subgraph "Processing Steps"
            INDEX_CREATE["VectorStoreIndex.from_documents()"]
            QUERY_ENGINE_CREATE["index.as_query_engine(similarity_top_k=5)"]
            ANALYSIS_QUERY["resume_analysis = query_engine.query()"]
            OPTIMIZATION_QUERY["optimization_suggestions = query_engine.query()"]
        end
    end
    
    FUNC_PARAMS --> NEBIUS_INIT
    NEBIUS_INIT --> LLM_INIT
    NEBIUS_INIT --> EMBED_INIT
    LLM_INIT --> SETTINGS_CONFIG
    EMBED_INIT --> SETTINGS_CONFIG
    SETTINGS_CONFIG --> ANALYSIS_STEP
    ANALYSIS_STEP --> INDEX_CREATE
    INDEX_CREATE --> QUERY_ENGINE_CREATE
    QUERY_ENGINE_CREATE --> ANALYSIS_QUERY
    ANALYSIS_QUERY --> OPTIMIZATION_STEP
    OPTIMIZATION_STEP --> OPTIMIZATION_QUERY
```

Sources: [rag_apps/resume_optimizer/main.py:16-88]()

### Document Processing Pipeline

The system uses LlamaIndex's `SimpleDirectoryReader` to process uploaded PDF files through a temporary directory structure.

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `SimpleDirectoryReader` | PDF content extraction | [rag_apps/resume_optimizer/main.py:159]() |
| `tempfile.mkdtemp()` | Temporary file storage | [rag_apps/resume_optimizer/main.py:151]() |
| `VectorStoreIndex` | Vector-based document indexing | [rag_apps/resume_optimizer/main.py:51]() |
| `NebiusEmbedding` | Text embedding generation | [rag_apps/resume_optimizer/main.py:31-34]() |

Sources: [rag_apps/resume_optimizer/main.py:139-162]()

## Optimization Types

The system provides seven distinct optimization strategies, each with specific prompts and focus areas.

### Optimization Type Mapping

```mermaid
graph TB
    subgraph "Optimization Types"
        ATS["ATS Keyword Optimizer"]
        EXP["Experience Section Enhancer"]
        SKILLS["Skills Hierarchy Creator"]
        SUMMARY["Professional Summary Crafter"]
        EDU["Education Optimizer"]
        TECH["Technical Skills Showcase"]
        GAP["Career Gap Framing"]
    end
    
    subgraph "Prompt Strategies"
        ATS_PROMPT["ATS keywords and semantic variations"]
        EXP_PROMPT["Quantifiable achievements alignment"]
        SKILLS_PROMPT["Skills organization and gap analysis"]
        SUMMARY_PROMPT["Targeted professional summary"]
        EDU_PROMPT["Relevant qualifications emphasis"]
        TECH_PROMPT["Technical competencies highlighting"]
        GAP_PROMPT["Professional gap addressing"]
    end
    
    ATS --> ATS_PROMPT
    EXP --> EXP_PROMPT
    SKILLS --> SKILLS_PROMPT
    SUMMARY --> SUMMARY_PROMPT
    EDU --> EDU_PROMPT
    TECH --> TECH_PROMPT
    GAP --> GAP_PROMPT
```

Sources: [rag_apps/resume_optimizer/main.py:196-206](), [rag_apps/resume_optimizer/README.md:77-86]()

### Structured Output Format

The system generates responses in a standardized format defined in the `optimization_prompt`:

```
## Key Findings
• [2-3 bullet points highlighting main alignment and gaps]

## Specific Improvements  
• [3-5 bullet points with concrete suggestions]

## Action Items
• [2-3 specific, immediate steps to take]
```

Sources: [rag_apps/resume_optimizer/main.py:66-81]()

## User Interface Flow

### Streamlit Application Structure

```mermaid
graph TB
    subgraph "main() Function Flow"
        CONFIG["st.set_page_config()"]
        SESSION_INIT["Session State Initialization"]
        SIDEBAR["Sidebar Configuration"]
        MAIN_COLS["Main Content Columns"]
    end
    
    subgraph "Session State Variables"
        MESSAGES["st.session_state.messages"]
        DOCS_LOADED["st.session_state.docs_loaded"]
        TEMP_DIR_STATE["st.session_state.temp_dir"]
        CURRENT_PDF["st.session_state.current_pdf"]
    end
    
    subgraph "Sidebar Components"
        MODEL_SELECT["Model Selection Dropdown"]
        FILE_UPLOAD["PDF File Uploader"]
        PDF_PREVIEW["display_pdf_preview()"]
    end
    
    subgraph "Main Interface"
        JOB_INPUTS["Job Title & Description"]
        OPT_SELECT["Optimization Type Selection"]
        OPTIMIZE_BTN["Optimize Resume Button"]
        RESULTS_DISPLAY["Optimization Results Display"]
    end
    
    CONFIG --> SESSION_INIT
    SESSION_INIT --> SIDEBAR
    SESSION_INIT --> MAIN_COLS
    SIDEBAR --> MODEL_SELECT
    SIDEBAR --> FILE_UPLOAD
    FILE_UPLOAD --> PDF_PREVIEW
    MAIN_COLS --> JOB_INPUTS
    MAIN_COLS --> OPT_SELECT
    MAIN_COLS --> OPTIMIZE_BTN
    OPTIMIZE_BTN --> RESULTS_DISPLAY
```

Sources: [rag_apps/resume_optimizer/main.py:101-232]()

### PDF Processing and Preview

The system handles PDF uploads through a temporary directory mechanism with real-time preview capabilities.

| Function | Purpose | Implementation Details |
|----------|---------|----------------------|
| `display_pdf_preview()` | PDF sidebar preview | Base64 encoding with iframe display [rag_apps/resume_optimizer/main.py:89-99]() |
| File upload handling | PDF processing | Temporary directory creation and document loading [rag_apps/resume_optimizer/main.py:140-165]() |
| Error handling | Upload validation | API key validation and file processing errors [rag_apps/resume_optimizer/main.py:144-165]() |

Sources: [rag_apps/resume_optimizer/main.py:89-165]()

## Technical Implementation

### Model Configuration

The system supports multiple Nebius AI models with configurable parameters:

- **Default Generative Model**: `Qwen/Qwen3-235B-A22B`
- **Alternative Model**: `deepseek-ai/DeepSeek-V3`
- **Embedding Model**: `BAAI/bge-en-icl`
- **Similarity Search**: `similarity_top_k=5`

Sources: [rag_apps/resume_optimizer/main.py:21-22](), [rag_apps/resume_optimizer/main.py:123-127]()

### Environment Configuration

The system requires specific environment variables and dependencies for operation:

| Requirement | Purpose | Configuration |
|-------------|---------|---------------|
| `NEBIUS_API_KEY` | Nebius AI authentication | Environment variable [rag_apps/resume_optimizer/main.py:28]() |
| Python 3.10+ | Runtime environment | [rag_apps/resume_optimizer/README.md:24]() |
| PDF file support | Resume processing | PyPDF2 integration [rag_apps/resume_optimizer/main.py:10]() |

Sources: [rag_apps/resume_optimizer/README.md:22-48](), [rag_apps/resume_optimizer/main.py:13-14]()

### Error Handling and Validation

The system implements comprehensive error handling across the processing pipeline:

```mermaid
graph TB
    subgraph "Validation Points"
        API_KEY_CHECK["NEBIUS_API_KEY validation"]
        DOCS_LOADED_CHECK["docs_loaded state check"]
        JOB_INFO_CHECK["Job title & description validation"]
        PDF_UPLOAD_CHECK["PDF file upload validation"]
    end
    
    subgraph "Error Responses"
        API_ERROR["Missing Nebius API key"]
        DOCS_ERROR["Please upload your resume first"]
        JOB_ERROR["Please provide both job title and description"]
        PROCESSING_ERROR["PDF processing error display"]
    end
    
    API_KEY_CHECK --> API_ERROR
    DOCS_LOADED_CHECK --> DOCS_ERROR
    JOB_INFO_CHECK --> JOB_ERROR
    PDF_UPLOAD_CHECK --> PROCESSING_ERROR
```

Sources: [rag_apps/resume_optimizer/main.py:144-146](), [rag_apps/resume_optimizer/main.py:189-195](), [rag_apps/resume_optimizer/main.py:221-222]()

---

# Page: LlamaIndex RAG Starter

# LlamaIndex RAG Starter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rag_apps/llamaIndex_starter/README.md](rag_apps/llamaIndex_starter/README.md)
- [rag_apps/llamaIndex_starter/banner.png](rag_apps/llamaIndex_starter/banner.png)
- [rag_apps/llamaIndex_starter/main.py](rag_apps/llamaIndex_starter/main.py)

</details>



## Purpose and Scope

This document covers the LlamaIndex RAG Starter, a foundational example project that demonstrates the integration of LlamaIndex with Nebius AI for building Retrieval-Augmented Generation (RAG) applications. This starter provides basic patterns for text completion, chat interfaces, and streaming responses using the Nebius AI platform.

For more advanced RAG implementations, see [PDF RAG Analyser](#4.1) for document processing with FAISS vector storage, or [Resume Optimizer](#4.2) for specialized resume enhancement workflows.

## System Architecture

The LlamaIndex RAG Starter implements a minimal architecture focused on demonstrating core LlamaIndex-Nebius AI integration patterns:

### Component Overview

```mermaid
graph TB
    subgraph "LlamaIndex RAG Starter"
        MAIN[main.py]
        README[README.md]
    end
    
    subgraph "LlamaIndex Framework"
        NEBIUS_LLM["NebiusLLM"]
        CHAT_MSG["ChatMessage"]
        CORE_LLMS["llama_index.core.llms"]
    end
    
    subgraph "Nebius AI Platform"
        API_ENDPOINT["Nebius API Endpoint"]
        QWEN_MODEL["Qwen/Qwen3-235B-A22B"]
        MIXTRAL_MODEL["mistralai/Mixtral-8x7B-Instruct-v0.1"]
    end
    
    subgraph "Environment"
        API_KEY["NEBIUS_API_KEY"]
    end
    
    MAIN --> NEBIUS_LLM
    MAIN --> CHAT_MSG
    NEBIUS_LLM --> API_ENDPOINT
    API_ENDPOINT --> QWEN_MODEL
    API_ENDPOINT --> MIXTRAL_MODEL
    MAIN --> API_KEY
    
```

**Sources:** [rag_apps/llamaIndex_starter/main.py:1-45](), [rag_apps/llamaIndex_starter/README.md:1-83]()

### Core Integration Patterns

```mermaid
graph LR
    subgraph "Interaction Patterns"
        COMPLETE["llm.complete()"]
        CHAT["llm.chat()"]
        STREAM_COMPLETE["llm.stream_complete()"]
        STREAM_CHAT["llm.stream_chat()"]
    end
    
    subgraph "Input Types"
        TEXT_PROMPT["Text Prompt"]
        CHAT_MESSAGES["ChatMessage[]"]
    end
    
    subgraph "Response Types"
        COMPLETION_RESP["Completion Response"]
        CHAT_RESP["Chat Response"]
        STREAM_CHUNKS["Stream Chunks"]
    end
    
    TEXT_PROMPT --> COMPLETE
    TEXT_PROMPT --> STREAM_COMPLETE
    CHAT_MESSAGES --> CHAT
    CHAT_MESSAGES --> STREAM_CHAT
    
    COMPLETE --> COMPLETION_RESP
    CHAT --> CHAT_RESP
    STREAM_COMPLETE --> STREAM_CHUNKS
    STREAM_CHAT --> STREAM_CHUNKS
```

**Sources:** [rag_apps/llamaIndex_starter/main.py:15-43](), [rag_apps/llamaIndex_starter/README.md:44-72]()

## Core Components

### NebiusLLM Configuration

The `NebiusLLM` class serves as the primary interface to Nebius AI models:

| Configuration Parameter | Purpose | Example Value |
|------------------------|---------|---------------|
| `model` | Specifies the AI model to use | `"Qwen/Qwen3-235B-A22B"` |
| `api_key` | Authentication for Nebius AI | `os.getenv("NEBIUS_API_KEY")` |

The initialization pattern follows this structure: [rag_apps/llamaIndex_starter/main.py:10-13]()

**Sources:** [rag_apps/llamaIndex_starter/main.py:10-13](), [rag_apps/llamaIndex_starter/README.md:35-40]()

### Supported Models

The starter demonstrates usage with multiple model options:

- **Qwen/Qwen3-235B-A22B** - Used in the main implementation [rag_apps/llamaIndex_starter/main.py:11]()
- **mistralai/Mixtral-8x7B-Instruct-v0.1** - Shown in documentation examples [rag_apps/llamaIndex_starter/README.md:37]()

**Sources:** [rag_apps/llamaIndex_starter/main.py:11](), [rag_apps/llamaIndex_starter/README.md:37,76]()

## Usage Patterns

### Text Completion

Basic text completion provides direct prompt-to-response functionality:

```python
response = llm.complete("Who is Paul Graham?")
```

Implementation: [rag_apps/llamaIndex_starter/main.py:17-18]()

### Chat Interface

The chat interface uses structured `ChatMessage` objects for conversation-style interactions:

```python
messages = [
    ChatMessage(role="system", content="You are a pirate with a colorful personality"),
    ChatMessage(role="user", content="What is your name?"),
]
chat_response = llm.chat(messages)
```

Implementation: [rag_apps/llamaIndex_starter/main.py:22-30]()

### Streaming Responses

Two streaming patterns are supported:

| Streaming Method | Input Type | Usage |
|------------------|------------|-------|
| `stream_complete()` | Text prompt | Real-time completion streaming |
| `stream_chat()` | ChatMessage array | Real-time chat streaming |

Both methods return iterables that yield chunks with `delta` attributes: [rag_apps/llamaIndex_starter/main.py:35-36,41-42]()

**Sources:** [rag_apps/llamaIndex_starter/main.py:32-43](), [rag_apps/llamaIndex_starter/README.md:64-72]()

## Configuration and Environment Setup

### Prerequisites

The system requires:
- Python 3.8+
- Nebius AI API key from [studio.nebius.ai](https://studio.nebius.ai/)

### Package Installation

Required packages are installed via pip:
```bash
pip install llama-index-llms-nebius llama-index
```

### Environment Configuration

The API key can be configured in two ways:
1. Environment variable: `NEBIUS_API_KEY` [rag_apps/llamaIndex_starter/main.py:8,12]()
2. Direct parameter passing to `NebiusLLM` constructor

**Sources:** [rag_apps/llamaIndex_starter/README.md:15-26](), [rag_apps/llamaIndex_starter/main.py:8,12]()

## File Structure

The starter consists of two primary files:

| File | Purpose |
|------|---------|
| `main.py` | Demonstrates all four interaction patterns with working examples |
| `README.md` | Provides setup instructions and API documentation |

**Sources:** [rag_apps/llamaIndex_starter/main.py:1-45](), [rag_apps/llamaIndex_starter/README.md:1-83]()

---

# Page: Simple AI Agents and Framework Examples

# Simple AI Agents and Framework Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb](simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb)
- [simple_ai_agents/agno_ai_examples/README.md](simple_ai_agents/agno_ai_examples/README.md)

</details>



This section covers foundational AI agent implementations using the Agno framework, demonstrating three core patterns: basic web-enabled agents, knowledge-enhanced agents with vector databases, and multi-agent coordination systems. These examples serve as practical templates for building AI agents with varying levels of complexity and specialization.

For advanced multi-agent systems with complex workflows, see [Advanced AI Agents](#2). For Model Context Protocol implementations, see [MCP Agents](#3). For document processing and RAG applications, see [RAG Applications](#4).

## Agent Architecture Patterns

The Agno framework provides three primary architectural patterns for building AI agents, each with increasing complexity and capability.

```mermaid
graph TB
    subgraph "Basic Agent Pattern"
        BasicAgent["Agent"]
        BasicModel["Nebius Model"]
        BasicTool["DuckDuckGoTools"]
        BasicAgent --> BasicModel
        BasicAgent --> BasicTool
    end
    
    subgraph "Knowledge-Enhanced Agent Pattern" 
        KnowledgeAgent["Agent"]
        KnowledgeModel["Nebius Model"]
        KnowledgeTools["DuckDuckGoTools"]
        KnowledgeBase["PDFUrlKnowledgeBase"]
        VectorDB["CouchbaseSearch"]
        Embedder["OpenAIEmbedder"]
        
        KnowledgeAgent --> KnowledgeModel
        KnowledgeAgent --> KnowledgeTools
        KnowledgeAgent --> KnowledgeBase
        KnowledgeBase --> VectorDB
        VectorDB --> Embedder
    end
    
    subgraph "Multi-Agent System Pattern"
        Coordinator["Agent (Coordinator)"]
        WebAgent["Agent (Web Specialist)"]
        FinanceAgent["Agent (Finance Specialist)"]
        CoordModel["Nebius Model"]
        WebModel["Nebius Model"] 
        FinanceModel["Nebius Model"]
        WebTools["DuckDuckGoTools"]
        FinanceTools["YFinanceTools"]
        
        Coordinator --> CoordModel
        Coordinator --> WebAgent
        Coordinator --> FinanceAgent
        WebAgent --> WebModel
        WebAgent --> WebTools
        FinanceAgent --> FinanceModel
        FinanceAgent --> FinanceTools
    end
```

Sources: [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:107-122](), [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:302-341](), [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:416-460]()

## Core Agent Components

The fundamental building blocks of Agno agents map to specific code entities that handle different aspects of agent functionality.

```mermaid
graph LR
    subgraph "Core Components"
        Agent["agno.agent.Agent"]
        Model["agno.models.nebius.Nebius"]
        Tools["Tool Classes"]
        Knowledge["Knowledge Components"]
        VectorDB["Vector Database"]
    end
    
    subgraph "Tool Implementations"
        DuckDuckGo["agno.tools.duckduckgo.DuckDuckGoTools"]
        YFinance["agno.tools.yfinance.YFinanceTools"]
    end
    
    subgraph "Knowledge System"
        PDFKnowledge["agno.knowledge.pdf_url.PDFUrlKnowledgeBase"]
        CouchbaseDB["agno.vectordb.couchbase.CouchbaseSearch"]
        OpenAIEmbed["agno.embedder.openai.OpenAIEmbedder"]
    end
    
    Agent --> Model
    Agent --> Tools
    Agent --> Knowledge
    Tools --> DuckDuckGo
    Tools --> YFinance
    Knowledge --> PDFKnowledge
    Knowledge --> VectorDB
    VectorDB --> CouchbaseDB
    VectorDB --> OpenAIEmbed
```

Sources: [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:108-111](), [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:282-287](), [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:411-414]()

## Basic Web-Enabled Agent

The simplest agent pattern combines the `Agent` class with `Nebius` model and `DuckDuckGoTools` for web search capabilities.

| Component | Implementation | Configuration |
|-----------|---------------|---------------|
| Model | `Nebius` | `meta-llama/Llama-3.3-70B-Instruct` |
| Tools | `DuckDuckGoTools` | Default search parameters |
| Output | Markdown rendering | `markdown=True` |

The basic agent initialization follows this pattern:

```python
agent = Agent(
    model=Nebius(
        id="meta-llama/Llama-3.3-70B-Instruct",
        api_key=os.getenv("NEBIUS_API_KEY")
    ),
    tools=[DuckDuckGoTools()],
    markdown=True
)
```

Sources: [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:112-122]()

## Knowledge-Enhanced Agent Architecture

The knowledge-enhanced pattern extends the basic agent with specialized domain knowledge through `PDFUrlKnowledgeBase` and vector search via `CouchbaseSearch`.

```mermaid
graph TB
    subgraph "Knowledge Pipeline"
        PDF["PDF Source"]
        PDFLoader["PDFUrlKnowledgeBase"]
        VectorStore["CouchbaseSearch"]
        SearchIndex["vector_search_fts_index"]
        Embeddings["OpenAIEmbedder"]
    end
    
    subgraph "Agent System"
        KnowAgent["Agent"]
        SearchTool["search_knowledge_base"]
        WebTool["duckduckgo_search"]
        Model["Nebius Model"]
    end
    
    PDF --> PDFLoader
    PDFLoader --> VectorStore
    VectorStore --> SearchIndex
    VectorStore --> Embeddings
    KnowAgent --> SearchTool
    KnowAgent --> WebTool
    KnowAgent --> Model
    SearchTool --> VectorStore
```

### Vector Database Configuration

The `CouchbaseSearch` configuration requires specific parameters for proper vector storage and retrieval:

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `bucket_name` | `"recipe_bucket"` | Couchbase bucket identifier |
| `scope_name` | `"recipe_scope"` | Document scope within bucket |
| `collection_name` | `"recipes"` | Collection for recipe documents |
| `search_index` | `"vector_search_fts_index"` | Full-text search index name |
| `embedder` | `OpenAIEmbedder` | Vector embedding generation |
| `dimensions` | `3072` | Embedding vector dimensions |

Sources: [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:316-334](), [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:286-300]()

## Multi-Agent Coordination System

The multi-agent pattern implements specialized agents that coordinate through task delegation. The coordinator agent manages two specialist agents: `web_agent` and `finance_agent`.

### Agent Specialization Table

| Agent Role | Model | Tools | Specialization |
|------------|-------|-------|----------------|
| Web Agent | `Nebius` 70B | `DuckDuckGoTools` | General web search and information retrieval |
| Finance Agent | `Nebius` 70B | `YFinanceTools` | Stock data, analyst recommendations, company info |
| Coordinator | `Nebius` 70B | Agent team | Task delegation and result synthesis |

### Task Delegation Flow

```mermaid
sequenceDiagram
    participant User
    participant Coordinator as "agent_team (Coordinator)"
    participant WebAgent as "web_agent" 
    participant FinanceAgent as "finance_agent"
    participant Tools as "External APIs"
    
    User->>Coordinator: "Market outlook for AI semiconductors?"
    Coordinator->>WebAgent: transfer_task_to_web_agent()
    Coordinator->>FinanceAgent: transfer_task_to_finance_agent()
    
    WebAgent->>Tools: duckduckgo_search()
    FinanceAgent->>Tools: YFinanceTools API calls
    
    WebAgent-->>Coordinator: Market analysis results
    FinanceAgent-->>Coordinator: Stock price data
    
    Coordinator->>User: Synthesized response with tables
```

### Finance Agent Tool Configuration

The `YFinanceTools` provides multiple financial data capabilities:

```python
tools=[YFinanceTools(
    stock_price=True, 
    analyst_recommendations=True, 
    company_info=True
)]
```

Sources: [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:440-444](), [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:447-460]()

## Implementation Examples

The notebook demonstrates three concrete implementations with specific use cases and configurations.

### Basic Agent Query Example

The basic agent handles general queries using web search:
- Query: `"How are the golden state warriors doing this 2024-2025 season?"`
- Tool call: `duckduckgo_search(query=Golden State Warriors 2024-2025 season, max_results=5)`
- Response includes web search results with source attribution

### Knowledge Agent Query Examples

The Thai cuisine expert agent demonstrates knowledge base integration:
- Query 1: `"How do I make chicken and galangal in coconut milk soup"`
- Query 2: `"What is the history of Thai curry?"`
- Tool calls: `search_knowledge_base()` followed by `duckduckgo_search()` for supplementary information

### Multi-Agent System Query Example

The coordinator agent delegates tasks to specialists:
- Query: `"What's the market outlook and financial performance of AI semiconductor companies?"`
- Delegation: `transfer_task_to_web_agent()` and `transfer_task_to_finance_agent()`
- Result synthesis includes formatted tables and multiple data sources

Sources: [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:121](), [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:349-350](), [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:461]()

---

# Page: Agno Framework Examples

# Agno Framework Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb](simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb)
- [simple_ai_agents/agno_ai_examples/README.md](simple_ai_agents/agno_ai_examples/README.md)

</details>



This document covers comprehensive examples of the Agno framework for building AI agents with different capabilities and architectures. The examples demonstrate three core patterns: simple agents with tool integration, agents with specialized knowledge bases, and multi-agent collaborative systems.

For information about other AI frameworks and starter templates, see [Starter Templates and Framework Integration](#6).

## Framework Architecture Overview

The Agno framework provides a structured approach to building AI agents with modular components for models, tools, knowledge bases, and vector storage. The examples utilize Nebius AI as the primary LLM provider and integrate with various external services.

```mermaid
graph TD
    subgraph "Agno Framework Core"
        Agent["Agent"]
        Nebius["Nebius"]
        Tools["Tools[]"]
        Knowledge["Knowledge"]
        VectorDB["VectorDB"]
    end
    
    subgraph "External Services"
        NebiusAPI["Nebius API<br/>meta-llama/Llama-3.3-70B-Instruct"]
        DuckDuckGo["DuckDuckGoTools"]
        YFinance["YFinanceTools"]
        OpenAIEmbed["OpenAIEmbedder"]
        CouchbaseDB["CouchbaseSearch"]
    end
    
    Agent --> Nebius
    Agent --> Tools
    Agent --> Knowledge
    Knowledge --> VectorDB
    
    Nebius --> NebiusAPI
    Tools --> DuckDuckGo
    Tools --> YFinance
    VectorDB --> CouchbaseDB
    VectorDB --> OpenAIEmbed
```

Sources: [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:108-122]()

## Simple Agent with Web Search

The basic agent pattern demonstrates tool integration using `DuckDuckGoTools` for web search capabilities. The agent uses the `Nebius` model with the `meta-llama/Llama-3.3-70B-Instruct` configuration.

```mermaid
graph LR
    subgraph "Simple Agent Flow"
        UserQuery["User Query:<br/>'How are the golden state warriors doing?'"]
        AgentCore["Agent<br/>(Nebius model)"]
        SearchTool["DuckDuckGoTools.duckduckgo_search()"]
        Response["Formatted Response"]
    end
    
    UserQuery --> AgentCore
    AgentCore --> SearchTool
    SearchTool --> AgentCore
    AgentCore --> Response
```

### Key Components

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| `Agent` | Core framework class | Orchestrates model and tool interactions |
| `Nebius` | `meta-llama/Llama-3.3-70B-Instruct` | Primary language model |
| `DuckDuckGoTools` | Web search integration | Information retrieval tool |

The agent configuration enables markdown output and streaming responses for real-time interaction.

Sources: [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:107-122]()

## Knowledge Base Agent

The knowledge base agent extends the simple pattern by incorporating domain-specific knowledge through PDF documents and vector search capabilities. This example creates a Thai cuisine expert using a specialized knowledge base.

```mermaid
graph TD
    subgraph "Knowledge Base Agent Architecture"
        UserQuery["User Query:<br/>'How do I make chicken and galangal soup?'"]
        AgentController["Agent<br/>(Thai cuisine expert)"]
        KnowledgeSearch["search_knowledge_base()"]
        WebSearch["duckduckgo_search()"]
        
        subgraph "Knowledge System"
            PDFSource["PDFUrlKnowledgeBase<br/>ThaiRecipes.pdf"]
            VectorStore["CouchbaseSearch<br/>recipe_bucket.recipe_scope.recipes"]
            Embedder["OpenAIEmbedder<br/>text-embedding-3-large"]
        end
    end
    
    UserQuery --> AgentController
    AgentController --> KnowledgeSearch
    AgentController --> WebSearch
    KnowledgeSearch --> PDFSource
    PDFSource --> VectorStore
    VectorStore --> Embedder
```

### Knowledge Base Configuration

The agent uses `PDFUrlKnowledgeBase` with the following configuration:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `urls` | `https://agno-public.s3.amazonaws.com/recipes/ThaiRecipes.pdf` | Source document |
| `bucket_name` | `recipe_bucket` | Couchbase storage bucket |
| `collection_name` | `recipes` | Document collection |
| `search_index` | `vector_search_fts_index` | Full-text search index |
| `embedder` | `OpenAIEmbedder` with `text-embedding-3-large` | Vector embedding model |
| `dimensions` | `3072` | Embedding vector dimensions |

The agent prioritizes knowledge base results over web search through specific instructions.

Sources: [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:279-351]()

## Multi-Agent System

The multi-agent system demonstrates collaborative agent architecture where specialized agents work together under a coordinator. The system includes a web search agent, finance agent, and coordinator agent.

```mermaid
graph TD
    subgraph "Multi-Agent System"
        UserQuery["User Query:<br/>'Market outlook for AI semiconductor companies?'"]
        Coordinator["Agent Team<br/>(Coordinator)"]
        
        subgraph "Specialized Agents"
            WebAgent["Web Agent<br/>DuckDuckGoTools"]
            FinanceAgent["Finance Agent<br/>YFinanceTools"]
        end
        
        subgraph "Tool Delegation"
            WebTask["transfer_task_to_web_agent()"]
            FinanceTask["transfer_task_to_finance_agent()"]
        end
        
        FinalResponse["Comprehensive Response<br/>with market data and stock prices"]
    end
    
    UserQuery --> Coordinator
    Coordinator --> WebTask
    Coordinator --> FinanceTask
    WebTask --> WebAgent
    FinanceTask --> FinanceAgent
    WebAgent --> Coordinator
    FinanceAgent --> Coordinator
    Coordinator --> FinalResponse
```

### Agent Specialization

Each agent in the system has specific capabilities:

| Agent | Model | Tools | Instructions |
|-------|-------|-------|-------------|
| `web_agent` | `meta-llama/Llama-3.3-70B-Instruct` | `DuckDuckGoTools` | "Always include sources" |
| `finance_agent` | `meta-llama/Llama-3.3-70B-Instruct` | `YFinanceTools` | "Use tables to display data" |
| `agent_team` | `meta-llama/Llama-3.3-70B-Instruct` | Team coordination | "Always include sources, Use tables" |

The `YFinanceTools` configuration enables multiple financial data capabilities:
- `stock_price=True`
- `analyst_recommendations=True` 
- `company_info=True`

Sources: [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:410-462]()

## Integration Components

### Model Integration

All agents use the `Nebius` class for LLM integration:

```python
model=Nebius(
    id="meta-llama/Llama-3.3-70B-Instruct",
    api_key=os.getenv("NEBIUS_API_KEY")
)
```

### Vector Database Integration

The knowledge base agent uses `CouchbaseSearch` with authentication:

```python
auth = PasswordAuthenticator(username, password)
cluster_options = ClusterOptions(auth)
cluster_options.apply_profile(KnownConfigProfiles.WanDevelopment)
```

### Tool Integration Patterns

The framework supports multiple tool integration patterns:
- Direct tool assignment: `tools=[DuckDuckGoTools()]`
- Parameterized tools: `YFinanceTools(stock_price=True, analyst_recommendations=True, company_info=True)`
- Agent-as-tool: `team=[web_agent, finance_agent]`

Sources: [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:292-334](), [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:439-441](), [simple_ai_agents/agno_ai_examples/Agents_Agno.ipynb:448-449]()

---

# Page: Human-in-the-Loop Agent

# Human-in-the-Loop Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simple_ai_agents/human_in_the_loop_agent/.env.example](simple_ai_agents/human_in_the_loop_agent/.env.example)
- [simple_ai_agents/human_in_the_loop_agent/README.md](simple_ai_agents/human_in_the_loop_agent/README.md)
- [simple_ai_agents/human_in_the_loop_agent/human_in_the_loop.gif](simple_ai_agents/human_in_the_loop_agent/human_in_the_loop.gif)
- [simple_ai_agents/human_in_the_loop_agent/main.py](simple_ai_agents/human_in_the_loop_agent/main.py)
- [simple_ai_agents/human_in_the_loop_agent/requirements.txt](simple_ai_agents/human_in_the_loop_agent/requirements.txt)

</details>



This document covers the Human-in-the-Loop (HITL) agent implementation that demonstrates interactive AI agent workflows with user approval and retry mechanisms. The system uses the Agno framework with pre-execution hooks to pause agent operations and request human validation before tool execution.

For broader Agno framework examples and multi-agent systems, see [Agno Framework Examples](#5.1). For automated content generation without human intervention, see [Newsletter Generation Agent](#5.3).

## Purpose and Architecture

The Human-in-the-Loop Agent serves as a demonstration of controlled AI execution where human oversight governs every tool invocation. The system implements safety mechanisms through pre-execution hooks that interrupt the agent workflow to request user approval.

## Core Components

### Agent Configuration

The system centers around an `Agent` instance configured with three demonstration tools and a shared pre-hook mechanism:

```mermaid
graph TB
    subgraph "Agent Configuration"
        A[Agent] --> M["Nebius LLM Model"]
        A --> T1["get_fact Tool"]
        A --> T2["get_quote Tool"] 
        A --> T3["get_joke Tool"]
        
        T1 --> PH["pre_hook Function"]
        T2 --> PH
        T3 --> PH
    end
    
    subgraph "User Interaction"
        PH --> UI["Rich Console Interface"]
        UI --> P["User Prompt"]
        P --> D1["Continue (y)"]
        P --> D2["Cancel (n)"]
        P --> D3["Retry (retry)"]
    end
    
    subgraph "Control Flow"
        D1 --> EX["Tool Execution"]
        D2 --> SA["StopAgentRun Exception"]
        D3 --> RA["RetryAgentRun Exception"]
        RA --> RC["Retry Counter Check"]
        RC --> MR["Max Retries Reached"] 
        MR --> SA
    end
```

Sources: [simple_ai_agents/human_in_the_loop_agent/main.py:63-87](), [simple_ai_agents/human_in_the_loop_agent/main.py:17-46]()

### Pre-Hook Mechanism

The `pre_hook` function implements the core human-in-the-loop functionality by intercepting tool calls before execution:

| Component | Function | Implementation |
|-----------|----------|----------------|
| `FunctionCall` | Represents pending tool execution | Passed to pre-hook with function name and arguments |
| `Rich Console` | User interface management | Stops/starts live display for clean prompting |
| `Prompt.ask` | User decision collection | Offers continue/cancel/retry options |
| Exception Handling | Control flow management | `StopAgentRun` for cancellation, `RetryAgentRun` for retries |

### Execution Flow

```mermaid
sequenceDiagram
    participant U as "User"
    participant A as "Agent"
    participant PH as "pre_hook"
    participant C as "Console"
    participant T as "Tool"
    
    U->>A: "Share something fun!"
    A->>T: Prepare tool call
    T->>PH: pre_hook(FunctionCall)
    PH->>C: Stop live display
    PH->>U: Show tool details + prompt
    
    alt User chooses 'y'
        U->>PH: Continue
        PH->>C: Restart live display
        PH->>T: Proceed with execution
        T->>A: Return result
        A->>U: Display formatted response
    
    else User chooses 'n'
        U->>PH: Cancel
        PH->>A: raise StopAgentRun
        A->>U: "I don't have any tool calls to make."
    
    else User chooses 'retry'
        U->>PH: Retry
        PH->>A: raise RetryAgentRun
        A->>A: Retry logic with new prompt
        Note over A: Max 3 retries before stopping
    end
```

Sources: [simple_ai_agents/human_in_the_loop_agent/main.py:18-46](), [simple_ai_agents/human_in_the_loop_agent/main.py:89-91]()

## Tool Implementation

### Tool Definitions

Each tool is decorated with the shared `pre_hook` function and implements a simple iterator pattern:

```mermaid
graph LR
    subgraph "Tool Architecture"
        GF["get_fact(fact: str)"] --> IT1["Iterator[str]"]
        GQ["get_quote(quote: str)"] --> IT2["Iterator[str]"]
        GJ["get_joke(joke: str)"] --> IT3["Iterator[str]"]
    end
    
    subgraph "Decoration Pattern"
        D["@tool(pre_hook=pre_hook)"] --> GF
        D --> GQ  
        D --> GJ
    end
    
    subgraph "Response Processing"
        IT1 --> YF["yield fact"]
        IT2 --> YQ["yield quote"]
        IT3 --> YJ["yield joke"]
    end
```

Sources: [simple_ai_agents/human_in_the_loop_agent/main.py:48-61]()

### Retry Counter Management

The system maintains a mutable retry counter using a dictionary to track retry attempts across function calls:

| Variable | Purpose | Scope |
|----------|---------|--------|
| `MAX_RETRIES` | Maximum allowed retry attempts (3) | Global constant |
| `retry_counter` | Mutable retry count tracker | Global state |
| Reset Logic | Counter reset on user approval | Per approval cycle |

Sources: [simple_ai_agents/human_in_the_loop_agent/main.py:14-15](), [simple_ai_agents/human_in_the_loop_agent/main.py:37-46]()

## LLM Integration

### Model Configuration

The agent uses Nebius as the LLM provider with specific model and API configuration:

```mermaid
graph TB
    subgraph "LLM Configuration"
        N["Nebius Provider"] --> M["meta-llama/Llama-3.3-70B-Instruct"]
        N --> K["NEBIUS_API_KEY from environment"]
        M --> A["Agent Instance"]
        A --> I["Instruction Set"]
    end
    
    subgraph "Response Formatting"
        I --> R1["Facts: 'Here's an interesting fact: '"]
        I --> R2["Quotes: 'Here's a motivational quote: '"]
        I --> R3["Jokes: 'Here's a joke: '"]
    end
```

Sources: [simple_ai_agents/human_in_the_loop_agent/main.py:83-86](), [simple_ai_agents/human_in_the_loop_agent/main.py:66-80]()

## User Interface

### Console Interaction

The system uses Rich console for enhanced terminal interaction with live display management:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| Live Display Control | `console._live.stop()` / `start()` | Clean prompt presentation |
| Rich Formatting | Bold, cyan, colored text | Visual emphasis and clarity |
| Choice Validation | `choices=["y", "n", "retry"]` | Constrained user input |
| Default Handling | `default="y"` | Streamlined interaction |

Sources: [simple_ai_agents/human_in_the_loop_agent/main.py:19-31](), [simple_ai_agents/human_in_the_loop_agent/main.py:8-12]()

## Dependencies and Setup

### Required Dependencies

The system requires specific packages for operation:

```mermaid
graph TB
    subgraph "Core Dependencies"
        AG["agno"] --> AF["Agent Framework"]
        OA["openai"] --> LC["LLM Communication"]
        RI["rich"] --> UI["Terminal UI"]
    end
    
    subgraph "Environment Configuration"
        ENV[".env file"] --> NAK["NEBIUS_API_KEY"]
        NAK --> NM["Nebius Model Access"]
    end
    
    subgraph "Python Requirements"
        PY["Python 3.10+"] --> RT["Runtime Environment"]
    end
```

Sources: [simple_ai_agents/human_in_the_loop_agent/requirements.txt:1-3](), [simple_ai_agents/human_in_the_loop_agent/.env.example:1]()

## Exception Handling

The system uses Agno's built-in exceptions for control flow management:

| Exception | Trigger | Result |
|-----------|---------|--------|
| `StopAgentRun` | User cancellation or max retries | Agent stops with message |
| `RetryAgentRun` | User requests retry | Agent attempts new execution |
| Retry Limit | Counter reaches `MAX_RETRIES` | Automatic stop with error message |

Sources: [simple_ai_agents/human_in_the_loop_agent/main.py:33-43](), [simple_ai_agents/human_in_the_loop_agent/main.py:4]()

---

# Page: Newsletter Generation Agent

# Newsletter Generation Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simple_ai_agents/newsletter_agent/.env.example](simple_ai_agents/newsletter_agent/.env.example)
- [simple_ai_agents/newsletter_agent/README.md](simple_ai_agents/newsletter_agent/README.md)
- [simple_ai_agents/newsletter_agent/app.py](simple_ai_agents/newsletter_agent/app.py)
- [simple_ai_agents/newsletter_agent/demo.gif](simple_ai_agents/newsletter_agent/demo.gif)
- [simple_ai_agents/newsletter_agent/main.py](simple_ai_agents/newsletter_agent/main.py)
- [simple_ai_agents/newsletter_agent/requirements.txt](simple_ai_agents/newsletter_agent/requirements.txt)

</details>



This document covers the Newsletter Generation Agent system, an AI-powered application that automatically generates professional newsletters by researching web content and synthesizing it into structured newsletter format. The system uses the Agno framework with Nebius AI for content generation and Firecrawl for web scraping and content extraction.

For information about other content generation systems, see [Reasoning Agent](#5.4). For human oversight mechanisms, see [Human-in-the-Loop Agent](#5.2).

## System Architecture

The Newsletter Generation Agent follows a multi-layer architecture combining AI agent orchestration, web scraping, and user interface components.

### High-Level Component Architecture

```mermaid
graph TD
    UI[StreamlitApp] --> NG[NewsletterGenerator]
    NG --> NA[newsletter_agent]
    NA --> NM[Nebius]
    NA --> FCT[FirecrawlTools]
    NA --> SS[SqliteStorage]
    
    FCT --> API1[Firecrawl_API]
    NM --> API2[Nebius_API]
    SS --> DB[(newsletter_agent.db)]
    
    UI --> ENV[Environment_Variables]
    ENV --> API1
    ENV --> API2
```

Sources: [simple_ai_agents/newsletter_agent/main.py:1-171](), [simple_ai_agents/newsletter_agent/app.py:1-174]()

### Agent Workflow and Tool Integration

```mermaid
graph LR
    subgraph "Agent_Execution_Flow"
        START[Topic_Input] --> SEARCH[firecrawl_search]
        SEARCH --> EXTRACT[Content_Extraction]
        EXTRACT --> ANALYZE[Content_Analysis]
        ANALYZE --> GENERATE[Newsletter_Generation]
        GENERATE --> FORMAT[Markdown_Formatting]
    end
    
    subgraph "FirecrawlTools_Configuration"
        SEARCH --> PARAMS[search_params]
        PARAMS --> LIMIT[limit_2]
        PARAMS --> TBS[tbs_qdr_w]
        PARAMS --> FORMATS[formats_markdown_links]
    end
    
    subgraph "Agent_Instructions"
        ANALYZE --> DISCOVERY[Initial_Research_Discovery]
        ANALYZE --> PROCESSING[Content_Analysis_Processing]
        ANALYZE --> ORGANIZATION[Content_Organization_Structure]
        ANALYZE --> CREATION[Newsletter_Creation]
    end
```

Sources: [simple_ai_agents/newsletter_agent/main.py:29-144](), [simple_ai_agents/newsletter_agent/main.py:58-110]()

## Core Agent Implementation

The `newsletter_agent` is configured as an Agno Agent with specific tools and instructions for newsletter generation.

### Agent Configuration

The agent uses Nebius AI with the Meta-Llama-3.1-70B-Instruct model and is configured with detailed instructions for research and content generation:

```python
newsletter_agent = Agent(
    model=Nebius(id="meta-llama/Meta-Llama-3.1-70B-Instruct"),
    tools=[FirecrawlTools(search=True, formats=["markdown", "links"])],
    storage=SqliteStorage(table_name="newsletter_agent", db_file="tmp/newsletter_agent.db")
)
```

The agent follows a structured four-phase process:
1. **Initial Research & Discovery** - Using `firecrawl_search` to find recent articles
2. **Content Analysis & Processing** - Extracting key insights and evaluating credibility
3. **Content Organization & Structure** - Grouping information by theme and significance
4. **Newsletter Creation** - Following a predefined template structure

Sources: [simple_ai_agents/newsletter_agent/main.py:30-44](), [simple_ai_agents/newsletter_agent/main.py:58-110]()

### Newsletter Generation Function

The `NewsletterGenerator` function serves as the main entry point with configurable parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `topic` | str | - | Topic for newsletter generation |
| `search_limit` | int | 5 | Maximum articles to analyze |
| `time_range` | str | "qdr:w" | Time range for article search |

The function dynamically updates the agent's search parameters and handles error management with logging.

Sources: [simple_ai_agents/newsletter_agent/main.py:146-171]()

## External Service Integration

### Firecrawl Integration

The system integrates with Firecrawl for web scraping and content extraction:

```mermaid
graph TD
    subgraph "FirecrawlTools_Configuration"
        FCT[FirecrawlTools] --> SEARCH_ENABLED[search_True]
        FCT --> FORMATS[formats_markdown_links]
        FCT --> SEARCH_PARAMS[search_params]
        
        SEARCH_PARAMS --> LIMIT[limit_2]
        SEARCH_PARAMS --> TBS[tbs_qdr_w]
    end
    
    subgraph "API_Integration"
        FCT --> API_KEY[FIRECRAWL_API_KEY]
        API_KEY --> ENV_VAR[Environment_Variable]
    end
    
    subgraph "Search_Capabilities"
        SEARCH_ENABLED --> WEB_SEARCH[Web_Content_Search]
        WEB_SEARCH --> CONTENT_EXTRACT[Content_Extraction]
        CONTENT_EXTRACT --> MARKDOWN_FORMAT[Markdown_Conversion]
    end
```

Sources: [simple_ai_agents/newsletter_agent/main.py:35-43](), [simple_ai_agents/newsletter_agent/main.py:20-27]()

### Nebius AI Integration

The system uses Nebius AI for content generation and analysis:

- **Model**: `meta-llama/Meta-Llama-3.1-70B-Instruct`
- **API Key Management**: Environment variable `NEBIUS_API_KEY`
- **Features**: Markdown output, tool call visibility, datetime injection

Sources: [simple_ai_agents/newsletter_agent/main.py:31-33]()

## Streamlit User Interface

### Application Structure

The Streamlit interface provides an interactive web frontend for newsletter generation:

```mermaid
graph TD
    subgraph "Streamlit_App_Structure"
        APP[app.py] --> CONFIG[st.set_page_config]
        APP --> SIDEBAR[Sidebar_Components]
        APP --> MAIN[Main_Content_Area]
        APP --> GENERATE[generate_newsletter]
    end
    
    subgraph "Sidebar_Components"
        SIDEBAR --> API_KEYS[API_Key_Inputs]
        SIDEBAR --> EXAMPLES[Example_Topics]
        API_KEYS --> FIRECRAWL_KEY[firecrawl_api_key]
        API_KEYS --> NEBIUS_KEY[nebius_api_key]
    end
    
    subgraph "Main_Content_Area"
        MAIN --> TOPIC_INPUT[topic_input]
        MAIN --> SEARCH_LIMIT[search_limit]
        MAIN --> TIME_RANGE[time_range]
        MAIN --> GENERATE_BTN[Generate_Button]
    end
    
    subgraph "Newsletter_Generation"
        GENERATE --> VALIDATION[Input_Validation]
        VALIDATION --> CALL_GENERATOR[NewsletterGenerator]
        CALL_GENERATOR --> DISPLAY[Display_Content]
        DISPLAY --> DOWNLOAD[Download_Button]
    end
```

Sources: [simple_ai_agents/newsletter_agent/app.py:18-174]()

### User Interface Components

The interface includes several key components:

1. **API Key Management** - Secure input fields for Firecrawl and Nebius API keys
2. **Topic Selection** - Text input with predefined example topics
3. **Search Configuration** - Number input for article limit and selectbox for time range
4. **Generation Controls** - Primary button for newsletter generation
5. **Output Management** - Content display and markdown download functionality

Example topics include:
- "What happened in the world of AI this week?"
- "What are the latest trends in AI?"
- "Tell the Recent Model Releases"
- "Recap of Google I/O 2025"

Sources: [simple_ai_agents/newsletter_agent/app.py:52-57](), [simple_ai_agents/newsletter_agent/app.py:94-174]()

## Newsletter Template Structure

The system generates newsletters following a standardized template structure defined in the agent's `expected_output`:

```markdown
# ${Compelling Subject Line}

## Welcome
{Engaging hook and context}

## ${Main Story}
{Key insights and analysis}
{Expert quotes and statistics}

## Featured Content
{Deeper exploration}
{Real-world examples}

## Quick Updates
{Actionable insights}
{Expert recommendations}

## This Week's Highlights
- {Notable update 1}
- {Important news 2}
- {Key development 3}

## Sources & Further Reading
{Properly attributed sources with links}
```

Sources: [simple_ai_agents/newsletter_agent/main.py:111-136]()

## Configuration and Deployment

### Environment Variables

The system requires two API keys configured as environment variables:

| Variable | Purpose | Source |
|----------|---------|--------|
| `FIRECRAWL_API_KEY` | Web scraping and content extraction | Firecrawl service |
| `NEBIUS_API_KEY` | AI model access | Nebius AI platform |

### Dependencies

Core dependencies include:

- **streamlit** - Web interface framework
- **python-dotenv** - Environment variable management
- **agno** - AI agent framework
- **asyncio** - Asynchronous operations support

Sources: [simple_ai_agents/newsletter_agent/requirements.txt:1-4](), [simple_ai_agents/newsletter_agent/.env.example:1-2]()

### Storage Configuration

The system uses SQLite for conversation history storage:

- **Table**: `newsletter_agent`
- **Database File**: `tmp/newsletter_agent.db`
- **Storage Class**: `SqliteStorage` from Agno framework

Sources: [simple_ai_agents/newsletter_agent/main.py:140-143]()

---

# Page: Reasoning Agent

# Reasoning Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simple_ai_agents/reasoning_agent/README.md](simple_ai_agents/reasoning_agent/README.md)
- [simple_ai_agents/reasoning_agent/image.png](simple_ai_agents/reasoning_agent/image.png)
- [simple_ai_agents/reasoning_agent/main.py](simple_ai_agents/reasoning_agent/main.py)

</details>



This document covers the Reasoning Agent system, a specialized AI agent that demonstrates structured logical reasoning capabilities for financial advisory tasks. The system showcases how to implement step-by-step reasoning using the Agno framework with explicit tool calls and transparent decision-making processes.

For more complex multi-agent systems, see [Agno Framework Examples](#5.1). For simple calendar-based agents, see [Calendar Scheduling Agent](#5.5).

## System Architecture Overview

The Reasoning Agent implements a single-agent architecture focused on demonstrating transparent reasoning capabilities for domain-specific expertise.

### Agent System Architecture

```mermaid
graph TD
    subgraph "reasoning_agent System"
        MainPy["main.py<br/>Entry Point"] --> AgentInstance["reasoning_agent<br/>Agent Instance"]
        
        subgraph "Agno Framework Integration"
            AgentInstance --> AgentClass["Agent<br/>from agno.agent"]
            AgentClass --> NebiusModel["Nebius<br/>meta-llama/Llama-3.3-70B-Instruct"]
            AgentClass --> ReasoningTools["ReasoningTools<br/>from agno.tools.reasoning"]
        end
        
        subgraph "Configuration Components"
            AgentInstance --> Instructions["instructions<br/>Financial Advisor Prompt"]
            AgentInstance --> StreamConfig["stream_intermediate_steps=True<br/>show_tool_calls=True"]
        end
        
        subgraph "Runtime Execution"
            AgentInstance --> PrintResponse["print_response()<br/>Stream Output"]
            PrintResponse --> ReasoningOutput["Step-by-step Analysis<br/>Tool Calls Visible"]
        end
    end
    
    subgraph "External Dependencies"
        EnvFile[".env<br/>NEBIUS_API_KEY"]
        DotEnv["python-dotenv<br/>Environment Loading"]
    end
    
    MainPy --> EnvFile
    MainPy --> DotEnv
```

Sources: [simple_ai_agents/reasoning_agent/main.py:1-58](), [simple_ai_agents/reasoning_agent/README.md:1-61]()

### Component Integration Flow

```mermaid
graph LR
    subgraph "Input Processing"
        UserPrompt["User Prompt<br/>Investment Query"] --> AgentProcess["reasoning_agent.print_response()"]
    end
    
    subgraph "Agent Processing Pipeline"
        AgentProcess --> ModelCall["Nebius LLM<br/>Llama-3.3-70B-Instruct"]
        ModelCall --> ReasoningToolsExec["ReasoningTools<br/>add_instructions=True"]
        ReasoningToolsExec --> StructuredThinking["Structured Reasoning<br/>Step-by-step Analysis"]
    end
    
    subgraph "Output Generation"
        StructuredThinking --> IntermediateSteps["Intermediate Steps<br/>stream_intermediate_steps"]
        IntermediateSteps --> ToolCallsDisplay["Tool Calls Display<br/>show_tool_calls"]
        ToolCallsDisplay --> MarkdownOutput["Markdown Output<br/>markdown=True"]
    end
```

Sources: [simple_ai_agents/reasoning_agent/main.py:10-53](), [simple_ai_agents/reasoning_agent/main.py:55-58]()

## Core Implementation Details

The Reasoning Agent is implemented as a single Python module with explicit configuration for financial advisory reasoning.

### Agent Configuration

| Configuration Parameter | Value | Purpose |
|------------------------|-------|---------|
| `model` | `Nebius(meta-llama/Llama-3.3-70B-Instruct)` | Large language model for reasoning |
| `tools` | `[ReasoningTools(add_instructions=True)]` | Reasoning capabilities with instructions |
| `stream_intermediate_steps` | `True` | Show reasoning process in real-time |
| `show_tool_calls` | `True` | Display tool invocations |
| `markdown` | `True` | Format output in markdown |
| `add_datetime_to_instructions` | `True` | Include temporal context |

Sources: [simple_ai_agents/reasoning_agent/main.py:10-53]()

### Key Components

The system instantiates the `reasoning_agent` object in [simple_ai_agents/reasoning_agent/main.py:10-53]() with the following key components:

- **Agent Class**: Uses `Agent` from `agno.agent` as the base reasoning framework
- **Model Integration**: Connects to `Nebius` API with the `meta-llama/Llama-3.3-70B-Instruct` model
- **Reasoning Tools**: Integrates `ReasoningTools` from `agno.tools.reasoning` with instruction enhancement
- **Environment Configuration**: Loads `NEBIUS_API_KEY` from environment using `python-dotenv`

Sources: [simple_ai_agents/reasoning_agent/main.py:2-15]()  

## Reasoning Process and Instructions

The agent implements a structured reasoning methodology specifically tailored for financial advisory tasks.

### Reasoning Framework

The `instructions` parameter in [simple_ai_agents/reasoning_agent/main.py:16-48]() defines a comprehensive reasoning framework:

#### Problem-Solving Approach
1. **Component Analysis**: Break down complex questions into parts
2. **Assumption Declaration**: Clearly state underlying assumptions  
3. **Structured Path Development**: Create logical reasoning sequences
4. **Multi-Perspective Analysis**: Consider alternative viewpoints
5. **Evidence Evaluation**: Assess supporting and contradicting information
6. **Conclusion Justification**: Draw well-supported conclusions

#### Investment-Specific Methodology
- **Risk Assessment**: Evaluate risk tolerance and investment goals
- **Option Identification**: Survey available investment vehicles
- **Portfolio Analysis**: Consider returns, risks, and diversification
- **Market Context**: Analyze current conditions and trends
- **Strategy Recommendation**: Propose balanced investment approaches

Sources: [simple_ai_agents/reasoning_agent/main.py:16-48]()

### Tool Integration

The `ReasoningTools(add_instructions=True)` configuration in [simple_ai_agents/reasoning_agent/main.py:15]() enhances the agent's reasoning capabilities by:

- Providing structured reasoning templates
- Adding explicit reasoning instructions to the model context
- Enabling transparent tool call visibility through `show_tool_calls=True`

Sources: [simple_ai_agents/reasoning_agent/main.py:15](), [simple_ai_agents/reasoning_agent/main.py:51]()

## Usage and Integration

The system provides a straightforward execution model for testing reasoning capabilities.

### Execution Flow

The main execution occurs in [simple_ai_agents/reasoning_agent/main.py:55-58]():

```python
reasoning_agent.print_response(
    "Recommend an investment strategy for a client with moderate risk tolerance",
    stream=True
)
```

This demonstrates:
- **Streaming Output**: Real-time display of reasoning steps via `stream=True`
- **Financial Domain**: Investment strategy recommendation as example use case
- **Transparent Process**: Intermediate steps and tool calls visible to user

### Dependencies and Setup

The system requires minimal dependencies as documented in [simple_ai_agents/reasoning_agent/README.md:34-47]():

- **Core Framework**: `agno` for agent orchestration
- **Environment Management**: `python-dotenv` for API key configuration
- **API Access**: Nebius API key for model access

Sources: [simple_ai_agents/reasoning_agent/main.py:55-58](), [simple_ai_agents/reasoning_agent/README.md:34-47]()

### Output Characteristics

The agent produces structured output with the following features:

- **Step-by-Step Reasoning**: Detailed breakdown of decision-making process
- **Tool Call Transparency**: Visible reasoning tool invocations
- **Markdown Formatting**: Readable output with proper formatting
- **Intermediate Steps**: Progressive reasoning display during execution

The system serves as a demonstration of transparent AI reasoning for domain-specific advisory tasks, particularly in financial planning and investment strategy development.

Sources: [simple_ai_agents/reasoning_agent/README.md:8-10](), [simple_ai_agents/reasoning_agent/main.py:50-52]()

---

# Page: Calendar Scheduling Agent

# Calendar Scheduling Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [simple_ai_agents/cal_scheduling_agent/.env.example](simple_ai_agents/cal_scheduling_agent/.env.example)
- [simple_ai_agents/cal_scheduling_agent/README.md](simple_ai_agents/cal_scheduling_agent/README.md)
- [simple_ai_agents/cal_scheduling_agent/image.png](simple_ai_agents/cal_scheduling_agent/image.png)
- [simple_ai_agents/cal_scheduling_agent/main.py](simple_ai_agents/cal_scheduling_agent/main.py)

</details>



This document covers the Cal.com integration agent that provides automated calendar scheduling capabilities through the Agno framework. The agent enables users to manage appointments, check availability, and perform booking operations via natural language interactions.

For general Agno framework examples, see [5.1](#5.1). For human-in-the-loop agent patterns, see [5.2](#5.2).

## System Architecture

The Calendar Scheduling Agent operates as a conversational AI system that bridges natural language requests with Cal.com API operations through the Agno framework.

```mermaid
graph TB
    subgraph "User Interface"
        USER["User Requests"]
        RESPONSE["Agent Responses"]
    end
    
    subgraph "Agno Framework Core"
        AGENT["Agent Class"]
        NEBIUS["Nebius Model"]
        INSTRUCTIONS["Agent Instructions"]
    end
    
    subgraph "Cal.com Integration"
        CALCOM_TOOLS["CalComTools"]
        API_OPS["API Operations"]
    end
    
    subgraph "External Services"
        CALCOM_API["Cal.com API"]
        NEBIUS_API["Nebius AI API"]
    end
    
    USER --> AGENT
    AGENT --> NEBIUS
    AGENT --> CALCOM_TOOLS
    CALCOM_TOOLS --> API_OPS
    API_OPS --> CALCOM_API
    NEBIUS --> NEBIUS_API
    AGENT --> RESPONSE
```

Sources: [simple_ai_agents/cal_scheduling_agent/main.py:1-103]()

## Core Components

### Agent Configuration

The system initializes an `Agent` instance with specific instructions and tool integrations:

```mermaid
graph LR
    subgraph "Agent Initialization"
        AGENT_NAME["name: Calendar Assistant"]
        AGENT_INSTRUCTIONS["instructions: INSTRUCTIONS"]
        AGENT_MODEL["model: Nebius"]
        AGENT_TOOLS["tools: calcom_tools"]
        AGENT_CONFIG["show_tool_calls: True<br/>tool_choice: auto<br/>markdown: True"]
    end
    
    AGENT_NAME --> AGENT_INSTANCE["Agent Instance"]
    AGENT_INSTRUCTIONS --> AGENT_INSTANCE
    AGENT_MODEL --> AGENT_INSTANCE
    AGENT_TOOLS --> AGENT_INSTANCE
    AGENT_CONFIG --> AGENT_INSTANCE
```

The agent uses the Nebius model `Qwen/Qwen3-30B-A3B` for natural language processing and the `CalComTools` for calendar operations.

Sources: [simple_ai_agents/cal_scheduling_agent/main.py:66-77]()

### CalComTools Integration

The `CalComTools` instance provides the interface to Cal.com API operations:

| Configuration | Value | Description |
|---------------|-------|-------------|
| `user_timezone` | "Asia/Kolkata" | Default timezone for operations |
| `api_key` | `CALCOM_API_KEY` env var | Cal.com API authentication |
| `event_type_id` | `CALCOM_EVENT_TYPE_ID` env var | Specific event type for bookings |

Sources: [simple_ai_agents/cal_scheduling_agent/main.py:54-58]()

## Agent Workflow and Instructions

### Booking Process Flow

The agent follows a structured three-step process for creating bookings:

```mermaid
sequenceDiagram
    participant USER as "User Request"
    participant AGENT as "Calendar Agent"
    participant CALCOM as "CalComTools"
    participant API as "Cal.com API"
    
    USER->>AGENT: "Book a call for tomorrow at 2 PM"
    AGENT->>CALCOM: get_available_slots(start_date, end_date)
    CALCOM->>API: Check availability
    API-->>CALCOM: Available slots
    CALCOM-->>AGENT: Available time slots
    AGENT->>CALCOM: create_booking(start_time, name, email)
    CALCOM->>API: Create booking request
    API-->>CALCOM: Booking confirmation
    CALCOM-->>AGENT: Booking details
    AGENT->>CALCOM: get_upcoming_bookings(email)
    CALCOM->>API: Verify booking exists
    API-->>CALCOM: Booking verification
    CALCOM-->>AGENT: Booking confirmed
    AGENT-->>USER: "Booking successfully created and verified"
```

Sources: [simple_ai_agents/cal_scheduling_agent/main.py:28-50]()

### Available Operations

The agent supports five core calendar operations through `CalComTools`:

| Operation | Function | Purpose |
|-----------|----------|---------|
| **Check Availability** | `get_available_slots(start_date, end_date)` | Find open time slots |
| **Create Booking** | `create_booking(start_time, name, email)` | Schedule new appointment |
| **View Bookings** | `get_upcoming_bookings(email)` | List existing appointments |
| **Reschedule** | `reschedule_booking(booking_uid, new_start_time, reason)` | Modify appointment time |
| **Cancel** | `cancel_booking(booking_uid, reason)` | Remove appointment |

Sources: [simple_ai_agents/cal_scheduling_agent/main.py:30-34]()

## Data Format Requirements

### Date and Time Specifications

The agent enforces specific format requirements for temporal data:

```mermaid
graph TD
    subgraph "Date Formats"
        DATE_FORMAT["Dates: YYYY-MM-DD"]
        TIME_FORMAT["Times: YYYY-MM-DDTHH:MM:SS+TZ"]
        EXAMPLE_DATE["Example: 2024-03-20"]
        EXAMPLE_TIME["Example: 2024-03-20T14:30:00+05:30"]
    end
    
    subgraph "Validation Rules"
        TIMEZONE["Timezone required in time format"]
        ISO_STANDARD["ISO 8601 compliant"]
        MANDATORY["All booking operations require exact format"]
    end
    
    DATE_FORMAT --> EXAMPLE_DATE
    TIME_FORMAT --> EXAMPLE_TIME
    TIME_FORMAT --> TIMEZONE
    TIME_FORMAT --> ISO_STANDARD
    DATE_FORMAT --> MANDATORY
```

Sources: [simple_ai_agents/cal_scheduling_agent/main.py:47-48]()

## Configuration and Environment

### Required Environment Variables

The system requires three environment variables for operation:

| Variable | Source | Usage |
|----------|--------|-------|
| `CALCOM_API_KEY` | Cal.com developer settings | API authentication |
| `CALCOM_EVENT_TYPE_ID` | Cal.com event configuration | Specific event type targeting |
| `NEBIUS_API_KEY` | Nebius AI platform | Model access authentication |

Sources: [simple_ai_agents/cal_scheduling_agent/.env.example:1-3]()

### Error Handling

The application implements error handling for initialization failures:

```mermaid
graph TD
    subgraph "Initialization Process"
        START["Application Start"]
        ENV_CHECK["Load Environment Variables"]
        CALCOM_INIT["Initialize CalComTools"]
        ERROR_HANDLE["Exception Handling"]
        EXIT["Application Exit"]
        SUCCESS["Continue Execution"]
    end
    
    START --> ENV_CHECK
    ENV_CHECK --> CALCOM_INIT
    CALCOM_INIT --> ERROR_HANDLE
    ERROR_HANDLE -->|"Missing API keys"| EXIT
    ERROR_HANDLE -->|"Success"| SUCCESS
```

Sources: [simple_ai_agents/cal_scheduling_agent/main.py:53-61]()

## Example Usage Implementation

### Booking Example Function

The `book_example_call()` function demonstrates the complete booking workflow:

```mermaid
graph LR
    subgraph "Example Workflow"
        DATE_CALC["Calculate today + tomorrow dates"]
        CHECK_SLOTS["Check available slots"]
        ATTEMPT_BOOK["Attempt specific booking"]
        VERIFY_BOOK["Verify booking creation"]
    end
    
    DATE_CALC --> CHECK_SLOTS
    CHECK_SLOTS --> ATTEMPT_BOOK  
    ATTEMPT_BOOK --> VERIFY_BOOK
```

The function performs date calculations using `datetime.now()` and `timedelta(days=1)` to determine the booking window, then executes the agent workflow with predefined test data.

Sources: [simple_ai_agents/cal_scheduling_agent/main.py:80-100]()

---

# Page: Starter Templates and Framework Integration

# Starter Templates and Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [starter_ai_agents/agno_starter/.env.example](starter_ai_agents/agno_starter/.env.example)
- [starter_ai_agents/agno_starter/Nebius.png](starter_ai_agents/agno_starter/Nebius.png)
- [starter_ai_agents/agno_starter/README.md](starter_ai_agents/agno_starter/README.md)
- [starter_ai_agents/agno_starter/banner.png](starter_ai_agents/agno_starter/banner.png)
- [starter_ai_agents/agno_starter/main.py](starter_ai_agents/agno_starter/main.py)
- [starter_ai_agents/agno_starter/notebook/Agno_Nebius.ipynb](starter_ai_agents/agno_starter/notebook/Agno_Nebius.ipynb)
- [starter_ai_agents/agno_starter/requirements.txt](starter_ai_agents/agno_starter/requirements.txt)
- [starter_ai_agents/crewai_starter/.env.example](starter_ai_agents/crewai_starter/.env.example)
- [starter_ai_agents/crewai_starter/README.md](starter_ai_agents/crewai_starter/README.md)
- [starter_ai_agents/crewai_starter/banner.png](starter_ai_agents/crewai_starter/banner.png)
- [starter_ai_agents/crewai_starter/main.py](starter_ai_agents/crewai_starter/main.py)

</details>



This document covers the collection of starter templates and framework integration patterns available in the awesome-ai-apps repository. These templates provide getting-started examples for different AI frameworks, demonstrating how to integrate various tools and services with Nebius AI models.

For advanced AI agent implementations, see [Advanced AI Agents](#2). For RAG applications and document processing, see [RAG Applications](#4). For simple framework-specific examples, see [Simple AI Agents and Framework Examples](#5).

## Overview and Purpose

The starter templates serve as entry points for developers looking to build AI applications using different frameworks. Each template demonstrates:

- Framework-specific integration patterns with Nebius AI
- Common tool integrations (APIs, databases, external services)
- Best practices for agent configuration and deployment
- Reusable code patterns for rapid prototyping

## Framework Integration Architecture

The following diagram illustrates how different AI frameworks integrate with Nebius AI Studio and external services:

### Framework Integration Pattern
```mermaid
graph TB
    subgraph "Nebius AI Studio"
        NBI["Nebius API"]
        QW30["Qwen/Qwen3-30B-A3B"]
        LL70["meta-llama/Meta-Llama-3.1-70B-Instruct"]
    end
    
    subgraph "Framework Layer"
        AGNO["Agno Framework"]
        CREW["CrewAI Framework"] 
        LLAMA["LlamaIndex Framework"]
        OPENAI["OpenAI Agents SDK"]
    end
    
    subgraph "Application Templates"
        AGNO_START["agno_starter/main.py"]
        CREW_START["crewai_starter/main.py"]
        LLAMA_START["llamaindex_starter"]
        OPENAI_START["openai_agents_starter"]
    end
    
    subgraph "External Tools & APIs"
        HN["HackerNewsTools"]
        CAL["CalComTools"]
        RESEND["Resend Email API"]
        BRIGHT["Bright Data API"]
    end
    
    AGNO --> AGNO_START
    CREW --> CREW_START
    LLAMA --> LLAMA_START
    OPENAI --> OPENAI_START
    
    AGNO_START --> QW30
    CREW_START --> LL70
    LLAMA_START --> LL70
    OPENAI_START --> LL70
    
    AGNO_START --> HN
    AGNO_START --> CAL
    OPENAI_START --> RESEND
    
    QW30 --> NBI
    LL70 --> NBI
```

Sources: [starter_ai_agents/agno_starter/main.py:1-73](), [starter_ai_agents/crewai_starter/main.py:1-43]()

## Framework Comparison Matrix

| Framework | Primary Use Case | Model Integration | Tool Support | Complexity Level |
|-----------|------------------|-------------------|--------------|------------------|
| Agno | Interactive agents with tools | `Nebius()` class | Extensive built-in tools | Beginner |
| CrewAI | Multi-agent collaboration | `LLM()` wrapper | Custom role-based tools | Intermediate |
| LlamaIndex | RAG and data processing | Direct API integration | Data connectors focus | Intermediate |
| OpenAI SDK | Email and communication | OpenAI-compatible API | Communication-focused | Beginner |

Sources: [starter_ai_agents/agno_starter/main.py:40-51](), [starter_ai_agents/crewai_starter/main.py:8-26]()

## Agno Framework Starter Template

The Agno starter template demonstrates building a HackerNews analysis agent with interactive capabilities.

### Code Structure and Implementation
```mermaid
graph LR
    subgraph "agno_starter/"
        MAIN["main.py"]
        README["README.md"]
        ENV[".env.example"]
        REQ["requirements.txt"]
        NB["notebook/Agno_Nebius.ipynb"]
    end
    
    subgraph "Core Components"
        AGENT["Agent()"]
        MODEL["Nebius()"]
        TOOLS["HackerNewsTools()"]
        CALTOOLS["CalComTools()"]
    end
    
    subgraph "Configuration"
        INSTRUCTIONS["INSTRUCTIONS constant"]
        DOTENV["load_dotenv()"]
        APIKEY["NEBIUS_API_KEY"]
    end
    
    MAIN --> AGENT
    MAIN --> MODEL
    MAIN --> TOOLS
    AGENT --> INSTRUCTIONS
    MODEL --> APIKEY
    ENV --> APIKEY
    NB --> CALTOOLS
```

### Key Implementation Details

The Agno starter uses the following core pattern:

**Agent Initialization**: [starter_ai_agents/agno_starter/main.py:40-51]()
```python
agent = Agent(
    name="Tech News Analyst",
    instructions=[INSTRUCTIONS],
    tools=[hackernews_tools],
    show_tool_calls=True,
    model=Nebius(
        id="Qwen/Qwen3-30B-A3B",
        api_key=os.getenv("NEBIUS_API_KEY")
    ),
    markdown=True,
)
```

**Interactive Loop**: [starter_ai_agents/agno_starter/main.py:53-73]()
The template implements a command-line interface with timestamp logging and exit handling.

**Tool Integration**: [starter_ai_agents/agno_starter/main.py:37]()
The `HackerNewsTools()` class provides built-in functionality for analyzing tech news and trends.

### Jupyter Notebook Extension

The template includes a comprehensive Jupyter notebook demonstrating Cal.com integration: [starter_ai_agents/agno_starter/notebook/Agno_Nebius.ipynb:1-317]()

This notebook shows:
- Environment setup for Colab compatibility
- Cal.com API integration with `CalComTools`
- Scheduling agent implementation
- Booking verification workflows

Sources: [starter_ai_agents/agno_starter/main.py:1-73](), [starter_ai_agents/agno_starter/README.md:1-75](), [starter_ai_agents/agno_starter/notebook/Agno_Nebius.ipynb:1-317]()

## CrewAI Multi-Agent System

The CrewAI starter demonstrates building collaborative multi-agent research systems.

### Agent and Task Configuration
```mermaid
graph TB
    subgraph "CrewAI Components"
        RESEARCHER["researcher: Agent"]
        TASK["research_task: Task"]
        CREW["tech_crew: Crew"]
        LLM["LLM()"]
    end
    
    subgraph "Agent Properties"
        ROLE["role: 'Senior Researcher'"]
        GOAL["goal: 'Discover groundbreaking technologies'"]
        BACKSTORY["backstory: expertise description"]
        VERBOSE["verbose: True"]
    end
    
    subgraph "Task Properties"
        DESC["description: 'Identify the next big trend in AI'"]
        OUTPUT["expected_output: '5 paragraphs on the next big AI trend'"]
        ASSIGN["agent: researcher"]
    end
    
    subgraph "Execution"
        KICKOFF["tech_crew.kickoff()"]
        PROCESS["Process.sequential"]
    end
    
    RESEARCHER --> ROLE
    RESEARCHER --> GOAL
    RESEARCHER --> BACKSTORY
    RESEARCHER --> VERBOSE
    RESEARCHER --> LLM
    
    TASK --> DESC
    TASK --> OUTPUT
    TASK --> ASSIGN
    
    CREW --> RESEARCHER
    CREW --> TASK
    CREW --> PROCESS
    CREW --> KICKOFF
```

### Implementation Pattern

**LLM Configuration**: [starter_ai_agents/crewai_starter/main.py:8-12]()
```python
default_llm=LLM(
    model="openai/meta-llama/Meta-Llama-3.1-70B-Instruct",
    base_url="https://api.studio.nebius.com/v1/",
    api_key=os.getenv("NEBIUS_API_KEY")
),
```

**Agent Definition**: [starter_ai_agents/crewai_starter/main.py:14-26]()
The researcher agent is configured with role-specific properties and the Nebius model.

**Task Execution**: [starter_ai_agents/crewai_starter/main.py:28-43]()
Tasks are defined with clear descriptions and expected outputs, then executed sequentially.

Sources: [starter_ai_agents/crewai_starter/main.py:1-43](), [starter_ai_agents/crewai_starter/README.md:1-83]()

## Common Integration Patterns

### Environment Configuration Pattern

All starter templates follow a consistent environment setup pattern:

| File | Purpose | Common Variables |
|------|---------|------------------|
| `.env.example` | Template for environment variables | `NEBIUS_API_KEY` |
| `requirements.txt` | Python dependencies | Framework-specific packages |
| `README.md` | Setup and usage instructions | Installation and API key setup |

### Model Integration Pattern

Each framework implements Nebius AI integration differently:

**Agno Framework**: [starter_ai_agents/agno_starter/main.py:45-47]()
```python
model=Nebius(
    id="Qwen/Qwen3-30B-A3B",
    api_key=os.getenv("NEBIUS_API_KEY")
)
```

**CrewAI Framework**: [starter_ai_agents/crewai_starter/main.py:19-23]()
```python
llm=LLM(
    model="openai/meta-llama/Meta-Llama-3.1-70B-Instruct",
    base_url="https://api.studio.nebius.com/v1/",
    api_key=os.getenv("NEBIUS_API_KEY")
)
```

### Tool Integration Patterns

Different frameworks provide varying levels of tool integration:

- **Agno**: Built-in tool classes like `HackerNewsTools()` and `CalComTools()`
- **CrewAI**: Role-based tool assignment through agent configuration
- **LlamaIndex**: Data connector and retrieval tool focus
- **OpenAI SDK**: Communication and workflow-specific tools

Sources: [starter_ai_agents/agno_starter/main.py:37-47](), [starter_ai_agents/crewai_starter/main.py:8-26](), [starter_ai_agents/agno_starter/requirements.txt:1-7]()

## Deployment and Usage Patterns

### Command Line Interface Pattern

Most starters implement interactive CLI interfaces:

**Input Loop**: [starter_ai_agents/agno_starter/main.py:62-70]()
```python
while True:
    user_input = input("\nYou: ").strip()
    if user_input.lower() == 'exit':
        print("Goodbye! 👋")
        break
    
    print(f"\n[{datetime.now().strftime('%H:%M:%S')}]")
    agent.print_response(user_input)
```

### Configuration Management

All templates use consistent configuration management:
- Environment variable loading with `python-dotenv`
- API key validation and error handling
- Timezone and locale configuration for international deployment

### Error Handling Patterns

Templates implement defensive programming with:
- API key validation before agent initialization
- Try-catch blocks for external service calls
- Graceful degradation when tools are unavailable

Sources: [starter_ai_agents/agno_starter/main.py:53-73](), [starter_ai_agents/agno_starter/notebook/Agno_Nebius.ipynb:217-227]()

---

# Page: Agno Starter Template

# Agno Starter Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [starter_ai_agents/agno_starter/.env.example](starter_ai_agents/agno_starter/.env.example)
- [starter_ai_agents/agno_starter/Nebius.png](starter_ai_agents/agno_starter/Nebius.png)
- [starter_ai_agents/agno_starter/README.md](starter_ai_agents/agno_starter/README.md)
- [starter_ai_agents/agno_starter/banner.png](starter_ai_agents/agno_starter/banner.png)
- [starter_ai_agents/agno_starter/main.py](starter_ai_agents/agno_starter/main.py)
- [starter_ai_agents/agno_starter/notebook/Agno_Nebius.ipynb](starter_ai_agents/agno_starter/notebook/Agno_Nebius.ipynb)
- [starter_ai_agents/agno_starter/requirements.txt](starter_ai_agents/agno_starter/requirements.txt)

</details>



## Purpose and Scope

The Agno Starter Template demonstrates how to build a basic AI agent using the Agno framework with Nebius AI integration. This template serves as an entry point for developers new to agent development, providing a complete implementation of a HackerNews analysis agent with minimal complexity.

For more advanced Agno implementations with multi-agent systems, see [Agno Framework Examples](#5.1). For production-ready applications with complex workflows, see [Candidate Analyser System](#2.1).

## System Overview

The starter template implements a conversational AI agent that analyzes HackerNews content, providing insights about trending topics, user engagement patterns, and tech industry discussions. The system showcases fundamental Agno patterns while maintaining simplicity for educational purposes.

### Core Features

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| **HackerNews Analysis** | `HackerNewsTools` integration | Demonstrates tool usage patterns |
| **Conversational Interface** | CLI-based interaction loop | Shows basic user interaction handling |
| **AI Model Integration** | Nebius AI Qwen model | Illustrates model configuration |
| **Environment Management** | `.env` file support | Teaches secure credential handling |

Sources: [starter_ai_agents/agno_starter/README.md:1-75](), [starter_ai_agents/agno_starter/main.py:1-73]()

## Architecture Components

### Agent Configuration Flow

```mermaid
graph TB
    ENV[".env file"] --> LOAD["load_dotenv()"]
    LOAD --> API_KEY["NEBIUS_API_KEY"]
    
    INSTRUCTIONS["INSTRUCTIONS constant"] --> AGENT["Agent instance"]
    API_KEY --> NEBIUS["Nebius model"]
    NEBIUS --> AGENT
    
    TOOLS["HackerNewsTools()"] --> AGENT
    AGENT --> MAIN["main() function"]
    MAIN --> LOOP["Interactive loop"]
    
    LOOP --> INPUT["user_input"]
    INPUT --> RESPONSE["agent.print_response()"]
    RESPONSE --> LOOP
```

Sources: [starter_ai_agents/agno_starter/main.py:8-51]()

### Code Entity Dependencies

```mermaid
graph LR
    main_py["main.py"] --> agno_agent["agno.agent.Agent"]
    main_py --> agno_tools["agno.tools.hackernews.HackerNewsTools"] 
    main_py --> agno_models["agno.models.nebius.Nebius"]
    main_py --> dotenv["python-dotenv"]
    
    agno_agent --> agent_instance["agent"]
    agno_tools --> hackernews_tools["hackernews_tools"]
    agno_models --> nebius_model["Nebius(id='Qwen/Qwen3-30B-A3B')"]
    
    agent_instance --> print_response["agent.print_response()"]
    hackernews_tools --> tool_integration["tools=[hackernews_tools]"]
    nebius_model --> model_config["model=Nebius(...)"]
```

Sources: [starter_ai_agents/agno_starter/main.py:1-7](), [starter_ai_agents/agno_starter/main.py:37-51]()

## Core Implementation Details

### Agent Initialization

The `Agent` class is configured with specific parameters optimizing it for HackerNews analysis tasks:

```python
agent = Agent(
    name="Tech News Analyst",
    instructions=[INSTRUCTIONS],
    tools=[hackernews_tools],
    show_tool_calls=True,
    model=Nebius(id="Qwen/Qwen3-30B-A3B", api_key=os.getenv("NEBIUS_API_KEY")),
    markdown=True
)
```

| Parameter | Value | Function |
|-----------|-------|----------|
| `name` | "Tech News Analyst" | Agent identity for context |
| `instructions` | `INSTRUCTIONS` constant | Behavioral guidelines |
| `tools` | `[hackernews_tools]` | Available tool set |
| `show_tool_calls` | `True` | Debug visibility |
| `model` | `Nebius` instance | AI model configuration |
| `markdown` | `True` | Output formatting |

Sources: [starter_ai_agents/agno_starter/main.py:40-51]()

### Instructions Configuration

The `INSTRUCTIONS` constant defines the agent's capabilities and behavioral patterns:

```python
INSTRUCTIONS = """You are an intelligent HackerNews analyst and tech news curator. Your capabilities include:

1. Analyzing HackerNews content:
   - Track trending topics and patterns
   - Analyze user engagement and comments
   - Identify interesting discussions and debates
   - Provide insights about tech trends
   - Compare stories across different time periods
"""
```

Sources: [starter_ai_agents/agno_starter/main.py:11-34]()

### Interactive Loop Implementation

The main execution flow implements a simple REPL (Read-Eval-Print Loop):

```mermaid
graph TD
    START["main() function"] --> WELCOME["Print welcome message"]
    WELCOME --> INPUT_LOOP["while True loop"]
    INPUT_LOOP --> GET_INPUT["user_input = input()"]
    GET_INPUT --> CHECK_EXIT{"user_input == 'exit'?"}
    CHECK_EXIT -->|Yes| EXIT["Print goodbye, break"]
    CHECK_EXIT -->|No| TIMESTAMP["Print timestamp"]
    TIMESTAMP --> PROCESS["agent.print_response(user_input)"]
    PROCESS --> INPUT_LOOP
    EXIT --> END["Function ends"]
```

Sources: [starter_ai_agents/agno_starter/main.py:53-73]()

## Configuration Management

### Environment Variables

The system requires specific environment variables for operation:

| Variable | Purpose | Source |
|----------|---------|--------|
| `NEBIUS_API_KEY` | Authentication for Nebius AI Studio | Required for model access |

Sources: [starter_ai_agents/agno_starter/.env.example:1]()

### Dependencies

Core dependencies are minimal, focusing on essential functionality:

```
agno>=1.5.1          # Core framework
mcp>=1.8.1           # Model Context Protocol
openai>=1.78.1       # OpenAI compatibility
python-dotenv>=1.1.0 # Environment management
requests             # HTTP operations
pytz                 # Timezone handling
```

Sources: [starter_ai_agents/agno_starter/requirements.txt:1-7]()

## Usage Patterns

### Example Queries

The system supports various analysis patterns:

| Query Type | Example | Expected Behavior |
|------------|---------|------------------|
| **Trend Analysis** | "What are the most discussed topics on HackerNews today?" | Tool invocation + pattern analysis |
| **Engagement Metrics** | "Analyze the engagement patterns in the top stories" | Quantitative analysis |
| **Trend Comparison** | "Compare the top stories from this week with last week" | Temporal analysis |
| **Content Filtering** | "Show me the most controversial stories of the day" | Content categorization |

Sources: [starter_ai_agents/agno_starter/README.md:52-57]()

### Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant main_py as "main.py"
    participant Agent as "Agent instance"
    participant HackerNewsTools as "HackerNewsTools"
    participant Nebius as "Nebius model"
    
    User->>main_py: Enter query
    main_py->>Agent: agent.print_response(query)
    Agent->>Nebius: Process query with instructions
    Nebius-->>Agent: Determine tool usage
    Agent->>HackerNewsTools: Execute HackerNews analysis
    HackerNewsTools-->>Agent: Return data
    Agent->>Nebius: Generate response with data
    Nebius-->>Agent: Formatted analysis
    Agent-->>main_py: Print formatted response
    main_py-->>User: Display analysis
```

Sources: [starter_ai_agents/agno_starter/main.py:62-70]()

## Alternative Implementation

### Jupyter Notebook Version

The system includes a Jupyter notebook implementation demonstrating Cal.com integration patterns alongside the core HackerNews functionality. This version showcases:

- Environment setup for Colab
- API key configuration
- Cal.com tools integration
- Scheduling agent capabilities

Sources: [starter_ai_agents/agno_starter/notebook/Agno_Nebius.ipynb:1-317]()

## Extension Points

### Tool Integration

The template's modular design supports additional tool integration by extending the `tools` parameter:

```python
agent = Agent(
    tools=[hackernews_tools, additional_tool],  # Extension point
    # ... other parameters
)
```

### Model Customization

Different Nebius models can be configured by modifying the model ID:

```python
model=Nebius(
    id="alternative-model-id",  # Model selection
    api_key=os.getenv("NEBIUS_API_KEY")
)
```

### Instruction Enhancement

The `INSTRUCTIONS` constant can be extended with domain-specific knowledge or behavioral modifications for specialized use cases.

Sources: [starter_ai_agents/agno_starter/main.py:40-51]()

---

# Page: CrewAI Multi-Agent System

# CrewAI Multi-Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [starter_ai_agents/crewai_starter/.env.example](starter_ai_agents/crewai_starter/.env.example)
- [starter_ai_agents/crewai_starter/README.md](starter_ai_agents/crewai_starter/README.md)
- [starter_ai_agents/crewai_starter/banner.png](starter_ai_agents/crewai_starter/banner.png)
- [starter_ai_agents/crewai_starter/main.py](starter_ai_agents/crewai_starter/main.py)

</details>



This document covers the CrewAI starter template, which demonstrates how to build multi-agent research systems using the CrewAI framework. This implementation shows a basic research crew with a single specialized agent that analyzes emerging technology trends using the Nebius AI platform.

For information about other AI framework starter templates, see [Agno Starter Template](#6.1), [LlamaIndex Task Management Agent](#6.3), and [OpenAI Agents SDK Integration](#6.4).

## System Overview

The CrewAI starter implements a simple but complete multi-agent system focused on technology research. The system consists of a single researcher agent that performs sequential task execution to identify and analyze emerging AI trends.

```mermaid
graph TB
    subgraph "CrewAI Framework Components"
        Agent["Agent Class"]
        Task["Task Class"] 
        Crew["Crew Class"]
        LLM["LLM Class"]
        Process["Process.sequential"]
    end
    
    subgraph "Implementation Instance"
        researcher["researcher agent"]
        research_task["research_task"]
        tech_crew["tech_crew"]
        default_llm["default_llm config"]
    end
    
    subgraph "External Services"
        NebiusAPI["Nebius AI Studio API"]
        LlamaModel["Meta-Llama-3.1-70B-Instruct"]
    end
    
    Agent --> researcher
    Task --> research_task
    Crew --> tech_crew
    LLM --> default_llm
    
    researcher --> tech_crew
    research_task --> tech_crew
    default_llm --> researcher
    
    tech_crew --> NebiusAPI
    NebiusAPI --> LlamaModel
```

Sources: [starter_ai_agents/crewai_starter/main.py:1-43]()

## Agent Configuration

The system defines a single specialized agent with specific role, goal, and capabilities. The `researcher` agent is configured with the Meta-Llama-3.1-70B-Instruct model through the Nebius AI platform.

```mermaid
graph LR
    subgraph "Agent Definition"
        researcher_config["researcher Agent"]
        role["role: 'Senior Researcher'"]
        goal["goal: 'Discover groundbreaking technologies'"]
        verbose["verbose: True"]
        llm_config["LLM configuration"]
        backstory["backstory: research expertise"]
    end
    
    subgraph "LLM Configuration"
        model["model: openai/meta-llama/Meta-Llama-3.1-70B-Instruct"]
        base_url["base_url: https://api.studio.nebius.com/v1/"]
        api_key["api_key: NEBIUS_API_KEY"]
    end
    
    researcher_config --> role
    researcher_config --> goal
    researcher_config --> verbose
    researcher_config --> llm_config
    researcher_config --> backstory
    
    llm_config --> model
    llm_config --> base_url
    llm_config --> api_key
```

The agent configuration includes:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `role` | "Senior Researcher" | Defines agent identity and expertise |
| `goal` | "Discover groundbreaking technologies" | Sets primary objective |
| `verbose` | `True` | Enables detailed output logging |
| `llm` | Nebius LLM config | Specifies the AI model to use |
| `backstory` | Research expertise description | Provides context for agent behavior |

Sources: [starter_ai_agents/crewai_starter/main.py:14-26]()

## Task Structure

The research task is defined with clear specifications for input, processing, and expected output format.

```mermaid
graph TB
    subgraph "Task Definition"
        research_task_def["research_task"]
        description["description: 'Identify the next big trend in AI'"]
        expected_output["expected_output: '5 paragraphs on the next big AI trend'"]
        agent_assignment["agent: researcher"]
    end
    
    subgraph "Task Execution Flow"
        task_input["Task Input"]
        agent_processing["Agent Processing"]
        task_output["Task Output"]
    end
    
    research_task_def --> description
    research_task_def --> expected_output
    research_task_def --> agent_assignment
    
    description --> task_input
    agent_assignment --> agent_processing
    expected_output --> task_output
    
    task_input --> agent_processing
    agent_processing --> task_output
```

The task specification includes:
- **Description**: "Identify the next big trend in AI"
- **Expected Output**: "5 paragraphs on the next big AI trend"
- **Agent Assignment**: Links to the `researcher` agent

Sources: [starter_ai_agents/crewai_starter/main.py:28-33]()

## Crew Orchestration

The `tech_crew` orchestrates the execution of agents and tasks using sequential processing.

```mermaid
graph TB
    subgraph "Crew Components"
        tech_crew_def["tech_crew Crew"]
        agents_list["agents: [researcher]"]
        tasks_list["tasks: [research_task]"]
        process_type["process: Process.sequential"]
    end
    
    subgraph "Execution Flow"
        kickoff["kickoff() method"]
        sequential_exec["Sequential Task Execution"]
        completion["Task Completion"]
    end
    
    tech_crew_def --> agents_list
    tech_crew_def --> tasks_list
    tech_crew_def --> process_type
    
    tech_crew_def --> kickoff
    kickoff --> sequential_exec
    sequential_exec --> completion
    
    agents_list --> sequential_exec
    tasks_list --> sequential_exec
    process_type --> sequential_exec
```

The crew configuration:
- **Agents**: Contains the single `researcher` agent
- **Tasks**: Contains the single `research_task` 
- **Process**: Uses `Process.sequential` for ordered execution
- **Execution**: Initiated via the `kickoff()` method

Sources: [starter_ai_agents/crewai_starter/main.py:35-43]()

## Technical Implementation

### Dependencies and Imports

The system relies on core CrewAI framework components and environment configuration:

```python
from crewai import Agent, Task, LLM
from crewai import Crew, Process
import os
from dotenv import load_dotenv
```

### Environment Configuration

The system loads configuration from environment variables, particularly the Nebius API key:

```python
load_dotenv()
# Uses NEBIUS_API_KEY from environment
```

### LLM Configuration Pattern

The system demonstrates two approaches to LLM configuration - a default configuration and per-agent configuration:

| Configuration Type | Location | Usage |
|-------------------|----------|-------|
| `default_llm` | Lines 8-12 | Unused default configuration |
| Inline LLM config | Lines 19-23 | Active configuration in researcher agent |

Sources: [starter_ai_agents/crewai_starter/main.py:1-12](), [starter_ai_agents/crewai_starter/main.py:19-23]()

## Usage Patterns

The starter template demonstrates the minimal viable CrewAI implementation pattern:

1. **Agent Creation**: Define specialized agents with roles and goals
2. **Task Definition**: Create tasks with clear descriptions and expected outputs  
3. **Crew Assembly**: Combine agents and tasks into a crew with execution strategy
4. **Execution**: Use `kickoff()` to begin processing

This pattern can be extended by:
- Adding multiple agents with different specializations
- Defining complex task dependencies
- Implementing parallel processing workflows
- Adding custom tools and integrations

Sources: [starter_ai_agents/crewai_starter/README.md:1-83]()

---

# Page: LlamaIndex Task Management Agent

# LlamaIndex Task Management Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [starter_ai_agents/llamaindex_starter/.env.example](starter_ai_agents/llamaindex_starter/.env.example)
- [starter_ai_agents/llamaindex_starter/README.md](starter_ai_agents/llamaindex_starter/README.md)
- [starter_ai_agents/llamaindex_starter/banner.png](starter_ai_agents/llamaindex_starter/banner.png)
- [starter_ai_agents/llamaindex_starter/main.py](starter_ai_agents/llamaindex_starter/main.py)
- [starter_ai_agents/llamaindex_starter/requirements.txt](starter_ai_agents/llamaindex_starter/requirements.txt)

</details>



This document covers the LlamaIndex Task Management Agent, a starter template demonstrating how to build AI agents using the LlamaIndex ReAct framework with custom function tools for productivity tasks. This implementation serves as a foundational example for developers getting started with LlamaIndex agent development.

For information about other LlamaIndex implementations in the repository, see [LlamaIndex RAG Starter](#4.3) and [Resume Optimizer](#4.2). For other agent framework examples, see [Agno Starter Template](#6.1) and [CrewAI Multi-Agent System](#6.2).

## System Architecture

The LlamaIndex Task Management Agent follows a tool-based ReAct (Reasoning and Acting) pattern, where the agent can reason about tasks and execute specific functions to solve productivity-related problems.

```mermaid
graph TB
    subgraph "Agent Layer"
        ReactAgent["ReActAgent"]
        NebiusLLM["NebiusLLM<br/>Qwen/Qwen3-235B-A22B"]
    end
    
    subgraph "Tool Layer"
        DurationTool["duration_tool<br/>FunctionTool"]
        EstimateTool["estimate_tool<br/>FunctionTool"] 
        ProductivityTool["productivity_tool<br/>FunctionTool"]
    end
    
    subgraph "Function Layer"
        CalcDuration["calculate_task_duration"]
        EstimateCompletion["estimate_task_completion"]
        CalcProductivity["calculate_productivity"]
    end
    
    subgraph "External Services"
        NebiusAPI["Nebius AI API"]
        EnvConfig[".env<br/>NEBIUS_API_KEY"]
    end
    
    ReactAgent --> NebiusLLM
    ReactAgent --> DurationTool
    ReactAgent --> EstimateTool
    ReactAgent --> ProductivityTool
    
    DurationTool --> CalcDuration
    EstimateTool --> EstimateCompletion
    ProductivityTool --> CalcProductivity
    
    NebiusLLM --> NebiusAPI
    NebiusLLM --> EnvConfig
```

Sources: [starter_ai_agents/llamaindex_starter/main.py:1-72]()

## Code Structure and Dependencies

```mermaid
graph LR
    subgraph "Core Dependencies"
        LlamaIndexCore["llama-index-core"]
        LlamaIndexLLMs["llama-index-llms-nebius"]
        LlamaIndex["llama-index"]
        DotEnv["python-dotenv"]
    end
    
    subgraph "Main Implementation"
        MainPy["main.py"]
        EnvExample[".env.example"]
        Requirements["requirements.txt"]
        ReadmeMd["README.md"]
    end
    
    subgraph "Key Imports"
        FunctionTool["FunctionTool"]
        ReactAgentClass["ReActAgent"]
        NebiusLLMClass["NebiusLLM"]
        LoadDotenv["load_dotenv"]
    end
    
    LlamaIndexCore --> FunctionTool
    LlamaIndexCore --> ReactAgentClass
    LlamaIndexLLMs --> NebiusLLMClass
    DotEnv --> LoadDotenv
    
    MainPy --> FunctionTool
    MainPy --> ReactAgentClass
    MainPy --> NebiusLLMClass
    MainPy --> LoadDotenv
```

Sources: [starter_ai_agents/llamaindex_starter/requirements.txt:1-4](), [starter_ai_agents/llamaindex_starter/main.py:1-6]()

## Tool Implementation Details

The system implements three specialized productivity tools, each wrapped as a `FunctionTool` for the ReAct agent.

### Task Duration Calculator

The `calculate_task_duration` function processes time strings in HH:MM format to compute work session durations.

| Parameter | Type | Description |
|-----------|------|-------------|
| `start_time` | str | Start time in HH:MM format |
| `end_time` | str | End time in HH:MM format |
| **Returns** | str | Duration in human-readable format |

**Implementation details:**
- Uses `datetime.strptime` for time parsing [starter_ai_agents/llamaindex_starter/main.py:14-15]()
- Calculates duration using timedelta operations [starter_ai_agents/llamaindex_starter/main.py:16]()
- Handles validation with try-catch for `ValueError` [starter_ai_agents/llamaindex_starter/main.py:20-21]()

Sources: [starter_ai_agents/llamaindex_starter/main.py:11-21]()

### Task Completion Estimator

The `estimate_task_completion` function calculates total time requirements for batch task processing.

```mermaid
graph LR
    TaskCount["tasks: int"] --> Calculation["total_minutes = tasks * time_per_task"]
    TimePerTask["time_per_task: int"] --> Calculation
    Calculation --> HourConversion["hours = total_minutes // 60"]
    Calculation --> MinuteConversion["minutes = total_minutes % 60"]
    HourConversion --> Output["f'{hours} hours and {minutes} minutes'"]
    MinuteConversion --> Output
```

Sources: [starter_ai_agents/llamaindex_starter/main.py:23-28]()

### Productivity Calculator

The `calculate_productivity` function computes task completion rates with comprehensive error handling.

**Key features:**
- Validates non-negative task counts [starter_ai_agents/llamaindex_starter/main.py:40-41]()
- Prevents division by zero [starter_ai_agents/llamaindex_starter/main.py:38-39]()
- Converts minutes to hours for rate calculation [starter_ai_agents/llamaindex_starter/main.py:44]()
- Returns formatted result with 2 decimal precision [starter_ai_agents/llamaindex_starter/main.py:46]()

Sources: [starter_ai_agents/llamaindex_starter/main.py:30-46]()

## Agent Configuration

The ReAct agent is configured with the Nebius LLM and the three function tools:

```mermaid
graph TB
    subgraph "Agent Initialization"
        ToolCreation["Tool Creation Phase"]
        AgentCreation["Agent Creation Phase"]
        Configuration["Configuration Phase"]
    end
    
    ToolCreation --> FunctionToolFromDefaults["FunctionTool.from_defaults()"]
    FunctionToolFromDefaults --> DurationToolVar["duration_tool"]
    FunctionToolFromDefaults --> EstimateToolVar["estimate_tool"] 
    FunctionToolFromDefaults --> ProductivityToolVar["productivity_tool"]
    
    AgentCreation --> ReactAgentFromTools["ReActAgent.from_tools()"]
    DurationToolVar --> ReactAgentFromTools
    EstimateToolVar --> ReactAgentFromTools
    ProductivityToolVar --> ReactAgentFromTools
    
    Configuration --> NebiusLLMConfig["NebiusLLM(model='Qwen/Qwen3-235B-A22B')"]
    Configuration --> ApiKeyConfig["api_key=os.getenv('NEBIUS_API_KEY')"]
    Configuration --> VerboseConfig["verbose=True"]
    
    NebiusLLMConfig --> ReactAgentFromTools
    ApiKeyConfig --> ReactAgentFromTools
    VerboseConfig --> ReactAgentFromTools
```

**Key configuration parameters:**
- **Model**: `Qwen/Qwen3-235B-A22B` from Nebius [starter_ai_agents/llamaindex_starter/main.py:57]()
- **API Key**: Retrieved from environment variable [starter_ai_agents/llamaindex_starter/main.py:58]()
- **Verbose mode**: Enabled for debugging output [starter_ai_agents/llamaindex_starter/main.py:60]()

Sources: [starter_ai_agents/llamaindex_starter/main.py:49-61]()

## Usage Patterns

The agent supports natural language queries that map to tool functions through the ReAct reasoning process.

### Example Usage Flow

| Query Type | Example | Tool Mapping |
|------------|---------|--------------|
| Duration Analysis | "Calculate time from 09:00 to 17:00" | `duration_tool` → `calculate_task_duration` |
| Batch Estimation | "How long for 3 tasks of 45 minutes each?" | `estimate_tool` → `estimate_task_completion` |
| Productivity Analysis | "8 tasks in 8 hours, what's my rate?" | `productivity_tool` → `calculate_productivity` |

**Default example implementation:**
```python
response = agent.chat("If I worked from 09:00 to 17:00 and completed 8 tasks, what was my productivity rate?")
```

This query triggers the agent to:
1. Parse the time range using `calculate_task_duration`
2. Calculate productivity using `calculate_productivity`
3. Provide a comprehensive response

Sources: [starter_ai_agents/llamaindex_starter/main.py:67-68]()

## Extension Points

The system provides clear extension patterns for adding new productivity tools:

```mermaid
graph TB
    subgraph "Extension Process"
        NewFunction["1. Create New Function"]
        CreateTool["2. FunctionTool.from_defaults(fn=new_function)"]
        AddToAgent["3. Add to ReActAgent.from_tools() list"]
        TestIntegration["4. Test with agent.chat()"]
    end
    
    NewFunction --> CreateTool
    CreateTool --> AddToAgent
    AddToAgent --> TestIntegration
    
    subgraph "Function Requirements"
        TypeHints["Type hints for parameters"]
        Docstring["Descriptive docstring"]
        ErrorHandling["Error handling"]
        StringReturn["String return value"]
    end
    
    NewFunction --> TypeHints
    NewFunction --> Docstring
    NewFunction --> ErrorHandling
    NewFunction --> StringReturn
```

**Best practices for extensions:**
- Follow the existing function signature patterns [starter_ai_agents/llamaindex_starter/main.py:11]()
- Include comprehensive docstrings for tool discovery [starter_ai_agents/llamaindex_starter/main.py:31-37]()
- Implement proper error handling with meaningful messages [starter_ai_agents/llamaindex_starter/main.py:38-41]()
- Return human-readable strings for agent responses [starter_ai_agents/llamaindex_starter/main.py:46]()

Sources: [starter_ai_agents/llamaindex_starter/main.py:49-51](), [starter_ai_agents/llamaindex_starter/README.md:76-81]()

## Environment Configuration

The system requires a single environment variable for API access:

| Variable | Purpose | Source |
|----------|---------|---------|
| `NEBIUS_API_KEY` | Authentication for Nebius AI API | [.env.example:1]() |

**Setup process:**
1. Copy `.env.example` to `.env`
2. Replace placeholder with actual API key from Nebius AI Studio
3. Environment loaded via `load_dotenv()` [starter_ai_agents/llamaindex_starter/main.py:9]()

Sources: [starter_ai_agents/llamaindex_starter/.env.example:1](), [starter_ai_agents/llamaindex_starter/main.py:8-9]()

---

# Page: OpenAI Agents SDK Integration

# OpenAI Agents SDK Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [starter_ai_agents/openai_agents_sdk/README.md](starter_ai_agents/openai_agents_sdk/README.md)
- [starter_ai_agents/openai_agents_sdk/banner.png](starter_ai_agents/openai_agents_sdk/banner.png)
- [starter_ai_agents/openai_agents_sdk/main.py](starter_ai_agents/openai_agents_sdk/main.py)

</details>



This document covers the OpenAI Agents SDK integration implementation that demonstrates using OpenAI's agent framework with Nebius AI Studio as the LLM provider and Resend API for email functionality. The system creates a simple AI assistant that can send emails while responding only in haikus.

For information about other AI agent frameworks and implementations, see [Agno Framework Examples](#5.1), [CrewAI Multi-Agent System](#6.2), and [LlamaIndex Task Management Agent](#6.3).

## System Architecture

### High-Level Component Integration

```mermaid
graph TB
    subgraph "OpenAI Agents SDK Integration"
        main["main.py"]
        custom_provider["CustomModelProvider"]
        send_email_tool["send_email function_tool"]
        agent_instance["Agent instance"]
        runner["Runner.run()"]
    end
    
    subgraph "External Services"
        nebius["Nebius AI Studio API"]
        resend["Resend Email API"]
        openai_client["AsyncOpenAI client"]
    end
    
    subgraph "OpenAI Agents Framework"
        agent_class["Agent"]
        model_provider["ModelProvider"]
        function_tool_decorator["@function_tool"]
        runner_class["Runner"]
        openai_chat_model["OpenAIChatCompletionsModel"]
    end
    
    main --> custom_provider
    main --> send_email_tool
    main --> agent_instance
    main --> runner
    
    custom_provider --> model_provider
    custom_provider --> openai_chat_model
    openai_chat_model --> openai_client
    openai_client --> nebius
    
    send_email_tool --> function_tool_decorator
    send_email_tool --> resend
    
    agent_instance --> agent_class
    runner --> runner_class
    
    agent_instance --> send_email_tool
```

Sources: [starter_ai_agents/openai_agents_sdk/main.py:1-93](), [starter_ai_agents/openai_agents_sdk/README.md:1-64]()

### Data Flow and Execution Pattern

```mermaid
sequenceDiagram
    participant main as "main()"
    participant agent as "Agent"
    participant runner as "Runner"
    participant provider as "CustomModelProvider"
    participant client as "AsyncOpenAI"
    participant nebius as "Nebius API"
    participant tool as "send_email"
    participant resend as "Resend API"
    
    main->>agent: Create with instructions="You only respond in haikus."
    main->>agent: Add send_email tool
    main->>runner: Runner.run(agent, prompt, RunConfig)
    runner->>provider: get_model(model_name)
    provider->>client: OpenAIChatCompletionsModel(client)
    runner->>client: Send chat completion request
    client->>nebius: API call with prompt
    nebius-->>client: LLM response with tool call
    client-->>runner: Response with function call
    runner->>tool: send_email(to, subject, body)
    tool->>resend: Emails.send(params)
    resend-->>tool: {"id": "message_id"}
    tool-->>runner: {"status": "success", "message_id": "..."}
    runner-->>main: result.final_output
```

Sources: [starter_ai_agents/openai_agents_sdk/main.py:76-93](), [starter_ai_agents/openai_agents_sdk/main.py:49-74]()

## Core Components

### CustomModelProvider Implementation

The `CustomModelProvider` class extends the OpenAI Agents SDK's `ModelProvider` interface to integrate with Nebius AI Studio:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `CustomModelProvider` | Provides LLM models to the agent framework | Inherits from `ModelProvider`, returns `OpenAIChatCompletionsModel` |
| `get_model()` | Factory method for model instances | Returns configured model with Nebius API client |
| `CUSTOM_MODEL_PROVIDER` | Global provider instance | Used in `RunConfig` for agent execution |

The provider configuration uses environment variables for flexibility:

- `NEBIUS_API_KEY`: Authentication for Nebius Studio
- `EXAMPLE_BASE_URL`: API endpoint (default: "https://api.studio.nebius.ai/v1")
- `EXAMPLE_MODEL_NAME`: Model selection (default: "meta-llama/Meta-Llama-3.1-8B-Instruct")

Sources: [starter_ai_agents/openai_agents_sdk/main.py:32-46](), [starter_ai_agents/openai_agents_sdk/main.py:18-28]()

### Email Function Tool

The `send_email` function demonstrates OpenAI Agents SDK tool integration:

```mermaid
graph LR
    subgraph "Function Tool Pattern"
        decorator["@function_tool"]
        func["send_email(to, subject, body)"]
        params["params dict"]
        resend_call["resend.Emails.send()"]
        result["response dict"]
    end
    
    decorator --> func
    func --> params
    params --> resend_call
    resend_call --> result
    
    subgraph "Tool Metadata"
        docstring["Function docstring"]
        type_hints["Parameter types"]
    end
    
    func --> docstring
    func --> type_hints
```

The tool implementation includes:
- Type hints for parameter validation
- Comprehensive docstring for LLM understanding
- Error handling with structured responses
- Hardcoded sender address requiring verification in Resend

Sources: [starter_ai_agents/openai_agents_sdk/main.py:49-74]()

### Agent Configuration and Execution

The agent setup demonstrates the framework's declarative approach:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `name` | "Assistant" | Agent identifier |
| `instructions` | "You only respond in haikus." | Behavior constraint |
| `tools` | `[send_email]` | Available function tools |
| `model_provider` | `CUSTOM_MODEL_PROVIDER` | LLM backend configuration |

The execution pattern uses `Runner.run()` with:
- Agent instance with tools and instructions
- Natural language prompt
- `RunConfig` specifying the model provider
- Async execution returning structured results

Sources: [starter_ai_agents/openai_agents_sdk/main.py:82-89]()

## Integration Patterns

### Environment Configuration

```mermaid
graph TB
    subgraph "Environment Variables"
        nebius_key["NEBIUS_API_KEY"]
        resend_key["RESEND_API_KEY"]
        base_url["EXAMPLE_BASE_URL"]
        model_name["EXAMPLE_MODEL_NAME"]
    end
    
    subgraph "Application Components"
        client["AsyncOpenAI client"]
        resend_config["resend.api_key"]
        model_provider["CustomModelProvider"]
    end
    
    nebius_key --> client
    resend_key --> resend_config
    base_url --> client
    model_name --> model_provider
```

Sources: [starter_ai_agents/openai_agents_sdk/main.py:18-28](), [starter_ai_agents/openai_agents_sdk/README.md:20-28]()

### Error Handling Strategy

The implementation includes validation for critical dependencies:

- Environment variable validation with descriptive error messages
- Exception handling in email tool with structured error responses
- Async/await pattern for proper error propagation

The `send_email` tool returns consistent response format:
- Success: `{"status": "success", "message_id": response_id}`
- Error: `{"status": "error", "message": error_description}`

Sources: [starter_ai_agents/openai_agents_sdk/main.py:21-24](), [starter_ai_agents/openai_agents_sdk/main.py:69-73]()

## Usage and Customization

### Basic Execution Flow

The main execution demonstrates a complete agent workflow:

1. Environment setup and validation
2. Client initialization with Nebius API
3. Model provider configuration
4. Agent creation with tools and instructions
5. Runner execution with natural language prompt
6. Result output and handling

Sources: [starter_ai_agents/openai_agents_sdk/main.py:76-93]()

### Extension Points

The framework provides several customization opportunities:

| Extension Point | Modification Area | Example Use Cases |
|-----------------|-------------------|-------------------|
| Agent instructions | Behavior modification | Different response styles, domain expertise |
| Tool functions | Capability expansion | Database queries, file operations, API calls |
| Model configuration | LLM backend changes | Different models, providers, parameters |
| RunConfig options | Execution control | Timeout settings, concurrency, logging |

Sources: [starter_ai_agents/openai_agents_sdk/README.md:54-62]()

---

# Page: Development Guidelines and Contribution

# Development Guidelines and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)

</details>



This document provides comprehensive guidelines for contributing to the awesome-ai-apps repository, including project structure, contribution workflow, code standards, and pull request requirements. It serves as the primary reference for developers looking to add new AI applications, enhance existing ones, or improve the overall codebase.

For specific information about individual AI agent implementations, see the framework-specific sections: [Advanced AI Agents](#2), [MCP Agents](#3), [RAG Applications](#4), and [Simple AI Agents](#5). For getting started with specific frameworks, see [Starter Templates](#6).

## Repository Structure and Organization

The awesome-ai-apps repository follows a hierarchical structure designed to categorize AI applications by complexity and purpose. The main organizational structure maps directly to filesystem directories and affects how contributions are processed.

### Directory Structure Diagram

```mermaid
graph TD
    subgraph "awesome-ai-apps Repository"
        ROOT["awesome-ai-apps/"]
        
        subgraph "Primary Application Categories"
            ADV["@advance_ai_agents/"]
            MCP["@mcp_ai_agents/"]
            RAG["@rag_apps/"]
            START["@starter_ai_agents/"]
        end
        
        subgraph "Advanced AI Agents Directory"
            CAND["candidate_analyser/"]
            JOB["job_finder_agent/"]
        end
        
        subgraph "MCP AI Agents Directory"
            GITHUB_MCP["github_mcp_agent/"]
            COUCH_MCP["couchbase_mcp_server/"]
            LANG_MCP["langchain_langgraph_mcp/"]
        end
        
        subgraph "RAG Applications Directory"
            PDF_RAG["pdf_rag_analyser/"]
            RESUME["resume_optimizer/"]
            LLAMA_RAG["llamaindex_rag_starter/"]
        end
        
        subgraph "Starter AI Agents Directory"
            AGNO_EX["agno_examples/"]
            HITL["human_in_the_loop_agent/"]
            NEWS["newsletter_agent/"]
            REASON["reasoning_agent/"]
            CAL["calendar_agent/"]
            AGNO_START["agno_starter/"]
            CREW["crewai_starter/"]
            LLAMA_START["llamaindex_starter/"]
            OPENAI_START["openai_agents_sdk/"]
        end
        
        subgraph "Infrastructure Files"
            PR_TEMPLATE[".github/PULL_REQUEST_TEMPLATE.md"]
            README["README.md"]
        end
    end
    
    ROOT --> ADV
    ROOT --> MCP
    ROOT --> RAG
    ROOT --> START
    ROOT --> PR_TEMPLATE
    ROOT --> README
    
    ADV --> CAND
    ADV --> JOB
    
    MCP --> GITHUB_MCP
    MCP --> COUCH_MCP
    MCP --> LANG_MCP
    
    RAG --> PDF_RAG
    RAG --> RESUME
    RAG --> LLAMA_RAG
    
    START --> AGNO_EX
    START --> HITL
    START --> NEWS
    START --> REASON
    START --> CAL
    START --> AGNO_START
    START --> CREW
    START --> LLAMA_START
    START --> OPENAI_START
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:14]()

### Project Categorization Matrix

| Category | Directory | Complexity Level | Typical Features |
|----------|-----------|------------------|------------------|
| Advanced AI Agents | `@advance_ai_agents` | High | Multi-tool integration, complex workflows, production-ready |
| MCP AI Agents | `@mcp_ai_agents` | Medium-High | Protocol-based, standardized interfaces, external system integration |
| RAG Applications | `@rag_apps` | Medium | Document processing, vector storage, retrieval systems |
| Starter AI Agents | `@starter_ai_agents` | Low-Medium | Framework examples, learning templates, simple workflows |

Sources: [.github/PULL_REQUEST_TEMPLATE.md:14]()

## Contribution Workflow

The contribution process follows a structured workflow designed to maintain code quality and ensure proper categorization of new AI applications.

### Pull Request Workflow Diagram

```mermaid
flowchart TD
    START["Developer starts contribution"]
    
    subgraph "Pre-Development Phase"
        CHOOSE["Choose target directory"]
        NAME["Define project name with underscores"]
        PLAN["Plan technical implementation"]
    end
    
    subgraph "Development Phase"
        CODE["Implement AI application"]
        README["Create comprehensive README.md"]
        DEPS["Define requirements.txt"]
        TEST["Test implementation"]
    end
    
    subgraph "Pull Request Phase"
        CREATE_PR["Create pull request using template"]
        FILL_TEMPLATE["Fill PULL_REQUEST_TEMPLATE.md"]
        REVIEW["Code review process"]
        MERGE["Merge to main branch"]
    end
    
    subgraph "Template Sections"
        TYPE_CHANGE["Type of Change checklist"]
        PROJECT_DETAILS["Project Details section"]
        TECH_DETAILS["Technical Details section"]
        INSTALL_STEPS["Installation Steps"]
        USAGE_EX["Usage Examples"]
        CHECKLIST["Completion Checklist"]
    end
    
    START --> CHOOSE
    CHOOSE --> NAME
    NAME --> PLAN
    PLAN --> CODE
    CODE --> README
    README --> DEPS
    DEPS --> TEST
    TEST --> CREATE_PR
    CREATE_PR --> FILL_TEMPLATE
    
    FILL_TEMPLATE --> TYPE_CHANGE
    FILL_TEMPLATE --> PROJECT_DETAILS
    FILL_TEMPLATE --> TECH_DETAILS
    FILL_TEMPLATE --> INSTALL_STEPS
    FILL_TEMPLATE --> USAGE_EX
    FILL_TEMPLATE --> CHECKLIST
    
    CHECKLIST --> REVIEW
    REVIEW --> MERGE
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-80]()

## Pull Request Standards

The repository uses a comprehensive pull request template to ensure consistency and completeness of contributions. The template enforces specific standards for documentation, code organization, and testing.

### Required Pull Request Components

| Section | Purpose | Requirements |
|---------|---------|--------------|
| Type of Change | Categorize contribution | Project Addition, Bug Fix, Feature Implementation, Documentation Update |
| Project Details | Basic project information | Descriptive name with underscores, target directory selection |
| Technical Details | Implementation specifics | Primary language/framework, dependencies, API requirements |
| Installation Steps | Setup instructions | Step-by-step bash commands |
| Usage Examples | Code demonstrations | Python code snippets |
| Testing Done | Quality assurance | Description of testing methodology |
| Checklist | Completion verification | 10-item verification checklist |

Sources: [.github/PULL_REQUEST_TEMPLATE.md:3-76]()

### Project Naming Convention

Projects must follow the underscore naming convention as specified in the pull request template. Examples of proper naming:

- `candidate_analyser` ✓
- `job_finder_agent` ✓
- `pdf_rag_analyser` ✓
- `github_mcp_agent` ✓

Sources: [.github/PULL_REQUEST_TEMPLATE.md:13,66]()

### Mandatory Checklist Items

The pull request template includes a comprehensive checklist that must be completed before submission:

```mermaid
graph TD
    subgraph "Pre-Submission Checklist"
        NAMING["Project name follows underscore convention"]
        DIRECTORY["Added to correct directory"]
        README_CHECK["Includes comprehensive README.md"]
        STRUCTURE["Follows project structure conventions"]
        DEPS_LIST["Dependencies in requirements.txt"]
        DOCS["Appropriate documentation added"]
        FORMAT["Code properly formatted and linted"]
        TESTS["Necessary tests added"]
        NO_BREAK["No breaking changes introduced"]
        DOCS_UPDATE["Documentation updated if necessary"]
    end
    
    NAMING --> DIRECTORY
    DIRECTORY --> README_CHECK
    README_CHECK --> STRUCTURE
    STRUCTURE --> DEPS_LIST
    DEPS_LIST --> DOCS
    DOCS --> FORMAT
    FORMAT --> TESTS
    TESTS --> NO_BREAK
    NO_BREAK --> DOCS_UPDATE
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:66-75]()

## Development Guidelines

### Code Organization Standards

Each AI application must be self-contained within its designated directory and follow consistent organizational patterns:

1. **Project Structure**: Each project directory must contain:
   - `README.md` with comprehensive documentation
   - `requirements.txt` with all dependencies
   - Main application files
   - Configuration files if applicable

2. **Documentation Requirements**: README files must include:
   - Project description and purpose
   - Installation instructions
   - Usage examples
   - API requirements and setup
   - Dependencies and their versions

3. **Dependency Management**: All Python dependencies must be specified in `requirements.txt` with version constraints where appropriate.

Sources: [.github/PULL_REQUEST_TEMPLATE.md:68,70]()

### Technical Implementation Standards

Contributions must adhere to specific technical standards:

| Aspect | Requirement | Validation |
|--------|-------------|------------|
| Language/Framework | Must be specified in PR template | Required field in Technical Details |
| Dependencies | Listed in requirements.txt | Checklist verification |
| API Requirements | Documented in README | Technical Details section |
| Code Formatting | Properly formatted and linted | Checklist item |
| Testing | Appropriate tests included | Checklist verification |

Sources: [.github/PULL_REQUEST_TEMPLATE.md:24-29,72-73]()

### Directory Assignment Guidelines

New projects must be assigned to the appropriate directory based on their complexity and purpose:

- **@advance_ai_agents**: Multi-tool integration, complex workflows, production-ready applications
- **@mcp_ai_agents**: Protocol-based agents using Model Context Protocol standards
- **@rag_apps**: Document processing and retrieval-augmented generation applications
- **@starter_ai_agents**: Framework examples, learning templates, and simple implementations

Sources: [.github/PULL_REQUEST_TEMPLATE.md:14]()

## Quality Assurance and Testing

### Testing Requirements

Contributors must document their testing methodology in the pull request template. The testing section requires:

1. Description of testing approach
2. Test cases covered
3. Verification of functionality
4. Integration testing if applicable

### Code Quality Standards

The repository enforces code quality through:

- **Formatting**: Code must be properly formatted and linted
- **Documentation**: Comprehensive documentation required
- **Dependencies**: All dependencies properly declared
- **Structure**: Consistent project structure across applications

Sources: [.github/PULL_REQUEST_TEMPLATE.md:49-52,72]()

## Contribution Process Summary

To contribute to the awesome-ai-apps repository:

1. **Plan**: Choose appropriate directory and follow naming conventions
2. **Develop**: Implement AI application with proper structure
3. **Document**: Create comprehensive README and documentation
4. **Test**: Verify functionality and document testing approach
5. **Submit**: Use pull request template with complete information
6. **Review**: Address feedback and complete checklist verification

The structured approach ensures consistency across the repository while maintaining high quality standards for all AI applications and frameworks represented in the codebase.

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-80]()

---

# Page: Pull Request Templates and Standards

# Pull Request Templates and Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)

</details>



## Purpose and Scope

This document covers the standardized pull request process and templates used for contributing to the awesome-ai-apps repository. The pull request template ensures consistent quality, proper categorization, and comprehensive documentation for all contributions. This system supports the repository's organized structure of AI applications across different complexity levels and frameworks.

For information about the overall repository structure and organization, see [Overview](#1). For details about specific application categories, see [Advanced AI Agents](#2), [MCP Agents](#3), [RAG Applications](#4), and [Simple AI Agents](#5).

## PR Template Structure

The repository uses a comprehensive pull request template that captures all necessary information for reviewing and integrating contributions. The template is structured to guide contributors through providing complete technical details and following project standards.

### PR Template Workflow

```mermaid
flowchart TD
    START["Contributor Opens PR"] --> TEMPLATE["GitHub Auto-loads Template"]
    TEMPLATE --> TYPE["Select Change Type"]
    TYPE --> PROJECT["Specify Project Details"]
    PROJECT --> TECHNICAL["Provide Technical Details"]
    TECHNICAL --> INSTALL["Document Installation Steps"]
    INSTALL --> TESTING["Describe Testing Done"]
    TESTING --> CHECKLIST["Complete Checklist"]
    CHECKLIST --> REVIEW["Ready for Review"]
    
    TYPE --> PROJECT_ADD["Project Addition"]
    TYPE --> BUG_FIX["Bug Fix"] 
    TYPE --> FEATURE["Feature Implementation"]
    TYPE --> DOCS["Documentation Update"]
    TYPE --> OTHER["Other Changes"]
    
    PROJECT --> NAME["project_name_with_underscores"]
    PROJECT --> DIR["Target Directory Selection"]
    
    DIR --> ADVANCE["@advance_ai_agents"]
    DIR --> MCP["@mcp_ai_agents"]
    DIR --> RAG["@rag_apps"]
    DIR --> STARTER["@starter_ai_agents"]
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-80]()

### Change Type Classification

The template supports five distinct change types, each with specific requirements:

| Change Type | Purpose | Common Use Cases |
|-------------|---------|------------------|
| Project Addition | Adding new AI applications | New agent implementations, framework examples |
| Bug Fix | Correcting existing functionality | Error handling, dependency issues |
| Feature Implementation | Enhancing existing projects | New capabilities, integrations |
| Documentation Update | Improving documentation | README updates, wiki additions |
| Other | Miscellaneous changes | Configuration, tooling updates |

Sources: [.github/PULL_REQUEST_TEMPLATE.md:3-9]()

## Project Categorization and Directory Structure

The repository maintains a structured organization with specific directories for different types of AI applications. Contributors must specify the target directory to ensure proper categorization.

### Directory Structure Mapping

```mermaid
graph TD
    subgraph "Repository Structure"
        ROOT["awesome-ai-apps"] --> ADVANCE["@advance_ai_agents"]
        ROOT --> MCP["@mcp_ai_agents"]
        ROOT --> RAG["@rag_apps"]
        ROOT --> STARTER["@starter_ai_agents"]
    end
    
    subgraph "Project Categories"
        ADVANCE --> CANDIDATE["candidate_analyser"]
        ADVANCE --> JOB["job_finder_agent"]
        
        MCP --> GITHUB_MCP["github_mcp_agent"]
        MCP --> COUCHBASE["couchbase_mcp_server"]
        
        RAG --> PDF["pdf_rag_analyser"]
        RAG --> RESUME["resume_optimizer"]
        
        STARTER --> AGNO_START["agno_starter"]
        STARTER --> CREW["crewai_starter"]
    end
    
    subgraph "Naming Convention"
        NAMING["project_name_format"] --> DESCRIPTIVE["Descriptive Names"]
        NAMING --> UNDERSCORES["Underscore Separation"]
        NAMING --> LOWERCASE["Lowercase Letters"]
    end
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:13-14]()

### Project Naming Standards

The template enforces specific naming conventions for consistency:

- **Format**: `descriptive_name_with_underscores`
- **Case**: Lowercase only
- **Separators**: Underscores instead of hyphens or spaces
- **Descriptiveness**: Names should clearly indicate the project purpose

Examples from the repository:
- `candidate_analyser` - Clear purpose and proper formatting
- `job_searching_agent` - Descriptive with underscores
- `pdf_rag_analyser` - Technology and function specified

Sources: [.github/PULL_REQUEST_TEMPLATE.md:13, 66]()

## Technical Requirements and Documentation

### Required Technical Information

The template mandates comprehensive technical details to ensure proper review and integration:

```mermaid
graph LR
    subgraph "Technical Details Section"
        LANG["Primary Language/Framework"] --> DEPS["Key Dependencies"]
        DEPS --> API["API Requirements"]
        API --> CHANGES["Changes to existing code"]
        CHANGES --> FILES["New files added"]
        FILES --> DEP_CHANGES["Dependencies added/removed"]
    end
    
    subgraph "Supporting Documentation"
        INSTALL["Installation Steps"] --> USAGE["Usage Examples"]
        USAGE --> TESTING["Testing Done"]
        TESTING --> AFFECTED["Affected Files"]
        AFFECTED --> DEMO["Screenshots/Demo"]
    end
    
    subgraph "Code Examples"
        BASH["bash installation commands"]
        PYTHON["python usage examples"]
    end
    
    INSTALL --> BASH
    USAGE --> PYTHON
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:20-63]()

### Installation and Usage Documentation

Contributors must provide executable installation steps and usage examples:

**Installation Format** (lines 31-39):
- Step-by-step bash commands
- Clear numbering system
- Executable code blocks

**Usage Examples** (lines 41-47):
- Python code snippets
- Functional examples
- Clear commenting

Sources: [.github/PULL_REQUEST_TEMPLATE.md:31-47]()

## Quality Assurance Checklist

### Mandatory Checklist Items

The template includes a comprehensive checklist that must be completed before merge:

| Requirement | Purpose | Validation |
|-------------|---------|------------|
| Naming Convention | Consistency | `descriptive_with_underscores` format |
| Correct Directory | Organization | Matches project category |
| README.md | Documentation | Comprehensive project documentation |
| Code Conventions | Quality | Follows established patterns |
| Dependencies Listed | Reproducibility | Complete `requirements.txt` |
| Proper Formatting | Readability | Linted and formatted code |
| No Breaking Changes | Stability | Backward compatibility maintained |

Sources: [.github/PULL_REQUEST_TEMPLATE.md:64-76]()

### Review Process Flow

```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant GH as "GitHub"
    participant R as "Reviewer"
    participant M as "Maintainer"
    
    C->>GH: "Open PR with template"
    GH->>C: "Load PULL_REQUEST_TEMPLATE.md"
    C->>GH: "Complete all template sections"
    C->>GH: "Check all checklist items"
    GH->>R: "Notify reviewer"
    R->>GH: "Review technical details"
    R->>GH: "Verify checklist completion"
    R->>M: "Approve if standards met"
    M->>GH: "Merge to main branch"
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-80]()

## Template Sections Breakdown

### Core Information Sections

The template is organized into logical sections that capture different aspects of the contribution:

1. **Change Classification** (lines 3-9): Type selection and categorization
2. **Project Metadata** (lines 11-14): Name and directory specification  
3. **Technical Architecture** (lines 20-29): Framework and dependency details
4. **Implementation Guide** (lines 31-47): Installation and usage instructions
5. **Quality Assurance** (lines 49-75): Testing and validation requirements

### File Impact Documentation

Contributors must document all affected files to help reviewers understand the scope of changes:

- **New Files**: Complete list of added files
- **Modified Files**: Existing files with changes
- **Dependency Changes**: Added or removed requirements

This documentation enables efficient code review and helps maintain the repository's dependency management.

Sources: [.github/PULL_REQUEST_TEMPLATE.md:53-58]()

The pull request template system ensures that all contributions meet the repository's high standards for documentation, organization, and technical quality while maintaining the structured approach that makes the awesome-ai-apps collection a valuable resource for AI application development.