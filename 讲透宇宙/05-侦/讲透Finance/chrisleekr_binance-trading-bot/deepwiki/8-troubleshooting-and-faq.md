<!-- source: DeepWiki mcp.deepwiki.com · repo chrisleekr/binance-trading-bot · page 8 Troubleshooting and FAQ · fetched 2026-11-12 -->

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ko.md](README.ko.md)
- [README.md](README.md)
- [README.zh-cn.md](README.zh-cn.md)

</details>



This page provides solutions to common issues you might encounter when using the Binance Trading Bot, as well as answers to frequently asked questions. For information about setting up the bot, see [Installation and Setup](#2), and for architecture details, see [Core Architecture](#3).

## Common Troubleshooting Steps

When facing issues with the Binance Trading Bot, follow these basic troubleshooting steps:

1. **Check logs**: Most issues can be diagnosed through logs
2. **Verify configuration**: Ensure your environment variables and settings are correct
3. **Restart the bot**: Many issues can be resolved with a restart
4. **Check Binance status**: Verify that Binance API services are operational

### Log Locations and Access

```mermaid
flowchart TD
    A["Issue Detected"] --> B["Check Logs"]
    B --> C["Docker Logs"]
    B --> D["Application Logs"]
    B --> E["MongoDB Logs"]
    
    C --> F["docker logs binance-bot"]
    D --> G["Via Web UI: Status tab"]
    E --> H["docker logs binance-mongo"]
    
    F --> I["Analyze Error Messages"]
    G --> I
    H --> I
    
    I --> J["Identify Issue Type"]
    J --> K["API Error"]
    J --> L["Configuration Error"]
    J --> M["System Error"]
    J --> N["Trading Logic Error"]
```

Sources: README.md

## Common Installation Issues

### Docker Issues

| Issue | Solution |
|-------|----------|
| Docker containers fail to start | Check if ports are already in use. Run `docker-compose down` then `docker-compose up -d` |
| Cannot connect to MongoDB | Ensure MongoDB container is running with `docker ps`. If not, check MongoDB logs |
| Redis connection issues | Verify Redis container is running and accessible from the bot container |
| Docker permission issues | Run Docker commands with sudo or add your user to the Docker group |

### Environment Configuration Issues

| Issue | Solution |
|-------|----------|
| Bot not starting due to missing environment variables | Ensure you've created `.env` file based on `.env.dist` with all required variables |
| Authentication failing | Verify `BINANCE_AUTHENTICATION_PASSWORD` is set correctly |
| Cannot connect to Binance API | Check that `BINANCE_LIVE_API_KEY` and `BINANCE_LIVE_SECRET_KEY` are valid |
| Local tunnel not working | Ensure `BINANCE_LOCAL_TUNNEL_ENABLED` is set to `true` and `BINANCE_LOCAL_TUNNEL_SUBDOMAIN` is unique |

Sources: README.md:273-296

## API Connectivity Issues

### Binance API Connection Diagram

```mermaid
sequenceDiagram
    participant User
    participant Bot as "Binance Trading Bot"
    participant API as "Binance API"
    
    User->>Bot: Configure API keys
    Bot->>API: Authenticate
    
    alt API Keys Invalid
        API->>Bot: Authentication Failed
        Bot->>User: Display API Error
    else API Keys Valid but Wrong Permissions
        API->>Bot: Missing Required Permissions
        Bot->>User: Display Permission Error
    else Network Issue
        Bot--xAPI: Connection Failed
        Bot->>User: Display Network Error
    else Success
        API->>Bot: Authentication Successful
        Bot->>User: Display Active Status
    end
```

### Binance API Issues

| Issue | Solution |
|-------|----------|
| "Invalid API Key" error | Regenerate API keys on Binance and update in bot configuration |
| "API request weight too high" | Bot is making too many requests. Check if you're monitoring too many coins |
| "Timestamp for this request is outside of the recvWindow" | Ensure your server's time is correctly synchronized with NTP |
| API operation not permitted | Ensure your API keys have trading permissions enabled on Binance |

### TradingView Integration Issues

| Issue | Solution |
|-------|----------|
| TradingView indicators not working | Verify TradingView container is running and accessible |
| Indicators showing incorrect data | Check that TradingView configuration matches your strategy requirements |
| No data from TradingView | Ensure the bot can reach the TradingView service container |

Sources: README.md:257

## Trading and Order Issues

### Trading Logic Flow

```mermaid
flowchart TD
    Start["Bot Startup"] --> MonitorPrice["Monitor Price"]
    MonitorPrice --> DetectSignal["Detect Buy/Sell Signal"]
    DetectSignal --> Decision{"Decision"}
    
    Decision -->|"Buy Signal"| CheckBuyConditions["Check Buy Conditions"]
    Decision -->|"Sell Signal"| CheckSellConditions["Check Sell Conditions"]
    Decision -->|"No Signal"| MonitorPrice
    
    CheckBuyConditions --> BuyConditionsMet{"Conditions Met?"}
    BuyConditionsMet -->|"Yes"| PlaceBuyOrder["Place Buy Order"]
    BuyConditionsMet -->|"No"| BuyFailurePoint["Buy Failure Point"] 
    
    CheckSellConditions --> SellConditionsMet{"Conditions Met?"}
    SellConditionsMet -->|"Yes"| PlaceSellOrder["Place Sell Order"]
    SellConditionsMet -->|"No"| SellFailurePoint["Sell Failure Point"]
    
    PlaceBuyOrder --> MonitorOrder["Monitor Order"]
    PlaceSellOrder --> MonitorOrder
    
    MonitorOrder --> OrderComplete{"Order Complete?"}
    OrderComplete -->|"Yes"| UpdateState["Update State"]
    OrderComplete -->|"No"| OrderFailurePoint["Order Failure Point"]
    
    UpdateState --> MonitorPrice
    
    BuyFailurePoint --> DebugBuy["Debug:\n- Check Balance\n- Check Min Notional\n- Check Order Limits\n- Check ATH Restriction"]
    SellFailurePoint --> DebugSell["Debug:\n- Check Last Buy Price\n- Check Quantity Available\n- Check Min Notional"]
    OrderFailurePoint --> DebugOrder["Debug:\n- Check Binance API Status\n- Check Order Status\n- Check Exchange Rules"]
```

### Bot Not Buying

| Issue | Possible Causes | Solution |
|-------|----------------|----------|
| Bot not placing buy orders | No balance | Ensure you have sufficient USDT/BUSD |
| | Restrictions active | Check if ATH restriction is preventing buying |
| | Price not reaching trigger | Verify your buy configuration is realistic |
| | Minimum order not met | Make sure trigger amount exceeds Binance minimum order size |

### Bot Not Selling

| Issue | Possible Causes | Solution |
|-------|----------------|----------|
| Bot not placing sell orders | No last buy price | Bot needs a recorded buy price to sell |
| | Trigger not reached | Price hasn't reached sell trigger percentage |
| | Balance too small | Value less than minimum notional value |
| | Last buy price removed | Check last buy price removal threshold |

Sources: README.md:148-197

## Database and Cache Issues

```mermaid
flowchart LR
    A["Bot"] --"Stores/Retrieves"--> B["MongoDB"]
    A --"Caches"--> C["Redis"]
    
    subgraph "MongoDB Data"
        B --> B1["Configuration"]
        B --> B2["Last Buy Prices"]
        B --> B3["Trading History"]
        B --> B4["Symbol Info"]
    end
    
    subgraph "Redis Cache"
        C --> C1["Symbol Stats"]
        C --> C2["Account Info"]
        C --> C3["Open Orders"]
        C --> C4["Latest Prices"]
    end
    
    D["Data Issues"] --> D1["MongoDB Connection Failed"]
    D --> D2["Redis Connection Failed"]
    D --> D3["Data Inconsistency"]
    D --> D4["Cache Missing"]
    
    D1 --> S1["Check MongoDB Container"]
    D2 --> S2["Check Redis Container"]
    D3 --> S3["Check Data Integrity"]
    D4 --> S4["Clear & Rebuild Cache"]
```

| Issue | Solution |
|-------|----------|
| MongoDB connection failed | Check if MongoDB container is running. Restart with `docker-compose restart binance-mongo` |
| Data not persisting | Check MongoDB volume mapping in docker-compose.yml |
| Last buy price lost | Last buy prices may be lost on updates. Record them before updating |
| Cache inconsistency | Restart Redis with `docker-compose restart binance-redis` or clear cache via UI |

Sources: README.md:30, README.md:46-47

## User Interface Issues

| Issue | Solution |
|-------|----------|
| Cannot access frontend | Ensure the bot container is running. Check if correct port (8080) is exposed |
| Authentication fails | Verify `BINANCE_AUTHENTICATION_PASSWORD` in your `.env` file |
| UI shows no data | Check WebSocket connection. May require clearing browser cache |
| Local tunnel not working | Verify `BINANCE_LOCAL_TUNNEL_ENABLED` and `BINANCE_LOCAL_TUNNEL_SUBDOMAIN` settings |

Sources: README.md:281-285, README.md:298-299

## Frequently Asked Questions

### General Questions

**Q: Is the bot guaranteed to make profit?**  
A: No, the bot cannot guarantee profits. Cryptocurrency trading involves significant risk, and you should only trade with funds you can afford to lose.

**Q: Can I run the bot on my Raspberry Pi?**  
A: Yes, the bot is tested and working on Raspberry Pi 4 32bit. The bot uses MongoDB 3.2.20 specifically for Raspberry Pi 32bit compatibility.

**Q: How does the trailing buy/sell strategy work?**  
A: The bot places stop-loss-limit orders that follow price movements. For buying, it follows price downward to buy at lower prices. For selling, it follows price upward to sell at higher prices. See [Trading Strategies](#4) for details.

**Q: How many coins can I monitor simultaneously?**  
A: You can monitor multiple coins, but there's a practical limit based on your server resources and Binance API rate limits. Monitoring too many coins may cause rate limit issues.

Sources: README.md:24-26, README.md:48

### Configuration Questions

**Q: What are the most important configuration settings?**  
A: The most important settings are:
- API keys (for Binance access)
- Buy/Sell Grid configurations (for trading strategy)
- Authentication password (for frontend security)
- Stop-loss configuration (for risk management)

**Q: How do I configure the grid trading strategy?**  
A: Grid trading is configured in the bot settings. You set multiple grid levels with different trigger percentages, stop/limit percentages, and purchase amounts. See [Grid Trading Implementation](#4.1) for details.

**Q: What does the "ATH restriction" setting do?**  
A: ATH (All-Time High) restriction prevents the bot from buying when the current price is close to the all-time high price, reducing the risk of buying at peak prices.

**Q: How do I backup my configuration?**  
A: You can use the Backup/Restore function in the Settings menu of the UI. Alternatively, you should back up your MongoDB data. See [Backup and Restore](#7.3) for details.

Sources: README.md:273-296

### Trading Questions

**Q: Why is the bot not buying?**  
A: The bot may not buy because:
1. Price hasn't dropped to your configured trigger point
2. ATH restriction is preventing buying
3. Insufficient balance
4. Minimum notional value requirements not met

**Q: Why is the bot not selling?**  
A: The bot may not sell because:
1. It doesn't have a record of the last buy price
2. The current price hasn't reached your sell trigger point
3. Your coin balance is too small to meet minimum order requirements

**Q: What happens if Binance goes down?**  
A: The bot will continue trying to operate, but operations will fail. When Binance is back online, the bot should resume normal operation without requiring restart.

**Q: How do I manually trade?**  
A: You can use the Manual Trade feature in the UI to place buy or sell orders directly.

Sources: README.md:135-146, README.md:250

### Troubleshooting Questions

**Q: Where do I find logs to troubleshoot issues?**  
A: You can view logs via:
1. Docker: `docker logs binance-bot`
2. UI: Check the Status tab or Symbol logs
3. MongoDB logs: `docker logs binance-mongo`

**Q: The bot stops working after some time. How do I fix this?**  
A: This could be due to:
1. Rate limiting from Binance API
2. Memory issues on your server
3. Network connectivity problems

Try reducing the number of monitored coins or increasing server resources. Restart the bot with `docker-compose restart`.

**Q: I've updated the bot and lost my configuration. What now?**  
A: Always back up your configuration before updates. If you didn't, you'll need to reconfigure the bot. For future updates, use the backup feature or note your settings, especially last buy prices.

**Q: Why am I getting "API request weight too high" errors?**  
A: Binance limits API requests. Try:
1. Reducing the number of monitored coins
2. Increasing the scan interval in advanced settings
3. Using a different API key

Sources: README.md:325-326, README.md:30

## Advanced Troubleshooting

### Log Analysis

When diagnosing complex issues, examine the logs for specific error patterns:

| Error Pattern | Meaning | Solution |
|--------------|---------|----------|
| `Error: API Key restriction` | Your API key doesn't have required permissions | Update API key permissions on Binance |
| `Error: Error: Invalid API-key, IP, or permissions for action` | API key issue or IP restriction | Check API key permissions and IP whitelist |
| `Error: Account has insufficient balance for requested action` | Not enough funds | Add funds to your Binance account |
| `Network error` | Connectivity issue | Check your internet connection and Binance API status |
| `Error: MIN_NOTIONAL` | Order too small | Increase the purchase amount in grid settings |

### Component Verification

```mermaid
flowchart TD
    Start["Start Troubleshooting"] --> CheckDocker["Check Docker Status"]
    CheckDocker --> AllContainersRunning{"All Containers\nRunning?"}
    
    AllContainersRunning -->|"No"| RestartContainers["Restart Failed Containers"]
    AllContainersRunning -->|"Yes"| CheckLogs["Check Application Logs"]
    
    RestartContainers --> CheckLogs
    
    CheckLogs --> IdentifyIssue{"Identify Issue Type"}
    
    IdentifyIssue -->|"API Issue"| CheckAPIKeys["Check API Keys"]
    IdentifyIssue -->|"Database Issue"| CheckDatabase["Verify MongoDB/Redis"]
    IdentifyIssue -->|"Network Issue"| CheckNetwork["Check Network Connectivity"]
    IdentifyIssue -->|"Configuration Issue"| CheckConfig["Review Configuration"]
    
    CheckAPIKeys --> FixedAPI{"Issue Fixed?"}
    CheckDatabase --> FixedDB{"Issue Fixed?"}
    CheckNetwork --> FixedNetwork{"Issue Fixed?"}
    CheckConfig --> FixedConfig{"Issue Fixed?"}
    
    FixedAPI -->|"No"| EscalateIssue["Escalate: Create GitHub Issue"]
    FixedDB -->|"No"| EscalateIssue
    FixedNetwork -->|"No"| EscalateIssue
    FixedConfig -->|"No"| EscalateIssue
    
    FixedAPI -->|"Yes"| IssueResolved["Issue Resolved"]
    FixedDB -->|"Yes"| IssueResolved
    FixedNetwork -->|"Yes"| IssueResolved
    FixedConfig -->|"Yes"| IssueResolved
```

### Contacting Support

If you've tried all troubleshooting steps and still facing issues:

1. Check the [GitHub Issues](https://github.com/chrisleekr/binance-trading-bot/issues) to see if others have reported the same problem
2. Create a new issue with:
   - Detailed description of the problem
   - Steps to reproduce
   - Relevant logs (with sensitive information removed)
   - Bot version and environment details

Sources: README.md:387-388

## System Maintenance

### Keeping the Bot Updated

To update to the latest version:

```bash
git pull
docker-compose -f docker-compose.server.yml pull
docker-compose -f docker-compose.server.yml up -d
```

Important: Before updating, record your last buy prices as they may be lost during updates.

### Clearing Cache

If the bot shows inconsistent data, you can clear the cache:

1. Via UI: Use the "Clear Exchange/Symbol Info Cache" option
2. Via Redis CLI: Connect to Redis and run `FLUSHALL`

Sources: README.md:302-314

## Performance Optimization

| Issue | Solution |
|-------|----------|
| High CPU usage | Reduce number of monitored coins |
| Slow UI response | Check network connection between frontend and backend |
| Frequent API rate limit errors | Increase scan intervals or reduce monitored coins |
| MongoDB performance issues | Consider adding more memory to MongoDB container |

Sources: README.md:46-48

Remember that the Binance Trading Bot is a tool that requires proper configuration and monitoring. Regular maintenance and adjustments to your strategy are necessary for optimal performance.