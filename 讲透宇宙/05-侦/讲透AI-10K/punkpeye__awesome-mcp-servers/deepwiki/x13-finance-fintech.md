<!-- source: DeepWiki mcp.deepwiki.com · repo punkpeye/awesome-mcp-servers · extra page Finance & Fintech · fetched 2026-11-19 -->

# Finance & Fintech

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-ko.md](README-ko.md)
- [README-zh.md](README-zh.md)
- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the Finance & Fintech category of MCP servers, which provide AI models with access to financial data, cryptocurrency markets, blockchain networks, trading platforms, and financial analysis tools. These servers enable LLMs to query real-time market data, execute on-chain transactions, analyze financial metrics, and integrate with trading platforms through standardized MCP interfaces.

For general database access including financial databases, see [Databases](#3.2.1). For data analytics platforms, see [Data Platforms](#3.2.3).

## Financial Data Categories

The Finance & Fintech MCP servers fall into seven primary functional domains:

| Domain | Purpose | Example Servers | Common Protocols |
|--------|---------|-----------------|------------------|
| **Traditional Markets** | Stock, forex, and commodity data | Alpha Vantage, Stooq, Yahoo Finance, LongPort | REST APIs, WebSocket |
| **Cryptocurrency Pricing** | Real-time crypto market data | CoinCap, CoinMarket, Bitget | Public APIs, no auth |
| **Blockchain Interaction** | On-chain operations and queries | Base, EVM, Bitcoin | JSON-RPC, Web3 |
| **DeFi Protocols** | Decentralized exchange operations | Uniswap, PancakeSwap | Smart contracts, The Graph |
| **Trading Execution** | Brokerage platform integration | Tastyworks, LongPort | Proprietary APIs |
| **Analytics & Intelligence** | Market metrics and insights | Dune Analytics, whale trackers | Analytics APIs |
| **News & Sentiment** | Market news and sentiment indicators | CryptoPanic, Fear/Greed Index | News aggregators |
| **Accounting** | Financial tracking and reporting | HLedger | Local file access |

Sources: [README.md:101-410]()

## Server Implementation Architecture

### Finance MCP Server Taxonomy

```mermaid
graph TB
    subgraph "Traditional Finance Servers"
        StockData["Stock Market Data<br/>alpha-vantage-mcp<br/>stooq-mcp<br/>investor-agent"]
        BrokerAPI["Brokerage APIs<br/>tasty-agent<br/>longportapp/openapi"]
        Accounting["Accounting Tools<br/>hledger-mcp<br/>mcp-baostock-server"]
    end
    
    subgraph "Cryptocurrency Servers"
        PriceData["Price Feeds<br/>coincap-mcp<br/>coinmarket-mcp-server<br/>coin-mcp-server"]
        NewsData["Crypto News<br/>cryptopanic-mcp-server"]
        Sentiment["Market Sentiment<br/>crypto-feargreed-mcp<br/>whale-tracker-mcp"]
    end
    
    subgraph "Blockchain Infrastructure"
        EVMServers["EVM Chains<br/>evm-mcp-server<br/>evm-mcp<br/>base-mcp"]
        Bitcoin["Bitcoin Network<br/>bitcoin-mcp"]
        Web3Analytics["On-chain Analytics<br/>dune-analytics-mcp<br/>thegraph-mcp"]
    end
    
    subgraph "DeFi Protocol Servers"
        DEXMonitor["DEX Monitoring<br/>uniswap-poolspy-mcp<br/>pancakeswap-poolspy-mcp"]
        Trading["Trading Execution<br/>uniswap-trader-mcp"]
        TokenOps["Token Operations<br/>token-minter-mcp"]
    end
    
    subgraph "Specialized Services"
        PredictionMarkets["Prediction Markets<br/>prediction-market-mcp"]
        MeshNetwork["Web3 AI Agents<br/>heurist-mesh-mcp-server"]
    end
```

Sources: [README.md:378-410]()

### Data Flow Architecture

```mermaid
graph LR
    subgraph "MCP Clients"
        Claude["Claude Desktop"]
        CustomClient["Custom AI Apps"]
    end
    
    subgraph "MCP Finance Servers"
        TraditionalAPI["Traditional Finance APIs<br/>alpha-vantage-mcp<br/>stooq-mcp"]
        CryptoAPI["Crypto Price APIs<br/>coincap-mcp<br/>coinmarket-mcp-server"]
        BlockchainRPC["Blockchain RPC<br/>evm-mcp-server<br/>bitcoin-mcp"]
        DeFiProtocol["DeFi Protocols<br/>uniswap-trader-mcp<br/>thegraph-mcp"]
    end
    
    subgraph "Data Sources"
        StockExchanges["Stock Exchanges<br/>NYSE, NASDAQ"]
        CryptoExchanges["Crypto Exchanges<br/>Binance, Coinbase"]
        BlockchainNodes["Blockchain Nodes<br/>Ethereum, Base<br/>Bitcoin"]
        SmartContracts["Smart Contracts<br/>Uniswap, PancakeSwap"]
    end
    
    Claude --> TraditionalAPI
    Claude --> CryptoAPI
    Claude --> BlockchainRPC
    Claude --> DeFiProtocol
    
    CustomClient --> TraditionalAPI
    CustomClient --> CryptoAPI
    
    TraditionalAPI --> StockExchanges
    CryptoAPI --> CryptoExchanges
    BlockchainRPC --> BlockchainNodes
    DeFiProtocol --> SmartContracts
    DeFiProtocol --> BlockchainNodes
```

Sources: [README.md:378-410]()

## Traditional Market Servers

### Stock Market Data Integration

Traditional market servers provide access to equity, forex, and commodity data through established financial data APIs:

**alpha-vantage-mcp** ([berlinbra/alpha-vantage-mcp](https://github.com/berlinbra/alpha-vantage-mcp))
- **Language**: Python (🐍)
- **Deployment**: Cloud (☁️)
- **Purpose**: Alpha Vantage API integration for stock and cryptocurrency information
- **Authentication**: Requires API key

**stooq-mcp** ([hoqqun/stooq-mcp](https://github.com/hoqqun/stooq-mcp))
- **Language**: Rust (🦀)
- **Deployment**: Cloud (☁️)
- **Purpose**: Real-time stock prices from Stooq without API keys
- **Coverage**: Global markets (US, Japan, UK, Germany)
- **Key Advantage**: No authentication required

**investor-agent** ([ferdousbhai/investor-agent](https://github.com/ferdousbhai/investor-agent))
- **Language**: Python (🐍)
- **Deployment**: Cloud (☁️)
- **Purpose**: Yahoo Finance integration with options recommendations
- **Features**: Stock market data and options analysis

**longportapp/openapi** ([longportapp/openapi/tree/main/mcp](https://github.com/longportapp/openapi/tree/main/mcp))
- **Language**: Python (🐍)
- **Deployment**: Cloud (☁️)
- **Purpose**: Real-time stock quotes for Hong Kong and US markets
- **Features**: AI-enabled analysis and trading capabilities
- **Regional Focus**: Asia-Pacific markets

**mcp-baostock-server** ([HuggingAGI/mcp-baostock-server](https://github.com/HuggingAGI/mcp-baostock-server))
- **Language**: Python (🐍)
- **Deployment**: Cloud (☁️)
- **Purpose**: Chinese stock market data access via baostock
- **Regional Focus**: China A-shares

Sources: [README.md:380-383](), [README.md:401-404]()

### Brokerage Platform Integration

**tasty-agent** ([ferdousbhai/tasty-agent](https://github.com/ferdousbhai/tasty-agent))
- **Language**: Python (🐍)
- **Deployment**: Cloud (☁️)
- **Purpose**: Tastyworks API integration for managing trading activity
- **Platform**: Tastytrade
- **Capabilities**: Order management, position tracking, account operations

Sources: [README.md:389]()

### Accounting and Portfolio Management

**hledger-mcp** ([iiatlas/hledger-mcp](https://github.com/iiAtlas/hledger-mcp))
- **Language**: TypeScript (📇)
- **Deployment**: Local (🏠)
- **OS Support**: macOS (🍎), Windows (🪟)
- **Purpose**: Double-entry plain text accounting
- **Backend**: [HLedger](https://hledger.org/)
- **Access**: Comprehensive read access with optional write
- **Use Case**: Personal/business accounting in LLM workflows

Sources: [README.md:384]()

## Cryptocurrency Market Servers

### Price Feed Servers

```mermaid
graph TB
    subgraph "coincap-mcp"
        CoinCapTools["Tools"]
        CoinCapPublicAPI["CoinCap Public API<br/>No auth required"]
        CoinCapTools --> CoinCapPublicAPI
    end
    
    subgraph "coinmarket-mcp-server"
        CoinMarketTools["Tools"]
        CoinMarketAPI["CoinMarketCap API"]
        CoinMarketTools --> CoinMarketAPI
    end
    
    subgraph "coin-mcp-server"
        BitgetTools["Tools"]
        BitgetAPI["Bitget Public API"]
        BitgetTools --> BitgetAPI
    end
    
    MCPClient["MCP Client<br/>Claude/Custom"] --> coincap-mcp
    MCPClient --> coinmarket-mcp-server
    MCPClient --> coin-mcp-server
```

**coincap-mcp** ([QuantGeekDev/coincap-mcp](https://github.com/QuantGeekDev/coincap-mcp))
- **Language**: TypeScript (📇)
- **Deployment**: Cloud (☁️)
- **API**: CoinCap public API
- **Authentication**: None required
- **Features**: Real-time cryptocurrency prices, market caps, volume data

**coinmarket-mcp-server** ([anjor/coinmarket-mcp-server](https://github.com/anjor/coinmarket-mcp-server))
- **Language**: Python (🐍)
- **Deployment**: Cloud (☁️)
- **API**: CoinMarketCap
- **Features**: Cryptocurrency listings, quotes, market data

**coin-mcp-server** ([pwh-pwh/coin-mcp-server](https://github.com/pwh-pwh/coin-mcp-server))
- **Language**: Python (🐍)
- **Deployment**: Cloud (☁️)
- **API**: Bitget public API
- **Features**: Latest cryptocurrency prices

Sources: [README.md:386-388](), [README.md:403]()

### Market Sentiment and News

**cryptopanic-mcp-server** ([kukapay/cryptopanic-mcp-server](https://github.com/kukapay/cryptopanic-mcp-server))
- **Language**: Python (🐍)
- **Deployment**: Cloud (☁️)
- **Purpose**: Latest cryptocurrency news aggregation
- **Source**: CryptoPanic news feed
- **Use Case**: Sentiment analysis, news-driven trading signals

**crypto-feargreed-mcp** ([kukapay/crypto-feargreed-mcp](https://github.com/kukapay/crypto-feargreed-mcp))
- **Language**: Python (🐍)
- **Deployment**: Cloud (☁️)
- **Purpose**: Real-time and historical crypto fear and greed index
- **Metric**: Market sentiment indicator (0-100 scale)
- **Use Case**: Contrarian trading signals, market timing

**whale-tracker-mcp** ([kukapay/whale-tracker-mcp](https://github.com/kukapay/whale-tracker-mcp))
- **Language**: Python (🐍)
- **Deployment**: Cloud (☁️)
- **Purpose**: Tracking large cryptocurrency transactions
- **Use Case**: Whale movement monitoring, market impact analysis

Sources: [README.md:392-394]()

## Blockchain Infrastructure Servers

### EVM-Compatible Chain Integration

```mermaid
graph TB
    subgraph "evm-mcp-server"
        EVMTools["30+ Tools"]
        NativeTokens["Native Token Ops"]
        ERC20["ERC20 Operations"]
        NFTOps["NFT Operations"]
        ContractCalls["Smart Contract Calls"]
        ENS["ENS Resolution"]
        
        EVMTools --> NativeTokens
        EVMTools --> ERC20
        EVMTools --> NFTOps
        EVMTools --> ContractCalls
        EVMTools --> ENS
    end
    
    subgraph "Supported Networks"
        Ethereum["Ethereum"]
        BSC["Binance Smart Chain"]
        Polygon["Polygon"]
        Arbitrum["Arbitrum"]
        Optimism["Optimism"]
        Avalanche["Avalanche"]
        OtherEVM["25+ Other EVM Chains"]
    end
    
    NativeTokens --> Ethereum
    ERC20 --> BSC
    NFTOps --> Polygon
    ContractCalls --> Arbitrum
    ENS --> Ethereum
    
    EVMTools --> OtherEVM
```

**evm-mcp-server** ([mcpdotdirect/evm-mcp-server](https://github.com/mcpdotdirect/evm-mcp-server))
- **Language**: TypeScript (📇)
- **Deployment**: Cloud (☁️)
- **Networks Supported**: 30+ EVM-compatible chains
- **Capabilities**:
  - Native token transfers
  - ERC20 token operations
  - NFT minting and transfers
  - Smart contract deployment and interaction
  - Transaction querying
  - ENS domain resolution

**evm-mcp** ([JamesANZ/evm-mcp](https://github.com/JamesANZ/evm-mcp))
- **Language**: TypeScript (📇)
- **Deployment**: Cloud (☁️)
- **Purpose**: Complete access to EVM JSON-RPC methods
- **Node Providers**: Infura, Alchemy, QuickNode, local nodes
- **Use Case**: Full blockchain node interaction

**base-mcp** ([@base/base-mcp](https://github.com/base/base-mcp))
- **Language**: TypeScript (📇)
- **Deployment**: Cloud (☁️)
- **Official**: Yes (🎖️)
- **Network**: Base (Layer 2)
- **Integrations**: Base network + Coinbase API
- **Capabilities**:
  - Wallet management
  - Fund transfers
  - Smart contract operations
  - DeFi protocol interaction

Sources: [README.md:390-391](), [README.md:385](), [README.md:408]()

### Bitcoin Network Access

**bitcoin-mcp** ([JamesANZ/bitcoin-mcp](https://github.com/JamesANZ/bitcoin-mcp))
- **Language**: TypeScript (📇)
- **Deployment**: Local (🏠)
- **Purpose**: Bitcoin blockchain querying
- **Capabilities**:
  - Block data retrieval
  - Transaction lookup
  - UTXO queries
  - Address balance checking
- **Use Case**: Bitcoin blockchain analysis, wallet integration

Sources: [README.md:410]()

### On-Chain Analytics Integration

**dune-analytics-mcp** ([kukapay/dune-analytics-mcp](https://github.com/kukapay/dune-analytics-mcp))
- **Language**: Python (🐍)
- **Deployment**: Cloud (☁️)
- **Purpose**: Bridges Dune Analytics data to AI agents
- **Features**: Query execution, dashboard access, SQL queries
- **Use Case**: Complex blockchain analytics, custom metrics

**thegraph-mcp** ([kukapay/thegraph-mcp](https://github.com/kukapay/thegraph-mcp))
- **Language**: Python (🐍)
- **Deployment**: Cloud (☁️)
- **Purpose**: Indexed blockchain data through The Graph
- **Protocol**: GraphQL queries
- **Use Case**: Efficient on-chain data retrieval

**onchain-mcp** ([bankless/onchain-mcp](https://github.com/Bankless/onchain-mcp/))
- **Language**: TypeScript (📇)
- **Deployment**: Cloud (☁️)
- **Provider**: Bankless
- **Features**: Smart contract interaction, transaction queries, token information

Sources: [README.md:395-397](), [README.md:392]()

## DeFi Protocol Servers

### Decentralized Exchange (DEX) Operations

```mermaid
graph LR
    subgraph "Pool Monitoring"
        UniswapSpy["uniswap-poolspy-mcp<br/>Multi-chain pool tracking"]
        PancakeSpy["pancakeswap-poolspy-mcp<br/>BSC pool tracking"]
    end
    
    subgraph "Trading Execution"
        UniswapTrader["uniswap-trader-mcp<br/>Autonomous swaps"]
    end
    
    subgraph "Token Operations"
        TokenMinter["token-minter-mcp<br/>ERC-20 minting"]
    end
    
    subgraph "Smart Contracts"
        UniswapContracts["Uniswap V2/V3<br/>Router contracts"]
        PancakeContracts["PancakeSwap<br/>Router contracts"]
    end
    
    UniswapSpy --> UniswapContracts
    PancakeSpy --> PancakeContracts
    UniswapTrader --> UniswapContracts
    TokenMinter --> UniswapContracts
```

**uniswap-poolspy-mcp** ([kukapay/uniswap-poolspy-mcp](https://github.com/kukapay/uniswap-poolspy-mcp))
- **Language**: Python (🐍)
- **Deployment**: Cloud (☁️)
- **Purpose**: Track newly created Uniswap liquidity pools
- **Chains**: Multi-chain support (Ethereum, Polygon, Arbitrum, etc.)
- **Use Case**: New token discovery, liquidity monitoring

**pancakeswap-poolspy-mcp** ([kukapay/pancakeswap-poolspy-mcp](https://github.com/kukapay/pancakeswap-poolspy-mcp))
- **Language**: Python (🐍)
- **Deployment**: Cloud (☁️)
- **Purpose**: Track newly created PancakeSwap pools
- **Chain**: Binance Smart Chain
- **Use Case**: BSC token launches, pool analytics

**uniswap-trader-mcp** ([kukapay/uniswap-trader-mcp](https://github.com/kukapay/uniswap-trader-mcp))
- **Language**: Python (🐍)
- **Deployment**: Cloud (☁️)
- **Purpose**: Autonomous token swap execution
- **Chains**: Multi-chain Uniswap deployments
- **Features**:
  - Automated trading
  - Slippage control
  - Gas optimization
- **Use Case**: Algorithmic trading, automated DeFi operations

**token-minter-mcp** ([kukapay/token-minter-mcp](https://github.com/kukapay/token-minter-mcp))
- **Language**: Python (🐍)
- **Deployment**: Cloud (☁️)
- **Purpose**: ERC-20 token creation
- **Chains**: Multiple blockchain support
- **Use Case**: Token deployment, smart contract creation

Sources: [README.md:397-400]()

## Specialized Financial Services

### Web3 AI Agent Network

**heurist-mesh-mcp-server** ([heurist-network/heurist-mesh-mcp-server](https://github.com/heurist-network/heurist-mesh-mcp-server))
- **Language**: Python (🐍)
- **Deployment**: Cloud (☁️) + Local (🏠)
- **Official**: Yes (🎖️)
- **Purpose**: Access specialized web3 AI agents
- **Network**: Heurist Mesh
- **Capabilities**:
  - Blockchain analysis
  - Smart contract security audits
  - Token metrics evaluation
  - On-chain interaction automation
  - DeFi analysis tools
  - NFT valuation
  - Cross-chain transaction monitoring
- **Architecture**: Agent mesh with specialized AI models

Sources: [README.md:382]()

### Prediction Markets

**prediction-market-mcp** ([JamesANZ/prediction-market-mcp](https://github.com/JamesANZ/prediction-market-mcp))
- **Language**: TypeScript (📇)
- **Deployment**: Cloud (☁️)
- **Purpose**: Real-time prediction market data aggregation
- **Platforms**:
  - Polymarket
  - PredictIt
  - Kalshi
- **Data Provided**:
  - Current odds
  - Market prices
  - Event outcomes
  - Volume and liquidity
- **Use Case**: Market sentiment analysis, forecasting

Sources: [README.md:409]()

### Chinese Market Platforms

**mcp-server-wuye-ai** ([Wuye-AI/mcp-server-wuye-ai](https://github.com/wuye-ai/mcp-server-wuye-ai))
- **Language**: TypeScript (📇)
- **Deployment**: Cloud (☁️)
- **Official**: Yes (🎖️)
- **Platform**: CRIC Property AI
- **Purpose**: Property industry-specific AI assistant
- **Provider**: Krier
- **Regional Focus**: China property market

**finData-mcp-server** ([zlinzzzz/finData-mcp-server](https://github.com/zlinzzzz/finData-mcp-server))
- **Language**: Python (🐍)
- **Deployment**: Cloud (☁️)
- **Purpose**: Professional-grade financial data
- **Providers**: Tushare, multiple data vendors
- **Regional Focus**: Chinese financial markets

Sources: [README.md:405-406]()

## Common Integration Patterns

### Authentication and API Keys

Finance MCP servers use three primary authentication patterns:

| Pattern | Examples | Security Approach |
|---------|----------|------------------|
| **No Auth Required** | `stooq-mcp`, `coincap-mcp` | Public API endpoints |
| **API Key** | `alpha-vantage-mcp`, `dune-analytics-mcp` | Environment variables, MCP configuration |
| **OAuth/JWT** | `longportapp/openapi`, `base-mcp` | Token-based authentication |
| **Wallet Private Keys** | `uniswap-trader-mcp`, `token-minter-mcp` | Secure key management required |

### Data Transport Methods

```mermaid
graph TB
    subgraph "REST API Servers"
        RESTServers["alpha-vantage-mcp<br/>coincap-mcp<br/>coinmarket-mcp-server<br/>cryptopanic-mcp-server"]
    end
    
    subgraph "Blockchain RPC Servers"
        RPCServers["evm-mcp-server<br/>evm-mcp<br/>bitcoin-mcp"]
        JSONRPC["JSON-RPC Protocol"]
        RPCServers --> JSONRPC
    end
    
    subgraph "GraphQL Servers"
        GraphQLServers["thegraph-mcp<br/>dune-analytics-mcp"]
        GraphQLProtocol["GraphQL Queries"]
        GraphQLServers --> GraphQLProtocol
    end
    
    subgraph "Smart Contract Interaction"
        ContractServers["uniswap-trader-mcp<br/>token-minter-mcp<br/>base-mcp"]
        Web3["Web3 Libraries<br/>ethers.js/web3.py"]
        ContractServers --> Web3
    end
    
    subgraph "Local File Access"
        FileServers["hledger-mcp"]
        LocalFS["Local Filesystem<br/>Journal files"]
        FileServers --> LocalFS
    end
```

Sources: [README.md:378-410]()

### Error Handling and Rate Limiting

Financial data servers implement common resilience patterns:

1. **Rate Limit Management**
   - API quota tracking
   - Request throttling
   - Exponential backoff
   - Examples: `alpha-vantage-mcp`, `coinmarket-mcp-server`

2. **Network Error Recovery**
   - Retry logic with exponential backoff
   - Circuit breaker patterns
   - Fallback data sources
   - Examples: All blockchain RPC servers

3. **Data Validation**
   - Schema validation for API responses
   - Price sanity checks
   - Transaction verification
   - Examples: `uniswap-trader-mcp`, `whale-tracker-mcp`

4. **Security Safeguards**
   - Transaction simulation before execution
   - Slippage protection
   - Gas price limits
   - Examples: `uniswap-trader-mcp`, `base-mcp`

Sources: [README.md:378-410]()

## Language and Deployment Distribution

### Programming Language Distribution

| Language | Count | Examples |
|----------|-------|----------|
| Python (🐍) | ~21 | `alpha-vantage-mcp`, `crypto-feargreed-mcp`, `dune-analytics-mcp` |
| TypeScript (📇) | ~11 | `base-mcp`, `evm-mcp-server`, `prediction-market-mcp` |
| Rust (🦀) | 1 | `stooq-mcp` |

**Python Dominance**: Financial data processing, API integration, data science libraries (pandas, numpy)

**TypeScript**: Web3 libraries (ethers.js), Node.js ecosystem for blockchain interaction

**Rust**: High-performance, zero-cost abstractions for real-time data feeds

Sources: [README.md:378-410]()

### Deployment Models

**Cloud-Only Servers (☁️)**: ~28 servers
- Typical pattern for API-based services
- Examples: All price feed servers, analytics platforms

**Local-Only Servers (🏠)**: 2 servers
- `hledger-mcp` (accounting journal access)
- `bitcoin-mcp` (local Bitcoin node queries)

**Hybrid (☁️ + 🏠)**: 1 server
- `heurist-mesh-mcp-server` (supports both modes)

Sources: [README.md:378-410]()

## Use Cases and Workflows

### Trading Workflow Example

```mermaid
sequenceDiagram
    participant Claude
    participant coincap_mcp as coincap-mcp
    participant whale_tracker as whale-tracker-mcp
    participant feargreed as crypto-feargreed-mcp
    participant uniswap_trader as uniswap-trader-mcp
    participant Blockchain
    
    Claude->>coincap_mcp: Get ETH price
    coincap_mcp-->>Claude: Current price data
    
    Claude->>whale_tracker: Check recent large transactions
    whale_tracker-->>Claude: Whale movement data
    
    Claude->>feargreed: Get market sentiment
    feargreed-->>Claude: Fear/Greed index
    
    Note over Claude: Analyze signals<br/>Make trading decision
    
    Claude->>uniswap_trader: Execute swap<br/>USDC -> ETH
    uniswap_trader->>Blockchain: Submit transaction
    Blockchain-->>uniswap_trader: Transaction hash
    uniswap_trader-->>Claude: Confirmation
```

Sources: [README.md:378-410]()

### Portfolio Analysis Workflow

```mermaid
sequenceDiagram
    participant Claude
    participant longport as longportapp/openapi
    participant hledger as hledger-mcp
    participant base_mcp as base-mcp
    
    Claude->>longport: Get HK stock positions
    longport-->>Claude: Position data + P&L
    
    Claude->>hledger: Read accounting journal
    hledger-->>Claude: Transaction history
    
    Claude->>base_mcp: Query on-chain holdings
    base_mcp-->>Claude: DeFi positions
    
    Note over Claude: Consolidate portfolio<br/>Calculate total value<br/>Generate report
```

Sources: [README.md:378-410]()

### Smart Contract Interaction Workflow

```mermaid
sequenceDiagram
    participant Claude
    participant evm_mcp as evm-mcp-server
    participant thegraph as thegraph-mcp
    participant uniswap_poolspy as uniswap-poolspy-mcp
    participant EthereumNode
    participant TheGraphNode
    
    Claude->>uniswap_poolspy: Monitor new pools
    uniswap_poolspy->>TheGraphNode: Query pool events
    TheGraphNode-->>uniswap_poolspy: New pool detected
    uniswap_poolspy-->>Claude: Pool details
    
    Claude->>thegraph: Get pool liquidity history
    thegraph->>TheGraphNode: GraphQL query
    TheGraphNode-->>thegraph: Historical data
    thegraph-->>Claude: Liquidity metrics
    
    Claude->>evm_mcp: Read token contract
    evm_mcp->>EthereumNode: eth_call (name, symbol, totalSupply)
    EthereumNode-->>evm_mcp: Contract data
    evm_mcp-->>Claude: Token information
    
    Note over Claude: Analyze pool safety<br/>Check token legitimacy
```

Sources: [README.md:378-410]()

## Security Considerations

### Private Key Management

Servers that execute transactions (`uniswap-trader-mcp`, `token-minter-mcp`, `base-mcp`) require careful private key handling:

1. **Configuration Storage**: Keys stored in MCP server configuration files
2. **Environment Variables**: Preferred method for key injection
3. **Hardware Wallet Support**: Not yet standardized across implementations
4. **Key Rotation**: Manual process, no automated rotation

### Transaction Safety

Trading servers implement safety mechanisms:

- **Simulation**: Pre-execution transaction simulation
- **Slippage Limits**: Configurable maximum slippage tolerance
- **Gas Price Caps**: Maximum gas price settings
- **Amount Limits**: Configurable maximum transaction amounts
- **Whitelist**: Contract address whitelists

### API Key Security

Centralized API servers require secure credential storage:

- MCP configuration files (JSON)
- Environment variable injection
- No built-in key rotation support
- Rate limit monitoring to prevent quota exhaustion

Sources: [README.md:378-410]()

## Performance Characteristics

### Real-Time Data Servers

| Server | Latency | Update Frequency | Data Freshness |
|--------|---------|------------------|----------------|
| `stooq-mcp` | Low | 1-5 seconds | Real-time |
| `coincap-mcp` | Low | 10-60 seconds | Near real-time |
| `whale-tracker-mcp` | Medium | 1-5 minutes | Block-based |
| `evm-mcp-server` | Low | Block time (~12s Ethereum) | On-chain confirmations |

### Historical Data Servers

| Server | Query Performance | Data Range | Pagination |
|--------|------------------|------------|------------|
| `dune-analytics-mcp` | Medium-High | Unlimited | Required |
| `thegraph-mcp` | Low-Medium | Protocol-dependent | GraphQL cursor |
| `hledger-mcp` | Low | Local journal size | Not applicable |

Sources: [README.md:378-410]()

## Related Server Categories

Finance MCP servers often integrate with:

- **[Databases](#3.2.1)**: For storing historical financial data, caching API responses
- **[Knowledge & Memory](#3.5.1)**: For maintaining investment strategies, portfolio state
- **[Monitoring](#3.5.3)**: For tracking trading performance, API health
- **[Security](#3.5.4)**: For smart contract auditing, transaction verification

Sources: [README.md:378-410]()

---

