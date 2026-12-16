<!-- source: DeepWiki mcp.deepwiki.com · repo acheong08/ChatGPT · extra page Conversation Management in V3 · fetched 2026-11-19 -->

# Conversation Management in V3

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/revChatGPT/V3.py](src/revChatGPT/V3.py)

</details>



## Purpose and Scope

This document details the conversation management system in the V3 API of the revChatGPT repository. The V3 API is a wrapper around OpenAI's official ChatGPT API that provides structured conversation handling, token management, and conversation persistence capabilities. We'll cover the data structures used to store conversations, token management mechanisms, and operations for manipulating conversation state.

For information about the V1 API's conversation management, see [V1 API (Reverse-Engineered)](#3.1).

## Conversation Data Structure

In the V3 API, conversations are stored in the `conversation` dictionary property of the `Chatbot` class. Each key in this dictionary is a conversation ID (string), and each value is a list of message objects. Each message object is a dictionary with "role" and "content" keys.

```mermaid
classDiagram
    class Chatbot {
        +conversation: dict
        +engine: str
        +api_key: str
        +system_prompt: str
        +max_tokens: int
        +truncate_limit: int
        +add_to_conversation(message, role, convo_id)
        +get_token_count(convo_id)
        +__truncate_conversation(convo_id)
        +rollback(n, convo_id)
        +reset(convo_id, system_prompt)
    }
    
    class ConversationDict {
        +"default": MessageList
        +"custom_id_1": MessageList
        +"custom_id_2": MessageList
    }
    
    class MessageList {
        +[0]: SystemMessage
        +[1]: UserMessage
        +[2]: AssistantMessage
    }
    
    class Message {
        +"role": "system"|"user"|"assistant"
        +"content": "message text"
    }
    
    Chatbot "1" --> "1" ConversationDict: has
    ConversationDict "1" --> "many" MessageList: contains
    MessageList "1" --> "many" Message: contains
```

Sources: [src/revChatGPT/V3.py:45-121](), [src/revChatGPT/V3.py:114-121]()

When a `Chatbot` is initialized, the conversation dictionary is created with a "default" key that contains a list with a single system message. The content of this system message is set to the `system_prompt` parameter provided to the constructor:

```
self.conversation: dict[str, list[dict]] = {
    "default": [
        {
            "role": "system",
            "content": system_prompt,
        },
    ],
}
```

Sources: [src/revChatGPT/V3.py:114-121]()

## Token Management

Token management is critical in the V3 API because the OpenAI API imposes token limits on requests. The V3 API uses the tiktoken library to count tokens and implements mechanisms to ensure conversations don't exceed these limits.

### Token Counting

The `get_token_count` method counts tokens in a conversation using tiktoken, considering the format of messages as they'll be sent to the OpenAI API.

```mermaid
flowchart TD
    Start["get_token_count(convo_id)"] --> CheckEngine["Check if engine is in ENGINES list"]
    CheckEngine -->|"No"| RaiseError["Raise NotImplementedError"]
    CheckEngine -->|"Yes"| SetupTiktoken["Set up tiktoken encoding"]
    SetupTiktoken --> InitTokens["Initialize num_tokens = 0"]
    InitTokens --> LoopMessages["For each message in conversation[convo_id]"]
    LoopMessages --> AddBaseTokens["Add 5 tokens for message format"]
    AddBaseTokens --> LoopKeys["For each key, value in message"]
    LoopKeys --> CheckValue["Check if value exists"]
    CheckValue -->|"Yes"| AddTokens["Add tokens for value using encoding.encode(value)"]
    CheckValue -->|"No"| Skip["Skip"]
    LoopMessages --> CheckName["Check if key is 'name'"]
    CheckName -->|"Yes"| AddNameTokens["Add 5 tokens (role is omitted when name is present)"]
    CheckName -->|"No"| Skip2["Skip"]
    LoopMessages --> NextMessage["Next message"]
    NextMessage --> LoopDone["Loop done?"]
    LoopDone -->|"Yes"| AddFinalTokens["Add 5 tokens for assistant prompt"]
    LoopDone -->|"No"| LoopMessages
    AddFinalTokens --> ReturnTokens["Return num_tokens"]
```

Sources: [src/revChatGPT/V3.py:152-174]()

### Token Limits

The V3 API defines two token limits:
1. `max_tokens`: Maximum number of tokens allowed in a response from the OpenAI API
2. `truncate_limit`: Maximum number of tokens allowed in a conversation before truncation

These limits are set based on the engine being used:

| Engine | max_tokens | truncate_limit |
|--------|------------|----------------|
| gpt-4-32k | 31000 | 30500 |
| gpt-4 | 7000 | 6500 |
| gpt-3.5-turbo-16k | 15000 | 14500 |
| gpt-3.5-turbo | 4000 | 3500 |

Sources: [src/revChatGPT/V3.py:66-83]()

### Truncation Process

When a conversation exceeds the `truncate_limit`, the `__truncate_conversation` method removes the oldest non-system messages until the token count is below the limit. This preserves the most recent context while staying within token limits.

```mermaid
flowchart TD
    Start["__truncate_conversation(convo_id)"] --> WhileLoop["While true"]
    WhileLoop --> CheckTokens["Check if token count > truncate_limit"]
    CheckTokens -->|"Yes"| CheckLength["Check if conversation has more than 1 message"]
    CheckLength -->|"Yes"| RemoveOldest["Remove the second oldest message (index 1)"]
    RemoveOldest --> WhileLoop
    CheckTokens -->|"No"| End["Break while loop"]
    CheckLength -->|"No"| End
```

Sources: [src/revChatGPT/V3.py:137-149]()

## Conversation Operations

The V3 API provides several methods for manipulating conversations:

### Adding Messages

Messages are added to conversations using the `add_to_conversation` method, which appends a message with a specified role and content:

```
def add_to_conversation(self, message: str, role: str, convo_id: str = "default") -> None:
    self.conversation[convo_id].append({"role": role, "content": message})
```

Sources: [src/revChatGPT/V3.py:126-135]()

### Resetting Conversations

Conversations can be reset to their initial state (just the system prompt) using the `reset` method:

```
def reset(self, convo_id: str = "default", system_prompt: str = None) -> None:
    self.conversation[convo_id] = [
        {"role": "system", "content": system_prompt or self.system_prompt},
    ]
```

Sources: [src/revChatGPT/V3.py:401-407]()

### Rolling Back Conversations

The `rollback` method removes the last n messages from a conversation, allowing you to "undo" recent messages:

```
def rollback(self, n: int = 1, convo_id: str = "default") -> None:
    for _ in range(n):
        self.conversation[convo_id].pop()
```

Sources: [src/revChatGPT/V3.py:394-399]()

### Asking Questions

When asking a question using `ask` or `ask_stream`, the question is added to the conversation as a user message, and the response is added as an assistant message. The conversation is created if needed and truncated if necessary before sending the request to the OpenAI API.

```mermaid
sequenceDiagram
    participant User as "Client Code"
    participant Ask as "ask_stream()"
    participant Conv as "add_to_conversation()"
    participant Trunc as "__truncate_conversation()"
    participant Token as "get_max_tokens()"
    participant API as "OpenAI API"
    
    User->>Ask: "ask_stream(prompt, role, convo_id)"
    Ask->>Ask: "Check if conversation exists"
    Ask->>Ask: "Create conversation if needed using reset()"
    Ask->>Conv: "add user message to conversation"
    Ask->>Trunc: "truncate conversation if needed"
    Ask->>Token: "calculate max_tokens for request"
    Ask->>API: "POST /v1/chat/completions"
    API-->>Ask: "Stream response chunks"
    loop For each chunk
        Ask-->>User: "Yield content"
    end
    Ask->>Conv: "add assistant response to conversation"
```

Sources: [src/revChatGPT/V3.py:182-269](), [src/revChatGPT/V3.py:271-348](), [src/revChatGPT/V3.py:350-369](), [src/revChatGPT/V3.py:371-392]()

## Multiple Conversations

The V3 API supports managing multiple conversations simultaneously by using different conversation IDs. Each conversation is stored separately in the `conversation` dictionary with its own message history and token count.

```mermaid
graph TD
    Chatbot["Chatbot Instance"] --> ConvDict["self.conversation Dictionary"]
    ConvDict --> Conv1["'default' Conversation"]
    ConvDict --> Conv2["'work' Conversation"]
    ConvDict --> Conv3["'personal' Conversation"]
    Conv1 --> Msg1_1["System Message"]
    Conv1 --> Msg1_2["User Message 1"]
    Conv1 --> Msg1_3["Assistant Message 1"]
    Conv2 --> Msg2_1["System Message"]
    Conv2 --> Msg2_2["User Message 1"]
    Conv2 --> Msg2_3["Assistant Message 1"]
    Conv3 --> Msg3_1["System Message"]
```

Sources: [src/revChatGPT/V3.py:114-121](), [src/revChatGPT/V3.py:126-135](), [src/revChatGPT/V3.py:194-196]()

## Conversation Flow Example

Below is an example of how conversations are managed during a typical interaction with the API:

```mermaid
sequenceDiagram
    participant Client
    participant Chatbot
    participant OpenAI

    Client->>Chatbot: "Create Chatbot with system_prompt"
    Note over Chatbot: Initializes conversation["default"] with system message

    Client->>Chatbot: "ask('What is AI?')"
    Chatbot->>Chatbot: "add_to_conversation('What is AI?', 'user')"
    Chatbot->>Chatbot: "__truncate_conversation()"
    Chatbot->>OpenAI: "Send conversation history to API"
    OpenAI-->>Chatbot: "Return response"
    Chatbot->>Chatbot: "add_to_conversation(response, 'assistant')"
    Chatbot-->>Client: "Return response"

    Client->>Chatbot: "ask('Give an example')"
    Chatbot->>Chatbot: "add_to_conversation('Give an example', 'user')"
    Chatbot->>Chatbot: "__truncate_conversation()"
    Chatbot->>OpenAI: "Send updated conversation history to API"
    OpenAI-->>Chatbot: "Return response"
    Chatbot->>Chatbot: "add_to_conversation(response, 'assistant')"
    Chatbot-->>Client: "Return response"

    Client->>Chatbot: "rollback(1)"
    Note over Chatbot: Removes last message from conversation

    Client->>Chatbot: "reset()"
    Note over Chatbot: Resets conversation to just system prompt
```

Sources: [src/revChatGPT/V3.py:126-135](), [src/revChatGPT/V3.py:137-149](), [src/revChatGPT/V3.py:371-392](), [src/revChatGPT/V3.py:394-399](), [src/revChatGPT/V3.py:401-407]()

## Saving and Loading Conversations

The V3 API provides methods for saving and loading conversations to/from JSON files:

### Saving

The `save` method saves the Chatbot configuration to a JSON file:

```
def save(self, file: str, *keys: str) -> None:
    with open(file, "w", encoding="utf-8") as f:
        data = {
            key: self.__dict__[key]
            for key in get_filtered_keys_from_object(self, *keys)
        }
        data["session"] = data["proxy"]
        del data["aclient"]
        json.dump(data, f, indent=2)
```

Sources: [src/revChatGPT/V3.py:409-427]()

### Loading

The `load` method loads the Chatbot configuration from a JSON file:

```
def load(self, file: Path, *keys_: str) -> None:
    with open(file, encoding="utf-8") as f:
        loaded_config = json.load(f)
        keys = get_filtered_keys_from_object(self, *keys_)
        # ... handle session/proxy ...
        self.__dict__.update({key: loaded_config[key] for key in keys})
```

Sources: [src/revChatGPT/V3.py:428-462]()

## CLI Mode Conversation Management

The CLI mode, implemented in the `ChatbotCLI` class, extends the Chatbot class with additional methods for managing conversations through a command-line interface.

### Commands

The CLI mode adds commands for managing conversations:

| Command | Description |
|---------|-------------|
| `!reset` | Reset the conversation to just the system prompt |
| `!rollback n` | Remove the last n messages from the conversation |
| `!config` | Display the current configuration, including token count |
| `!save file [keys]` | Save configuration to a JSON file |
| `!load file [keys]` | Load configuration from a JSON file |

Sources: [src/revChatGPT/V3.py:465-562](), [src/revChatGPT/V3.py:519-562]()

### Configuration Display

The CLI mode includes a method to display the current conversation state, including ID, message count, token usage, and estimated cost:

```
def print_config(self, convo_id: str = "default") -> None:
    print(
        f"""
ChatGPT Configuration:
  Conversation ID:  {convo_id}
  Messages:         {len(self.conversation[convo_id])}
  Tokens used:      {( num_tokens := self.get_token_count(convo_id) )} / {self.max_tokens}
  Cost:             {"${:.5f}".format(( num_tokens / 1000 ) * 0.002)}
  Engine:           {self.engine}
  Temperature:      {self.temperature}
  Top_p:            {self.top_p}
  Reply count:      {self.reply_count}
        """,
    )
```

Sources: [src/revChatGPT/V3.py:470-486]()

## Best Practices for Conversation Management

When working with the V3 API's conversation management:

1. Use separate conversation IDs for independent conversation threads
2. Periodically check token counts for long-running conversations
3. Consider using the `reset()` method for conversations that are no longer needed to free memory
4. Use `rollback()` selectively to maintain context while removing incorrect or unwanted exchanges
5. When saving conversations, be mindful of privacy considerations with sensitive information

Sources: [src/revChatGPT/V3.py:126-135](), [src/revChatGPT/V3.py:394-399](), [src/revChatGPT/V3.py:401-407](), [src/revChatGPT/V3.py:409-427]()

---

