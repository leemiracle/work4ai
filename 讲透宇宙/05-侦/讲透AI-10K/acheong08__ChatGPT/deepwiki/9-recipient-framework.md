<!-- source: DeepWiki mcp.deepwiki.com · repo acheong08/ChatGPT · page 9 Recipient Framework · fetched 2026-11-19 -->

# Recipient Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.json.example](config.json.example)
- [docs/README_sp.md](docs/README_sp.md)
- [docs/wiki/Recipient.md](docs/wiki/Recipient.md)

</details>



## Purpose and Scope

The Recipient Framework provides a structured way to extend ChatGPT's functionality by allowing the creation of specialized message handlers called "recipients." These recipients can process messages in specific ways, such as executing Python code or performing other custom tasks that enhance ChatGPT's capabilities.

This framework is primarily designed for developers who want to add custom functionality to ChatGPT conversations by implementing specialized message processing components.

Sources: [docs/wiki/Recipient.md:1-9]()

## Architecture Overview

The Recipient Framework consists of four main components:

1. **RecipientMeta**: A metaclass for the Recipient class
2. **Recipient**: An abstract base class defining the interface for recipients
3. **RecipientManager**: A registry system for managing recipients
4. **PythonRecipient**: A concrete implementation that handles Python code execution

### Class Structure Diagram

```mermaid
classDiagram
    class RecipientMeta {
        +__new__(mcs, name, bases, namespace, **kwargs)
    }
    
    class Recipient {
        <<abstract>>
        +DESCRIPTION: str
        +API_DOCS: str
        +REQUIRED_ARGS: list
        +EXAMPLE_MESSAGES: list
        +RECIPIENT_NAME: str
        +process(message: dict, **kwargs: dict): dict
        +aprocess(message: dict, **kwargs: dict): dict
        -_uuid(): str
    }
    
    class RecipientManager {
        -_registry: dict
        +register(name: str): Callable
        +__getitem__(name: str): Type[Recipient]
        +__setitem__(name: str, recipient_class: Type[Recipient])
        +__delitem__(name: str)
        +available_recipients: dict[str, str]
    }
    
    class PythonRecipient {
        +DESCRIPTION: str
        +API_DOCS: str
        +RECIPIENT_NAME: str
        +process(message: dict, **kwargs: dict): dict
        +aprocess(message: dict, **kwargs: dict): dict
        +_uuid(): str
        +__aenter__(): PythonRecipient
        +__aexit__(exc_type, exc_val, exc_tb): None
    }
    
    RecipientMeta --* Recipient: "metaclass"
    Recipient <|-- PythonRecipient: "inherits"
    RecipientManager o-- Recipient: "manages"
```

Sources: [docs/wiki/Recipient.md:119-174]()

### Message Flow

The following diagram illustrates how messages flow through the Recipient Framework during a conversation with ChatGPT:

```mermaid
sequenceDiagram
    participant User
    participant ChatbotV1 as "V1.Chatbot"
    participant RecipientMgr as "RecipientManager"
    participant Recipient as "Specific Recipient"
    
    User->>ChatbotV1: Send message (ask)
    Note over ChatbotV1: Processes initial response
    ChatbotV1->>User: Returns initial response
    
    alt Response requires recipient processing
        User->>ChatbotV1: Check if end_turn is False
        ChatbotV1->>RecipientMgr: Get recipient by name
        RecipientMgr->>Recipient: Create instance
        ChatbotV1->>Recipient: aprocess(message)
        Recipient->>Recipient: Process message
        Recipient->>ChatbotV1: Return processed message
        ChatbotV1->>ChatbotV1: post_messages([msg])
        ChatbotV1->>User: Return final response
    end
```

Sources: [docs/wiki/Recipient.md:83-116]()

## Core Components

### RecipientMeta

A metaclass that automatically sets the `RECIPIENT_NAME` attribute of the `Recipient` class to the name of the class if not explicitly defined.

Methods:
- `__new__(mcs, name, bases, namespace, **kwargs)`: Creates a new class with the `RECIPIENT_NAME` attribute.

Sources: [docs/wiki/Recipient.md:119-125]()

### Recipient

An abstract base class that defines the interface for all recipients. It provides the basic structure for processing messages and generating responses.

Attributes:
- `DESCRIPTION`: Human-readable description of the recipient.
- `API_DOCS`: Documentation for the recipient API, used by ChatGPT to understand how to use the recipient.
- `REQUIRED_ARGS`: List of required parameters.
- `EXAMPLE_MESSAGES`: Example messages demonstrating usage.
- `RECIPIENT_NAME`: Name identifier for the recipient (defaults to class name).

Methods:
- `process(message: dict, **kwargs: dict) -> dict`: Process a message synchronously.
- `aprocess(message: dict, **kwargs: dict) -> dict`: Process a message asynchronously.
- `_uuid() -> str`: Generate a unique message ID.

Sources: [docs/wiki/Recipient.md:126-142]()

### RecipientManager

A registry system that manages recipient classes. It allows registering, accessing, and removing recipients by name.

Methods:
- `register(name: str) -> Callable`: Decorator for registering recipients.
- `__getitem__(name: str) -> Type[Recipient]`: Access a recipient by name.
- `__setitem__(name: str, recipient_class: Type[Recipient])`: Register a recipient.
- `__delitem__(name: str)`: Unregister a recipient.

Properties:
- `available_recipients`: Dictionary of all registered recipients with descriptions.

Sources: [docs/wiki/Recipient.md:143-157]()

### PythonRecipient

A concrete implementation of `Recipient` that can execute Python code received in messages.

Attributes:
- `DESCRIPTION`: Human-readable description of the recipient.
- `API_DOCS`: API documentation for the Python recipient.
- `RECIPIENT_NAME`: Name identifier (defaults to "python").

Methods:
- `process(message: dict, **kwargs: dict) -> dict`: Not implemented (async only).
- `aprocess(message: dict, **kwargs: dict) -> dict`: Execute Python code asynchronously.
- `__aenter__()`, `__aexit__()`: Async context manager methods.

Sources: [docs/wiki/Recipient.md:158-174]()

## Integration with ChatGPT

The following diagram shows how the Recipient Framework integrates with the overall ChatGPT system architecture:

```mermaid
graph TD
    User("User") --> |"Interacts with"| CLI("Command Line Interface")
    User --> |"Imports"| PythonAPI("Python API")
    
    CLI --> V1CLI("V1 CLI Interface")
    PythonAPI --> V1API("V1 Chatbot API")
    
    V1API --> |"Uses"| RecipientFramework("Recipient Framework")
    
    RecipientFramework --> |"Contains"| RecipientMeta("RecipientMeta")
    RecipientFramework --> |"Contains"| RecipientClass("Recipient class")
    RecipientFramework --> |"Contains"| RecipientManager("RecipientManager")
    RecipientFramework --> |"Contains"| PythonRecipient("PythonRecipient")
    
    V1API --> |"Uses"| ChatGPT("OpenAI ChatGPT Web Service")
    
    RecipientClass --> |"Extends to"| CustomRecipient("Custom Recipients")
    
    RecipientManager --> |"Manages"| PythonRecipient
    RecipientManager --> |"Manages"| CustomRecipient
```

Sources: [docs/wiki/Recipient.md:1-17]()

## Usage Examples

### Defining a Custom Recipient

Custom recipients can be created by extending the `Recipient` base class:

```python
# Define a custom recipient by extending the Recipient base class
class CustomRecipient(Recipient):
    DESCRIPTION = "A custom recipient that processes messages in a specific way"
    
    def process(self, message: dict, **kwargs: dict) -> dict:
        # Custom message processing logic here
        return {
            "id": self._uuid(),
            "author": {
                "role": "tool",
                "name": self.RECIPIENT_NAME,
            },
            "content": {"content_type": "text", "parts": ["success"]},
        }
        
    async def aprocess(self, message: dict, **kwargs: dict) -> dict:
        raise NotImplementedError("Please call the process method instead.")
```

Sources: [docs/wiki/Recipient.md:19-35]()

### Registering Recipients

Recipients can be registered in two ways:

1. Using the `__setitem__` method:

```python
# Create a recipient manager instance
manager = RecipientManager()
# Register the custom recipient with the manager
manager["custom"] = CustomRecipient()
```

2. Using the decorator pattern:

```python
@manager.register("another_custom")
class AsyncCustomRecipient(CustomRecipient):
    async def aprocess(self, message: dict, **kwargs: dict) -> dict:
        # Custom asynchronous message processing logic
        return {
            "id": self._uuid(),
            "author": {
                "role": "tool",
                "name": self.RECIPIENT_NAME,
            },
            "content": {"content_type": "text", "parts": ["success"]},
        }
```

Sources: [docs/wiki/Recipient.md:36-58]()

### Using a Recipient in a Conversation

The following example shows how to use the PythonRecipient in a conversation with ChatGPT:

```python
# Register the recipient with the chatbot
cbt.recipients["python"] = PythonRecipient
# Get a recipient instance
python = cbt.recipients["python"]()

# Create API documentation to inform ChatGPT about the available recipient
api_docs = f"""
Knowledge cutoff: 2021-09
Current date: {datetime.datetime.now().strftime("%Y-%m-%d")}

###Available Tools:
python

{python.API_DOCS}
"""

# Notify ChatGPT about the recipient
for _ in cbt.ask("You are ChatGPT." + api_docs):
    pass
    
# Ask ChatGPT to use the python recipient
result = {}
for _ in cbt.ask("Please calculate 27! + 8! by using python."):
    result = _

# Process recipient requests
times = 0
while not result.get("end_turn", True):
    times += 1
    recipient_name = result["recipient"]
    if times >= 3:  # Avoid infinite loops
        break

    if recipient_name == "python":
        # Execute the code and get the result
        msg = asyncio.get_event_loop().run_until_complete(
            python.aprocess(message=result.copy())
        )

    # Send the result back to ChatGPT
    for _ in cbt.post_messages([msg]):
        result = _

# Display the final answer
print(result['message'])
```

Sources: [docs/wiki/Recipient.md:60-116]()

## Key Features and Benefits

| Feature | Description | Benefit |
|---------|-------------|---------|
| Extensibility | Create custom recipients for specific tasks | Extend ChatGPT's capabilities beyond its built-in functionality |
| Registry System | Manage multiple recipients via the RecipientManager | Easily organize and access different recipients |
| Python Code Execution | Execute Python code via PythonRecipient | Perform complex calculations or data processing |
| Asynchronous Processing | Support for async operations | Handle long-running tasks efficiently |
| Standard Message Format | Consistent message structure | Ensure compatibility between different recipients |
| UUID Generation | Automatic message ID generation | Maintain proper message threading and organization |

Sources: [docs/wiki/Recipient.md:126-174]()

## Best Practices

1. **Security Considerations**: When implementing custom recipients, especially those that execute code like PythonRecipient, implement proper security measures to prevent malicious code execution.

2. **Error Handling**: Implement robust error handling in your recipient implementations to avoid crashes when processing messages.

3. **Documentation**: Provide clear and comprehensive API_DOCS for your recipients so that ChatGPT can effectively understand how to use them.

4. **Asynchronous Support**: Implement both `process` and `aprocess` methods when possible to support both synchronous and asynchronous workflows.

5. **Resource Management**: Use context managers (`__aenter__`, `__aexit__`) for recipients that require resource allocation and cleanup.

Sources: [docs/wiki/Recipient.md:1-17](), [docs/wiki/Recipient.md:158-174]()

## Conclusion

The Recipient Framework provides a powerful extension mechanism for the revChatGPT repository, allowing developers to create specialized handlers that can process messages in custom ways. By implementing the `Recipient` interface and registering with the `RecipientManager`, developers can significantly enhance ChatGPT's capabilities, enabling it to perform tasks like executing Python code, accessing external data sources, or implementing specialized business logic.

---

