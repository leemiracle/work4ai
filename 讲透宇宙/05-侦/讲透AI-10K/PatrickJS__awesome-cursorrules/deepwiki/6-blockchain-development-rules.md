<!-- source: DeepWiki mcp.deepwiki.com · repo PatrickJS/awesome-cursorrules · page 6 Blockchain Development Rules · fetched 2026-11-19 -->

# Blockchain Development Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rules/convex-cursorrules-prompt-file/.cursorrules](rules/convex-cursorrules-prompt-file/.cursorrules)
- [rules/netlify-official-cursorrules-prompt-file/.cursorrules](rules/netlify-official-cursorrules-prompt-file/.cursorrules)
- [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules](rules/solidity-foundry-cursorrules-prompt-file/.cursorrules)
- [rules/solidity-foundry-cursorrules-prompt-file/README.md](rules/solidity-foundry-cursorrules-prompt-file/README.md)

</details>



This page provides an overview of the cursor rules for blockchain and smart contract development available in the repository. These rules are designed to enforce best practices for developing secure, efficient, and well-documented blockchain applications with a focus on Ethereum-based technologies. For specific implementation details of Solidity with Foundry, see [Solidity and Foundry](#6.1).

## Overview of Blockchain Development Rules

The blockchain development rules in this repository primarily focus on smart contract development using Solidity and supporting frameworks like Foundry and Hardhat. These rules establish guidelines for secure coding practices, testing methodologies, and deployment strategies specific to blockchain environments.

```mermaid
flowchart TD
    A["Blockchain Development Rules"] --> B["Solidity Development"]
    A --> C["Smart Contract Security"]
    A --> D["Testing & QA"]
    A --> E["Performance Optimization"]
    A --> F["Development Workflows"]
    
    B --> B1["Coding Standards"]
    B --> B2["Design Patterns"]
    B --> B3["Dependencies"]
    
    C --> C1["Security Best Practices"]
    C --> C2["Vulnerability Prevention"]
    C --> C3["Access Control"]
    
    D --> D1["Foundry Testing"]
    D --> D2["Test Coverage"]
    D --> D3["Fuzz Testing"]
    
    E --> E1["Gas Optimization"]
    E --> E2["Storage Layout"]
    
    F --> F1["Development Tools"]
    F --> F2["Deployment"]
    F --> F3["Documentation"]
```

Sources: [README.md:191-193](), [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:1-67]()

## Available Blockchain Rule Sets

The repository includes multiple specialized rule sets for blockchain development:

| Rule Set | Focus | Application |
|----------|-------|-------------|
| Solidity Foundry | Core Solidity development with Foundry tooling | Smart contract development with advanced testing |
| Solidity Hardhat | Solidity development using Hardhat framework | Smart contract development with JavaScript/TypeScript tooling |
| Solidity React | Integration of blockchain apps with React | Frontend dApp development with web3 libraries |
| Rell Blockchain | Specialized rules for Rell language | Chromia blockchain development |

### Blockchain Technology Diagram

```mermaid
graph TD
    subgraph "Smart Contract Languages & Tools"
        A["Solidity"] --> A1["Foundry"]
        A --> A2["Hardhat"]
        B["Rell"] --> B1["Chromia Tools"]
    end

    subgraph "Frontend Integration"
        C["React"] --> C1["Web3.js"]
        C --> C2["ethers.js"]
    end

    subgraph "Blockchain Platforms"
        D["Ethereum"]
        E["Chromia"]
        F["L2 Solutions"]
    end

    A --"deploys to"--> D
    A --"deploys to"--> F
    B --"deploys to"--> E
    C1 --"interacts with"--> A
    C2 --"interacts with"--> A
```

Sources: [README.md:191-193](), [rules/solidity-foundry-cursorrules-prompt-file/README.md:6-16]()

## Solidity Best Practices

The core of blockchain development rules in this repository focuses on Solidity development, with particular emphasis on security, efficiency, and maintainability.

### Code Structure and Style

```mermaid
classDiagram
    class "Contract Naming" {
        +CamelCase for contracts
        +PascalCase for interfaces (I-prefixed)
        +Use explicit function visibility
    }
    
    class "Security Patterns" {
        +Checks-Effects-Interactions pattern
        +Pull over push payment pattern
        +Circuit breakers (Pausable)
    }
    
    class "Contract Architecture" {
        +Interface Segregation
        +Upgradeable Contracts
        +Effective Storage Patterns
    }
    
    class "Documentation" {
        +NatSpec comments
        +Event documentation
        +Thorough function documentation
    }
    
    "Security Patterns" --> "Contract Architecture": informs
    "Contract Naming" --> "Documentation": enhances
```

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:23-67]()

### Key Security Considerations

The rules emphasize several critical security practices for blockchain development:

1. **Reentrancy Prevention**: Following the Checks-Effects-Interactions pattern and using OpenZeppelin's ReentrancyGuard
2. **Access Control**: Implementing fine-grained permissions using OpenZeppelin's AccessControl
3. **Arithmetic Safety**: Using Solidity 0.8.0+ for built-in overflow/underflow protection
4. **Safe External Calls**: Using OpenZeppelin's Address and SafeERC20 libraries
5. **Proper Randomness**: Implementing Chainlink VRF or similar oracle solutions for trustworthy randomness
6. **Time-based Controls**: Implementing timelocks for sensitive operations
7. **Gas Optimization**: Optimizing contract code to reduce gas costs while maintaining security

```mermaid
graph TD
    subgraph "openZeppelin" 
        OZ1["AccessControl"]
        OZ2["ReentrancyGuard"]
        OZ3["Pausable"]
        OZ4["SafeERC20"]
        OZ5["TimelockController"]
    end

    subgraph "solidity8Features"
        SF1["Built-in Overflow Protection"]
        SF2["Custom Errors"]
        SF3["Immutable Variables"]
    end

    subgraph "designPatterns"
        DP1["Checks-Effects-Interactions"]
        DP2["Pull Payment"]
        DP3["Rate Limiting"]
        DP4["State Machine"]
    end

    DP1 --"prevents"--> V1["Reentrancy Attacks"]
    DP2 --"prevents"--> V2["DoS Attacks"]
    DP3 --"prevents"--> V3["Economic Attacks"]
    OZ2 --"prevents"--> V1
    OZ3 --"implements"--> C1["Circuit Breakers"]
    SF1 --"prevents"--> V4["Overflow Vulnerabilities"]
    OZ1 --"enables"--> C2["Fine-grained Permissions"]
    OZ5 --"enables"--> C3["Time-based Governance"]
```

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:25-67]()

## Testing and Quality Assurance

Blockchain development requires rigorous testing to ensure security and correctness. The rules emphasize a comprehensive testing approach:

### Foundry Testing Framework

```mermaid
flowchart LR
    subgraph "Foundry Testing Types"
        A["Unit Tests"] --> A1["function setup()"]
        A --> A2["vm.prank() / vm.startPrank()"]
        
        B["Fuzz Testing"] --> B1["Property-based Tests"]
        B --> B2["Invariant Tests"]
        
        C["Fork Testing"] --> C1["Live Environment Tests"]
        C --> C2["Integration Tests"]
        
        D["Gas Testing"] --> D1["Gas Snapshots"]
        D --> D2["Optimization Tests"]
    end
    
    A --"verifies"--> E["Correctness"]
    B --"uncovers"--> F["Edge Cases"]
    C --"validates"--> G["Real-world Behavior"]
    D --"ensures"--> H["Efficiency"]
```

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:68-86]()

### Security Analysis

The blockchain development rules emphasize the importance of security analysis tools and methodologies:

1. **Static Analysis**: Using tools like Slither and Mythril
2. **Formal Verification**: For critical contract components
3. **Gas Analysis**: Tracking gas usage and optimizing contracts
4. **Security Audits**: Conducting professional audits and bug bounties

A comprehensive testing strategy includes a combination of these approaches tailored to the specific needs of the project.

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:32-34](), [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:80-81]()

## Blockchain Development Workflow

The rules outline a development workflow specifically designed for blockchain projects:

```mermaid
graph TD
    A["Initialize Project"] --> B["Write Smart Contracts"]
    B --> C["Implement Tests"]
    C --> D["Local Testing"]
    D --> E["Security Analysis"]
    E --> F["Optimization"]
    F --> G["Testnet Deployment"]
    G --> H["Auditing"]
    H --> I["Production Deployment"]
    I --> J["Monitoring & Maintenance"]
    
    subgraph "Development Tools"
        T1["forge"]
        T2["cast"]
        T3["anvil"]
        T4["Slither/Mythril"]
    end
    
    B -.-> T1
    C -.-> T1
    D -.-> T3
    E -.-> T4
    G -.-> T2
```

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:92-101]()

### Foundry Tools

The Foundry development framework includes specialized tools for different phases of blockchain development:

- **forge**: Compilation, testing, and deployment of smart contracts
- **cast**: Command-line interaction with deployed contracts
- **anvil**: Local Ethereum network for testing

The rules recommend specific configurations in `foundry.toml` for different needs, including deterministic deployment and IR-based compilation:

```toml
# Recommended via_ir configuration for optimization
[profile.via_ir]
via_ir = true
test = 'src'
out = 'via_ir-out'

# Recommended deterministic configuration for consistent testing
[profile.deterministic]
block_number = 17722462
block_timestamp = 1689711647
bytecode_hash = 'none'
cbor_metadata = false
```

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:94-142]()

## Documentation Requirements

The rules place significant emphasis on thorough documentation for blockchain projects:

1. **Code Documentation**: NatSpec comments for all public and external functions
2. **Architecture Documentation**: Overall system design and component interactions
3. **Decision Logs**: Rationale behind key architectural decisions
4. **Security Considerations**: Documentation of potential risks and mitigations
5. **Testing Documentation**: Clear documentation of test scenarios and purpose

```mermaid
graph TD
    A["Smart Contract Documentation"] --> B["NatSpec Comments"]
    A --> C["Event Documentation"]
    A --> D["Function Descriptions"]
    
    E["System Documentation"] --> F["Architecture Diagrams"]
    E --> G["Component Interactions"]
    E --> H["Deployment Procedures"]
    
    I["Security Documentation"] --> J["Risk Assessment"]
    I --> K["Vulnerability Analysis"]
    I --> L["Mitigation Strategies"]
    
    M["Test Documentation"] --> N["Test Scenarios"]
    M --> O["Coverage Reports"]
    M --> P["Invariant Descriptions"]
```

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:102-109]()

## Dependencies and Libraries

The rules recommend specific dependencies for blockchain development:

| Library | Purpose | Use Case |
|---------|---------|----------|
| OpenZeppelin | Standard implementations | Security, tokens, access control |
| Solady | Gas optimization | Performance-critical operations |
| Chainlink | Oracle solutions | External data, VRF |

When using these libraries, the rules recommend installing them with Foundry's package manager and properly configuring remappings in `foundry.toml`.

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:110-116]()

## Smart Contract Design Patterns

```mermaid
classDiagram
    class "AccessControl" {
        +OpenZeppelin implementation
        +Role-based permissions
        +Fine-grained access
    }
    
    class "UpgradeablePatterns" {
        +Proxy pattern
        +Diamond pattern
        +Beacon pattern
    }
    
    class "SecurityPatterns" {
        +ReentrancyGuard
        +PullPayment
        +RateLimiting
        +CircuitBreakers
    }
    
    class "TokenPatterns" {
        +ERC20Snapshot
        +ERC20Permit
        +ERC20Votes
        +ERC721/ERC1155
    }
    
    "AccessControl" --> "SecurityPatterns": enhances
    "UpgradeablePatterns" --> "SecurityPatterns": considers
    "TokenPatterns" --> "SecurityPatterns": implements
```

Sources: [rules/solidity-foundry-cursorrules-prompt-file/.cursorrules:25-55]()

## Example Applications

The blockchain development rules support a wide range of decentralized applications:

1. **DeFi Protocols**: Lending platforms, decentralized exchanges, yield optimization
2. **NFT & Token Systems**: ERC-20, ERC-721, ERC-1155 implementations
3. **DAO Governance**: Voting systems, proposals, treasury management
4. **Marketplaces**: Escrow systems, auctions, decentralized commerce
5. **Oracle Solutions**: Data feeds, VRF implementations
6. **Layer 2 Solutions**: Sidechains, rollups, bridges
7. **Identity Systems**: Reputation, verification, authentication

Sources: [rules/solidity-foundry-cursorrules-prompt-file/README.md:6-16]()

## Conclusion

The blockchain development rules provided in this repository offer a comprehensive guide for developing secure, efficient, and well-documented blockchain applications. By following these guidelines, developers can improve the quality and security of their smart contracts, reduce vulnerabilities, and establish effective workflows for blockchain project development.

For specific implementation details of Solidity with Foundry, see [Solidity and Foundry](#6.1).

---

