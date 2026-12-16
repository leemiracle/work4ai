<!-- source: DeepWiki mcp.deepwiki.com · repo pr0v3rbs/FirmAE · page 9 Troubleshooting · fetched 2026-11-16 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [debug.py](debug.py)
- [scripts/test_emulation.sh](scripts/test_emulation.sh)

</details>



This page provides guidance on diagnosing and resolving common issues that may arise when using FirmAE. It covers debugging emulated firmware, addressing network connectivity problems, and resolving extraction failures. For information about installation issues, see [Installation and Setup](#2), and for advanced debugging techniques, refer to [Debugging Tools and Techniques](#6).

## FirmAE Debugging Tools

FirmAE provides several built-in tools to help you diagnose issues with firmware emulation and extraction.

### Using the FirmAE Debugger

The FirmAE Debugger (`debug.py`) is a comprehensive tool that provides multiple options for troubleshooting emulated firmware.

```mermaid
flowchart TD
    subgraph "FirmAE Debugger Interface"
        A["debug.py [iid]"] --> B["Menu Options"]
        B --> C1["1. Connect to socat"]
        B --> C2["2. Connect to shell"]
        B --> C3["3. tcpdump"]
        B --> C4["4. run gdbserver"]
        B --> C5["5. file transfer"]
        
        C1 --> D1["Serial console access via UNIX socket"]
        C2 --> D2["Shell access via telnet"]
        C3 --> D3["Network traffic monitoring"]
        C4 --> D4["Process debugging with GDB"]
        C5 --> D5["Transfer files to emulated firmware"]
    end
```

To use the debugger:

1. Find the image ID (iid) of your emulated firmware (typically located in the scratch directory)
2. Run the debugger with the image ID: `./debug.py [iid]`
3. Select from the available debugging options in the menu

Example usage:
```
$ ./debug.py 1
[*] firmware - netgear_r7000
[*] IP - 192.168.0.1
[*] connecting to netcat (192.168.0.1:31337)
[+] netcat connected

------------------------------
|       FirmAE Debugger      |
------------------------------
1. connect to socat
2. connect to shell
3. tcpdump
4. run gdbserver
5. file transfer
6. exit
> 
```

Sources: [debug.py:1-171]()

### Debugging Functions

The following table outlines the key debugging functions available through the FirmAE Debugger:

| Feature | Description | Use Case |
|---------|-------------|----------|
| Socat Connection | Connects to the serial console via UNIX socket | Accessing boot logs, diagnosing boot failures |
| Shell Access | Interactive shell via telnet | Exploring filesystem, checking configurations, running commands |
| tcpdump | Network traffic capture | Monitoring network communication, diagnosing connection issues |
| GDB Server | Remote debugging with GDB | Debugging crashes, analyzing process behavior |
| File Transfer | Copy files to emulated firmware | Testing exploits, adding diagnostic tools |

Sources: [debug.py:65-96](), [debug.py:98-101]()

## Common Emulation Issues

### Firmware Boot Failures

If the firmware fails to boot properly, try the following steps:

```mermaid
flowchart TD
    A["Firmware Boot Failure"] --> B{"Check emulation log"}
    B -->|"Kernel panic"| C["Check kernel extraction and architecture"]
    B -->|"File system errors"| D["Check file system extraction"]
    B -->|"Init process failure"| E["Use socat to view console output"]
    
    C --> F["Re-run extraction with correct architecture flags"]
    D --> G["Check if filesystem was correctly extracted and mounted"]
    E --> H["Debug init scripts with shell access"]
    
    F --> I["Re-run emulation"]
    G --> I
    H --> I
```

1. Check emulation logs in `scratch/[iid]/emulation.log`
2. Connect to the console using the debugger's socat option to view boot messages
3. Verify that the correct architecture was detected during extraction
4. Check if filesystem mounting was successful

Sources: [scripts/test_emulation.sh:25-25]()

### Network Configuration Problems

Network issues are among the most common problems when emulating firmware. The test_emulation.sh script performs basic network connectivity checks, but additional troubleshooting may be needed.

```mermaid
flowchart TD
    A["Network Connectivity Problem"] --> B{"Check ping results"}
    B -->|"Ping successful"| C["Web service issue"]
    B -->|"Ping failed"| D["IP configuration issue"]
    
    C --> E["Check web server process with shell access"]
    D --> F["Check IP configuration in scratch/[iid]/"]
    
    F --> G{"DHCP enabled?"}
    G -->|"Yes"| H["Check DHCP client process"]
    G -->|"No"| I["Verify static IP configuration"]
    
    E --> J["Restart web service manually"]
    H --> K["Fix DHCP configuration"]
    I --> L["Update IP settings"]
    
    J --> M["Retest connectivity"]
    K --> M
    L --> M
```

To diagnose network issues:

1. Check if ping test was successful (`cat scratch/[iid]/ping`)
2. Verify the IP address assigned to the firmware (`cat scratch/[iid]/ip`)
3. Use tcpdump to monitor network traffic:
   ```
   # In the debugger menu, select option 3
   > 3
   sudo tcpdump -i tap[iid] tcp port 80
   ```
4. Connect to the shell and check network configuration:
   ```
   # In the debugger menu, select option 2
   > 2
   /firmadyne/busybox ifconfig
   ```

Sources: [scripts/test_emulation.sh:32-54](), [debug.py:82-84]()

## Debugging Processes with GDB

For crashes or service failures, you can attach GDB to processes running in the emulated firmware:

1. Connect to the shell and identify the process ID:
   ```
   # In the debugger menu, select option 2
   > 2
   ps
   ```

2. Start GDB server on the target process:
   ```
   # In the debugger menu, select option 4
   > 4
   [+] target pid : 123
   ```

3. On your host system, connect to the GDB server:
   ```
   gdb-multiarch
   (gdb) target remote 192.168.0.1:1337
   ```

Sources: [debug.py:98-101]()

## Troubleshooting the Emulation Environment

The following diagram shows the components involved in FirmAE's emulation environment and the typical troubleshooting points:

```mermaid
graph TD
    subgraph "Host System"
        tap["TAP Interface (tap{iid})"]
        bridge["Network Bridge (bridge{iid})"]
        qemu["QEMU Process"]
        scratch["Scratch Directory (scratch/{iid}/)"]
    end
    
    subgraph "Emulated System"
        kernel["Kernel"]
        fs["Filesystem"]
        init["Init Process"]
        network["Network Configuration"]
        services["System Services"]
    end
    
    kernel -->|"Boot failure"| qemu
    fs -->|"Mount errors"| kernel
    init -->|"Init failure"| fs
    network -->|"Network issues"| init
    services -->|"Service errors"| network
    
    qemu -->|"QEMU logs"| scratch
    tap -->|"Network traffic"| bridge
    bridge -->|"Connection to emulated system"| qemu
    
    subgraph "Debugging Tools"
        debug["debug.py"]
        test["test_emulation.sh"]
        socat["socat"]
        gdb["gdbserver"]
    end
    
    debug -->|"Debug interface"| qemu
    test -->|"Connectivity testing"| tap
    socat -->|"Console access"| qemu
    gdb -->|"Process debugging"| services
```

Sources: [scripts/test_emulation.sh:1-60](), [debug.py:1-171]()

## Common Issues and Solutions

### Issue: Emulation Fails to Start

Possible causes and solutions:

1. **QEMU crash**
   - Check the emulation log: `cat scratch/[iid]/emulation.log`
   - Verify the architecture was correctly identified during extraction
   - Try with different QEMU parameters (modify the run script for your architecture)

2. **Resource constraints**
   - Increase available memory or CPU resources
   - Close other resource-intensive applications

Sources: [scripts/test_emulation.sh:24-26]()

### Issue: No Network Connectivity

Possible causes and solutions:

1. **TAP interface issues**
   - Check if TAP interface exists: `ip link show tap[iid]`
   - Recreate the TAP interface: `sudo ip tuntap add dev tap[iid] mode tap user $USER`

2. **Bridge configuration problems**
   - Verify bridge exists: `ip link show bridge[iid]`
   - Check if the TAP interface is connected to the bridge

3. **IP address conflicts**
   - Make sure the IP address assigned to the emulated firmware doesn't conflict with your host network

Sources: [scripts/test_emulation.sh:32-54]()

### Issue: Web Interface Not Accessible

Possible causes and solutions:

1. **Web server not started**
   - Check if web server process is running (use debugger shell)
   - Manually start the web server if needed

2. **Firewall blocking connections**
   - Check if the firmware has a firewall enabled
   - Configure iptables in the emulated firmware

3. **Wrong IP address**
   - Verify the correct IP address: `cat scratch/[iid]/ip`
   - Try accessing the web interface on all IP addresses assigned to the firmware

Sources: [scripts/test_emulation.sh:43-54]()

### Issue: Shell Access Not Working

Possible causes and solutions:

1. **Telnet initialization failure**
   - Check if initialization commands completed successfully
   - Manually run the initialization commands in debug.py

2. **Netcat connection issues**
   - Verify netcat is running in the emulated firmware
   - Check for connection errors in the debugger

Sources: [debug.py:56-63](), [debug.py:71-77]()

## Resolving Docker-related Issues

Since FirmAE uses Docker for containment, some issues may be related to the Docker environment:

1. **Docker permission problems**
   - Run with sudo or add your user to the docker group
   - Check if the Docker daemon is running

2. **Container resource limitations**
   - Increase memory/CPU limits for the container
   - Check Docker resource usage with `docker stats`

3. **Volume mounting issues**
   - Verify that volumes are correctly mounted
   - Check permissions on mounted directories

## Advanced Debugging Techniques

For complex issues, consider these advanced debugging techniques:

1. **File transfer for custom tools**
   - Use the file transfer option in the debugger to transfer diagnostic tools
   - Example:
     ```
     # In the debugger menu, select option 5
     > 5
     [+] target file path : ./my_diagnostic_tool
     ```

2. **Modifying firmware files**
   - Mount the firmware image and modify files directly
   - Add debugging statements to initialization scripts

3. **Custom QEMU options**
   - Modify the run script to add additional QEMU parameters
   - Enable additional debugging features in QEMU

Sources: [debug.py:86-96]()

## Troubleshooting Checklist

When encountering issues with FirmAE, follow this general troubleshooting checklist:

1. Check extraction logs for errors
2. Verify the detected architecture is correct
3. Review emulation logs for kernel or system errors
4. Check network configuration and connectivity
5. Use the debugger to access the shell and examine the system state
6. Monitor network traffic with tcpdump
7. If services are crashing, use GDB to debug the process
8. Verify Docker settings and resource allocations

By following these troubleshooting steps, you should be able to diagnose and resolve most issues encountered when using FirmAE for firmware emulation and analysis.