<!-- source: DeepWiki mcp.deepwiki.com · repo anakin87/qwen-scheduler-grpo · page 2 Dataset Generation · fetched 2026-12-07 -->

# Dataset Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dataset_generation/events_categories_names.json](dataset_generation/events_categories_names.json)
- [dataset_generation/generate.py](dataset_generation/generate.py)

</details>



This document describes the dataset generation component of the Qwen Scheduler GRPO system. The purpose of this module is to create synthetic event scheduling problems that will be used to train the language model through Group Relative Policy Optimization (GRPO).

For information about training the model with this dataset, see [GRPO Training](#3).

## Overview

The dataset generation system creates a collection of event scheduling problems with controlled characteristics. Each problem consists of a list of events with start and end times, a subset of events marked as priorities, and an optimal schedule score. The dataset is designed to train a language model to reason about temporal scheduling constraints.

```mermaid
flowchart TD
    subgraph "Dataset Generation System"
        A["events_categories_names.json"] -->|"Provides event names"| B["generate.py"]
        B -->|"Creates"| C["Events Dataset"]
        
        subgraph "generate.py components"
            D["Constants Definition"] --> E["Event Generation Functions"]
            E --> F["Optimal Score Calculation"]
            F --> G["Dataset Creation"]
        end
    end
    
    C -->|"Used by"| H["GRPO Training"]
```

Sources: [dataset_generation/generate.py](), [dataset_generation/events_categories_names.json]()

## Dataset Structure

Each generated scheduling problem contains the following components:

| Component | Description |
|-----------|-------------|
| Events | List of events with name, start time, and end time |
| Priority Events | Subset of events marked as having higher priority |
| Optimal Score | Maximum possible score achievable for the schedule |
| Prompt | Human-readable description of the problem |

The dataset follows this structure to provide both the input data (events and priorities) and the evaluation metric (optimal score) for training and assessment.

```mermaid
classDiagram
    class SchedulingProblem {
        events: List[(name, start_time, end_time)]
        priority_events: List[name]
        optimal_score: int
        prompt: str
    }
    
    class Event {
        name: str
        start_time: HH:MM
        end_time: HH:MM
    }
    
    SchedulingProblem "1" --> "*" Event: contains
```

Sources: [dataset_generation/generate.py:210-237]()

## Generation Process

The dataset generation follows a specific workflow to create scheduling problems with controlled characteristics:

```mermaid
sequenceDiagram
    participant Generator as "generate_dataset()"
    participant Row as "generate_row()"
    participant Events as "generate_events()"
    participant Categories as "events_categories_names.json"
    participant Scorer as "compute_optimal_score()"
    
    Generator->>Row: Generate 600 scheduling problems
    loop 600 times
        Row->>Events: Get random events with priorities
        Events->>Categories: Get event names from category
        Events-->>Row: Return events and priorities
        Row->>Scorer: Calculate optimal score
        Scorer-->>Row: Return maximum possible score
        Row->>Row: Format human-readable prompt
        Row-->>Generator: Return completed problem
    end
    Generator->>Generator: Split into train/test sets (500/100)
```

The generation process involves:

1. Selecting a random event category
2. Generating 4-8 events with random start times and durations
3. Creating controlled overlaps between some events
4. Assigning priority to a subset of events
5. Computing the optimal score for the schedule
6. Formatting a human-readable prompt

Sources: [dataset_generation/generate.py:115-158](), [dataset_generation/generate.py:240-248]()

## Event Categories and Names

The system uses five distinct event categories, each with ten predefined event names to ensure realistic and diverse scheduling scenarios.

```mermaid
flowchart TD
    subgraph "Event Categories"
        A["events_categories_names.json"]
    end
    
    A --> B["Music Festival"]
    A --> C["University"]
    A --> D["Office Work"] 
    A --> E["Normal Life"]
    A --> F["Tech Conference"]
    
    B --> B1["e.g. 'Avril Lavigne concert'"]
    C --> C1["e.g. 'Calculus lecture with Prof. Adams'"]
    D --> D1["e.g. 'Marketing standup on Zoom'"]
    E --> E1["e.g. 'Jogging at the park'"]
    F --> F1["e.g. 'AI keynote'"]
```

The use of diverse and realistic event names helps the language model associate meaningful semantic content with the scheduling task.

Sources: [dataset_generation/events_categories_names.json]()

## Overlap and Priority Configuration

The system carefully controls the generation of overlapping events and priority assignments to create challenging but solvable scheduling problems.

### Overlap Configuration:

- Base overlap probability: 20% (`OVERLAP_PROBABILITY = 0.2`)
- Minimum required overlaps: 1 (`MIN_OVERLAPS = 1`)
- Maximum overlap ratio: 40% of events (`MAX_OVERLAP_RATIO = 0.4`)

### Priority Configuration:

- Minimum priority ratio: 20% of events (`MIN_PRIORITY_RATIO = 0.2`)
- Maximum priority ratio: 40% of events (`MAX_PRIORITY_RATIO = 0.4`)

These parameters ensure that each scheduling problem contains a meaningful mix of overlapping events and prioritization decisions.

```mermaid
flowchart LR
    subgraph "Event Generation Parameters"
        A["MIN_EVENTS (4)"] 
        B["MAX_EVENTS (8)"]
        C["DURATIONS (15-120 mins)"]
        D["OVERLAP_PROBABILITY (0.2)"]
        E["MIN_OVERLAPS (1)"]
        F["MAX_OVERLAP_RATIO (0.4)"]
        G["MIN_PRIORITY_RATIO (0.2)"]
        H["MAX_PRIORITY_RATIO (0.4)"]
    end
    
    A & B & C --> I["generate_events()"]
    D & E & F --> J["overlapping_event()"]
    G & H --> K["Priority Selection"]
    
    I --> L["Valid Schedule"]
    J --> I
    K --> L
```

Sources: [dataset_generation/generate.py:20-32](), [dataset_generation/generate.py:115-158]()

## Optimal Score Calculation

A key component of the dataset is the calculation of an optimal score for each scheduling problem. This serves as a benchmark for evaluating model performance.

### Scoring System:

- Regular events: 1 point per minute of duration
- Priority events: 2 points per minute of duration
- Goal: Maximize total score while avoiding event overlaps

The system uses dynamic programming (specifically, a weighted interval scheduling algorithm) to compute the optimal non-overlapping selection of events that maximizes the total score.

```mermaid
flowchart TD
    A["Input: Events with times"] --> B["Convert to minutes"]
    B --> C["Calculate event profits (duration × weight)"]
    C --> D["Sort jobs by end time"]
    D --> E["Initialize DP table"]
    E --> F["Iterate through jobs"]
    F --> G["Find non-conflicting previous job"]
    G --> H["Update DP table with max profit"]
    H --> I["Return maximum profit as optimal score"]
```

Sources: [dataset_generation/generate.py:161-207]()

## Dataset Statistics and Usage

The final dataset contains 600 synthetic scheduling problems:

- Training set: 500 problems
- Test set: 100 problems
- Average events per problem: 4-8
- Priority events: 20-40% of total events
- Overlapping events: At least 1, maximum 40% of total events

This dataset is used as input for the GRPO training process, where the language model learns to generate optimal schedules without explicit supervision.

Sources: [dataset_generation/generate.py:240-248]()

## Example Data Point

Here's an example of a generated scheduling problem:

```
Events:
- AI keynote (09:12 - 10:12)
- Web3 panel discussion (08:15 - 09:45)
- Networking with engineers (07:35 - 09:05)
- Live coding on Rust (10:45 - 12:45)
- Small Language Models talk (12:35 - 13:50)

Priorities:
- AI keynote
- Small Language Models talk
```

In this example, the system would compute the optimal schedule that maximizes the weighted duration of non-overlapping events, giving double weight to the AI keynote and Small Language Models talk.

Sources: [dataset_generation/generate.py:227-235]()

---

