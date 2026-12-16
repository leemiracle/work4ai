<!-- source: DeepWiki mcp.deepwiki.com · repo ValueCell-ai/valuecell · extra page Execution Planner · fetched 2026-11-12 -->

# SuperAgent Triage and Execution Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/valuecell/core/coordinate/tests/test_e2e_persistence.py](python/valuecell/core/coordinate/tests/test_e2e_persistence.py)
- [python/valuecell/core/plan/planner.py](python/valuecell/core/plan/planner.py)
- [python/valuecell/core/plan/prompts.py](python/valuecell/core/plan/prompts.py)
- [python/valuecell/core/plan/tests/test_planner.py](python/valuecell/core/plan/tests/test_planner.py)
- [python/valuecell/core/super_agent/core.py](python/valuecell/core/super_agent/core.py)
- [python/valuecell/core/super_agent/prompts.py](python/valuecell/core/super_agent/prompts.py)
- [python/valuecell/core/super_agent/tests/test_model_consistency_restart.py](python/valuecell/core/super_agent/tests/test_model_consistency_restart.py)
- [python/valuecell/core/super_agent/tests/test_super_agent.py](python/valuecell/core/super_agent/tests/test_super_agent.py)

</details>



## Purpose and Scope

This document describes how user requests flow through the SuperAgent triage layer and ExecutionPlanner to produce actionable execution plans. The SuperAgent performs lightweight analysis to determine whether to answer directly or hand off to the ExecutionPlanner. The ExecutionPlanner then converts user queries into structured `ExecutionPlan` objects containing tasks, with Human-in-the-Loop (HITL) support for clarification when needed.

For information about how the orchestrator coordinates SuperAgent and Planner, see [AgentOrchestrator and Request Lifecycle](#2.1.1). For details on task execution, see [Task Execution and Conversation Management](#2.1.3).

---

## Overview

The planning system has two main phases:

1. **SuperAgent Triage**: A lightweight agent analyzes the user input and either answers directly (for simple queries) or hands off an enriched query to the planner
2. **Execution Planning**: The ExecutionPlanner converts the query into an `ExecutionPlan` containing tasks, requesting clarification via HITL when needed

**Key components:**
- **SuperAgent** [python/valuecell/core/super_agent/core.py:35-128](): Triages requests and returns `SuperAgentOutcome` 
- **ExecutionPlanner** [python/valuecell/core/plan/planner.py:77-432](): Creates `ExecutionPlan` from user input
- **UserInputRequest** [python/valuecell/core/plan/planner.py:39-75](): Represents HITL clarification requests during planning
- **PlannerResponse** [python/valuecell/core/plan/models.py](): Schema for planner output

Sources: [python/valuecell/core/super_agent/core.py:35-128](), [python/valuecell/core/plan/planner.py:77-432](), [docs/CORE_ARCHITECTURE.md:183-198]()

---

## Architecture Overview

The triage and planning subsystem consists of SuperAgent and ExecutionPlanner working in sequence:

**Triage and Planning Flow**
```mermaid
graph TB
    UI["UserInput"] --> SA["SuperAgent"]
    SA -->|"decision=ANSWER"| Resp["Direct answer"]
    SA -->|"decision=HANDOFF_TO_PLANNER"| EP["ExecutionPlanner"]
    EP --> RC["RemoteConnections<br/>(agent discovery)"]
    EP -->|"needs clarification"| UIR["UserInputRequest"]
    UIR --> Callback["user_input_callback"]
    EP -->|"plan ready"| Plan["ExecutionPlan"]
    Plan --> Tasks["List[Task]"]
```

**Key Classes and Their Roles**

| Class | File | Responsibility |
|-------|------|----------------|
| `SuperAgent` | [python/valuecell/core/super_agent/core.py:35-128]() | Triages user input, returns `SuperAgentOutcome` |
| `SuperAgentOutcome` | [python/valuecell/core/super_agent/core.py:23-33]() | Decision schema (ANSWER or HANDOFF_TO_PLANNER) |
| `ExecutionPlanner` | [python/valuecell/core/plan/planner.py:77-432]() | Creates execution plans from queries |
| `UserInputRequest` | [python/valuecell/core/plan/planner.py:39-75]() | HITL clarification request with async response |
| `ExecutionPlan` | [python/valuecell/core/plan/models.py]() | Container for tasks and guidance |
| `Task` | [python/valuecell/core/task/models.py]() | Individual agent invocation specification |

Sources: [python/valuecell/core/super_agent/core.py:35-128](), [python/valuecell/core/plan/planner.py:77-432](), [python/valuecell/core/plan/models.py]()

---

## SuperAgent: Request Triage

The `SuperAgent` is the first layer that processes user input. It performs a lightweight analysis to decide whether to answer directly or hand off to the ExecutionPlanner.

### SuperAgent Class

The `SuperAgent` [python/valuecell/core/super_agent/core.py:35-128]() uses lazy initialization to avoid startup failures when API keys are missing:

```python
class SuperAgent:
    def __init__(self) -> None:
        self.agent: Optional[Agent] = None
    
    def _get_or_init_agent(self) -> Optional[Agent]:
        # Lazy init on first use
        # Returns None if model/provider unavailable
```

The underlying Agno `Agent` [python/valuecell/core/super_agent/core.py:58-78]() is configured with:
- `instructions`: Triage guidelines from [python/valuecell/core/super_agent/prompts.py:10-54]()
- `output_schema`: `SuperAgentOutcome` 
- `expected_output`: Expected JSON format from [python/valuecell/core/super_agent/prompts.py:57-136]()

### SuperAgentOutcome Schema

The `SuperAgentOutcome` [python/valuecell/core/super_agent/core.py:23-33]() model defines the triage result:

```python
class SuperAgentOutcome(BaseModel):
    decision: SuperAgentDecision  # "answer" or "handoff_to_planner"
    answer_content: Optional[str]   # Direct answer when decision is ANSWER
    enriched_query: Optional[str]   # Restatement to forward to Planner
    reason: Optional[str]           # Brief rationale
```

**Decision Types**

| Decision | When Used | Output Fields |
|----------|-----------|---------------|
| `ANSWER` | Simple, factual queries that can be answered directly | `answer_content`, `reason` |
| `HANDOFF_TO_PLANNER` | Complex queries requiring multi-step execution or tools | `enriched_query`, `reason` |

### Triage Logic

When `SuperAgent.run(user_input)` [python/valuecell/core/super_agent/core.py:84-127]() is called:

1. Lazy-initialize the agent if needed
2. If initialization fails, return `HANDOFF_TO_PLANNER` with fallback reason [python/valuecell/core/super_agent/core.py:88-94]()
3. Run the agent with the user query [python/valuecell/core/super_agent/core.py:102-107]()
4. Validate the response is a `SuperAgentOutcome` [python/valuecell/core/super_agent/core.py:118-127]()
5. If malformed, wrap in `ANSWER` decision with error message [python/valuecell/core/super_agent/core.py:119-126]()

**Error Handling**

The SuperAgent handles errors gracefully:
- **Model unavailable**: Returns `HANDOFF_TO_PLANNER` with reason "SuperAgent unavailable: missing model/provider configuration" [python/valuecell/core/super_agent/core.py:90-94]()
- **Run exception**: Returns `ANSWER` with error description [python/valuecell/core/super_agent/core.py:108-115]()
- **Malformed response**: Returns `ANSWER` with "produced a malformed response" message [python/valuecell/core/super_agent/core.py:119-126]()

Sources: [python/valuecell/core/super_agent/core.py:35-128](), [python/valuecell/core/super_agent/prompts.py:10-136]()

---

## ExecutionPlanner: Task Generation

The `ExecutionPlanner` [python/valuecell/core/plan/planner.py:77-432]() converts user queries (often enriched by SuperAgent) into structured `ExecutionPlan` objects containing tasks.

### Planner Initialization

```python
ExecutionPlanner(agent_connections: RemoteConnections)
```

The planner uses `RemoteConnections` [python/valuecell/core/plan/planner.py:86-92]() to:
- Discover available agents via `get_planable_agent_cards()` [python/valuecell/core/plan/planner.py:274-275]()
- Access agent descriptions via `get_agent_card(name)` [python/valuecell/core/plan/planner.py:372-378]()

Like SuperAgent, the planner uses lazy initialization [python/valuecell/core/plan/planner.py:94-133]() to avoid startup failures.

### Planning Process

When `create_plan(user_input, user_input_callback, thread_id)` [python/valuecell/core/plan/planner.py:134-176]() is called:

1. Create an empty `ExecutionPlan` [python/valuecell/core/plan/planner.py:158-164]()
2. Analyze input and create tasks via `_analyze_input_and_create_tasks()` [python/valuecell/core/plan/planner.py:167-172]()
3. Populate `plan.tasks` and `plan.guidance_message` [python/valuecell/core/plan/planner.py:173-174]()
4. Return the plan

### Planner Input/Output Schemas

**Input**: `PlannerInput` [python/valuecell/core/plan/models.py]()
```python
PlannerInput(
    target_agent_name: str,  # Specified agent or empty
    query: str               # User query
)
```

**Output**: `PlannerResponse` [python/valuecell/core/plan/models.py]()
```python
PlannerResponse(
    adequate: bool,              # True if plan is ready
    reason: str,                 # Planning rationale
    tasks: List[_TaskBrief],     # Task specifications
    guidance_message: Optional[str]  # User-facing guidance when inadequate
)
```

### Task Creation

The planner converts `_TaskBrief` objects from the LLM response into `Task` objects [python/valuecell/core/plan/planner.py:315-357]():

```python
def _create_task(task_brief, user_id, conversation_id, thread_id, 
                 handoff_from_super_agent) -> Task:
    # When handing off from SuperAgent, create NEW conversation_id
    # but preserve parent thread_id
    if handoff_from_super_agent:
        conversation_id = generate_conversation_id()
    
    return Task(
        conversation_id=conversation_id,
        thread_id=thread_id,
        user_id=user_id,
        agent_name=task_brief.agent_name,
        status=TaskStatus.PENDING,
        title=task_brief.title,
        query=task_brief.query,
        pattern=task_brief.pattern,
        schedule_config=task_brief.schedule_config,
        handoff_from_super_agent=handoff_from_super_agent
    )
```

The `handoff_from_super_agent` flag [python/valuecell/core/plan/planner.py:309]() indicates whether the task originated from a SuperAgent handoff (vs. direct agent targeting by user).

### Agent Validation

Before returning tasks, the planner validates agent names [python/valuecell/core/plan/planner.py:274-298]():

1. Get `planable_agent_names` from `agent_connections.get_planable_agent_cards()` [python/valuecell/core/plan/planner.py:274-275]()
2. Check each task's `agent_name` is in the set [python/valuecell/core/plan/planner.py:276-280]()
3. If invalid agents found, return empty task list with guidance [python/valuecell/core/plan/planner.py:287-298]()

This prevents hallucinated or unavailable agent names from reaching execution.

### ExecutionPlan Structure

An `ExecutionPlan` [python/valuecell/core/plan/models.py]() contains:

| Field | Type | Purpose |
|-------|------|---------|
| `plan_id` | str | Unique identifier |
| `conversation_id` | str | Super Agent's conversation ID |
| `user_id` | str | Originating user |
| `orig_query` | str | Original user query |
| `tasks` | List[Task] | Tasks to execute |
| `guidance_message` | Optional[str] | User-facing message when plan is inadequate |
| `created_at` | str | ISO timestamp |

Sources: [python/valuecell/core/plan/planner.py:77-432](), [python/valuecell/core/plan/models.py]()

---

## Human-in-the-Loop (HITL) Support

The planner supports HITL by pausing plan creation when clarification is needed. This is coordinated via `UserInputRequest` objects and async callbacks.

### UserInputRequest Class

The `UserInputRequest` [python/valuecell/core/plan/planner.py:39-75]() class enables async waiting for user responses:

```python
class UserInputRequest:
    def __init__(self, prompt: str):
        self.prompt = prompt                # Question for the user
        self.response: Optional[str] = None # User's answer
        self.event = asyncio.Event()        # Sync primitive
    
    async def wait_for_response(self) -> str:
        await self.event.wait()
        return self.response
    
    def provide_response(self, response: str):
        self.response = response
        self.event.set()  # Wake awaiter
```

### Planner Callback Mechanism

The planner's `create_plan()` method accepts a `user_input_callback` [python/valuecell/core/plan/planner.py:137]():

```python
async def create_plan(
    self,
    user_input: UserInput,
    user_input_callback: Callable,  # Called with UserInputRequest
    thread_id: str,
) -> ExecutionPlan:
```

During planning, the callback is invoked when the underlying agent pauses [python/valuecell/core/plan/planner.py:232-250]():

1. Agent run returns `is_paused=True` [python/valuecell/core/plan/planner.py:233]()
2. For each tool requiring user input, create `UserInputRequest` [python/valuecell/core/plan/planner.py:234-243]()
3. Call `await user_input_callback(request)` [python/valuecell/core/plan/planner.py:241]()
4. Await `request.wait_for_response()` [python/valuecell/core/plan/planner.py:242]()
5. Populate tool field with user value [python/valuecell/core/plan/planner.py:243]()
6. Continue agent execution with updated tools [python/valuecell/core/plan/planner.py:245-250]()

### HITL Loop Example

```mermaid
sequenceDiagram
    participant EP as "ExecutionPlanner"
    participant Agent as "Agno Agent"
    participant UIR as "UserInputRequest"
    participant Callback as "user_input_callback"
    participant User as "User"
    
    EP->>Agent: "agent.run(PlannerInput)"
    Agent-->>EP: "run_response.is_paused=True"
    
    loop "For each tool requiring input"
        EP->>UIR: "new UserInputRequest(field.description)"
        EP->>Callback: "await callback(request)"
        Note over Callback: "Surface to orchestrator/UI"
        Callback->>User: "Show prompt"
        User-->>Callback: "Provide answer"
        Callback->>UIR: "provide_response(answer)"
        EP->>UIR: "await wait_for_response()"
        UIR-->>EP: "user value"
        EP->>Agent: "field.value = user_value"
    end
    
    EP->>Agent: "agent.continue_run(updated_tools)"
    Agent-->>EP: "run_response.is_paused=False"
    Agent-->>EP: "run_response.content = PlannerResponse"
```

### Paused Run Continuation

When the agent returns a paused response, the planner continues execution [python/valuecell/core/plan/planner.py:245-253]():

```python
# Continue agent execution with updated inputs
run_response = agent.continue_run(
    run_response=run_response,
    updated_tools=run_response.tools,
)

if not run_response.is_paused:
    break  # Planning complete
```

The loop repeats until `is_paused=False`, allowing multiple rounds of clarification.

Sources: [python/valuecell/core/plan/planner.py:39-75](), [python/valuecell/core/plan/planner.py:134-176](), [python/valuecell/core/plan/planner.py:232-253]()

---

## Planning Tools

The planner uses tools to discover and query agent capabilities. These tools are registered with the underlying Agno agent [python/valuecell/core/plan/planner.py:107-112]().

### tool_get_agent_description

Returns capability details for a specific agent [python/valuecell/core/plan/planner.py:359-380]():

```python
def tool_get_agent_description(self, agent_name: str) -> str:
    if card := self.agent_connections.get_agent_card(agent_name):
        if isinstance(card, AgentCard):
            return agentcard_to_prompt(card)
        # Handle dict or other formats
    return "The requested agent could not be found or is not available."
```

**Use case**: When the user specifies a target agent or the planner needs detailed info about a candidate agent's skills.

### tool_get_enabled_agents

Returns descriptions of all planable agents [python/valuecell/core/plan/planner.py:381-388]():

```python
def tool_get_enabled_agents(self) -> str:
    map_agent_name_to_card = self.agent_connections.get_planable_agent_cards()
    parts = []
    for agent_name, card in map_agent_name_to_card.items():
        parts.append(f"<{agent_name}>")
        parts.append(agentcard_to_prompt(card))
        parts.append(f"</{agent_name}>\n")
    return "\n".join(parts)
```

**Use case**: When the user doesn't specify a target agent, the planner calls this tool to select the best-fit agent.

### AgentCard to Prompt Conversion

The `agentcard_to_prompt()` function [python/valuecell/core/plan/planner.py:391-431]() formats agent cards for LLM consumption:

```
# Agent: {name}

**Description:** {description}

## Available Skills

### 1. {skill.name} (`{skill.id}`)
**Description:** {skill.description}
**Examples:**
- {example}
**Tags:** {tag1}, {tag2}
```

This structured format helps the LLM understand agent capabilities and select appropriate agents for tasks.

Sources: [python/valuecell/core/plan/planner.py:359-431]()

---

## Plan Validation and Error Handling

The planner performs several validation and error handling steps to ensure robust operation.

### Inadequate Plan Handling

When the planner determines it cannot create a satisfactory plan, it returns an empty task list with guidance [python/valuecell/core/plan/planner.py:267-272]():

```python
if not plan_raw.adequate or not plan_raw.tasks:
    guidance_message = plan_raw.guidance_message or plan_raw.reason
    logger.info(f"Planner needs user guidance: {guidance_message}")
    return [], guidance_message  # Empty tasks, guidance message
```

The `guidance_message` field provides user-facing explanation. The orchestrator detects this case via `plan.guidance_message` [python/valuecell/core/task/executor.py:118-128]() and surfaces the message to the user.

### Agent Name Validation

Before returning tasks, the planner validates all agent names [python/valuecell/core/plan/planner.py:274-298]():

```python
planable_cards = self.agent_connections.get_planable_agent_cards()
planable_agent_names = set(planable_cards.keys())
invalid_agents = {
    t.agent_name for t in plan_raw.tasks 
    if t.agent_name not in planable_agent_names
}
if invalid_agents:
    guidance_message = (
        f"Planner selected unsupported agent(s): {invalid_list}. "
        f"Maybe the chosen model hallucinated."
    )
    return [], guidance_message
```

This prevents execution of tasks targeting non-existent or disabled agents.

### Malformed Response Handling

If the agent produces invalid output, the planner returns a guidance message [python/valuecell/core/plan/planner.py:257-264]():

```python
if not isinstance(plan_raw, PlannerResponse):
    return (
        [],
        f"Planner produced a malformed response: `{plan_raw}`. "
        f"Please check the capabilities of your model `{model_description}`."
    )
```

### Lazy Initialization Failure

If the planner agent cannot be initialized (e.g., missing API key), `_get_or_init_agent()` returns `None` [python/valuecell/core/plan/planner.py:94-133](). The `create_plan()` method detects this and returns guidance [python/valuecell/core/plan/planner.py:203-208]():

```python
agent = self._get_or_init_agent()
if agent is None:
    return [], (
        "Planner is unavailable: failed to initialize model/provider. "
        "Please configure a valid API key or provider settings and retry."
    )
```

### Agent Execution Errors

If the agent run itself fails (e.g., API error), the planner catches the exception and returns guidance [python/valuecell/core/plan/planner.py:225-230]():

```python
try:
    run_response = agent.run(PlannerInput(...))
except Exception as exc:
    return [], (
        f"Planner encountered an error during execution: {exc}. "
        f"Please check the capabilities of your model `{model_description}`."
    )
```

All error paths return empty task lists with guidance messages, ensuring the system never proceeds with invalid plans.

Sources: [python/valuecell/core/plan/planner.py:134-314]()

---

## Complete Triage and Planning Flow

The following diagram shows how a user request flows through SuperAgent triage and ExecutionPlanner to produce an execution plan:

**End-to-End Triage and Planning Sequence**
```mermaid
sequenceDiagram
    autonumber
    participant User
    participant Orchestrator as "AgentOrchestrator"
    participant SA as "SuperAgent"
    participant SAAgent as "SuperAgent.agent<br/>(Agno Agent)"
    participant EP as "ExecutionPlanner"
    participant EPAgent as "Planner.agent<br/>(Agno Agent)"
    participant RC as "RemoteConnections"
    participant Callback as "user_input_callback"
    
    User->>Orchestrator: "UserInput(query)"
    
    rect rgb(240, 248, 255)
        Note over Orchestrator,SAAgent: "Phase 1: SuperAgent Triage"
        Orchestrator->>SA: "run(user_input)"
        SA->>SAAgent: "agent.arun(query)"
        SAAgent-->>SA: "SuperAgentOutcome"
        
        alt "decision == ANSWER"
            SA-->>Orchestrator: "SuperAgentOutcome(decision=ANSWER, answer_content)"
            Orchestrator->>User: "Emit answer as message"
            Note over Orchestrator: "Done - no planning needed"
        else "decision == HANDOFF_TO_PLANNER"
            SA-->>Orchestrator: "SuperAgentOutcome(decision=HANDOFF, enriched_query)"
        end
    end
    
    rect rgb(255, 250, 240)
        Note over Orchestrator,EPAgent: "Phase 2: Execution Planning"
        Orchestrator->>EP: "create_plan(enriched_query, callback, thread_id)"
        EP->>RC: "get_planable_agent_cards()"
        RC-->>EP: "Map[agent_name -> AgentCard]"
        EP->>EPAgent: "agent.run(PlannerInput)"
        
        alt "Agent needs clarification"
            EPAgent-->>EP: "is_paused=True, tools_requiring_user_input"
            loop "For each user input field"
                EP->>Callback: "await callback(UserInputRequest)"
                Callback->>User: "Surface prompt to UI"
                User-->>Callback: "Provide answer"
                Callback-->>EP: "request.provide_response()"
            end
            EP->>EPAgent: "agent.continue_run(updated_tools)"
        end
        
        EPAgent-->>EP: "PlannerResponse"
        
        alt "Plan inadequate or invalid"
            EP-->>Orchestrator: "ExecutionPlan(tasks=[], guidance_message)"
            Orchestrator->>User: "Emit guidance message"
        else "Plan valid"
            EP->>EP: "Validate agent names"
            EP->>EP: "_create_task() for each TaskBrief"
            EP-->>Orchestrator: "ExecutionPlan(tasks=[Task, ...])"
            Orchestrator->>User: "Execute tasks"
        end
    end
```

### Key Decision Points

**SuperAgent Decision Matrix**

| User Query Type | Decision | Outcome |
|-----------------|----------|---------|
| "What is 2+2?" | `ANSWER` | Direct answer: "4" |
| "Analyze TSLA financials" | `HANDOFF_TO_PLANNER` | Enriched query forwarded to planner |
| "Monitor BTC every hour" | `HANDOFF_TO_PLANNER` | Scheduling intent forwarded to planner |

**Planner Decision Matrix**

| Scenario | PlannerResponse.adequate | Result |
|----------|--------------------------|--------|
| User specified valid agent | `true` | Single task with user query |
| Agent selection successful | `true` | Task(s) for best-fit agent |
| Missing info (e.g., schedule confirmation) | `false` | HITL triggered via callback |
| Invalid/hallucinated agent name | `true` (but filtered) | Empty tasks + guidance message |
| Model error or unavailable | N/A | Empty tasks + error guidance |

### Error Recovery Paths

```mermaid
flowchart TD
    Start["User Query"] --> SA["SuperAgent.run()"]
    
    SA --> SAInit{"Agent initialized?"}
    SAInit -->|No| SAFallback["Return HANDOFF_TO_PLANNER<br/>with fallback reason"]
    SAInit -->|Yes| SAExec["Execute agent.arun()"]
    
    SAExec --> SAErr{"Exception?"}
    SAErr -->|Yes| SAErrResp["Return ANSWER with<br/>error description"]
    SAErr -->|No| SAValidate{"Valid SuperAgentOutcome?"}
    
    SAValidate -->|No| SAMalformed["Return ANSWER with<br/>malformed response message"]
    SAValidate -->|Yes| SADec{"decision?"}
    
    SADec -->|ANSWER| Done["Emit answer to user"]
    SADec -->|HANDOFF| EP["ExecutionPlanner.create_plan()"]
    
    EP --> EPInit{"Agent initialized?"}
    EPInit -->|No| EPFallback["Return guidance: planner unavailable"]
    EPInit -->|Yes| EPExec["Execute agent.run()"]
    
    EPExec --> EPErr{"Exception?"}
    EPErr -->|Yes| EPErrResp["Return guidance with error"]
    EPErr -->|No| EPValidate{"Valid PlannerResponse?"}
    
    EPValidate -->|No| EPMalformed["Return guidance: malformed response"]
    EPValidate -->|Yes| EPCheck{"adequate && tasks?"}
    
    EPCheck -->|No| EPGuidance["Return guidance_message to user"]
    EPCheck -->|Yes| EPNames{"Valid agent names?"}
    
    EPNames -->|No| EPInvalid["Return guidance: unsupported agents"]
    EPNames -->|Yes| EPTasks["Create Task objects"]
    
    EPTasks --> Execute["Execute tasks"]
    
    SAFallback --> EP
    SAErrResp --> Done
    SAMalformed --> Done
    EPFallback --> Done
    EPErrResp --> Done
    EPMalformed --> Done
    EPGuidance --> Done
    EPInvalid --> Done
    Execute --> Done
```

Sources: [python/valuecell/core/super_agent/core.py:35-128](), [python/valuecell/core/plan/planner.py:134-314](), [docs/CORE_ARCHITECTURE.md:183-198]()

---

## Complete HITL Flow Example

The following diagram shows a complete HITL interaction from initial query through clarification to final execution:

```mermaid
sequenceDiagram
    autonumber
    participant User
    participant Frontend
    participant Orch as "AgentOrchestrator"
    participant CM as "ConversationManager"
    participant Planner as "ExecutionPlanner"
    participant UIM as "UserInputManager"
    participant EC as "ExecutionContext Dict"
    
    User->>Frontend: "Analyze AAPL"
    Frontend->>Orch: "process_user_input(query)"
    Orch->>CM: "get_conversation() or create"
    Orch->>Planner: "create_plan(user_input, callback)"
    
    Note over Planner: "Detects missing info:<br/>time period not specified"
    
    Planner->>Orch: "callback(UserInputRequest)"
    Orch->>UIM: "add_request(conversation_id, request)"
    Orch->>EC: "store ExecutionContext(stage='planning')"
    Orch->>CM: "conversation.require_user_input()"
    Orch->>Frontend: "plan_require_user_input(prompt)"
    Frontend->>User: "Display: What time period?"
    
    Note over User: "User provides clarification"
    
    User->>Frontend: "Last quarter"
    Frontend->>Orch: "process_user_input('Last quarter')"
    Orch->>CM: "get_conversation() - status=REQUIRE_USER_INPUT"
    Orch->>EC: "retrieve ExecutionContext"
    Orch->>EC: "validate_user() and !is_expired()"
    Orch->>UIM: "provide_response('Last quarter')"
    UIM->>Planner: "wake planning task"
    Orch->>CM: "conversation.activate()"
    Orch->>Frontend: "thread_started(new_thread_id)"
    
    Note over Planner: "Planning completes with<br/>full information"
    
    Planner-->>Orch: "ExecutionPlan"
    Orch->>EC: "delete ExecutionContext"
    Orch->>Orch: "_execute_plan_with_input_support()"
    
    loop "For each task"
        Orch->>Frontend: "task_started, message_chunk, ..."
    end
    
    Orch->>Frontend: "done"
    Frontend->>User: "Display results"
```

Sources: [python/valuecell/core/coordinate/orchestrator.py:149-208](), [python/valuecell/core/coordinate/orchestrator.py:302-363](), [python/valuecell/core/coordinate/orchestrator.py:410-458]()

---

## Cleanup and Resource Management

The orchestrator provides cleanup mechanisms for execution contexts and pending requests:

### close_conversation()

When closing a conversation [python/valuecell/core/coordinate/orchestrator.py:243-254]():
1. Cancels running tasks via `task_manager.cancel_conversation_tasks()`
2. Calls `_cancel_execution()` to clean up contexts

### _cancel_execution()

Cancels and cleans up execution resources [python/valuecell/core/coordinate/orchestrator.py:531-557]():
1. Retrieves `ExecutionContext` if exists
2. Cancels planning task if still running: `planning_task.cancel()`
3. Deletes context from `_execution_contexts` dict
4. Clears pending user input via `user_input_manager.clear_request()`
5. Resets conversation status to `ACTIVE`

### _cleanup_expired_contexts()

Periodic cleanup of expired contexts [python/valuecell/core/coordinate/orchestrator.py:559-577]():
1. Iterates through all contexts checking `is_expired()`
2. Calls `_cancel_execution()` for each expired context
3. Logs warning for observability

This is called during orchestrator shutdown via `cleanup()` method.

Sources: [python/valuecell/core/coordinate/orchestrator.py:243-254](), [python/valuecell/core/coordinate/orchestrator.py:531-577]()

---

## Testing HITL Behavior

The test suite includes scenarios for HITL interactions:

| Test | Purpose |
|------|---------|
| Happy path streaming | Verifies normal execution without HITL |
| Happy path non-streaming | Verifies non-streaming agent execution |
| Planner error | Tests error handling during planning |
| Agent connection error | Tests agent connectivity failures |

Tests use mock objects for `ExecutionPlanner`, `UserInputManager`, and `ConversationManager` to isolate HITL logic from external dependencies. The test fixtures are defined in [python/valuecell/core/coordinate/tests/test_orchestrator.py:36-183]().

Future tests should cover:
- Planning pause and resumption with user input
- Multiple HITL rounds in a single conversation
- Context expiration scenarios
- Concurrent conversations with independent HITL states

Sources: [python/valuecell/core/coordinate/tests/test_orchestrator.py:1-333]()

---

