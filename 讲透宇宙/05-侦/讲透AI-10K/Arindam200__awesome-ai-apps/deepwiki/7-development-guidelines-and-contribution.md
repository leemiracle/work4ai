<!-- source: DeepWiki mcp.deepwiki.com · repo Arindam200/awesome-ai-apps · page 7 Development Guidelines and Contribution · fetched 2026-11-19 -->

# Development Guidelines and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)

</details>



This document provides comprehensive guidelines for contributing to the awesome-ai-apps repository, including project structure, contribution workflow, code standards, and pull request requirements. It serves as the primary reference for developers looking to add new AI applications, enhance existing ones, or improve the overall codebase.

For specific information about individual AI agent implementations, see the framework-specific sections: [Advanced AI Agents](#2), [MCP Agents](#3), [RAG Applications](#4), and [Simple AI Agents](#5). For getting started with specific frameworks, see [Starter Templates](#6).

## Repository Structure and Organization

The awesome-ai-apps repository follows a hierarchical structure designed to categorize AI applications by complexity and purpose. The main organizational structure maps directly to filesystem directories and affects how contributions are processed.

### Directory Structure Diagram

```mermaid
graph TD
    subgraph "awesome-ai-apps Repository"
        ROOT["awesome-ai-apps/"]
        
        subgraph "Primary Application Categories"
            ADV["@advance_ai_agents/"]
            MCP["@mcp_ai_agents/"]
            RAG["@rag_apps/"]
            START["@starter_ai_agents/"]
        end
        
        subgraph "Advanced AI Agents Directory"
            CAND["candidate_analyser/"]
            JOB["job_finder_agent/"]
        end
        
        subgraph "MCP AI Agents Directory"
            GITHUB_MCP["github_mcp_agent/"]
            COUCH_MCP["couchbase_mcp_server/"]
            LANG_MCP["langchain_langgraph_mcp/"]
        end
        
        subgraph "RAG Applications Directory"
            PDF_RAG["pdf_rag_analyser/"]
            RESUME["resume_optimizer/"]
            LLAMA_RAG["llamaindex_rag_starter/"]
        end
        
        subgraph "Starter AI Agents Directory"
            AGNO_EX["agno_examples/"]
            HITL["human_in_the_loop_agent/"]
            NEWS["newsletter_agent/"]
            REASON["reasoning_agent/"]
            CAL["calendar_agent/"]
            AGNO_START["agno_starter/"]
            CREW["crewai_starter/"]
            LLAMA_START["llamaindex_starter/"]
            OPENAI_START["openai_agents_sdk/"]
        end
        
        subgraph "Infrastructure Files"
            PR_TEMPLATE[".github/PULL_REQUEST_TEMPLATE.md"]
            README["README.md"]
        end
    end
    
    ROOT --> ADV
    ROOT --> MCP
    ROOT --> RAG
    ROOT --> START
    ROOT --> PR_TEMPLATE
    ROOT --> README
    
    ADV --> CAND
    ADV --> JOB
    
    MCP --> GITHUB_MCP
    MCP --> COUCH_MCP
    MCP --> LANG_MCP
    
    RAG --> PDF_RAG
    RAG --> RESUME
    RAG --> LLAMA_RAG
    
    START --> AGNO_EX
    START --> HITL
    START --> NEWS
    START --> REASON
    START --> CAL
    START --> AGNO_START
    START --> CREW
    START --> LLAMA_START
    START --> OPENAI_START
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:14]()

### Project Categorization Matrix

| Category | Directory | Complexity Level | Typical Features |
|----------|-----------|------------------|------------------|
| Advanced AI Agents | `@advance_ai_agents` | High | Multi-tool integration, complex workflows, production-ready |
| MCP AI Agents | `@mcp_ai_agents` | Medium-High | Protocol-based, standardized interfaces, external system integration |
| RAG Applications | `@rag_apps` | Medium | Document processing, vector storage, retrieval systems |
| Starter AI Agents | `@starter_ai_agents` | Low-Medium | Framework examples, learning templates, simple workflows |

Sources: [.github/PULL_REQUEST_TEMPLATE.md:14]()

## Contribution Workflow

The contribution process follows a structured workflow designed to maintain code quality and ensure proper categorization of new AI applications.

### Pull Request Workflow Diagram

```mermaid
flowchart TD
    START["Developer starts contribution"]
    
    subgraph "Pre-Development Phase"
        CHOOSE["Choose target directory"]
        NAME["Define project name with underscores"]
        PLAN["Plan technical implementation"]
    end
    
    subgraph "Development Phase"
        CODE["Implement AI application"]
        README["Create comprehensive README.md"]
        DEPS["Define requirements.txt"]
        TEST["Test implementation"]
    end
    
    subgraph "Pull Request Phase"
        CREATE_PR["Create pull request using template"]
        FILL_TEMPLATE["Fill PULL_REQUEST_TEMPLATE.md"]
        REVIEW["Code review process"]
        MERGE["Merge to main branch"]
    end
    
    subgraph "Template Sections"
        TYPE_CHANGE["Type of Change checklist"]
        PROJECT_DETAILS["Project Details section"]
        TECH_DETAILS["Technical Details section"]
        INSTALL_STEPS["Installation Steps"]
        USAGE_EX["Usage Examples"]
        CHECKLIST["Completion Checklist"]
    end
    
    START --> CHOOSE
    CHOOSE --> NAME
    NAME --> PLAN
    PLAN --> CODE
    CODE --> README
    README --> DEPS
    DEPS --> TEST
    TEST --> CREATE_PR
    CREATE_PR --> FILL_TEMPLATE
    
    FILL_TEMPLATE --> TYPE_CHANGE
    FILL_TEMPLATE --> PROJECT_DETAILS
    FILL_TEMPLATE --> TECH_DETAILS
    FILL_TEMPLATE --> INSTALL_STEPS
    FILL_TEMPLATE --> USAGE_EX
    FILL_TEMPLATE --> CHECKLIST
    
    CHECKLIST --> REVIEW
    REVIEW --> MERGE
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-80]()

## Pull Request Standards

The repository uses a comprehensive pull request template to ensure consistency and completeness of contributions. The template enforces specific standards for documentation, code organization, and testing.

### Required Pull Request Components

| Section | Purpose | Requirements |
|---------|---------|--------------|
| Type of Change | Categorize contribution | Project Addition, Bug Fix, Feature Implementation, Documentation Update |
| Project Details | Basic project information | Descriptive name with underscores, target directory selection |
| Technical Details | Implementation specifics | Primary language/framework, dependencies, API requirements |
| Installation Steps | Setup instructions | Step-by-step bash commands |
| Usage Examples | Code demonstrations | Python code snippets |
| Testing Done | Quality assurance | Description of testing methodology |
| Checklist | Completion verification | 10-item verification checklist |

Sources: [.github/PULL_REQUEST_TEMPLATE.md:3-76]()

### Project Naming Convention

Projects must follow the underscore naming convention as specified in the pull request template. Examples of proper naming:

- `candidate_analyser` ✓
- `job_finder_agent` ✓
- `pdf_rag_analyser` ✓
- `github_mcp_agent` ✓

Sources: [.github/PULL_REQUEST_TEMPLATE.md:13,66]()

### Mandatory Checklist Items

The pull request template includes a comprehensive checklist that must be completed before submission:

```mermaid
graph TD
    subgraph "Pre-Submission Checklist"
        NAMING["Project name follows underscore convention"]
        DIRECTORY["Added to correct directory"]
        README_CHECK["Includes comprehensive README.md"]
        STRUCTURE["Follows project structure conventions"]
        DEPS_LIST["Dependencies in requirements.txt"]
        DOCS["Appropriate documentation added"]
        FORMAT["Code properly formatted and linted"]
        TESTS["Necessary tests added"]
        NO_BREAK["No breaking changes introduced"]
        DOCS_UPDATE["Documentation updated if necessary"]
    end
    
    NAMING --> DIRECTORY
    DIRECTORY --> README_CHECK
    README_CHECK --> STRUCTURE
    STRUCTURE --> DEPS_LIST
    DEPS_LIST --> DOCS
    DOCS --> FORMAT
    FORMAT --> TESTS
    TESTS --> NO_BREAK
    NO_BREAK --> DOCS_UPDATE
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:66-75]()

## Development Guidelines

### Code Organization Standards

Each AI application must be self-contained within its designated directory and follow consistent organizational patterns:

1. **Project Structure**: Each project directory must contain:
   - `README.md` with comprehensive documentation
   - `requirements.txt` with all dependencies
   - Main application files
   - Configuration files if applicable

2. **Documentation Requirements**: README files must include:
   - Project description and purpose
   - Installation instructions
   - Usage examples
   - API requirements and setup
   - Dependencies and their versions

3. **Dependency Management**: All Python dependencies must be specified in `requirements.txt` with version constraints where appropriate.

Sources: [.github/PULL_REQUEST_TEMPLATE.md:68,70]()

### Technical Implementation Standards

Contributions must adhere to specific technical standards:

| Aspect | Requirement | Validation |
|--------|-------------|------------|
| Language/Framework | Must be specified in PR template | Required field in Technical Details |
| Dependencies | Listed in requirements.txt | Checklist verification |
| API Requirements | Documented in README | Technical Details section |
| Code Formatting | Properly formatted and linted | Checklist item |
| Testing | Appropriate tests included | Checklist verification |

Sources: [.github/PULL_REQUEST_TEMPLATE.md:24-29,72-73]()

### Directory Assignment Guidelines

New projects must be assigned to the appropriate directory based on their complexity and purpose:

- **@advance_ai_agents**: Multi-tool integration, complex workflows, production-ready applications
- **@mcp_ai_agents**: Protocol-based agents using Model Context Protocol standards
- **@rag_apps**: Document processing and retrieval-augmented generation applications
- **@starter_ai_agents**: Framework examples, learning templates, and simple implementations

Sources: [.github/PULL_REQUEST_TEMPLATE.md:14]()

## Quality Assurance and Testing

### Testing Requirements

Contributors must document their testing methodology in the pull request template. The testing section requires:

1. Description of testing approach
2. Test cases covered
3. Verification of functionality
4. Integration testing if applicable

### Code Quality Standards

The repository enforces code quality through:

- **Formatting**: Code must be properly formatted and linted
- **Documentation**: Comprehensive documentation required
- **Dependencies**: All dependencies properly declared
- **Structure**: Consistent project structure across applications

Sources: [.github/PULL_REQUEST_TEMPLATE.md:49-52,72]()

## Contribution Process Summary

To contribute to the awesome-ai-apps repository:

1. **Plan**: Choose appropriate directory and follow naming conventions
2. **Develop**: Implement AI application with proper structure
3. **Document**: Create comprehensive README and documentation
4. **Test**: Verify functionality and document testing approach
5. **Submit**: Use pull request template with complete information
6. **Review**: Address feedback and complete checklist verification

The structured approach ensures consistency across the repository while maintaining high quality standards for all AI applications and frameworks represented in the codebase.

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-80]()

---

