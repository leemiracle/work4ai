<!-- source: DeepWiki mcp.deepwiki.com · repo e2b-dev/open-computer-use · page 5 Developer Guide · fetched 2026-11-13 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [os_computer_use/logging.py](os_computer_use/logging.py)
- [os_computer_use/templates/log.html](os_computer_use/templates/log.html)
- [tests/llm_provider.py](tests/llm_provider.py)
- [tests/sandbox_agent.py](tests/sandbox_agent.py)
- [tests/test_screenshot.png](tests/test_screenshot.png)

</details>



This guide provides comprehensive documentation for developers who want to work with, extend, or contribute to the Open Computer Use system. It covers the development environment, architecture, testing methodologies, extension points, and utilities available within the codebase.

For general information about the system's purpose and functionality, see [Overview](#1). For installation instructions, see [Installation and Setup](#1.2).

## Development Environment

### Local Setup

To set up the development environment:

1. Clone the repository: `git clone https://github.com/e2b-dev/open-computer-use`
2. Install dependencies: `pip install -e .` (or relevant package installation)
3. Configure environment variables (see [Configuration](#1.3))

### Key Dependencies

The system has several key dependencies:

| Dependency      | Purpose |
|-----------------|---------|
| e2b-desktop     | Provides the sandbox environment |
| openai, anthropic, etc. | LLM provider APIs |
| pywebview      | Browser/VNC client interface |
| pillow         | Image processing |
| ffmpeg         | Streaming service |

## System Architecture

The Open Computer Use system follows a modular architecture with several key components that interact to provide a secure cloud Linux computer controlled by LLMs.

### Core Architecture

```mermaid
graph TD
    subgraph "Main Application Flow"
        Main["main.py"] --> SandboxAgent["SandboxAgent"]
        Main --> Sandbox["E2B Sandbox"]
        Main --> Browser["Browser/VNC Client"]
        
        SandboxAgent --> Sandbox
        Sandbox --> Stream["Streaming Service"]
        Stream --> Browser
    end
    
    subgraph "AI Components"
        SandboxAgent --> VisionModel["vision_model"]
        SandboxAgent --> ActionModel["action_model"]
        SandboxAgent --> GroundingModel["grounding_model"]
        
        VisionModel --> LLMProviders["LLM Providers"]
        ActionModel --> LLMProviders
        GroundingModel --> LLMProviders
    end
    
    subgraph "Configuration"
        Config["config.py"] --> VisionModel
        Config --> ActionModel
        Config --> GroundingModel
    end
```

Sources: 
- System Architecture Overview diagrams
- `tests/sandbox_agent.py`
- `tests/llm_provider.py`

### Agent and Tools

```mermaid
graph TD
    subgraph "SandboxAgent Components"
        SandboxAgent["SandboxAgent"] --> Tools["Tools"]
        SandboxAgent --> Models["Models"]
        SandboxAgent --> History["Message History"]
        
        Tools --> Click["click"]
        Tools --> DoubleClick["double_click"]
        Tools --> TypeText["type_text"]
        Tools --> RunCommand["run_command"]
        Tools --> Screenshot["screenshot"]
        
        Models --> GroundingModel["grounding_model"]
        Models --> VisionModel["vision_model"]
        Models --> ActionModel["action_model"]
    end
    
    subgraph "Sandbox Interaction"
        SandboxAgent --> Sandbox["Sandbox"]
        Sandbox --> ScreenOutput["Screen Output"]
        Sandbox --> CommandExecution["Command Execution"]
    end
```

Sources:
- System Architecture Overview diagrams
- `tests/sandbox_agent.py`

### LLM Provider System

```mermaid
graph TD
    subgraph "Provider Hierarchy"
        LLMProvider["LLMProvider"] --> OpenAIBase["OpenAIBaseProvider"]
        LLMProvider --> AnthropicBase["AnthropicBaseProvider"]
        LLMProvider --> MistralBase["MistralBaseProvider"]
        
        OpenAIBase --> OpenAI["OpenAIProvider"]
        OpenAIBase --> Groq["GroqProvider"]
        OpenAIBase --> Fireworks["FireworksProvider"]
        
        AnthropicBase --> Anthropic["AnthropicProvider"]
        MistralBase --> Mistral["MistralProvider"]
        
        LLMProvider --> OSAtlas["OSAtlasProvider"]
    end
    
    subgraph "Configuration"
        Config["config.py"] --> LLMProvider
    end
```

Sources:
- System Architecture Overview diagrams
- `tests/llm_provider.py`

## Testing

The system provides test utilities to validate functionality of individual components and their integration.

### Testing LLM Providers

The `tests/llm_provider.py` file demonstrates how to test different LLM providers:

```python
# Example of testing an LLM provider
from os_computer_use.providers import AnthropicProvider
from os_computer_use.llm_provider import Message

# Define test message
message = Message("What is the capital of France?", role="user")

# Initialize provider and call
provider = AnthropicProvider("claude-3-opus")
response = provider.call([message])
```

The test file shows how to:
1. Test basic text completion
2. Test vision capabilities with images
3. Test tool calling functionality

Sources:
- `tests/llm_provider.py`

### Testing SandboxAgent

The `tests/sandbox_agent.py` file shows how to test the SandboxAgent using a mock sandbox:

```mermaid
graph TD
    Test["test script"] --> MockSandbox["MockSandbox"]
    Test --> SandboxAgent["SandboxAgent"]
    SandboxAgent --> MockSandbox
    MockSandbox --> Screenshot["Static Screenshot"]
    MockSandbox --> CommandOutput["Mock Command Output"]
```

The mock sandbox provides:
- Static screenshots for visual analysis
- Simulated command execution
- Configurable timeout settings

Sources:
- `tests/sandbox_agent.py`

## Extending the System

The system is designed to be extensible in several ways:

### Adding New LLM Providers

To add a new LLM provider:

1. Identify the appropriate base class to extend:
   - `OpenAIBaseProvider` for OpenAI-compatible APIs
   - `AnthropicBaseProvider` for Anthropic-compatible APIs
   - `MistralBaseProvider` for Mistral-compatible APIs
   - `LLMProvider` for custom implementations

2. Implement the required methods:
   - `_call`: Core method for calling the model
   - `_format_messages`: Format messages for the provider
   - `_parse_response`: Parse the provider's response

3. Register the provider in the configuration

Example structure for a new provider:

```python
from os_computer_use.llm_provider import LLMProvider

class NewProvider(LLMProvider):
    def __init__(self, model_name, **kwargs):
        super().__init__(model_name, **kwargs)
        # Provider-specific initialization
        
    def _call(self, messages, tools=None):
        # Implement the API call
        
    def _format_messages(self, messages):
        # Format messages for this provider
        
    def _parse_response(self, response, tools=None):
        # Parse response from this provider
```

Sources:
- System Architecture Overview diagrams
- `tests/llm_provider.py`

### Adding New Agent Tools

To add a new tool to the SandboxAgent:

1. Define the tool interface:
   ```python
   tool = {
       "name": "new_tool",
       "description": "Description of the new tool",
       "params": {
           "param1": "Description of parameter 1",
           "param2": "Description of parameter 2"
       }
   }
   ```

2. Implement the tool function in the SandboxAgent class
3. Register the tool with the ActionModel

Sources:
- `tests/llm_provider.py`
- System Architecture Overview diagrams

## Utilities and Helpers

### Logging System

The system includes a custom logging utility (`os_computer_use/logging.py`) that provides:

- Color-coded console output
- HTML log file generation
- Clean formatting for readability

Example usage:

```python
from os_computer_use.logging import logger

# Log a message with default color (black)
logger.log("This is a regular message")

# Log a message with a specific color
logger.log("This is an error message", color="red")

# Log a message to the file only (no console output)
logger.log("Background information", color="gray", print=False)
```

The logger supports the following colors:
- black
- red
- green
- yellow
- blue
- magenta
- cyan
- white
- gray

Log files are generated using an HTML template (`os_computer_use/templates/log.html`) for improved readability.

Sources:
- `os_computer_use/logging.py`
- `os_computer_use/templates/log.html`

## Best Practices

### Development Workflow

1. **Branch Management**:
   - Create feature branches for new development
   - Use pull requests for code review
   - Merge to main only after tests pass

2. **Testing**:
   - Write unit tests for new components
   - Use mock objects for external dependencies
   - Validate both success and failure cases

3. **Documentation**:
   - Document public API methods
   - Update relevant wiki pages
   - Include examples for complex functionality

### Code Style

Follow these guidelines for code style:

- Use PEP 8 conventions for Python code
- Use meaningful variable and function names
- Keep functions focused on a single responsibility
- Add type hints where appropriate

## Troubleshooting

### Common Issues

| Issue | Possible Solution |
|-------|-------------------|
| Sandbox connection failures | Check network configuration and firewall settings |
| LLM API errors | Verify API keys and rate limits |
| Display streaming issues | Check FFMPEG installation and configuration |
| Slow performance | Optimize image resolution and LLM prompt size |

### Debug Mode

Enable debug mode for more verbose logging:

```python
# Enable debug mode
import os
os.environ["DEBUG"] = "1"

# Then start the application
```

For specific subsystem debugging, refer to the relevant configuration options in [Configuration](#1.3).

---

