<!-- source: DeepWiki mcp.deepwiki.com · repo NirDiamant/GenAI_Agents · page 10 Contributing Guide · fetched 2026-11-13 -->

# Contributing Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/FUNDING.yml](.github/FUNDING.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This guide documents the technical requirements and workflow for contributing to the GenAI Agents repository, including notebook structure standards, file organization, and code quality requirements.

## Community Participation

The repository maintains an active Discord community for discussing agent implementations, framework patterns, and technical challenges.

### Discord Server Access

Join the community at: `https://discord.gg/cA6Aa4uyDX`

Contributors use the Discord server to:
- Discuss agent implementation approaches
- Request feedback on pull requests
- Collaborate on complex multi-agent patterns
- Share framework-specific knowledge (LangGraph, AutoGen, PydanticAI, MCP)

Sources: [CONTRIBUTING.md:5-11]()
</thinking>

## Contribution Workflow

The standard contribution process follows this pattern:

```mermaid
graph TD
    A["Fork Repository"] --> B["Create Branch from main"]
    B --> C["Implement in all_agents_tutorials/"]
    C --> D["Update README.md"]
    D --> E["Update README Table"]
    E --> F["Test Notebook Execution"]
    F --> G["Clear Cell Outputs"]
    G --> H["Commit Changes"]
    H --> I["Sync with main Branch"]
    I --> J["Submit Pull Request"]
```

Sources: [CONTRIBUTING.md:30-39]()

## Contribution Types

| Type | Scope | Examples |
|------|-------|----------|
| New Agent Notebooks | Add implementations in `all_agents_tutorials/` | Novel workflow patterns, framework tutorials, specialized agents |
| Notebook Enhancements | Improve existing `.ipynb` files | Add comparison metrics, enhance explanations, update deprecated APIs |
| Bug Fixes | Code or documentation corrections | Fix broken imports, correct cell execution order, update framework versions |
| Documentation | Markdown content improvements | README updates, code comments, architecture explanations |
| Issue Reports | GitHub Issues or Discord discussions | Bug reports, feature requests, implementation questions |

Sources: [CONTRIBUTING.md:13-24]()

## File Organization Requirements

### Repository Structure

New agent implementations must follow the established directory structure:

```mermaid
graph TD
    Root["GenAI_Agents/"] --> Tutorials["all_agents_tutorials/"]
    Root --> Images["images/"]
    Root --> README["README.md"]
    Root --> Contributing["CONTRIBUTING.md"]
    
    Tutorials --> Notebook1["simple_conversational_agent.ipynb"]
    Tutorials --> Notebook2["car_buyer_agent.ipynb"]
    Tutorials --> NotebookN["your_new_agent.ipynb"]
    
    Images --> SVG1["simple-conversational-agent.svg"]
    Images --> SVG2["car-buyer-agent.svg"]
    Images --> SVGN["your-new-agent.svg"]
    
    NotebookN -.references.-> SVGN
```

Sources: [CONTRIBUTING.md:41-77]()

### Issue Reporting

For bugs or feature requests:
1. Create GitHub Issue with reproduction steps and environment details
2. Discuss in Discord `#issues` or `#feature-requests` channels for community input

Sources: [CONTRIBUTING.md:26-28]()

## Adding New Agent Implementations

### Implementation Checklist

```mermaid
graph TD
    A["Create .ipynb in all_agents_tutorials/"] --> B["Add Architecture Diagram"]
    B --> C["Update README.md Section"]
    C --> D["Update README.md Table"]
    D --> E["Renumber Subsequent Entries"]
    E --> F["Test Notebook Execution"]
    F --> G["Clear Outputs"]
    G --> H["Submit PR"]
```

Sources: [CONTRIBUTING.md:41-77]()

### README.md Updates

#### List Format

Add your agent to README.md using this exact format:

```markdown
### [Number]. [Your Agent Name 🏷️](https://github.com/NirDiamant/GenAI_Agents/blob/main/all_agents_tutorials/your_file_name.ipynb)
```

**Example**:
```markdown
### 15. [Smart Product Buyer AI Agent 🛒](https://github.com/NirDiamant/GenAI_Agents/blob/main/all_agents_tutorials/car_buyer_agent.ipynb)
```

Sources: [CONTRIBUTING.md:46-55]()

#### Table Format

Add a row to the README.md table with these columns:

| Column | Content | Example |
|--------|---------|---------|
| Number | Sequential number | `15` |
| Category | Emoji + category label | `🌟 **Advanced**` |
| Agent Name | Linked notebook name | `[Smart Product Buyer AI Agent](all_agents_tutorials/car_buyer_agent.ipynb)` |
| Framework | Primary framework used | `LangGraph` |
| Key Features | Comma-separated capabilities | `Web scraping, filter building, product comparison` |

**Table Entry Example**:
```markdown
| 15 | 🌟 **Advanced** | [Smart Product Buyer AI Agent](all_agents_tutorials/car_buyer_agent.ipynb) | LangGraph | Web scraping, filter building, product comparison |
```

After adding your entry, **increment all subsequent agent numbers** in both the list and table.

Sources: [CONTRIBUTING.md:56-77]()

### Category Classification

| Category | Emoji | Criteria | Examples |
|----------|-------|----------|----------|
| Beginner | 🌱 | Basic LLM calls, simple tool use, <100 lines | `simple_conversational_agent.ipynb` |
| Intermediate | 🌿 | State management, multi-step workflows | `data_analysis_agent.ipynb` |
| Advanced | 🌟 | Complex state machines, external APIs | `car_buyer_agent.ipynb`, `contract_analysis_agent.ipynb` |
| Expert | 🚀 | Multi-agent systems, custom frameworks | `research_team_autogen.ipynb` |
| Framework Tutorial | 📚 | Framework-specific patterns | `langgraph_tutorial.ipynb`, `pydanticai_tutorial.ipynb` |

Sources: [CONTRIBUTING.md:46-77]()

## Notebook Structure Requirements

All `.ipynb` files in `all_agents_tutorials/` must follow this structure:

### Required Sections

| Section | Content | Purpose |
|---------|---------|---------|
| **1. Title and Overview** | Agent name, brief description (2-3 sentences) | Quick understanding of agent purpose |
| **2. Detailed Explanation** | Motivation, key components, architecture, benefits | Technical context and design rationale |
| **3. Visual Representation** | Mermaid diagram as SVG in `images/` folder | Architecture visualization |
| **4. Required Packages** | All `!pip install` commands | Reproducible environment |
| **5. Implementation** | Step-by-step Python code with markdown explanations | Functional agent code |
| **6. Usage Example** | Practical demonstration with sample inputs/outputs | Working implementation proof |
| **7. Comparison** | Qualitative/quantitative comparison with similar agents | Demonstrates improvement or differentiation |
| **8. Additional Considerations** | Limitations, improvements, use cases | Production readiness discussion |
| **9. References** | Citations, documentation links | Attribution and further reading |

Sources: [CONTRIBUTING.md:79-117]()

### Architecture Diagram Workflow

Create visual representations using this process:

```mermaid
graph LR
    A["Design with Mermaid Syntax"] --> B["Test in mermaid.live"]
    B --> C["Generate SVG"]
    C --> D["Save to images/"]
    D --> E["Reference in Notebook"]
    
    E --> F["Markdown Cell:<br/>![Agent Name]../images/agent-name.svg"]
```

**Diagram Creation Steps**:
1. Write Mermaid `graph TD` or `graph LR` syntax
2. Validate at `https://mermaid.live/`
3. Download SVG from Actions tab
4. Save to `images/` folder with descriptive name (e.g., `car-buyer-workflow.svg`)
5. Reference in notebook: `![Car Buyer Workflow](../images/car-buyer-workflow.svg)`

Sources: [CONTRIBUTING.md:87-100]()

### Package Installation Format

Place all dependency installations at the start of the implementation section:

```python
# Required packages
!pip install langchain==0.1.0
!pip install langgraph==0.0.20
!pip install openai==1.10.0
!pip install playwright==1.40.0
```

**Requirements**:
- Include version numbers for reproducibility
- Group related packages together
- Add comments explaining package purposes for complex dependencies

Sources: [CONTRIBUTING.md:102-106]()

## Notebook Best Practices

### Cell Organization

Each code cell in your notebook must follow this pattern:

```mermaid
graph TD
    A["Markdown Cell:<br/>## Section Title"] --> B["Markdown Cell:<br/>Brief explanation"]
    B --> C["Code Cell:<br/>Implementation"]
    C --> D["Clear Output Before Commit"]
    D --> E["Next Markdown Cell"]
```

**Requirements**:

| Practice | Implementation | Rationale |
|----------|----------------|-----------|
| **Markdown Headers** | Every code section preceded by `##` or `###` header | Enables quick navigation |
| **Code Cell Descriptions** | Markdown cell explaining what the code does before each code cell | Documents intent |
| **Output Clearing** | Run "Clear All Outputs" before committing `.ipynb` | Reduces file size, avoids stale results |
| **Consistent Formatting** | Use Black formatter settings, 4-space indents | Code consistency across repository |

Sources: [CONTRIBUTING.md:118-126]()

### Code Cell Example Structure

```markdown
## Define Agent State

The state object tracks conversation history and current filter criteria.
```

```python
from typing import TypedDict, List

class AgentState(TypedDict):
    """State for car buyer agent workflow."""
    messages: List[str]
    filters: dict
    listings: List[dict]
```

```markdown
## Initialize LangGraph Workflow

Create StateGraph with nodes for filtering, searching, and comparison.
```

Sources: [CONTRIBUTING.md:118-126]()

## Code Quality Standards

### Documentation Requirements

All functions and classes must include docstrings:

```python
def process_listings(state: AgentState) -> AgentState:
    """
    Filter product listings based on user criteria.
    
    Args:
        state: Current agent state containing filters and raw listings
        
    Returns:
        Updated state with filtered listings
        
    Example:
        >>> state = {"filters": {"price": 30000}, "listings": [...]}
        >>> process_listings(state)
        {"filters": {...}, "listings": [filtered_results]}
    """
    # Implementation
    pass
```

Sources: [CONTRIBUTING.md:128-136]()

### Code Quality Checklist

```mermaid
graph TD
    A["Code Implementation"] --> B["Add Docstrings"]
    B --> C["Add Inline Comments"]
    C --> D["Format with Black/autopep8"]
    D --> E["LLM Review Optional"]
    E --> F["Manual Review"]
    F --> G["Ready for PR"]
```

| Requirement | Standard | Tools |
|-------------|----------|-------|
| **Function Documentation** | Google-style docstrings for all functions and classes | Python docstring conventions |
| **Inline Comments** | Explain complex logic, not obvious code | `# Comment format` |
| **Code Formatting** | PEP 8 compliance, 4-space indentation | Black, autopep8, or similar |
| **Variable Names** | Descriptive, snake_case for Python | `user_query`, not `uq` |
| **Type Hints** | Include for function signatures | `def func(param: str) -> dict:` |
| **LLM Review** | Optional pass through GPT-4/Claude for readability suggestions | Claude, GPT-4o |

Sources: [CONTRIBUTING.md:128-136]()

### Example: Well-Documented Function

```python
from typing import List, Dict, Optional
from langchain.schema import BaseMessage

def build_filter_query(
    messages: List[BaseMessage], 
    previous_filters: Optional[Dict] = None
) -> Dict[str, any]:
    """
    Extract filter criteria from conversation messages.
    
    Analyzes user messages to identify product requirements
    (price range, features, location) and combines them with
    existing filters.
    
    Args:
        messages: Conversation history as LangChain messages
        previous_filters: Existing filter dict to merge with
        
    Returns:
        Dictionary with filter keys:
            - price_min: int
            - price_max: int
            - features: List[str]
            - location: str
            
    Example:
        >>> messages = [HumanMessage(content="Find cars under $30k")]
        >>> build_filter_query(messages)
        {"price_max": 30000, "features": [], "location": None}
    """
    filters = previous_filters or {}
    
    # Extract price constraints from messages
    latest_message = messages[-1].content.lower()
    if "under" in latest_message:
        # Parse price from natural language
        price = extract_price(latest_message)
        filters["price_max"] = price
    
    return filters
```

Sources: [CONTRIBUTING.md:128-136]()

## Pull Request Process

### Pre-Submission Checklist

Before submitting your PR:

```mermaid
graph TD
    A["Local Testing"] --> B["Notebook Executes Successfully"]
    B --> C["All Outputs Cleared"]
    C --> D["README.md Updated"]
    D --> E["Diagram SVG in images/"]
    E --> F["Code Documented"]
    F --> G["Sync with main Branch"]
    G --> H["Submit PR"]
    
    H --> I["PR Review"]
    I --> J["Address Feedback"]
    J --> K["Approved & Merged"]
```

**Verification Steps**:
1. Execute entire notebook from top to bottom in fresh kernel
2. Verify all cells run without errors
3. Clear all cell outputs: `Cell > All Output > Clear`
4. Confirm README.md list and table updated with correct numbering
5. Verify SVG diagram displays correctly in notebook
6. Check all functions have docstrings
7. Sync branch with latest `main`: `git pull origin main`
8. Push to your fork and open PR

Sources: [CONTRIBUTING.md:30-39]()

### PR Description Template

Include in your pull request:

```markdown
## Agent Name: [Your Agent Name]

### Category: [Beginner/Intermediate/Advanced/Expert/Framework Tutorial]

### Framework: [LangGraph/PydanticAI/AutoGen/MCP/LangChain]

### Key Features:
- Feature 1
- Feature 2
- Feature 3

### Changes:
- [ ] New notebook in all_agents_tutorials/
- [ ] README.md list updated
- [ ] README.md table updated
- [ ] Architecture diagram added to images/
- [ ] All cells execute successfully
- [ ] Outputs cleared

### Testing:
Describe how you tested the notebook and any sample outputs.
```

Sources: [CONTRIBUTING.md:30-39]()

## Final Notes

The GenAI Agents repository aims to be the world's most comprehensive resource for Generative AI Agent implementations. Your contributions help expand this knowledge base and push the boundaries of GenAI agent technology.

If you have questions at any stage of the contribution process, don't hesitate to reach out through the Discord community.

Sources: [CONTRIBUTING.md:141-147]()