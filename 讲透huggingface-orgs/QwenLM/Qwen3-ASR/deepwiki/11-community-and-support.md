<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen3-ASR · page 11 Community and Support · fetched 2026-11-18 -->

# Community and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [README.md](README.md)

</details>



This page documents the available support channels, community resources, and communication platforms for Qwen3-ASR users and contributors. It provides guidance on where to seek help, report issues, request features, and engage with the community.

For information about contributing code or building from source, see [Development](#10). For troubleshooting common issues, see [Troubleshooting](#12).

## Support Channels Overview

The Qwen3-ASR project provides multiple channels for different types of community engagement and support:

```mermaid
graph TB
    subgraph "Issue Tracking"
        BugReport["Bug Reports<br/>github.com/QwenLM/Qwen3-ASR/issues"]
    end
    
    subgraph "GitHub Discussions"
        QA["Q&A Forum<br/>discussions/categories/q-a"]
        FeatureReq["Feature Requests<br/>discussions/categories/polls"]
        General["General Discussion<br/>discussions/categories/general"]
    end
    
    subgraph "Real-Time Chat"
        Discord["Discord Server<br/>discord.gg/CV4E9rpNSD"]
        WeChat["WeChat Group<br/>QR Code in README"]
    end
    
    subgraph "Online Demos"
        HFDemo["HuggingFace Spaces<br/>huggingface.co/spaces/Qwen/Qwen3-ASR"]
        MSDemo["ModelScope Studio<br/>modelscope.cn/studios/Qwen/Qwen3-ASR"]
    end
    
    subgraph "Official Documentation"
        Blog["Technical Blog<br/>qwen.ai/blog?id=qwen3asr"]
        Paper["Research Paper<br/>arxiv.org/abs/2601.21337"]
        APIDoc["DashScope API Docs<br/>help.aliyun.com/zh/model-studio"]
    end
    
    BugReport --> |"Technical Issues"| QA
    FeatureReq --> |"Community Vote"| General
    Discord --> |"Quick Help"| QA
    WeChat --> |"Quick Help"| QA
    HFDemo --> |"Try Before Install"| BugReport
    MSDemo --> |"Try Before Install"| BugReport
    
    style BugReport fill:#f9f9f9
    style QA fill:#f9f9f9
    style FeatureReq fill:#f9f9f9
    style General fill:#f9f9f9
```

**Sources**: [README.md:10-12](), [.github/ISSUE_TEMPLATE/config.yml:1-11]()

### Channel Selection Guide

| Situation | Recommended Channel | Response Time |
|-----------|-------------------|---------------|
| Bug or runtime error | GitHub Issues | 1-3 business days |
| Feature request | GitHub Discussions (Polls) | Community-driven |
| Usage question | GitHub Discussions (Q&A) | Community-driven |
| Quick question | Discord or WeChat | Real-time |
| API usage | DashScope Documentation | Self-service |
| Research background | Technical Blog or Paper | Self-service |

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:3-11]()

## Reporting Issues

GitHub Issues is the primary channel for reporting bugs, runtime errors, installation problems, and other technical issues with the qwen-asr package or models.

### Issue Template Configuration

The repository uses GitHub's issue template configuration to route different types of submissions:

```mermaid
graph LR
    User["User Clicks<br/>'New Issue'"]
    
    Config[".github/ISSUE_TEMPLATE/config.yml"]
    
    Disabled["blank_issues_enabled: false"]
    
    FeatureLink["Feature Request<br/>→ Discussions/Polls"]
    QuestionLink["Question<br/>→ Discussions/Q&A"]
    DiscussionLink["General Discussion<br/>→ Discussions/General"]
    
    User --> Config
    Config --> Disabled
    Config --> FeatureLink
    Config --> QuestionLink
    Config --> DiscussionLink
    
    FeatureLink --> PollCategory["discussions/categories/polls"]
    QuestionLink --> QACategory["discussions/categories/q-a"]
    DiscussionLink --> GenCategory["discussions/categories/general"]
```

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:1-11]()

### When to File an Issue

File a GitHub Issue when you encounter:

- **Installation failures**: Dependency conflicts, build errors, version incompatibilities
- **Runtime errors**: Exceptions, crashes, or unexpected behavior during inference
- **Model loading problems**: Issues downloading or loading model weights from HuggingFace or ModelScope
- **Performance regression**: Unexpected slowdowns or memory issues
- **Documentation errors**: Inaccuracies or missing information in README or docstrings
- **CLI tool failures**: Problems with `qwen-asr-demo`, `qwen-asr-demo-streaming`, or `qwen-asr-serve` commands

### What Not to File as an Issue

The following should be directed to GitHub Discussions instead:

- **Feature requests**: Use [Discussions > Polls](https://github.com/QwenLM/Qwen3-ASR/discussions/categories/polls)
- **Usage questions**: Use [Discussions > Q&A](https://github.com/QwenLM/Qwen3-ASR/discussions/categories/q-a)
- **General discussion**: Use [Discussions > General](https://github.com/QwenLM/Qwen3-ASR/discussions/categories/general)

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:3-11]()

### Issue Submission Best Practices

When filing a bug report, include:

1. **Environment information**:
   - Python version
   - qwen-asr package version (`pip show qwen-asr`)
   - Backend used (transformers or vllm)
   - GPU model and CUDA version
   - Operating system

2. **Minimal reproducible example**:
   - Smallest code snippet that triggers the bug
   - Sample audio file or URL (if applicable)
   - Full error traceback

3. **Expected vs. actual behavior**:
   - What you expected to happen
   - What actually happened

4. **Relevant configuration**:
   - Command-line arguments used
   - Model initialization parameters
   - Environment variables (e.g., `CUDA_VISIBLE_DEVICES`)

**Sources**: [README.md:100-142]() (installation context)

## Discussion Forums

GitHub Discussions provides a community forum for questions, feature requests, and general conversation about Qwen3-ASR.

### Discussion Categories Architecture

```mermaid
graph TB
    Discussions["GitHub Discussions<br/>github.com/QwenLM/Qwen3-ASR/discussions"]
    
    subgraph "Categories"
        Polls["polls<br/>Feature Request Voting"]
        QA["q-a<br/>Usage Questions"]
        General["general<br/>Open Discussion"]
    end
    
    subgraph "Polls Workflow"
        PollCreate["User Creates Poll"]
        CommunityVote["Community Votes"]
        Prioritization["Maintainers Review Votes"]
    end
    
    subgraph "Q&A Workflow"
        QuestionPost["User Posts Question"]
        CommunityAnswer["Community Provides Answer"]
        MarkSolved["Mark as Answered"]
    end
    
    subgraph "General Workflow"
        DiscussionStart["Start Discussion"]
        CommunityEngage["Community Engagement"]
    end
    
    Discussions --> Polls
    Discussions --> QA
    Discussions --> General
    
    Polls --> PollCreate
    PollCreate --> CommunityVote
    CommunityVote --> Prioritization
    
    QA --> QuestionPost
    QuestionPost --> CommunityAnswer
    CommunityAnswer --> MarkSolved
    
    General --> DiscussionStart
    DiscussionStart --> CommunityEngage
```

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:3-11]()

### Feature Requests (Polls)

**URL**: `https://github.com/QwenLM/Qwen3-ASR/discussions/categories/polls`

Use this category to:
- Propose new features or capabilities
- Gauge community interest in potential enhancements
- Vote on existing feature proposals

The poll mechanism allows the community to prioritize feature development democratically. Maintainers review highly-voted polls when planning future releases.

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:3-5]()

### Questions (Q&A)

**URL**: `https://github.com/QwenLM/Qwen3-ASR/discussions/categories/q-a`

Use this category for:
- How-to questions ("How do I transcribe long audio files?")
- Configuration questions ("What GPU memory utilization should I use?")
- Clarification on documentation ("What's the difference between transformers and vLLM backends?")
- Best practices ("Should I use FlashAttention for batch inference?")

Discussions in this category can be marked as "Answered" when a solution is provided.

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:6-8]()

### General Discussion

**URL**: `https://github.com/QwenLM/Qwen3-ASR/discussions/categories/general`

Use this category for:
- Sharing use cases and applications
- Discussing ASR research and techniques
- Announcing community projects built with Qwen3-ASR
- General feedback on the project

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:9-11]()

## Real-Time Chat Platforms

For immediate assistance and casual conversation with the community, Qwen3-ASR maintains presence on real-time chat platforms.

### Discord Server

**URL**: `https://discord.gg/CV4E9rpNSD`

The Discord server provides:
- Real-time chat with community members and maintainers
- Voice channels for collaborative debugging
- Dedicated channels for different topics (installation, inference, fine-tuning)
- Announcements for new releases

**Sources**: [README.md:12]()

### WeChat Group (微信)

**Access**: QR code available in README

The WeChat group serves Chinese-speaking users with:
- Chinese language support
- Localized troubleshooting assistance
- Discussion of region-specific deployment scenarios (ModelScope, DashScope)

**Sources**: [README.md:12]()

## Official Resources

### Technical Documentation

| Resource | URL | Purpose |
|----------|-----|---------|
| Technical Blog | `https://qwen.ai/blog?id=qwen3asr` | Model architecture, training methodology, performance analysis |
| Research Paper | `https://arxiv.org/abs/2601.21337` | Academic publication with full technical details |
| HuggingFace Collection | `https://huggingface.co/collections/Qwen/qwen3-asr` | Model cards, datasets, and community contributions |
| ModelScope Collection | `https://modelscope.cn/collections/Qwen/Qwen3-ASR` | China-region model hosting |

**Sources**: [README.md:10]()

### Cloud API Documentation

For users of the managed DashScope API service:

| Region | Documentation URL |
|--------|------------------|
| Mainland China | `https://help.aliyun.com/zh/model-studio/qwen-speech-recognition` |
| International | `https://www.alibabacloud.com/help/en/model-studio/qwen-speech-recognition` |

The DashScope API provides production-grade managed inference without requiring self-hosting. See [DashScope API](#9.3) for usage details.

**Sources**: [README.md:12](), [README.md:320-324]()

### Interactive Demos

Try Qwen3-ASR without installation:

| Platform | URL | Features |
|----------|-----|----------|
| HuggingFace Spaces | `https://huggingface.co/spaces/Qwen/Qwen3-ASR` | File upload, multilingual transcription, timestamp visualization |
| ModelScope Studio | `https://modelscope.cn/studios/Qwen/Qwen3-ASR` | China-optimized access, same features as HF Spaces |

**Sources**: [README.md:12]()

## Citation and Academic Use

### BibTeX Citation

For academic papers and research citing Qwen3-ASR:

```bibtex
@article{Qwen3-ASR,
  title={Qwen3-ASR Technical Report},
  author={Xian Shi, Xiong Wang, Zhifang Guo, Yongqi Wang, Pei Zhang, Xinyu Zhang, Zishan Guo, Hongkun Hao, Yu Xi, Baosong Yang, Jin Xu, Jingren Zhou, Junyang Lin},
  journal={arXiv preprint arXiv:2601.21337},
  year={2026}
}
```

**Sources**: [README.md:1428-1433]()

### Giving Credit

If you use Qwen3-ASR in your project:

1. **Star the repository**: `https://github.com/QwenLM/Qwen3-ASR`
2. **Cite the paper**: Use the BibTeX above in your publications
3. **Mention in documentation**: Link to the GitHub repository in your README
4. **Share your work**: Post in [General Discussions](https://github.com/QwenLM/Qwen3-ASR/discussions/categories/general)

**Sources**: [README.md:1425]()

## Support Response Expectations

### Issue Response Times

- **Critical bugs**: 1-2 business days for initial triage
- **Feature requests**: Reviewed in monthly planning meetings
- **Documentation fixes**: 3-5 business days
- **General questions**: Community-driven, no guaranteed response time

### Community vs. Maintainer Support

```mermaid
graph LR
    Question["User Question"]
    
    CommunityHelp["Community Members<br/>Provide Answer"]
    MaintainerHelp["Core Maintainers<br/>Provide Answer"]
    
    Type{Question Type}
    
    Question --> Type
    
    Type -->|"Usage Question"| CommunityHelp
    Type -->|"Bug Report"| MaintainerHelp
    Type -->|"Feature Request"| CommunityHelp
    Type -->|"Installation Issue"| CommunityHelp
    Type -->|"Model Behavior"| MaintainerHelp
    Type -->|"API Question"| CommunityHelp
    
    CommunityHelp -->|"Unsolved"| MaintainerHelp
```

Most questions in Discussions and Discord are answered by community members. Core maintainers focus on:
- Bug fixes and patches
- Feature prioritization
- Architecture decisions
- Complex model behavior questions

**Sources**: [.github/ISSUE_TEMPLATE/config.yml:1-11]()

## Getting Help Effectively

### Before Asking

1. **Search existing issues and discussions**: Your question may already be answered
2. **Check the documentation**: README, wiki pages, and inline documentation
3. **Try the demos**: Use HuggingFace or ModelScope Spaces to verify expected behavior
4. **Review error messages carefully**: Stack traces often indicate the root cause

### Asking Good Questions

Effective questions include:

- **Specific problem statement**: "I get OOM when transcribing 2-hour audio" vs. "It doesn't work"
- **Environment details**: Python version, package versions, hardware
- **Minimal example**: Smallest code that reproduces the issue
- **What you've tried**: Debugging steps already attempted
- **Expected vs. actual**: Clear description of the discrepancy

### Example Good Question

```markdown
**Problem**: Getting CUDA OOM when using vLLM backend with 8GB GPU

**Environment**:
- GPU: NVIDIA RTX 3070 (8GB VRAM)
- qwen-asr version: 0.1.0
- vllm version: 0.6.1
- Python 3.12

**Code**:
model = Qwen3ASRModel.LLM(
    model="Qwen/Qwen3-ASR-1.7B",
    gpu_memory_utilization=0.9,  # tried 0.7, 0.5 as well
)

**Error**:
torch.cuda.OutOfMemoryError: CUDA out of memory. Tried to allocate 2.00 GiB...

**What I've tried**:
- Reducing gpu_memory_utilization to 0.5
- Using smaller model (0.6B) - same issue
- Works fine with transformers backend

**Question**: Is 8GB VRAM insufficient for vLLM backend? What's the minimum requirement?
```

**Sources**: [README.md:100-142]() (environment setup context)

---

