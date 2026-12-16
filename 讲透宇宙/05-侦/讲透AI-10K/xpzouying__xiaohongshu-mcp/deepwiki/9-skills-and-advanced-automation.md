<!-- source: DeepWiki mcp.deepwiki.com · repo xpzouying/xiaohongshu-mcp · page 9 Skills and Advanced Automation · fetched 2026-11-19 -->

# Skills and Advanced Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/post-to-xhs/SKILL.md](skills/post-to-xhs/SKILL.md)
- [skills/post-to-xhs/references/publish-workflow.md](skills/post-to-xhs/references/publish-workflow.md)

</details>



The Skills subsystem represents a high-level orchestration layer that extends the core MCP server capabilities. While the Go-based MCP tools provide atomic operations (like searching, liking, or basic publishing), Skills combine these tools with external scripts and AI agent logic to handle complex, multi-step workflows such as content extraction from URLs, long-form article formatting, and multi-account management.

### Overview of the Skills Architecture

The skills subsystem bridges the gap between raw browser automation and user-centric AI interactions. It utilizes a combination of Python-based automation via the Chrome DevTools Protocol (CDP) and natural language instructions defined in `SKILL.md` files.

**Key Components:**
*   **Agent Definitions**: Located in `SKILL.md`, these provide the "brain" for the AI agent, defining decision trees for content processing [skills/post-to-xhs/SKILL.md:1-32]().
*   **Automation Scripts**: Python scripts in the `scripts/` directory that interface directly with Chrome via CDP [skills/post-to-xhs/references/publish-workflow.md:27-36]().
*   **Account Management**: A JSON-based system for handling multiple Xiaohongshu creator profiles [skills/post-to-xhs/SKILL.md:214-252]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level user intent is translated into specific Python execution flows and browser interactions.

**Skill Execution Flow**
```mermaid
graph TD
    User["User Intent (e.g., 'Post this article')"] --> Agent["AI Agent (SKILL.md)"]
    
    subgraph "Decision Space"
        Agent --> Mode{Check Mode}
        Mode -- "Default" --> ImageMode["Image/Text Mode"]
        Mode -- "'Long Article'" --> LongMode["Long-form Article Mode"]
    end

    subgraph "Code Entity Space (Python CDP)"
        ImageMode --> Pipeline["publish_pipeline.py"]
        LongMode --> CDP["cdp_publish.py"]
        
        Pipeline --> Launcher["chrome_launcher.py"]
        CDP --> Launcher
        
        Launcher --> Chrome["Chrome Instance (Remote Debugging)"]
    end

    subgraph "Platform Space"
        Chrome --> XHS["creator.xiaohongshu.com"]
    end
```
Sources: [skills/post-to-xhs/SKILL.md:13-18](), [skills/post-to-xhs/references/publish-workflow.md:13-21]()

### Skill Subsystems

The current implementation focuses on the `post-to-xhs` skill, which provides a significantly more robust publishing experience than the standard MCP `publish_image` tool.

| Feature | Standard MCP Tool | Post-to-XHS Skill |
| :--- | :--- | :--- |
| **Automation Engine** | `go-rod` (Headless) | Python CDP (Headless/Windowed) |
| **Content Modes** | Image/Video only | Image/Text + Long-form Articles |
| **Account Support** | Single (cookies.json) | Multi-account (accounts.json) |
| **Preprocessing** | None | URL content extraction & Image downloading |
| **Formatting** | Raw text | Template-based "One-click" layout |

#### 9.1 Post-to-XHS Skill
This skill automates the entire lifecycle of a Xiaohongshu post. It supports two primary modes:
1.  **Image/Text Mode**: Standard posts with up to 9 images and a caption [skills/post-to-xhs/SKILL.md:15]().
2.  **Long-form Article Mode**: Deep content with professional layout templates and a separate summary description [skills/post-to-xhs/SKILL.md:16]().

It also includes advanced features like automatic title length validation (ensuring titles stay within the platform's 38-character limit) [skills/post-to-xhs/SKILL.md:83-89]() and a robust image downloader for remote assets [skills/post-to-xhs/references/publish-workflow.md:64]().

For details, see [Post-to-XHS Skill](#9.1).

### Technical Integration Reference

The skills interact with the system via specific CLI commands and file-based state management.

**Code Interaction Diagram**
```mermaid
sequenceDiagram
    participant AI as AI Agent
    participant FS as File System
    participant PY as Python Scripts
    participant CDP as Chrome (CDP)

    AI->>FS: Write title.txt / content.txt
    AI->>PY: Execute publish_pipeline.py --title-file ...
    PY->>CDP: DOM.setFileInputFiles (Upload Images)
    PY->>CDP: Runtime.evaluate (Fill Editor)
    CDP-->>PY: Return TEMPLATES (JSON)
    PY-->>AI: Prompt for Template Selection
    AI->>PY: Execute select-template --name "..."
    PY->>CDP: Click Publish
```
Sources: [skills/post-to-xhs/SKILL.md:120-138](), [skills/post-to-xhs/references/publish-workflow.md:60-80]()

### Key Files in the Skills Subsystem
*   `skills/post-to-xhs/SKILL.md`: High-level agent instructions and workflow logic [skills/post-to-xhs/SKILL.md:1-7]().
*   `skills/post-to-xhs/scripts/cdp_publish.py`: The core automation logic using Chrome DevTools Protocol [skills/post-to-xhs/references/publish-workflow.md:44]().
*   `skills/post-to-xhs/scripts/chrome_launcher.py`: Manages the browser lifecycle and remote debugging port [skills/post-to-xhs/references/publish-workflow.md:27-36]().
*   `skills/post-to-xhs/scripts/publish_pipeline.py`: A unified entry point for different publishing modes [skills/post-to-xhs/references/publish-workflow.md:189-206]().

---

