<!-- source: DeepWiki mcp.deepwiki.com · repo yoheinakajima/babyagi · page 4 Agents · fetched 2026-11-19 -->

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [babyagi/functionz/packs/drafts/choose_or_create_function.py](babyagi/functionz/packs/drafts/choose_or_create_function.py)
- [babyagi/functionz/packs/drafts/react_agent.py](babyagi/functionz/packs/drafts/react_agent.py)
- [babyagi/functionz/packs/drafts/self_build2.py](babyagi/functionz/packs/drafts/self_build2.py)

</details>



The Agents component in the BabyAGI framework provides autonomous reasoning and task execution capabilities. These agents serve as the bridge between natural language inputs and code execution, enabling the system to understand user requests, make decisions about how to fulfill those requests, and execute appropriate functions.

For information about specific AI capabilities like function generation, see [AI Components](#3). For details about the underlying function execution mechanisms, see [Execution Engine](#2.3).

## Agent System Architecture

The BabyAGI framework implements three core agent types, each serving a distinct purpose:

```mermaid
graph TD
    A["User Input"] --> B["Agents System"]
    
    B --> C1["react_agent()"]
    B --> C2["choose_or_create_function()"]
    B --> C3["generate_and_process_queries()"]
    
    C1 --> D1["get_all_functions_wrapper()"]
    C1 --> D2["get_function_wrapper()"]
    C1 --> D3["execute_function_wrapper()"]
    
    C2 --> D4["display_functions_wrapper()"]
    C2 --> D2
    C2 --> D3
    C2 --> E1["generate_function_from_description()"]
    
    C3 --> C2
    
    D1 --> F["Function Database"]
    D2 --> F
    D3 --> F
    D4 --> F
    E1 --> F
```

Sources: [babyagi/functionz/packs/drafts/react_agent.py](), [babyagi/functionz/packs/drafts/choose_or_create_function.py](), [babyagi/functionz/packs/drafts/self_build2.py]()

## Agent Types

| Agent Type | Primary Function | LLM Model | Key Features | Implementation |
|------------|------------------|-----------|--------------|----------------|
| ReAct Agent | Problem decomposition and solving | GPT-4-turbo | Chain-of-thought reasoning, iterative execution, detailed reasoning path | [react_agent.py]() |
| Function Selection Agent | Function selection and execution | GPT-4o-mini | Can use existing functions or create new ones, parameter generation | [choose_or_create_function.py]() |
| Self-Building Agent | Exploratory query generation | GPT-4o-mini | Generates diverse queries, builds system capabilities | [self_build2.py]() |

## ReAct Agent

The ReAct (Reasoning and Acting) agent implements a chain-of-thought approach to problem-solving. It takes a user input, breaks down the problem into steps, executes appropriate functions, and provides detailed reasoning.

### Function Signature

```python
def react_agent(input_text) -> str:
    """
    An agent that takes an input, plans using LLM, executes actions using functions,
    and continues until the task is complete using chain-of-thought techniques
    while providing detailed reasoning and function execution steps.
    """
```

### ReAct Agent Workflow

```mermaid
sequenceDiagram
    participant User
    participant "react_agent" as ReAct
    participant "Function System" as Functions
    participant "LiteLLM (GPT-4-turbo)" as LLM
    
    User->>ReAct: input_text
    ReAct->>Functions: get_all_functions_wrapper()
    Functions-->>ReAct: available_function_names
    
    loop for each function_name
        ReAct->>Functions: get_function_wrapper(func_name)
        Functions-->>ReAct: function_data
        ReAct->>ReAct: Construct tool definition
    end
    
    loop iterations < max_iterations
        ReAct->>LLM: Send context, tools, history
        LLM-->>ReAct: response_message
        
        alt tool_calls present
            loop for each tool_call
                ReAct->>ReAct: Extract function_name, function_args
                ReAct->>Functions: execute_function_wrapper(function_name, **function_args)
                Functions-->>ReAct: function_output
                ReAct->>ReAct: Update function_call_history
            end
        else
            ReAct->>ReAct: Task complete
        end
    end
    
    ReAct->>User: full_response
```

The ReAct agent:
1. Retrieves all available functions from the system [babyagi/functionz/packs/drafts/react_agent.py:29-32]()
2. Maps each function to a tool format that the LLM can understand [babyagi/functionz/packs/drafts/react_agent.py:36-64]()
3. Uses a system prompt that emphasizes chain-of-thought reasoning [babyagi/functionz/packs/drafts/react_agent.py:72-80]()
4. Iteratively calls the LLM to reason about the task and decide what actions to take [babyagi/functionz/packs/drafts/react_agent.py:94-117]()
5. Executes chosen functions and provides their outputs back to the LLM [babyagi/functionz/packs/drafts/react_agent.py:126-167]()
6. Maintains a history of function calls to avoid repetition [babyagi/functionz/packs/drafts/react_agent.py:69-101]()
7. Provides a detailed response with the full reasoning path, function calls, and final answer [babyagi/functionz/packs/drafts/react_agent.py:173-190]()

Sources: [babyagi/functionz/packs/drafts/react_agent.py]()

## Function Selection Agent

The Function Selection agent decides whether to use an existing function or create a new one based on the user's input. It provides a bridge between natural language user requests and executable functions.

### Function Signature

```python
def choose_or_create_function(user_input: str) -> dict:
    """
    Takes user input, compares against existing functions, decides whether to use an existing function 
    or generate a new one, then executes the function with generated parameters.
    """
```

### Function Selection Agent Workflow

```mermaid
sequenceDiagram
    participant User
    participant "choose_or_create_function" as FSAgent
    participant "Function System" as Functions
    participant "LiteLLM (GPT-4o-mini)" as LLM
    participant "generate_function_from_description" as Generator
    
    User->>FSAgent: user_input
    FSAgent->>Functions: display_functions_wrapper()
    Functions-->>FSAgent: existing_functions
    
    FSAgent->>LLM: Decision prompt with user_input and existing_functions
    LLM-->>FSAgent: FunctionDecision response
    
    alt use_existing_function
        FSAgent->>Functions: get_function_wrapper(function_name)
        Functions-->>FSAgent: function_info
    else
        FSAgent->>Generator: generate_function_from_description(function_description)
        Generator-->>FSAgent: gen_result with function_name
        FSAgent->>Functions: get_function_wrapper(function_name)
        Functions-->>FSAgent: function_info
    end
    
    FSAgent->>LLM: Parameter prompt with user_input and function_info
    LLM-->>FSAgent: function_params
    
    FSAgent->>Functions: execute_function_wrapper(function_name, **function_params)
    Functions-->>FSAgent: execution_result
    
    FSAgent->>User: Result with intermediate_steps
```

The Function Selection agent:
1. Fetches existing functions from the system [babyagi/functionz/packs/drafts/choose_or_create_function.py:37-43]()
2. Uses an LLM to analyze whether an existing function can fulfill the user's request [babyagi/functionz/packs/drafts/choose_or_create_function.py:76-96]()
3. If an existing function can be used, it selects that function [babyagi/functionz/packs/drafts/choose_or_create_function.py:102-104]()
4. If a new function is needed, it uses the function generation system to create it [babyagi/functionz/packs/drafts/choose_or_create_function.py:105-124]()
5. Uses an LLM to determine appropriate parameters for the function based on the user input [babyagi/functionz/packs/drafts/choose_or_create_function.py:164-185]()
6. Executes the function with the determined parameters [babyagi/functionz/packs/drafts/choose_or_create_function.py:192-198]()
7. Returns the execution result along with intermediate steps [babyagi/functionz/packs/drafts/choose_or_create_function.py:204-207]()

Sources: [babyagi/functionz/packs/drafts/choose_or_create_function.py]()

## Self-Building Agent

The Self-Building agent generates synthetic queries based on a user description and processes each query using the Function Selection agent. This allows the system to explore and expand its capabilities.

### Function Signature

```python
def generate_and_process_queries(user_description: str, num_queries: int) -> dict:
    """
    Generates X synthetic queries based on the user description and processes each query
    using the choose_or_create_function.
    """
```

### Self-Building Agent Workflow

```mermaid
sequenceDiagram
    participant User
    participant "generate_and_process_queries" as SBAgent
    participant "choose_or_create_function" as FSAgent
    participant "LiteLLM (GPT-4o-mini)" as LLM
    
    User->>SBAgent: user_description, num_queries
    SBAgent->>LLM: Generation prompt with user_description and num_queries
    LLM-->>SBAgent: QueryGenerationResponse with synthetic_queries
    
    loop for each query in synthetic_queries
        SBAgent->>FSAgent: choose_or_create_function(query)
        FSAgent-->>SBAgent: query_result
        SBAgent->>SBAgent: Update results
    end
    
    SBAgent->>User: Results with intermediate_steps
```

The Self-Building agent:
1. Takes a user description and a number of queries to generate [babyagi/functionz/packs/drafts/self_build2.py:24-35]()
2. Uses an LLM to generate diverse synthetic queries based on the description [babyagi/functionz/packs/drafts/self_build2.py:76-96]()
3. Processes each query using the Function Selection agent [babyagi/functionz/packs/drafts/self_build2.py:116-130]()
4. Compiles the results of each query execution [babyagi/functionz/packs/drafts/self_build2.py:122-130]()
5. Returns the combined results with intermediate steps [babyagi/functionz/packs/drafts/self_build2.py:142-145]()

Sources: [babyagi/functionz/packs/drafts/self_build2.py]()

## Agent Decision Flow

The following diagram illustrates how the three agent types work together to handle user requests and potentially expand system capabilities:

```mermaid
graph TD
    A["User Request"] --> B["Direct Query"]
    A --> C["High-Level Description"]
    
    B --> D["choose_or_create_function"]
    C --> E["generate_and_process_queries"]
    
    D --> F{{"Decision"}}
    F -- "Use Existing" --> G["Execute Existing Function"]
    F -- "Create New" --> H["Generate New Function"]
    H --> G
    
    E --> I["Generate Synthetic Queries"]
    I --> J["Process Each Query"]
    J --> D
    
    G --> K["Complex Reasoning Required?"]
    K -- "Yes" --> L["react_agent"]
    K -- "No" --> M["Direct Result"]
    
    L --> N["Chain-of-Thought Reasoning"]
    N --> O["Execute Function Sequence"]
    O --> P["Final Result"]
    
    M --> P
```

Sources: [babyagi/functionz/packs/drafts/react_agent.py](), [babyagi/functionz/packs/drafts/choose_or_create_function.py](), [babyagi/functionz/packs/drafts/self_build2.py]()

## Dependencies and Integration

All agents are implemented as functions registered with the `func.register_function` decorator and have specific dependencies:

### ReAct Agent Dependencies
```python
@func.register_function(
    metadata={
        "description": "An agent that takes an input, plans using LLM, executes actions using functions from display_functions_wrapper(), and continues until the task is complete using chain-of-thought techniques while providing detailed reasoning and function execution steps."
    },
    imports=["litellm", "json", "copy"],
    dependencies=["get_function_wrapper", "execute_function_wrapper", "get_all_functions_wrapper"],
    key_dependencies=["OPENAI_API_KEY"]
)
```

### Function Selection Agent Dependencies
```python
@func.register_function(
    metadata={"description": "Choose or create a function based on user input and execute it."},
    dependencies=[
        "display_functions_wrapper",
        "get_function_wrapper",
        "execute_function_wrapper", 
        "generate_function_from_description"
    ],
    imports=[
        {"name": "litellm", "lib": "litellm"},
        {"name": "pydantic", "lib": "pydantic"},
        {"name": "typing", "lib": "typing"},
        {"name": "json", "lib": "json"},
    ]
)
```

### Self-Building Agent Dependencies
```python
@func.register_function(
    metadata={
        "name": "generate_and_process_queries",
        "description": "Generates a specified number of synthetic queries based on a user description and processes each query using the choose_or_create_function.",
    },
    dependencies=[
        "choose_or_create_function",
        "litellm.completion",
    ],
    imports=[
        {"name": "litellm", "lib": "litellm"},
        {"name": "pydantic", "lib": "pydantic"},
        {"name": "typing", "lib": "typing"},
        {"name": "json", "lib": "json"},
    ]
)
```

Sources: [babyagi/functionz/packs/drafts/react_agent.py:3-10](), [babyagi/functionz/packs/drafts/choose_or_create_function.py:3-16](), [babyagi/functionz/packs/drafts/self_build2.py:3-22]()

## System Integration

The Agents component integrates with several other components of the BabyAGI framework:

```mermaid
graph TD
    A["User Interface"] --> B["Agents"]
    
    B --> C1["ReAct Agent"]
    B --> C2["Function Selection Agent"]
    B --> C3["Self-Building Agent"]
    
    C1 --> D["Function Execution Engine"]
    C2 --> D
    C2 --> E["Function Generation System"]
    C3 --> C2
    
    D --> F["Function Database"]
    E --> F
    
    G["LLM Integration"] --> C1
    G --> C2
    G --> C3
    G --> E
```

Agents interact with these other framework components:

1. **Function Registration and Management** (See [Function Registration and Management](#2.1)) - Agents retrieve function information and register new functions
2. **Execution Engine** (See [Execution Engine](#2.3)) - Agents execute functions with appropriate parameters
3. **AI Components** (See [AI Components](#3)) - Agents use language models for reasoning, decision-making, and generation
4. **AI Function Generation** (See [AI Function Generation](#3.1)) - The Function Selection agent can trigger function generation when needed

Sources: [babyagi/functionz/packs/drafts/react_agent.py](), [babyagi/functionz/packs/drafts/choose_or_create_function.py](), [babyagi/functionz/packs/drafts/self_build2.py]()

---

