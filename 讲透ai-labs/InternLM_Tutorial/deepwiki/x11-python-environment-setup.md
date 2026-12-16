<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Tutorial · extra page Python Environment Setup · fetched 2026-11-19 -->

# Python Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L0/Python/ch6_python_intro.md](docs/L0/Python/ch6_python_intro.md)
- [docs/L0/Python/readme.md](docs/L0/Python/readme.md)
- [docs/L0/Python/task.md](docs/L0/Python/task.md)

</details>



This page provides a comprehensive guide to setting up Python environments for the InternLM Tutorial repository. We'll cover Conda virtual environments, package management with pip, and debugging Python code using VSCode. This foundational knowledge is essential for completing subsequent challenges in the InternLM Camp.

For Linux basics and InternStudio environment setup, see [Linux and InternStudio Environment](#2.1.2). For model hub access instructions, see [Model Hub Access](#2.1.4).

## 1. Conda Virtual Environment Management

Virtual environments are crucial for Python development, allowing you to isolate dependencies for different projects. Conda is a powerful package and environment manager that simplifies this process.

```mermaid
flowchart TD
    subgraph "Python Environment Management"
        CondaEnv["Conda Environment Management"]
        Pip["Package Management (pip)"]
        VSCode["VSCode Integration"]
        Debug["Python Debugging"]
    end

    CondaEnv --> |"create"| NewEnv["New Environment"]
    CondaEnv --> |"activate"| ActiveEnv["Active Environment"]
    CondaEnv --> |"list"| EnvList["Environment List"]
    CondaEnv --> |"remove"| RemoveEnv["Remove Environment"]
    
    Pip --> |"install"| Packages["Python Packages"]
    Pip --> |"install -r"| ReqFile["requirements.txt"]
    Pip --> |"install --target"| CustomDir["Custom Directory"]
    
    ActiveEnv --> Pip
    ActiveEnv --> VSCode
    
    VSCode --> Debug
    Debug --> Breakpoints["Breakpoints"]
    Debug --> StepExec["Step Execution"]
    Debug --> VarInspect["Variable Inspection"]
```

### 1.1 Creating New Environments

To create a new virtual environment with Conda, use the following command:

```
conda create --name myenv python=3.9
```

This creates an environment named `myenv` with Python 3.9. You'll be prompted to confirm the installation, which you can do by typing `y`.

### 1.2 Environment Management Commands

Here are the key commands for managing Conda environments:

| Command | Description |
|---------|-------------|
| `conda activate myenv` | Activate the environment named `myenv` |
| `conda deactivate` | Return to the base environment |
| `conda env list` | View all environments |
| `conda list` | List all packages in the current environment |
| `conda env remove myenv` | Delete the environment named `myenv` |

### 1.3 Installing to Specific Directories

To create an environment in a specific directory (useful for sharing environments):

```
conda create --prefix /root/envs/myenv python=3.9
```

To activate this environment:

```
conda activate /root/envs/myenv
```

This approach allows you to copy the entire environment folder to any machine with Conda installed, making it easy to share environments in local networks or across InternStudio development machines.

Sources: [docs/L0/Python/readme.md:26-69]()

## 2. Package Management with pip

Within Conda environments, pip is used for installing and managing Python packages. Always activate your target environment before using pip.

```mermaid
flowchart TD
    subgraph "Package Installation Workflow"
        ActivateEnv["1. Activate Environment: conda activate myenv"]
        InstallPkg["2. Install Package: pip install <package>"]
        ReqFile["3. Install Requirements: pip install -r requirements.txt"]
        CustomDir["4. Install to Custom Directory: pip install --target /path <package>"]
        ImportPkg["5. Import Package in Python"]
    end
    
    ActivateEnv --> InstallPkg
    ActivateEnv --> ReqFile
    ActivateEnv --> CustomDir
    
    InstallPkg --> ImportPkg
    ReqFile --> ImportPkg
    CustomDir --> SysPath["Add directory to sys.path"]
    SysPath --> ImportPkg
    
    subgraph "Package Installation Locations"
        CondaDir["Conda Environment Directory"]
        UserDir["User-specified Directory"]
    end
    
    InstallPkg --> CondaDir
    ReqFile --> CondaDir
    CustomDir --> UserDir
```

### 2.1 Basic Package Installation

To install packages using pip:

```
pip install <packagename>         # Install a single package
pip install pandas numpy          # Install multiple packages
pip install numpy==2.0            # Install specific version
pip install numpy>=1.19,<2.0      # Install within version range
```

### 2.2 Installing from Requirements Files

Many projects include a `requirements.txt` file listing all required packages:

```
pip install -r requirements.txt
```

### 2.3 Installing to Custom Directories

For shared environments with read-only restrictions, you can install packages to a custom directory:

```
mkdir -p /root/myenvs
pip install <packagename> --target /root/myenvs
```

To use packages installed in a custom directory, add the directory to Python's path in your script:

```python
import sys
your_directory = '/root/myenvs'
if your_directory not in sys.path:
    sys.path.append(your_directory)
# Now you can import packages from this directory
```

Sources: [docs/L0/Python/readme.md:71-134]()

## 3. VSCode Connection to InternStudio

Visual Studio Code (VSCode) provides a powerful environment for Python development with excellent debugging capabilities. You can connect VSCode to InternStudio development machines for remote coding.

### 3.1 Setting Up SSH Connection

1. Install the `Remote-SSH` extension in VSCode
2. Access the Remote Explorer tab
3. Add a new SSH connection using InternStudio's SSH command
4. Enter the SSH password when prompted
5. Choose Linux as the remote platform

After connecting, you should see the SSH connection status in the bottom-left corner of VSCode. Install the Python extension on the remote machine for debugging capabilities.

### 3.2 Selecting Python Interpreter

After creating a Python file, select the appropriate Python interpreter from the bottom-right corner of VSCode. This will display all available Python environments on the development machine.

### 3.3 Opening Terminals

You can open a terminal in VSCode using:
1. Click the terminal icon in the status bar
2. Use the keyboard shortcut Ctrl+` (backtick)

Sources: [docs/L0/Python/readme.md:136-237]()

## 4. Python Debugging with VSCode

Debugging is the process of finding and fixing bugs in your code. VSCode provides excellent tools for Python debugging.

```mermaid
flowchart TD
    subgraph "VSCode Debug Process"
        Configure["1. Configure Debugger"]
        Breakpoint["2. Set Breakpoints"]
        Launch["3. Start Debugging"]
        StepExec["4. Step Through Code"]
        Inspect["5. Inspect Variables"]
        Fix["6. Fix Code & Restart"]
    end
    
    Configure --> Breakpoint
    Breakpoint --> Launch
    Launch --> StepExec
    StepExec --> Inspect
    Inspect --> Fix
    Fix --> |"if needed"| Launch
    
    subgraph "Breakpoint Types"
        RegularBP["Regular Breakpoint"]
        ConditionalBP["Conditional Breakpoint"]
        HitCountBP["Hit Count Breakpoint"]
        LogPointBP["Log Point"]
    end
    
    Breakpoint --> RegularBP
    Breakpoint --> ConditionalBP
    Breakpoint --> HitCountBP
    Breakpoint --> LogPointBP
    
    subgraph "Debug Controls"
        Continue["Continue (F5)"]
        StepOver["Step Over (F10)"]
        StepInto["Step Into (F11)"]
        StepOut["Step Out (Shift+F11)"]
        Restart["Restart"]
        Stop["Stop"]
    end
    
    StepExec --> Continue
    StepExec --> StepOver
    StepExec --> StepInto
    StepExec --> StepOut
    StepExec --> Restart
    StepExec --> Stop
```

### 4.1 Debugging Single Python Files

To debug a Python file:

1. Install the Python extension in VSCode
2. Open your Python file
3. Click on the "Run and Debug" icon in the sidebar
4. Configure debugger for "Python File"
5. Set breakpoints by clicking in the gutter next to line numbers
6. Click the green arrow or press F5 to start debugging
7. When execution pauses at a breakpoint, examine variables in the "Variables" panel
8. Use the debug toolbar to step through code

The debug toolbar provides these controls:
- Continue: Resume execution until the next breakpoint
- Step Over: Execute current line without stepping into functions
- Step Into: Step into function calls
- Step Out: Complete the current function and return to the calling function
- Restart: Restart the debugging session
- Stop: End debugging

### 4.2 Types of Breakpoints

VSCode supports several types of breakpoints:

1. **Regular breakpoints**: Execution pauses unconditionally
2. **Conditional breakpoints**: Execution pauses only when a condition is true
3. **Hit count breakpoints**: Execution pauses after the breakpoint is hit a specified number of times
4. **Log points**: Logs a message to the console without pausing execution

To set a conditional breakpoint, right-click on a regular breakpoint and select the type of condition you want to apply.

### 4.3 Command-Line Debugging

For more complex debugging scenarios involving command-line arguments or multiple files:

1. Configure VSCode for remote debugging by creating a launch configuration
2. Install debugpy: `pip install debugpy`
3. Start the debug server from your terminal:
   ```
   python -m debugpy --listen 5678 --wait-for-client ./myscript.py
   ```
4. Connect VSCode to the debug server by selecting the "Remote Attach" configuration
5. Start debugging in VSCode

For persistent access to this functionality, create a bash alias for the debug command:
```
alias pyd='python -m debugpy --wait-for-client --listen 5678'
```

Then use:
```
pyd ./myscript.py
```

Sources: [docs/L0/Python/readme.md:239-549](), [docs/L0/Python/task.md:19-62]()

## 5. Calling InternLM API

To use the InternLM API in Python applications, you'll need to set up API authentication and integrate with the OpenAI Python SDK.

### 5.1 Getting an API Key

1. Visit the [InternLM API documentation](https://internlm.intern-ai.org.cn/api/document)
2. Log in and navigate to API tokens
3. Create a new API token
4. Save the token securely (it's only shown once)

### 5.2 Using the API

Use the OpenAI Python SDK to call the InternLM API:

```python
from openai import OpenAI
import os

def internlm_gen(prompt, client):
    response = client.chat.completions.create(
        model="internlm2.5-latest",
        messages=[
            {"role": "user", "content": prompt},
        ],
        stream=False
    )
    return response.choices[0].message.content

# Store API key in environment variable (recommended)
api_key = os.getenv('api_key')
client = OpenAI(base_url="https://internlm-chat.intern-ai.org.cn/puyu/api/v1/", api_key=api_key)

prompt = "Hello! Who are you?"
response = internlm_gen(prompt, client)
print(response)
```

To set the API key as an environment variable (recommended for security):
```
export api_key="your_api_token"
```

For permanent configuration, add this to your `~/.bashrc` file.

Sources: [docs/L0/Python/readme.md:550-629]()

## 6. Practical Tasks

To practice these skills, try completing these tasks:

1. Solve [LeetCode 383](https://leetcode.cn/problems/ransom-note/description/) and include your solution in a note
2. Debug a Python script that calls the InternLM API, focusing on identifying issues with the LLM's output format
3. (Optional) Install numpy to a custom directory (`/root/myenvs`) and successfully import it in a new Python file

Sources: [docs/L0/Python/task.md:1-66]()

## Summary

A properly configured Python environment is essential for developing with large language models. This guide covered:

1. Setting up and managing Conda virtual environments
2. Installing packages with pip, including to custom directories
3. Connecting VSCode to remote development machines
4. Debugging Python code with various techniques
5. Calling the InternLM API securely

With these foundations in place, you're now ready to tackle more advanced challenges in the InternLM Camp educational framework.

---

