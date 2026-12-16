<!-- source: DeepWiki mcp.deepwiki.com · repo httptoolkit/frida-interception-and-unpinning · page 6 Utilities · fetched 2026-11-16 -->

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [utilities/test-ip-connectivity.js](utilities/test-ip-connectivity.js)

</details>



This page documents the utility scripts included in the Frida Interception and Unpinning repository. These utilities provide supplementary functionality to assist with the setup and operation of the main interception and unpinning features. The utilities are designed to help users diagnose issues and streamline the configuration process when working with mobile applications.

Currently, the repository includes one primary utility: the IP Connectivity Testing script. This section will explain its purpose, functionality, and usage.

## IP Connectivity Testing Utility

The IP Connectivity Testing utility provides a way to determine which IP addresses can successfully connect to your proxy server from the target mobile device. This is particularly useful in scenarios where you have multiple potential IP addresses for your proxy server and need to determine which one works best with the target device.

### Purpose and Use Cases

This utility is designed to address a common challenge in mobile traffic interception: identifying the correct IP address to use for the proxy configuration. Since mobile devices might be on different networks or have varying routing configurations, the optimal IP address to reach your proxy server isn't always obvious.

Primary use cases include:
- Initial setup and configuration
- Automated testing environments
- Troubleshooting connectivity issues
- Cross-network testing scenarios

The utility is typically run before the main interception scripts to ensure proper connectivity configuration.

Sources: [utilities/test-ip-connectivity.js:1-11]()

### How It Works

The utility attempts to establish socket connections to each specified IP address on the target port. It works through a simple process:

```mermaid
flowchart TD
    A["Configuration
    (IP_ADDRESSES_TO_TEST & TARGET_PORT)"] --> B["Validate Config"]
    B --> C["Test Each IP Address in Parallel"]
    C --> D{"Connection
    Successful?"}
    D -->|"Yes"| E["Send 'connected' Message
    with Working IP Address"]
    D -->|"No"| F["Continue Testing Other IPs"]
    F --> G{"All Tests
    Complete?"}
    G -->|"Yes (No Success)"| H["Send 'connection-failed' Message"]
    G -->|"No"| C
```

The script returns the first successful IP address it finds, or a failure message if none of the specified addresses work.

Sources: [utilities/test-ip-connectivity.js:27-68]()

### Implementation Details

The implementation uses Frida's Socket API to test connectivity asynchronously. Key components include:

1. **Configuration Variables**:
   - `IP_ADDRESSES_TO_TEST`: An array of IP addresses to check
   - `TARGET_PORT`: The port to attempt connections on

2. **Test Function**:
   The `testAddress` function attempts to establish a socket connection and returns a boolean indicating success or failure.

3. **Parallel Testing**:
   The script tests all IP addresses in parallel, using async/await for each test.

4. **Result Handling**:
   - When a successful connection is found, a message is sent with the IP address and port
   - If all tests fail, a 'connection-failed' message is sent

```mermaid
sequenceDiagram
    participant User as "User/Controller Script"
    participant Utility as "IP Connectivity Test Utility"
    participant Socket as "Frida Socket API"
    participant Device as "Target Device Network"
    
    User->>Utility: Configure IP addresses and port
    Utility->>Utility: Validate configuration
    loop For each IP address
        Utility->>Socket: "Socket.connect({ host: ip, port })"
        Socket->>Device: Attempt connection
        Device-->>Socket: Connection result
        Socket-->>Utility: Success/failure
        
        alt Connection successful
            Utility->>User: "send({ type: 'connected', ip, port })"
            Note over Utility,User: First successful IP is reported
        else All connections failed
            Utility->>User: "send({ type: 'connection-failed' })"
        end
    end
```

Sources: [utilities/test-ip-connectivity.js:35-43](), [utilities/test-ip-connectivity.js:45-68]()

### Usage Example

To use the IP Connectivity Testing utility:

1. Modify the script to specify the IP addresses you want to test:
   ```javascript
   const IP_ADDRESSES_TO_TEST = [
       "192.168.1.100",
       "10.0.0.5",
       "172.16.0.10"
   ];
   ```

2. Set the target port to test against:
   ```javascript
   const TARGET_PORT = 8080;
   ```

3. Load and run the script with Frida before injecting your main interception scripts
4. Wait for the 'connected' message with the working IP, or 'connection-failed' if none work
5. Use the successful IP address in your main configuration

This script is particularly useful as part of a bootstrapping process where you need to determine the correct configuration parameters before injecting your main interception code.

Sources: [utilities/test-ip-connectivity.js:13-18]()

## Integration with Main System

The IP Connectivity Testing utility is designed to be used as a precursor to the main interception process. It helps establish the correct network configuration before attempting traffic interception.

```mermaid
flowchart LR
    A["Run IP Connectivity Test"] --> B{"Found
    Working IP?"}
    B -->|"Yes"| C["Configure Main System
    with Working IP"]
    B -->|"No"| D["Troubleshoot Network
    Configuration"]
    C --> E["Initialize Core Components"]
    E --> F["Start Traffic Interception"]
    
    subgraph "Pre-Setup Phase"
        A
        B
        D
    end
    
    subgraph "Main System"
        C
        E
        F
    end
```

After identifying a working IP address, you would use it to configure the proxy settings in the main configuration system ([Configuration System](#3.1)) before proceeding with the interception and unpinning operations.

Sources: [utilities/test-ip-connectivity.js:1-11]()

---

