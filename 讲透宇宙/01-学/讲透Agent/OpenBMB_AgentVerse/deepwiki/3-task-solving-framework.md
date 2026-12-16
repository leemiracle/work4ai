<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/AgentVerse · page 3 Task-Solving Framework · fetched 2026-11-13 -->

# Task-Solving Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test.yml](.github/workflows/test.yml)
- [agentverse/agents/base.py](agentverse/agents/base.py)
- [agentverse/environments/base.py](agentverse/environments/base.py)
- [agentverse/environments/tasksolving_env/basic.py](agentverse/environments/tasksolving_env/basic.py)
- [agentverse/environments/tasksolving_env/rules/base.py](agentverse/environments/tasksolving_env/rules/base.py)
- [agentverse/simulation.py](agentverse/simulation.py)
- [agentverse/tasksolving.py](agentverse/tasksolving.py)
- [agentverse/utils.py](agentverse/utils.py)
- [agentverse_command/__init__.py](agentverse_command/__init__.py)
- [agentverse_command/main_simulation_cli.py](agentverse_command/main_simulation_cli.py)
- [agentverse_command/main_tasksolving_cli.py](agentverse_command/main_tasksolving_cli.py)
- [data/mgsm/test_sample.jsonl](data/mgsm/test_sample.jsonl)

</details>



The Task-Solving Framework is a core component of AgentVerse designed to enable collaborative problem-solving using multiple language model-based agents. This framework facilitates complex problem decomposition, solution generation, evaluation, and execution through specialized agent roles working together in a structured workflow. For information about agent simulations without specific task-solving goals, see the [Simulation Framework](#4).

## Overview

The Task-Solving Framework provides a structured approach for solving complex tasks by leveraging a team of specialized agents. Unlike the Simulation Framework which focuses on agent interactions in various scenarios, the Task-Solving Framework is specifically designed for solving concrete problems, generating solutions, and executing them.

```mermaid
graph TD
    subgraph "Task-Solving Framework"
        TaskSolving["TaskSolving Class"] --> |uses| Environment["BasicEnvironment"]
        Environment --> |implements| TasksolvingRule["TasksolvingRule"]
        
        TasksolvingRule --> |contains| RoleAssigner["Role Assigner"]
        TasksolvingRule --> |contains| DecisionMaker["Decision Maker"]
        TasksolvingRule --> |contains| Executor["Executor"]
        TasksolvingRule --> |contains| Evaluator["Evaluator"]
        
        TaskSolving --> |creates| Agents["Agent Types"]
        
        Agents --> |includes| RoleAssignerAgent["Role Assigner Agent"]
        Agents --> |includes| SolverAgent["Solver Agent"] 
        Agents --> |includes| CriticAgent["Critic Agent(s)"]
        Agents --> |includes| ExecutorAgent["Executor Agent"]
        Agents --> |includes| EvaluatorAgent["Evaluator Agent"]
        Agents --> |includes| ManagerAgent["Manager Agent"]
    end
```

Sources: [agentverse/tasksolving.py:16-92](), [agentverse/environments/tasksolving_env/basic.py:18-145](), [agentverse/environments/tasksolving_env/rules/base.py:28-182](), [agentverse/utils.py:30-51]()

## Task-Solving Workflow

The Task-Solving Framework implements a specific workflow for solving tasks:

```mermaid
flowchart TD
    Start["Task Initialization"] --> RoleAssignment["Expert Recruitment (Role Assignment)"]
    RoleAssignment --> DecisionMaking["Decision Making"]
    DecisionMaking --> Execution["Execution"]
    Execution --> Evaluation["Evaluation"]
    Evaluation -->|Score < Threshold| RoleAssignment
    Evaluation -->|Score ≥ Threshold| End["Task Completed"]
    
    subgraph "Workflow Components"
        RoleAssignment <--> |handles| RoleAssigner["role_assigner()"]
        DecisionMaking <--> |handles| DecisionMaker["decision_making()"]
        Execution <--> |handles| Executor["execute()"]
        Evaluation <--> |handles| Evaluator["evaluate()"]
    end
```

Sources: [agentverse/environments/tasksolving_env/basic.py:45-109](), [agentverse/environments/tasksolving_env/rules/base.py:71-175]()

## Components

### TaskSolving Class

The `TaskSolving` class is the main entry point for the framework. It manages the task-solving process and provides methods to run the entire workflow.

Key methods:
- `from_task`: Creates a TaskSolving instance from a task configuration
- `run`: Executes the task-solving process until completion
- `singleagent_thinking`: Processes a solution with critic advice
- `reset`: Resets the environment
- `save_result`: Saves the final result to a file

Sources: [agentverse/tasksolving.py:16-92]()

### Basic Environment

The `BasicEnvironment` class manages the task-solving environment, orchestrating the interaction between agents and executing the workflow steps.

Key features:
- Manages the task description
- Tracks task progress through turns
- Coordinates the rule components for each step of the workflow
- Handles success/failure detection

Sources: [agentverse/environments/tasksolving_env/basic.py:18-145]()

### Agent Types

The Task-Solving Framework uses specialized agent types, each with a specific role in the problem-solving process:

| Agent Type | Enum Value | Role Description |
|------------|------------|-----------------|
| Role Assigner | ROLE_ASSIGNMENT | Assigns appropriate roles to other agents based on the task requirements |
| Solver | SOLVER | Develops solutions to the given problem |
| Critic | CRITIC | Evaluates and critiques the solutions proposed by the Solver |
| Executor | EXECUTION | Implements or simulates the execution of the proposed solution |
| Evaluator | EVALUATION | Assesses the quality and effectiveness of the executed solution |
| Manager | MANAGER | Oversees the collaboration between agents (for dynamic decision making) |

Sources: [agentverse/utils.py:30-51]()

### Task-Solving Rule

The `TasksolvingRule` class implements the logic for each step of the task-solving workflow:

1. **Role Assignment**: Assigning roles to agents
2. **Decision Making**: Generating solutions through collaboration
3. **Execution**: Implementing the solution
4. **Evaluation**: Assessing the quality of the solution

```mermaid
classDiagram
    class TasksolvingRule {
        +role_assigner: BaseRoleAssigner
        +decision_maker: BaseDecisionMaker
        +executor: BaseExecutor
        +evaluator: BaseEvaluator
        +role_assign_only_once: bool
        +add_execution_result_to_critic: bool
        +add_execution_result_to_solver: bool
        +role_assign()
        +decision_making()
        +execute()
        +evaluate()
        +reset()
    }
    
    TasksolvingRule --> BaseRoleAssigner
    TasksolvingRule --> BaseDecisionMaker
    TasksolvingRule --> BaseExecutor
    TasksolvingRule --> BaseEvaluator
    
    class BaseRoleAssigner {
        +astep()
        +reset()
    }
    
    class BaseDecisionMaker {
        +astep()
        +reset()
    }
    
    class BaseExecutor {
        +astep()
        +reset()
    }
    
    class BaseEvaluator {
        +astep()
        +reset()
    }
```

Sources: [agentverse/environments/tasksolving_env/rules/base.py:28-182]()

## Workflow Stages in Detail

### 1. Expert Recruitment (Role Assignment)

The first stage assigns roles to the agents based on the task requirements. The `role_assign` method:
- Takes the task description, agents, current turn count, and optional advice
- Uses the Role Assigner agent to determine appropriate roles
- Returns a list of specialized agents prepared for the task

```python
# Simplified role assignment process
agents = await self.rule.role_assign(
    self.task_description, self.agents, self.cnt_turn, advice
)
```

Sources: [agentverse/environments/tasksolving_env/rules/base.py:71-91](), [agentverse/environments/tasksolving_env/basic.py:54-59]()

### 2. Decision Making

The second stage generates a solution plan through collaboration between the Solver and Critic agents. The `decision_making` method:
- Takes the task description, agents, previous plan, and advice
- Facilitates collaboration between Solver and Critic agents
- Can use either a static or dynamic decision-making process
- Returns a list of solution messages

```python
# Simplified decision making process
plan = await self.rule.decision_making(
    self.task_description, self.agents, previous_plan, advice
)
```

Sources: [agentverse/environments/tasksolving_env/rules/base.py:93-118](), [agentverse/environments/tasksolving_env/basic.py:63-69]()

### 3. Execution

The third stage executes the solution plan. The `execute` method:
- Takes the task description, agents, and final solution
- Uses the Executor agent to implement or simulate the solution
- Optionally adds execution results to the Critic and/or Solver agent memories
- Returns execution results

```python
# Simplified execution process
result = await self.rule.execute(
    self.task_description, self.agents, plan
)
```

Sources: [agentverse/environments/tasksolving_env/rules/base.py:120-138](), [agentverse/environments/tasksolving_env/basic.py:72-79]()

### 4. Evaluation

The final stage evaluates the quality of the solution. The `evaluate` method:
- Takes the task description, agents, solution, and execution results
- Uses the Evaluator agent to assess the solution
- Returns a score and advice for improvement
- Determines whether the solution is acceptable or needs revision

```python
# Simplified evaluation process
score, advice = await self.rule.evaluate(
    self.task_description, self.agents, plan, result
)
```

Sources: [agentverse/environments/tasksolving_env/rules/base.py:140-175](), [agentverse/environments/tasksolving_env/basic.py:82-107]()

## Using the Task-Solving Framework

The Task-Solving Framework can be used via the command-line interface:

```bash
python -m agentverse_command.main_tasksolving_cli --task tasksolving/your_task
```

You can also use it programmatically:

```python
from agentverse.tasksolving import TaskSolving

# Create a TaskSolving instance from a task configuration
agentverse_pipeline = TaskSolving.from_task("tasksolving/your_task", "path/to/tasks_dir")

# Run the task-solving process
plan, result, logs = agentverse_pipeline.run()
```

Sources: [agentverse_command/main_tasksolving_cli.py:1-36](), [agentverse/tasksolving.py:16-92]()

## Integration with the Broader AgentVerse System

The Task-Solving Framework is one of the two main paths in the AgentVerse system (alongside the Simulation Framework). It leverages the same core components like Agents, Memory, and Language Models.

```mermaid
graph TD
    subgraph "AgentVerse Core"
        AgentVerse["AgentVerse Framework"] --> |contains| Simulation["Simulation Framework"]
        AgentVerse --> |contains| TaskSolving["Task-Solving Framework"]
        
        TaskSolving --> |uses| Registry["Registry System"]
        TaskSolving --> |uses| Agents["Agent System"]
        TaskSolving --> |uses| Memory["Memory System"]
        TaskSolving --> |uses| LLM["LLM Integration"]
        
        Registry --> |registers| Agents
        Registry --> |registers| TaskEnvironment["Task Environment"]
        Registry --> |registers| Memory
        Registry --> |registers| LLM
    end
```

Sources: [agentverse/base.py:17-117](), [agentverse/environments/base.py:20-58](), [agentverse/tasksolving.py:16-92]()

## Conclusion

The Task-Solving Framework provides a powerful, structured approach to collaborative problem-solving using multiple specialized agents. By dividing the problem-solving process into distinct stages—role assignment, decision making, execution, and evaluation—it enables complex tasks to be solved effectively through agent collaboration.

For details on the specific components of the Task-Solving Framework, including agent architecture, environment configuration, and implementation details, refer to the [Task-Solving Architecture](#3.1) page.

---

