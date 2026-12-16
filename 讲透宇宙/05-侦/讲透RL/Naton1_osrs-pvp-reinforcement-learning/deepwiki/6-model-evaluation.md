<!-- source: DeepWiki mcp.deepwiki.com · repo Naton1/osrs-pvp-reinforcement-learning · page 6 Model Evaluation · fetched 2026-12-07 -->

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/youtube-thumbnail.png](assets/youtube-thumbnail.png)

</details>



This document explains how to evaluate trained reinforcement learning models within the OSRS PvP simulation environment. Model evaluation allows you to test the performance of trained agents before deploying them in real-world scenarios. For information about serving models via API, see [Model Serving](#5).

## Overview of Model Evaluation

Model evaluation in this system allows you to assess how well a trained reinforcement learning agent performs in PvP combat scenarios. The evaluation process involves running the agent against predefined opponents in the simulation environment and collecting performance metrics.

```mermaid
flowchart LR
    A["Trained Model"] --> B["Agent Evaluation Session"]
    C["Simulation RSPS"] <--> B
    D["RSPS Client"] <--> C
    B --> E["Performance Metrics"]
```
**Diagram: Model Evaluation Workflow**

Sources: [README.md:111-116]()

## Agent Evaluation Session

An agent evaluation session is a controlled environment where a trained reinforcement learning model is connected to the simulation RSPS to engage in PvP combat against either scripted baseline opponents or human players. This provides a way to measure the model's performance in a realistic setting without affecting the real game.

```mermaid
graph TD
    A["AgentEvaluationSession"] -- "loads" --> B["Trained Model"]
    A -- "connects to" --> C["Simulation RSPS"]
    A -- "instantiates" --> D["Agent"]
    D -- "makes decisions using" --> B
    D -- "takes actions in" --> C
    E["RSPS Client"] -- "provides human opponent via" --> C
    A -- "collects" --> F["Evaluation Metrics"]
```
**Diagram: Agent Evaluation Session Components**

Sources: [README.md:111-116]()

## Evaluation Setup Process

Setting up a model evaluation session requires several steps, including configuring both the ML component and the simulation environment.

### Prerequisites

1. Set up the pvp-ml project
2. Set up and start the simulation-rsps server
3. Connect to the server via a RSPS client

### Starting an Evaluation Session

Once the prerequisites are met, you can start an agent evaluation session for your trained model. This involves running the evaluation script from the pvp-ml project, which will:

1. Load the specified trained model
2. Connect to the running simulation server
3. Create an agent that uses the model for decision-making
4. Enable the agent to participate in PvP combat within the simulation

```mermaid
sequenceDiagram
    participant User
    participant PvpML as "PvP ML System"
    participant Model as "Trained Model"
    participant Server as "Simulation RSPS"
    participant Client as "RSPS Client"
    
    User->>PvpML: Start evaluation session
    PvpML->>Model: Load model
    PvpML->>Server: Connect to server
    PvpML->>PvpML: Initialize agent with model
    
    loop Evaluation Matches
        Server->>Client: Player connects
        Client->>Server: Player actions
        Server->>PvpML: Game state observations
        PvpML->>Model: Process observations
        Model->>PvpML: Action predictions
        PvpML->>Server: Agent actions
        Server->>Server: Process combat
        Server->>PvpML: Match results
    end
    
    PvpML->>User: Evaluation metrics
```
**Diagram: Evaluation Session Sequence**

Sources: [README.md:111-116]()

## Evaluation Metrics

During evaluation, the system collects several performance metrics to assess the model's effectiveness:

| Metric | Description |
|--------|-------------|
| Win Rate | Percentage of matches won by the agent |
| Fight Duration | Average time taken to complete a fight |
| Damage Dealt | Total and average damage inflicted on opponents |
| Damage Taken | Total and average damage received from opponents |
| Action Distribution | Frequency of different actions taken by the agent |
| Resource Efficiency | How efficiently the agent uses resources (food, potions) |

These metrics provide insights into the agent's combat effectiveness, strategic decision-making, and overall performance.

Sources: [README.md:29-30]()

## Real-World Performance Correlation

The evaluation metrics from the simulation environment have been shown to correlate well with performance in the real game. As noted in the README, the FineTunedNh model maintained a near-perfect win rate in LMS (Last Man Standing) in the real game, primarily losing only due to the inherent randomness of the game.

### Example Evaluation Results

The README shows an example of evaluation session stats displayed in a plugin interface, demonstrating the model's performance metrics collected during live gameplay:

- High win rate against real players
- Performance in competitive environments like LMS and PvP Arena
- Reaching top rankings in PvP Arena (#1 on highscores)

Sources: [README.md:29-34](), [README.md:41-48]()

## Using Evaluation Results

The results of model evaluation can be used for:

1. **Model Selection**: Comparing different models to select the best performing one
2. **Hyperparameter Tuning**: Identifying which training configurations produce the most effective agents
3. **Model Improvement**: Pinpointing weaknesses in model behavior that require additional training
4. **Deployment Readiness**: Determining whether a model is ready for use in real gameplay scenarios

## Evaluating Against Different Opponents

The system supports evaluation against various opponent types:

### Scripted Baseline Opponents

These opponents follow predefined strategies and serve as a consistent benchmark for measuring agent performance improvements over time.

```mermaid
graph LR
    A["Agent Evaluation"] -- "evaluates" --> B["Trained Model"]
    B -- "plays against" --> C["Scripted Baseline"]
    C -- "implements" --> D["Fixed Strategy"]
    A -- "measures" --> E["Win Rate"]
```
**Diagram: Evaluation Against Baseline**

Sources: [README.md:38-39]()

### Human Players

The system also allows for evaluation against human players connecting to the simulation server via a RSPS client. This provides a more dynamic and unpredictable evaluation scenario.

### Self-Play Evaluation

Models can be evaluated against instances of themselves or against previous versions, enabling measurement of improvement over training iterations.

## Conclusion

Model evaluation is a critical component of the OSRS PvP Reinforcement Learning system, providing quantitative measurements of model performance in realistic combat scenarios. The evaluation process bridges the gap between training and deployment, ensuring that only well-performing models are used in real gameplay situations.

For more information on the training process that generates these models, see the [Training Workflow](#4) documentation. To learn how to serve trained models via API for use in applications, refer to the [Model Serving](#5) documentation.