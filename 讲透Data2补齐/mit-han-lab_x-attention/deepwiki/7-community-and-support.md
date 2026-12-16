<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/x-attention · page 7 Community and Support · fetched 2026-11-22 -->

# Community and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/HunyuanVideo/assets/WECHAT.md](eval/HunyuanVideo/assets/WECHAT.md)

</details>



This document provides information about community resources, support channels, and contribution guidelines for the X-Attention framework and HunyuanVideo system. This covers how to get help, report issues, contribute to the project, and participate in the development community.

For installation and setup instructions, see [Installation and Setup](#5). For development environment configuration, see [Development and Configuration](#6).

## Support Channels

The X-Attention project provides several channels for obtaining support and engaging with the community.

### GitHub Issues and Discussions

The primary support channel is through the GitHub repository's issue tracking system. Users can report bugs, request features, and seek technical assistance through GitHub Issues.

```mermaid
graph TD
    USER["User Need"]
    BUG_REPORT["Bug Report"]
    FEATURE_REQUEST["Feature Request"]
    QUESTION["Technical Question"]
    
    GITHUB_ISSUES["GitHub Issues"]
    GITHUB_DISCUSSIONS["GitHub Discussions"]
    
    MAINTAINERS["Project Maintainers"]
    COMMUNITY["Community Contributors"]
    
    USER --> BUG_REPORT
    USER --> FEATURE_REQUEST
    USER --> QUESTION
    
    BUG_REPORT --> GITHUB_ISSUES
    FEATURE_REQUEST --> GITHUB_ISSUES
    QUESTION --> GITHUB_DISCUSSIONS
    
    GITHUB_ISSUES --> MAINTAINERS
    GITHUB_DISCUSSIONS --> COMMUNITY
    GITHUB_DISCUSSIONS --> MAINTAINERS
    
    MAINTAINERS --> USER
    COMMUNITY --> USER
```

**Support Workflow for X-Attention Framework**

Sources: Repository structure and standard GitHub practices

### Issue Categories

| Issue Type | Description | Target Audience |
|------------|-------------|-----------------|
| Bug Reports | Problems with `Xattention_prefill`, `xattn_estimate`, or kernel functions | Users experiencing runtime errors |
| Performance Issues | Inefficiencies in `block_sparse_attn_func` or Triton kernels | Performance-sensitive applications |
| Integration Problems | Issues with HunyuanVideo attention mechanisms | Video generation pipeline users |
| Documentation | Clarifications needed for API reference or usage examples | New users and integrators |

## Community Resources

### HunyuanVideo Discussion Group

The HunyuanVideo system has a dedicated WeChat discussion group for Chinese-speaking users.

[eval/HunyuanVideo/assets/WECHAT.md:1-8]()

This group focuses on:
- HunyuanVideo usage and troubleshooting
- Video generation pipeline discussions
- XAttention integration in video processing contexts

### Research Community

The project serves both academic researchers and industry practitioners working on:
- Long-context attention mechanisms
- Sparse attention algorithms
- Video generation with transformer models
- Efficient inference optimization

## Contributing Guidelines

### Code Contributions

Contributors should follow the established codebase structure when submitting changes.

```mermaid
graph LR
    CONTRIBUTOR["Contributor"]
    
    subgraph "Contribution Areas"
        XATTN_CORE["xattention/ Core Functions"]
        HUNYUAN_MODULES["hunyuan_video/ Modules"]
        EVAL_SCRIPTS["eval/ Benchmarks"]
        KERNELS["xattention/kernels/"]
    end
    
    subgraph "Development Process"
        FORK["Fork Repository"]
        BRANCH["Create Feature Branch"]
        IMPLEMENT["Implement Changes"]
        TEST["Run Tests"]
        PR["Submit Pull Request"]
    end
    
    CONTRIBUTOR --> FORK
    FORK --> BRANCH
    BRANCH --> IMPLEMENT
    
    IMPLEMENT --> XATTN_CORE
    IMPLEMENT --> HUNYUAN_MODULES
    IMPLEMENT --> EVAL_SCRIPTS
    IMPLEMENT --> KERNELS
    
    IMPLEMENT --> TEST
    TEST --> PR
```

**Contribution Workflow for X-Attention Codebase**

Sources: Repository structure analysis

### Testing Requirements

All contributions should maintain compatibility with existing evaluation frameworks:

| Component | Test Requirements |
|-----------|------------------|
| `xattention/` functions | Must pass `eval/run_demo.sh` validation |
| Kernel modifications | Verify Triton and PyTorch fallback compatibility |
| HunyuanVideo changes | Run `eval/HunyuanVideo/` evaluation scripts |
| Performance changes | Execute `eval/attention_speedup.py` benchmarks |

### Code Style and Standards

- Follow existing patterns in `xattention/xattn.py` for core functions
- Maintain consistency with HunyuanVideo module structure in `hunyuan_video/`
- Document new functions with appropriate docstrings
- Include type hints where applicable

## Issue Reporting

### Bug Report Template

When reporting bugs, include the following information:

1. **Environment Details**
   - Python version
   - PyTorch version
   - CUDA version (for GPU issues)
   - Triton version (for kernel issues)

2. **Reproduction Steps**
   - Minimal code example
   - Input data characteristics (sequence length, batch size)
   - Configuration parameters used

3. **Expected vs Actual Behavior**
   - Expected output from `Xattention_prefill`
   - Actual error messages or incorrect results

4. **Context Information**
   - Whether using standalone XAttention or HunyuanVideo integration
   - Specific attention configuration (τ values, S parameters)

### Performance Issues

For performance-related reports, include:
- Benchmark comparison with baseline attention mechanisms
- Memory usage profiles
- Timing measurements for different sequence lengths
- Hardware specifications

Sources: [eval/HunyuanVideo/assets/WECHAT.md:1-8]()

## Development Community

### Maintainer Response

The project maintainers monitor GitHub Issues and aim to provide timely responses to:
- Critical bugs affecting core functionality
- Security issues
- Documentation clarifications
- Feature requests aligned with project goals

### Community Contributions

The development community welcomes contributions in several areas:

| Area | Contribution Type | Skills Required |
|------|------------------|-----------------|
| Core Algorithm | `xattn_estimate` improvements | Attention mechanism expertise |
| Kernel Optimization | Triton kernel enhancements | GPU programming, CUDA |
| Integration | New model support | Transformer architecture knowledge |
| Evaluation | Additional benchmarks | ML evaluation methodology |
| Documentation | Usage examples | Technical writing |

### Research Collaboration

Researchers using X-Attention in academic work are encouraged to:
- Share evaluation results and comparisons
- Propose algorithmic improvements
- Contribute new benchmark datasets
- Collaborate on publications

The project aims to maintain compatibility with ongoing research while providing stable interfaces for production use.

---

