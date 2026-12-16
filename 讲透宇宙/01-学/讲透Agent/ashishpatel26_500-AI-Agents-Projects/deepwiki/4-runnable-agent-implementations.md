<!-- source: DeepWiki mcp.deepwiki.com · repo ashishpatel26/500-AI-Agents-Projects · page 4 Runnable Agent Implementations · fetched 2026-11-13 -->

# Runnable Agent Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dco.yml](.github/workflows/dco.yml)
- [CONTRIBUTION.md](CONTRIBUTION.md)
- [agents/16-documentation-writer/agent.py](agents/16-documentation-writer/agent.py)
- [agents/21-pii-sanitization-agent/agent.py](agents/21-pii-sanitization-agent/agent.py)
- [agents/21-pii-sanitization-agent/metadata.yaml](agents/21-pii-sanitization-agent/metadata.yaml)
- [agents/21-pii-sanitization-agent/requirements.txt](agents/21-pii-sanitization-agent/requirements.txt)
- [crewai_mcp_course/README.md](crewai_mcp_course/README.md)

</details>



The `agents/` directory contains 21 production-ready, locally runnable AI agents that serve as reference implementations for various frameworks and industries. Each agent follows a strict standardized architecture to ensure reproducibility, security, and ease of integration. These implementations bridge the gap between abstract industry use cases and concrete, executable code.

### Standardized Agent Architecture

Every agent in the repository is contained within its own directory (e.g., `agents/NN-agent-name/`) and is required to include exactly five core files [CONTRIBUTION.md:25-29](). This structure allows the **React Atlas** web application to programmatically discover and display agent details while ensuring developers have a consistent experience across different projects.

| File | Purpose |
| :--- | :--- |
| `agent.py` | The main entrypoint for the agent's logic [CONTRIBUTION.md:32](). |
| `README.md` | Quick start guide, sample outputs, and documentation [CONTRIBUTION.md:31](). |
| `requirements.txt` | Pinned dependencies for the Python environment [CONTRIBUTION.md:34](). |
| `metadata.yaml` | Structured data for the web UI and automation [CONTRIBUTION.md:36](). |
| `.env.example` | Template for required API keys and environment variables [CONTRIBUTION.md:35](). |

For details on the schema and asset management, see [Agent Directory Structure and Metadata Schema](#4.1).

### Agent Discovery and Metadata

The discovery mechanism relies on the `metadata.yaml` file, which categorizes agents by framework (e.g., `langgraph`, `crewai`, `autogen`), difficulty level, and target LLM [CONTRIBUTION.md:44-57](). This metadata is consumed by the frontend to provide filtering and search capabilities.

**Agent Entity Mapping**
The following diagram illustrates how the logical "Agent" concept maps to specific code entities within a project folder.

Standardized Agent Components
```mermaid
graph LR
    subgraph "Logic & Execution"
        A["agent.py"] -- "contains" --> B["main()"]
        A -- "uses" --> C["LLM / Framework"]
    end

    subgraph "Configuration & Metadata"
        D["metadata.yaml"] -- "defines" --> E["framework / tags"]
        F[".env.example"] -- "specifies" --> G["API Keys"]
    end

    subgraph "Environment"
        H["requirements.txt"] -- "pins" --> I["Dependencies"]
    end

    B -- "references" --> G
    C -- "installs via" --> I
```
Sources: [CONTRIBUTION.md:25-57](), [agents/21-pii-sanitization-agent/metadata.yaml:1-11]()

### Featured Implementation: PII Sanitization

A key example of the "fail-closed" security pattern is the `21-pii-sanitization-agent`. Unlike agents that purely generate content, this agent acts as a security middleware, using the **TrustBoost API** to scrub sensitive information (emails, phones, API keys) from text before it reaches external LLMs [agents/21-pii-sanitization-agent/agent.py:1-10]().

It demonstrates advanced features such as:
* **Fail-Closed Security**: If the sanitization service is unreachable, the agent redacts all content rather than risking a leak [agents/21-pii-sanitization-agent/agent.py:53-60]().
* **Multi-tier Usage**: Supports both a free "TRIAL" mode and paid tiers via Solana transaction hashes [agents/21-pii-sanitization-agent/agent.py:37-44]().

For a deep-dive into this implementation, see [Featured Agent: PII Sanitization Agent](#4.2).

### Execution Flow

Agents are designed to be run via the CLI. A typical execution involves setting up a virtual environment, installing dependencies, and running the `entrypoint` defined in the metadata.

**Generic Agent Execution Pattern**
```mermaid
sequenceDiagram
    participant U as User (CLI)
    participant E as .env
    participant A as agent.py
    participant S as External API / LLM

    U->>E: Configure API Keys
    U->>A: python agent.py --text "input"
    A->>A: load_dotenv()
    A->>A: parse_args()
    A->>S: Request (e.g. LLM Inference / Sanitization)
    S-->>A: Response Data
    A->>U: Print JSON/Markdown Result
```
Sources: [agents/21-pii-sanitization-agent/agent.py:90-114](), [agents/16-documentation-writer/agent.py:155-195]()

### Development and Contribution

To maintain high quality, the repository enforces several standards for new runnable agents:
* **DCO Sign-off**: Every commit must be signed to certify authorship [CONTRIBUTION.md:117-144](), verified by the `DCO` GitHub Action [.github/workflows/dco.yml:1-16]().
* **Performance**: The `agent.py` entrypoint must run end-to-end in under 10 minutes [CONTRIBUTION.md:32]().
* **Data Hygiene**: Large models or datasets must be hosted externally (e.g., Hugging Face) and fetched via scripts rather than committed to the repo [CONTRIBUTION.md:77-82]().

For more information on the course-based implementations, see [CrewAI Framework](#3.1) and the `crewai_mcp_course/` materials [crewai_mcp_course/README.md:1-15]().

---
**Child Pages:**
* [Agent Directory Structure and Metadata Schema](#4.1)
* [Featured Agent: PII Sanitization Agent](#4.2)

---

