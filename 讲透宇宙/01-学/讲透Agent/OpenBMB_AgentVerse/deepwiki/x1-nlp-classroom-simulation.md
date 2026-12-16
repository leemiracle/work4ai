<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/AgentVerse · extra page NLP Classroom Simulation · fetched 2026-11-13 -->

# NLP Classroom Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/agents/simulation_agent/prisoner_dilemma.py](agentverse/agents/simulation_agent/prisoner_dilemma.py)
- [agentverse/agents/simulation_agent/tool.py](agentverse/agents/simulation_agent/tool.py)
- [agentverse/environments/simulation_env/pokemon.py](agentverse/environments/simulation_env/pokemon.py)
- [agentverse/environments/simulation_env/rules/order/classroom.py](agentverse/environments/simulation_env/rules/order/classroom.py)
- [agentverse/environments/simulation_env/sde_team.py](agentverse/environments/simulation_env/sde_team.py)
- [agentverse/environments/simulation_env/sde_team_given_tests.py](agentverse/environments/simulation_env/sde_team_given_tests.py)
- [agentverse/output_parser/output_parser.py](agentverse/output_parser/output_parser.py)
- [agentverse/tasks/simulation/math_problem_2players_tools/config.yaml](agentverse/tasks/simulation/math_problem_2players_tools/config.yaml)
- [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml](agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml)
- [agentverse/tasks/simulation/nlp_classroom_9players_group/config.yaml](agentverse/tasks/simulation/nlp_classroom_9players_group/config.yaml)

</details>



## Overview

The NLP Classroom Simulation is a pre-built multi-agent scenario in AgentVerse that models a university classroom environment focused on teaching Natural Language Processing concepts. This simulation demonstrates how multiple language model-based agents can interact in a structured academic setting with defined roles, communication rules, and educational objectives.

The simulation specifically implements a classroom where a professor teaches about the Transformer architecture to multiple student agents, who can listen, ask questions, and in some configurations, use tools to research topics independently.

For information about other simulation environments, see [Built-in Simulations](#4.2) or specifically [SDE Team Simulation](#4.2.2) for a software development team scenario.

## System Architecture

The NLP Classroom Simulation consists of the following key components:

```mermaid
graph TD
    subgraph "NLP Classroom Simulation"
        Professor["Professor Agent"]
        Students["Student Agents"]
        ClassroomEnv["Classroom Environment"]
        Rules["Classroom Rules"]
        
        ClassroomEnv --> |uses| Rules
        Professor --> |teaches in| ClassroomEnv
        Students --> |learn in| ClassroomEnv
        
        subgraph "Rules"
            ClassroomOrder["ClassroomOrder"]
            Visibility["Visibility"]
            Selector["Selector"]
            Updater["Updater"]
            Describer["Describer"]
        end
        
        subgraph "Tools"
            BingSearch["Bing Search API"]
        end
        
        Students --> |may use| Tools
    end
    
    LLM["Language Models\n(GPT-4, GPT-3.5)"] --> Professor
    LLM --> Students
```

Sources: [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:1-213](), [agentverse/tasks/simulation/nlp_classroom_9players_group/config.yaml:1-229]()

## Agent Roles and Capabilities

### Professor Agent

The professor agent leads the lecture on the Transformer architecture of neural networks. The professor has specific capabilities:

- **Lecture delivery**: Presents the course material according to an outline
- **Question handling**: Calls on students who raise their hands
- **Group discussions**: Can initiate group discussions (in the 9-player version)

The professor agent uses a conversation agent type with specialized prompt templates that guide its behavior.

### Student Agents

Student agents simulate learners with different personality traits, knowledge levels, and learning styles. Students can:

- **Listen**: Pay attention to the professor's lecture
- **Raise hand**: Signal their desire to ask a question
- **Speak**: Ask questions when called upon by the professor
- **Use tools**: In the tool-enabled version, students can search for information

In the 3-player variant, student agents are implemented as tool agents that can use external tools like Bing Search to gather information before asking questions.

Sources: [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:147-213](), [agentverse/agents/simulation_agent/tool.py:30-179]()

## Agent Communication Flow

This diagram illustrates the typical communication patterns in the NLP Classroom Simulation:

```mermaid
sequenceDiagram
    participant P as "Professor"
    participant S1 as "Student 1"
    participant S2 as "Student 2"
    
    P->>S1: Lecture content
    P->>S2: Lecture content
    S1->>P: [RaiseHand]
    P->>S1: [CallOn] Yes, Student 1
    S1->>P: Question about topic
    P->>S1: Answer to question
    P->>S2: Continuation of lecture
    
    Note over S1,S2: When using tools
    S1->>S1: Use search tool
    S1->>P: [RaiseHand]
    P->>S1: [CallOn] Yes, Student 1
    S1->>P: Informed question based on search
```

Sources: [agentverse/output_parser/output_parser.py:60-86](), [agentverse/environments/simulation_env/rules/order/classroom.py:1-101]()

## Classroom Environment Rules

The classroom environment has specialized rules that govern agent interactions:

### ClassroomOrder

Determines the speaking order of agents:
1. Professor speaks first
2. Students can raise hands to signal questions
3. Professor can call on students
4. Called-on students can speak for one turn
5. In group discussions, students speak in sequence within their groups

### Visibility Rules

Controls which messages are visible to which agents:
- All agents can see the professor's messages
- During regular lecture, all messages are visible to everyone
- In group discussions, visibility is limited to group members

### Selector Rules

Determines which messages are selected for processing:
- When a student raises their hand, the message is visible to the professor
- When the professor calls on a student, the student must respond

Sources: [agentverse/environments/simulation_env/rules/order/classroom.py:14-101](), [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:132-144]()

## Variants and Configurations

The NLP Classroom Simulation has two main variants:

### 3-Player with Tools

- One professor agent and two student agents
- Students have access to tools (e.g., Bing Search)
- Students use tool memory to track tool usage
- Configured for basic interactions without group discussions

Configuration excerpt:
```
- agent_type: conversation  # Professor
  name: Professor Micheal
  [...]
  
- agent_type: tool  # Student with tool access
  name: Student Oliver
  [...]
  tools:
    - tool_name: bing_search
      tool_url: http://127.0.0.1:8079/tools/bing_search/
```

### 9-Player with Group Discussions

- One professor and eight student agents
- Supports group discussions where students are divided into smaller groups
- No tool usage, but more complex social dynamics
- Configured for larger classroom interactions

Group discussion configuration:
```
visibility:
  type: classroom
  grouping: sequential
  student_per_group: 4
  num_discussion_turn: 4
```

Sources: [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:125-213](), [agentverse/tasks/simulation/nlp_classroom_9players_group/config.yaml:92-95]()

## Agent Implementation Details

The following diagram shows the relationship between the NLP Classroom components and the actual code entities:

```mermaid
classDiagram
    class "BaseEnvironment" {
        +agents: List[BaseAgent]
        +rule: SimulationRule
        +max_turns: int
        +cnt_turn: int
        +last_messages: List[Message]
        +step()
        +reset()
        +is_done()
    }
    
    class "SimulationRule" {
        +order: BaseOrder
        +visibility: BaseVisibility
        +selector: BaseSelector
        +updater: BaseUpdater
        +describer: BaseDescriber
    }
    
    class "ClassroomOrder" {
        +get_next_agent_idx()
        +get_next_agent_idx_ungrouped()
        +get_next_agent_idx_grouped()
    }
    
    class "BaseAgent" {
        +name: str
        +llm: BaseLLM
        +output_parser: OutputParser
        +memory: BaseMemory
        +step()
        +astep()
        +reset()
    }
    
    class "ConversationAgent" {
        +_fill_prompt_template()
        +add_message_to_memory()
    }
    
    class "ToolAgent" {
        +tools: List[BaseTool]
        +tool_memory: BaseMemory
        +_call_tool()
        +_acall_tool()
    }
    
    class "NLPClassroomOutputParser" {
        +parse()
    }
    
    BaseEnvironment --> SimulationRule
    SimulationRule --> ClassroomOrder
    BaseAgent <|-- ConversationAgent
    BaseAgent <|-- ToolAgent
    ConversationAgent --> NLPClassroomOutputParser
    ToolAgent --> NLPClassroomOutputParser
```

Sources: [agentverse/output_parser/output_parser.py:60-86](), [agentverse/agents/simulation_agent/tool.py:30-179]()

## Tool Integration for Student Agents

In the 3-player variant, students can use tools to gather information before asking questions. This enhances the realism of the simulation by allowing students to research topics independently.

The following diagram shows how tools are integrated into the student agent lifecycle:

```mermaid
flowchart TD
    Start["Student receives prompt"] --> Parse["Parse prompt with tool observation"]
    Parse --> Decision{"Use tool or respond?"}
    Decision -- "Use tool" --> ToolCall["Call tool (e.g., bing_search)"]
    ToolCall --> Observation["Add observation to memory"]
    Observation --> Parse
    Decision -- "Respond" --> Action{"Choose action"}
    Action -- "Listen" --> EmptyMessage["Return empty message"]
    Action -- "RaiseHand" --> RaiseHand["Return '[RaiseHand]' message"]
    Action -- "Speak" --> Speak["Return speech content"]
    
    subgraph "ToolAgent.astep() method"
    Start
    Parse
    Decision
    ToolCall
    Observation
    Action
    EmptyMessage
    RaiseHand
    Speak
    end
```

The tool integration follows these steps:
1. Student receives their prompt with any previous tool observations
2. Student decides whether to use a tool or respond directly
3. If using a tool, the tool is called and the observation is added to memory
4. This cycle can repeat multiple times in a single turn
5. Eventually, the student chooses an action (Listen, RaiseHand, or Speak)

Sources: [agentverse/agents/simulation_agent/tool.py:74-114](), [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:168-189]()

## Memory Management

Both professor and student agents maintain memory of the conversation history. In the tool-enabled variant, student agents also maintain a separate memory for tool interactions:

| Memory Type | Purpose | Implementation |
|-------------|---------|----------------|
| Chat History Memory | Stores the conversation history | Used by both professor and students |
| Summary Memory | Summarizes tool interactions | Used only by tool-enabled students |

The summary memory condenses tool usage to prevent exceeding context limits:

```
Current summary:
- I search for aaa, and I now know that bbb.

New lines:
Thought: I want to understand xxx
Action: search_top3
Action Input: {"key_words": "xxx"}
Observation: "page: 1\ntitle: ...\n"

New summary:
- I search for aaa, and I now know that bbb.
- I searched for xxx, and I now know that yyy.
```

Sources: [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:86-124](), [agentverse/tasks/simulation/nlp_classroom_3players_withtool/config.yaml:166-182]()

## Agent Output Parsing

The NLP Classroom uses special output parsers to interpret agent responses and convert them into appropriate actions:

```mermaid
flowchart TD
    AgentResponse["Agent LLM Response"] --> OutputParser["CommonParser1\n(nlp_classroom_3players_withtool)"]
    OutputParser --> ParsedResponse{"Action type?"}
    ParsedResponse -- "Speak" --> AgentFinish["AgentFinish with content"]
    ParsedResponse -- "CallOn" --> AgentFinishCallOn["AgentFinish with [CallOn] prefix"]
    ParsedResponse -- "RaiseHand" --> AgentFinishRaiseHand["AgentFinish with [RaiseHand] prefix"]
    ParsedResponse -- "Listen" --> AgentFinishEmpty["AgentFinish with empty content"]
    ParsedResponse -- "Tool action" --> AgentAction["AgentAction with tool name and input"]
```

The parser handles several types of actions:
- **Speak**: Regular speech content from agents
- **CallOn**: Professor calling on a student
- **RaiseHand**: Student raising hand to ask a question
- **Listen**: Student passively listening (empty message)
- **Tool actions**: Student using tools like search

Sources: [agentverse/output_parser/output_parser.py:60-86]()

## Conclusion

The NLP Classroom Simulation provides a realistic model of a classroom environment with defined roles and communication patterns. It demonstrates how multiple agents can interact in a structured educational setting, showcasing AgentVerse's capabilities for creating multi-agent simulations with complex social dynamics.

The simulation is highly configurable, with options for different numbers of agents, tool integration, and group discussions. This makes it a flexible testbed for exploring agent interactions in educational contexts.

---

