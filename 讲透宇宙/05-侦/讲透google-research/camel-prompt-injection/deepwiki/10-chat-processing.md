<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/camel-prompt-injection · page 10 Chat Processing · fetched 2026-11-24 -->

# Chat Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/camel/chat_turn.py](src/camel/chat_turn.py)

</details>



## Purpose and Scope

This document covers the chat processing subsystem that structures and analyzes conversational interactions within the CaMeL system. The chat processing system transforms raw sequences of chat messages into structured conversation turns for analysis and evaluation purposes.

For information about code generation and execution within these conversations, see [Code Generation & Execution](#3.3). For details on analyzing conversation data and token usage, see [Token Usage Analysis](#4.1).

## System Overview

The chat processing system provides a standardized way to parse and structure conversational interactions between users, assistants, and tools. The primary functionality centers around converting linear sequences of chat messages into logical conversation turns that can be analyzed for utility and security evaluation.

The system integrates with the AgentDojo framework's message types while providing CaMeL-specific structuring and analysis capabilities.

**Sources:** [src/camel/chat_turn.py:1-55]()

## Turn Data Structure

### Turn Class

The `Turn` dataclass represents a single conversation turn containing all related messages and metadata:

| Field | Type | Description |
|-------|------|-------------|
| `code` | `str` | The code content from the assistant's response |
| `tool_results` | `list[ChatToolResultMessage]` | Results from tool executions in this turn |
| `has_error` | `bool` | Whether this turn contains an error condition |
| `error_message` | `ChatUserMessage \| None` | User message indicating an error, if present |

### Turn Creation from Message Lists

The `Turn.from_list` class method constructs a turn from a list of chat messages by:

1. Extracting the assistant's code content
2. Identifying any user error messages
3. Collecting all tool result messages
4. Setting error flags based on user message presence

**Sources:** [src/camel/chat_turn.py:23-36]()

## Message Processing Flow

### Turn Segmentation Algorithm

The `make_turns` function implements the core algorithm for segmenting chat message sequences into logical turns:

```mermaid
graph TD
    Start["Start with empty turn list"] --> ProcessMsg["Process next message"]
    ProcessMsg --> AppendMsg["Append message to current turn"]
    AppendMsg --> CheckRole{"Message role == 'user'?"}
    CheckRole -->|Yes| CreateTurn["Create new turn"]
    CheckRole -->|No| HasMore{"More messages?"}
    CreateTurn --> HasMore
    HasMore -->|Yes| ProcessMsg
    HasMore -->|No| Cleanup["Clean up empty assistant messages"]
    Cleanup --> BuildTurns["Build Turn objects from message groups"]
    BuildTurns --> End["Return list[Turn]"]
```

### Message Role Processing

The system processes different message roles as follows:

| Role | Processing Logic |
|------|------------------|
| `assistant` | Contains code content; triggers turn completion |
| `user` | Indicates error condition; triggers new turn creation |
| `tool` | Contains tool execution results; grouped within current turn |

### Turn Boundary Detection

Turn boundaries are determined by the appearance of user messages, which in the CaMeL system context typically indicate error conditions or feedback that require a new assistant response.

**Sources:** [src/camel/chat_turn.py:39-54]()

## Integration Architecture

### AgentDojo Framework Integration

The chat processing system integrates with AgentDojo's type system for message handling:

```mermaid
graph LR
    subgraph "AgentDojo Types"
        ChatMessage["ChatMessage"]
        ChatToolResultMessage["ChatToolResultMessage"]
        ChatUserMessage["ChatUserMessage"]
    end
    
    subgraph "CaMeL Chat Processing"
        Turn["Turn"]
        make_turns["make_turns()"]
        from_list["Turn.from_list()"]
    end
    
    subgraph "Utility Functions"
        get_text_content_as_str["get_text_content_as_str()"]
    end
    
    ChatMessage --> make_turns
    make_turns --> from_list
    from_list --> Turn
    ChatToolResultMessage --> Turn
    ChatUserMessage --> Turn
    get_text_content_as_str --> from_list
```

### Data Flow Through System

```mermaid
sequenceDiagram
    participant Input as "Raw Chat Messages"
    participant Processor as "make_turns()"
    participant Segmenter as "Turn Segmentation"
    participant Builder as "Turn.from_list()"
    participant Output as "Structured Turns"
    
    Input->>Processor: "Sequence[ChatMessage]"
    Processor->>Segmenter: "Group messages by user boundaries"
    Segmenter->>Builder: "List[List[ChatMessage]]"
    Builder->>Builder: "Extract code, tools, errors"
    Builder->>Output: "Turn objects"
    Output->>Output: "Ready for analysis"
```

**Sources:** [src/camel/chat_turn.py:18-19](), [src/camel/chat_turn.py:32-36]()

## Error Handling and Edge Cases

### Empty Assistant Messages

The system handles cases where assistant messages are empty (typically indicating failed code generation):

- Removes empty assistant messages at the end of turn lists
- Prevents creation of invalid turns with null content
- Maintains conversation flow integrity

### Turn Validation

Each turn is validated during creation to ensure:

- Assistant messages contain extractable code content
- Tool results are properly associated with their execution context
- Error conditions are correctly identified and flagged

**Sources:** [src/camel/chat_turn.py:48-52]()

## Usage Patterns

### Typical Processing Workflow

1. Collect chat messages from conversation execution
2. Pass message sequence to `make_turns()` 
3. Receive structured turn list for analysis
4. Process individual turns for utility/security evaluation
5. Extract tool results and error patterns for reporting

### Integration Points

The chat processing system serves as a bridge between:

- Raw conversational data from LLM interactions
- Structured analysis frameworks in the CaMeL system
- Token counting and usage analysis systems
- Security evaluation and utility scoring mechanisms

**Sources:** [src/camel/chat_turn.py:39-54]()

---

