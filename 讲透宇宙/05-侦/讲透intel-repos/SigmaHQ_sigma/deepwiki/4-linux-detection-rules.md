<!-- source: DeepWiki mcp.deepwiki.com · repo SigmaHQ/sigma · page 4 Linux Detection Rules · fetched 2026-11-19 -->

# Linux Detection Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules/linux/auditd/lnx_auditd_system_info_discovery2.yml](rules/linux/auditd/lnx_auditd_system_info_discovery2.yml)

</details>



## Purpose and Scope

This document provides an overview of Linux-specific detection rules within the Sigma project. These rules are designed to identify potentially malicious or suspicious activities on Linux systems by analyzing various log sources. For information about Windows-specific detection techniques, see [Windows Detection Rules](#3).

## Linux Rule Structure and Format

Linux detection rules follow the standard Sigma rule format but are specifically tailored for Linux environments and log sources. Each rule consists of metadata, detection logic, and additional contextual information.

```mermaid
graph TD
    A["Linux Detection Rule"] --> B["rule_metadata"]
    A --> C["logsource_definition"]
    A --> D["detection_logic"]
    A --> E["falsepositives_and_level"]
    
    B --> B1["title: System Information Discovery"]
    B --> B2["id: 1f358e2e-cb63-43c3-b575-dfb072a6814f"]
    B --> B3["tags: attack.discovery, attack.t1082"]
    
    C --> C1["product: linux"]
    C --> C2["service: auditd/syslog/auth"]
    
    D --> D1["selection: type, name, etc."]
    D --> D2["condition: selection logic"]
    
    E --> E1["falsepositives: known legitimate cases"]
    E --> E2["level: informational/low/medium/high/critical"]
```

Sources: [rules/linux/auditd/lnx_auditd_system_info_discovery2.yml:1-35]()

Example of a typical Linux detection rule structure:

```yaml
title: System and Hardware Information Discovery
id: 1f358e2e-cb63-43c3-b575-dfb072a6814f
status: stable
description: Detects system information discovery commands
logsource:
    product: linux
    service: auditd
detection:
    selection:
        type: 'PATH'
        name:
            - '/proc/version'
            - '/etc/*version'
            - '/etc/*release'
    condition: selection
falsepositives:
    - Legitimate administration activities
level: informational
```

Sources: [rules/linux/auditd/lnx_auditd_system_info_discovery2.yml:1-35]()

## Linux Log Sources

Linux detection rules in Sigma leverage various log sources to detect suspicious activities. The primary log sources include:

| Log Source | Description | Common Use Cases |
|------------|-------------|------------------|
| auditd | Linux Audit daemon logs | File access, system calls, command execution |
| syslog | System logging facility | Service activities, system messages |
| auth.log/secure | Authentication logs | Login attempts, privilege escalation |
| journald | Systemd journal | System and service logs on systemd-based distributions |
| bash_history | Command history | Historical command execution |

```mermaid
graph TD
    A["Linux Log Sources"] --> B["auditd"]
    A --> C["syslog"]
    A --> D["auth_log"]
    
    B --> B1["file_access_monitoring"]
    B --> B2["command_execution"]
    B --> B3["system_call_monitoring"]
    
    C --> C1["service_activities"]
    C --> C2["system_messages"]
    
    D --> D1["authentication_events"]
    D --> D2["sudo_usage"]
    D --> D3["account_modifications"]
    
    B1 --> E1["PATH type records"]
    B2 --> E2["EXECVE type records"]
    B3 --> E3["SYSCALL type records"]
```

Sources: [rules/linux/auditd/lnx_auditd_system_info_discovery2.yml:16-18]()

## Linux Detection Techniques

### File and Directory Access Monitoring

A common technique in Linux detection rules is monitoring access to sensitive files and directories. This allows for detection of activities like system information discovery, credential access, and configuration tampering.

Example from the repository:

```yaml
detection:
    selection:
        type: 'PATH'
        name:
            - '/sys/class/dmi/id/bios_version'
            - '/sys/class/dmi/id/product_name'
            - '/proc/scsi/scsi'
            - '/proc/version'
            - '/etc/*version'
            - '/etc/*release'
    condition: selection
```

Sources: [rules/linux/auditd/lnx_auditd_system_info_discovery2.yml:19-32]()

This rule detects attempts to access files commonly used for system information discovery, which may indicate reconnaissance activities.

### Command Execution Monitoring

Linux rules can detect suspicious command execution patterns by monitoring:
- Command line arguments
- Executed binaries
- Process creation chains
- Shell usage patterns

Example structure:
```yaml
detection:
    selection:
        type: 'EXECVE'
        a0: 'cat'  # command name
        a1|contains:  # first argument
            - '/etc/passwd'
            - '/etc/shadow'
    condition: selection
```

### User and Authentication Monitoring

These rules focus on authentication events, account modifications, and privilege usage:
- Unusual login patterns
- Account creation or modification
- Privilege escalation attempts
- Sudo usage

### Network Activity Monitoring

Linux rules can detect suspicious network activities:
- Unusual outbound connections
- Listening ports and services
- Networking tool usage
- Data exfiltration attempts

## Linux Detection Techniques by ATT&CK Tactic

```mermaid
graph TD
    A["Linux Detection Rules by ATT&CK Tactics"] --> B["Reconnaissance"]
    A --> C["Initial Access"]
    A --> D["Execution"]
    A --> E["Persistence"]
    A --> F["Privilege Escalation"]
    A --> G["Defense Evasion"]
    A --> H["Credential Access"]
    A --> I["Lateral Movement"]
    
    B --> B1["System Information Discovery"]
    B1 --> B1a["file_path_monitoring: /proc, /etc/*version"]
    
    D --> D1["Command and Script Execution"]
    D1 --> D1a["shell_command_monitoring: bash, sh, python"]
    
    E --> E1["Startup Scripts"]
    E1 --> E1a["file_monitoring: rc.local, init.d, systemd"]
    
    F --> F1["Sudo Misuse"]
    F1 --> F1a["auth_log_monitoring: sudo commands"]
    
    G --> G1["Log Tampering"]
    G1 --> G1a["file_access: log files, deletion patterns"]
    
    H --> H1["Credential File Access"]
    H1 --> H1a["file_access: /etc/passwd, /etc/shadow"]
```

Sources: [rules/linux/auditd/lnx_auditd_system_info_discovery2.yml:13-15]()

## Implementation Considerations

When implementing Linux detection rules, consider the following:

1. **Log Collection Configuration**:
   - Ensure auditd rules are properly configured to collect relevant events
   - Configure appropriate syslog collection and forwarding

2. **Performance Impact**:
   - Balance detection coverage with system performance
   - Consider the volume of logs generated by comprehensive auditing

3. **False Positive Handling**:
   - Account for legitimate administrative activities
   - Use context-specific filtering for high-noise environments
   - Implement tuning based on your environment

4. **Distribution Differences**:
   - Be aware of differences between Linux distributions
   - Path locations and system configurations may vary

## Integration with Sigma Framework

Linux detection rules are fully integrated with the Sigma ecosystem:

1. **Conversion**: Rules can be converted to various SIEM and EDR query formats
2. **Testing**: Rules can be validated using the Sigma testing framework
3. **Management**: Rules are managed through the standard Sigma contribution process

For information on contributing Linux detection rules, see [Contributing to Sigma](#5).

## Common Linux Rule Categories

| Category | Description | Example Detection |
|----------|-------------|-------------------|
| System Information Discovery | Detecting reconnaissance of system configuration | File access to `/etc/*release`, `/proc/version` |
| Credential Access | Attempts to access or steal credentials | Access to `/etc/passwd`, `/etc/shadow` |
| Privilege Escalation | Attempts to gain higher privileges | Monitoring sudo usage, SUID binary execution |
| Persistence | Installation of persistent access | Monitoring startup scripts, cron modifications |
| Defense Evasion | Attempts to avoid detection | Log deletion, history clearing |
| Execution | Running malicious commands | Monitoring shell commands, script execution |

Sources: [rules/linux/auditd/lnx_auditd_system_info_discovery2.yml:13-15](), [rules/linux/auditd/lnx_auditd_system_info_discovery2.yml:19-32]()

---

