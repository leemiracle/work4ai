<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-M2.5 · page 4 MiniMax Agent Platform · fetched 2026-12-14 -->

# MiniMax Agent Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the MiniMax Agent Platform (agent.minimax.io), a web-based agentic interface where M2.5 delivers autonomous task completion capabilities. The platform provides Office Skills (Word, PowerPoint, Excel), a user-created Expert system, and MAX mode for automatic file type detection. For programmatic API access, see [API Platform](#5). For local deployment options, see [Local Deployment](#6).

Sources: [README.md:1-250]()

---

## Platform Overview

The MiniMax Agent Platform is a production deployment of the M2.5 model designed for agentic workflows. It is accessible at https://agent.minimax.io/ and serves as the primary interface for users who need autonomous task completion rather than direct API integration.

**Key Characteristics:**
- **Fully Deployed M2.5**: The M2.5 model has been completely integrated into the platform, providing the full range of model capabilities including tool calling, reasoning, and multi-turn task execution.
- **Standardized Office Skills**: Core information-processing capabilities for Word, PowerPoint, and Excel are deeply integrated as reusable skills.
- **Expert System**: Over 10,000 user-created Experts that combine Office Skills with domain-specific expertise.
- **Autonomous Operation**: The platform handles multi-turn workflows without manual intervention, with quality validation through the GDPval-MM framework.

Sources: [README.md:165-177](), [README.md:181]()

```mermaid
graph TB
    Users["Users"]
    AgentPlatform["agent.minimax.io<br/>MiniMax Agent Platform"]
    M25Model["MiniMax-M2.5 Model<br/>Fully Deployed"]
    
    subgraph "Core Capabilities"
        MAXMode["MAX Mode<br/>File Type Detection"]
        OfficeSkills["Office Skills<br/>Word/PPT/Excel"]
        ExpertSystem["Expert System<br/>10,000+ Custom Experts"]
    end
    
    subgraph "Execution Layer"
        ToolCalling["Tool Calling System<br/>minimax-m2 parser"]
        Reasoning["Reasoning System<br/>minimax-append-think"]
        Autonomous["Autonomous Execution<br/>Multi-turn Workflows"]
    end
    
    QualityValidation["GDPval-MM Framework<br/>Quality Validation"]
    
    Users --> AgentPlatform
    AgentPlatform --> MAXMode
    AgentPlatform --> OfficeSkills
    AgentPlatform --> ExpertSystem
    
    MAXMode --> M25Model
    OfficeSkills --> M25Model
    ExpertSystem --> M25Model
    
    M25Model --> ToolCalling
    M25Model --> Reasoning
    
    ToolCalling --> Autonomous
    Reasoning --> Autonomous
    
    Autonomous --> QualityValidation
```

**Diagram: MiniMax Agent Platform Architecture Overview**

Sources: [README.md:165-177]()

---

## MAX Mode

MAX Mode is the platform's intelligent file type detection system that automatically loads the appropriate Office Skills based on the file extension of uploaded documents.

**Detection Mechanism:**
- Detects `.docx` files → loads Word Skills
- Detects `.pptx` files → loads PowerPoint Skills  
- Detects `.xlsx` files → loads Excel Skills

This automatic skill loading improves task output quality by ensuring that the correct formatting, editing, and calculation capabilities are available for the specific file type being processed.

Sources: [README.md:169-170]()

```mermaid
flowchart LR
    Upload["User Uploads File"]
    
    MAXMode["MAX Mode<br/>File Type Detection"]
    
    DocxDetect{".docx<br/>detected?"}
    PptxDetect{".pptx<br/>detected?"}
    XlsxDetect{".xlsx<br/>detected?"}
    
    WordSkill["Load Word Skills<br/>Formatting & Templates"]
    PPTSkill["Load PowerPoint Skills<br/>Design & Editing"]
    ExcelSkill["Load Excel Skills<br/>Calculations & Analysis"]
    
    M25Process["M2.5 Model Processing<br/>with Loaded Skills"]
    
    Upload --> MAXMode
    MAXMode --> DocxDetect
    
    DocxDetect -->|Yes| WordSkill
    DocxDetect -->|No| PptxDetect
    
    PptxDetect -->|Yes| PPTSkill
    PptxDetect -->|No| XlsxDetect
    
    XlsxDetect -->|Yes| ExcelSkill
    
    WordSkill --> M25Process
    PPTSkill --> M25Process
    ExcelSkill --> M25Process
```

**Diagram: MAX Mode File Type Detection and Skill Loading**

Sources: [README.md:169-170]()

---

## Office Skills

Office Skills are standardized, reusable capabilities distilled from core information-processing tasks. These skills are deeply integrated into the MiniMax Agent Platform and provide structured approaches to document creation, presentation editing, and spreadsheet calculations.

### Word Skills

Word Skills handle document formatting, template application, and structured text generation. Rather than producing raw blocks of text, Word Skills ensure outputs follow proper document formatting standards.

**Capabilities:**
- Document formatting and structure
- Template application
- Style management
- Section organization

**Use Case Example**: When combined with a research framework SOP (Standard Operating Procedure), Word Skills enable the Agent to automatically fetch data, organize analytical logic, and output properly formatted research reports following the established framework structure.

Sources: [README.md:169-174]()

### PowerPoint Skills

PowerPoint Skills manage presentation design, slide editing, and visual layout tasks.

**Capabilities:**
- Slide design and layout
- Content organization across slides
- Visual formatting
- Template application

Sources: [README.md:169]()

### Excel Skills

Excel Skills provide spreadsheet calculation, data analysis, and financial modeling capabilities. These skills are particularly important for complex financial workflows.

**Capabilities:**
- Formula creation and validation
- Data calculations
- Financial modeling
- Risk control logic implementation

**Use Case Example**: When combined with an organization's proprietary modeling standards, Excel Skills enable the Agent to follow specific risk control logic and calculation standards to automatically generate and validate complex financial models, rather than producing basic spreadsheets.

Sources: [README.md:169-174](), [README.md:247-248]()

```mermaid
graph TB
    subgraph "Word Skills"
        WordFormat["Document Formatting"]
        WordTemplate["Template Application"]
        WordStructure["Section Organization"]
    end
    
    subgraph "PowerPoint Skills"
        PPTDesign["Slide Design"]
        PPTLayout["Content Layout"]
        PPTFormat["Visual Formatting"]
    end
    
    subgraph "Excel Skills"
        ExcelCalc["Formula Calculations"]
        ExcelModel["Financial Modeling"]
        ExcelValidation["Data Validation"]
    end
    
    M25Core["M2.5 Model Core"]
    
    WordFormat --> M25Core
    WordTemplate --> M25Core
    WordStructure --> M25Core
    
    PPTDesign --> M25Core
    PPTLayout --> M25Core
    PPTFormat --> M25Core
    
    ExcelCalc --> M25Core
    ExcelModel --> M25Core
    ExcelValidation --> M25Core
    
    M25Core --> ToolSystem["Tool Calling System"]
    M25Core --> ReasoningSystem["Reasoning System"]
```

**Diagram: Office Skills Integration with M2.5 Core**

Sources: [README.md:169-174]()

---

## Expert System

The Expert System allows users to create reusable Experts by combining Office Skills with domain-specific industry expertise. This creates tailored agents for specific task scenarios that maintain both technical capability (via Office Skills) and domain knowledge.

### Expert Architecture

An Expert is composed of:
1. **Office Skill(s)**: One or more of Word, PowerPoint, or Excel Skills
2. **Domain Expertise**: Industry-specific knowledge, frameworks, SOPs, or standards
3. **Task Context**: Specific scenario or use case definition

**Expert Count**: As of the documentation date, users have built over 10,000 Experts on the platform, and this number continues to grow.

Sources: [README.md:171-176]()

### Research Expert Example

**Composition**:
- Office Skill: Word Skills
- Domain Expertise: Mature research framework SOP
- Task Context: Industry research and analysis

**Workflow**:
1. Agent receives research task
2. Follows established research framework structure
3. Automatically fetches required data
4. Organizes analytical logic according to SOP
5. Outputs properly formatted research report using Word Skills

Sources: [README.md:173-174]()

### Financial Modeling Expert Example

**Composition**:
- Office Skill: Excel Skills
- Domain Expertise: Organization's proprietary modeling standards
- Task Context: Financial modeling and validation

**Workflow**:
1. Agent receives financial modeling task
2. Applies specific risk control logic
3. Follows organization's calculation standards
4. Automatically generates complex financial models
5. Validates outputs using Excel Skills

Sources: [README.md:173-174]()

### Pre-Built Expert Suites

MiniMax has also built multiple sets of deeply optimized, ready-to-use Expert suites on the platform for high-frequency scenarios:
- Office work
- Finance
- Programming

Sources: [README.md:175-176]()

```mermaid
graph TB
    User["User Defines Expert"]
    
    subgraph "Expert Components"
        OfficeSkillSelect["Select Office Skills<br/>Word/PPT/Excel"]
        DomainKnowledge["Add Domain Expertise<br/>SOPs/Standards/Frameworks"]
        TaskContext["Define Task Scenario"]
    end
    
    ExpertInstance["Created Expert<br/>Reusable Agent"]
    
    subgraph "Example: Research Expert"
        ResearchSOP["Research Framework SOP"]
        WordSkillsR["Word Skills"]
        ResearchExpert["Research Expert"]
    end
    
    subgraph "Example: Finance Expert"
        FinanceStandards["Modeling Standards"]
        ExcelSkillsF["Excel Skills"]
        FinanceExpert["Financial Modeling Expert"]
    end
    
    ExpertLibrary["Expert Library<br/>10,000+ User-Created Experts"]
    
    User --> OfficeSkillSelect
    User --> DomainKnowledge
    User --> TaskContext
    
    OfficeSkillSelect --> ExpertInstance
    DomainKnowledge --> ExpertInstance
    TaskContext --> ExpertInstance
    
    ResearchSOP --> ResearchExpert
    WordSkillsR --> ResearchExpert
    
    FinanceStandards --> FinanceExpert
    ExcelSkillsF --> FinanceExpert
    
    ExpertInstance --> ExpertLibrary
    ResearchExpert --> ExpertLibrary
    FinanceExpert --> ExpertLibrary
```

**Diagram: Expert System Architecture and Creation Flow**

Sources: [README.md:171-176]()

---

## Integration with M2.5 Model

The Agent Platform leverages the full capabilities of the M2.5 model, which has been extensively trained with reinforcement learning in hundreds of thousands of complex real-world environments. This training specifically focused on agentic tasks, tool use, and long-horizon task completion.

### Model Capabilities in Agent Context

**Tool Calling**: The platform uses the `minimax-m2` parser for structured tool invocation, enabling the Agent to call Office Skills and external tools as needed during task execution.

**Reasoning**: The `minimax-append-think` reasoning system allows the model to plan task decomposition and execution strategies before taking action.

**Multi-Turn Execution**: The model handles complex workflows that span multiple turns of interaction, maintaining context and task state throughout the process.

Sources: [README.md:57-61](), [README.md:167]()

```mermaid
flowchart TB
    TaskInput["User Task Input"]
    
    subgraph "M2.5 Model Core"
        TaskAnalysis["Task Analysis"]
        Decomposition["Task Decomposition<br/>minimax-append-think"]
        Planning["Execution Planning"]
    end
    
    subgraph "Execution Systems"
        ToolParser["Tool Calling Parser<br/>minimax-m2"]
        SkillInvoke["Office Skills Invocation"]
        ExpertInvoke["Expert Invocation"]
        ExternalTools["External Tool Calls"]
    end
    
    subgraph "Multi-Turn Loop"
        Execute["Execute Current Step"]
        ValidateStep["Validate Step Output"]
        NextStep{More Steps?}
        Continue["Continue to Next Step"]
        Complete["Task Complete"]
    end
    
    QualityCheck["GDPval-MM Validation<br/>Quality & Professionalism"]
    
    TaskInput --> TaskAnalysis
    TaskAnalysis --> Decomposition
    Decomposition --> Planning
    
    Planning --> ToolParser
    ToolParser --> SkillInvoke
    ToolParser --> ExpertInvoke
    ToolParser --> ExternalTools
    
    SkillInvoke --> Execute
    ExpertInvoke --> Execute
    ExternalTools --> Execute
    
    Execute --> ValidateStep
    ValidateStep --> NextStep
    
    NextStep -->|Yes| Continue
    NextStep -->|No| Complete
    
    Continue --> Planning
    Complete --> QualityCheck
```

**Diagram: M2.5 Model Integration and Task Execution Flow**

Sources: [README.md:57-61](), [README.md:167]()

---

## Autonomous Task Completion

The Agent Platform is designed for autonomous multi-turn task completion, where the M2.5 model handles complex workflows without requiring manual intervention at each step.

### Autonomous Execution Characteristics

**Multi-Turn Workflows**: Tasks are automatically decomposed into multiple steps, with the Agent executing each step sequentially while maintaining context across turns.

**Efficient Decision-Making**: Compared to previous generations, M2.5 demonstrates significantly improved decision-making:
- Approximately 20% fewer rounds needed to complete tasks
- More precise search and tool use patterns
- Better token efficiency (average 3.52M tokens vs 3.72M for M2.1 on SWE-Bench Verified)

**Speed**: Task completion is 37% faster than M2.1, matching the speed of Claude Opus 4.6 (22.8 minutes vs 31.3 minutes average on SWE-Bench Verified).

Sources: [README.md:109-110](), [README.md:125-128]()

### Quality Validation: GDPval-MM Framework

The platform uses the GDPval-MM (GDP Validation - MiniMax) framework to assess both the quality of deliverables and the professionalism of the agent's execution trajectory.

**Validation Dimensions**:
1. **Deliverable Quality**: Final output meets task requirements and quality standards
2. **Trajectory Professionalism**: Agent's execution path demonstrates efficient, logical task decomposition and tool use
3. **Token Cost Monitoring**: Tracks token usage across entire workflow to estimate real-world productivity gains

**Evaluation Method**: Pairwise comparisons against other models, where an LLM-as-a-judge performs win/tie/loss judgments on complete trajectories.

**Performance**: M2.5 achieved an average win rate of 59.0% in comparisons against mainstream models on the GDPval-MM benchmark.

Sources: [README.md:113-114](), [README.md:246]()

```mermaid
graph TB
    TaskStart["Task Initiated"]
    
    subgraph "Autonomous Execution Loop"
        StepPlan["Plan Current Step"]
        SelectTool["Select Tools/Skills"]
        ExecuteStep["Execute Step"]
        CaptureOutput["Capture Output"]
        EvaluateProgress["Evaluate Progress"]
        DecideNext{Task Complete?}
    end
    
    subgraph "GDPval-MM Validation"
        DeliverableQuality["Assess Deliverable Quality<br/>Requirements Met?"]
        TrajectoryProf["Assess Trajectory Professionalism<br/>Efficient Execution?"]
        TokenCost["Monitor Token Cost<br/>Productivity Estimate"]
        PairwiseCompare["Pairwise Comparison<br/>LLM-as-a-Judge"]
    end
    
    FinalOutput["Final Task Output"]
    ValidationReport["Validation Report<br/>Quality Score & Metrics"]
    
    TaskStart --> StepPlan
    StepPlan --> SelectTool
    SelectTool --> ExecuteStep
    ExecuteStep --> CaptureOutput
    CaptureOutput --> EvaluateProgress
    EvaluateProgress --> DecideNext
    
    DecideNext -->|No| StepPlan
    DecideNext -->|Yes| FinalOutput
    
    FinalOutput --> DeliverableQuality
    FinalOutput --> TrajectoryProf
    
    CaptureOutput --> TokenCost
    
    DeliverableQuality --> PairwiseCompare
    TrajectoryProf --> PairwiseCompare
    TokenCost --> PairwiseCompare
    
    PairwiseCompare --> ValidationReport
```

**Diagram: Autonomous Task Completion and GDPval-MM Validation Workflow**

Sources: [README.md:109-110](), [README.md:113-114](), [README.md:125-128](), [README.md:246]()

---

## Real-World Usage and Impact

### Internal Adoption at MiniMax

MiniMax itself has been among the first to benefit from M2.5's capabilities through the Agent Platform. The model's integration into daily operations demonstrates real-world viability of autonomous agent systems.

**Overall Task Automation**:
- **30% of overall tasks** are autonomously completed by M2.5
- Tasks span multiple functions: R&D, product, sales, HR, and finance
- Penetration rate continues to rise

**Coding Scenarios**:
- **80% of newly committed code** is generated by M2.5
- Demonstrates particularly strong performance in development workflows
- Encompasses full development lifecycle: system design, environment setup, development, iteration, code review, and testing

Sources: [README.md:177-178]()

### Training Environment Scale

The M2.5 model's effectiveness in the Agent Platform is attributed to its extensive training:
- Trained in **over 200,000 real-world environments**
- Covers **10+ programming languages** (Go, C, C++, TypeScript, Rust, Kotlin, Python, Java, JavaScript, PHP, Lua, Dart, Ruby)
- Spans multiple platforms: Web, Android, iOS, Windows
- Includes full-stack development: server-side APIs, business logic, databases, and frontend

Sources: [README.md:79-80](), [README.md:145]()

```mermaid
graph LR
    subgraph "MiniMax Internal Usage"
        RD["R&D<br/>80% code generation"]
        Product["Product<br/>Autonomous tasks"]
        Sales["Sales<br/>Autonomous tasks"]
        HR["HR<br/>Autonomous tasks"]
        Finance["Finance<br/>Autonomous tasks"]
    end
    
    AgentPlatform["MiniMax Agent Platform<br/>agent.minimax.io"]
    
    M25Model["M2.5 Model<br/>200k+ training environments"]
    
    subgraph "Metrics"
        TaskAutomation["30% Overall Task Automation<br/>Across all functions"]
        CodeGeneration["80% New Code Generated<br/>In coding scenarios"]
        Penetration["Rising Penetration Rate<br/>Continuous growth"]
    end
    
    RD --> AgentPlatform
    Product --> AgentPlatform
    Sales --> AgentPlatform
    HR --> AgentPlatform
    Finance --> AgentPlatform
    
    AgentPlatform --> M25Model
    
    M25Model --> TaskAutomation
    M25Model --> CodeGeneration
    M25Model --> Penetration
```

**Diagram: Real-World Usage Metrics at MiniMax**

Sources: [README.md:177-178]()

---

## Access and Getting Started

To access the MiniMax Agent Platform:

**URL**: https://agent.minimax.io/

**Related Resources**:
- For API-based integration instead of web-based agent interface, see [API Platform](#5)
- For self-hosted deployment, see [Local Deployment](#6)
- For tool calling implementation details, see [Tool Calling](#7)

Sources: [README.md:181]()

---

