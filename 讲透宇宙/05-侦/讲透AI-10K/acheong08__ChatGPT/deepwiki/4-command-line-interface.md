<!-- source: DeepWiki mcp.deepwiki.com · repo acheong08/ChatGPT · page 4 Command Line Interface · fetched 2026-11-19 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/revChatGPT/V1.py](src/revChatGPT/V1.py)
- [src/revChatGPT/V3.py](src/revChatGPT/V3.py)
- [src/revChatGPT/__main__.py](src/revChatGPT/__main__.py)

</details>



This page documents the Command Line Interface (CLI) for revChatGPT, which allows users to interact with ChatGPT directly from the terminal. The CLI supports both V1 (reverse-engineered web interface) and V3 (official API) modes of operation.

For information about programmatic API usage rather than command-line usage, see [API Modules](#3).

## Overview

The revChatGPT CLI provides a terminal-based interface for interacting with ChatGPT through two distinct interfaces:

1. **V1 Mode** - Uses a reverse-engineered approach to access ChatGPT through the web interface
2. **V3 Mode** - Uses the official OpenAI API to access ChatGPT

The CLI entry point determines which mode to use based on user input or command-line arguments, then initializes the appropriate subsystem.

### CLI System Architecture

```mermaid
graph TB
    User["User/Terminal"] --> CLI["CLI Entry Point\n__main__.py:main()"]
    CLI --> V1CLI["V1 CLI Mode\nV1.main()"]
    CLI --> V3CLI["V3 CLI Mode\nV3.main()"]
    V1CLI --> V1Chatbot["V1.Chatbot Class\nhandle_commands()"]
    V3CLI --> V3ChatbotCLI["V3.ChatbotCLI Class\nhandle_commands()"]
    V1Chatbot --> CloudflareProxy["Cloudflare Bypass Proxy\nBASE_URL"]
    CloudflareProxy --> OpenAIWebChat["OpenAI Web Chat"]
    V3ChatbotCLI --> OpenAIAPI["OpenAI Official API\nask_stream()"]
```

Sources: [src/revChatGPT/__main__.py:15-62](), [src/revChatGPT/V1.py:1611-1684](), [src/revChatGPT/V3.py:565-756]()

## Starting the CLI

The CLI can be started by running the package directly:

```bash
python -m revChatGPT
```

This will prompt you to choose between V1 and V3 versions. Alternatively, you can specify the version directly using command-line arguments:

```bash
python -m revChatGPT --V1  # For reverse-engineered mode
python -m revChatGPT --V3  # For official API mode
```

### Command Flow

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "__main__.py:main()"
    participant V1 as "V1.main()"
    participant V3 as "V3.main()"
    participant V1Handler as "V1.handle_commands()"
    participant V3Handler as "V3.ChatbotCLI.handle_commands()"
    
    User->>CLI: Start CLI
    CLI->>User: Prompt for version
    User->>CLI: Select version
    
    alt V1 Selected
        CLI->>V1: Initialize V1.main()
        V1->>User: Display welcome message
        loop Command Loop
            User->>V1: Enter command/prompt
            V1->>V1Handler: Process command
            V1Handler->>User: Response
        end
    else V3 Selected
        CLI->>V3: Initialize V3.main()
        V3->>User: Display welcome message
        loop Command Loop
            User->>V3: Enter command/prompt
            V3->>V3Handler: Process command
            V3Handler->>User: Response
        end
    end
```

Sources: [src/revChatGPT/__main__.py:15-62](), [src/revChatGPT/V1.py:1621-1683](), [src/revChatGPT/V3.py:519-556]()

## V1 CLI (Reverse-Engineered API)

The V1 CLI uses the reverse-engineered API to interact with ChatGPT's web interface. It requires authentication through OpenAI's web interface and supports a variety of commands.

### Configuration

The V1 CLI looks for configuration files in the following locations:
- `config.json` in the current directory
- `$XDG_CONFIG_HOME/revChatGPT/config.json`
- `$HOME/.config/revChatGPT/config.json`
- `%HOMEPATH%/.config/revChatGPT/config.json` (Windows)

```mermaid
graph TB
    Start["V1 CLI Start"] --> ConfigCheck{"Config File\nExists?"}
    ConfigCheck -->|"Yes"| LoadConfig["Load Configuration\nV1.configure()"]
    ConfigCheck -->|"No"| Error["Error: No config file found"]
    LoadConfig --> CreateChatbot["Create Chatbot Instance\nV1.Chatbot()"]
    CreateChatbot --> CommandLoop["Command Loop\nhandle_commands()"]
```

The configuration file should contain your authentication details and other settings:

```json
{
    "access_token": "<access_token>",
    "proxy": "<proxy_url_string>",
    "model": "<model_name>",
    "plugin": "<plugin_id>"
}
```

Sources: [src/revChatGPT/V1.py:1590-1607](), [src/revChatGPT/V1.py:1611-1620](), [src/revChatGPT/V1.py:239-267]()

### Available Commands

The V1 CLI supports the following commands:

| Command | Description |
|---------|-------------|
| `!help` | Show the help message |
| `!reset` | Reset the current conversation |
| `!config` | Show the current configuration |
| `!plugins` | Show the current plugins |
| `!switch x` | Switch to plugin x. Need to reset the conversation to activate the plugin |
| `!rollback x` | Rollback the conversation by x messages |
| `!setconversation` | Change the conversation ID |
| `!continue` | Let ChatGPT continue writing |
| `!share` | Create a share link to the current conversation |
| `!exit` | Exit the program |

Sources: [src/revChatGPT/V1.py:1621-1683]()

## V3 CLI (Official API)

The V3 CLI uses the official OpenAI API to interact with ChatGPT. It requires an API key and supports a variety of commands for controlling the conversation and generation parameters.

### Configuration

The V3 CLI accepts configuration through command-line arguments:

```bash
python -m revChatGPT --V3 --api_key=<your_api_key> --temperature=0.7 --model=gpt-3.5-turbo
```

Or by specifying a config file:

```bash
python -m revChatGPT --V3 --config=my_config.json
```

```mermaid
graph TB
    Start["V3 CLI Start"] --> ParseArgs["Parse Command Line Arguments\nargparse"]
    ParseArgs --> ConfigCheck{"Config File\nSpecified?"}
    ConfigCheck -->|"Yes"| LoadConfig["Load Configuration\nV3.ChatbotCLI.load()"]
    ConfigCheck -->|"No"| CreateChatbot["Create ChatbotCLI Instance\nV3.ChatbotCLI()"]
    LoadConfig --> ConfigLoaded["ChatbotCLI with loaded config"]
    CreateChatbot --> CommandLoop["Command Loop\nV3.ChatbotCLI.handle_commands()"]
    ConfigLoaded --> CommandLoop
```

The V3 CLI supports many command-line options, including:

| Option | Description |
|--------|-------------|
| `--api_key` | OpenAI API key |
| `--temperature` | Temperature for response (default: 0.5) |
| `--no_stream` | Disable streaming |
| `--base_prompt` | Base prompt for chatbot |
| `--proxy` | Proxy address |
| `--top_p` | Top p for response (default: 1) |
| `--reply_count` | Number of replies for each prompt (default: 1) |
| `--enable_internet` | Allow ChatGPT to search the internet |
| `--model` | Model to use (default: gpt-3.5-turbo) |
| `--truncate_limit` | Truncation limit for conversation history |

Sources: [src/revChatGPT/V3.py:565-673](), [src/revChatGPT/V3.py:580-645]()

### Available Commands

The V3 CLI supports the following commands during operation:

| Command | Description |
|---------|-------------|
| `!help` | Display the help message |
| `!rollback n` | Rollback the conversation by n messages |
| `!save file [keys]` | Save the Chatbot configuration to a JSON file |
| `!load file [keys]` | Load the Chatbot configuration from a JSON file |
| `!reset` | Reset the conversation |
| `!exit` | Quit chat |
| `!config` | Display the current config |
| `!temperature n` | Set the temperature to n |
| `!top_p n` | Set the top_p to n |
| `!reply_count n` | Set the reply_count to n |
| `!engine engine` | Sets the chat model to engine |

Sources: [src/revChatGPT/V3.py:488-517](), [src/revChatGPT/V3.py:519-562]()

## Command Comparison

Both V1 and V3 CLIs provide commands for managing conversations and controlling the behavior of the chatbot, but there are differences in the available commands:

| Command | V1 | V3 | Description |
|---------|----|----|-------------|
| `!help` | ✓ | ✓ | Show help message |
| `!reset` | ✓ | ✓ | Reset the conversation |
| `!config` | ✓ | ✓ | Show current configuration |
| `!rollback` | ✓ | ✓ | Rollback the conversation |
| `!exit` | ✓ | ✓ | Exit the program |
| `!plugins` | ✓ | × | Show available plugins (V1 only) |
| `!switch` | ✓ | × | Switch to a different plugin (V1 only) |
| `!setconversation` | ✓ | × | Change conversation ID (V1 only) |
| `!continue` | ✓ | × | Continue writing (V1 only) |
| `!share` | ✓ | × | Share the conversation (V1 only) |
| `!save` | × | ✓ | Save configuration (V3 only) |
| `!load` | × | ✓ | Load configuration (V3 only) |
| `!temperature` | × | ✓ | Set temperature (V3 only) |
| `!top_p` | × | ✓ | Set top_p (V3 only) |
| `!reply_count` | × | ✓ | Set reply count (V3 only) |
| `!engine` | × | ✓ | Set chat model (V3 only) |

Sources: [src/revChatGPT/V1.py:1621-1683](), [src/revChatGPT/V3.py:519-562]()

## Input Handling

Both V1 and V3 CLIs use the `get_input()` utility function for reading user input, which provides features like command history and tab completion:

```mermaid
graph TB
    Start["User Input"] --> InputUtil["get_input()\nfrom utils.py"]
    InputUtil --> CommandCheck{"Starts with !?"}
    CommandCheck -->|"Yes"| HandleCommand["handle_commands()\nProcess command"]
    CommandCheck -->|"No"| SendPrompt["Process as prompt\nand send to API"]
    HandleCommand --> DisplayResult["Display result\nor update state"]
    SendPrompt --> StreamResponse["Stream response\nfrom ChatGPT"]
    StreamResponse --> DisplayResponse["Display response\nto user"]
```

The V1 CLI uses the `handle_commands()` function defined in the `V1.py` file, while the V3 CLI uses the `handle_commands()` method of the `ChatbotCLI` class.

Sources: [src/revChatGPT/V1.py:1584-1586](), [src/revChatGPT/V3.py:678-694](), [src/revChatGPT/V1.py:1621-1683](), [src/revChatGPT/V3.py:519-562]()

## Advanced Usage

### Using Custom Prompts

Both V1 and V3 CLIs allow for customization, but in different ways:

- In V3, you can set a custom system prompt with the `--base_prompt` argument:
  ```bash
  python -m revChatGPT --V3 --api_key=<your_api_key> --base_prompt="You are a helpful assistant."
  ```

- For V1, the system prompt is controlled through the ChatGPT web interface, but you can use plugins:
  ```
  !plugins        # List available plugins
  !switch <id>    # Switch to a specific plugin
  ```

Sources: [src/revChatGPT/V3.py:582-602](), [src/revChatGPT/V1.py:1621-1683]()

### Conversation Management

The V1 and V3 CLIs offer different approaches to conversation management:

#### V1 Conversation Management
```
!setconversation <id>  # Switch to a specific conversation
!share                 # Create a share link for the current conversation
!rollback <n>          # Roll back n messages in the conversation
```

#### V3 Conversation Management
```
!save my_convo.json     # Save current configuration and conversation
!load my_convo.json     # Load saved configuration and conversation
!reset                  # Reset the conversation
!rollback <n>           # Roll back n messages in the conversation
```

Sources: [src/revChatGPT/V1.py:1621-1683](), [src/revChatGPT/V3.py:519-562]()

### Parameter Control in V3

The V3 CLI provides commands for fine-tuning generation parameters during runtime:

```
!temperature 0.7  # Set the temperature parameter
!top_p 0.9        # Set the top_p parameter
!reply_count 2    # Generate multiple replies
!engine gpt-4     # Switch to a different model
```

These commands allow for adjusting the behavior of the model without restarting the CLI.

Sources: [src/revChatGPT/V3.py:519-562]()

## Conclusion

The revChatGPT CLI provides a flexible interface for interacting with ChatGPT from the terminal. The V1 mode offers features like plugins and conversation sharing by leveraging the web interface, while the V3 mode provides greater stability and fine-grained control through the official API.

Choose V1 if you need features only available in the web interface, or V3 if you prefer a more reliable experience with the official API and precise control over generation parameters.

---

