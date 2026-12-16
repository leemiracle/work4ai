<!-- source: DeepWiki mcp.deepwiki.com · repo Arindam200/awesome-ai-apps · page 2 Advanced AI Agents · fetched 2026-11-19 -->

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

