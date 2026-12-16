<!-- source: DeepWiki mcp.deepwiki.com · repo HackUnderway/SearchPhone · page 5 Configuration & Environment · fetched 2026-11-19 -->

# Configuration & Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [example.env](example.env)

</details>



SearchPhone utilizes a decoupled configuration architecture where sensitive credentials and environment-specific settings are separated from the core logic. The system relies on environment variables loaded at runtime to authenticate against external OSINT providers.

### Environment Lifecycle

The application follows a standard `python-dotenv` workflow to populate the execution environment. Upon execution, the `PhoneOSINT` class initializes by reading these variables into an internal dictionary structure.

#### Configuration Flow: Natural Language to Code Entity Space

The following diagram illustrates how the system transitions from static configuration files to active memory objects used by the search methods.

**Configuration Initialization Pipeline**
```mermaid
graph TD
    subgraph "Filesystem Space"
        ENV_FILE[".env File"]
        EXAMPLE_ENV["example.env"]
    end

    subgraph "Environment Space"
        LOAD_ENV["dotenv.load_dotenv()"]
        ENV_VARS["OS Environment Variables"]
    end

    subgraph "Code Entity Space (search_phone.py)"
        INIT["PhoneOSINT.__init__"]
        API_DICT["self.api_keys (dict)"]
        
        subgraph "Search Methods"
            M_NUM["check_numverify()"]
            M_SERP["search_google()"]
            M_GIT["search_github()"]
        end
    end

    EXAMPLE_ENV -.->|"Template for"| ENV_FILE
    ENV_FILE --> LOAD_ENV
    LOAD_ENV --> ENV_VARS
    ENV_VARS -->|"os.getenv()"| INIT
    INIT --> API_DICT
    API_DICT -->|"NUMVERIFY_KEY"| M_NUM
    API_DICT -->|"SERPAPI_KEY"| M_SERP
    API_DICT -->|"GITHUB_TOKEN"| M_GIT
```
**Sources:** [example.env:1-4](), [search_phone.py:53-61]()

---

### API Key Management
SearchPhone requires three primary API keys to function at full capacity. These are defined in the `example.env` template and must be provided in a local `.env` file.

| Variable Name | Target Service | Usage in Code |
|:---|:---|:---|
| `NUMVERIFY_KEY` | Numverify | Validates carrier and line type data. |
| `SERPAPI_KEY` | SerpAPI (Google) | Executes advanced dorking queries. |
| `GITHUB_TOKEN` | GitHub API | Searches public repositories for code leaks. |

For detailed instructions on obtaining these keys and their respective free-tier limitations, see [API Key Configuration](#5.1).

**Sources:** [example.env:1-4](), [search_phone.py:56-60]()

---

### Repository & Runtime Hygiene
To ensure security and maintain a clean development environment, SearchPhone employs strict `.gitignore` rules. These rules prevent the accidental leakage of secrets (NUNCA SUBIR) and manage how reports are persisted without cluttering version control.

#### Security & Ignored Entities
The following diagram maps the `.gitignore` directives to the system components they protect.

**Repository Protection Mapping**
```mermaid
graph LR
    subgraph "Ignored by Version Control"
        ENV[".env / .env.local"]
        PYC["__pycache__ / *.pyc"]
        REPORTS_FILES["reports/*"]
        IDE[".vscode / .idea"]
    end

    subgraph "System Entities"
        SECRETS["API Credentials"]
        RUNTIME["Python Bytecode"]
        ARTIFACTS["Generated OSINT Reports"]
        CONFIG["Local Editor Settings"]
    end

    ENV --- SECRETS
    PYC --- RUNTIME
    REPORTS_FILES --- ARTIFACTS
    IDE --- CONFIG
```

**Key Hygiene Policies:**
*   **Secret Protection:** `.env` files are explicitly excluded to prevent API key exposure [ .gitignore:4-5]().
*   **Report Persistence:** The `reports/` directory is tracked via a `.gitkeep` file, but the generated JSON and PDF artifacts are excluded [ .gitignore:10-12]().
*   **Runtime Cleanup:** Python temporary files and bytecode are ignored to maintain cross-platform compatibility [ .gitignore:17-21]().

For details on managing generated artifacts and IDE-specific configurations, see [Repository & Runtime Hygiene](#5.2).

**Sources:** [ .gitignore:1-38]()

---

