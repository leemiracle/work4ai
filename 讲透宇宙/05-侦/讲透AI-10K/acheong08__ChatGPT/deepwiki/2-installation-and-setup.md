<!-- source: DeepWiki mcp.deepwiki.com · repo acheong08/ChatGPT · page 2 Installation and Setup · fetched 2026-11-19 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [config.json.example](config.json.example)
- [docs/README_sp.md](docs/README_sp.md)
- [docs/wiki/Recipient.md](docs/wiki/Recipient.md)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This guide explains how to install, configure, and set up the revChatGPT library, which provides programmatic access to ChatGPT through both the reverse-engineered (V1) and official (V3) APIs. For information about using the API modules once installed, see [API Modules](#3).

## System Requirements

- Python 3.9 or newer (Python 3.11+ recommended)
- pip package manager
- Internet connection
- OpenAI account (for authentication)

Sources: [setup.py:44-53]()

## Installation Methods

### Installation via pip (Recommended)

```bash
python -m pip install --upgrade revChatGPT
```

This method automatically handles all dependencies and is the most straightforward approach.

### Installation from Source

```bash
git clone https://github.com/acheong08/ChatGPT.git
cd ChatGPT
pip install -e .
```

This method is useful for development or if you want the latest unreleased changes.

Sources: [setup.py:17-54](), [docs/README_sp.md:23-25]()

## Installation Flow

```mermaid
flowchart TD
    A["Start Installation"] --> B{"Python Version Check"}
    B -->|"< Python 3.9"| C["Error: Update Python"]
    B -->|"≥ Python 3.9"| D["Choose Installation Method"]
    
    D -->|"Via pip"| E["pip install --upgrade revChatGPT\n(Runs setup.py)"]
    D -->|"From source"| F["Clone GitHub repository"]
    F --> G["cd ChatGPT"]
    G --> H["pip install -e .\n(Runs setup.py)"]
    
    E --> I["Installation Complete"]
    H --> I
    
    I --> J["Package Structure"]
    J --> V1["revChatGPT.V1\n(Reverse-engineered API)"]
    J --> V3["revChatGPT.V3\n(Official API)"]
```

Sources: [setup.py:17-54](), [requirements.txt:1-7]()

## Dependencies

The following dependencies will be automatically installed:

| Dependency | Purpose |
|------------|---------|
| OpenAIAuth>=3.0.0 | Authentication with OpenAI's services |
| requests[socks] | HTTP requests with proxy support |
| httpx[socks] | Async HTTP requests with proxy support |
| prompt-toolkit | CLI interface |
| tiktoken>=0.3.0 | Token counting for API interactions |
| openai | Official OpenAI API client |
| rich | Enhanced terminal output |

Sources: [setup.py:35-43](), [requirements.txt:1-7]()

## Configuration Setup

revChatGPT requires different configuration based on which API version you want to use.

### Configuration Architecture

```mermaid
flowchart TD
    A["Configuration Setup"] --> B{"Choose API Version"}
    
    B -->|"V1 (Reverse-engineered)"| C["Create config.json file in\n$HOME/.config/revChatGPT/"]
    B -->|"V3 (Official API)"| D["Obtain API key from\nOpenAI platform"]
    
    C --> E{"Authentication Method"}
    E -->|"Method 1"| F["Access Token\n(Recommended)"]
    E -->|"Method 2"| G["Email/Password\n(Limited support)"]
    
    F --> H["JSON with access_token"]
    G --> I["JSON with email & password"]
    
    D --> J["Command Line Usage\n--api_key parameter"]
    D --> K["Code Usage\napi_key parameter in constructor"]
    
    H --> L["V1.Chatbot class\ninstantiated with config"]
    I --> L
    J --> M["V3.Chatbot class\ninstantiated with api_key"]
    K --> M
```

Sources: [config.json.example:1-4](), [docs/README_sp.md:57-85](), [docs/README_sp.md:167-203]()

### V1 API Configuration (Reverse-Engineered)

Create a JSON configuration file at:
- Linux/macOS: `~/.config/revChatGPT/config.json`
- Windows: `%HOME%\.config\revChatGPT\config.json`

#### Authentication Options

1. **Access Token (Recommended)**
```json
{
  "access_token": "<access_token>"
}
```
Get your access token from: https://chat.openai.com/api/auth/session

2. **Email/Password (Limited Support)**
```json
{
  "email": "<email>",
  "password": "<password>"
}
```
Note: This method may not work for free users or accounts with Google/Microsoft login.

#### Optional Parameters

```json
{
  "conversation_id": "<UUID>",
  "parent_id": "<UUID>",
  "proxy": "<proxy_url>",
  "paid": false,
  "collect_analytics": true,
  "model": "gpt-4"
}
```

Sources: [config.json.example:1-4](), [docs/README_sp.md:57-88]()

### V3 API Configuration (Official API)

The V3 API requires an API key from the OpenAI platform.

1. Get your API key from: https://platform.openai.com/account/api-keys

2. Use it in one of these ways:
   - CLI: `python -m revChatGPT.V3 --api_key <api_key>`
   - Code: `from revChatGPT.V3 import Chatbot; chatbot = Chatbot(api_key="<api_key>")`

Additional V3 configuration options:
```
--temperature TEMPERATURE   Temperature for response
--no_stream                 Disable streaming
--base_prompt BASE_PROMPT   Base prompt for chatbot
--proxy PROXY               Proxy address
--top_p TOP_P               Top p for response
--reply_count REPLY_COUNT   Number of replies for each message
--enable_internet           Allow ChatGPT to search the Internet
--model {gpt-3.5-turbo,gpt-4,gpt-4-32k}
```

Sources: [docs/README_sp.md:167-203]()

## Verification and Basic Usage

### V1 API Basic Usage

Command line interface:
```bash
python -m revChatGPT.V1
```

Python API usage:
```python
from revChatGPT.V1 import Chatbot
chatbot = Chatbot(config={"access_token": "<access_token>"})
for data in chatbot.ask("Hello world"):
    print(data["message"], end="", flush=True)
```

### V3 API Basic Usage

Command line interface:
```bash
python -m revChatGPT.V3 --api_key <api_key>
```

Python API usage:
```python
from revChatGPT.V3 import Chatbot
chatbot = Chatbot(api_key="<api_key>")
response = chatbot.ask("Hello world")
print(response)
```

Sources: [docs/README_sp.md:97-103](), [docs/README_sp.md:115-146](), [docs/README_sp.md:168-172](), [docs/README_sp.md:207-221]()

## Runtime Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line Interface"
    participant V1 as "V1.Chatbot"
    participant V3 as "V3.Chatbot"
    participant OpenAI as "OpenAI Services"
    
    User->>CLI: "Run python -m revChatGPT.V1/V3"
    
    alt V1 API
        CLI->>V1: "Create instance"
        V1->>V1: "Load config.json"
        V1->>OpenAI: "Authenticate via reverse-engineered API"
        V1->>User: "Prompt for input"
        User->>V1: "Send prompt"
        V1->>OpenAI: "Forward to ChatGPT service"
        OpenAI-->>V1: "Stream response chunks"
        loop For each chunk
            V1-->>User: "Display chunk"
        end
    else V3 API
        CLI->>V3: "Create instance with API key"
        V3->>OpenAI: "Authenticate via official API"
        V3->>User: "Prompt for input"
        User->>V3: "Send prompt"
        V3->>OpenAI: "Call chat completions API"
        alt Streaming enabled
            OpenAI-->>V3: "Stream response chunks"
            loop For each chunk
                V3-->>User: "Display chunk"
            end
        else Streaming disabled
            OpenAI-->>V3: "Return complete response"
            V3-->>User: "Display full response"
        end
    end
```

Sources: [docs/README_sp.md:97-146](), [docs/README_sp.md:168-221]()

## Windows Configuration Note

If using Windows, you'll need to create an environment variable named `HOME` and set it to your user profile directory for the script to locate the config.json file.

```
set HOME=%USERPROFILE%
```

Sources: [docs/README_sp.md:90-91]()

## Troubleshooting Common Issues

### Python Version Error

**Symptom**: Error message about incompatible Python version  
**Solution**: Ensure you're using Python 3.9 or newer (`python --version`)

### Configuration Not Found

**Symptom**: Error about missing configuration  
**Solution**: 
- Verify config.json exists in the correct location
- For Windows, ensure the HOME environment variable is set
- Check file permissions

### Authentication Failures

**Symptom**: "Invalid authentication" errors  
**Solution**:
- For V1: Ensure your access token is current (they expire)
- For V3: Verify your API key is correct and has sufficient credits
- If using email/password, check if your account requires additional verification

### Dependency Issues

**Symptom**: Import errors for dependencies  
**Solution**: Run `pip install --upgrade revChatGPT` to ensure all dependencies are up to date

Sources: [setup.py:35-53](), [docs/README_sp.md:90-91]()

## Next Steps

After installation and configuration:
- For detailed usage of V1 API, see [V1 API Documentation](#3.1)
- For detailed usage of V3 API, see [V3 API Documentation](#3.2)
- For command line interface guidance, see [Command Line Interface](#4)

---

