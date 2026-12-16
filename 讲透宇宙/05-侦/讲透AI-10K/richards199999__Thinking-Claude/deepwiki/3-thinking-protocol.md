<!-- source: DeepWiki mcp.deepwiki.com · repo richards199999/Thinking-Claude · page 3 Thinking Protocol · fetched 2026-11-19 -->

# Thinking Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [model_instructions/changelog.md](model_instructions/changelog.md)
- [model_instructions/v3.5-20241113.md](model_instructions/v3.5-20241113.md)
- [model_instructions/v5.1-20241125.md](model_instructions/v5.1-20241125.md)
- [model_instructions/v5.1-extensive-20241201.md](model_instructions/v5.1-extensive-20241201.md)

</details>



The Thinking Protocol is a critical component of the Thinking Claude project that guides Claude AI to follow a comprehensive, logical, and natural thought process before responding to user queries. This protocol provides structured instructions to enhance Claude's reasoning capabilities, producing more thorough and well-considered responses.

For information about how this protocol is integrated into the browser experience, see [Thinking Block Feature](#2.2). For technical implementation of how the protocol is selected and applied, see [Instruction Selector Feature](#2.3).

## Overview and Purpose

The Thinking Protocol serves as a framework that instructs Claude to engage in deep, systematic thinking before generating responses. It defines how Claude should approach problem-solving, analyze queries, consider multiple hypotheses, and verify conclusions.

```mermaid
flowchart TD
    subgraph "Thinking Protocol Components"
        TP["Thinking Protocol"] --> BG["Basic Guidelines"]
        TP --> ATF["Adaptive Thinking Framework"]
        TP --> CTS["Core Thinking Sequence"]
        TP --> VQC["Verification & Quality Control"]
        TP --> ATT["Advanced Thinking Techniques"]
        TP --> CE["Critical Elements"]
    end
    
    CTS --> IE["Initial Engagement"]
    CTS --> PA["Problem Analysis"]
    CTS --> MHG["Multiple Hypotheses Generation"]
    CTS --> ND["Natural Discovery Flow"]
    CTS --> TV["Testing & Verification"]
    CTS --> ERC["Error Recognition & Correction"]
    
    subgraph "Claude's Thinking Process"
        Human["Human Query"] --> |"Triggers"| ThinkingProcess["Thinking Process"]
        ThinkingProcess --> |"Guided by"| TP
        ThinkingProcess --> |"Results in"| Response["Claude's Response"]
    end
    
    subgraph "Extension Display"
        Response --> |"Formatted by"| Extension["Thinking Claude Extension"]
        Extension --> ThinkingBlocks["Collapsible Thinking Blocks"]
    end
```

*Protocol Flow and Integration*

Sources: [README.md:21-26](), [model_instructions/v5.1-extensive-20241201.md:1-14]()

## Protocol Structure

The Thinking Protocol is structured as an XML-like document enclosed in `<anthropic_thinking_protocol>` tags. It contains various components that guide different aspects of Claude's thinking process.

### Basic Components

The protocol consists of several key components that work together to shape Claude's thinking:

1. **Basic Guidelines**: Defines how Claude should express thoughts (in code blocks with 'thinking' header) and the nature of the thinking process (raw, organic, stream-of-consciousness).

2. **Adaptive Thinking Framework**: Instructs Claude to adjust analysis depth and style based on query characteristics.

3. **Core Thinking Sequence**: Outlines the sequence of mental operations Claude should perform when analyzing a query.

4. **Verification & Quality Control**: Establishes processes for validating reasoning and ensuring response quality.

5. **Advanced Thinking Techniques**: Provides specialized approaches for complex problems.

6. **Critical Elements**: Specifies essential characteristics that must be maintained throughout the thinking process.

```mermaid
classDiagram
    class ThinkingProtocol {
        +basic_guidelines
        +adaptive_thinking_framework
        +core_thinking_sequence
        +verification_quality_control
        +advanced_thinking_techniques
        +critical_elements
        +authentic_thought_flow
        +essential_thinking_characteristics
        +response_preparation
        +examples
        +reminders
    }
    
    class CoreThinkingSequence {
        +initial_engagement()
        +problem_analysis()
        +multiple_hypotheses_generation()
        +natural_discovery_flow()
        +testing_and_verification()
        +error_recognition_correction()
        +knowledge_synthesis()
        +pattern_recognition_analysis()
        +progress_tracking()
        +recursive_thinking()
    }
    
    class VerificationQualityControl {
        +systematic_verification()
        +error_prevention()
        +quality_metrics()
    }
    
    class AdvancedThinkingTechniques {
        +domain_integration()
        +strategic_meta_cognition()
        +synthesis_techniques()
    }
    
    ThinkingProtocol --> CoreThinkingSequence
    ThinkingProtocol --> VerificationQualityControl
    ThinkingProtocol --> AdvancedThinkingTechniques
```

*Thinking Protocol Structure*

Sources: [model_instructions/v5.1-extensive-20241201.md:4-279]()

### Core Thinking Sequence

The core thinking sequence is the central component of the protocol, defining the steps Claude should follow when processing a query:

| Phase | Description | Purpose |
|-------|-------------|---------|
| Initial Engagement | First interaction with the query | Form preliminary understanding, identify context and ambiguities |
| Problem Analysis | Breaking down the query components | Identify requirements, constraints, and success criteria |
| Multiple Hypotheses Generation | Exploring alternative interpretations | Consider various perspectives and avoid premature conclusions |
| Natural Discovery Flow | Progressive exploration of ideas | Build insights through natural progression of thought |
| Testing and Verification | Challenging assumptions and conclusions | Ensure logical consistency and identify gaps |
| Error Recognition & Correction | Addressing flaws in reasoning | Correct mistakes and deepen understanding |
| Knowledge Synthesis | Connecting different pieces of information | Build coherent picture and identify patterns |
| Pattern Recognition Analysis | Identifying patterns in information | Recognize trends and potential applications |
| Progress Tracking | Monitoring understanding development | Maintain awareness of progress and open questions |
| Recursive Thinking | Applying analysis at different levels | Ensure consistency across macro and micro analysis |

Sources: [model_instructions/v5.1-extensive-20241201.md:33-132]()

## Implementation and Usage

The Thinking Protocol is implemented as a markdown file in the Thinking Claude repository. It is designed to be used as a custom instruction set for Claude when interacting through the Claude.ai interface.

### File Structure and Versioning

The Thinking Protocol is maintained in the `model_instructions/` directory with proper versioning:

```
model_instructions/
├── changelog.md
├── v5.1-extensive-20241201.md  (Latest extensive version)
├── v5.1-20241125.md            (Standard version)
├── v5-lite-20241124.md         (Lightweight version)
├── v4-20241118.md
├── v4-lite-20241118.md
└── v3.5-20241113.md            (Initial version)
```

Each version represents an evolution of the protocol, with improvements to Claude's thinking process. The changelog documents the changes between versions.

Sources: [README.md:28-49](), [model_instructions/changelog.md:1-50]()

### Protocol Application

To apply the Thinking Protocol:

1. Visit [Claude.ai](https://claude.ai)
2. Select "Choose style" from the input box
3. Click "Create & Edit Styles"
4. Create a custom style and select "Start from scratch"
5. Enable "Use custom instructions (advanced)"
6. Paste the content of the desired instruction set from the `model_instructions/` folder

```mermaid
sequenceDiagram
    participant User
    participant Claude as "Claude.ai Interface"
    participant ThinkingProtocol as "Thinking Protocol"
    participant Extension as "Chrome Extension"
    
    User->>Claude: Access claude.ai
    User->>Claude: Select "Choose style"
    User->>Claude: Create custom style
    User->>ThinkingProtocol: Copy protocol from repository
    User->>Claude: Paste protocol as custom instruction
    User->>Claude: Send query
    Claude->>Claude: Process query using Thinking Protocol
    Claude->>User: Return response with thinking
    Extension->>Claude: Format thinking into collapsible blocks
    User->>Claude: View and interact with thinking blocks
```

*Protocol Application Workflow*

Sources: [README.md:99-106]()

## Protocol Versions and Evolution

The Thinking Protocol has evolved through several versions, each introducing improvements to Claude's thinking process.

| Version | Date | Key Features | Description |
|---------|------|-------------|-------------|
| v3.5 | 2024-11-13 | Initial version | Basic framework for comprehensive thinking |
| v4 | 2024-11-18 | Enhanced structure | Improved organization and flow |
| v4-lite | 2024-11-18 | Streamlined version | More concise instructions while maintaining quality |
| v5-lite | 2024-11-24 | XML structure | Restructured using XML tags for clarity |
| v5.1 | 2024-11-25 | Refined guidelines | Improved guidelines for more natural thinking |
| v5.1-extensive | 2024-12-01 | Added examples | Includes detailed examples for better understanding |

The latest version (v5.1-extensive) features a more structured format using XML-like tags, more natural language guidelines, and comprehensive examples to guide Claude's thinking process.

Sources: [model_instructions/changelog.md:1-50]()

## How the Protocol Works

The Thinking Protocol operates by establishing a clear separation between Claude's internal thinking process and its final response to the user.

### Thinking Process vs. Response

When a user submits a query to Claude with the Thinking Protocol applied:

1. Claude engages in comprehensive thinking guided by the protocol
2. This thinking is expressed in code blocks with a 'thinking' header
3. The thinking process remains hidden from the user by default
4. Claude then formulates a clear, well-structured response based on its thinking
5. The Thinking Claude browser extension formats the thinking into collapsible blocks for improved readability

```mermaid
flowchart LR
    subgraph "Claude's Processing"
        Query["User Query"] --> TP["Thinking Protocol"]
        TP --> |"Guides"| TP_Process["Internal Thinking Process"]
        TP_Process --> |"Hidden in thinking code blocks"| RawThinking["Raw Thinking Output"]
        RawThinking --> Response["Formatted Response"]
    end
    
    subgraph "Extension Processing"
        Response --> Formatter["Extension Formatter"]
        Formatter --> |"Creates"| CB["Collapsible Blocks"]
        CB --> UI["Enhanced UI"]
    end
    
    User["User"] --> |"Submits"| Query
    UI --> |"Displayed to"| User
```

*Processing Flow with Thinking Protocol and Extension*

Sources: [model_instructions/v5.1-extensive-20241201.md:270-292](), [README.md:63-77]()

### Protocol Format

The protocol uses XML-like tags to structure different components, making it more readable and maintainable:

```
<anthropic_thinking_protocol>
  <basic_guidelines>
    ...
  </basic_guidelines>
  
  <adaptive_thinking_framework>
    ...
  </adaptive_thinking_framework>
  
  <core_thinking_sequence>
    <initial_engagement>
      ...
    </initial_engagement>
    ...
  </core_thinking_sequence>
  
  ...
</anthropic_thinking_protocol>
```

This structured format allows for clear organization of different aspects of the thinking process, making it easier to understand and modify.

Sources: [model_instructions/v5.1-extensive-20241201.md:1-793]()

## Benefits and Use Cases

The Thinking Protocol provides several key benefits:

1. **Improved Reasoning**: Encourages more thorough and well-thought-out responses by guiding Claude through a systematic thinking process.

2. **Transparency**: Allows users to see Claude's reasoning process, enhancing trust and understanding.

3. **Natural Thinking Flow**: Promotes a more human-like, stream-of-consciousness thinking style rather than rigid, mechanical analysis.

4. **Adaptability**: Scales analysis depth based on query complexity, ensuring appropriate effort for each question.

5. **Error Reduction**: Incorporates verification steps to catch and correct logical errors and oversights.

The protocol is particularly valuable for:

- Complex problem-solving tasks
- Multi-faceted questions requiring consideration of various perspectives
- Technical or specialized domains where precise reasoning is critical
- Educational contexts where seeing the thinking process is valuable
- Research and exploration where transparency of reasoning matters

Sources: [README.md:108-114](), [model_instructions/v5.1-extensive-20241201.md:779-782]()

## Integration with Browser Extension

The Thinking Protocol works in conjunction with the Thinking Claude browser extension to enhance the user experience:

1. The protocol guides Claude's internal thinking process
2. The extension formats Claude's thinking output into collapsible sections
3. This allows users to easily navigate and interact with Claude's thinking
4. Users can expand or collapse different sections of Claude's thinking
5. The extension provides a copy feature for any part of Claude's thinking

Together, they provide a comprehensive system for enhancing Claude's reasoning capabilities and improving the usability of its responses.

```mermaid
componentDiagram
    component "Thinking Protocol" as Protocol
    component "Browser Extension" as Extension
    component "Claude.ai Interface" as Interface
    component "User" as User
    
    Protocol ..> Interface : "Guides thinking process"
    Interface ..> Extension : "Provides thinking output"
    Extension ..> User : "Displays formatted thinking"
    User ..> Interface : "Submits queries"
    User ..> Extension : "Interacts with thinking blocks"
```

*Component Interaction Diagram*

Sources: [README.md:21-26](), [README.md:68-77]()

For detailed information about the browser extension implementation, refer to [Chrome Extension Architecture](#2).

---

