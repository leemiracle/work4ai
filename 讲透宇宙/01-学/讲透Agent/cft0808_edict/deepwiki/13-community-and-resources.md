<!-- source: DeepWiki mcp.deepwiki.com · repo cft0808/edict · page 13 Community and Resources · fetched 2026-11-13 -->

# Community and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/question.md](.github/ISSUE_TEMPLATE/question.md)
- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/labeler.yml](.github/labeler.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/assets/wechat-qrcode.jpg](docs/assets/wechat-qrcode.jpg)
- [docs/wechat.md](docs/wechat.md)
- [examples/README.md](examples/README.md)
- [examples/code-review.md](examples/code-review.md)
- [examples/competitive-analysis.md](examples/competitive-analysis.md)
- [examples/weekly-report.md](examples/weekly-report.md)
- [scripts/record_demo.py](scripts/record_demo.py)

</details>



This page documents all community channels, support resources, and external documentation available for the Edict (三省六部) system. It provides paths to official documentation, community interaction points, contribution workflows, and external integrations.

---

## Community Channels

The Edict project maintains two primary community interaction channels: a WeChat public account for Chinese-speaking users and the GitHub repository for code-related discussions and issue tracking.

### WeChat Public Account (公众号)

The official WeChat public account `cft0808` serves as the primary channel for project updates, architecture deep-dives, and community interaction in Chinese.

| Property | Value |
|----------|-------|
| **Account ID** | `cft0808` |
| **QR Code** | [docs/assets/wechat-qrcode.jpg:1-1]() |
| **Primary Language** | Chinese (Simplified) |
| **Content Types** | Architecture analysis, issue resolution logs, token optimization techniques, agent personality design |

**Content Categories** (from [docs/wechat.md:16-51]()):

```mermaid
graph TB
    WeChat["WeChat Public Account<br/>cft0808"]
    
    subgraph "Content Categories"
        Arch["🏛️ Architecture Deep-Dives<br/>'Why Menxia is the killer feature'<br/>'Taizi as a triage agent'<br/>SOUL.md prompt engineering"]
        Debug["🔥 Issue Resolution Logs<br/>'Agent A doesn't recognize Agent B'<br/>'Ministry strike: Agent ID error'<br/>install.sh edge cases"]
        Optimize["💡 Token Optimization<br/>Claude cache usage<br/>'Fast-track' bypass mechanisms<br/>SOUL.md compression"]
        Backstory["🎭 Development Stories<br/>Agent personality design<br/>'Jinyiwei' future features<br/>Author vs 12 AI ministers"]
    end
    
    subgraph "User Interactions"
        QA["Questions & Answers"]
        Bug["Bug Reports (Direct messaging)"]
        Feature["Feature Requests<br/>'Harem system' suggestions"]
    end
    
    WeChat --> Arch
    WeChat --> Debug
    WeChat --> Optimize
    WeChat --> Backstory
    WeChat --> QA
    WeChat --> Bug
    WeChat --> Feature
```

**Sources:** [docs/wechat.md:1-78]()

---

### GitHub Repository and Roadmap

The primary code repository and issue tracking system. The project maintains a public roadmap for community contributions.

| Property | Value |
|----------|-------|
| **Repository URL** | `https://github.com/cft0808/edict` |
| **Primary Use** | Source code, issue tracking, pull requests |
| **Issue Templates** | Question/Support [ .github/ISSUE_TEMPLATE/question.md:1-20]() |

**Project Roadmap** (from [ROADMAP.md:9-96]()):

```mermaid
graph LR
    P1["Phase 1: Core Architecture ✅<br/>12 Agents + Triage + Kanban<br/>React 18 Frontend<br/>E2E Testing"]
    P2["Phase 2: Institutional Depth 🚧<br/>Manual Approval (Imperial Review)<br/>Merit/Performance Scoring<br/>Message Flow Visualization"]
    P3["Phase 3: Ecosystem Expansion<br/>Docker Compose<br/>Notion/Linear Adapters<br/>Mobile/PWA Support"]
    
    P1 --> P2
    P2 --> P3
```

**Sources:** [ROADMAP.md:1-107](), [.github/ISSUE_TEMPLATE/question.md:1-20]()

---

## Documentation and Examples

The project provides comprehensive examples and automated scripts to help users understand the system's end-to-end capabilities.

### Real-World Case Studies

The `examples/` directory contains detailed logs of how the Three Departments and Six Ministries handle complex tasks.

| Case | Instruction | Involved Departments | Complexity |
|------|-------------|----------------------|------------|
| [Competitive Analysis](examples/competitive-analysis.md:1-140) | "Analyze CrewAI vs AutoGen vs LangGraph" | Zhongshu → Menxia → Hubu + Bingbu + Libu | ⭐⭐⭐ |
| [Code Security Review](examples/code-review.md:1-140) | "Review FastAPI code for security" | Zhongshu → Menxia → Bingbu + Xingbu | ⭐⭐ |
| [Weekly Report Generation](examples/weekly-report.md:1-148) | "Generate engineering weekly report" | Zhongshu → Menxia → Hubu + Libu | ⭐⭐ |

**Sources:** [examples/README.md:1-19](), [examples/competitive-analysis.md:1-140](), [examples/code-review.md:1-140](), [examples/weekly-report.md:1-148]()

---

## Contributing to Edict

The project welcomes community participation through code, documentation, and feature suggestions.

### Contributor Standards

Contributors are expected to follow the **Contributor Covenant** and project-specific guidelines.

*   **Behavior Standards**: Respectful interaction, empathy, and acceptance of constructive feedback [CODE_OF_CONDUCT.md:11-18]().
*   **Prohibited Behavior**: Harassment, insults, and unauthorized private data sharing [CODE_OF_CONDUCT.md:19-25]().
*   **Automation**: The repository uses `dependabot` for dependency updates [ .github/dependabot.yml:1-44]() and an auto-labeler to categorize PRs based on file paths (e.g., `dashboard/**` labels as `dashboard`) [ .github/labeler.yml:1-45]().

### Development Resources

Developers can use provided scripts to record demos or test the UI.
*   **Demo Recording**: `scripts/record_demo.py` uses Playwright to capture the dashboard flow and convert it to a high-quality GIF [scripts/record_demo.py:1-141]().

**Sources:** [CODE_OF_CONDUCT.md:1-69](), [.github/dependabot.yml:1-44](), [.github/labeler.yml:1-45](), [scripts/record_demo.py:1-141]()

---

## External Resources and Integration Map

The Edict system bridges natural language commands to a complex code entity space.

```mermaid
graph TB
    subgraph "Natural Language Space (User Input)"
        Command["User Instruction<br/>(圣旨)"]
        Chat["General Chat<br/>(闲聊)"]
    end

    subgraph "Code Entity Space (Edict System)"
        Taizi["Taizi (太子)<br/>agents/taizi/"]
        Zhongshu["Zhongshu (中书省)<br/>agents/zhongshu/"]
        Menxia["Menxia (门下省)<br/>agents/menxia/"]
        SixMinistries["Six Ministries (六部)<br/>agents/hubu, agents/libu, etc."]
        Kanban["Kanban Update Script<br/>scripts/kanban_update.py"]
    end

    Command --> Taizi
    Chat --> Taizi
    Taizi -->|"Extracts Title"| Zhongshu
    Zhongshu -->|"Writes Plan"| Kanban
    Kanban --> Menxia
    Menxia -->|"Approval/Veto"| SixMinistries
```

**Sources:** [ROADMAP.md:11-19](), [examples/README.md:11-16]()

### Support Channel Selection Matrix

| Need | Primary Resource | Method |
|------|------------------|--------|
| **Bug Reporting** | GitHub Issues | Open a new issue with environment details [ .github/ISSUE_TEMPLATE/question.md:15-20]() |
| **Technical Support** | WeChat Public Account | Direct message to `cft0808` [docs/wechat.md:64-70]() |
| **Feature Contribution** | Roadmap | Check `ROADMAP.md` for items marked "Suitable for first contribution" [ROADMAP.md:101-102]() |
| **Learning Architecture** | Examples | Review `examples/` for end-to-end task flows [examples/README.md:1-19]() |

**Sources:** [ROADMAP.md:1-107](), [docs/wechat.md:1-78](), [examples/README.md:1-19]()

---

