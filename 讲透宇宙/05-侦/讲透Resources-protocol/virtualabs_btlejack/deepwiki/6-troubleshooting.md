<!-- source: DeepWiki mcp.deepwiki.com · repo virtualabs/btlejack · page 6 Troubleshooting · fetched 2026-11-16 -->

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.rst](README.rst)
- [btlejack/version.py](btlejack/version.py)

</details>



This page provides solutions to common issues encountered when using BTLEjack. For information about installation and setup, see [Installation and Setup](#2). For specific functionality problems related to sniffing, jamming, or hijacking, see [Core Functionality](#3).

## Common Installation Issues

### Python-related Issues

| Issue | Solution |
|-------|----------|
| Permission errors during installation | Use `sudo` with pip: `sudo pip3 install btlejack` |
| Dependency conflicts | Create a virtual environment or use `pip3 install --user btlejack` |
| Python version incompatibility | Ensure you're using Python 3.x; BTLEjack does not support Python 2.x |

### Firmware Installation Issues

| Issue | Solution |
|-------|----------|
| Micro:Bit device not detected | Ensure the mount point contains "MICROBIT" in its name |
| Firmware installation fails | Check if the Micro:Bit is write-protected or try a different USB cable |
| Multiple devices not updating | Install firmware one device at a time with `btlejack -i` |

Sources: [README.rst:19-39]()

## Hardware Detection Issues

### Micro:Bit Not Being Detected

If your Micro:Bit devices are not being detected by BTLEjack:

1. Check serial connections with `ls /dev/tty*` (Linux/Mac) or Device Manager (Windows)
2. Ensure you have the correct permissions to access serial ports
3. Try unplugging and reconnecting the device
4. On some systems, adding your user to the `dialout` group may be necessary: `sudo usermod -a -G dialout $USER`

### Manual Device Specification

If automatic detection fails, specify devices manually using the `-d` option:

```
btlejack -d /dev/ttyACM0 -d /dev/ttyACM1 -s
```

### Raspberry Pi Specific Issues

If using BTLEjack on a Raspberry Pi that has virtual ethernet over USB enabled (RNDIS), you need to disable this feature as it interferes with the sniffers' USB connections:

1. Remove `dtoverlay=dwc2` from `/boot/config.txt`
2. Remove `modules-load=dwc2,g_ether` from `/boot/cmdline.txt`
3. Reboot: `sudo reboot`

Sources: [README.rst:316-318]()

## Connection Workflow Issues

```mermaid
flowchart TD
    Start["Start BTLEjack"] --> Problem{Problem Type}
    
    Problem -->|"No Connection Found"| ScanIssue["Connection Scanning Issues"]
    Problem -->|"Parameter Recovery Fails"| RecoveryIssue["Parameter Recovery Issues"]
    Problem -->|"Hijacking Fails"| HijackIssue["Hijacking Issues"]
    Problem -->|"Device Communication Fails"| CommIssue["Communication Issues"]
    
    ScanIssue --> CheckHW["Check Hardware Setup"]
    CheckHW --> NumDevices{"Enough devices?"}
    NumDevices -->|"No"| AddDevices["Add more Micro:Bits\n(3 recommended)"]
    NumDevices -->|"Yes"| SignalCheck["Check signal strength\n(should be > -70 dBm)"]
    
    RecoveryIssue --> TimeoutIssue["Adjust timeout with -n option"]
    RecoveryIssue --> CacheIssue["Flush connection cache with -z"]
    
    HijackIssue --> TimingIssue["May be timing-sensitive\n(especially with BLE 5)"]
    HijackIssue --> ManualParams["Try providing known parameters\n(-m for channel map, -p for hop interval)"]
    
    CommIssue --> VersionCheck["Check firmware/client version compatibility"]
    CommIssue --> ReInstall["Reinstall firmware with btlejack -i"]
```

Sources: [README.rst:13-15](), [README.rst:287-299](), [README.rst:371-388]()

## Sniffing Issues

### Connection Not Found

If BTLEjack cannot find any connections:

1. **Hardware setup**: Ensure you have enough Micro:Bits connected (three is recommended)
2. **Signal strength**: Make sure the BLE devices are within range (signal strength should be better than -70 dBm)
3. **Physical obstacles**: Remove physical barriers between your sniffing setup and target devices

### Parameter Recovery Failures

If BTLEjack finds a connection but fails to recover parameters:

1. **Timeout adjustment**: Use the `-n` option to control channel map recovery timeout
2. **Connection cache issues**: Try flushing the connection cache with `btlejack -z`
3. **Manual parameters**: If you know some parameters (like channel map), provide them with `-m` option

Sources: [README.rst:70-112](), [CHANGELOG.md:8-10]()

## Component Interaction Issues

```mermaid
sequenceDiagram
    participant "User" as U
    participant "BTLEjack CLI" as CLI
    participant "Interface" as I
    participant "Micro:Bit" as MB
    participant "Target BLE Device" as TD
    
    Note over U,TD: Common Failure Points
    
    U->>CLI: btlejack command
    
    CLI->>I: Initialize interface
    Note right of I: Failure Point 1: Interface initialization error
    
    I->>MB: Connect to hardware
    Note right of MB: Failure Point 2: Hardware connection error
    
    MB->>TD: Scan/Sniff BLE traffic
    Note right of TD: Failure Point 3: Radio communication error
    
    TD-->>MB: BLE packets
    Note right of MB: Failure Point 4: Packet capture error
    
    MB-->>I: Decode and forward
    Note right of I: Failure Point 5: Packet processing error
    
    I-->>CLI: Display/Process results
    Note right of CLI: Failure Point 6: Output formatting error
    
    CLI-->>U: Results
```

Sources: [README.rst:19-39]()

## Version Compatibility Issues

If you encounter unexpected behavior or errors, version incompatibility between the client software and firmware might be the cause.

### Check Current Versions

```
$ btlejack -i
```

This command not only installs firmware but also reports the current version information.

### Client-Firmware Compatibility

BTLEjack requires that both client and firmware versions match. If there's a mismatch, you'll see a warning during execution.

The current version is stored in [btlejack/version.py:16-17]():
```
VERSION = '2.1'
RELEASE = '2'
```

### Updating BTLEjack

To update BTLEjack and its firmware:

1. Update the Python package: `sudo pip3 install -U btlejack`
2. Reinstall firmware on all devices: `btlejack -i`

Sources: [btlejack/version.py:1-17]()

## Connection Cache Issues

BTLEjack stores connection parameters in a cache to improve performance, but this can sometimes cause problems.

### When to Flush the Cache

Flush the connection cache if:
- You're trying to connect to a previously seen access address but with different parameters
- You're experiencing unexpected behavior when following a connection
- You want to start with a clean state for troubleshooting

### How to Flush the Cache

```
$ btlejack -z
```

Sources: [README.rst:287-299]()

## BLE 5 Specific Issues

### PHY Limitations

BTLEjack only supports the 1Mbps Uncoded PHY for BLE 5 connections. If you're trying to sniff connections using other PHYs (2M or Coded), it will not work.

### Channel Selection Algorithm 2 (CSA #2) Limitations

The current implementation does not support channel map updates for CSA #2.

### Sniffing BLE 5 Connections

If you're having trouble sniffing a BLE 5 connection:

1. Make sure to use the `-5` flag to indicate it's a BLE 5 connection
2. Try both CSA #1 and CSA #2 approaches (there's no automatic detection for existing connections)
3. Be patient during PRNG counter recovery

### Hijacking BLE 5 Connections

Hijacking BLE 5 connections may fail due to timing constraints, especially with devices that use zero latency. This is a known limitation.

Sources: [README.rst:320-388]()

## PCAP Export and Wireshark Issues

### Live Packet Analysis

If you're having issues with real-time Wireshark analysis:

1. Create a FIFO pipe: `mkfifo /tmp/blepipe`
2. Start BTLEjack with the FIFO: `btlejack -c any -w /tmp/blepipe`
3. Open Wireshark and select the FIFO as the capture source

### PCAP Format Compatibility

If your PCAP files can't be opened or analyzed properly:

1. Try different DLT formats with the `-x` option:
   - `ll_phdr` (recommended for encrypted connections)
   - `nordic` (compatible with Nordic's sniffer)
   - `pcap` (default)

### Crackle Integration for Encrypted Connections

For issues with encrypted connection analysis:
1. Export using the `ll_phdr` format: `btlejack -f 0xac56bc12 -x ll_phdr -o capture.pcap`
2. Try different cracking strategies with crackle: `crackle -i capture.pcap -s 1`

Sources: [README.rst:260-285](), [README.rst:300-315]()

## Debugging Process for BTLEjack

```mermaid
graph TD
    Start["Start Debugging"] --> FirmwareCheck["Check Firmware/Client Version"]
    FirmwareCheck --> HWCheck["Verify Hardware Setup"]
    HWCheck --> ConnectionTest["Test Basic Connection"]
    ConnectionTest --> Problem{Problem Type}
    
    Problem -->|"Sniffing Issues"| SniffDebug["Debug Sniffing"]
    Problem -->|"Jamming Issues"| JamDebug["Debug Jamming"]
    Problem -->|"Hijacking Issues"| HijackDebug["Debug Hijacking"]
    
    SniffDebug --> CheckDevices["Ensure Multiple Devices (3 recommended)"]
    SniffDebug --> CheckSignal["Check Signal Strength"]
    SniffDebug --> FlushCache["Flush Connection Cache"]
    
    JamDebug --> VerifySync["Verify Connection Synchronization"]
    JamDebug --> CheckParams["Check Connection Parameters"]
    
    HijackDebug --> TimingCheck["Check for Timing Constraints"]
    HijackDebug --> BLE5Check["Check if BLE 5 (limitations apply)"]
    
    CheckDevices & CheckSignal & FlushCache & VerifySync & CheckParams & TimingCheck & BLE5Check --> Advanced{Advanced Issue?}
    
    Advanced -->|"Yes"| DiagMode["Enable Diagnostic Output"]
    Advanced -->|"No"| SolutionFound["Apply Solution"]
    
    DiagMode --> FileIssue["File GitHub Issue with Diagnostics"]
```

Sources: [README.rst:13-15](), [README.rst:287-299](), [README.rst:371-388]()

---

