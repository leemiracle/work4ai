<!-- source: DeepWiki mcp.deepwiki.com · repo firmai/financial-machine-learning · page 3 Wiki Generation System · fetched 2026-11-12 -->

# Wiki Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generated_wiki/deep_learning_and_reinforcement_learning.md](generated_wiki/deep_learning_and_reinforcement_learning.md)
- [wiki_gen.py](wiki_gen.py)

</details>



The Wiki Generation System is a specialized component that transforms structured repository data into organized markdown documentation. It serves as a bridge between the Data Collection System and the final documentation available to users. This page explains how the system processes, categorizes, and formats repository information to create both wiki pages and sections of the main README.md file.

## System Overview

The Wiki Generation System takes data from the repository listing stored in `url_list.csv` and produces two primary outputs:
1. Category-specific markdown files in the `generated_wiki` directory
2. Updated sections in the main README.md with the top repositories for each category

The system is designed to make the extensive collection of financial machine learning resources accessible through a standardized format, highlighting key information such as repository activity status, star counts, and custom ratings.

```mermaid
flowchart TD
    A["url_list.csv\n(Repository Data)"] -->|"Input"| B["Wiki Generation System\n(wiki_gen.py)"]
    B -->|"Generates"| C["Category-specific Wiki Files\n(generated_wiki/*.md)"]
    B -->|"Updates"| D["README.md\n(Category Sections)"]
    
    subgraph "Data Source"
        A
    end
    
    subgraph "Wiki Generation"
        B
    end
    
    subgraph "Output"
        C
        D
    end
    
    E["GitHub Action\n(wiki_gen.yml)"] -->|"Triggers"| B
```

Sources: [wiki_gen.py:1-86](), [README.md:61-146]()

## Process Flow

The wiki generation process follows a sequence of steps to transform raw repository data into formatted documentation:

```mermaid
sequenceDiagram
    participant URL as "url_list.csv"
    participant WG as "generate_wiki_per_category()"
    participant GRL as "get_repo_list()"
    participant Wiki as "generated_wiki/*.md"
    participant README as "README.md"
    
    WG->>GRL: Request repository data
    GRL->>URL: Read repository information
    URL-->>GRL: Return structured data
    GRL-->>WG: Return repository DataFrame
    
    loop For each category
        WG->>WG: Filter repositories by category
        WG->>WG: Format repository data as markdown
        WG->>WG: Sort by rating and star count
        WG->>Wiki: Write category-specific markdown file
        
        alt update_readme=True
            WG->>README: Find category placeholder
            WG->>README: Replace with top 15 repositories
        end
    end
```

Sources: [wiki_gen.py:26-81]()

## Key Components

### Main Functions

The system's core functionality is implemented in the `wiki_gen.py` script, which contains several key functions:

1. **get_wiki_status_color**: Converts repository status to a visual indicator (checkmark or cross)
2. **get_wiki_rating**: Formats the rating as a series of stars
3. **generate_wiki_per_category**: Main function that processes data and generates markdown files

### Data Processing

The system processes repository data through several transformation steps:

1. **Data Retrieval**: Gets repository information from the Data Collection System
2. **Categorization**: Groups repositories by their assigned categories
3. **Formatting**: Converts raw data into markdown-formatted strings with HTML sub tags
4. **Sorting**: Orders repositories by rating and star count
5. **Output Generation**: Creates markdown files and updates README sections

```mermaid
flowchart LR
    A["Raw Repository Data"] -->|"Categorization"| B["Categorized Data"]
    B -->|"Formatting"| C["Markdown-ready Data"]
    C -->|"Sorting"| D["Prioritized Content"]
    D -->|"File Generation"| E["Wiki Files"]
    D -->|"README Update"| F["README Sections"]
    
    subgraph "Data Preparation"
        A
        B
        C
        D
    end
    
    subgraph "Output Generation"
        E
        F
    end
```

Sources: [wiki_gen.py:10-24](), [wiki_gen.py:39-52]()

## Repository Categorization

The system organizes repositories into thematic categories that reflect different aspects of financial machine learning. These categories form the structure of both the wiki and README documentation.

Key categories include:

| Category | Purpose | Output File |
|----------|---------|-------------|
| Deep Learning and Reinforcement Learning | Trading models using neural networks and RL | deep_learning_and_reinforcement_learning.md |
| Other Models | Various ML approaches like random forests, SVMs, etc. | other_models.md |
| Portfolio Selection and Optimisation | Portfolio construction techniques | portfolio_selection_and_optimisation.md |
| Factor and Risk Analysis | Risk models and factor-based approaches | factor_and_risk_analysis.md |
| Unsupervised | Clustering, anomaly detection, etc. | unsupervised.md |
| Textual | NLP and text analytics for finance | textual.md |

Sources: [README.md:70-190](), [generated_wiki/deep_learning_and_reinforcement_learning.md:1-66]()

## Output Format

### Wiki Files

Each category generates a separate markdown file in the `generated_wiki` directory. The files follow a consistent tabular format with the following columns:

1. **repo**: Repository name with a link to its URL
2. **comment**: Description of the repository's content and purpose
3. **created_at**: Repository creation date
4. **last_commit**: Date of the last commit (indicating activity)
5. **star_count**: Number of GitHub stars
6. **repo_status**: Visual indicator of repository status (active/inactive)
7. **rating**: Quality rating represented as stars

Example output structure:
```
| <sub>repo</sub> | <sub>comment</sub> | <sub>created_at</sub> | <sub>last_commit</sub> | <sub>star_count</sub> | <sub>repo_status</sub> | <sub>rating</sub> |
|:----------------|:-------------------|:----------------------|:-----------------------|:----------------------|:-----------------------|:------------------|
| <sub>[Repo Name](URL)</sub> | <sub>Description...</sub> | <sub>YYYY-MM-DD</sub> | <sub>YYYY-MM-DD</sub> | <sub>123</sub> | <sub>:heavy_check_mark:</sub> | <sub>:star:x4</sub> |
```

Sources: [wiki_gen.py:39-57](), [generated_wiki/deep_learning_and_reinforcement_learning.md:1-66]()

### README Updates

The system also updates sections of the main README.md file with summarized information. It:

1. Identifies placeholder markers in the README (e.g., `<!-- [PLACEHOLDER_START:category_name] -->`)
2. Replaces the content between start and end markers with the top 15 repositories for that category
3. Preserves the same formatting as the wiki files

```mermaid
flowchart TD
    A["README.md with Placeholders"] -->|"Read"| B["Generate Wiki Content"]
    B -->|"Format Top 15 Repos"| C["Markdown Table for Category"]
    C -->|"Replace Between Placeholders"| D["Updated README.md"]
    
    subgraph "README Update Process"
        A
        B
        C
        D
    end
    
    E["Placeholder Pattern"] -->|"Defines\nReplacement Area"| A
    
    subgraph "Pattern Matching"
        E["<!-- [PLACEHOLDER_START:category] -->\n...\n<!-- [PLACEHOLDER_END:category] -->"]
    end
```

Sources: [wiki_gen.py:60-80](), [README.md:71-88]()

## Automation Integration

The Wiki Generation System is designed to be automated through GitHub Actions. A dedicated workflow file (`wiki_gen.yml`) triggers the system to update both the wiki files and README.md sections when:

1. New repository data is added to the Data Collection System
2. The categorization of repositories changes
3. Repository status information is updated (activity, star counts, etc.)

This ensures that the documentation always reflects the current state of the financial machine learning landscape without manual intervention.

Sources: [README.md:2]()

## Implementation Details

### Key Code Functions

The system relies on several critical functions in the `wiki_gen.py` file:

1. **get_repo_list()**: Imports repository data from the Data Collection System
2. **generate_wiki_per_category()**: Main processing function that handles file generation and README updates
3. **Formatting functions**: Utility functions for converting data to standardized display formats

The workflow is initialized with:

```python
local_path = os.path.join(PROJECT_ROOT_DIR, 'generated_wiki')
generate_wiki_per_category(local_path)
```

Sources: [wiki_gen.py:83-85]()

### Data Transformation

The transformation from raw repository data to formatted markdown follows these steps:

1. Repository URLs are converted to markdown links
2. Text content is wrapped in HTML `<sub>` tags for consistent display
3. Repository status is converted to visual indicators (✓ or ✗)
4. Ratings are displayed as a series of stars (★)
5. Content is sorted by rating and star count to prioritize the most valuable resources

Sources: [wiki_gen.py:35-52]()

## Conclusion

The Wiki Generation System plays a crucial role in making the extensive collection of financial machine learning resources accessible and usable. By automatically processing, categorizing, and formatting repository information, it creates a structured knowledge base that users can easily navigate to find relevant tools and resources for their specific needs in financial machine learning.

The system's modular design allows for easy extension to support new categories or additional repository metadata as the field of financial machine learning continues to evolve.

---

