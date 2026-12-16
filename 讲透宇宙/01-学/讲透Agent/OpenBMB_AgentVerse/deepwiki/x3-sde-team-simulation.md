<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/AgentVerse · extra page SDE Team Simulation · fetched 2026-11-13 -->

# SDE Team Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agentverse/memory/sde_team.py](agentverse/memory/sde_team.py)
- [agentverse/memory_manipulator/basic.py](agentverse/memory_manipulator/basic.py)

</details>



The SDE Team Simulation is a built-in simulation environment in AgentVerse that models a software development team with LLM-based agents performing distinct roles in the software development lifecycle. This simulation demonstrates how multiple agents can collaborate on coding tasks through an iterative process of writing, testing, and reviewing code.

For information about creating your own custom simulations, see [Creating Custom Simulations](#4.3).

## Overview

This simulation creates a virtual software development environment where specialized agents interact to complete coding tasks. Based on the implementation of the memory system, the simulation focuses on three core activities in software development:

1. Code writing (implementation)
2. Code testing (verification) 
3. Code review (quality assessment)

These activities form an iterative cycle typical in professional software development teams.

## Agent Roles

The SDE Team Simulation involves three distinct agent roles, as evidenced by the memory system implementation:

| Role | Description | Primary Responsibility |
|------|-------------|------------------------|
| Code Writer | Implements software features | Creating and modifying code |
| Code Tester | Validates code functionality | Testing and identifying issues |
| Code Reviewer | Evaluates code quality | Providing feedback and improvement suggestions |

Each agent is specialized to perform its role in the software development process, with appropriate prompts and objectives.

Sources: [agentverse/memory/sde_team.py:25-32]()

## Memory System

The simulation uses a specialized memory implementation called `SdeTeamMemory` that handles the unique interaction patterns between different roles in a software development team.

### Memory Component Architecture

```mermaid
classDiagram
    BaseMemory <|-- SdeTeamMemory
    
    class BaseMemory {
        +add_message(messages: List[Message])
        +to_string() : str
        +reset()
    }
    
    class SdeTeamMemory {
        +buffer: str
        +add_message(messages: List[Message])
        +to_string() : str
        +reset()
    }
```

Sources: [agentverse/memory/sde_team.py:15-38]()

The `SdeTeamMemory` class:
- Is registered with the memory registry as "sde_team" [agentverse/memory/sde_team.py:15]()
- Inherits from the base `BaseMemory` class [agentverse/memory/sde_team.py:16]()
- Uses a string buffer to store messages [agentverse/memory/sde_team.py:21]()
- Implements specialized handling for messages from different agent roles
- Provides methods to access and reset the stored information

### Message Handling Logic

The most revealing aspect of the SDE Team Simulation is how the memory system handles messages from different agent roles:

```mermaid
flowchart TD
    A["add_message()"] --> B{"From which agent?"}
    B -->|"code_writer"| C["Replace buffer\nwith new content"]
    B -->|"code_tester"| D["Append to buffer\nwith separator"]
    B -->|"code_reviewer"| E["Append to buffer\nwith separator"]
```

Sources: [agentverse/memory/sde_team.py:23-32]()

The specific handling for each agent type:
- Code Writer: `self.buffer = new_lines` [agentverse/memory/sde_team.py:26]()
- Code Tester: `self.buffer += "\n\n" + new_lines` [agentverse/memory/sde_team.py:28-29]()
- Code Reviewer: `self.buffer += "\n\n" + new_lines` [agentverse/memory/sde_team.py:31-32]()

This pattern creates a sequential record of the development process that preserves the most recent code along with its associated test results and reviews.

## Workflow Process

Based on the memory handling pattern and the general AgentVerse architecture, the SDE Team Simulation follows this workflow:

```mermaid
graph TD
    A["Initialize Simulation"] --> B["Code Writer\ncreates/modifies code"]
    B --> C["Code Tester\ntests the code"]
    C --> D["Code Reviewer\nreviews the code"]
    D --> E{"Requirements\nmet?"}
    E -->|"No"| B
    E -->|"Yes"| F["End Simulation"]
```

This represents an iterative software development process where code is written, tested, and reviewed in cycles until it meets the specified requirements.

Sources: [agentverse/memory/sde_team.py:23-32]()

## System Integration

The SDE Team Simulation integrates with the broader AgentVerse framework as shown below:

```mermaid
graph TD
    subgraph "AgentVerse Framework"
        REG["Registry System"]
        SIM["Simulation System"]
    end
    
    subgraph "SDE Team Components"
        STM["SdeTeamMemory"]
        STE["SdeTeamEnvironment"]
        CW["CodeWriter Agent"]
        CT["CodeTester Agent"]
        CR["CodeReviewer Agent"]
    end
    
    REG -->|"Registers"| STM
    SIM -->|"Uses"| STE
    
    STE -->|"Contains"| CW
    STE -->|"Contains"| CT
    STE -->|"Contains"| CR
    
    CW -->|"Uses"| STM
    CT -->|"Uses"| STM
    CR -->|"Uses"| STM
```

Sources: [agentverse/memory/sde_team.py:15](), [agentverse/memory_manipulator/basic.py:10-17]()

The simulation leverages the registry pattern of AgentVerse, with `SdeTeamMemory` registered under the name "sde_team" for use within the simulation.

## Practical Usage

### Configuration

To use the SDE Team Simulation, you would typically create a configuration file specifying the environment, agents, and task. Based on the AgentVerse configuration pattern, a typical configuration might look like:

```yaml
name: sde_team_simulation
environment:
  env_type: sde_team
  max_turns: 10
agents:
  - name: code_writer
    role: code_writer
    memory:
      memory_type: sde_team
    llm:
      llm_type: openai
      model_name: gpt-4
  - name: code_tester
    role: code_tester
    memory:
      memory_type: sde_team
    llm:
      llm_type: openai
      model_name: gpt-4
  - name: code_reviewer
    role: code_reviewer
    memory:
      memory_type: sde_team
    llm:
      llm_type: openai
      model_name: gpt-4
task:
  description: "Create a Python function that calculates the Fibonacci sequence"
```

### Running the Simulation

After creating the configuration file, you can run the simulation using the AgentVerse CLI:

```bash
python -m agentverse.run --task sde_team --config path/to/config.yaml
```

Or through the AgentVerse GUI, where you can observe the agents' interactions in real-time.

### Interaction Flow

A typical interaction sequence in the SDE Team Simulation would be:

```mermaid
sequenceDiagram
    participant CW as "Code Writer"
    participant CT as "Code Tester"
    participant CR as "Code Reviewer"
    participant STM as "SdeTeamMemory"
    
    CW->>STM: Send code implementation
    Note over STM: Buffer contains only code writer's message
    CT->>STM: Send test results
    Note over STM: Buffer contains code + test results
    CR->>STM: Send code review
    Note over STM: Buffer contains code + test results + review
    CW->>STM: Send revised code implementation
    Note over STM: Buffer reset with new code version
```

Sources: [agentverse/memory/sde_team.py:23-32]()

## Applications and Extensions

The SDE Team Simulation can be used for:

- **Educational purposes**: Teaching software development practices and team dynamics
- **Research**: Studying collaborative problem-solving in AI systems
- **Development**: Testing approaches to automated coding and code review
- **Process Improvement**: Simulating and optimizing software development workflows

The simulation can be extended by:
- Adding more specialized roles (e.g., DevOps engineer, UI designer)
- Integrating with actual development tools and environments
- Implementing more sophisticated testing and review processes
- Adding metrics for code quality and team efficiency

Through these extensions, the SDE Team Simulation can model increasingly complex and realistic software development scenarios.

---

