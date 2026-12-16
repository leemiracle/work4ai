<!-- source: DeepWiki mcp.deepwiki.com · repo datawhalechina/llm-cookbook · page 6 Contributing to the Project · fetched 2026-11-19 -->

# Contributing to the Project

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides guidelines for contributors who want to help translate, adapt, or expand the LLM Cookbook materials. For information about how to set up your environment to use the course materials, see [Setting Up Your Environment](#5).

## Table of Contents

- [Overview](#overview)
- [Ways to Contribute](#ways-to-contribute)
- [Contribution Workflow](#contribution-workflow)
- [Content Guidelines](#content-guidelines)
- [Translation Guidelines](#translation-guidelines)
- [Code and Technical Standards](#code-and-technical-standards)
- [Community and Communication](#community-and-communication)

## Overview

The LLM Cookbook project aims to provide a comprehensive set of learning materials for Chinese developers interested in Large Language Models. Contributions help expand the project's scope, improve its quality, and keep content up-to-date with the rapidly evolving field of LLMs.

Sources: [README.md:5-11]()

## Ways to Contribute

There are several ways you can contribute to the LLM Cookbook:

1. **Course translation and adaptation**: Translate and adapt Andrew Ng's LLM courses that aren't yet covered
2. **Content improvement**: Enhance existing materials with better explanations or examples
3. **Code examples**: Provide alternative implementations or fix issues in notebook examples
4. **Documentation**: Improve documentation, fix typos, or clarify instructions
5. **Bug fixes**: Fix issues in the course notebooks or documentation

Sources: [README.md:11-11](), [README.md:19-25]()

## Contribution Workflow

The diagram below illustrates the standard workflow for contributing to the LLM Cookbook project:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone to Local Machine"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Test Changes"]
    E --> F["Commit Changes"]
    F --> G["Push to Fork"]
    G --> H["Create Pull Request"]
    H --> I["Address Review Feedback"]
    I --> J["PR Merged"]
    
    style A stroke-width:2px
    style J stroke-width:2px
```

### Detailed Steps:

1. **Fork the repository**: Create your own copy of the repository on GitHub
2. **Clone to local machine**: Download your fork to your local development environment
3. **Create a feature branch**: Create a new branch for your specific contribution
4. **Make changes**: Implement your contribution following the guidelines in this document
5. **Test changes**: Ensure your changes work correctly and do not break existing functionality
6. **Commit and push**: Push your changes to your forked repository
7. **Create a pull request**: Submit your changes for review
8. **Address feedback**: Respond to review comments and make necessary changes
9. **PR merged**: Once approved, your contribution will be merged into the main project

Sources: [README.md:11-11]()

## Project Structure

Understanding the project structure will help you locate where your contributions should be placed:

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["llm-cookbook"]
        Root --> Content["content/"]
        Root --> Docs["docs/"]
        Root --> Figures["figures/"]
        
        Content --> Required["required_courses/"]
        Content --> Elective["elective_courses/"]
        
        Required --> PE["prompt_engineering/"]
        Required --> CS["chatgpt_api_systems/"]
        Required --> LC["langchain_intro/"]
        Required --> LCD["langchain_chat_data/"]
        
        Elective --> AP["advanced_prompting/"]
        Elective --> Agents["agents_tools/"]
        Elective --> RAG["rag_techniques/"]
        Elective --> Other["other_courses/"]
    end
    
    subgraph "File Types"
        NB["Jupyter Notebooks (.ipynb)"]
        MD["Documentation (.md)"]
        IMG["Images (.jpg, .png)"]
    end
```

### Key Directories:

- **content/**: Contains the Jupyter notebooks with executable code examples
  - Most active development happens here
  - Organized by course categories and topics
- **docs/**: Contains Markdown files optimized for online reading
  - Used primarily for required courses
- **figures/**: Contains images and diagrams used in documentation

Sources: [README.md:74-80]()

## Content Guidelines

When contributing new content or adapting existing courses, follow these guidelines:

1. **Follow existing course structure**: Maintain consistency with the existing course format
2. **Bilingual content**: Provide both Chinese and English content where possible
3. **Practical examples**: Include working code examples that run in Jupyter notebooks
4. **Clear explanations**: Explanations should be concise and beginner-friendly
5. **Reference original material**: Properly cite the original source material

For new course contributions, examine the existing courses in the repository to understand the expected format and structure.

Sources: [README.md:36-62]()

## Translation Guidelines

When translating course materials, keep these principles in mind:

1. **Maintain technical accuracy**: Ensure technical terms are correctly translated
2. **Cultural adaptation**: Adapt examples to be relevant to Chinese developers where appropriate
3. **Consistent terminology**: Use consistent translations for technical terms throughout the project
4. **Preserve code examples**: Keep code examples functional after translation
5. **Test all examples**: Verify that translated code examples run correctly

The table below shows examples of consistent terminology translation:

| English Term | Chinese Translation |
|--------------|---------------------|
| Prompt Engineering | 提示工程 |
| Fine-tuning | 微调 |
| Retrieval Augmented Generation | 检索增强生成 |
| Chain-of-Thought | 思维链 |
| Vector Database | 向量数据库 |

Sources: [README.md:25-25](), [README.md:47-62]()

## Code and Technical Standards

When contributing code examples or technical content:

1. **Python compatibility**: Code should be compatible with Python 3.8+
2. **Notebook format**: Use Jupyter Notebooks for interactive examples
3. **Dependencies**: Document all required dependencies
4. **API keys**: Use placeholders for API keys, never commit actual keys
5. **Code comments**: Include bilingual comments for complex code sections
6. **Error handling**: Include proper error handling in code examples

Sources: [README.md:38-44]()

## Community and Communication

### Core Team Structure

The LLM Cookbook is maintained by a team of contributors from Datawhale and the broader community:

```mermaid
graph TD
    subgraph "Project Leadership"
        PL["Project Leads"]
        PF["Project Founders"]
    end
    
    subgraph "Content Creation"
        EC["Education Content Creators"]
        TC["Technical Content Creators"]
        TR["Translators"]
    end
    
    subgraph "Technical Support"
        TechS["Technical Support"]
    end
    
    PL --- EC
    PL --- TC
    PF --- PL
    EC --- TR
    TC --- TechS
```

### Getting Help

If you need assistance with your contribution:

1. **Open an issue**: For questions or problems with the repository
2. **Contact Datawhale**: Through their official channels for broader questions
3. **Review existing PRs**: See examples of successful contributions

Sources: [README.md:84-113](), [README.md:135-140]()

## Recognition for Contributors

All contributors to the LLM Cookbook are recognized in the project's README.md. Your contribution, once merged, will be acknowledged and your GitHub profile will be added to the contributors list.

Sources: [README.md:84-127]()

## License Information

All contributions to the LLM Cookbook must comply with the CC BY-NC-SA 4.0 license. By submitting a contribution, you agree that your work will be released under this license.

Sources: [README.md:142-143]()