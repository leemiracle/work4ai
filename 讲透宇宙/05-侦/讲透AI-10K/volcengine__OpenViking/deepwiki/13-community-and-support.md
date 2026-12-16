<!-- source: DeepWiki mcp.deepwiki.com · repo volcengine/OpenViking · page 13 Community and Support · fetched 2026-11-19 -->

# Community and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/wechat-group-qrcode.png](docs/images/wechat-group-qrcode.png)

</details>



OpenViking is an open-source context database initiated and maintained by ByteDance’s Volcano Engine Viking team. We welcome community participation in building the context engineering infrastructure for the AI Agent ecosystem. This page serves as a high-level entry point for support resources, issue reporting, and contribution processes.

For detailed development environment setup, see [Development Guide](#9). For API specifications, see [API Reference](#12).

---

## Getting Help

OpenViking provides multiple channels for community interaction and support, catering to both global and regional developer communities.

### Support Channels

| Channel | Purpose | Access |
|---------|---------|--------|
| **GitHub Discussions** | Q&A, architectural ideas, and general discussion | [GitHub Discussions](https://github.com/volcengine/OpenViking/discussions) |
| **GitHub Issues** | Technical bug reports and feature requests | [GitHub Issues](https://github.com/volcengine/OpenViking/issues) [README.md:13-13]() |
| **Discord** | Real-time chat and community-led support | [Discord Server](https://discord.com/invite/eHvx8E9XF3) [README.md:24-24]() |
| **Lark Group** | Real-time interaction with the core team (飞书群) | [Lark/飞书](README_CN.md:24-24)() |
| **WeChat Group** | Chinese developer community (微信群) | [WeChat/微信](README_CN.md:24-24)() |
| **X (Twitter)** | Project announcements and ecosystem updates | [@openvikingai](https://x.com/openvikingai) [README.md:24-24]() |

### Community Resource Map

The following diagram maps user support needs to specific codebase entities and external support nodes.

Title: Community Support Resource Mapping
```mermaid
graph TB
    User["Developer/User"]
    
    subgraph "Self-Service Documentation"
        Docs["Markdown Docs<br/>docs/en/ & docs/zh/"]
        FAQ["FAQ System<br/>docs/en/faq/faq.md"]
        Readmes["Language READMEs<br/>README.md, README_CN.md"]
    end
    
    subgraph "Interactive Support"
        Discussions["GitHub Discussions<br/>Strategy & Ideas"]
        Discord["Discord Server<br/>Real-time Support"]
        IM_Groups["Lark/WeChat Groups<br/>Direct Team Access"]
    end
    
    subgraph "Issue Tracking"
        Issues["GitHub Issues<br/>Bugs & Features"]
    end
    
    User --> Docs
    User --> FAQ
    User --> Readmes
    
    User --> Discussions
    User --> Discord
    User --> IM_Groups
    
    User --> Issues
```

Sources: [README.md:13-24](), [README_CN.md:12-24](), [docs/en/faq/faq.md:1-15]()

For details, see [Getting Help](#13.1).

---

## Reporting Issues

OpenViking utilizes GitHub Issues to track defects and enhancement requests. To ensure a fast resolution, users are encouraged to verify issues against the `openviking-server doctor` tool before reporting. This tool checks local configurations, model connectivity, and environment health [README.md:114-114]().

### Issue Reporting Logic

Title: Issue Verification and Submission Flow
```mermaid
graph TD
    Problem["Technical Issue Encountered"]
    
    subgraph "Local Diagnostics"
        Doctor["openviking-server doctor<br/>Check Config/Connectivity"]
        FAQ_Check["Review FAQ<br/>docs/en/faq/faq.md"]
    end
    
    subgraph "GitHub Submission"
        Bug_Template["Bug Report Template<br/>.github/ISSUE_TEMPLATE/bug_report.yml"]
        Feature_Template["Feature Request<br/>.github/ISSUE_TEMPLATE/feature_request.yml"]
    end

    Problem --> Doctor
    Doctor --> FAQ_Check
    FAQ_Check --> Bug_Template
    FAQ_Check --> Feature_Template
    
    Bug_Template --> GH_Issue["Submit to GitHub Issues"]
    Feature_Template --> GH_Issue
```

Sources: [docs/en/faq/faq.md:78-86](), [README.md:114-114](), [CONTRIBUTING.md:69-71]()

For details, see [Reporting Issues](#13.2).

---

## Contributing Guidelines

We welcome contributions of all kinds, from documentation fixes to core engine enhancements in Python, C++, Go, or Rust [CONTRIBUTING.md:3-9]().

### Contribution Pipeline

The project employs a multi-language build system. Contributions affecting the `ragfs` filesystem (Rust) [CONTRIBUTING.md:145-146](), the `ov` CLI (Rust) [CONTRIBUTING.md:145-146](), or native vector extensions (C++) [CONTRIBUTING.md:146-146]() require a full rebuild using the `-e` (editable) flag to trigger `setup.py` orchestration [CONTRIBUTING.md:149-150]().

Title: Developer Contribution Workflow
```mermaid
graph LR
    subgraph "Environment"
        Fork["Fork & Clone"]
        UV_Sync["uv sync --all-extras"]
    end
    
    subgraph "Implementation"
        Edit["Modify Code<br/>openviking/, src/, crates/"]
        Rebuild["uv pip install -e .<br/>Triggers setup.py"]
    end
    
    subgraph "Verification"
        Lint["ruff check & format"]
        Test["pytest tests/"]
    end
    
    Fork --> UV_Sync
    UV_Sync --> Edit
    Edit --> Rebuild
    Rebuild --> Lint
    Lint --> Test
    Test --> PR["Pull Request"]
```

Sources: [CONTRIBUTING.md:115-150](), [CONTRIBUTING.md:194-214](), [CONTRIBUTING.md:224-246]()

### Code Standards
*   **Formatting**: We use `ruff` for linting, formatting, and import sorting as defined in `pyproject.toml` [CONTRIBUTING.md:167-167]().
*   **Testing**: New features should include tests in the `tests/` directory [CONTRIBUTING.md:185-185]().
*   **Type Checking**: We use `mypy` for static type analysis [CONTRIBUTING.md:168-168]().

For details, see [Contributing Guidelines](#13.3).

---

## Team and Governance

OpenViking is maintained by the Volcano Engine Viking team at ByteDance.

### Governance and Maintainer Routing
The project provides a maintainer map to help contributors route their issues or pull requests to the correct domain experts [CONTRIBUTING.md:83-94]().

| Domain | Area | Representative paths or topics | Active maintainers / reviewers |
|---|---|---|---|
| **Platform** | Server, API, auth, identity, admin, tasks | `openviking/server`, `openviking/service` | `@qin-ctx` |
| **Resource** | Ingestion, watch, and task pipeline | `openviking/resource` | `@qin-ctx`, `@KCHENPENGFEI` |
| **Resource** | Resource parsing | `openviking/parse` | `@zihengli-bytedance`, `@KCHENPENGFEI` |
| **Memory** | Session, memory extraction, and compilation | `openviking/session`, memory extraction, `ov compile` | `@chenjw`, `@heaoxiang-ai`, `@fujiajie666` |
| **Retrieval** | Search and vector databases | `openviking/retrieve`, `openviking/storage/vectordb` | `@zhoujh01`, `@t0saki` |
| **Storage** | RAGFS, PathLock, QueueFS, and encryption | `openviking/storage`, `openviking/pyagfs`, `openviking/crypto`, `crates/ragfs*` | `@baojun-zhang` |
| **Integration** | Agent plugins and MCP | `agent-plugins`, memory plugin examples, server MCP | `@t0saki`, `@ZaynJarvis` |
| **Integration** | VikingBot and agent compilation | `bot`, `ov compile` | `@yeshion23333`, `@fujiajie666` |
| **Client** | SDKs, CLI, and LangChain | `sdk`, `crates/ov_cli`, `integrations/langchain` | `@zhoujh01`, `@t0saki`, `@ehz0ah` |
| **Product** | Web Studio | `web-studio` | `@yufeng201`, `@ZaynJarvis` |
| **Project** | Documentation, CI, and plugin releases | `docs`, `.github/workflows` | `@yufeng201`, `@ZaynJarvis` |

Sources: [CONTRIBUTING.md:83-94]()

---

