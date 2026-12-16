<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/Open-AgentRL · page 2 Installation and Setup · fetched 2026-11-13 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [OSWorld-main/README.md](OSWorld-main/README.md)

</details>



This document provides a comprehensive guide to installing OSWorld and configuring the required components. Installation involves setting up Python dependencies, selecting and configuring a VM provider (VMware, VirtualBox, Docker, or AWS), and optionally configuring proxy and Google account credentials for specific tasks.

For detailed instructions on specific configuration aspects, see:
- Environment setup with mise and direnv: [Environment Setup](#2.1)
- VM provider-specific configuration: [VM Provider Configuration](#2.2)
- Network proxy configuration: [Proxy Configuration](#2.3)
- Google OAuth2.0 and Drive access: [Google Account Setup](#2.4)

## Installation Overview

OSWorld supports multiple deployment scenarios based on your infrastructure. The installation process varies depending on whether you are running on bare metal hardware, virtualized servers, or cloud infrastructure.

```mermaid
graph TB
    Start["Installation Start"]
    CheckInfra{"Infrastructure Type?"}
    
    Start --> CheckInfra
    
    CheckInfra -->|"Desktop/Laptop<br/>Bare Metal"| BareMetal["Bare Metal Installation"]
    CheckInfra -->|"Virtualized Server<br/>KVM Available"| Virtualized["Docker Installation"]
    CheckInfra -->|"Cloud/Large Scale"| Cloud["AWS Installation"]
    
    BareMetal --> CheckLicense{"VMware License?"}
    CheckLicense -->|"Yes"| VMware["Install VMware<br/>Workstation Pro"]
    CheckLicense -->|"No"| VBox["Install VirtualBox"]
    
    Virtualized --> CheckKVM{"KVM Support?"}
    CheckKVM -->|"egrep vmx/svm > 0"| DockerKVM["Docker + KVM"]
    CheckKVM -->|"No KVM"| DockerNoKVM["Docker (No KVM)"]
    
    Cloud --> AWS["AWS Host-Client<br/>Architecture"]
    
    VMware --> CommonSetup["Common Setup"]
    VBox --> CommonSetup
    DockerKVM --> CommonSetup
    DockerNoKVM --> CommonSetup
    AWS --> CommonSetup
    
    CommonSetup --> CloneRepo["git clone<br/>xlang-ai/OSWorld"]
    CloneRepo --> InstallDeps["pip install -r<br/>requirements.txt"]
    InstallDeps --> OptionalConfig["Optional Configuration"]
    
    OptionalConfig --> ProxySetup["Proxy Setup<br/>(if needed)"]
    OptionalConfig --> GoogleSetup["Google OAuth<br/>(if needed)"]
    
    ProxySetup --> Verify["Verification"]
    GoogleSetup --> Verify
    
    Verify --> QuickStart["Run quickstart.py"]
```

**Sources**: [OSWorld-main/README.md:42-104]()

## System Requirements

OSWorld has different hardware and software requirements depending on the chosen VM provider.

| Component | Bare Metal (VMware/VirtualBox) | Docker | AWS |
|-----------|-------------------------------|--------|-----|
| **Operating System** | Linux, macOS, Windows | Linux (Ubuntu recommended) | Ubuntu 22.04 LTS (Host) |
| **Python Version** | >= 3.10 | >= 3.10 | >= 3.10 |
| **RAM** | 8GB+ (16GB recommended) | 8GB+ (16GB recommended) | 8GB+ per client instance |
| **Disk Space** | 50GB+ for VMs | 50GB+ for images | Varies by AMI size |
| **CPU** | Multi-core recommended | KVM-capable CPU (vmx/svm) | As needed for parallelization |
| **VM Provider** | VMware Workstation Pro or VirtualBox | Docker Engine or Desktop | AWS EC2 with proper IAM roles |
| **Network** | Internet access | Internet access | VPC with proper security groups |

**Sources**: [OSWorld-main/README.md:42-104]()

## Basic Installation Steps

### Step 1: Clone Repository and Install Dependencies

The core installation process is identical across all provider types. Begin by cloning the repository and installing Python dependencies.

```bash
# Clone the repository
git clone https://github.com/xlang-ai/OSWorld
cd OSWorld

# Optional: Create a Conda environment
conda create -n osworld python=3.10
conda activate osworld

# Install required dependencies
pip install -r requirements.txt
```

Alternatively, you can install the package without benchmark tasks:

```bash
pip install desktop-env
```

The [requirements.txt:1-50]() file contains all necessary Python packages including the `desktop-env` package which provides the core DesktopEnv interface.

**Sources**: [OSWorld-main/README.md:47-66]()

### Step 2: Python Dependency Structure

The following diagram illustrates the key Python packages installed and their relationships to OSWorld components:

```mermaid
graph TB
    subgraph "requirements.txt"
        DesktopEnv["desktop-env<br/>(Core Package)"]
        Gym["gymnasium<br/>(RL Interface)"]
        Pillow["Pillow<br/>(Image Processing)"]
        Requests["requests<br/>(HTTP Client)"]
        Selenium["selenium<br/>(Browser Control)"]
        OpenAI["openai<br/>(LLM Integration)"]
    end
    
    subgraph "Core Modules"
        DesktopEnvPy["desktop_env.py<br/>DesktopEnv class"]
        Controllers["controllers/<br/>PythonController"]
        Actions["actions.py<br/>Action definitions"]
        Evaluators["evaluators/<br/>Metrics & Getters"]
    end
    
    subgraph "Agent Layer"
        MMAgents["mm_agents/<br/>Agent implementations"]
        RunScript["run.py, run_multienv.py<br/>Execution scripts"]
    end
    
    DesktopEnv --> DesktopEnvPy
    Gym --> DesktopEnvPy
    Pillow --> Controllers
    Requests --> Controllers
    Selenium --> Evaluators
    OpenAI --> MMAgents
    
    DesktopEnvPy --> Controllers
    DesktopEnvPy --> Actions
    DesktopEnvPy --> Evaluators
    
    MMAgents --> RunScript
    DesktopEnvPy --> RunScript
```

**Sources**: [OSWorld-main/README.md:47-66]()

### Step 3: VM Provider Installation

After installing Python dependencies, you must install and configure a VM provider. The specific provider depends on your infrastructure:

#### VMware Workstation Pro (Bare Metal)

For desktop or laptop systems, VMware Workstation Pro is the recommended provider. On Apple Silicon, use VMware Fusion instead.

```bash
# Verify VMware installation
vmrun -T ws list
```

If the command executes successfully, VMware is properly configured. The `vmrun` command-line tool is used by the [desktop_env/providers/vmware/provider.py:1-200]() module to manage virtual machines.

**Installation Guide**: See [desktop_env/providers/vmware/INSTALL_VMWARE.md:1-100]() for detailed VMware installation instructions.

**Sources**: [OSWorld-main/README.md:68-75]()

#### VirtualBox (Alternative Bare Metal)

VirtualBox is supported as a free alternative to VMware, though some features like parallelism may be limited.

```bash
# Verify VirtualBox installation
VBoxManage --version
```

The [desktop_env/providers/virtualbox/provider.py:1-200]() module uses the `VBoxManage` CLI tool for VM management.

**Sources**: [OSWorld-main/README.md:73-75]()

#### Docker (Virtualized Servers)

For non-bare-metal servers or environments where VMware/VirtualBox are not suitable, Docker is recommended.

```bash
# Check KVM support (Linux only)
egrep -c '(vmx|svm)' /proc/cpuinfo
# If return value > 0, KVM is supported
```

Docker requires additional configuration when initializing `DesktopEnv`:
- Set `provider_name` parameter to `"docker"`
- Set `os_type` parameter to `"Ubuntu"` or `"Windows"`

**Important**: If experiments are interrupted abnormally, residual containers may remain. Clean them up with:
```bash
docker stop $(docker ps -q) && docker rm $(docker ps -a -q)
```

**Sources**: [OSWorld-main/README.md:77-96]()

#### AWS (Cloud Infrastructure)

AWS provides a Host-Client architecture for large-scale parallel evaluation, capable of completing 369 tasks in under one hour.

For AWS setup, refer to the comprehensive guides:
- [PUBLIC_EVALUATION_GUIDELINE.md:1-500]() for end-to-end setup
- [desktop_env/providers/aws/AWS_GUIDELINE.md:1-300]() for AWS-specific configuration

**Sources**: [OSWorld-main/README.md:98-101]()

## Post-Installation Verification

After installing dependencies and a VM provider, verify the installation using the quickstart script:

```mermaid
sequenceDiagram
    participant User
    participant QuickStart["quickstart.py"]
    participant DesktopEnv["DesktopEnv"]
    participant Provider["VM Provider<br/>(vmware/docker/aws)"]
    participant VM["Virtual Machine"]
    
    User->>QuickStart: "python quickstart.py<br/>--provider_name vmware"
    QuickStart->>DesktopEnv: "Initialize DesktopEnv<br/>(path_to_vm, provider_name)"
    DesktopEnv->>Provider: "start_vm()"
    Provider->>VM: "Power on VM"
    VM-->>Provider: "VM ready"
    Provider-->>DesktopEnv: "VM started"
    
    DesktopEnv->>DesktopEnv: "reset()"
    DesktopEnv->>VM: "Revert to snapshot"
    VM-->>DesktopEnv: "Snapshot restored"
    
    QuickStart->>DesktopEnv: "step(RIGHT_CLICK action)"
    DesktopEnv->>VM: "Execute right-click<br/>via PythonController"
    VM-->>DesktopEnv: "Action executed"
    DesktopEnv-->>QuickStart: "Observation returned"
    
    QuickStart->>QuickStart: "Verify success"
    QuickStart-->>User: "Installation verified ✓"
```

Run the quickstart script:

```bash
# Basic usage with default settings
python quickstart.py

# Customize provider and VM path
python quickstart.py --provider_name vmware --path_to_vm "path/to/your/vm.vmx"

# Docker example
python quickstart.py --provider_name docker --os_type Ubuntu
```

Successful execution indicates:
1. Environment creation succeeded
2. VM setup completed
3. Action execution works correctly
4. Observation capture is functional

You should observe a right-click action executed on the screen, confirming the installation is ready for use.

**Sources**: [OSWorld-main/README.md:106-117]()

## Optional Configurations

Several optional configurations may be required depending on which benchmark tasks you plan to run:

### Network Proxy Configuration

Some tasks require proxy configuration to access external services or avoid bot detection. This is particularly important if you are behind network restrictions or want to use residential IP addresses.

**Configuration Guide**: See [Proxy Configuration](#2.3) for detailed proxy setup instructions.

**Sources**: [OSWorld-main/README.md:198-201]()

### Google Account and OAuth2.0 Setup

Tasks involving Google Drive, Google Docs, or other Google services require OAuth2.0 credentials and properly configured Google accounts.

**Configuration Guide**: See [Google Account Setup](#2.4) for OAuth2.0 credential generation and account configuration.

**Sources**: [OSWorld-main/README.md:194-196]()

### VM Credentials

Default VM credentials vary by provider:

| Provider | Username | Password |
|----------|----------|----------|
| `vmware` | `user` | `password` |
| `virtualbox` | `user` | `password` |
| `docker` | `user` | `password` |
| `aws` | `user` | `osworld-public-evaluation` |

AWS uses a stronger default password to prevent attacks on cloud instances. When running experiments, pass the password via the `client_password` parameter to `DesktopEnv` and agent initialization.

**Important**: Some features like proxy setup require sudo privileges, which need the client VM password. Some OSWorld tasks also require agents to use sudo privileges for task completion.

**Sources**: [OSWorld-main/README.md:188-192]()

## File Path Reference Map

The following diagram maps installation-related concepts to actual file paths in the codebase:

```mermaid
graph TB
    subgraph "Installation Scripts"
        QuickStartPy["quickstart.py<br/>Verification script"]
        RunPy["run.py<br/>Single-env execution"]
        RunMultiPy["run_multienv.py<br/>Parallel execution"]
    end
    
    subgraph "Configuration Files"
        RequirementsTxt["requirements.txt<br/>Python dependencies"]
        MiseToml[".mise.toml<br/>Environment management"]
        Envrc[".envrc<br/>direnv configuration"]
    end
    
    subgraph "Core Environment"
        DesktopEnvPy["desktop_env/desktop_env.py<br/>DesktopEnv class"]
        ProvidersInit["desktop_env/providers/__init__.py<br/>Provider registry"]
    end
    
    subgraph "Provider Implementations"
        VMwareProvider["desktop_env/providers/vmware/provider.py<br/>VMwareProvider class"]
        VBoxProvider["desktop_env/providers/virtualbox/provider.py<br/>VirtualBoxProvider class"]
        DockerProvider["desktop_env/providers/docker/provider.py<br/>DockerProvider class"]
        AWSProvider["desktop_env/providers/aws/provider.py<br/>AWSProvider class"]
    end
    
    subgraph "Setup Documentation"
        ReadmeMd["README.md<br/>Main installation guide"]
        InstallVMware["desktop_env/providers/vmware/INSTALL_VMWARE.md<br/>VMware setup"]
        AWSGuide["desktop_env/providers/aws/AWS_GUIDELINE.md<br/>AWS configuration"]
        ProxyGuide["PROXY_GUIDELINE.md<br/>Proxy setup"]
        AccountGuide["ACCOUNT_GUIDELINE.md<br/>Google OAuth setup"]
    end
    
    RequirementsTxt --> DesktopEnvPy
    MiseToml --> QuickStartPy
    Envrc --> QuickStartPy
    
    DesktopEnvPy --> ProvidersInit
    ProvidersInit --> VMwareProvider
    ProvidersInit --> VBoxProvider
    ProvidersInit --> DockerProvider
    ProvidersInit --> AWSProvider
    
    QuickStartPy --> DesktopEnvPy
    RunPy --> DesktopEnvPy
    RunMultiPy --> DesktopEnvPy
    
    ReadmeMd -.->|"Documents"| QuickStartPy
    InstallVMware -.->|"Documents"| VMwareProvider
    AWSGuide -.->|"Documents"| AWSProvider
    ProxyGuide -.->|"Documents"| DesktopEnvPy
    AccountGuide -.->|"Documents"| DesktopEnvPy
```

**Sources**: [OSWorld-main/README.md:1-231](), [CONTRIBUTING.md:1-90]()

## Next Steps

After completing the installation:

1. **Run Verification**: Execute `quickstart.py` to ensure everything is working
2. **Configure VM Provider**: See [VM Provider Configuration](#2.2) for provider-specific settings
3. **Optional Setup**: Configure [Proxy](#2.3) and [Google accounts](#2.4) if needed
4. **Run First Task**: Follow the examples in the Quick Start guide to execute your first OSWorld task

For development workflow and environment management tools (mise, direnv, pre-commit), see [Environment Setup](#2.1).

**Sources**: [OSWorld-main/README.md:106-231]()

---

