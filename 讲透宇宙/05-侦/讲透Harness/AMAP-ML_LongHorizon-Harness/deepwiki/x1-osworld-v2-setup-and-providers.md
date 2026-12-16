<!-- source: DeepWiki mcp.deepwiki.com · repo AMAP-ML/LongHorizon-Harness · extra page OSWorld-V2 Setup and Providers · fetched 2026-11-13 -->

# OSWorld-V2 Setup and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/common.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/common.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/gitlab.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/gitlab.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-aws.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-aws.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-docker.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-docker.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/proxy.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/proxy.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/unsupported-providers.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/unsupported-providers.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/verify.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/verify.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/website.md](eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/website.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/common.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/common.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/gitlab.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/gitlab.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/provider-aws.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/provider-aws.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/provider-docker.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/provider-docker.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/proxy.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/proxy.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/unsupported-providers.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/unsupported-providers.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/verify.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/verify.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/website.md](eval/OSWorldv2-harness/OSWorld-V2/.codex/skills/setup-osworld/references/website.md)
- [eval/OSWorldv2-harness/OSWorld-V2/.envrc](eval/OSWorldv2-harness/OSWorld-V2/.envrc)
- [eval/OSWorldv2-harness/OSWorld-V2/.mise.toml](eval/OSWorldv2-harness/OSWorld-V2/.mise.toml)
- [eval/OSWorldv2-harness/OSWorld-V2/.python-version](eval/OSWorldv2-harness/OSWorld-V2/.python-version)

</details>



This page details the environment configuration and infrastructure requirements for the OSWorld-V2 evaluation suite within the LongHorizon-Harness. It covers the multi-provider architecture (Docker, AWS, VMware), proxy management, and the auxiliary services (GitLab, Mocked Websites) required for hybrid GUI+CLI tasks.

## Toolchain and Repository Configuration

The OSWorld-V2 environment utilizes a modern Python toolchain centered around `uv` for dependency management and `mise` or `direnv` for environment orchestration.

### Environment Management
- **Python Version**: Managed via `.python-version` [eval/OSWorldv2-harness/OSWorld-V2/.python-version:1-1]().
- **Tool Activation**: `.mise.toml` and `.envrc` are used to automate the loading of `uv` environments and environment variables [eval/OSWorldv2-harness/OSWorld-V2/.mise.toml:1-5](), [eval/OSWorldv2-harness/OSWorld-V2/.envrc:1-3]().
- **Dependency Sync**: Base setup is performed via `uv sync`, with an optional `--extra full` flag for heavy OCR or v1 compatibility stacks [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/common.md:39-49]().

### The `setup-osworld` Skill
Automated setup is handled by the `setup-osworld` skill (available for Claude and Codex agents). This skill performs repository integrity checks, verifies local tools (`git`, `uv`, `ssh`, `curl`), and generates a `.osworld-setup-exports.sh` file containing environment variables for the current session [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/common.md:10-35](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/common.md:58-63]().

**Sources:** [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/common.md:1-80](), [eval/OSWorldv2-harness/OSWorld-V2/.python-version:1-1](), [eval/OSWorldv2-harness/OSWorld-V2/.mise.toml:1-5]().

## VM Providers

OSWorld-V2 supports multiple backends for hosting the desktop environment. The harness interacts with these through provider-specific managers.

### Docker Provider
The Docker provider is the preferred local execution method. It requires a Linux host with KVM support [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-docker.md:17-17]().

- **KVM Verification**: Checked via `/proc/cpuinfo` (looking for `vmx` or `svm` flags) and existence of `/dev/kvm` [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-docker.md:33-38]().
- **Image Management**: Images are pulled from Hugging Face. Mirroring can be configured via `HF_ENDPOINT` [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-docker.md:54-61]().
- **Implementation**: Managed by `desktop_env.providers.docker.manager` [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-docker.md:11-11]().

### AWS Provider
Used for cloud-scale evaluation. It requires an authenticated AWS CLI and specific network infrastructure [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-aws.md:27-35]().

- **Network Stack**: Requires a VPC, Public Subnet, and Internet Gateway. Security groups must allow SSH (22), HTTP (80), NoVNC (5910), and OSWorld services (5000, 8006, 8080) [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-aws.md:72-122](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-aws.md:170-180]().
- **Logic**: Handled by `desktop_env.providers.aws.manager.py` and `provider.py` [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-aws.md:11-12]().

### VMware and Other Providers
While `vmware` and `virtualbox` are supported by the underlying OSWorld-V2 code, the `setup-osworld` automation skill currently marks them as "unsupported" for automated provisioning, requiring manual configuration following `docs/PROVIDER_SETUP.md` [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/unsupported-providers.md:1-14]().

**Sources:** [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-docker.md:1-82](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-aws.md:1-180](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/unsupported-providers.md:1-18]().

## Auxiliary Services

Many OSWorld-V2 tasks require external web services to simulate real-world workflows (e.g., managing a GitLab repo or booking travel).

### GitLab Service
Used for software development and DevOps tasks.
- **Deployment**: Typically deployed via `docker compose` using the `Task-Web/gitlab` repository [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/gitlab.md:6-10]().
- **Authentication**: Requires a `GITLAB_PRIVATE_TOKEN` and `GITLAB_URL`. The setup skill can auto-generate these and verify connectivity via the `/api/v4/user` endpoint [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/gitlab.md:27-31](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/gitlab.md:162-167]().

### Mocked Websites (OSWorld-Web)
A collection of mocked sites (e.g., `mailhub`, `travelhubpro`) used for browser-based tasks.
- **Host Suffix**: Managed via `WEBSITE_HOST_SUFFIX`. This can point to a hosted team server (e.g., `web.hku.icu`) or a local/self-hosted instance using `nip.io` [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/website.md:21-25](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/website.md:142-147]().
- **Stack**: Built with Caddy and Docker Compose [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/website.md:47-50]().

### Proxy Configuration
OSWorld-V2 supports task-scoped proxies to handle external traffic requirements.
- **Task-Scoped Proxy**: Configured via a JSON array (e.g., `dataimpulse.json`) containing host, port, and credentials [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/proxy.md:23-45]().
- **Implementation**: The `ProxyPool` class in `desktop_env.providers.aws.proxy_pool` loads these settings [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/proxy.md:61-66]().

**Sources:** [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/gitlab.md:1-180](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/website.md:1-181](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/proxy.md:1-108]().

## Implementation Diagrams

### Provider and Service Orchestration
The following diagram illustrates how the setup skill coordinates the provisioning of infrastructure and auxiliary services.

**Infrastructure Setup Data Flow**
```mermaid
graph TD
    subgraph "Setup Skill (setup-osworld)"
        A["Common Setup (common.md)"] --> B{"Provider Selection"}
        B -- "docker" --> C["Docker Provider (provider-docker.md)"]
        B -- "aws" --> D["AWS Provider (provider-aws.md)"]
        
        C --> E["KVM & Docker Info Check"]
        D --> F["AWS CLI & VPC/SG Creation"]
        
        E --> G["Auxiliary Services"]
        F --> G
        
        subgraph "Services Provisioning"
            G --> H["GitLab (gitlab.md)"]
            G --> I["Mocked Sites (website.md)"]
            G --> J["Proxy (proxy.md)"]
        end
        
        H --> K["Verification (verify.md)"]
        I --> K
        J --> K
        K --> L[".osworld-setup-exports.sh"]
    end
```
**Sources:** [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/common.md:58-63](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/verify.md:69-91]().

### Code Entity Association: Provider Management
This diagram bridges the setup documentation to the specific Python classes and files responsible for execution.

**Provider Logic Mapping**
```mermaid
graph LR
    subgraph "Natural Language Concept"
        N1["Docker Backend"]
        N2["AWS Cloud Backend"]
        N3["Proxy Management"]
        N4["Environment Initialization"]
    end

    subgraph "Code Entity Space"
        E1["desktop_env.providers.docker.provider.DockerProvider"]
        E2["desktop_env.providers.aws.provider.AWSProvider"]
        E3["desktop_env.providers.aws.proxy_pool.ProxyPool"]
        E4["desktop_env.desktop_env.DesktopEnv"]
    end

    N1 --- E1
    N2 --- E2
    N3 --- E3
    N4 --- E4

    E1 --- F1["desktop_env/providers/docker/manager.py"]
    E2 --- F2["desktop_env/providers/aws/manager.py"]
    E3 --- F3["evaluation_examples/settings/proxy/dataimpulse.json"]
```
**Sources:** [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-docker.md:75-75](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/provider-aws.md:11-12](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/proxy.md:61-66](), [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/verify.md:8-9]().

## Verification Procedures

After setup, the following checks are performed to ensure the environment is ready for evaluation:

| Component | Verification Command | Expected Result |
| :--- | :--- | :--- |
| **Core Lib** | `import desktop_env` | Success [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/verify.md:8-9]() |
| **Docker** | `docker info` | Container runtime active [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/verify.md:26-26]() |
| **AWS** | `aws sts get-caller-identity` | Valid IAM credentials [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/verify.md:17-17]() |
| **GitLab** | `curl ... /api/v4/user` | 200 OK with valid token [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/verify.md:49-51]() |
| **Websites** | `curl ... mailhub.$WEBSITE_HOST_SUFFIX` | Reachable mocked site [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/verify.md:38-39]() |

**Sources:** [eval/OSWorldv2-harness/OSWorld-V2/.claude/skills/setup-osworld/references/verify.md:1-106]().

---

