<!-- source: DeepWiki mcp.deepwiki.com · repo srush/GPU-Puzzles · page 7 Contributing · fetched 2026-11-17 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page provides guidelines for contributing to the GPU-Puzzles repository. The repository is designed as an educational tool to teach GPU programming through interactive puzzles using NUMBA to translate Python code to CUDA kernels. For an overview of the repository's purpose and structure, see [Overview](#1).

## Types of Contributions

The GPU-Puzzles repository welcomes several types of contributions:

1. **New puzzles**: Extending the learning path with additional GPU programming concepts
2. **Puzzle improvements**: Enhancing existing puzzles with clearer instructions or better visualizations
3. **Documentation**: Improving explanations, adding comments, or creating additional learning resources
4. **Bug fixes**: Correcting issues in the puzzle implementations or supporting code
5. **Performance optimizations**: Improving the efficiency of example solutions or the puzzle framework

```mermaid
graph TD
    subgraph "Contribution Types"
        NewPuzzles["New Puzzles"]
        Improvements["Puzzle Improvements"]
        Docs["Documentation"]
        Bugs["Bug Fixes"]
        Perf["Performance Optimizations"]
    end
    
    NewPuzzles --> LearningPath["Extends the Learning Path"]
    Improvements --> UserExp["Enhances User Experience"]
    Docs --> Understanding["Improves Understanding"]
    Bugs --> Reliability["Increases Reliability"]
    Perf --> Efficiency["Improves Efficiency"]
```

Sources: [README.md:5-20]()

## Development Environment Setup

To contribute to GPU-Puzzles, you'll need to set up a development environment with the required dependencies:

1. **Fork and clone the repository**: Start by forking the repository on GitHub and cloning it to your local machine

2. **Install dependencies**:
   - NUMBA (for CUDA kernel compilation)
   - NumPy (for array operations)
   - Jupyter (for notebook functionality)
   - Chalk (for visualizations)

3. **GPU access**: A CUDA-compatible GPU is required for testing puzzles

```mermaid
flowchart LR
    subgraph "Setup Process"
        direction TB
        Fork["Fork Repository"]
        Clone["Clone to Local Machine"]
        Install["Install Dependencies"]
        Configure["Configure GPU Access"]
        Test["Run Existing Puzzles"]
    end
    
    Fork --> Clone --> Install --> Configure --> Test
```

Sources: [README.md:23-36]()

## Repository Structure

Understanding the repository structure is essential for effective contributions:

```mermaid
graph TD
    subgraph "Core Components"
        direction LR
        Notebook["GPU_puzzlers.ipynb<br>Main Interactive Notebook"]
        PuzzlerDefs["GPU_puzzlers.py<br>Puzzle Definitions"]
        LibFile["lib.py<br>Core Framework"]
    end
    
    subgraph "Supporting Components"
        VisualizationAssets["SVG Diagrams"]
        Documentation["README.md"]
    end
    
    Notebook --> PuzzlerDefs
    Notebook --> LibFile
    LibFile --> VisualizationAssets
    Documentation --> Notebook
```

Sources: [README.md:1-42]()

## Creating New Puzzles

When creating new puzzles, follow these guidelines to ensure they integrate well with the existing progression:

### Puzzle Structure

Each puzzle in GPU-Puzzles follows a standard structure:

1. **Specification function**: Defines the expected output using pure Python/NumPy
2. **Test function**: Implements the GPU kernel to be completed by the user
3. **Input data**: Test data for the puzzle
4. **CudaProblem instance**: Encapsulates the puzzle with visualization and validation

```mermaid
classDiagram
    class PuzzleStructure {
        +spec_function() : Output reference implementation
        +test_function() : GPU kernel with missing code
        +input_data : Test arrays
        +CudaProblem : Validation and visualization
    }
    
    class CudaProblem {
        +name : string
        +fn : function
        +inputs : list
        +out : array
        +blockspergrid : Coord
        +threadsperblock : Coord
        +spec : function
        +run_cuda()
        +run_python()
        +check()
        +show()
    }
    
    PuzzleStructure --> CudaProblem : uses
```

Sources: [README.md:55-116](), [README.md:122-180]()

### Educational Progression

New puzzles should fit into the educational progression and teach concepts in a logical order:

1. **Basic Operations** → **Block Management** → **Memory Optimization** → **Advanced Algorithms**
2. Each puzzle should build on concepts taught in previous puzzles
3. Each puzzle should focus on a specific GPU programming concept

```mermaid
graph TD
    subgraph "Current Puzzle Progression"
        direction TB
        Basic["Basic Operations<br>1-5"]
        Blocks["Block Management<br>6-7"]
        Memory["Memory Optimization<br>8-9"]
        Algorithms["Advanced Algorithms<br>10-14"]
    end
    
    subgraph "Integration Points for New Puzzles"
        direction TB
        ExtendBasic["New Basic Operations"]
        ExtendBlocks["New Block Management Techniques"]
        ExtendMemory["New Memory Optimization Strategies"]
        ExtendAlgorithms["New Advanced Algorithms"]
        NewConcepts["Entirely New Concept Categories"]
    end
    
    Basic --> Blocks --> Memory --> Algorithms
    Basic --> ExtendBasic
    Blocks --> ExtendBlocks
    Memory --> ExtendMemory
    Algorithms --> ExtendAlgorithms
    Algorithms --> NewConcepts
```

Sources: [README.md:55-1158]()

## Coding Standards

When contributing code to GPU-Puzzles, adhere to these standards:

1. **CUDA/Numba constraints**:
   - Code must be compatible with Numba's CUDA implementation
   - Avoid Python features not supported in CUDA context (list comprehensions, NumPy properties, etc.)
   - Limit operations to basic arithmetic, array indexing, loops, and conditionals

2. **Code clarity**:
   - Provide clear comments explaining the GPU concepts being demonstrated
   - Use descriptive variable names
   - Keep solutions concise and focused on the concept being taught

3. **Performance considerations**:
   - Optimize for educational clarity first, performance second
   - Document the performance characteristics (global reads/writes, shared memory usage)

```mermaid
graph TD
    subgraph "Code Requirements"
        CudaCompatibility["CUDA/Numba Compatibility"]
        Clarity["Code Clarity"]
        Performance["Performance Considerations"]
        Progression["Educational Progression"]
    end
    
    subgraph "Constraints"
        NoListComp["No List Comprehensions"]
        NoNumpyProps["No NumPy Properties"]
        BasicOps["Basic Operations Only"]
        ClearComments["Clear Comments"]
        DescriptiveNames["Descriptive Variables"]
        Conciseness["Conciseness"]
        EducationalFocus["Educational Focus"]
    end
    
    CudaCompatibility --> NoListComp & NoNumpyProps & BasicOps
    Clarity --> ClearComments & DescriptiveNames & Conciseness
    Performance --> EducationalFocus
    Progression --> EducationalFocus
```

Sources: [README.md:59-65]()

## Testing Guidelines

Before submitting a contribution, ensure that:

1. **All puzzles work**: Run through the entire notebook to verify that all puzzles work correctly
2. **Validation passes**: Each puzzle has a `.check()` method that validates its output against the specification
3. **Visualizations work**: The `.show()` method should produce clear visualizations of the operations
4. **Performance is reasonable**: Check the score displayed for each puzzle to ensure reasonable GPU memory access patterns

```mermaid
flowchart LR
    subgraph "Testing Process"
        direction TB
        RunNotebook["Run Full Notebook"]
        CheckValidation["Validate Against Spec"]
        VerifyVisualization["Verify Visualizations"]
        AssessPerformance["Assess Performance"]
    end
    
    RunNotebook --> CheckValidation --> VerifyVisualization --> AssessPerformance
```

Sources: [README.md:93-116](), [README.md:175-180]()

## Documentation Requirements

Good documentation is essential for educational materials. When contributing:

1. **Puzzle descriptions**: Clearly explain what the puzzle is teaching and the expected outcome
2. **Comments**: Add clear comments to illustrate key GPU concepts in the code
3. **Tips and warnings**: Include tips and warnings about common pitfalls
4. **Performance characteristics**: Document the expected performance characteristics

### Example Documentation Format

| Section | Content |
|---------|---------|
| Puzzle Title | Concise title describing the concept |
| Description | Brief explanation of the concept being taught |
| Task | Clear description of what the user needs to implement |
| Tips | Helpful hints for solving the puzzle |
| Warnings | Common pitfalls to avoid |
| Expected Output | Description of the expected output |

Sources: [README.md:55-70](), [README.md:182-191]()

## Pull Request Process

When submitting contributions to GPU-Puzzles, follow this process:

1. **Create a branch**: Create a new branch for your contribution
2. **Make changes**: Implement your changes according to the guidelines
3. **Test thoroughly**: Ensure all puzzles work correctly
4. **Submit PR**: Submit a pull request with a clear description of your changes
5. **Review process**: Respond to review feedback and make necessary adjustments

```mermaid
sequenceDiagram
    participant Contributor
    participant Repository
    participant Maintainer
    
    Contributor->>Repository: Fork Repository
    Contributor->>Contributor: Create Branch
    Contributor->>Contributor: Implement Changes
    Contributor->>Contributor: Test Changes
    Contributor->>Repository: Submit Pull Request
    Repository->>Maintainer: Notify of PR
    Maintainer->>Repository: Review Changes
    
    alt Changes Approved
        Maintainer->>Repository: Merge Changes
        Repository->>Contributor: Notify of Merge
    else Changes Need Work
        Maintainer->>Repository: Request Changes
        Repository->>Contributor: Notify of Requested Changes
        Contributor->>Contributor: Implement Requested Changes
        Contributor->>Repository: Update Pull Request
    end
```

Sources: [README.md:1-4]()

## Code of Conduct

To maintain a positive educational community:

1. **Be respectful**: Treat all contributors with respect
2. **Focus on education**: Remember that the repository is an educational resource
3. **Give constructive feedback**: When reviewing contributions, provide constructive feedback
4. **Be patient with learners**: Not all contributors will have the same level of GPU programming expertise

Sources: [README.md:5-20](), [LICENSE:1-22]()

## License and Copyright

When contributing to GPU-Puzzles, be aware that:

1. All contributions will be under the MIT License
2. You must have the right to contribute any code you submit
3. Your contributions will be credited appropriately

Sources: [LICENSE:1-22]()