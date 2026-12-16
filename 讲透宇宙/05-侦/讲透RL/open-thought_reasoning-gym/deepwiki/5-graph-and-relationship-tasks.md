<!-- source: DeepWiki mcp.deepwiki.com · repo open-thought/reasoning-gym · page 5 Graph and Relationship Tasks · fetched 2026-12-07 -->

# Graph and Relationship Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reasoning_gym/arithmetic/count_bits.py](reasoning_gym/arithmetic/count_bits.py)
- [reasoning_gym/arithmetic/fraction_simplification.py](reasoning_gym/arithmetic/fraction_simplification.py)
- [reasoning_gym/arithmetic/gcd.py](reasoning_gym/arithmetic/gcd.py)
- [reasoning_gym/arithmetic/lcm.py](reasoning_gym/arithmetic/lcm.py)
- [reasoning_gym/games/mahjong.py](reasoning_gym/games/mahjong.py)
- [reasoning_gym/games/n_queens.py](reasoning_gym/games/n_queens.py)
- [reasoning_gym/graphs/__init__.py](reasoning_gym/graphs/__init__.py)
- [reasoning_gym/graphs/course_schedule.py](reasoning_gym/graphs/course_schedule.py)
- [reasoning_gym/graphs/family_relationships.py](reasoning_gym/graphs/family_relationships.py)
- [reasoning_gym/graphs/largest_island.py](reasoning_gym/graphs/largest_island.py)
- [reasoning_gym/graphs/shortest_path.py](reasoning_gym/graphs/shortest_path.py)
- [tests/test_count_bits.py](tests/test_count_bits.py)
- [tests/test_course_schedule.py](tests/test_course_schedule.py)
- [tests/test_family_relationships.py](tests/test_family_relationships.py)
- [tests/test_fraction_simplification.py](tests/test_fraction_simplification.py)
- [tests/test_gcd.py](tests/test_gcd.py)
- [tests/test_largest_island.py](tests/test_largest_island.py)
- [tests/test_lcm.py](tests/test_lcm.py)
- [tests/test_mahjong_puzzle.py](tests/test_mahjong_puzzle.py)
- [tests/test_n_queens.py](tests/test_n_queens.py)
- [tests/test_shortest_path.py](tests/test_shortest_path.py)

</details>



This page documents the graph and relationship tasks in Reasoning Gym, which test an AI model's ability to reason about relationships between entities and solve graph-based problems. These tasks involve fundamental graph algorithms, relational reasoning, and spatial connectivity challenges.

## Overview

The Graph and Relationship Tasks module includes several datasets that test different aspects of graph reasoning:

1. **Family Relationships** - Reasoning about relationships in family trees
2. **Largest Island** - Finding the largest connected group in a grid
3. **Shortest Path** - Finding optimal paths through a grid with obstacles
4. **Course Schedule** - Topological sorting to determine course completion feasibility

These tasks are implemented following the standard Reasoning Gym architecture with configuration classes, dataset generators, and curriculum components.

```mermaid
classDiagram
    class ProceduralDataset {
        +config
        +seed
        +size
        +__getitem__(idx)
        +score_answer(answer, entry)
    }
    
    class BaseCurriculum {
        +_define_attributes()
        +increment_attr_level(attr)
        +decrement_attr_level(attr)
        +generate_configuration(base)
    }
    
    ProceduralDataset <|-- FamilyRelationshipsDataset
    ProceduralDataset <|-- LargestIslandDataset
    ProceduralDataset <|-- ShortestPathDataset
    ProceduralDataset <|-- CourseScheduleDataset
    
    BaseCurriculum <|-- FamilyRelationshipsCurriculum
    BaseCurriculum <|-- LargestIslandCurriculum
    BaseCurriculum <|-- ShortestPathCurriculum
    BaseCurriculum <|-- CourseScheduleCurriculum
    
    FamilyRelationshipsConfig *-- FamilyRelationshipsDataset
    LargestIslandConfig *-- LargestIslandDataset
    ShortestPathConfig *-- ShortestPathDataset
    CourseScheduleConfig *-- CourseScheduleDataset
    
    FamilyRelationshipsCurriculum --> FamilyRelationshipsConfig : generates
    LargestIslandCurriculum --> LargestIslandConfig : generates
    ShortestPathCurriculum --> ShortestPathConfig : generates
    CourseScheduleCurriculum --> CourseScheduleConfig : generates
```

Sources: [reasoning_gym/graphs/\_\_init\_\_.py:1-24](), [reasoning_gym/graphs/family_relationships.py:7-393](), [reasoning_gym/graphs/largest_island.py:12-195](), [reasoning_gym/graphs/shortest_path.py:8-199](), [reasoning_gym/graphs/course_schedule.py:8-188]()

## Family Relationships Task

The Family Relationships task tests reasoning about kinship and family tree relationships. It generates a family tree with members of different genders and creates questions asking about the relationship between any two family members.

### Task Structure

```mermaid
graph TD
    subgraph "Person Class Structure"
        Person["Person"] --> Name["name: str"]
        Person --> Gender["gender: Gender"]
        Person --> ID["id: int"]
        Person --> Spouse["spouse: Optional[Person]"]
        Person --> Parents["parents: list[Person]"]
        Person --> Children["children: list[Person]"]
    end
    
    subgraph "Relationships"
        RelEnum["Relationship Enum"]
        RelEnum --> M["MOTHER/FATHER"]
        RelEnum --> C["DAUGHTER/SON"]
        RelEnum --> S["SISTER/BROTHER"]
        RelEnum --> SP["WIFE/HUSBAND"]
        RelEnum --> G["GRANDMOTHER/GRANDFATHER"]
        RelEnum --> A["AUNT/UNCLE"]
        RelEnum --> N["NIECE/NEPHEW"]
        RelEnum --> I["MOTHER_IN_LAW/FATHER_IN_LAW"]
    end
    
    subgraph "Task Generation"
        FG["_generate_family()"]
        GR["_get_relationship_question()"]
        GS["_generate_story()"]
        
        FG --> |"builds family tree"| GR
        GR --> |"selects people and relationship"| GS
        GS --> |"creates narrative"| Q["Question"]
    end
```

### Example

A typical family relationships problem looks like:

```
John is married to Mary. They have children called James and Susan. Susan is married to Robert. They have a child called Emily.

What is John to Emily?
```

The expected answer would be "grandfather".

### Configuration

The `FamilyRelationshipsConfig` class allows customizing:
- Family size range (min/max number of family members)
- Name pools for male and female members
- Random seed and dataset size

### Curriculum

The family relationships curriculum allows gradual difficulty progression by increasing family size, which directly affects the complexity of the relationships that can be generated.

Sources: [reasoning_gym/graphs/family_relationships.py:13-393](), [tests/test_family_relationships.py:1-133]()

## Largest Island Task

The Largest Island task requires finding the size of the largest connected island in a grid. This is based on a common graph theory problem where connected components need to be identified and measured.

### Task Structure

```mermaid
graph TD
    subgraph "Grid Generation"
        CG["_create_grid()"] --> |"generates"| Grid["Binary Grid (0s and 1s)"]
        Grid --> |"analyzed by"| GLI["_get_largest_island()"]
        GLI --> |"uses BFS to find"| Size["Largest Island Size"]
    end
    
    subgraph "BFS Algorithm"
        Start["Starting Cell (1)"] --> |"visit"| Queue["BFS Queue"]
        Queue --> |"explore neighbors"| Counter["Area Counter"]
        Queue --> |"add unvisited neighbors"| Queue
        Counter --> Size
    end
```

### Example

A typical largest island problem presents a grid like:

```
1 1 0 0 0
1 1 0 0 0
0 0 0 1 1
0 0 0 1 1
```

Where 1 represents land and 0 represents water. The largest island in this example has size 4 (the 2×2 island in the bottom right).

### Configuration

The `LargestIslandConfig` class allows customizing:
- Grid dimensions (rows and columns)
- Number of islands to generate
- Size range for islands

### Curriculum

The curriculum for largest island tasks progressively increases:
- Grid size (rows and columns)
- Number of islands
- Island size complexity

Sources: [reasoning_gym/graphs/largest_island.py:1-195](), [tests/test_largest_island.py:1-173]()

## Shortest Path Task

The Shortest Path task involves finding the shortest path between start and end points in a grid with obstacles, testing path finding algorithms understanding.

### Task Structure

```mermaid
graph TD
    subgraph "Grid Components"
        S["Start Point (*)"]
        E["End Point (#)"]
        O["Open Cell (O)"]
        B["Blocked Cell (X)"]
    end
    
    subgraph "Path Finding"
        BFS["BFS Algorithm"] --> |"explores"| Dirs["Four Directions (up, down, left, right)"]
        BFS --> |"builds"| Path["Path as Direction Sequence"]
        BFS --> |"detects"| Infeasible["Infeasible (No Path)"]
    end
    
    S --> |"begin from"| BFS
    E --> |"goal is"| BFS
    O --> |"allowed to traverse"| BFS
    B --> |"blocked from traversing"| BFS
```

### Example

A shortest path problem presents a grid like:

```
X X X X X
X * O O X
X O X O X
X X X O #
```

Where * is the start, # is the destination, O are open cells, and X are obstacles. The shortest path in this example would be: "right right down down right".

### Configuration

The `ShortestPathConfig` class allows customizing:
- Grid dimensions (rows and columns)
- Probability of blocked cells
- Random seed and dataset size

### Curriculum

The curriculum for shortest path tasks progressively increases grid size, making path finding more complex.

Sources: [reasoning_gym/graphs/shortest_path.py:1-199](), [tests/test_shortest_path.py:1-207]()

## Course Schedule Task

The Course Schedule task involves determining whether a student can complete all courses given prerequisite relationships. This tests understanding of directed graphs and topological sorting.

### Task Structure

```mermaid
graph TD
    subgraph "Course Prerequisite Generation"
        CG["_create_prerequisites()"] --> |"solvable=True"| DAG["Directed Acyclic Graph"]
        CG --> |"solvable=False"| CGraph["Graph with Cycle"]
    end
    
    subgraph "Topological Sort"
        TS["topological_sort()"] --> |"no cycles"| TSolv["Solvable (True)"]
        TS --> |"contains cycle"| TUnsol["Unsolvable (False)"]
    end
    
    DAG --> |"analyzed by"| TS
    CGraph --> |"analyzed by"| TS
```

### Example

A course schedule problem presents prerequisites like:

```
There are a total of 4 courses you have to take, labeled from 0 to 3.

You are given the following list of prerequisites, where prerequisites[i] = (a_i, b_i) indicates that you must first take course b_i if you want to take course a_i:
[[1, 0], [2, 1], [3, 2]]

Return True if you can finish all courses considering the prerequisites, or False otherwise.
```

In this example, the answer would be "True" because there's a valid order: 0→1→2→3.

### Configuration

The `CourseScheduleConfig` class allows customizing:
- Number of courses
- Number of prerequisites per course
- Cycle length (for unsolvable instances)
- Probability of generating a solvable schedule

### Curriculum

The curriculum for course schedule tasks progressively increases:
- Number of courses
- Number of prerequisites per course
- Cycle complexity

Sources: [reasoning_gym/graphs/course_schedule.py:1-188](), [tests/test_course_schedule.py:1-156]()

## Common Implementation Patterns

The graph and relationship tasks share several common implementation patterns:

1. **Grid Representation** - Both Largest Island and Shortest Path use 2D grids
2. **Graph Traversal** - All tasks use BFS/DFS algorithms for exploration
3. **Connectivity Analysis** - Finding connected components, paths, or cycles
4. **Progressive Difficulty** - Using curriculum to increase complexity

### Task Generation Flow

```mermaid
flowchart LR
    Config["Task Configuration"] --> Factory["Task Factory"]
    Factory --> Dataset["Graph Task Dataset"]
    
    Dataset --> |"idx"| Generator["Task Generator"]
    Generator --> |"seed+idx"| RNG["Random Number Generator"]
    RNG --> |"controls"| Problem["Problem Generation"]
    
    Problem --> Question["Question Text"]
    Problem --> Answer["Oracle Answer"]
    Problem --> Metadata["Metadata"]
    
    Question --> Item["Dataset Item"]
    Answer --> Item
    Metadata --> Item
```

Sources: [reasoning_gym/graphs/\_\_init\_\_.py:1-24](), [reasoning_gym/graphs/family_relationships.py:177-216](), [reasoning_gym/graphs/largest_island.py:128-155](), [reasoning_gym/graphs/shortest_path.py:149-173](), [reasoning_gym/graphs/course_schedule.py:116-149]()

## Using Graph Tasks

### Basic Usage

To create and use a graph task:

```python
from reasoning_gym import create_dataset

# Create a family relationships dataset
family_task = create_dataset("family_relationships", seed=42)

# Get a problem
problem = family_task[0]
print(problem["question"])

# Score an answer
score = family_task.score_answer("grandfather", problem)
```

### Custom Configuration

You can customize task parameters:

```python
from reasoning_gym import create_dataset

# Create a largest island task with custom grid size
island_task = create_dataset(
    "largest_island", 
    min_rows=15, 
    max_rows=20, 
    min_cols=15, 
    max_cols=20,
    seed=42
)
```

### Using Curriculum

To use the curriculum learning capabilities:

```python
from reasoning_gym import create_dataset

# Create a dataset with curriculum
path_task = create_dataset("shortest_path", use_curriculum=True)

# Get an easy problem
easy_problem = path_task[0]

# Increase difficulty
path_task.curriculum.increment_attr_level("rows")
path_task.curriculum.increment_attr_level("cols")

# Get a harder problem
harder_problem = path_task[1]
```

Sources: [reasoning_gym/graphs/family_relationships.py:379-393](), [reasoning_gym/graphs/largest_island.py:158-193](), [reasoning_gym/graphs/shortest_path.py:176-198](), [reasoning_gym/graphs/course_schedule.py:152-187]()

## Summary

The Graph and Relationship Tasks module provides a diverse set of reasoning challenges focused on graph theory, spatial relationships, and logical deduction. These tasks are important for developing and evaluating AI systems' ability to reason about complex relationships and structures.

Each task includes:
- A configurable dataset generator
- A curriculum for progressive difficulty
- Answer scoring capabilities
- Detailed metadata for analysis

The tasks can be used for:
- Training language models on graph reasoning
- Evaluating complex reasoning capabilities
- Curriculum learning from simple to complex graph problems

---

