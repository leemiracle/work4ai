<!-- source: DeepWiki mcp.deepwiki.com · repo Gen-Verse/Open-AgentRL · page 6 VM Providers · fetched 2026-11-13 -->

# VM Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OSWorld-main/README.md](OSWorld-main/README.md)

</details>



## Purpose and Scope

This document describes the VM provider system in OSWorld, which abstracts virtualization platform management to enable desktop environment control across different infrastructure types. VM providers handle the lifecycle of virtual machine instances including creation, snapshot management, network configuration, and cleanup operations.

For detailed configuration instructions for specific providers, see:
- VMware Workstation Pro: [6.1](#6.1)
- VirtualBox: [6.2](#6.2)
- Docker with KVM: [6.3](#6.3)
- AWS Host-Client Architecture: [6.4](#6.4)

For information about how VM providers integrate with the broader DesktopEnv system, see [System Architecture](#1.2).

---

## Provider Architecture

The VM provider system implements a plugin architecture where each provider offers a uniform interface for managing virtual machines across different virtualization technologies. The `DesktopEnv` class interacts with providers through a consistent API, allowing seamless switching between VMware, VirtualBox, Docker, and AWS without changing agent code.

### Provider Integration with DesktopEnv

```mermaid
graph TB
    DesktopEnv["DesktopEnv<br/>(desktop_env.py)"]
    ProviderFactory["Provider Selection Logic<br/>Based on provider_name parameter"]
    
    subgraph "Provider Implementations"
        VMwareProvider["VMware Provider<br/>providers/vmware/"]
        VBoxProvider["VirtualBox Provider<br/>providers/virtualbox/"]
        DockerProvider["Docker Provider<br/>providers/docker/"]
        AWSProvider["AWS Provider<br/>providers/aws/"]
    end
    
    subgraph "Common Provider Operations"
        StartVM["start_vm()"]
        StopVM["stop_vm()"]
        RevertSnapshot["revert_to_snapshot()"]
        GetVMState["get_vm_status()"]
        ConfigureNetwork["configure_network()"]
    end
    
    subgraph "VM Instance Services"
        HTTPServer["HTTP Server :5000<br/>Command Execution"]
        VNCServer["VNC Server :5910<br/>Display Access"]
        ChromeDebug["Chrome CDP :9222<br/>Browser Control"]
    end
    
    DesktopEnv -->|"Initializes with<br/>provider_name"| ProviderFactory
    
    ProviderFactory -->|"provider_name='vmware'"| VMwareProvider
    ProviderFactory -->|"provider_name='virtualbox'"| VBoxProvider
    ProviderFactory -->|"provider_name='docker'"| DockerProvider
    ProviderFactory -->|"provider_name='aws'"| AWSProvider
    
    VMwareProvider -->|Implements| StartVM
    VBoxProvider -->|Implements| StartVM
    DockerProvider -->|Implements| StartVM
    AWSProvider -->|Implements| StartVM
    
    VMwareProvider -->|Implements| StopVM
    VBoxProvider -->|Implements| StopVM
    DockerProvider -->|Implements| StopVM
    AWSProvider -->|Implements| StopVM
    
    VMwareProvider -->|Implements| RevertSnapshot
    VBoxProvider -->|Implements| RevertSnapshot
    DockerProvider -->|Implements| RevertSnapshot
    AWSProvider -->|Implements| RevertSnapshot
    
    StartVM -->|Launches| HTTPServer
    StartVM -->|Launches| VNCServer
    StartVM -->|Launches| ChromeDebug
```

**Sources**: 
- [OSWorld-main/README.md:43-103]()
- [OSWorld-main/desktop_env/desktop_env.py]()

---

## Provider Selection Decision Tree

OSWorld supports multiple VM providers to accommodate different deployment scenarios. The choice of provider depends on infrastructure capabilities, performance requirements, and scale of evaluation.

```mermaid
graph TB
    Start["Select VM Provider"]
    
    InfraCheck{"Infrastructure Type?"}
    Start --> InfraCheck
    
    BareMetal["Bare Metal<br/>(Desktop/Laptop)"]
    Virtualized["Virtualized Server<br/>(Cloud VM)"]
    CloudScale["Large-Scale Cloud<br/>(Parallel Evaluation)"]
    
    InfraCheck -->|"Physical machine"| BareMetal
    InfraCheck -->|"VM/Container host"| Virtualized
    InfraCheck -->|"AWS infrastructure"| CloudScale
    
    LicenseCheck{"VMware License?"}
    BareMetal --> LicenseCheck
    
    VMware["Use VMware<br/>Workstation Pro<br/>or Fusion"]
    VBox["Use VirtualBox"]
    
    LicenseCheck -->|"Yes"| VMware
    LicenseCheck -->|"No"| VBox
    
    KVMCheck{"KVM Support?<br/>egrep -c vmx|svm<br/>/proc/cpuinfo > 0"}
    Virtualized --> KVMCheck
    
    DockerKVM["Use Docker<br/>with KVM"]
    DockerNoKVM["Use Docker<br/>without KVM<br/>(slower)"]
    
    KVMCheck -->|"Yes"| DockerKVM
    KVMCheck -->|"No"| DockerNoKVM
    
    AWS["Use AWS<br/>Host-Client<br/>Architecture"]
    CloudScale --> AWS
    
    VMware -->|"Configure"| VMwareConfig["vmrun CLI<br/>path_to_vm parameter"]
    VBox -->|"Configure"| VBoxConfig["VBoxManage CLI<br/>path_to_vm parameter"]
    DockerKVM -->|"Configure"| DockerConfig["Docker image<br/>os_type parameter"]
    DockerNoKVM -->|"Configure"| DockerConfig
    AWS -->|"Configure"| AWSConfig["AWS credentials<br/>AMI configuration"]
```

**Sources**:
- [OSWorld-main/README.md:43-103]()

---

## Provider Comparison

The following table summarizes the key characteristics and use cases for each provider:

| Feature | VMware | VirtualBox | Docker + KVM | Docker (No KVM) | AWS |
|---------|---------|------------|--------------|-----------------|-----|
| **Platform** | Bare metal | Bare metal | Virtualized server | Any server | Cloud |
| **License** | Commercial | Open source | Open source | Open source | Pay-per-use |
| **Performance** | Excellent | Good | Good | Limited | Excellent |
| **Setup Complexity** | Medium | Low | Medium | Low | High |
| **Parallel Execution** | Limited | Limited | Good | Good | Excellent |
| **Snapshot Support** | Full | Full | Container-based | Container-based | AMI-based |
| **GUI Access** | Native | Native | VNC | VNC | VNC |
| **Apple Silicon Support** | VMware Fusion | Limited | No | No | N/A |
| **Best For** | Development | Testing | CI/CD | Experimentation | Large-scale evaluation |
| **Provider Name** | `vmware` | `virtualbox` | `docker` | `docker` | `aws` |

**Sources**:
- [OSWorld-main/README.md:43-103]()

---

## Common Provider Interface

All VM providers implement a consistent interface that enables the `DesktopEnv` to manage virtual machines uniformly. While implementation details vary by provider, the following operations are standardized:

### Core Provider Methods

```mermaid
classDiagram
    class BaseProvider {
        +initialize(config)
        +start_vm()
        +stop_vm()
        +revert_to_snapshot(snapshot_name)
        +get_vm_status()
        +get_vm_ip()
        +configure_network()
        +cleanup()
    }
    
    class VMwareProvider {
        +vmrun_path: str
        +vm_path: str
        +execute_vmrun_command()
    }
    
    class VirtualBoxProvider {
        +vboxmanage_path: str
        +vm_name: str
        +execute_vboxmanage_command()
    }
    
    class DockerProvider {
        +container_id: str
        +image_name: str
        +kvm_enabled: bool
        +execute_docker_command()
    }
    
    class AWSProvider {
        +instance_id: str
        +ami_id: str
        +region: str
        +execute_aws_command()
    }
    
    BaseProvider <|-- VMwareProvider
    BaseProvider <|-- VirtualBoxProvider
    BaseProvider <|-- DockerProvider
    BaseProvider <|-- AWSProvider
```

### Initialization Parameters

Each provider is initialized through the `DesktopEnv` constructor with provider-specific parameters:

**Common Parameters:**
- `provider_name`: String identifier (`"vmware"`, `"virtualbox"`, `"docker"`, `"aws"`)
- `os_type`: Operating system type (`"Ubuntu"` or `"Windows"`)
- `client_password`: VM user password for privileged operations

**Provider-Specific Parameters:**

| Provider | Required Parameters | Optional Parameters |
|----------|---------------------|---------------------|
| VMware | `path_to_vm` | `snapshot_name` |
| VirtualBox | `path_to_vm` | `snapshot_name` |
| Docker | `os_type` | None (images auto-pulled) |
| AWS | `aws_access_key_id`, `aws_secret_access_key`, `aws_ami_id`, `aws_subnet_id` | `aws_instance_type`, `aws_security_group` |

**Sources**:
- [OSWorld-main/desktop_env/desktop_env.py]()
- [OSWorld-main/README.md:92-96]()

---

## Provider Lifecycle Management

The VM provider manages the complete lifecycle of a virtual machine instance during task execution. Understanding this lifecycle is essential for debugging issues and optimizing performance.

### VM Lifecycle States

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    
    Uninitialized --> Starting: start_vm()
    Starting --> Running: VM boots<br/>Services start
    
    Running --> Suspended: stop_vm(suspend=True)
    Suspended --> Running: start_vm()
    
    Running --> PoweredOff: stop_vm()
    PoweredOff --> Starting: start_vm()
    
    Running --> Reverting: revert_to_snapshot()
    Reverting --> Running: Snapshot restored<br/>Services restart
    
    PoweredOff --> [*]: cleanup()
    Running --> [*]: cleanup()
    
    note right of Running
        HTTP Server :5000 active
        VNC Server :5910 active
        Chrome CDP :9222 active
    end note
    
    note right of Reverting
        Restores VM to clean state
        Preserves VM configuration
        Network state reset
    end note
```

### Provider Lifecycle Operations

**Initialization Phase** (during `DesktopEnv.reset()`):
1. Provider validates configuration parameters
2. VM instance is identified or created
3. Network configuration is applied
4. VM is started if not already running
5. Connection to HTTP server is established
6. Services are verified (HTTP :5000, VNC :5910, Chrome :9222)

**Snapshot Reversion** (during `DesktopEnv.reset()` with existing VM):
1. Provider issues snapshot revert command
2. VM state is restored to named snapshot (default: `"init_state"`)
3. All services restart automatically
4. Network connectivity is re-established
5. Environment waits for services to become available

**Cleanup Phase** (during `DesktopEnv.close()`):
1. Running tasks are terminated
2. VM is optionally stopped based on configuration
3. Temporary resources are released
4. Provider connections are closed

**Sources**:
- [OSWorld-main/desktop_env/desktop_env.py]()

---

## Network and Service Configuration

All VM providers must ensure that the VM instance has the following network services properly configured and accessible:

### Required Services

| Service | Port | Purpose | Provider Responsibility |
|---------|------|---------|------------------------|
| HTTP Server | 5000 | Command execution via REST API | Must start automatically on VM boot |
| VNC Server | 5910 | Remote display access for monitoring | Must be configured during VM setup |
| Chrome CDP | 9222 | Browser automation and inspection | Started by browser with remote debugging flags |

### Network Configuration Methods

**VMware/VirtualBox:**
- Uses bridged or NAT networking
- Provider configures VM network adapter
- Services accessible via VM IP address
- Requires `vmrun` or `VBoxManage` to query IP

**Docker:**
- Uses port mapping from container to host
- `-p 5000:5000 -p 5910:5910 -p 9222:9222`
- Services accessible via localhost
- Simplified network configuration

**AWS:**
- Uses VPC subnet configuration
- Security group rules allow required ports
- Services accessible via EC2 instance public/private IP
- Provider manages security group configuration

**Sources**:
- [OSWorld-main/README.md:43-103]()
- [OSWorld-main/PROXY_GUIDELINE.md]()

---

## Snapshot Management

Snapshots are critical for maintaining reproducible environments across task executions. Each provider implements snapshot management differently but provides consistent behavior:

### Snapshot Operations by Provider

**VMware** ([desktop_env/providers/vmware/]()):
- Uses `vmrun snapshot` and `vmrun revertToSnapshot`
- Snapshots stored in VM directory as `.vmsd` files
- Default snapshot name: `"init_state"`
- Fast snapshot reversion (seconds)

**VirtualBox** ([desktop_env/providers/virtualbox/]()):
- Uses `VBoxManage snapshot`
- Snapshots stored in VM folder
- Supports snapshot hierarchies
- Reversion time varies by snapshot size

**Docker** ([desktop_env/providers/docker/]()):
- No traditional snapshots
- Uses container restart from base image
- State persistence through volume mounts if needed
- Fast container recreation

**AWS** ([desktop_env/providers/aws/]()):
- Uses pre-configured AMIs as "snapshots"
- New instances launched from AMI
- Slower initialization (minutes)
- Ideal for parallel execution

### Snapshot Best Practices

1. **Initial State Setup**: Create the `"init_state"` snapshot with:
   - All required applications installed
   - Services configured to start on boot
   - Clean browser state with empty history
   - No user data or preferences

2. **Task-Specific Setup**: After reverting to `"init_state"`:
   - `SetupController` downloads task-specific files
   - Configures proxy if needed
   - Performs application-specific initialization
   - Does not modify the snapshot itself

3. **Snapshot Naming**: 
   - Use consistent naming across providers
   - Default: `"init_state"`
   - Configurable via `snapshot_name` parameter

**Sources**:
- [OSWorld-main/desktop_env/controllers/setup.py]()
- [OSWorld-main/desktop_env/desktop_env.py]()

---

## Provider Configuration in Code

The provider selection and configuration occurs during `DesktopEnv` initialization. The following code pattern is used across all execution scripts:

### Basic Provider Configuration

```python
# Example from run.py
env = DesktopEnv(
    provider_name="vmware",  # or "virtualbox", "docker", "aws"
    path_to_vm="Ubuntu/Ubuntu.vmx",  # VMware/VirtualBox only
    snapshot_name="init_state",
    headless=True,
    cache_dir="./cache",
    client_password="password"
)
```

### Provider-Specific Configuration Examples

**VMware Configuration:**
```python
env = DesktopEnv(
    provider_name="vmware",
    path_to_vm="/path/to/Ubuntu.vmx",
    snapshot_name="init_state",
    headless=False,  # Show GUI
    client_password="password"
)
```

**Docker Configuration:**
```python
env = DesktopEnv(
    provider_name="docker",
    os_type="Ubuntu",  # or "Windows"
    headless=True,  # Always true for Docker
    client_password="password"
)
```

**AWS Configuration:**
```python
env = DesktopEnv(
    provider_name="aws",
    aws_access_key_id="AKIA...",
    aws_secret_access_key="...",
    aws_ami_id="ami-...",
    aws_subnet_id="subnet-...",
    aws_security_group="sg-...",
    client_password="osworld-public-evaluation"
)
```

**Sources**:
- [OSWorld-main/run.py]()
- [OSWorld-main/run_multienv.py]()
- [OSWorld-main/desktop_env/desktop_env.py]()

---

## Multi-Environment Parallel Execution

Providers support parallel execution with varying capabilities. The `run_multienv.py` script manages multiple `DesktopEnv` instances simultaneously:

### Parallelization Support

```mermaid
graph TB
    MainScript["run_multienv.py<br/>num_envs parameter"]
    
    subgraph "Provider Parallelization"
        VMwarePar["VMware: Limited<br/>Host resource constraints"]
        VBoxPar["VirtualBox: Limited<br/>Host resource constraints"]
        DockerPar["Docker: Good<br/>Container isolation"]
        AWSPar["AWS: Excellent<br/>Independent instances"]
    end
    
    subgraph "Environment Instances"
        Env1["DesktopEnv[0]<br/>VM Instance 1"]
        Env2["DesktopEnv[1]<br/>VM Instance 2"]
        EnvN["DesktopEnv[N]<br/>VM Instance N"]
    end
    
    MainScript -->|Spawns| VMwarePar
    MainScript -->|Spawns| VBoxPar
    MainScript -->|Spawns| DockerPar
    MainScript -->|Spawns| AWSPar
    
    VMwarePar -->|Creates| Env1
    DockerPar -->|Creates| Env2
    AWSPar -->|Creates| EnvN
    
    Env1 -->|"Executes<br/>different tasks"| TaskQueue["Task Queue"]
    Env2 -->|"Executes<br/>different tasks"| TaskQueue
    EnvN -->|"Executes<br/>different tasks"| TaskQueue
```

### Parallel Execution Considerations

**VMware/VirtualBox:**
- Each environment requires a separate VM file
- Resource intensive (CPU, memory, disk)
- Typically limited to 2-4 parallel environments
- Same host machine required

**Docker:**
- Each environment is an isolated container
- Lighter resource usage than full VMs
- Can run 10+ parallel environments on a server
- Automatic cleanup of stopped containers

**AWS:**
- Each environment is a separate EC2 instance
- Virtually unlimited parallelization
- Requires proper IAM permissions
- Higher cost but fastest total execution time
- Host-Client architecture with task distribution

**Sources**:
- [OSWorld-main/run_multienv.py]()
- [OSWorld-main/PUBLIC_EVALUATION_GUIDELINE.md]()
- [OSWorld-main/README.md:98-101]()

---

## Error Handling and Debugging

Each provider implements error handling for common failure scenarios:

### Common Provider Errors

| Error Type | VMware/VBox | Docker | AWS | Recovery |
|------------|-------------|--------|-----|----------|
| VM not found | Invalid path | Image pull failure | Invalid AMI ID | Verify configuration |
| VM already running | vmrun error | Container exists | Instance running | Use existing or stop first |
| Network failure | IP not found | Port conflict | Security group | Check network settings |
| Snapshot missing | Snapshot not found | N/A | Invalid AMI | Create snapshot |
| Service timeout | HTTP server down | Container not ready | Instance initializing | Increase timeout |
| Permission denied | File permissions | Docker daemon | IAM policy | Fix permissions |

### Debugging Provider Issues

**Check Provider Status:**
```bash
# VMware
vmrun list

# VirtualBox
VBoxManage list runningvms

# Docker
docker ps

# AWS
aws ec2 describe-instances --instance-ids i-xxxxx
```

**Verify Service Availability:**
- HTTP Server: `curl http://<vm-ip>:5000/health`
- VNC: Connect with VNC client to `<vm-ip>:5910`
- Chrome: `curl http://<vm-ip>:9222/json`

**Common Solutions:**
1. Verify VM/container is running
2. Check network connectivity
3. Ensure services started automatically
4. Review VM/container logs
5. Verify snapshot exists (VMware/VBox)
6. Check security group rules (AWS)

**Sources**:
- [OSWorld-main/README.md:68-72]()
- [OSWorld-main/README.md:95]()

---

## Provider Extension

OSWorld's provider system is designed for extensibility. Adding a new provider requires implementing the common provider interface and handling provider-specific virtualization APIs.

### Adding a New Provider

**Required Steps:**
1. Create provider directory: `desktop_env/providers/<new_provider>/`
2. Implement provider class with required methods
3. Add provider selection logic to `DesktopEnv`
4. Document configuration requirements
5. Add tests for provider operations
6. Update README with setup instructions

**Provider Implementation Requirements:**
- VM lifecycle management (start, stop, revert)
- Network configuration and IP resolution
- Service availability verification
- Snapshot/state management
- Error handling and cleanup

**Current Extension Work:**
The OSWorld team is actively working on supporting additional providers as mentioned in [OSWorld-main/README.md:102-103]():
- Azure support
- Additional cloud platforms
- Container orchestration systems (k8s)

**Sources**:
- [OSWorld-main/README.md:39]()
- [OSWorld-main/README.md:102-103]()

---

## Summary

VM providers are the foundation of OSWorld's cross-platform compatibility. By abstracting virtualization platform differences behind a common interface, OSWorld enables researchers to:

- Develop agents locally using VMware or VirtualBox
- Test at scale using Docker on virtualized servers
- Evaluate in production using AWS with massive parallelization
- Switch providers without changing agent code

For detailed setup instructions for each provider, see the respective child pages ([6.1](#6.1) through [6.4](#6.4)).

**Sources**:
- [OSWorld-main/README.md:1-231]()
- [OSWorld-main/desktop_env/desktop_env.py]()

---

