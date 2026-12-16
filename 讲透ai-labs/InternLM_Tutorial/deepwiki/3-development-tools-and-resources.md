<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Tutorial · page 3 Development Tools and Resources · fetched 2026-11-19 -->

# Development Tools and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/L0/Python/ch6_python_intro.md](docs/L0/Python/ch6_python_intro.md)
- [docs/L0/Python/readme.md](docs/L0/Python/readme.md)
- [docs/L0/Python/task.md](docs/L0/Python/task.md)
- [docs/L0/linux/readme.md](docs/L0/linux/readme.md)
- [docs/L0/linux/task.md](docs/L0/linux/task.md)
- [docs/L2/Agent/readme.md](docs/L2/Agent/readme.md)
- [docs/L2/Agent/task.md](docs/L2/Agent/task.md)

</details>



This page provides an overview of the development tools and resources available in the InternLM Tutorial repository. It focuses on the foundational tools and environments necessary for developing applications with the InternLM models, debugging code, and accessing model resources. For information about specific AI model implementations, see [AI Model Systems](#2), and for the educational framework details, see [InternLM Camp Educational Framework](#1).

## Development Environment Overview

The InternLM Tutorial repository supports development in two main environments: the InternStudio cloud platform (provided for camp participants) and local development machines. Both environments require similar setup processes but with some notable differences.

```mermaid
flowchart TD
    Dev["Development Environment"] --> IS["InternStudio Platform"]
    Dev --> Local["Local Development"]
    
    IS --> SSH["SSH Connection"]
    IS --> WebIDE["Web IDE Interface"]
    IS --> Storage["/root Persistent Storage"]
    
    SSH --> VSC["VSCode Remote-SSH"]
    SSH --> Term["Terminal Access"]
    
    Local --> ModelHubs["Model Hub Access"]
    ModelHubs --> HF["Hugging Face"]
    ModelHubs --> MS["ModelScope/魔搭"]
    ModelHubs --> ML["Modelers/魔乐"]
    ModelHubs --> WM["WiseModel/始智"]
    
    Dev --> PyEnv["Python Environment"]
    PyEnv --> Conda["Conda Management"]
    PyEnv --> Pip["Package Installation"]
    
    Dev --> GitFlow["Git Workflow"]
    GitFlow --> Fork["Fork Repository"]
    GitFlow --> Branch["Create Branch"]
    GitFlow --> PR["Create Pull Request"]
```

Sources: 
- [README.md:14-21](). Basic information about available development environments.
- [docs/L0/Python/readme.md:137-148](). Information about VSCode connections.

## Python Environment Management

### Conda Virtual Environments

Conda is the recommended tool for managing Python environments in the InternLM ecosystem. It allows creating isolated environments with specific Python versions and dependencies.

```bash
# Create a new environment with Python 3.9
conda create --name myenv python=3.9

# Activate the environment
conda activate myenv

# List all environments
conda env list

# Remove an environment
conda env remove --name myenv
```

For sharing environments or working in teams, you can create environments in specific directories:

```bash
# Create environment in a custom location
conda create --prefix /root/envs/myenv python=3.9

# Activate environment from custom location
conda activate /root/envs/myenv
```

Sources:
- [docs/L0/Python/readme.md:26-68](). Details about Conda environment management.

### Package Installation

Two primary approaches for installing Python packages exist in the InternLM development environment:

1. **Standard installation** - installs packages into the active Conda environment
2. **Target directory installation** - installs packages to a specific directory (useful for environments with limited write permissions)

```bash
# Standard installation
pip install <package_name>

# Install multiple packages
pip install pandas numpy

# Install specific version
pip install numpy==1.19.0

# Install from requirements.txt
pip install -r requirements.txt

# Install to custom directory
mkdir -p /root/myenvs
pip install <package_name> --target /root/myenvs
```

To use packages installed in a custom location:

```python
import sys
sys.path.append('/root/myenvs')
# Now you can import packages from the custom location
```

Sources:
- [docs/L0/Python/readme.md:71-134](). Information about pip installation methods.
- [docs/L0/Python/task.md:64-66](). Information about custom directory installation.

## Development Tools

### VSCode and Remote Development

Visual Studio Code (VSCode) is the recommended IDE for InternLM development. Its Remote-SSH extension allows you to connect to InternStudio development machines.

```mermaid
sequenceDiagram
    participant Local as "Local VSCode"
    participant Remote as "InternStudio"
    
    Local->>Local: Install "Remote-SSH" extension
    Local->>Remote: Connect via SSH
    Note over Local,Remote: ssh -p <port> root@ssh.intern-ai.org.cn
    Remote-->>Local: Authentication prompt
    Local->>Remote: Enter password
    Remote-->>Local: Connection established
    Local->>Remote: Open folder
    Remote-->>Local: Display project files
    Note over Local,Remote: Development with local UI, remote execution
```

To set up VSCode for remote development:

1. Install the "Remote - SSH" extension in VSCode
2. Get your SSH connection details from the InternStudio console
3. In VSCode, select "Remote Explorer" and add a new SSH host
4. Enter your SSH command: `ssh -p <port> root@ssh.intern-ai.org.cn`
5. Install the Python extension on the remote machine
6. Open your project folder on the remote machine

Sources:
- [docs/L0/Python/readme.md:136-217](). VSCode setup for remote development.

### Debugging Techniques

VSCode provides powerful debugging capabilities for Python code, which are particularly useful when working with complex AI applications.

#### Basic Debugging

1. Set breakpoints by clicking in the gutter next to line numbers
2. Select a Python interpreter for the project
3. Start debugging by pressing F5 or using the Run menu
4. Use the debug toolbar to step through code execution
5. Inspect variables, call stack, and evaluate expressions

#### Advanced Debugging with Conditional Breakpoints

Three types of conditional breakpoints are available:

| Type | Description | Example |
|------|-------------|---------|
| Expression | Breaks when expression evaluates to true | `x == 10` |
| Hit Count | Breaks after being hit a specified number of times | `5` |
| Log Message | Doesn't break execution but logs a message | `"Current value: {x}"` |

#### Remote Debugging

For more complex scenarios, you can use `debugpy` to start a debug server:

```bash
# Start Python with debugpy listening on port 5678
python -m debugpy --listen 5678 --wait-for-client your_script.py

# For newer Python versions that use frozen modules
python -Xfrozen_modules=off -m debugpy --listen 5678 --wait-for-client your_script.py
```

Then in VSCode:
1. Create a "Python: Remote Attach" debug configuration
2. Set host to "localhost" and port to "5678"
3. Start debugging using this configuration

Sources:
- [docs/L0/Python/readme.md:239-524](). Detailed instructions on VSCode debugging.
- [docs/L0/Python/task.md:15-28](). Examples of debugging tasks.

## API Access for InternLM Models

The repository includes tools for accessing InternLM models through APIs, enabling integration with various applications.

### Setting Up API Access

1. Obtain an API key from the [InternLM API website](https://internlm.intern-ai.org.cn/api/document)
2. Set the API key as an environment variable (recommended) or use it in your code

```bash
# Set API key as environment variable
export api_key="your_api_key"
```

### Using the API

```python
from openai import OpenAI
import os

def internlm_gen(prompt, client):
    """
    LLM generation function
    """
    response = client.chat.completions.create(
        model="internlm2.5-latest",
        messages=[
            {"role": "user", "content": prompt},
        ],
        stream=False
    )
    return response.choices[0].message.content

# Get API key from environment variable
api_key = os.getenv('api_key')
client = OpenAI(
    base_url="https://internlm-chat.intern-ai.org.cn/puyu/api/v1/",
    api_key=api_key
)

# Generate content
prompt = "Hello! Who are you?"
response = internlm_gen(prompt, client)
print(response)
```

Sources:
- [docs/L0/Python/readme.md:549-630](). API setup and usage examples.
- [docs/L0/Python/task.md:20-61](). Example of API usage with debugging.

## Model Hub Access

The InternLM ecosystem supports several model hubs for downloading and uploading models, allowing access to a wide range of pre-trained models.

```mermaid
graph TD
    ModelHubs["Model Hub Access"]
    
    ModelHubs --> HF["Hugging Face"]
    ModelHubs --> MS["ModelScope/魔搭"]
    ModelHubs --> ML["Modelers/魔乐"]
    ModelHubs --> WM["WiseModel/始智"]
    
    HF --> HFModels["InternLM Models"]
    HF --> HFTokenizer["Tokenizers"]
    
    MS --> MSModels["Chinese LLMs"]
    
    ML --> MLModels["Fine-tuned Models"]
    
    WM --> WMModels["Large-scale Models"]
```

### Supported Model Hubs

| Model Hub | Description | Notes |
|-----------|-------------|-------|
| Hugging Face | The most popular model repository for machine learning | Primary source for InternLM models |
| ModelScope (魔搭) | Alibaba's model platform | Good for Chinese language models |
| Modelers (魔乐) | Chinese model hub community | Specialized fine-tuned models |
| WiseModel (始智) | Large model platform | Additional model options |

### Accessing Models

Most models can be accessed using the platform-specific Python libraries or through standardized interfaces like Hugging Face's `transformers` library.

Sources:
- [README.md:18-21](). References to model hub access tasks.

## Agent Development Tools

The InternLM Tutorial repository includes powerful tools for Agent development, particularly for building applications with Lagent, a lightweight agent framework.

### Lagent Framework

Lagent simplifies the creation of LLM-powered agents that can use various tools, including:

- Arxiv search
- Bing maps
- Google search and Google Scholar
- Python interpreters
- Web browsers
- Weather queries

```mermaid
graph TD
    Lagent["Lagent Framework"] --> Agent["Agent Class"]
    Lagent --> Actions["Action Tools"]
    Lagent --> Prompts["Prompt Templates"]
    
    Actions --> ArxivSearch["ArxivSearch"]
    Actions --> BingMap["BINGMap"]
    Actions --> GoogleSearch["GoogleSearch"] 
    Actions --> PythonInterp["PythonInterpreter"]
    Actions --> WeatherQuery["WeatherQuery"]
    Actions --> Custom["Custom Actions"]
    
    Agent --> SingleAgent["Single Agent"]
    Agent --> MultiAgent["Multi-Agent System"]
    
    Prompts --> PluginParser["PluginParser"]
    Prompts --> Templates["System Templates"]
```

### Creating Custom Agents

To create a custom agent, you can:

1. Inherit from `BaseAction` class
2. Implement the `run` method for your tool functionality
3. Use the `@tool_api` decorator for the run method
4. Register your custom action in the agent's action list

Sources:
- [docs/L2/Agent/readme.md:42-1070](). Comprehensive Lagent framework documentation.

## Configuration Examples

The repository includes configuration examples for various components, helping you get started with common setups:

### Web Demo Configurations

The repository includes examples for creating web interfaces for agents, such as:

- Simple API-based web demos
- Multi-agent collaborative systems
- Configuration for deployment platforms

```python
# Sample configuration for setting up an Agent
agent = AgentForInternLM(
    llm=chatbot,
    plugins=plugins,
    output_format=dict(
        type=PluginParser,
        template=PLUGIN_CN,
        prompt=get_plugin_prompt(plugin_action)
    )
)
```

Sources:
- [docs/L2/Agent/readme.md:182-381](). Configuration examples for Agent web demos.
- [docs/L2/Agent/readme.md:646-846](). Multi-agent configuration examples.

## Deployment Resources

The repository provides resources for deploying your applications to platforms like Hugging Face Spaces:

### Hugging Face Spaces Deployment

Steps for deploying to Hugging Face Spaces:

1. Create a new Space with Streamlit SDK
2. Set up environment secrets for API keys
3. Configure the `requirements.txt` file with necessary dependencies
4. Create an `app.py` entry file for the Streamlit application
5. Handle multiple pages using `runpy` for navigation between agents

Sources:
- [docs/L2/Agent/readme.md:887-1070](). Detailed deployment instructions.

## Conclusion

The development tools and resources in the InternLM Tutorial repository provide a comprehensive environment for building, testing, and deploying AI applications based on the InternLM models. By leveraging these tools effectively, you can streamline your development process and focus on creating innovative applications.

---

