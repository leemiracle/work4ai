<!-- source: DeepWiki mcp.deepwiki.com · repo Shubhamsaboo/awesome-llm-apps · page 10 Starter AI Agents · fetched 2026-11-13 -->

# Starter AI Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [advanced_llm_apps/chat_with_X_tutorials/chat_with_research_papers/chat_arxiv_llama3.py](advanced_llm_apps/chat_with_X_tutorials/chat_with_research_papers/chat_arxiv_llama3.py)
- [advanced_llm_apps/cursor_ai_experiments/multi_agent_researcher.py](advanced_llm_apps/cursor_ai_experiments/multi_agent_researcher.py)
- [advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/toonify_app.py](advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/toonify_app.py)
- [advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/toonify_demo.py](advanced_llm_apps/llm_optimization_tools/toonify_token_optimization/toonify_demo.py)
- [starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py](starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py)
- [starter_ai_agents/ai_data_visualisation_agent/ai_data_visualisation_agent.py](starter_ai_agents/ai_data_visualisation_agent/ai_data_visualisation_agent.py)
- [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py](starter_ai_agents/ai_music_generator_agent/music_generator_agent.py)
- [starter_ai_agents/ai_music_generator_agent/requirements.txt](starter_ai_agents/ai_music_generator_agent/requirements.txt)
- [starter_ai_agents/ai_travel_agent/README.MD](starter_ai_agents/ai_travel_agent/README.MD)
- [starter_ai_agents/ai_travel_agent/local_travel_agent.py](starter_ai_agents/ai_travel_agent/local_travel_agent.py)
- [starter_ai_agents/ai_travel_agent/requirements.txt](starter_ai_agents/ai_travel_agent/requirements.txt)
- [starter_ai_agents/ai_travel_agent/travel_agent.py](starter_ai_agents/ai_travel_agent/travel_agent.py)

</details>



The **Starter AI Agents** section provides a collection of simple, single-file applications designed to introduce developers to various AI agent patterns. These applications cover diverse use cases ranging from creative media generation to automated data analysis and travel planning.

These starters primarily leverage the **Agno** (formerly Phidata) framework to orchestrate LLMs, tools, and user interfaces via **Streamlit**.

## High-Level Architecture

The starter agents generally follow a "Model-Tool-UI" pattern. The LLM acts as the reasoning engine, connected to specialized tools (e.g., Google Search, DuckDB, or ModelsLab), and presented through a Streamlit frontend.

### Natural Language to Code Mapping
The following diagram illustrates how natural language user requests are mapped to specific code entities within the starter agent implementations.

| Natural Language Concept | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Travel Researcher** | `Agent(name="Researcher", ...)` | [starter_ai_agents/ai_travel_agent/travel_agent.py:76-95]() |
| **Data Analyst** | `Agent(system_message="You are an expert data analyst.", ...)` | [starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py:82-87]() |
| **Music Generator** | `Agent(name="ModelsLab Music Agent", ...)` | [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py:23-40]() |
| **Sandbox Execution** | `Sandbox(api_key=...)` | [starter_ai_agents/ai_data_visualisation_agent/ai_data_visualisation_agent.py:150-150]() |

### Starter Agent Workflow
The diagram below demonstrates the standard execution flow for a multi-agent starter application, such as the Travel Planner.

```mermaid
graph TD
    User["User Input (Streamlit)"] --> Researcher["researcher (Agent)"]
    Researcher --> Serp["SerpApiTools"]
    Serp --> Results["research_results (RunOutput)"]
    Results --> Planner["planner (Agent)"]
    Planner --> Itinerary["st.session_state.itinerary"]
    Itinerary --> ICS["generate_ics_content()"]
    ICS --> Download["st.download_button"]

    subgraph "Logic Layer"
    Researcher
    Planner
    end

    subgraph "Tooling"
    Serp
    ICS
    end
```
**Sources:** [starter_ai_agents/ai_travel_agent/travel_agent.py:76-158](), [starter_ai_agents/ai_travel_agent/local_travel_agent.py:12-59]()

## Sub-Topic Overview

The starter agents are categorized into two main groups based on their functional focus:

### Creative and Lifestyle Agents
These agents focus on generating media and providing lifestyle support. They demonstrate how to integrate multimodal tools and external APIs for creative outputs.
*   **Music Generation:** Uses `ModelsLabTools` to generate MP3 files from text prompts [starter_ai_agents/ai_music_generator_agent/music_generator_agent.py:27-27]().
*   **Multimodal Reasoning:** Starter implementations for vision and audio-based tasks.

For details, see [Creative and Lifestyle Agents](#10.1).

### Data, Finance, and Research Agents
These agents focus on utility, information retrieval, and structured data processing.
*   **Data Analysis:** Uses `DuckDbTools` and `PandasTools` to query uploaded CSV/Excel files via SQL [starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py:73-87]().
*   **Data Visualization:** Integrates the `e2b_code_interpreter` to execute generated Python code in a secure sandbox for chart generation [starter_ai_agents/ai_data_visualisation_agent/ai_data_visualisation_agent.py:15-21]().
*   **Travel Planning:** A two-agent system (Researcher and Planner) that generates itineraries and exports them to `.ics` calendar format [starter_ai_agents/ai_travel_agent/travel_agent.py:76-115]().
*   **Research:** Basic agents using `ArxivTools` to query scientific papers [advanced_llm_apps/chat_with_X_tutorials/chat_with_research_papers/chat_arxiv_llama3.py:5-15]().

For details, see [Data, Finance, and Research Agents](#10.2).

## Implementation Summary

| Agent Type | Primary Framework | Tools Used | Model Options |
| :--- | :--- | :--- | :--- |
| **Travel** | Agno | `SerpApiTools`, `icalendar` | GPT-4o, Llama-3.2 (Local) |
| **Data Analyst** | Agno | `DuckDbTools`, `PandasTools` | GPT-4o |
| **Data Viz** | Custom/Together | `e2b_code_interpreter` | Llama-3.1-405B, DeepSeek V3 |
| **Music** | Agno | `ModelsLabTools` | GPT-4o |
| **Researcher** | CrewAI | Search, Writing, Editing Tasks | GPT-4o-mini |

**Sources:** [starter_ai_agents/ai_travel_agent/travel_agent.py:7-9](), [starter_ai_agents/ai_data_analysis_agent/ai_data_analyst.py:5-8](), [starter_ai_agents/ai_data_visualisation_agent/ai_data_visualisation_agent.py:14-15](), [advanced_llm_apps/cursor_ai_experiments/multi_agent_researcher.py:2-3]()

---

