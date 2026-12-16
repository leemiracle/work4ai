<!-- source: DeepWiki mcp.deepwiki.com · repo robertdavidgraham/masscan · page 8 Advanced Usage · fetched 2026-11-19 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [VULNINFO.md](VULNINFO.md)
- [doc/masscan.8](doc/masscan.8)
- [doc/masscan.8.markdown](doc/masscan.8.markdown)
- [src/masscan.h](src/masscan.h)

</details>



This page documents advanced features and techniques for power users of masscan. It covers performance optimization, distributed scanning, vulnerability checking, and other sophisticated features that enable masscan's full potential. For basic usage and command-line options, see [Command Line Usage](#1.1). For information about the scanning process internals, see [Scanning Process](#3).

## Performance Optimization

Masscan is designed for high-speed scanning, capable of reaching millions of packets per second. This section covers techniques to maximize scanning performance.

### Rate Control and Benchmarking

The scanning rate can be controlled with the `--rate` parameter. While the default is only 100 packets/second, masscan can theoretically reach up to 25 million packets/second with appropriate hardware and drivers.

```
# Set transmission rate to 1 million packets per second
masscan 192.168.0.0/16 -p80,443 --rate 1000000

# Benchmark maximum theoretical rate without actually sending packets
masscan 0.0.0.0/8 -p0-65535 --rate 100000000 --offline
```

Benchmarking with `--offline` is useful to test how fast masscan would operate without network limitations. This tests the CPU performance only, bypassing actual packet transmission.

Sources: [README.md:297-307](), [doc/masscan.8.markdown:215-223]()

### PF_RING for Maximum Performance

For scanning rates beyond 2 million packets/second, masscan supports the PF_RING ZC driver from ntop:

```mermaid
flowchart LR
    subgraph "Standard Configuration"
        App["masscan"] --> KernelStack["Kernel TCP/IP Stack"] --> NIC["Network Interface Card"]
    end
    
    subgraph "PF_RING Configuration"
        PFApp["masscan"] -->|"Direct Memory Access"| PFNIC["NIC with PF_RING Driver"]
    end
    
    PFApp -->|"10Gbps Interface"| Rate["Up to 25M packets/sec"]
    App -->|"1Gbps Interface"| StdRate["1-2M packets/sec"]
```

To use PF_RING:
1. Install the required components: `libpfring.so`, `pf_ring.ko`, and the Intel 10-gbps driver `ixgbe.ko`
2. Prefix your interface name with "zc:" (e.g., `zc:eth0`) to activate PF_RING mode

```
# Example using PF_RING
masscan 10.0.0.0/8 -p80 --adapter zc:eth0 --rate 10000000
```

Sources: [README.md:545-560](), [doc/masscan.8.markdown:169-170]()

### Custom TCP/IP Stack Configuration

Masscan includes its own TCP/IP stack that bypasses the operating system's stack. This prevents RST packets from the local system when scanning and enables handling millions of concurrent connections.

To prevent conflicts between masscan's stack and the OS stack, use one of these approaches:

1. **Use a different source IP** (preferred method):
```
masscan 10.0.0.0/8 -p80 --banners --source-ip 192.168.1.200
```

2. **Configure firewall rules** to block the OS from processing packets on masscan's port:

```
# Linux
iptables -A INPUT -p tcp --dport 61000 -j DROP
masscan 10.0.0.0/8 -p80 --banners --source-port 61000

# FreeBSD/older MacOS
ipfw add 1 deny tcp from any to any 40000 in
masscan 10.0.0.0/8 -p80 --banners --source-port 40000

# Newer MacOS/OpenBSD (in /etc/pf.conf)
block in proto tcp from any to any port 40000:40015
```

Sources: [README.md:105-169](), [doc/masscan.8.markdown:338-362](), [doc/masscan.8.markdown:416-436]()

### Memory and Cache Efficiency

Masscan is designed for memory efficiency, using techniques like:

1. **Ring buffers** instead of mutexes to minimize cache line bouncing
2. **Binary search** for IP range management to minimize memory usage
3. **Custom randomization** for target selection

The key parameters affecting memory usage are:

| Parameter | Impact on Memory |
| --------- | --------------- |
| `--connection-timeout` | Increases memory usage with longer timeouts when using --banners |
| `--wait` | Longer wait times require more memory to store pending results |
| `--rate` | Higher rates require more memory for packet buffers |

For very large scans, monitor memory usage and adjust these parameters as needed.

Sources: [README.md:462-488](), [doc/masscan.8.markdown:270-278]()

## Distributed Scanning

Masscan provides powerful features for distributing scans across multiple machines, allowing you to divide the workload for massive scans.

### Sharding

The `--shard` option enables you to split a scan across multiple machines. Each machine handles a portion of the targets without overlap.

```mermaid
flowchart TD
    Start["Full Internet Scan"] --> Split["Split by Sharding"]
    Split --> M1["Machine 1 (Shard 1/3)"]
    Split --> M2["Machine 2 (Shard 2/3)"]
    Split --> M3["Machine 3 (Shard 3/3)"]
    M1 --> IP1["IPs: 0.0.0.0, 3.0.0.0, 6.0.0.0, ..."]
    M2 --> IP2["IPs: 1.0.0.0, 4.0.0.0, 7.0.0.0, ..."]
    M3 --> IP3["IPs: 2.0.0.0, 5.0.0.0, 8.0.0.0, ..."]
    IP1 --> Results["Combined Results"]
    IP2 --> Results
    IP3 --> Results
```

Example of a three-way sharded scan:

```
# On Machine 1
masscan 0.0.0.0/0 -p80,443 --shard 1/3 --rate 1000000

# On Machine 2
masscan 0.0.0.0/0 -p80,443 --shard 2/3 --rate 1000000

# On Machine 3
masscan 0.0.0.0/0 -p80,443 --shard 3/3 --rate 1000000
```

Sharding uses masscan's internal randomization algorithm to ensure each shard scans different targets. The sharding option must be identical across all instances to avoid duplicate scanning.

Sources: [doc/masscan.8.markdown:179-183](), [doc/masscan.8.markdown:263-272](), [README.md:433-439]()

### Resume Functionality

The resume functionality enables you to:
1. Stop and resume scans later
2. Split scans into smaller chunks for distributed processing

```mermaid
flowchart LR
    subgraph "Resume Index Distribution"
        Parent["Coordinator System"] -->|"Assign Chunk 1"| Worker1["Worker 1: --resume-index 0 --resume-count 1000"]
        Parent -->|"Assign Chunk 2"| Worker2["Worker 2: --resume-index 1000 --resume-count 1000"]
        Parent -->|"Assign Chunk 3"| Worker3["Worker 3: --resume-index 2000 --resume-count 1000"]
        
        Worker1 -->|"Results"| Collection["Result Collection"]
        Worker2 -->|"Results"| Collection
        Worker3 -->|"Results"| Collection
    end
```

Example of splitting a scan into chunks:

```
# First chunk
masscan 0.0.0.0/0 -p0-65535 --resume-index 0 --resume-count 1000

# Second chunk
masscan 0.0.0.0/0 -p0-65535 --resume-index 1000 --resume-count 1000

# Third chunk
masscan 0.0.0.0/0 -p0-65535 --resume-index 2000 --resume-count 1000
```

This approach is ideal for distributing work across cloud instances or a cluster.

When a scan is interrupted with `Ctrl+C`, a `paused.conf` file is created. Resume the scan with:

```
masscan --resume paused.conf
```

Sources: [doc/masscan.8.markdown:192-206](), [doc/masscan.8.markdown:275-294](), [README.md:444-457]()

## Vulnerability Checking

Masscan can perform basic vulnerability checks during scanning, particularly when combined with banner grabbing.

### Enabled Vulnerability Checks

Masscan has built-in support for detecting common vulnerabilities:

```mermaid
flowchart TD
    Scan["Initial Port Scan"] --> Response["Positive Response"]
    Response --> Banner["Banner Grabbing"]
    Banner --> VulnCheck["Vulnerability Checks"]
    
    VulnCheck --> Heartbleed["Heartbleed Detection (--heartbleed)"]
    VulnCheck --> Ticketbleed["Ticketbleed Detection (--ticketbleed)"]
    VulnCheck --> Poodle["POODLE SSLv3 (--vuln poodle)"]
    VulnCheck --> Custom["Custom Script Checks (--script)"]
    
    Heartbleed --> Report["Vulnerability Report"]
    Ticketbleed --> Report
    Poodle --> Report
    Custom --> Report
```

Available vulnerability checks:

| Vulnerability | Command-line Option | Description |
|---------------|---------------------|-------------|
| Heartbleed    | `--heartbleed`      | SSL/TLS vulnerability allowing memory access |
| Ticketbleed   | `--ticketbleed`     | Vulnerability in F5 BIG-IP TLS implementation |
| POODLE        | `--vuln poodle`     | SSL v3 protocol vulnerability |
| Custom        | `--script NAME`     | User-defined Lua-based vulnerability checks |

To enable these checks, you must use them in conjunction with `--banners`:

```
# Scan for Heartbleed vulnerability
masscan 10.0.0.0/8 -p443 --banners --heartbleed
```

Sources: [src/masscan.h:196-208](), [README.md:171-172]()

### Banner Collection Configuration

For vulnerability scanning, configuring banner collection properly is essential:

```
# Extended connection timeout for thorough SSL certificate scanning
masscan 10.0.0.0/8 -p443 --banners --connection-timeout 60

# Capture HTML content (default only captures title)
masscan 10.0.0.0/8 -p80 --banners --capture html

# Capture SSL certificates
masscan 10.0.0.0/8 -p443 --banners --capture cert
```

You can control what data to capture from banners using the `--capture` and `--nocapture` options:

| Content Type | Option | Description |
|--------------|--------|-------------|
| HTML         | `--capture html` | Full HTML documents (not just titles) |
| Certificates | `--capture cert` | Full SSL certificates |
| Server Names | `--capture servername` | SSL SNI server names |
| Heartbleed   | `--capture heartbleed` | Heartbleed vulnerability data |

The `--hello-file` option lets you customize what data masscan sends when establishing connections:

```
# Send custom SSL hello sequence on port 443
masscan 10.0.0.0/8 -p443 --banners --hello-file[443] custom-ssl-hello.bin
```

Sources: [doc/masscan.8.markdown:279-294](), [src/masscan.h:194-208]()

## Advanced Output and Reporting

Masscan offers sophisticated output options for managing scan results in large-scale operations.

### Output File Rotation

For long-running scans, masscan can automatically rotate output files based on time or size:

```
# Rotate output files every hour
masscan 0.0.0.0/0 -p80 --rotate hourly --rotate-dir /var/log/masscan

# Rotate output when file exceeds 1GB
masscan 0.0.0.0/0 -p80 --rotate-size 1G --rotate-dir /var/log/masscan

# Rotate daily at midnight with timezone adjustment (+5 hours)
masscan 0.0.0.0/0 -p80 --rotate daily --rotate-offset 5hours --rotate-dir /var/log/masscan
```

File rotation creates new files with timestamps, helping manage data from continuous scanning operations.

Sources: [doc/masscan.8.markdown:185-200](), [src/masscan.h:347-368]()

### Binary Output and Reprocessing

For very large scans, the binary output format (`-oB`) produces much smaller files:

```
# Save results in binary format
masscan 0.0.0.0/8 -p1-65535 -oB scan-results.bin

# Later, convert binary results to XML
masscan --readscan scan-results.bin -oX scan-results.xml

# Or convert to JSON
masscan --readscan scan-results.bin -oJ scan-results.json
```

The binary format is particularly useful for:
- Minimizing disk usage during large scans
- Post-processing results in different formats
- Merging results from distributed scans

Sources: [README.md:241-252](), [doc/masscan.8.markdown:144-159](), [doc/masscan.8.markdown:264-269]()

### Redis Integration

Masscan can send results directly to a Redis database server:

```
# Send results to Redis
masscan 10.0.0.0/8 -p1-1024 --redis 10.0.0.1:6379
```

To configure Redis with authentication:

```
# Redis with password
masscan 10.0.0.0/8 -p1-1024 --redis 10.0.0.1:6379 --redis-password mypassword
```

This feature is particularly useful for distributed scanning environments where multiple scanners need to aggregate results to a central location.

Sources: [src/masscan.h:458-462]()

## HTTP Customization

Masscan offers extensive customization options for HTTP banner grabbing.

### HTTP Header Manipulation

You can modify HTTP requests sent by masscan during banner grabbing:

```
# Change User-Agent
masscan 10.0.0.0/8 -p80 --banners --http-user-agent "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"

# Change request method
masscan 10.0.0.0/8 -p80 --banners --http-method "HEAD"

# Change requested URL
masscan 10.0.0.0/8 -p80 --banners --http-url "/api/status"

# Add custom header field
masscan 10.0.0.0/8 -p80 --banners --http-field "Accept: application/json"

# Add cookie
masscan 10.0.0.0/8 -p80 --banners --http-cookie "sessionid=1234567890"
```

These options are useful for:
- Evading detection as a scanner
- Testing specific web application endpoints
- Accessing restricted content
- Emulating specific clients or browsers

Sources: [doc/masscan.8.markdown:129-151](), [src/masscan.h:398-444]()

### HTTP POST Requests

You can configure masscan to send POST requests with a payload:

```
# Send POST request with form data
masscan 10.0.0.0/8 -p80 --banners \
    --http-method "POST" \
    --http-url "/login" \
    --http-field "Content-Type: application/x-www-form-urlencoded" \
    --http-payload "username=admin&password=test"
```

The `--http-payload` option automatically adds the correct Content-Length header based on the payload size.

Sources: [doc/masscan.8.markdown:146-151](), [src/masscan.h:420-422]()

## Advanced Script Integration

Masscan supports scripting for custom protocol parsing and vulnerability checking.

```mermaid
flowchart TD
    Scanner["masscan Core Scanner"] --> Banner["Banner Collection"]
    Banner --> ScriptEngine["Lua Script Engine (--script)"]
    ScriptEngine --> CustomProto["Custom Protocol Parsing"]
    ScriptEngine --> CustomVuln["Custom Vulnerability Detection"]
    ScriptEngine --> CustomOutput["Custom Result Processing"]
    
    CustomProto --> Results["Scan Results"]
    CustomVuln --> Results
    CustomOutput --> Results
```

To use a custom script:

```
# Run with a custom script
masscan 10.0.0.0/8 -p22,80,443 --banners --script custom-checks.lua
```

The scripting capability enables:
- Custom protocol parsing beyond masscan's built-in protocols
- Complex vulnerability analysis
- Custom output formatting and processing

Sources: [src/masscan.h:479-486]()

## Conclusion

Masscan's advanced features make it a powerful tool for large-scale network reconnaissance and vulnerability assessment. By leveraging features like distributed scanning, performance optimization, and custom protocol handling, you can perform comprehensive scans efficiently.

For specific guidance on performance optimization techniques, see [Performance Optimization](#8.1). For more details on distributed scanning approaches, see [Distributed Scanning](#8.2). For comprehensive information on vulnerability checking capabilities, see [Vulnerability Checking](#8.3).

---

