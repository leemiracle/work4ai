<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/Tutorial · extra page Linux and InternStudio Environment · fetched 2026-11-19 -->

# Linux and InternStudio Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/L0/linux/readme.md](docs/L0/linux/readme.md)
- [docs/L0/linux/task.md](docs/L0/linux/task.md)

</details>



This document provides a technical guide to working with Linux in the InternStudio environment, including SSH connections, port mapping, and essential command-line operations. These foundational skills enable effective development when working with large language models in the InternLM ecosystem. For Python environment setup and package management, see [Python Environment Setup](#2.1.3).

## 1. InternStudio Platform Overview

InternStudio is a cloud computing platform designed specifically for AI model development. It provides development machines with pre-configured GPU resources, persistent storage, and multiple interface options.

```mermaid
graph TD
    User["User"] --> UI["InternStudio Web UI"]
    UI --> DevMachine["Development Machine"]
    UI --> CloudDisk["Cloud Storage"]
    DevMachine --> Docker["Docker Container"]
    Docker --> GPU["GPU Resources"]
    Docker --> Libs["Pre-installed Libraries"]
    CloudDisk --> PersistentStorage["/root Directory\n(Persistent Storage)"]
    DevMachine --> Interfaces["Interface Modes"]
    Interfaces --> JupyterLab["JupyterLab"]
    Interfaces --> Terminal["Terminal"]
    Interfaces --> VSCode["Web VSCode"]
```

### 1.1 Creating a Development Machine

To create a development machine:

1. Log in to the InternStudio platform (https://studio.intern-ai.org.cn/)
2. Click "Create Development Machine"
3. Select "Personal Development Machine"
4. Provide a name (e.g., "test")
5. Select CUDA version (e.g., 12.2)
6. Choose resource configuration (e.g., 10%)
7. Set duration as needed

### 1.2 Development Machine Interface Modes

The platform offers three primary interfaces:

1. **JupyterLab**: Interactive programming environment with integrated terminal
2. **Terminal**: Lightweight command-line interface
3. **VSCode**: Web-based code editor with development tools

Only the `/root` directory provides persistent storage. Files stored elsewhere will be lost when the machine restarts.

Sources: [docs/L0/linux/readme.md:8-65]()

## 2. SSH Remote Connections

SSH (Secure Shell) enables secure remote connections to the development machine through encryption and authentication.

```mermaid
sequenceDiagram
    participant LocalMachine as "Local Machine"
    participant SSHServer as "SSH Server"
    participant DevContainer as "Development Container"
    
    LocalMachine->>SSHServer: Connect to port (e.g., 37367)
    SSHServer->>LocalMachine: Request authentication
    LocalMachine->>SSHServer: Provide password or SSH key
    SSHServer->>LocalMachine: Authentication successful
    SSHServer->>DevContainer: Establish session
    LocalMachine->>DevContainer: Secure shell session established
```

### 2.1 Password-Based Connection

1. Find your SSH connection details on the development machine page
2. Copy the login command (e.g., `ssh -p 37367 root@ssh.intern-ai.org.cn`)
3. Open a terminal on your local machine and paste the command
4. Enter the provided password when prompted

### 2.2 SSH Key-Based Connection (Passwordless)

For more convenient access without repeatedly entering passwords:

1. Generate an SSH key pair:
   ```
   ssh-keygen -t rsa
   ```
2. View your public key:
   ```
   # Windows PowerShell
   Get-Content ~/.ssh/id_rsa.pub
   
   # Linux/Mac
   cat ~/.ssh/id_rsa.pub
   ```
3. Add your public key to InternStudio:
   - Navigate to SSH Key configuration in InternStudio
   - Click "Add SSH Public Key"
   - Paste your public key
   - The name will be automatically detected
   - Click "Add Now"

### 2.3 VSCode Remote SSH Connection

For a more integrated development experience:

1. Install the "Remote - SSH" extension in VSCode
2. Click the Remote Explorer icon in the sidebar
3. Add a new SSH connection with your login command
4. Connect to the development machine
5. Choose your workspace folder (typically `/root`)

Sources: [docs/L0/linux/readme.md:65-235]()

## 3. Port Mapping

Port mapping allows you to access services running on the development machine from your local browser, which is essential for web applications and UIs.

```mermaid
graph TD
    SSHCommand["SSH Port Mapping Command"] --> CmdParts["Command Components"]
    
    CmdParts --> SSHBase["ssh -p PORT root@ssh.intern-ai.org.cn"]
    CmdParts --> Flags["-CNg"]
    CmdParts --> Mapping["-L LOCAL_PORT:127.0.0.1:REMOTE_PORT"]
    CmdParts --> Options["-o StrictHostKeyChecking=no"]
    
    Mapping --> LocalPort["Local Port: 7860"]
    Mapping --> RemoteAddr["Remote Address: 127.0.0.1"]
    Mapping --> RemotePort["Remote Port: 7860"]
    
    WebApp["Web Application\n(Gradio, Streamlit, etc.)"] --> RemotePort
    LocalPort --> Browser["Local Browser Access"]
```

### 3.1 SSH Port Mapping Command

The standard format for port mapping:

```
ssh -p 37367 root@ssh.intern-ai.org.cn -CNg -L 7860:127.0.0.1:7860 -o StrictHostKeyChecking=no
```

Parameter explanation:
- `-p 37367`: SSH port number (specific to your development machine)
- `root@ssh.intern-ai.org.cn`: Username and hostname
- `-CNg`: Enables compression (`C`), prevents executing remote commands (`N`), and allows remote hosts to connect (`g`)
- `-L 7860:127.0.0.1:7860`: Maps local port 7860 to remote port 7860
- `-o StrictHostKeyChecking=no`: Disables strict host key checking

### 3.2 VSCode Port Forwarding

VSCode simplifies port mapping when connected via SSH:

1. Open a terminal in VSCode (Ctrl+Shift+~)
2. View the "PORTS" tab in the terminal panel
3. Running services that open ports will be automatically detected
4. Access forwarded ports from your local browser

### 3.3 Port Mapping Example

Example using a simple Gradio application:

1. Create a file named `hello_world.py`:
   ```python
   import gradio as gr
   
   with gr.Blocks() as demo:
       gr.Markdown("# Hello World from InternStudio!")
       
   demo.launch()
   ```

2. Install Gradio: `pip install gradio==4.29.0`
3. Run: `python hello_world.py`
4. Set up port mapping with the SSH command above
5. Access `http://127.0.0.1:7860` in your local browser

Sources: [docs/L0/linux/readme.md:235-370]()

## 4. Essential Linux Commands

Effective use of Linux commands is crucial for development on InternStudio.

```mermaid
graph LR
    LinuxCommands["Linux Commands"] --> FileOps["File Operations"]
    LinuxCommands --> ProcessMgmt["Process Management"]
    LinuxCommands --> Tools["Development Tools"]
    
    FileOps --> Create["touch/mkdir"]
    FileOps --> Navigate["cd/pwd/ls"]
    FileOps --> Modify["cp/mv/ln/rm"]
    FileOps --> View["cat/less/vim"]
    
    ProcessMgmt --> Monitor["ps/top/nvidia-smi"]
    ProcessMgmt --> Control["kill/bg/fg"]
    
    Tools --> TMUX["tmux"]
    Tools --> Grep["grep/find"]
    Tools --> Sed["sed"]
```

### 4.1 File Management Commands

| Command | Purpose | Common Usage |
|---------|---------|-------------|
| `touch` | Create empty files | `touch file.py` |
| `mkdir` | Create directories | `mkdir -p dir1/dir2` |
| `cd` | Change directory | `cd ~` (home), `cd ..` (parent) |
| `pwd` | Print working directory | `pwd` |
| `ls` | List directory contents | `ls -la` (all files with details) |
| `cat` | Display file contents | `cat file.txt` |
| `vim` | Text editor | `vim file.py` |
| `cp` | Copy files/directories | `cp -r source/ dest/` |
| `ln` | Create links | `ln -s /path/to/model model_link` |
| `mv` | Move or rename files | `mv old.txt new.txt` |
| `rm` | Remove files | `rm -rf directory/` |
| `find` | Search for files | `find . -name "*.py"` |

For large model files, use symbolic links instead of copying to save disk space:
```bash
ln -s /share/models/internlm-chat-7b /root/models/internlm-chat-7b
```

### 4.2 Process Management

| Command | Purpose | Example |
|---------|---------|---------|
| `ps` | View running processes | `ps aux | grep python` |
| `top` | Dynamic process monitor | `top` |
| `nvidia-smi` | Monitor GPU usage | `nvidia-smi -l 1` (update every second) |
| `kill` | Terminate processes | `kill -9 PID` (force kill) |

The `nvidia-smi` command is particularly important for monitoring GPU resources during model training and inference:

```
nvidia-smi
```

### 4.3 TMUX (Terminal Multiplexer)

TMUX allows you to run processes that continue even if your SSH connection drops, which is crucial for long-running tasks like model fine-tuning.

Installation:
```bash
apt install tmux
```

Basic TMUX commands:
- Start a session: `tmux`
- Detach session: `Ctrl+b` then `d`
- List sessions: `tmux ls`
- Reattach session: `tmux attach -t 0` (where 0 is session number)

Sources: [docs/L0/linux/readme.md:370-676]()

## 5. Challenge Tasks

The Linux and InternStudio environment challenge includes the following tasks:

| Task | Description | Estimated Time |
|------|-------------|----------------|
| Main task | Complete SSH connection and port mapping to run `hello_world.py` | 10 min |
| Optional task 1 | Practice Linux basic commands on the development machine | 10 min |
| Optional task 2 | Use VSCode for remote connection and create a conda environment | 10 min |

To complete the main task, you'll need to:
1. Create a development machine in InternStudio
2. Establish SSH connection to the machine
3. Set up port mapping to run a web application
4. Capture screenshots of your completed tasks

Sources: [docs/L0/linux/task.md:1-16]()

## 6. Common Issues and Troubleshooting

### 6.1 Resetting a Development Machine Environment

If your development environment becomes corrupted:

1. SSH into the development machine (don't use the web interface)
2. Execute `rm -rf /root` (WARNING: This deletes all your data)
3. Restart the development machine
4. Run `ln -s /share /root/share`

This will restore the default environment, but you'll lose all data in `/root`.

### 6.2 Web UI Loading Issues

If web UIs don't load completely when running through InternStudio's built-in interfaces, use SSH port mapping as described in section 3 to access them from your local browser.

Sources: [docs/L0/linux/readme.md:1070-1080]()

## Summary

This document has covered the essential aspects of working with Linux in the InternStudio environment:

1. Creating and configuring development machines in InternStudio
2. Establishing secure SSH connections
3. Setting up port mapping for web services
4. Using essential Linux commands for file and process management
5. Completing the challenge tasks

These foundational skills are necessary for the subsequent tutorials in the InternLM Training Camp, where you'll work with large language models and their applications.

---

