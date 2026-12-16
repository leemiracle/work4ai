<!-- source: DeepWiki mcp.deepwiki.com · repo containernet/containernet · page 3 Installation · fetched 2026-11-22 -->

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS](CONTRIBUTORS)
- [INSTALL](INSTALL)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [ansible/install.yml](ansible/install.yml)
- [ansible/install_vagrant.yml](ansible/install_vagrant.yml)
- [examples/bind.py](examples/bind.py)
- [mnexec.c](mnexec.c)
- [util/install.sh](util/install.sh)
- [util/versioncheck.py](util/versioncheck.py)
- [util/vm/build.py](util/vm/build.py)
- [util/vm/install-mininet-vm.sh](util/vm/install-mininet-vm.sh)

</details>



This page provides a comprehensive guide for installing Containernet, an extension of Mininet that allows Docker containers to be used as hosts in network emulations. Containernet offers two primary installation methods: bare-metal installation directly on a host system, and a nested Docker deployment option.

## Installation Methods Overview

```mermaid
flowchart TD
    subgraph "Installation Methods"
        BM["Bare-metal Installation"]
        DD["Docker Deployment"]
    end
    
    subgraph "Bare-metal Process"
        A1["Install Ansible"]
        A2["Clone Repository"]
        A3["Run Ansible Playbook"]
        A4["Install in Virtual Env"]
        A1 --> A2 --> A3 --> A4
    end
    
    subgraph "Docker Process"
        D1["Pull Pre-built Image"]
        D2["Build Image Locally"]
        D3["Run Container"]
        D1 --> D3
        D2 --> D3
    end
    
    BM --> A1
    DD --> D1
    DD --> D2
```

Sources: [README.md:25-95]()

## System Requirements

Before installing Containernet, ensure your system meets the following requirements:

| Requirement | Specification |
|-------------|---------------|
| Operating System | Ubuntu 22.04 LTS or newer |
| Python | Python 3 |
| Disk Space | At least 2GB free space |
| RAM | At least 2GB recommended |
| Additional | Docker CE must be installed for container functionality |

Sources: [README.md:31-32]()

## Bare-metal Installation

The bare-metal installation provides the most flexibility and full feature support, including container resource limitations. This method involves installing Containernet directly on your Ubuntu host.

### Step 1: Install Ansible

First, install Ansible which is required to run the installation playbook:

```bash
sudo apt-get install ansible
```

Sources: [README.md:35-37]()

### Step 2: Clone the Repository

Clone the Containernet repository from GitHub:

```bash
git clone https://github.com/containernet/containernet.git
```

Sources: [README.md:39-43]()

### Step 3: Run the Ansible Playbook

The Ansible playbook automates the installation of dependencies:

```bash
sudo ansible-playbook -i "localhost," -c local containernet/ansible/install.yml
```

This playbook performs several key tasks:

```mermaid
flowchart TD
    A["Begin Ansible Playbook"] --> B["Update APT Cache"]
    B --> C["Install Basic Packages"]
    C --> D["Check Docker Installation"]
    D --> E{Docker Installed?}
    E -->|No| F["Install Docker CE"]
    E -->|Yes| G["Skip Docker Installation"]
    F --> H["Install Mininet Dependencies"]
    G --> H
    H --> I["Install Containernet Binaries"]
    I --> J["Pull Docker Image for Examples"]
    J --> K["Complete Installation"]
```

Sources: [ansible/install.yml:1-66](), [util/install.sh:162-199]()

### Step 4: Install Containernet in a Virtual Environment

Starting from Ubuntu 24.04, Containernet must be installed inside a virtual environment due to setuptools limitations:

```bash
python3 -m venv venv
source venv/bin/activate
# If you want to install containernet in "edit" mode
pip install -e . --no-binary :all:
# If you want to install containernet in "normal" mode
pip install .
```

Sources: [README.md:51-60]()

## Docker-based Installation (Nested Container Deployment)

This method runs Containernet within a privileged Docker container. It's simpler to set up but has some limitations.

> **Important Note**: Container resource limitations (e.g., CPU share limits) are not supported in the nested container deployment. Use bare-metal installations if you need these features.

Sources: [README.md:66-69]()

### Option 1: Pull Pre-built Image

The simplest approach is to pull the pre-built image from Docker Hub:

```bash
docker pull containernet/containernet
```

Sources: [README.md:77-80]()

### Option 2: Build Image Locally

Alternatively, you can build the Docker image locally:

```bash
docker build -t containernet/containernet .
```

Sources: [README.md:72-74]()

### Running the Containernet Container

To run the default containernet example:

```bash
docker run --name containernet -it --rm --privileged --pid='host' --net='host' -v /var/run/docker.sock:/var/run/docker.sock containernet/containernet
```

For an interactive container with a shell:

```bash
docker run --name containernet -it --rm --privileged --pid='host' --net='host' -v /var/run/docker.sock:/var/run/docker.sock containernet/containernet /bin/bash
```

Sources: [README.md:82-92]()

If the container takes a long time to create controllers, try adding `--ulimit nofile=524288:524288` to the docker command. This addresses issues with file descriptor handling in mnexec.

Sources: [README.md:94-95](), [mnexec.c:108-110]()

## How the Installation Works

Let's examine the key components that are installed during the process:

```mermaid
graph TD
    subgraph "Containernet Installation Structure"
        CN["Containernet Core"]
        MD["Mininet Dependencies"]
        OVS["Open vSwitch"]
        DC["Docker CE"]
        PY["Python Libraries"]
        
        CN --> MD
        CN --> DC
        CN --> OVS
        CN --> PY
    end
    
    subgraph "Installation Scripts"
        AP["ansible/install.yml"]
        IS["util/install.sh"]
        MF["Makefile"]
        
        AP --> IS
        AP --> MF
    end
    
    subgraph "Key Components Installed"
        MNEXEC["mnexec utility"]
        TCPKG["Traffic Control Tools"]
        NETUTIL["Network Utilities"]
        DPKG["Docker Python Package"]
        
        MD --> MNEXEC
        MD --> TCPKG
        MD --> NETUTIL
        PY --> DPKG
    end
```

Sources: [util/install.sh:162-199](), [Makefile:52-62](), [ansible/install.yml:1-66]()

### Installation Script Functionality

The `install.sh` script handles the installation of Mininet/Containernet dependencies. It performs the following tasks:

1. Detects the Linux distribution and sets up appropriate package managers
2. Installs basic dependencies (gcc, make, socat, Python packages, etc.)
3. Installs Open vSwitch for network virtualization
4. Configures system settings for network emulation
5. Installs additional components if requested

Sources: [util/install.sh:36-75](), [util/install.sh:162-199]()

The Ansible playbook automates this process and also:
1. Updates APT package cache
2. Installs required packages
3. Sets up Docker CE if not already installed
4. Runs the `install.sh` script
5. Installs Containernet binaries
6. Downloads the Ubuntu Docker image for examples

Sources: [ansible/install.yml:1-66]()

## Troubleshooting Installation Issues

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Permission denied errors | Ensure you're using sudo for the appropriate commands |
| Docker socket access problems | Check if your user has access to the Docker socket or use sudo |
| "Error: terminal 'serial' not found" | This is usually fixed automatically by the installation process removing serial console |
| Python setuptools conflicts | Use a virtual environment as recommended (for Ubuntu 22.04+) |
| Docker networking issues in nested deployment | Ensure you're running with `--privileged --pid='host' --net='host'` flags |
| Slow controller creation | Add `--ulimit nofile=524288:524288` to the Docker run command |

### File Descriptor Handling

If you encounter issues with file descriptor handling, it's usually related to the mnexec utility which attempts to close all possible open file descriptors:

Sources: [mnexec.c:108-110](), [README.md:94-95]()

## Using Containernet After Installation

After installation, you can verify the installation by running a basic example:

```bash
sudo python3 examples/containernet_example.py
```

For Ubuntu 24.04 with a virtual environment installation:
```bash
sudo -E env PATH=$PATH python3 examples/containernet_example.py
```

Sources: [README.md:104-111]()

For more information on creating and using networks with Containernet, see [Basic Usage](#4).

## VM-based Installation (Alternative)

While not a primary installation method, Containernet can also be installed in a virtual machine using the VM creation scripts from the original Mininet project. This process creates a fully configured Ubuntu VM with Containernet pre-installed.

Sources: [util/vm/build.py:1-49](), [util/vm/install-mininet-vm.sh:1-50]()

---

