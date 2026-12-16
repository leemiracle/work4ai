<!-- source: DeepWiki mcp.deepwiki.com · repo acheong08/ChatGPT · extra page Plugin System · fetched 2026-11-19 -->

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/README_ko.md](docs/README_ko.md)
- [docs/plugins.json](docs/plugins.json)
- [docs/wiki/V1.md](docs/wiki/V1.md)
- [src/revChatGPT/V1.py](src/revChatGPT/V1.py)

</details>



This document describes the Plugin System for the V1 API in revChatGPT. The Plugin System enables extending ChatGPT functionality by integrating external plugins that provide additional capabilities like searching the web, accessing computational tools, or retrieving specialized information. For information about authentication methods in V1, see [Authentication in V1](#3.1.1).

## Overview

The Plugin System is implemented in the `Chatbot` class within the V1 API module. It provides mechanisms to discover available plugins, install official and unverified plugins, and use them when interacting with the ChatGPT service.

```mermaid
graph TD
    subgraph "V1 API Components"
        ChatbotClass["Chatbot Class"]
        PluginSystem["Plugin System"]
        Messaging["Messaging System"]
    end
    
    subgraph "External Services"
        ChatGPTService["ChatGPT Web Service"]
        PluginProviders["Plugin Providers APIs"]
    end
    
    ChatbotClass --> PluginSystem
    ChatbotClass --> Messaging
    PluginSystem --> ChatGPTService
    Messaging --> ChatGPTService
    ChatGPTService --> PluginProviders
```

Sources: [src/revChatGPT/V1.py:234-349](), [src/revChatGPT/V1.py:418-426]()

## Plugin System Architecture

The Plugin System consists of three main components:

1. **Plugin Discovery and Management**: Methods to find and install plugins
2. **Plugin Configuration**: Mechanisms to specify which plugins to use
3. **Plugin Integration**: Logic to incorporate plugins into conversations

```mermaid
graph TD
    User[Developer] --> Chatbot["Chatbot Class"]
    
    subgraph "Plugin System"
        Discovery["get_plugins()"]
        Install["install_plugin()"]
        Unverified["get_unverified_plugin()"]
        Config["Configuration\n- plugin_ids\n- unverified_plugin_domains"]
    end
    
    Chatbot --> Discovery
    Chatbot --> Install
    Chatbot --> Unverified
    Config --> Chatbot
    
    Discovery --> ChatGPT["ChatGPT Service"]
    Install --> ChatGPT
    Unverified --> ChatGPT
    
    Chatbot --> Ask["ask()/post_messages()"]
    Ask --> MessagePayload["Message Payload\nwith plugin_ids"]
    MessagePayload --> ChatGPT
```

Sources: [src/revChatGPT/V1.py:418-457](), [src/revChatGPT/V1.py:639-668]()

## Plugin Management Methods

The `Chatbot` class provides three key methods for plugin management:

| Method | Description | Parameters |
|--------|-------------|------------|
| `get_plugins()` | Retrieves available plugins | `offset`: Start position<br>`limit`: Max results<br>`status`: Plugin status (typically "approved") |
| `install_plugin()` | Installs a plugin by ID | `plugin_id`: The ID of the plugin to install |
| `get_unverified_plugin()` | Gets and optionally installs an unverified plugin | `domain`: Plugin domain<br>`install`: Whether to install the plugin |

Example implementation in the codebase:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Chatbot as Chatbot Class
    participant ChatGPT as ChatGPT API
    
    Dev->>Chatbot: get_plugins(offset=0, limit=250)
    Chatbot->>ChatGPT: Request available plugins
    ChatGPT-->>Chatbot: Return plugin list
    Chatbot-->>Dev: Return plugin list
    
    Dev->>Chatbot: install_plugin(plugin_id)
    Chatbot->>ChatGPT: Request plugin installation
    ChatGPT-->>Chatbot: Installation status
    Chatbot-->>Dev: Return result
    
    Dev->>Chatbot: get_unverified_plugin(domain, install=True)
    Chatbot->>ChatGPT: Get plugin by domain
    ChatGPT-->>Chatbot: Plugin details
    Chatbot->>ChatGPT: Install plugin
    ChatGPT-->>Chatbot: Installation status
    Chatbot-->>Dev: Return plugin details
```

Sources: [src/revChatGPT/V1.py:418-457](), [src/revChatGPT/V1.py:639-728]()

## Plugin Configuration

Plugins can be configured in two ways:

### 1. In the Chatbot Constructor

```python
config = {
    "access_token": "<access_token>",
    "model": "gpt-4-plugins",  # Must be plugin-compatible
    "plugin_ids": ["plugin-d1d6eb04-3375-40aa-940a-c2fc57ce0f51"],  # Official plugins
    "unverified_plugin_domains": ["showme.redstarplugin.com"]  # Unverified plugins
}
chatbot = Chatbot(config=config)
```

The constructor automatically processes these configurations:

```mermaid
graph TD
    Init["__init__()"] --> CheckPluginIDs["Check plugin_ids config"]
    Init --> CheckDomains["Check unverified_plugin_domains config"]
    
    CheckPluginIDs --> |"For each plugin ID"| InstallPlugin["Install plugin"]
    CheckDomains --> |"For each domain"| GetPlugin["Get and install unverified plugin"]
    
    GetPlugin --> UpdateConfig["Update plugin_ids in config"]
```

Sources: [src/revChatGPT/V1.py:240-265](), [src/revChatGPT/V1.py:325-338]()

### 2. Through Method Calls

```python
# Get available plugins
plugins = chatbot.get_plugins()

# Install an official plugin
chatbot.install_plugin("plugin-d1d6eb04-3375-40aa-940a-c2fc57ce0f51")

# Get and install an unverified plugin
plugin_info = chatbot.get_unverified_plugin("example.com", install=True)
```

Sources: [src/revChatGPT/V1.py:418-457]()

## Plugin Integration in Conversations

When making queries using `ask()` or `post_messages()`, the V1 API includes plugin information in the request payload if plugins are configured and the conversation is new:

```mermaid
graph TD
    AskMethod["ask(prompt, plugin_ids=...)"] --> PostMessages["post_messages(...)"]
    PostMessages --> CheckPlugins["Check for plugin_ids"]
    
    CheckPlugins --> |"Plugins configured"| AddPlugins["Add plugin_ids to request payload"]
    AddPlugins --> SendRequest["Send request to ChatGPT"]
    
    CheckPlugins --> |"No plugins"| SendRequest
    
    SendRequest --> ProcessResponse["Process response"]
    ProcessResponse --> ReturnResult["Return result to user"]
```

The relevant code section that handles this:

```python
# In post_messages method
plugin_ids = self.config.get("plugin_ids", []) or plugin_ids
if len(plugin_ids) > 0 and not conversation_id:
    data["plugin_ids"] = plugin_ids
```

Sources: [src/revChatGPT/V1.py:639-728](), [src/revChatGPT/V1.py:720-722]()

## Plugin Data Structure

Plugins in the `plugins.json` file follow this structure:

| Field | Description |
|-------|-------------|
| `id` | Unique identifier for the plugin |
| `domain` | Domain that hosts the plugin |
| `namespace` | Plugin namespace |
| `status` | Plugin status (typically "approved") |
| `manifest` | Plugin capabilities, descriptions, and endpoints |
| `oauth_client_id` | OAuth client ID if authentication is required |
| `user_settings` | Installation and authentication status |
| `categories` | Plugin categories |

Example plugin entry:

```json
{
  "id": "plugin-d1d6eb04-3375-40aa-940a-c2fc57ce0f51",
  "domain": "wolfram.alpha.example.com",
  "namespace": "WolframAlpha",
  "status": "approved",
  "manifest": {
    "name_for_model": "wolfram_alpha",
    "name_for_human": "Wolfram Alpha",
    "description_for_model": "Plugin description...",
    "api": {
      "type": "openapi",
      "url": "https://wolfram.alpha.example.com/openapi.yaml"
    }
  }
}
```

Sources: [docs/plugins.json:1-1200]()

## Example Usage

Here's a complete example of using the Plugin System:

```python
from revChatGPT.V1 import Chatbot

# Initialize chatbot with Wolfram Alpha plugin
chatbot = Chatbot(config={
    "access_token": "<your_access_token>",
    "model": "gpt-4-plugins",
    "plugin_ids": ["plugin-d1d6eb04-3375-40aa-940a-c2fc57ce0f51"]
})

# Get available plugins
plugins = chatbot.get_plugins()
print(f"Available plugins: {len(plugins)}")

# Install an additional plugin
chatbot.install_plugin("plugin-5fbeac46-323c-43ee-af4b-e441ab8278a5")

# Ask a question that uses the plugins
for data in chatbot.ask("Calculate the integral of x^2 sin(x)"):
    print(data["message"], end="", flush=True)
```

Sources: [docs/README.md:82-87](), [src/revChatGPT/V1.py:418-457]()

## Technical Considerations

When using the Plugin System, consider these important points:

1. The model must be set to a plugin-compatible model (e.g., `gpt-4-plugins`)
2. Plugins are installed per conversation and must be specified for new conversations
3. Plugin IDs are listed in the `plugins.json` file or can be discovered using `get_plugins()`
4. Some plugins may require prior installation through the web interface
5. Unverified plugins can be used by specifying their domains

Additionally, remember that plugin functionality depends on:
- The ChatGPT service's support for plugins
- The plugin provider's API availability
- Proper configuration in the revChatGPT client

Sources: [docs/README.md:82-87](), [src/revChatGPT/V1.py:418-457](), [src/revChatGPT/V1.py:639-728]()

---

