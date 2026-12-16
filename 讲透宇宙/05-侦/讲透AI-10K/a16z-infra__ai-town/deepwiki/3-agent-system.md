<!-- source: DeepWiki mcp.deepwiki.com · repo a16z-infra/ai-town · page 3 Agent System · fetched 2026-11-19 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [convex/agent/schema.ts](convex/agent/schema.ts)
- [convex/aiTown/agent.ts](convex/aiTown/agent.ts)
- [convex/aiTown/agentOperations.ts](convex/aiTown/agentOperations.ts)
- [convex/constants.ts](convex/constants.ts)
- [convex/init.ts](convex/init.ts)
- [convex/messages.ts](convex/messages.ts)
- [convex/schema.ts](convex/schema.ts)

</details>



The Agent System is the core intelligence component of AI Town, responsible for powering the autonomous AI characters that inhabit the virtual environment. This system handles agent decision-making, behavior selection, memory storage and retrieval, and conversation management. This page provides a technical overview of how the Agent System works and how it interacts with other components of AI Town.

For more detailed information about specific sub-components, see [Agent Behavior and Decision Making](#3.1), [Memory System](#3.2), and [Conversation System](#3.3).

## High-Level Architecture

The Agent System consists of several interconnected components that work together to create intelligent, autonomous agents.

**Agent System Architecture**
```mermaid
graph TD
    AgentCore["Agent Class"]
    AgentBehavior["Agent Behavior System"]
    AgentMemory["Agent Memory System"]
    AgentConversation["Agent Conversation System"]
    AgentOperations["Agent Operations"]
    LLM["LLM Integration"]
    
    AgentCore --> AgentBehavior
    AgentCore --> AgentOperations
    AgentOperations --> LLM
    AgentOperations --> AgentMemory
    AgentOperations --> AgentConversation
```

Sources: [convex/aiTown/agent.ts](), [convex/aiTown/agentOperations.ts](), [convex/agent/schema.ts]()

## Agent Model

Each agent in AI Town is represented by the `Agent` class, which maintains the agent's state and decision-making logic.

**Agent Class Structure**
```mermaid
classDiagram
    class Agent {
        id: GameId<'agents'>
        playerId: GameId<'players'>
        toRemember?: GameId<'conversations'>
        lastConversation?: number
        lastInviteAttempt?: number
        inProgressOperation?: Object
        tick(game, now)
        startOperation(game, now, name, args)
        serialize()
    }
```

Key properties:
- `id`: Unique identifier for the agent
- `playerId`: ID of the player entity this agent controls in the game world
- `toRemember`: Reference to a conversation that needs to be stored in memory
- `lastConversation`: Timestamp of the last conversation the agent participated in
- `lastInviteAttempt`: Timestamp of the last time the agent tried to invite someone to a conversation
- `inProgressOperation`: Details of any operation the agent is currently executing

The agent's behavior is primarily driven by the `tick` method, which is called periodically by the game engine.

Sources: [convex/aiTown/agent.ts:26-269]()

## Agent Behavior Decision Process

The core of agent behavior is implemented in the `tick` method of the `Agent` class. This method evaluates the agent's current state and context, then makes decisions about what action to take next.

**Agent Decision Flow**
```mermaid
flowchart TD
    StartTick["Agent Tick"]
    CheckOperation["Check if operation in progress"]
    CheckConversation["Check if in conversation"]
    CheckRemember["Check if has conversation to remember"]
    DoSomething["Do Something (activity/wander/invite)"]
    WaitOperation["Wait for operation to complete"]
    HandleConversation["Handle Conversation"]
    RememberConversation["Remember Conversation"]
    
    StartTick --> CheckOperation
    CheckOperation -->|"In Progress"| WaitOperation
    CheckOperation -->|"Completed"| CheckConversation
    CheckConversation -->|"In Conversation"| HandleConversation
    CheckConversation -->|"Not in Conversation"| CheckRemember
    CheckRemember -->|"Has Memory to Store"| RememberConversation
    CheckRemember -->|"No Memory to Store"| DoSomething
```

The agent decision process follows these basic steps:

1. Check if an operation is in progress (e.g., generating a message)
   - If yes, wait for it to complete
2. Check if the agent is in a conversation
   - If yes, handle the conversation based on its state
3. Check if the agent has a conversation to remember
   - If yes, store it in memory
4. If none of the above, decide what to do next
   - Perform an activity (reading, gardening, etc.)
   - Wander to a random location
   - Invite another player to a conversation

This decision flow is constrained by various timing constants defined in `constants.ts`:

| Constant | Purpose | Value |
|----------|---------|-------|
| `CONVERSATION_COOLDOWN` | Time before starting a new conversation after ending one | 15000ms |
| `ACTIVITY_COOLDOWN` | Time before starting a new activity after finishing one | 10000ms |
| `PLAYER_CONVERSATION_COOLDOWN` | Time before talking to the same player again | 60000ms |
| `INVITE_TIMEOUT` | How long to wait for an invite to be accepted | 60000ms |
| `AWKWARD_CONVERSATION_TIMEOUT` | How long to wait in silence before speaking | 60000ms |
| `MAX_CONVERSATION_DURATION` | Maximum duration of a conversation | 600000ms |
| `MAX_CONVERSATION_MESSAGES` | Maximum number of messages in a conversation | 8 |

Sources: [convex/aiTown/agent.ts:52-236](), [convex/constants.ts:13-45]()

## Agent Operations

Agent operations are asynchronous tasks that agents execute, often involving LLM calls or other computationally intensive operations.

**Agent Operations System**
```mermaid
graph TD
    AgentTickMethod["Agent.tick()"]
    StartOperationMethod["startOperation()"]
    RunAgentOperationFn["runAgentOperation()"]
    
    AgentDoSomethingOp["agentDoSomething"]
    AgentRememberConvOp["agentRememberConversation"]
    AgentGenerateMsgOp["agentGenerateMessage"]
    
    AgentTickMethod --> StartOperationMethod
    StartOperationMethod --> RunAgentOperationFn
    RunAgentOperationFn --> AgentDoSomethingOp
    RunAgentOperationFn --> AgentRememberConvOp
    RunAgentOperationFn --> AgentGenerateMsgOp
    
    AgentDoSomethingOp --> LLMSystem["LLM Integration"]
    AgentRememberConvOp --> MemorySystem["Memory System"]
    AgentGenerateMsgOp --> LLMSystem
```

The main operations are:

1. `agentDoSomething`: Decides what the agent should do when idle (activity, wandering, or inviting someone to a conversation)
   - Implemented as an internal action in `agentOperations.ts`
   - Uses LLM to make decisions about activities (future enhancement)
   - Currently uses randomization for activity selection

2. `agentRememberConversation`: Stores a conversation in the agent's memory
   - Implemented as an internal action in `agentOperations.ts`
   - Calls the `rememberConversation` function to store the memory

3. `agentGenerateMessage`: Generates a message for a conversation
   - Implemented as an internal action in `agentOperations.ts`
   - Uses LLM to generate conversation messages
   - Supports different message types: start, continue, and leave

Operations are scheduled and executed asynchronously using the Convex backend, allowing agents to perform complex actions without blocking the game loop.

Sources: [convex/aiTown/agent.ts:238-305](), [convex/aiTown/agentOperations.ts:18-178]()

## Memory System

The agent memory system allows agents to remember past interactions and use them to inform future decisions.

**Memory System Architecture**
```mermaid
graph TD
    AgentEntity["Agent"]
    MemoriesTable["memories Table"]
    EmbeddingsTable["memoryEmbeddings Table"]
    RelationshipMem["Relationship Memory"]
    ConversationMem["Conversation Memory"]
    ReflectionMem["Reflection Memory"]
    
    AgentEntity --> MemoriesTable
    MemoriesTable --> RelationshipMem
    MemoriesTable --> ConversationMem
    MemoriesTable --> ReflectionMem
    MemoriesTable --> EmbeddingsTable
```

Memory is stored in the `memories` table with these primary types:
- **Relationship Memory**: Information about relationships with other players
- **Conversation Memory**: Records of past conversations
- **Reflection Memory**: Insights derived from other memories

Each memory has:
- A text description
- An importance score
- A last access timestamp
- An embedding for semantic search
- Type-specific data

Memory retrieval uses vector embeddings for semantic search, allowing agents to find relevant past experiences based on context similarity, not just exact matching.

The database schema for memories is defined in `agent/schema.ts`:

```
memories
  ├── playerId
  ├── description
  ├── embeddingId
  ├── importance
  ├── lastAccess
  └── data
      ├── type: "relationship" | "conversation" | "reflection"
      └── [type-specific fields]
```

Sources: [convex/agent/schema.ts:6-46](), [convex/aiTown/agentOperations.ts:18-44]()

## Conversation System

The conversation system enables agents to communicate with other agents and human players.

**Conversation Flow**
```mermaid
flowchart TD
    ConversationCheck["Check Conversation State"]
    HandleState["Handle State"]
    
    InvitedStateNode["Invited State"]
    WalkingStateNode["Walking Over State"]
    ParticipatingStateNode["Participating State"]
    
    AcceptRejectAction["Accept/Reject Invitation"]
    WalkTowardsAction["Walk Towards Partner"]
    CheckMessagingAction["Check Messaging Logic"]
    
    GenerateMessageAction["Generate Message via LLM"]
    SendMessageAction["Send Message"]
    
    ConversationCheck --> HandleState
    HandleState --> InvitedStateNode
    HandleState --> WalkingStateNode
    HandleState --> ParticipatingStateNode
    
    InvitedStateNode --> AcceptRejectAction
    WalkingStateNode --> WalkTowardsAction
    ParticipatingStateNode --> CheckMessagingAction
    
    CheckMessagingAction --> GenerateMessageAction
    GenerateMessageAction --> SendMessageAction
```

The conversation flow follows these states:

1. **Invited**: An agent receives an invitation to converse
   - Agents accept invitations from humans 100% of the time
   - Agents accept invitations from other agents with probability `INVITE_ACCEPT_PROBABILITY` (0.8)

2. **Walking Over**: After accepting an invitation, agents walk to a meeting point
   - Uses pathfinding to move towards the other player
   - Considered "close enough" when within `CONVERSATION_DISTANCE` (1.3)

3. **Participating**: Exchanging messages in the conversation
   - Agents take turns generating and sending messages
   - Messages are generated using the LLM via `agentGenerateMessage` operation
   - Conversations end when:
     - An agent decides to leave
     - The conversation reaches `MAX_CONVERSATION_DURATION` (10 minutes)
     - The conversation reaches `MAX_CONVERSATION_MESSAGES` (8 messages)

Messages are stored in the `messages` table and are associated with a conversation ID. After a conversation ends, it's stored in the agent's memory for future reference.

Sources: [convex/aiTown/agent.ts:106-234](), [convex/aiTown/agentOperations.ts:46-91](), [convex/messages.ts:1-54]()

## Agent Creation and Initialization

When AI Town is initialized, a set of agents is automatically created based on character descriptions defined in `data/characters.ts`.

The initialization process:
1. The `init.ts` mutation is called to set up the default world
2. It checks if agents should be created (no existing agents and no pending agent creation inputs)
3. If needed, it creates agents using the `createAgent` input type
4. Character descriptions are rotated through if more agents are requested than available descriptions

Sources: [convex/init.ts:12-113]()

## Integration with Other Systems

The Agent System integrates with several other systems in AI Town:

**System Integration**
```mermaid
graph TD
    AgentSystemModule["Agent System"]
    GameEngineModule["Game Engine (#2.2)"]
    LLMIntegrationModule["LLM Integration (#4)"]
    MemorySystemModule["Memory System (#3.2)"]
    ConversationSystemModule["Conversation System (#3.3)"]
    InputProcessingModule["Input Processing (#2.3)"]
    
    AgentSystemModule --> GameEngineModule
    AgentSystemModule --> LLMIntegrationModule
    AgentSystemModule --> MemorySystemModule
    AgentSystemModule --> ConversationSystemModule
    InputProcessingModule --> AgentSystemModule
```

- **Game Engine**: Calls the agent's `tick` method during each game step and processes agent inputs
- **LLM Integration**: Generates text for messages and decisions, providing the "intelligence" for agents
- **Memory System**: Stores and retrieves agent memories, allowing for persistent knowledge
- **Conversation System**: Manages conversations between agents and players
- **Input Processing**: Handles inputs for agent creation and actions

Sources: [convex/aiTown/agent.ts](), [convex/aiTown/agentOperations.ts](), [convex/init.ts]()

## Database Schema

The Agent System uses several database tables to track agent state and history:

| Table | Purpose |
|-------|---------|
| `memories` | Stores agent memories with semantic embeddings |
| `memoryEmbeddings` | Stores vector embeddings for semantic memory search |
| `embeddingsCache` | Caches text embeddings to reduce redundant LLM calls |
| `messages` | Stores conversation messages |

The schema includes indexes for efficient querying:
- `memories` table has indexes for `embeddingId`, `playerId_type`, and `playerId`
- `memoryEmbeddings` has a vector index for semantic search
- `messages` table has indexes for `conversationId` and `messageUuid`

Sources: [convex/schema.ts:1-27](), [convex/agent/schema.ts:6-53]()

## Configuration Constants

The Agent System's behavior is controlled by numerous constants defined in `constants.ts`:

| Category | Constants |
|----------|-----------|
| Timing | `ACTION_TIMEOUT`, `AGENT_WAKEUP_THRESHOLD` |
| Conversations | `CONVERSATION_DISTANCE`, `CONVERSATION_COOLDOWN`, `PLAYER_CONVERSATION_COOLDOWN` |
| Message Generation | `MESSAGE_COOLDOWN`, `TYPING_TIMEOUT` |
| Activities | `ACTIVITY_COOLDOWN`, `ACTIVITIES` |
| Memory | `NUM_MEMORIES_TO_SEARCH`, `VACUUM_MAX_AGE` |

These constants can be adjusted to tune agent behavior for different gameplay experiences.

Sources: [convex/constants.ts:1-78]()

---

