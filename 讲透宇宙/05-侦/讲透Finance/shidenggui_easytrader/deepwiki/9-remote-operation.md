<!-- source: DeepWiki mcp.deepwiki.com · repo shidenggui/easytrader · page 9 Remote Operation · fetched 2026-11-12 -->

# Remote Operation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/install.md](docs/install.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This page documents how to configure and use easytrader in a remote operation mode, allowing you to deploy trading strategies on cloud servers or other remote machines while controlling them from another location.

## Overview

The remote operation feature of easytrader enables you to separate the physical location of trading client software from where trading strategies are executed. This separation is particularly useful for:

- Deploying trading systems on cloud servers with stable internet connections
- Running trading operations 24/7 without requiring local hardware
- Accessing Chinese trading software from outside mainland China
- Managing multiple trading instances from a central location

## Remote Architecture

The remote operation architecture in easytrader follows a client-server model where the trading client applications run on a remote server, while control commands can be issued from anywhere.

```mermaid
graph TB
    subgraph "Remote Server"
        TradingClients["Trading Clients<br>(同花顺/银河/华泰等)"]
        EasytraderServer["easytrader Server<br>Component"]
        VNCServer["VNC Server<br>(TightVNC)"]
    end
    
    subgraph "Local Machine"
        EasytraderClient["easytrader Client<br>Component"]
        VNCClient["VNC Client<br>(TightVNC)"]
        UserInterface["User Scripts/<br>Applications"]
    end
    
    UserInterface --> EasytraderClient
    EasytraderClient --> |"API Calls"| EasytraderServer
    EasytraderServer --> |"Controls"| TradingClients
    VNCClient --> |"Visual Monitoring<br>(when needed)"| VNCServer
    VNCServer --> |"Screen Content"| TradingClients
```

Sources: README.md, docs/install.md

## Setup Guide

### Server-Side Configuration

To set up the remote server that will run the trading clients:

1. Install easytrader on the server
2. Install and configure the necessary trading client software (同花顺, 银河, etc.)
3. Configure the trading clients according to the [Installation and Setup](#2) guidelines
4. Set up TightVNC server as recommended for cloud deployments

```mermaid
flowchart TD
    A["Install easytrader<br>pip install easytrader"] --> B["Install Trading Clients<br>(同花顺/银河/华泰等)"]
    B --> C["Configure Trading Clients<br>- No timeout<br>- Empty default values"]
    C --> D["Install TightVNC Server<br>instead of built-in remote desktop"]
    D --> E["Start Remote Server<br>Component"]
```

Sources: docs/install.md

### Client-Side Configuration

On your local machine from which you'll control the remote trading:

1. Install easytrader client component
2. Configure connection parameters to the remote server
3. Establish secure communication channels (SSH tunneling recommended)

## Remote Service Mode

The easytrader remote service mode allows you to expose trading functionality through a network interface, enabling remote control of trading operations.

### Communication Protocol

The remote service uses a simple HTTP-based protocol for communication between client and server components, with commands and responses exchanged in JSON format.

### Security Considerations

When operating trading systems remotely, implement these security measures:

- Use SSH tunneling or VPN to secure connections to your remote server
- Implement strong authentication for both VNC and easytrader remote access
- Regularly update all components, including trading clients and easytrader
- Set up monitoring to detect unauthorized access attempts

## Cloud Deployment Recommendations

When deploying easytrader on cloud servers, consider these specific recommendations:

| Component | Recommendation | Reason |
|-----------|---------------|--------|
| Remote Desktop | Use TightVNC instead of built-in solutions | More reliable with trading client software |
| Trading Client UI | Must be fully visible, not minimized | Many clients require visible UI elements for automation |
| Network | Stable, low-latency connection | Critical for time-sensitive operations |
| Memory | Allocate sufficient RAM | Trading clients can be resource-intensive |
| Backup | Implement regular state backups | Protect against system failures |

Sources: docs/install.md

## Integration with easytrader Components

The remote operation functionality integrates with the core components of easytrader, allowing remote control of client traders, web traders, and strategy followers.

```mermaid
graph TD
    subgraph "easytrader System"
        API["easytrader.api"]
        RemoteOp["Remote Operation<br>Component"]
        ClientTraders["Client Traders<br>(同花顺/银河/华泰等)"]
        WebTraders["Web Traders<br>(雪球等)"]
        Followers["Strategy Followers<br>(JoinQuant/RiceQuant等)"]
    end
    
    subgraph "Remote Server"
        RemoteClientTraders["Remote Client Traders"]
        RemoteWebTraders["Remote Web Traders"]
        RemoteFollowers["Remote Strategy Followers"]
    end
    
    API --> RemoteOp
    RemoteOp --> |"Controls"| RemoteClientTraders
    RemoteOp --> |"Controls"| RemoteWebTraders
    RemoteOp --> |"Controls"| RemoteFollowers
    
    ClientTraders --> |"Local Execution"| API
    WebTraders --> |"Local Execution"| API
    Followers --> |"Local Execution"| API
```

Sources: README.md

## Troubleshooting Remote Operation

Common issues when operating easytrader remotely:

1. **Connection failures**: Ensure proper network configuration and firewall settings
2. **Authentication issues**: Verify credentials and authentication configuration
3. **Trading client problems**: Make sure GUI is visible and not locked or in screensaver mode
4. **Performance degradation**: Check server resources and network latency

## Best Practices

For optimal remote operation experience:

1. Use a dedicated server with stable power and internet connection
2. Implement monitoring to detect and alert on trading client crashes
3. Create automated recovery procedures for common failure scenarios
4. Maintain regular backups of configuration and trading state
5. Test your remote setup thoroughly before deploying real trading strategies

Sources: README.md, docs/install.md

## Conclusion

Remote operation enables easytrader to be deployed on cloud servers or remote machines, providing greater flexibility and reliability for automated trading strategies. By following the recommended setup procedures and best practices, you can create a robust remote trading system that operates continuously with minimal manual intervention.

For broker-specific implementations and configuration details, refer to the [Broker-Specific Implementations](#4.2) page.

---

