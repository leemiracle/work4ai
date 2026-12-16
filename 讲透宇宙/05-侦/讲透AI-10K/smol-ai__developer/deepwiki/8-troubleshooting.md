<!-- source: DeepWiki mcp.deepwiki.com · repo smol-ai/developer · page 8 Troubleshooting · fetched 2026-11-19 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.example.env](.example.env)
- [readme.md](readme.md)
- [smol_dev/__init__.py](smol_dev/__init__.py)
- [smol_dev/main.py](smol_dev/main.py)
- [smol_dev/prompts.py](smol_dev/prompts.py)

</details>



This document provides guidance for identifying and resolving common issues encountered when using the smol developer system. It covers configuration problems, API-related errors, code generation failures, and offers solutions for each type of issue. For information about how to use smol developer, see [Smol Developer Overview](#1) and [Usage Modes](#3).

## Common Issues

### API Configuration Issues

The most frequent issues with smol developer relate to OpenAI API configuration and usage.

#### OpenAI API Key Not Set

**Symptoms:**
- Error messages with `Authentication error` or `Invalid API key`
- Code generation stops during the first API call
- Log entries showing API authentication failures

**Solutions:**
1. Ensure you have a valid OpenAI API key
2. Set it as an environment variable:
   ```bash
   export OPENAI_API_KEY=sk-your-key-here
   ```
3. Or create a `.env` file in the project root with content similar to `.example.env`

Sources: [.example.env:1-1]()

#### API Rate Limits and Timeouts

**Symptoms:**
- Errors containing `RateLimitError` or `ServiceUnavailableError`
- Code generation stopping unexpectedly
- Slow response times or timeouts

**Solutions:**
1. Wait and try again - the system includes automatic retry logic
2. Try a different model with higher rate limits or lower usage:
   ```bash
   python main.py --prompt "your prompt" --model=gpt-3.5-turbo-0613
   ```
3. Break complex projects into smaller generation tasks

Sources: [smol_dev/prompts.py:102-103](), [smol_dev/main.py:9-10]()

## Mode-Specific Troubleshooting

### Git Repo Mode Issues

#### Installation Failures

**Symptoms:**
- `ModuleNotFoundError` when running commands
- Poetry-related errors

**Solutions:**
1. Make sure Poetry is installed:
   ```bash
   pip install poetry
   ```
2. Install dependencies correctly:
   ```bash
   cd developer
   poetry install
   ```
3. Check for Python version compatibility (Poetry may have requirements)

Sources: [readme.md:32-35]()

#### Command Line Argument Errors

**Symptoms:**
- "argument --prompt is required" errors
- Issues with the debug flag or generate_folder_path

**Solutions:**
1. Ensure you're providing the required prompt argument:
   ```bash
   python main.py --prompt "your prompt"
   ```
2. Check argument formatting and syntax
3. For longer prompts, use a file:
   ```bash
   python main.py --prompt prompt.md
   ```

Sources: [readme.md:41-43](), [smol_dev/main.py:94-98]()

### Library Mode Issues

#### Import Problems

**Symptoms:**
- `ModuleNotFoundError: No module named 'smol_dev'`
- Other import errors when using the library

**Solutions:**
1. Verify the library is installed correctly:
   ```bash
   pip install smol_dev
   ```
2. Check you're importing the correct modules:
   ```python
   from smol_dev.prompts import plan, specify_file_paths, generate_code_sync
   ```

Sources: [readme.md:80-86](), [smol_dev/__init__.py:1-2]()

#### Function Usage Errors

**Symptoms:**
- TypeErrors or argument errors when calling functions
- Unexpected function behavior

**Solutions:**
1. Review the function signatures in the example code
2. Ensure the proper order of operations: first `plan()`, then `specify_file_paths()`, then `generate_code_sync()`
3. Pass consistent prompt and shared_deps values between functions

Sources: [readme.md:90-104]()

### API Mode Issues

**Symptoms:**
- Unable to connect to server
- HTTP errors when making requests

**Solutions:**
1. Verify the server is running with:
   ```bash
   poetry run api
   ```
2. Check that ports aren't already in use
3. Ensure correct request format in your API calls

Sources: [readme.md:107-114](), [readme.md:119-125]()

## Code Generation Quality Issues

### Incomplete or Incorrect Code

**Symptoms:**
- Generated code has syntax errors
- Missing files or incomplete implementation
- Inconsistencies between files

**Solutions:**
1. Enable debug mode to see verbose output:
   ```bash
   python main.py --prompt "prompt" --debug True
   ```
2. Make your prompt more specific and detailed
3. Check the `shared_deps.md` file to understand the AI's plan
4. Try a more advanced model like GPT-4:
   ```bash
   python main.py --prompt "prompt" --model=gpt-4-0613
   ```

Sources: [smol_dev/main.py:16-38](), [smol_dev/main.py:50-71]()

### Code Formatting Issues

**Symptoms:**
- Generated code contains markdown code fences (```code```)
- Unexpected formatting in the output files

**Solutions:**
The system uses a regex pattern to strip code fences, but it may occasionally fail:
1. Manually remove code fences if needed
2. Try generating the problematic file again

Sources: [smol_dev/prompts.py:176-178]()

## System Architecture and Error Flow

### Troubleshooting System Architecture

Below is a diagram showing the main components of smol developer and where errors typically occur:

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt"] --> B["prompt parameter in main.py"]
    end
    
    subgraph "Code Entity Space"
        B --> C["plan() in prompts.py"]
        C --> D["shared_deps variable"]
        D --> E["specify_file_paths() in prompts.py"]
        E --> F["file_paths array"]
        F --> G["generate_code_sync() loop"]
        G --> H["write_file() in utils.py"]
    end
    
    subgraph "Error Points"
        Z1["API_KEY Missing"] -.-> C & E & G
        Z2["API Rate Limiting"] -.-> C & E & G
        Z3["Code Parse Error"] -.-> G
        Z4["File System Error"] -.-> H
    end
```

Sources: [smol_dev/main.py:11-72](), [smol_dev/prompts.py:35-185]()

### Error Handling Flow

This diagram shows how errors are handled in the smol developer system:

```mermaid
flowchart TD
    A["API Call in prompts.py"] --> B{"Success?"}
    B -->|Yes| C["Process Response"]
    B -->|No| D["@retry decorator"]
    D --> E{"Attempts < 6?"}
    E -->|Yes| F["wait_random_exponential Backoff"]
    F --> A
    E -->|No| G["Final Error Raised"]
    G --> H["Logger.info() Error"]
    
    C --> I["regex pattern check"]
    I --> J{"Code Blocks Found?"}
    J -->|Yes| K["Return Extracted Code"]
    J -->|No| L["Return Raw Response"]
```

Sources: [smol_dev/prompts.py:102-103](), [smol_dev/prompts.py:176-178]()

## Error to Component Mapping

This diagram maps specific errors to the code components where they occur:

```mermaid
graph TD
    subgraph "API Errors"
        A1["AuthenticationError"] --> B1["openai.ChatCompletion.create()"]
        A2["RateLimitError"] --> B1
        A3["ServiceUnavailableError"] --> B1
    end
    
    subgraph "Processing Errors"
        C1["JSON Parse Error"] --> D1["file_paths() function"]
        C2["Regex Match Failure"] --> D2["re.findall() in prompts.py:177"]
    end
    
    subgraph "File System Errors"
        E1["FileNotFoundError"] --> F1["write_file() in utils.py"]
        E2["PermissionError"] --> F1
    end
    
    B1 --> G["plan(), specify_file_paths(), generate_code()"]
```

Sources: [smol_dev/prompts.py:33-178]()

## Advanced Troubleshooting

### Debugging with Verbose Output

For more detailed troubleshooting, enable debug mode:

```bash
python main.py --prompt "your prompt" --debug True
```

This provides:
- Character streaming information
- Full shared dependencies plan
- List of generated file paths
- Generated code for each file

Sources: [smol_dev/main.py:16-38](), [smol_dev/main.py:50-71]()

### Retry Mechanism

The system uses the tenacity library for resilient API calls:

```mermaid
flowchart LR
    A["generate_code() API Call"] --> B["@retry decorator"]
    B --> C["wait_random_exponential"]
    C --> D["min=1, max=60 seconds"]
    B --> E["stop_after_attempt(6)"]
    E --> F{"Max Retries?"}
    F -->|No| A
    F -->|Yes| G["Exception Raised"]
```

Sources: [smol_dev/prompts.py:102-103]()

### Common Error Table

| Error Type | Possible Causes | Solutions |
|------------|-----------------|-----------|
| Authentication Error | Missing/invalid API key | Set OPENAI_API_KEY correctly |
| Rate Limit Error | Too many requests | Wait, use different model, or reduce request frequency |
| Module Not Found | Installation issues | Check installation (poetry/pip) |
| File Not Found | Path issues | Check folder permissions and paths |
| JSON Parse Error | API response format issues | Try different model or simpler prompt |
| Code Generation Error | Complex prompts | Simplify prompt, try GPT-4, check shared_deps.md |

## Conclusion

Most issues with smol developer can be resolved by:
1. Ensuring proper API key configuration
2. Using debug mode to identify the specific failure point
3. Simplifying complex prompts or breaking them into smaller pieces
4. Trying different models for different use cases

If you encounter persistent issues not covered in this guide, check the source code or open an issue on the GitHub repository.