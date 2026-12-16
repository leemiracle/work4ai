<!-- source: DeepWiki mcp.deepwiki.com · repo ForceInjection/AI-fundamentals · page 9 AI-Native Engineering, Courses and Misc · fetched 2026-11-17 -->

# AI-Native Engineering, Courses and Misc

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [10_ai_related_course/README.md](10_ai_related_course/README.md)
- [11_ai_native_everything/README.md](11_ai_native_everything/README.md)
- [11_ai_native_everything/vibe_coding/assets/review-01-metr-gap.png](11_ai_native_everything/vibe_coding/assets/review-01-metr-gap.png)
- [11_ai_native_everything/vibe_coding/assets/review-02-three-gates.png](11_ai_native_everything/vibe_coding/assets/review-02-three-gates.png)
- [11_ai_native_everything/vibe_coding/assets/review-03-negation-blindspot.png](11_ai_native_everything/vibe_coding/assets/review-03-negation-blindspot.png)
- [11_ai_native_everything/vibe_coding/assets/review-04-four-layer-funnel.png](11_ai_native_everything/vibe_coding/assets/review-04-four-layer-funnel.png)
- [11_ai_native_everything/vibe_coding/assets/review-05-self-review.png](11_ai_native_everything/vibe_coding/assets/review-05-self-review.png)
- [11_ai_native_everything/vibe_coding/assets/review-06-builder-critic.png](11_ai_native_everything/vibe_coding/assets/review-06-builder-critic.png)
- [11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md](11_ai_native_everything/vibe_coding/docs/ai-code-review-three-gates.md)
- [99_misc/README.md](99_misc/README.md)
- [99_misc/book-recommendations.md](99_misc/book-recommendations.md)
- [99_misc/v4-release/article.md](99_misc/v4-release/article.md)
- [99_misc/v4-release/img/kvpool-three-states.png](99_misc/v4-release/img/kvpool-three-states.png)
- [99_misc/v4-release/img/repo-portal.png](99_misc/v4-release/img/repo-portal.png)
- [99_misc/v4-release/img/star-history.png](99_misc/v4-release/img/star-history.png)

</details>



## Purpose and Scope

This page serves as the parent overview for AI-native engineering practice materials, teaching courses, and miscellaneous resources within the `AI-fundamentals` knowledge base. It covers the transition of AI from theoretical models to software development workflows, enterprise deployment practices, educational curricula, and repository release artifacts. 

For deep technical dives, comprehensive analyses, and hands-on guides, refer to the child sections linked throughout this page.

Sources: `11_ai_native_everything/README.md:1-6`, `10_ai_related_course/README.md:1-5`, `99_misc/README.md:1-4` [11_ai_native_everything/README.md:1-6](), [10_ai_related_course/README.md:1-5](), [99_misc/README.md:1-4]()

---

## 9.1 Vibe Coding and AI Code Review

AI-native engineering establishes a structured approach to human-AI collaboration across personal workflows, team DevOps processes, and application architectures [11_ai_native_everything/README.md:9-62](). Rather than applying LLMs indiscriminately, the framework introduces the **cost pyramid** (Tool vs. Skill vs. Agent) and mandates that decision-making, risk assumption, and deployment ownership remain with human engineers [11_ai_native_everything/README.md:3-37](). Code review for AI-generated code addresses failure modes such as self-review bias and the negation blindspot through a rigorous three-gates model (mechanical gates, workflow gates, and multi-agent builder-critic pipelines) [11_ai_native_everything/README.md:97-101]().

For details, see [Vibe Coding and AI Code Review](#9.1).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserIntent["User Intent & Constraints"] --> VibeCoding["Vibe Coding Session"]
        PeerReview["AI Code Review Request"] --> ThreeGates["Three-Gates Model"]
    end

    subgraph "CodeEntitySpace"
        VibeCoding --> ToolLayer["Tools & MCP Handlers"]
        VibeCoding --> SkillLayer["Skills & SOPs"]
        VibeCoding --> AgentLayer["Agent Runtime"]
        ThreeGates --> MechanicalGate["lint & AST Scripts"]
        ThreeGates --> FlowGate["Self-Review Checklist"]
        ThreeGates --> MultiAgentGate["Builder-Critic Validation"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Mapping AI-Native workflow intents to execution layers and validation gates.*

Sources: `11_ai_native_everything/README.md:1-101` [11_ai_native_everything/README.md:1-101]()

---

## 9.2 Forward Deployed Engineer (FDE)

As foundation models become commoditized, the primary bottleneck shifts to embedding these models into real-world business workflows [11_ai_native_everything/README.md:85-93](). The Forward Deployed Engineer (FDE) role bridges the gap between technology providers and customer business operations, utilizing semantic layers, connectors, and customized skills [11_ai_native_everything/README.md:87-90](). Analysis of 100 enterprise AI landing cases reveals crucial patterns in technical constraint management, cost-benefit accounting, and operational execution [11_ai_native_everything/README.md:92]().

For details, see [Forward Deployed Engineer (FDE)](#9.2).

Sources: `11_ai_native_everything/README.md:85-93` [11_ai_native_everything/README.md:85-93]()

---

## 9.3 Courses: AI Infra, Trae and Multi-Agent Training

The repository provides structured educational curricula covering foundational AI infrastructure, intelligent IDE utilization, and multi-agent development [10_ai_related_course/README.md:1-12](). Key materials include the **Token Factory** lecture series analyzing cost reduction levers across model architectures, hardware, serving engines, and infrastructure [10_ai_related_course/README.md:10-28](); the Trae five-stage programming course [10_ai_related_course/README.md:39-47](); and multi-agent systems training leveraging `LangGraph` and `LangSmith` [10_ai_related_course/README.md:33-38]().

For details, see [Courses: AI Infra, Trae and Multi-Agent Training](#9.3).

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CourseCurriculum["Curriculum Objectives"] --> AIInfra["Token Factory Lecture"]
        CourseCurriculum --> TraeCourse["Trae Programming Course"]
        CourseCurriculum --> AgentTraining["Multi-Agent System Training"]
    end

    subgraph "CodeEntitySpace"
        AIInfra --> InfraScript["ai_infra_lecture/入门级/README.md"]
        TraeCourse --> TraeReadme["trae/README.md"]
        AgentTraining --> MultiAgentPath["multi_agent_system/multi_agent_training/README.md"]
        AgentTraining --> LangGraphEngine["LangGraph Workflow Modules"]
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Curriculum design linking high-level course topics to repository directories and execution modules.*

Sources: `10_ai_related_course/README.md:1-54` [10_ai_related_course/README.md:1-53]()

---

## 9.4 LLM Programming and Misc Resources

The miscellaneous and programming section captures cross-cutting resources, version release logs, and curated literature maps [99_misc/README.md:1-9](). This includes the v4.0 release documentation detailing repository-wide refactoring statistics and architectural evolution [99_misc/v4-release/article.md:1-52](), book recommendations spanning hardware to agent systems [99_misc/README.md:6](), local deployment walkthroughs for models like DeepSeek-R1 [99_misc/README.md:7](), and `Token Factory` talk materials [99_misc/README.md:9]().

For details, see [LLM Programming and Misc Resources](#9.4).

Sources: `99_misc/README.md:1-10`, `99_misc/v4-release/article.md:1-53` [99_misc/README.md:1-9](), [99_misc/v4-release/article.md:1-52]()

---

