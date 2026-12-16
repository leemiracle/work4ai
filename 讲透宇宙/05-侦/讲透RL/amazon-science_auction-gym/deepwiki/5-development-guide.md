<!-- source: DeepWiki mcp.deepwiki.com · repo amazon-science/auction-gym · page 5 Development Guide · fetched 2026-12-07 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This guide provides essential information for developers who want to contribute to or extend AuctionGym. It covers the codebase structure, extension points, and contribution guidelines. For an overview of AuctionGym's purpose and features, see [AuctionGym Overview](#1). For detailed configuration instructions, refer to [Configuration System](#3).

## Codebase Structure

AuctionGym is designed with modularity and extensibility in mind. Understanding the codebase organization is crucial for effective development.

### High-Level Architecture

```mermaid
graph TD
    subgraph "Core Components"
        A["Simulation Engine"] --> B["Agents"]
        A --> C["Auction Mechanisms"]
        A --> D["Metrics Collection"]
        B --> E["Bidders"]
        B --> F["Allocators"]
    end
    
    subgraph "Configuration"
        G["JSON Config Files"] --> A
    end
    
    subgraph "Output"
        A --> H["CSV Results"]
        A --> I["Visualizations"]
    end
```

Sources: N/A (Based on system diagrams)

### Component Relationships

The following diagram illustrates the relationships between the main classes in AuctionGym:

```mermaid
classDiagram
    class Agent {
        +bidder
        +allocator
        +bid()
        +select_item()
        +update()
    }
    
    class Bidder {
        <<interface>>
        +bid()
        +update()
    }
    
    class Allocator {
        <<interface>>
        +estimate_CTR()
        +update()
    }
    
    Agent o-- Bidder : uses
    Agent o-- Allocator : uses
    
    Bidder <|-- TruthfulBidder
    Bidder <|-- ValueLearningBidder
    Bidder <|-- PolicyLearningBidder
    Bidder <|-- DoublyRobustBidder
    
    Allocator <|-- OracleAllocator
    Allocator <|-- LogisticTSAllocator
```

Sources: N/A (Based on system diagrams)

## Extension Points

AuctionGym is designed to be extensible. The following sections outline how to extend different components of the system.

### Adding New Bidding Strategies

To implement a new bidding strategy, create a new class that inherits from the `Bidder` interface and implements the required methods:

1. Create a new Python file in the appropriate directory for your bidder
2. Implement the `bid()` method to define the bidding logic
3. Implement the `update()` method to handle post-auction updates
4. Register your bidder so it can be instantiated from configuration files

### Adding New Allocators

To implement a new allocator:

1. Create a new class that inherits from the `Allocator` interface
2. Implement the `estimate_CTR()` method to provide CTR estimations
3. Implement the `update()` method to handle learning updates
4. Register your allocator in the system

### Adding New Auction Mechanisms

To add a new auction mechanism:

1. Implement the allocation and pricing rules
2. Ensure proper integration with the existing metrics collection
3. Update the configuration system to support the new auction type

### Adding New Metrics

To add new evaluation metrics:

1. Define the metric calculation logic
2. Add collection points in the simulation flow
3. Update visualization tools to display the new metrics

## Development Workflow

### Setting Up the Development Environment

1. Fork the repository
2. Clone your fork locally
3. Install dependencies
4. Create a branch for your changes

### Testing Your Changes

Before submitting a pull request:

1. Ensure your code follows the project's style guidelines
2. Run tests to verify functionality
3. Check that your changes don't break existing features
4. Document your changes appropriately

## Contribution Process

AuctionGym follows standard open-source contribution practices. The following diagram illustrates the contribution workflow:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Create Branch"]
    B --> C["Make Changes"]
    C --> D["Test Changes"]
    D --> E["Commit Changes"]
    E --> F["Push to Fork"]
    F --> G["Create Pull Request"]
    G --> H["Code Review"]
    H --> I["Address Feedback"]
    I --> J["PR Merged"]
```

Sources: [CONTRIBUTING.md:1-60]()

### Contributing Guidelines

The project welcomes contributions from the community. To contribute effectively:

1. **Before starting work**:
   - Check existing issues and pull requests
   - Open an issue to discuss significant changes
   - Work against the latest source on the main branch

2. **When submitting a pull request**:
   - Focus on specific changes
   - Ensure local tests pass
   - Use clear commit messages
   - Complete the pull request template
   - Respond to CI failures and review comments

For detailed guidelines, refer to [Contributing Guidelines](#5.1).

Sources: [CONTRIBUTING.md:23-40]()

### Reporting Issues

When reporting bugs or requesting features:

1. Use the GitHub issue tracker
2. Check for existing related issues
3. Include detailed information:
   - Reproducible test case
   - Version information
   - Relevant environment details

Sources: [CONTRIBUTING.md:10-20]()

### Code of Conduct

This project has adopted the Amazon Open Source Code of Conduct. All contributors are expected to adhere to this code of conduct.

Sources: [CODE_OF_CONDUCT.md:1-4]()

## Security Considerations

If you discover a potential security issue, please notify AWS/Amazon Security via their vulnerability reporting page instead of creating a public GitHub issue.

Sources: [CONTRIBUTING.md:53-54]()

## Licensing

Contributions to AuctionGym must comply with the project's licensing terms. By submitting a contribution, you confirm that you have the right to license your contribution under the project's license.

For more detailed information about licensing and other legal aspects, see [License and Legal Information](#5.2).

Sources: [CONTRIBUTING.md:57-59]()

---

