<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M2.5 · page 11 Support and Contact · fetched 2026-12-14 -->

# Support and Contact

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides information about support channels, contact methods, recommended inference configuration, and additional resources for MiniMax-M2.5 users. This includes direct contact options (email, GitHub issues), community platforms (Discord, WeChat), essential configuration parameters for inference, and links to platform services and documentation.

For deployment-specific troubleshooting, see [Deployment Troubleshooting](#6.6). For API platform access, see [API Platform](#5). For local deployment guides, see [Local Deployment](#6).

---

## Contact Channels

MiniMax provides multiple support channels depending on the type of inquiry or issue.

### Direct Support

The primary contact method for technical questions, bug reports, and model-related inquiries is:

**Email**: `model@minimax.io`

This email address is referenced in [README.md:223]() as the official contact point for model support.

### GitHub Issues

For bug reports, feature requests, and technical discussions related to the repository, users should open issues on the GitHub repository:

**Repository**: https://github.com/MiniMax-AI/MiniMax-M2.5

GitHub issues are appropriate for:
- Deployment problems with specific error traces
- Documentation corrections or clarifications
- Feature requests for deployment tooling
- Reproducible bugs in inference engines

### Community Platforms

MiniMax maintains active community channels for user discussions, questions, and updates:

| Platform | Purpose | Link Reference |
|----------|---------|----------------|
| Discord | International community discussions | [README.md:15-17]() |
| WeChat | Chinese community discussions | [README.md:11-14]() |

These community platforms are listed in [README.md:11-18]() and provide peer support, announcements, and general discussions.

**Sources**: [README.md:11-18](), [README.md:223]()

---

## Support Channel Decision Tree

```mermaid
graph TD
    User["User Needs Support"]
    
    User --> Type{"Issue Type?"}
    
    Type -->|"Bug Report<br/>Feature Request"| GitHubPath["GitHub Issues<br/>github.com/MiniMax-AI/MiniMax-M2.5"]
    Type -->|"Technical Question<br/>Model Inquiry"| EmailPath["Email Support<br/>model@minimax.io"]
    Type -->|"Community Discussion<br/>General Questions"| CommunityPath{"Language?"}
    Type -->|"Deployment Error"| DeploymentPath["Check Deployment<br/>Troubleshooting Guide"]
    
    CommunityPath -->|"English"| Discord["Discord Community<br/>discord.com/invite/hvvt8hAye6"]
    CommunityPath -->|"Chinese"| WeChat["WeChat Community<br/>platform.minimaxi.com/docs/faq/contact-us"]
    
    DeploymentPath --> EngineCheck{"Which Engine?"}
    
    EngineCheck -->|"SGLang"| SGLangGuide["docs/sglang_deploy_guide.md"]
    EngineCheck -->|"vLLM"| vLLMGuide["docs/vllm_deploy_guide.md"]
    EngineCheck -->|"Transformers"| TransGuide["docs/transformers_deploy_guide.md"]
    EngineCheck -->|"KTransformers"| KTransGuide["External Guide<br/>github.com/kvcache-ai/ktransformers"]
    
    SGLangGuide --> StillStuck{"Still Stuck?"}
    vLLMGuide --> StillStuck
    TransGuide --> StillStuck
    KTransGuide --> StillStuck
    
    StillStuck -->|"Yes"| EmailPath
    
    GitHubPath -.->|"No Response"| EmailPath
```

**Sources**: [README.md:11-18](), [README.md:195-208](), [README.md:223]()

---

## Recommended Configuration

### Inference Parameters

The recommended inference parameters for optimal MiniMax-M2.5 performance are specified in [README.md:211]():

| Parameter | Recommended Value | Purpose |
|-----------|-------------------|---------|
| `temperature` | `1.0` | Controls randomness in token sampling |
| `top_p` | `0.95` | Nucleus sampling threshold |
| `top_k` | `40` | Top-k sampling limit |

These parameters apply across all deployment methods (SGLang, vLLM, Transformers, KTransformers) and should be used unless you have specific requirements for different sampling behavior.

### System Prompt

The default system prompt specified in [README.md:213-215]() is:

```
You are a helpful assistant. Your name is MiniMax-M2.5 and is built by MiniMax.
```

This prompt is used by default in the API platform and should be set explicitly when using local deployment methods. Each inference engine has different methods for setting the system prompt:

- **SGLang**: Passed via `--chat-template` or in API request
- **vLLM**: Passed via OpenAI-compatible API in the `messages` array
- **Transformers**: Set in the `apply_chat_template()` method

For deployment-specific system prompt configuration, see:
- SGLang: [SGLang Deployment](#6.2)
- vLLM: [vLLM Deployment](#6.3)
- Transformers: [Transformers Deployment](#6.4)

**Sources**: [README.md:211-215]()

---

## Configuration Flow from Documentation to Inference

```mermaid
graph LR
    subgraph "README.md"
        InferenceParams["Inference Parameters<br/>temperature: 1.0<br/>top_p: 0.95<br/>top_k: 40<br/>(lines 210-211)"]
        SystemPrompt["System Prompt<br/>'You are a helpful assistant...'<br/>(lines 213-215)"]
    end
    
    subgraph "Deployment Guides"
        SGLangDoc["sglang_deploy_guide.md<br/>SGLang configuration"]
        vLLMDoc["vllm_deploy_guide.md<br/>vLLM configuration"]
        TransDoc["transformers_deploy_guide.md<br/>Transformers configuration"]
    end
    
    subgraph "Inference Engines"
        SGLangEngine["SGLang Server<br/>--chat-template flag"]
        vLLMEngine["vLLM Server<br/>OpenAI API compatible"]
        TransEngine["Transformers<br/>apply_chat_template()"]
    end
    
    subgraph "Runtime Configuration"
        APIRequest["API Request<br/>temperature, top_p, top_k<br/>messages with system role"]
    end
    
    InferenceParams --> SGLangDoc
    InferenceParams --> vLLMDoc
    InferenceParams --> TransDoc
    SystemPrompt --> SGLangDoc
    SystemPrompt --> vLLMDoc
    SystemPrompt --> TransDoc
    
    SGLangDoc --> SGLangEngine
    vLLMDoc --> vLLMEngine
    TransDoc --> TransEngine
    
    SGLangEngine --> APIRequest
    vLLMEngine --> APIRequest
    TransEngine --> APIRequest
```

**Sources**: [README.md:210-215](), [README.md:195-208]()

---

## Additional Resources

### Platform Services

MiniMax provides multiple platform options for accessing M2.5 models:

| Platform | URL | Purpose | Reference |
|----------|-----|---------|-----------|
| **MiniMax Agent** | https://agent.minimax.io/ | Web-based agentic interface with Office Skills and Experts | [README.md:181]() |
| **API Platform** | https://platform.minimax.io/ | Programmatic API access for developers | [README.md:183]() |
| **Coding Plan** | https://platform.minimax.io/subscribe/coding-plan | Specialized pricing for coding workloads | [README.md:185]() |

For detailed information about each platform:
- Agent Platform capabilities: [MiniMax Agent Platform](#4)
- API usage and pricing: [API Platform](#5)

### Model Distribution

The MiniMax-M2.5 model weights are distributed through multiple platforms:

| Platform | URL | Reference |
|----------|-----|-----------|
| **HuggingFace** | https://huggingface.co/MiniMaxAI/MiniMax-M2.5 | Primary model download location | [README.md:189]() |
| **ModelScope** | https://www.modelscope.cn/organization/MiniMax | Chinese model hosting platform | [README.md:42]() |

### Documentation Guides

The repository provides comprehensive deployment guides in both English and Chinese:

#### Local Deployment Guides

| Engine | English Guide | Chinese Guide | Reference |
|--------|---------------|---------------|-----------|
| **SGLang** (Recommended) | [docs/sglang_deploy_guide.md]() | [docs/sglang_deploy_guide_cn.md]() | [README.md:195]() |
| **vLLM** (Recommended) | [docs/vllm_deploy_guide.md]() | [docs/vllm_deploy_guide_cn.md]() | [README.md:199]() |
| **Transformers** | [docs/transformers_deploy_guide.md]() | [docs/transformers_deploy_guide_cn.md]() | [README.md:203]() |
| **KTransformers** | External guide on GitHub | - | [README.md:207]() |

SGLang and vLLM are recommended because they include built-in parser support for tool calling. See [Choosing a Deployment Method](#6.1) for comparison.

#### Feature Guides

| Guide | English Version | Chinese Version | Purpose |
|-------|----------------|-----------------|---------|
| **Tool Calling** | [docs/tool_calling_guide.md]() | [docs/tool_calling_guide_cn.md]() | Complete tool calling implementation guide | [README.md:219]()

For tool calling implementation details, see [Tool Calling](#7).

### Related Projects

| Project | Repository | Purpose |
|---------|-----------|---------|
| **MiniMax MCP** | https://github.com/MiniMax-AI/MiniMax-MCP | Model Context Protocol integration |
| **Previous Generation** | https://github.com/MiniMax-AI/MiniMax-M2.1 | MiniMax-M2.1 repository |

**Sources**: [README.md:21-46](), [README.md:181-219]()

---

## Complete Resource Map

```mermaid
graph TB
    subgraph "Contact Points"
        Email["model@minimax.io<br/>Technical support"]
        GitHub["GitHub Issues<br/>Bug reports"]
        Discord["Discord<br/>English community"]
        WeChat["WeChat<br/>Chinese community"]
    end
    
    subgraph "Platform Services"
        AgentPlatform["agent.minimax.io<br/>Web interface"]
        APIPlatform["platform.minimax.io<br/>API access"]
        CodingPlan["platform.minimax.io/subscribe/coding-plan<br/>Coding workloads"]
    end
    
    subgraph "Model Downloads"
        HuggingFace["huggingface.co/MiniMaxAI/MiniMax-M2.5<br/>Primary distribution"]
        ModelScope["modelscope.cn/organization/MiniMax<br/>Chinese mirror"]
    end
    
    subgraph "Documentation Files"
        READMEFile["README.md<br/>lines 210-215: parameters<br/>lines 213-215: system prompt"]
        
        SGLangEN["docs/sglang_deploy_guide.md"]
        SGLangCN["docs/sglang_deploy_guide_cn.md"]
        
        vLLMEN["docs/vllm_deploy_guide.md"]
        vLLMCN["docs/vllm_deploy_guide_cn.md"]
        
        TransEN["docs/transformers_deploy_guide.md"]
        TransCN["docs/transformers_deploy_guide_cn.md"]
        
        ToolEN["docs/tool_calling_guide.md"]
        ToolCN["docs/tool_calling_guide_cn.md"]
    end
    
    subgraph "External Resources"
        KTransGuide["github.com/kvcache-ai/ktransformers<br/>KTransformers guide"]
        MCPRepo["github.com/MiniMax-AI/MiniMax-MCP<br/>MCP integration"]
        M21Repo["github.com/MiniMax-AI/MiniMax-M2.1<br/>Previous version"]
    end
    
    READMEFile --> SGLangEN
    READMEFile --> SGLangCN
    READMEFile --> vLLMEN
    READMEFile --> vLLMCN
    READMEFile --> TransEN
    READMEFile --> TransCN
    READMEFile --> ToolEN
    READMEFile --> ToolCN
    
    READMEFile -.->|"links to"| Email
    READMEFile -.->|"links to"| Discord
    READMEFile -.->|"links to"| WeChat
    
    READMEFile -.->|"links to"| AgentPlatform
    READMEFile -.->|"links to"| APIPlatform
    READMEFile -.->|"links to"| CodingPlan
    
    READMEFile -.->|"links to"| HuggingFace
    READMEFile -.->|"links to"| ModelScope
    
    SGLangEN -.->|"references"| ToolEN
    vLLMEN -.->|"references"| ToolEN
    TransEN -.->|"references"| ToolEN
    
    SGLangCN -.->|"references"| ToolCN
    vLLMCN -.->|"references"| ToolCN
    TransCN -.->|"references"| ToolCN
```

**Sources**: [README.md:11-46](), [README.md:181-219]()

---

## License Information

MiniMax-M2.5 is released under a **Modified MIT License**. The license file is located at [LICENSE]() and referenced in [README.md:44-46]().

**Key Requirement**: Commercial users must display "MiniMax M2.5" branding in their applications. For complete license terms, see [License and Terms](#10).

**Sources**: [README.md:44-46]()

---

## Quick Reference Table

| Need | Action | Resource |
|------|--------|----------|
| Report a bug | Open GitHub issue | https://github.com/MiniMax-AI/MiniMax-M2.5/issues |
| Technical question | Send email | model@minimax.io |
| Community discussion (EN) | Join Discord | discord.com/invite/hvvt8hAye6 |
| Community discussion (CN) | Join WeChat | platform.minimaxi.com/docs/faq/contact-us |
| Deploy locally | Choose guide | See [Local Deployment](#6) |
| Use cloud API | Access platform | https://platform.minimax.io/ |
| Use web interface | Access agent | https://agent.minimax.io/ |
| Download model | HuggingFace | https://huggingface.co/MiniMaxAI/MiniMax-M2.5 |
| Configure inference | Use parameters | `temperature=1.0, top_p=0.95, top_k=40` |
| Set system prompt | Use default | "You are a helpful assistant. Your name is MiniMax-M2.5 and is built by MiniMax." |
| Implement tool calling | Read guide | [docs/tool_calling_guide.md]() |

**Sources**: [README.md:11-223]()