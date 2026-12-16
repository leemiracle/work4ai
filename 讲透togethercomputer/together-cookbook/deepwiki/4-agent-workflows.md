<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/together-cookbook · page 4 Agent Workflows · fetched 2026-12-02 -->

# Agent Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Agents/Conditional_Router_Agent_Workflow.ipynb](Agents/Conditional_Router_Agent_Workflow.ipynb)
- [Agents/Parallel_Agent_Workflow.ipynb](Agents/Parallel_Agent_Workflow.ipynb)
- [Agents/README.md](Agents/README.md)
- [Agents/Serial_Chain_Agent_Workflow.ipynb](Agents/Serial_Chain_Agent_Workflow.ipynb)
- [Agents/Together_Open_Deep_Research_CookBook.ipynb](Agents/Together_Open_Deep_Research_CookBook.ipynb)
- [images/if_router.png](images/if_router.png)
- [images/parallel_same.png](images/parallel_same.png)
- [images/serial_chain.png](images/serial_chain.png)

</details>



This page provides an overview of agent workflows in the Together Cookbook - orchestration patterns for combining multiple LLM calls to solve complex tasks. Agent workflows enable developers to build systems that decompose problems, distribute work across specialized models, and coordinate multiple steps of reasoning or processing.

For information about search and embedding systems that can be integrated with agents, see [Search and Embeddings](#5). For information about using fine-tuned models in agent workflows, see [Fine-tuning](#3).

## Overview of Agent Workflows

Agent workflows provide structured approaches to combining multiple LLM calls to accomplish tasks that a single call cannot handle effectively. These patterns allow developers to:

1. Break down complex tasks into manageable steps
2. Apply specialized models to specific subtasks
3. Coordinate multiple reasoning or processing steps
4. Implement feedback loops for iterative improvement
5. Combine model outputs to produce comprehensive results

The Together Cookbook implements several agent workflow patterns, each with distinct characteristics and use cases.

```mermaid
flowchart TD
    subgraph "Agent Workflow Patterns"
        A["Serial Chain Agent"] --> |"Sequential Processing"| A1["Chained LLM Calls"]
        B["Parallel Agent"] --> |"Concurrent Execution"| B1["Multi-Model Aggregation"]
        C["Conditional Router"] --> |"Dynamic Routing"| C1["Task-Specific Model Selection"]
        D["Parallel Subtask"] --> |"Task Decomposition"| D1["Orchestrated Subtasks"]
        E["Looping Agent"] --> |"Iterative Refinement"| E1["Evaluator Feedback Loop"]
        F["Open Deep Research"] --> |"Research Workflow"| F1["Multi-Step Search & Synthesis"]
    end

    subgraph "Core Components"
        G["Prompt Templates"]
        H["LLM Calls"]
        I["Task Decomposition"]
        J["Result Aggregation"]
        K["Evaluation"]
    end

    A & B & C & D & E & F --- G & H
    A & D & F --- I
    B & D & F --- J
    C & E & F --- K
```

Sources: [Agents/README.md](), [Agents/Serial_Chain_Agent_Workflow.ipynb](), [Agents/Parallel_Agent_Workflow.ipynb](), [Agents/Conditional_Router_Agent_Workflow.ipynb](), [Agents/Together_Open_Deep_Research_CookBook.ipynb]()

## Agent Workflow Types

The Together Cookbook implements six primary agent workflow patterns:

### 1. Serial Chain Agent

The Serial Chain Agent pattern processes inputs through a sequence of LLM calls, where each LLM receives the output from the previous LLM in the chain. This allows breaking down complex tasks into sequential steps, with each step building upon the previous one.

```mermaid
flowchart LR
    Input["User Input"] --> LLM1["LLM Call 1"]
    LLM1 --> LLM2["LLM Call 2"]
    LLM2 --> LLM3["LLM Call 3"]
    LLM3 --> Output["Final Output"]
    
    subgraph "Optional Components"
        Check1["Evaluation Check"] -.-> |"Optional break"| Output
        Check2["Evaluation Check"] -.-> |"Optional break"| Output
    end
    
    LLM1 -.-> Check1
    LLM2 -.-> Check2
```

**Key Implementation Components:**
- Sequential LLM calls with output from each step feeding into the next
- Optional evaluation checks between steps
- Simple implementation using a list of prompts and a loop

**Example Use Case:** PDF to Podcast conversion through extract → outline → script → audio generation steps.

**Code Implementation:**
The core implementation pattern is straightforward, typically involving a sequence of LLM calls where output is passed to the next step:

```python
def serial_chain_workflow(input_query: str, prompt_chain : List[str]) -> List[str]:
    response_chain = []
    response = input_query
    for i, prompt in enumerate(prompt_chain):
        response = run_llm(f"{prompt}\nInput:\n{response}", model='model_name')
        response_chain.append(response)
    return response_chain
```

Sources: [Agents/Serial_Chain_Agent_Workflow.ipynb:164-178](), [Agents/Serial_Chain_Agent_Workflow.ipynb:17-29]()

### 2. Parallel Agent

The Parallel Agent pattern leverages multiple LLMs to solve the same task simultaneously, then combines their outputs through an aggregator model. This pattern is based on the Mixture of Agents approach, where diverse models contribute unique strengths to produce better results than any single model alone.

```mermaid
flowchart TD
    Input["User Query"] --> Proposer1["LLM Proposer 1"]
    Input --> Proposer2["LLM Proposer 2"]
    Input --> Proposer3["LLM Proposer 3"]
    Input --> ProposerN["LLM Proposer N"]
    
    Proposer1 --> |"Solution 1"| Aggregator["Aggregator LLM"]
    Proposer2 --> |"Solution 2"| Aggregator
    Proposer3 --> |"Solution 3"| Aggregator
    ProposerN --> |"Solution N"| Aggregator
    
    Aggregator --> Output["Final Response"]
```

**Key Implementation Components:**
- Multiple "proposer" LLMs running simultaneously on the same task
- Asynchronous execution for efficiency
- An aggregator LLM that synthesizes the individual proposals

**Example Use Case:** Solving complex mathematical or reasoning problems by combining approaches from different models.

**Code Implementation:**
The implementation leverages asynchronous execution to run multiple models in parallel:

```python
async def parallel_workflow(prompt: str, proposer_models: List[str], aggregator_model: str, aggregator_prompt: str):
    # Gather intermediate responses from proposer models
    proposed_responses = await asyncio.gather(*[run_llm_parallel(prompt, model) for model in proposer_models])
    
    # Aggregate responses using an aggregator model
    final_output = run_llm(
        user_prompt=prompt,
        model=aggregator_model,
        system_prompt=aggregator_prompt + "\n" + "\n".join(f"{i+1}. {str(element)}" for i, element in enumerate(proposed_responses))
    )
    
    return final_output, proposed_responses
```

Sources: [Agents/Parallel_Agent_Workflow.ipynb:126-134](), [Agents/Parallel_Agent_Workflow.ipynb:33-46]()

### 3. Conditional Router Agent

The Conditional Router Agent pattern dynamically selects the most appropriate LLM for a specific task based on the task characteristics. This allows optimizing for specialized capabilities of different models (e.g., choosing a code-optimized model for programming tasks).

```mermaid
flowchart TD
    Input["User Query"] --> Router["Router LLM"]
    Router --> |"Model Choice + Reason"| Selector["Model Selector"]
    
    Selector --> |"Task Type A"| ModelA["Specialized Model A"]
    Selector --> |"Task Type B"| ModelB["Specialized Model B"]
    Selector --> |"Task Type C"| ModelC["Specialized Model C"]
    
    ModelA & ModelB & ModelC --> Output["Task Response"]
```

**Key Implementation Components:**
- Router LLM that analyzes tasks and determines the best model
- JSON-structured output for model selection
- System prompt defining model specializations
- Execution of the selected model on the original task

**Example Use Case:** A chat application that routes coding questions to code-specialized models, creative tasks to storytelling models, and reasoning tasks to math-optimized models.

**Code Implementation:**
The router determines which specialized model should handle a task:

```python
def run_router_workflow(user_prompt: str):
    # Which route to take
    selected_model = JSON_llm(
        ROUTER_PROMPT.format(user_query=user_prompt),
        ModelOutput,
        system_prompt=ROUTER_SYSTEM_PROMPT
    )
    
    # Take that route and run the LLM model
    response = run_llm(
        user_prompt=user_prompt, 
        model=selected_model['model']
    )
    return selected_model['model'], selected_model['reason'], response
```

Sources: [Agents/Conditional_Router_Agent_Workflow.ipynb:224-237](), [Agents/Conditional_Router_Agent_Workflow.ipynb:36-44]()

### 4. Parallel Subtask Agent

The Parallel Subtask Agent (Orchestrator) breaks down complex tasks into multiple subtasks that can be executed in parallel, then aggregates the results into a cohesive output. Unlike the Parallel Agent pattern, each subtask addresses a different part of the overall problem.

```mermaid
flowchart TD
    Input["Task Input"] --> Orchestrator["Orchestrator LLM"]
    Orchestrator --> |"Decompose"| TaskList["Subtask List"]
    
    TaskList --> SubTask1["SubTask 1"]
    TaskList --> SubTask2["SubTask 2"]
    TaskList --> SubTask3["SubTask 3"]
    
    SubTask1 --> |"Result 1"| Aggregator["Aggregator LLM"]
    SubTask2 --> |"Result 2"| Aggregator
    SubTask3 --> |"Result 3"| Aggregator
    
    Aggregator --> Output["Final Response"]
```

**Key Implementation Components:**
- Task decomposition to identify independent subtasks
- Parallel execution of subtasks using appropriate models
- Result aggregation to synthesize a comprehensive solution

**Example Use Case:** Analyzing a document by having different models extract key facts, generate summaries, and evaluate sentiment in parallel, then aggregating the insights.

Sources: [Agents/README.md:17]()

### 5. Looping Agent

The Looping Agent pattern implements an iterative improvement process, where outputs are evaluated and refined through repeated LLM calls until they meet quality criteria or reach a maximum iteration count.

```mermaid
flowchart TD
    Input["Task Input"] --> Generator["Generator LLM"]
    Generator --> Output["Generated Output"]
    Output --> Evaluator["Evaluator LLM"]
    
    Evaluator --> |"Quality Check"| Decision{"Meets Criteria?"}
    Decision --> |"No"| Feedback["Feedback"]
    Feedback --> Generator
    
    Decision --> |"Yes"| FinalOutput["Final Output"]
```

**Key Implementation Components:**
- Generator LLM that creates initial outputs
- Evaluator LLM that assesses output quality and provides feedback
- Loop mechanism that continues until quality criteria are met
- Maximum iteration count to prevent infinite loops

**Example Use Case:** Iteratively improving text generation, such as refining a business document until it meets specific quality criteria.

Sources: [Agents/README.md:18]()

### 6. Open Deep Research Agent

The Open Deep Research Agent implements a comprehensive research workflow combining web search with LLM processing to answer complex research questions. This multi-stage workflow includes query generation, information retrieval, content processing, gap analysis, and report synthesis.

```mermaid
flowchart TD
    Research["Research Topic"] --> PlanningLLM["Planning LLM"]
    PlanningLLM --> |"Generates"| Queries["Search Queries"]
    
    Queries --> Search["Web Search"]
    Search --> |"Results"| Processing["Content Processing LLM"]
    
    Processing --> |"Processed Results"| Evaluation["Completeness Evaluation LLM"]
    Evaluation --> |"Gaps Found"| FollowUp["Follow-up Queries"]
    FollowUp --> Search
    
    Evaluation --> |"Complete"| Filtering["Source Filtering LLM"]
    Filtering --> |"Relevant Sources"| Synthesis["Report Generation LLM"]
    Synthesis --> Report["Research Report"]
```

**Key Implementation Components:**
- Multiple specialized LLMs for different stages of the research process
- External search API integration
- Content filtering and summarization
- Iterative refinement based on information gaps
- Source evaluation and citation
- Structured report generation

**Example Use Case:** Conducting comprehensive research on complex topics requiring multiple sources and structured output, such as market analysis or literature review.

**Implementation Details:**
The Open Deep Research workflow involves:
1. Research planning to generate initial queries
2. Searching for information using external APIs
3. Processing and summarizing search results
4. Evaluating completeness and generating follow-up queries
5. Filtering sources for relevance and credibility
6. Synthesizing findings into a structured report

Sources: [Agents/Together_Open_Deep_Research_CookBook.ipynb:15-47](), [Agents/Together_Open_Deep_Research_CookBook.ipynb:344-421]()

## Implementation Patterns and Components

Agent workflows in the Together Cookbook share several common components and implementation patterns:

### Core Components

```mermaid
classDiagram
    class "Prompt Templates" {
        System prompts
        Task instructions
        Few-shot examples
        Output formatting guides
    }
    
    class "LLM Calls" {
        Model selection
        Temperature setting
        Token limits
        Response formatting
    }
    
    class "Task Decomposition" {
        Breaking complex tasks
        Identifying subtasks
        Dependency mapping
        Work distribution
    }
    
    class "Result Aggregation" {
        Combining outputs
        Conflict resolution
        Synthesis strategies
        Output formatting
    }
    
    class "Evaluation" {
        Quality assessment
        Feedback generation
        Completion criteria
        Decision points
    }
    
    "Prompt Templates" --> "LLM Calls" : Guides
    "Task Decomposition" --> "LLM Calls" : Distributes work to
    "LLM Calls" --> "Result Aggregation" : Outputs feed into
    "LLM Calls" --> "Evaluation" : Outputs assessed by
    "Evaluation" --> "LLM Calls" : Provides feedback to
```

1. **Prompt Templates** - Structured instructions that guide LLM behavior:
   - System prompts defining agent roles and capabilities
   - Task-specific instructions
   - Few-shot examples for complex patterns
   - Output formatting guidelines

2. **LLM Calls** - Interfaces to language models:
   - Model selection based on task requirements
   - Parameter settings (temperature, tokens, etc.)
   - Structured output formats (JSON, markdown, etc.)
   - Error handling and retry logic

3. **Task Decomposition** - Breaking complex tasks into manageable parts:
   - Problem analysis and subtask identification
   - Dependency mapping between subtasks
   - Distribution of work across models

4. **Result Aggregation** - Combining multiple outputs:
   - Merging strategies for multiple responses
   - Conflict resolution between contradictory outputs
   - Structure preservation in final outputs

5. **Evaluation** - Assessing output quality:
   - Quality metrics and assessment criteria
   - Feedback generation for improvement
   - Decision logic for workflow routing

Sources: [Agents/Serial_Chain_Agent_Workflow.ipynb](), [Agents/Parallel_Agent_Workflow.ipynb](), [Agents/Conditional_Router_Agent_Workflow.ipynb](), [Agents/Together_Open_Deep_Research_CookBook.ipynb]()

### Helper Functions and Common Patterns

Most agent implementations in the cookbook use similar helper functions:

1. **Basic LLM Call Function**:
```python
def run_llm(user_prompt: str, model: str, system_prompt: Optional[str] = None):
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    
    messages.append({"role": "user", "content": user_prompt})
    
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.7,
        max_tokens=4000,        
    )

    return response.choices[0].message.content
```

2. **JSON-structured Output Function**:
```python
def JSON_llm(user_prompt: str, schema: BaseModel, system_prompt: Optional[str] = None):
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    
    messages.append({"role": "user", "content": user_prompt})
    
    extract = client.chat.completions.create(
        messages=messages,
        model="meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo",
        response_format={
            "type": "json_object",
            "schema": schema.model_json_schema(),
        },
    )
    
    response = json.loads(extract.choices[0].message.content)
    return response
```

3. **Parallel Processing Pattern**:
```python
async def run_llm_parallel(user_prompt: str, model: str, system_prompt: str = None):
    # Implement retry logic and async processing
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    
    messages.append({"role": "user", "content": user_prompt})

    response = await async_client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.7,
        max_tokens=2000,
    )
    return response.choices[0].message.content
```

Sources: [Agents/Serial_Chain_Agent_Workflow.ipynb:108-149](), [Agents/Parallel_Agent_Workflow.ipynb:94-110](), [Agents/Conditional_Router_Agent_Workflow.ipynb:90-130]()

## Best Practices for Agent Workflows

### Model Selection

| Agent Type | Recommended Model Types | Considerations |
|------------|-------------------------|----------------|
| Serial Chain | Consistent models for related steps | Balance capability with consistency |
| Parallel Agent | Diverse models with complementary strengths | Include specialized models for task type |
| Conditional Router | Strong router model + specialized execution models | Router needs good task classification ability |
| Looping Agent | Strong evaluator model | Evaluator should be on par or stronger than generator |
| Deep Research | Balance performance with cost | Different tasks may need different strengths |

### Prompt Design

1. **Clear Role Definition**: Establish each agent's specific role in the workflow
2. **Explicit Task Boundaries**: Define exactly what each step should and shouldn't handle
3. **Context Preservation**: Ensure important context is maintained throughout multi-step processes
4. **Structured Outputs**: Use JSON mode or clear formatting instructions for predictable outputs
5. **Error Handling Guidance**: Include instructions for handling edge cases or unexpected inputs

### Error Handling and Robustness

1. Implement retry logic for API failures
2. Include fallback options when specialized models fail
3. Validate outputs against expected schemas
4. Add timeout mechanisms for long-running processes
5. Include circuit breakers to prevent cascading failures

Sources: [Agents/Serial_Chain_Agent_Workflow.ipynb](), [Agents/Parallel_Agent_Workflow.ipynb](), [Agents/Conditional_Router_Agent_Workflow.ipynb](), [Agents/Together_Open_Deep_Research_CookBook.ipynb]()

## When to Use Different Agent Patterns

| Pattern | Best For | Not Recommended For |
|---------|----------|---------------------|
| **Serial Chain** | Sequential dependent steps, progressive refinement | Tasks with independent components |
| **Parallel Agent** | Improving output quality through diverse perspectives | Simple tasks where a single model is sufficient |
| **Conditional Router** | Systems with diverse task types needing specialized handling | Homogeneous task sets |
| **Parallel Subtask** | Complex tasks with independent components | Simple tasks or highly sequential processes |
| **Looping Agent** | Tasks requiring iterative improvement to meet criteria | Time-sensitive applications with strict latency requirements |
| **Open Deep Research** | Comprehensive research requiring synthesis across sources | Simple factual queries or creative tasks |

Sources: [Agents/README.md](), [Agents/Serial_Chain_Agent_Workflow.ipynb](), [Agents/Parallel_Agent_Workflow.ipynb](), [Agents/Conditional_Router_Agent_Workflow.ipynb](), [Agents/Together_Open_Deep_Research_CookBook.ipynb]()

## Integration with Together AI Platform

Agent workflows leverage the Together AI API for model access, utilizing different models for specific tasks within the workflow. The integration relies on the `Together` and `AsyncTogether` client classes from the Together Python SDK.

```mermaid
flowchart TD
    subgraph "Together AI Platform"
        API["Together API"] --- Models["LLM Models"]
        API --- AsyncAPI["Async API Support"]
    end
    
    subgraph "Agent Workflow Components"
        Client["Together Client"] --- Workflow["Agent Workflow"]
        AsyncClient["AsyncTogether Client"] --- ParallelWorkflow["Parallel Execution"]
        
        Workflow --- SerialAgent["serial_chain_workflow()"]
        Workflow --- RouterAgent["run_router_workflow()"]
        ParallelWorkflow --- ParallelAgent["parallel_workflow()"]
        ParallelWorkflow --- ResearchAgent["perform_search()"]
    end
    
    API --> Client
    AsyncAPI --> AsyncClient
```

Key components for Together AI integration:
1. Initialize client with API key:
   ```python
   client = Together(api_key=TOGETHER_API_KEY)
   async_client = AsyncTogether(api_key=TOGETHER_API_KEY)  # For parallel operations
   ```

2. Model selection considerations:
   - Balance performance and cost
   - Match model capabilities to task requirements
   - Consider using specialized models for specific roles (e.g., code generation, creative tasks)

3. Asynchronous processing:
   - Use `AsyncTogether` for parallel workflows
   - Implement retry logic and error handling
   - Use `asyncio.gather()` for concurrent API calls

Sources: [Agents/Serial_Chain_Agent_Workflow.ipynb:97-99](), [Agents/Parallel_Agent_Workflow.ipynb:84-85](), [Agents/Conditional_Router_Agent_Workflow.ipynb:80-81](), [Agents/Together_Open_Deep_Research_CookBook.ipynb:319-320]()

---

