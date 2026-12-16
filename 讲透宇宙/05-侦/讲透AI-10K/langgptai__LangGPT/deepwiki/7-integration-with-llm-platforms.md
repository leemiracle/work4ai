<!-- source: DeepWiki mcp.deepwiki.com · repo langgptai/LangGPT · page 7 Integration with LLM Platforms · fetched 2026-11-19 -->

# Integration with LLM Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/PPT_Agents_LangGPT.pdf](Docs/PPT_Agents_LangGPT.pdf)
- [LangGPT/ChatGPT3.5.txt](LangGPT/ChatGPT3.5.txt)
- [LangGPT/ChatGPT35.json](LangGPT/ChatGPT35.json)
- [LangGPT/ChatGPT4.txt](LangGPT/ChatGPT4.txt)
- [LangGPT/Claude2.txt](LangGPT/Claude2.txt)
- [README.md](README.md)
- [README_ja.md](README_ja.md)
- [README_zh.md](README_zh.md)

</details>



This document explains how the LangGPT framework integrates with various Large Language Model (LLM) platforms. It covers supported platforms, platform-specific implementations, and best practices for using LangGPT with different LLMs.

## Overview

LangGPT is designed as a model-agnostic framework for creating structured prompts, but the effectiveness of these prompts can vary depending on the capabilities of the underlying LLM. This page details how to use LangGPT with various LLM platforms, including platform-specific adaptations and optimizations.

### LangGPT Integration Architecture

The following diagram illustrates how LangGPT interfaces with different LLM platforms:

```mermaid
graph LR
    subgraph "LangGPT Framework"
        "Templates"["Role Templates"]
        "Variables"["Variables"]
        "Commands"["Commands"]
        "Reminders"["Reminders"]
    end
    
    subgraph "Language Models"
        "GPT4"["GPT-4"]
        "GPT35"["GPT-3.5"]
        "Claude"["Claude"]
        "Others"["Other LLMs"]
    end
    
    "Templates" -->|"Input"| "GPT4"
    "Variables" -->|"Enhance"| "GPT4"
    "Commands" -->|"Control"| "GPT4"
    
    "Templates" -->|"Input"| "GPT35"
    "Templates" -->|"Input"| "Claude"
    "Templates" -->|"Input"| "Others"
    
    "GPT4" -->|"Output"| "Results4"["High-quality responses"]
    "GPT35" -->|"Output"| "Results35"["Variable quality responses"]
    "Claude" -->|"Output"| "ResultsC"["Good responses"]
    "Others" -->|"Output"| "ResultsO"["Limited support"]
```

Sources: [README.md:193-219]()

## Supported LLM Platforms

LangGPT officially supports several LLM platforms with varying degrees of compatibility and performance.

### Platform Compatibility Matrix

| Platform | Compatibility | Performance | Implementation Files |
|----------|---------------|-------------|----------------------|
| GPT-4    | Excellent     | Excellent   | LangGPT/ChatGPT4.txt |
| GPT-3.5  | Good          | Variable    | LangGPT/ChatGPT3.5.txt, LangGPT/ChatGPT35.json |
| Claude   | Good          | Good        | LangGPT/Claude2.txt |
| Other LLMs | Limited     | Varies      | No specific implementation |

Sources: [README.md:75-76](), [LangGPT/ChatGPT4.txt](), [LangGPT/ChatGPT3.5.txt](), [LangGPT/ChatGPT35.json](), [LangGPT/Claude2.txt]()

## Platform-Specific Implementations

LangGPT provides tailored implementations for different LLM platforms to optimize performance based on each platform's capabilities.

### From Natural Language to Platform-Specific Prompts

```mermaid
graph TB
    "UserRequest"["User's Natural Language Request"] --> "LangGPTFramework"["LangGPT Framework"]
    
    "LangGPTFramework" --> "RoleTemplate"["Role Template Structure"]
    "RoleTemplate" --> "ProfileSection"["Profile Section"]
    "RoleTemplate" --> "RulesSection"["Rules Section"]
    "RoleTemplate" --> "WorkflowSection"["Workflow Section"] 
    "RoleTemplate" --> "InitializationSection"["Initialization Section"]
    
    "ProfileSection" --> "GPT4Format"["GPT-4 Format (Markdown)"]
    "RulesSection" --> "GPT4Format"
    "WorkflowSection" --> "GPT4Format"
    "InitializationSection" --> "GPT4Format"
    
    "ProfileSection" --> "GPT35Format"["GPT-3.5 Format (Numbered List/JSON)"]
    "RulesSection" --> "GPT35Format"
    "WorkflowSection" --> "GPT35Format"
    "InitializationSection" --> "GPT35Format"
    
    "ProfileSection" --> "ClaudeFormat"["Claude Format (Modified Markdown)"]
    "RulesSection" --> "ClaudeFormat"
    "WorkflowSection" --> "ClaudeFormat"
    "InitializationSection" --> "ClaudeFormat"
    
    "GPT4Format" --> "GPT4API"["OpenAI GPT-4 API"]
    "GPT35Format" --> "GPT35API"["OpenAI GPT-3.5 API"]
    "ClaudeFormat" --> "ClaudeAPI"["Anthropic Claude API"]
```

Sources: [LangGPT/ChatGPT4.txt](), [LangGPT/ChatGPT3.5.txt](), [LangGPT/ChatGPT35.json](), [LangGPT/Claude2.txt]()

### GPT-4 Implementation

GPT-4 provides the best support for LangGPT's structured prompts, with robust handling of all core features:

- Full Markdown-based Role template structure
- Advanced support for variables in angle brackets (`<variable>`)
- Comprehensive command handling
- Excellent context tracking for complex prompts

```
# Role: Your_Role_Name

## Profile

- Author: YZFly
- Version: 0.1
- Language: English
- Description: Role description

## Rules
1. Rule 1
2. Rule 2

## Workflow
1. Step 1
2. Step 2

## Initialization
As a/an <Role>, you must follow the <Rules>, you must talk to user in default <Language>, you must greet the user.
```

Sources: [LangGPT/ChatGPT4.txt:82-132]()

### GPT-3.5 Implementation

GPT-3.5 requires adaptations to the prompt structure for optimal performance:

- Simplified format with numbered sections instead of Markdown headers
- Variables use double curly braces (`{{variable}}`) instead of angle brackets
- More explicit instructions with less complexity
- Available in both text and JSON formats

```
1.Expert: Your_Role_Name
2.Profile:
- Author: YZFly
- Version: 1.0
- Language: English
- Description: Role description
3.Skills:
- Skill 1
- Skill 2
```

Sources: [LangGPT/ChatGPT3.5.txt:1-11](), [LangGPT/ChatGPT35.json:1-54]()

### Claude Implementation

Claude implementation uses a modified Markdown structure:

- Maintains Markdown headers but with a flatter structure
- Includes explicit `OutputFormat` section not present in other implementations
- Different initialization format optimized for Claude's processing

```
# Role: Your_Role_Name
1. Rule 1
2. Rule 2

## Profile:
- Author: YZFly
- Version: 1.0
- Language: English
- Description: Role description

## Constrains:
1. Constraint 1
2. Constraint 2
```

Sources: [LangGPT/Claude2.txt:1-22]()

## Tools Integration

LangGPT supports integration with various platform-specific tools that extend the functionality of prompts. These tools are particularly well-supported in the GPT-4 implementation.

### Supported Tools

| Tool | Description | Platform Support |
|------|-------------|------------------|
| `browser` | Web browsing, search, and page interaction | GPT-4 (full), GPT-3.5 (limited) |
| `python` | Python code execution in Jupyter-like environment | GPT-4 (full), GPT-3.5 (limited) |
| `dalle` | Image generation based on text descriptions | GPT-4 (full), GPT-3.5 (limited) |

Sources: [README.md:167-186](), [LangGPT/ChatGPT4.txt:111-130]()

### Tool Implementation Example

```
## Tools

### browser
You have the tool `browser` with these functions:
- Issues a query to a search engine and displays the results.
- Opens the webpage with the given id, displaying it.
- Returns to the previous page and displays it.
- Scrolls up or down in the open webpage by the given amount.
- Opens the given URL and displays it.
- Stores a text span from an open webpage. Specifies a text span by a starting int `line_start` and an (inclusive) ending int `line_end`. To quote a single line, use `line_start` = `line_end`.
```

Sources: [README.md:167-175](), [LangGPT/ChatGPT4.txt:111-118]()

## Best Practices for Platform Integration

### GPT-4 Best Practices

- Use the complete Markdown-based Role template structure
- Leverage all advanced features including variables, commands, and reminders
- Utilize tools when needed for enhanced capabilities
- Start with GPT-4 for initial prompt development before adapting to other platforms

### GPT-3.5 Best Practices

- Use the simplified template structure (either text-based or JSON-based)
- Reduce complexity in instructions and keep prompts more straightforward
- Limit the use of advanced features that may not be well-supported
- Consider token limitations when designing prompts
- Test prompts thoroughly as performance can be variable

### Claude Best Practices

- Use the Claude-specific adaptation with its modified Markdown structure
- Include explicit formatting instructions in the `OutputFormat` section
- Be more explicit in instructions compared to GPT-4
- Avoid complex nested structures that might be misinterpreted

### General Integration Tips

1. **Platform Selection**: Choose the appropriate platform based on your use case, considering the trade-offs between performance and cost.

2. **Prompt Testing**: Test your prompts across multiple platforms to identify platform-specific issues.

3. **Graceful Degradation**: Design prompts that degrade gracefully on less capable platforms.

4. **Version Compatibility**: Be aware of platform version changes that might affect prompt performance.

5. **Token Management**: Consider the token limits of different platforms when designing complex prompts.

Sources: [README.md:74-76](), [README.md:158-165]()

## Platform-Specific Versions of LangGPT

LangGPT provides specialized versions optimized for different platforms through GPTs:

- [LangGPT GPTs](https://chat.openai.com/g/g-Apzuylaqk-langgpt) - Full version for GPT-4
- [LangGPT Helper for GPT-3.5](https://chat.openai.com/g/g-YKe3gmydD-promptgpt) - Optimized for GPT-3.5

These specialized versions include platform-specific optimizations to ensure the best possible performance on each platform.

Sources: [README.md:67-68]()

## Future Integration Plans

According to the development roadmap, future LangGPT releases aim to improve cross-platform integration with:

- Better support for JSON/YAML formats to facilitate programmatic development
- Enhanced prompt chain capabilities for multi-role and multi-platform scenarios
- Advanced features for newer LLM capabilities (longer context windows, better memory, etc.)

Sources: [README.md:316-324]()