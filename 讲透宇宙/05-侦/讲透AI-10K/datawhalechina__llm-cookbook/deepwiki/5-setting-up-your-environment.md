<!-- source: DeepWiki mcp.deepwiki.com · repo datawhalechina/llm-cookbook · page 5 Setting Up Your Environment · fetched 2026-11-19 -->

# Setting Up Your Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [figures/docs/C0/Anaconda-file-list.png](figures/docs/C0/Anaconda-file-list.png)
- [figures/docs/C0/openai-choose.png](figures/docs/C0/openai-choose.png)
- [figures/docs/C0/openai-get-key.png](figures/docs/C0/openai-get-key.png)

</details>



This page provides instructions for setting up the necessary Python environment, installing dependencies, and configuring API access required to work with the LLM Cookbook materials. A properly configured environment is essential for following along with both the required and elective courses in this repository.

For information about the specific learning materials available, see [LLM Cookbook Overview](#1).

## Environment Setup Overview

The diagram below illustrates the essential components needed for your LLM Cookbook environment:

```mermaid
flowchart TD
    subgraph "Setup Process"
        PYTHON["Python Environment"] -->|"Step 1"| DEPS["Dependencies Installation"]
        DEPS -->|"Step 2"| API["API Configuration"]
        API -->|"Step 3"| TEST["Environment Testing"]
    end
```

## Python Environment Setup

### Installing Anaconda

For managing Python and packages, we recommend using Anaconda:

1. Download and install Anaconda from the [official website](https://www.anaconda.com/download/)
2. Follow the installation instructions for your operating system
3. Verify installation by running `conda --version` in your terminal

### Creating a Conda Environment

Set up a dedicated environment for the LLM Cookbook:

```bash
# Create a new environment with Python 3.9
conda create -n llm-cookbook python=3.9

# Activate the environment
conda activate llm-cookbook
```

Sources: figures/docs/C0/Anaconda-file-list.png

## Installing Required Dependencies

With your environment activated, install the necessary packages:

```bash
# Core LLM and notebook dependencies
pip install openai langchain langchain-openai jupyter

# Data processing and visualization
pip install numpy pandas matplotlib

# Vector storage and embeddings
pip install chromadb sentence-transformers

# Document processing
pip install unstructured pypdf
```

### Key Dependencies

| Category | Package | Purpose |
|----------|---------|---------|
| LLM APIs | openai | Interface with OpenAI models |
| LLM Framework | langchain, langchain-openai | Build LLM applications |
| Interactive Development | jupyter, notebook | Run interactive notebooks |
| Data Processing | numpy, pandas | Data manipulation |
| Visualization | matplotlib | Create charts and plots |
| Vector Database | chromadb | Store and query embeddings |
| Embeddings | sentence-transformers | Generate text embeddings |
| Document Processing | unstructured, pypdf | Process text documents |

## API Configuration

### Setting Up OpenAI API Access

Most materials in the LLM Cookbook require access to OpenAI's models:

1. Create an account at [OpenAI's platform](https://platform.openai.com/)
2. Navigate to the API keys section
3. Generate a new API key
4. Copy your key for the next step

```mermaid
flowchart LR
    subgraph "OpenAI API Setup"
        CREATE["Create Account"] --> NAVIGATE["API Keys Section"]
        NAVIGATE --> GENERATE["Generate Key"]
        GENERATE --> COPY["Copy Key"]
    end
```

Sources: figures/docs/C0/openai-choose.png

### Storing Your API Key

Set up your OpenAI API key as an environment variable:

**Linux/Mac:**
```bash
export OPENAI_API_KEY="your-api-key-here"
```

**Windows (Command Prompt):**
```cmd
set OPENAI_API_KEY=your-api-key-here
```

**Windows (PowerShell):**
```powershell
$env:OPENAI_API_KEY="your-api-key-here"
```

To store the key permanently, you can add it to your shell profile or create a `.env` file in your project directory.

## Environment Architecture

The diagram below shows how your local development environment interfaces with external APIs:

```mermaid
flowchart TD
    subgraph "Local Development Environment"
        CONDA["conda:llm-cookbook"] -->|"contains"| PYTHON["Python 3.9"]
        PYTHON -->|"runs"| NOTEBOOKS["Jupyter Notebooks"]
        NOTEBOOKS -->|"import"| OPENAI_LIB["openai"]
        NOTEBOOKS -->|"import"| LANGCHAIN["langchain"]
        NOTEBOOKS -->|"import"| CHROMADB["chromadb"]
        ENV_VARS["Environment Variables"] -->|"contains"| API_KEY["OPENAI_API_KEY"]
        OPENAI_LIB -->|"uses"| API_KEY
        LANGCHAIN -->|"uses"| API_KEY
    end
    
    subgraph "External Services"
        OPENAI_API["OpenAI API Service"]
    end
    
    API_KEY -->|"authenticates"| OPENAI_API
    OPENAI_LIB -->|"calls"| OPENAI_API
    LANGCHAIN -->|"calls"| OPENAI_API
```

## Verifying Your Setup

Run this code snippet to verify your environment setup:

```python
import os
import openai
from langchain.llms import OpenAI

# Check for API key
if "OPENAI_API_KEY" not in os.environ:
    raise ValueError("OPENAI_API_KEY not found in environment variables")

# Test direct OpenAI API access
client = openai.OpenAI(api_key=os.environ["OPENAI_API_KEY"])
try:
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Test: Say hello!"}
        ]
    )
    print("OpenAI API Test:", response.choices[0].message.content)
    
    # Test LangChain integration
    llm = OpenAI(temperature=0)
    result = llm.predict("Say hello!")
    print("LangChain Test:", result)
    
    print("Environment setup successful!")
except Exception as e:
    print(f"Error testing API: {e}")
```

## Troubleshooting Common Issues

| Issue | Solution |
|-------|----------|
| Missing API key error | Ensure you've set the OPENAI_API_KEY environment variable |
| ImportError | Verify you've activated the conda environment and installed all packages |
| API rate limit errors | Check your OpenAI usage tier and limits |
| SSL certificate errors | Update Python and OpenSSL on your system |
| Version conflicts | Create a fresh conda environment and reinstall packages |

## Next Steps

Now that your environment is set up, you're ready to begin exploring the LLM Cookbook materials:

- Start with [Prompt Engineering for Developers](#2.1) to learn the fundamentals
- Continue to [Building Systems with ChatGPT API](#2.2) for implementation details
- Explore [LangChain for LLM Application Development](#2.3) to build applications

For a complete learning path, see [Learning Paths and Recommendations](#4).

---

