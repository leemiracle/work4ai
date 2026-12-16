<!-- source: DeepWiki mcp.deepwiki.com · repo SigmaHQ/sigma · page 6 Attack Detection Techniques · fetched 2026-11-19 -->

# Attack Detection Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules/windows/builtin/win_alert_mimikatz_keywords.yml](rules/windows/builtin/win_alert_mimikatz_keywords.yml)
- [rules/windows/process_creation/proc_creation_win_hktl_mimikatz_command_line.yml](rules/windows/process_creation/proc_creation_win_hktl_mimikatz_command_line.yml)
- [rules/windows/process_creation/proc_creation_win_mshta_susp_pattern.yml](rules/windows/process_creation/proc_creation_win_mshta_susp_pattern.yml)
- [rules/windows/process_creation/proc_creation_win_registry_logon_script.yml](rules/windows/process_creation/proc_creation_win_registry_logon_script.yml)
- [rules/windows/registry/registry_add/registry_add_malware_netwire.yml](rules/windows/registry/registry_add/registry_add_malware_netwire.yml)
- [rules/windows/registry/registry_add/registry_add_persistence_amsi_providers.yml](rules/windows/registry/registry_add/registry_add_persistence_amsi_providers.yml)
- [rules/windows/registry/registry_add/registry_add_persistence_com_key_linking.yml](rules/windows/registry/registry_add/registry_add_persistence_com_key_linking.yml)
- [rules/windows/registry/registry_add/registry_add_persistence_disk_cleanup_handler_entry.yml](rules/windows/registry/registry_add/registry_add_persistence_disk_cleanup_handler_entry.yml)
- [rules/windows/registry/registry_add/registry_add_persistence_logon_scripts_userinitmprlogonscript.yml](rules/windows/registry/registry_add/registry_add_persistence_logon_scripts_userinitmprlogonscript.yml)
- [rules/windows/registry/registry_add/registry_add_pua_sysinternals_execution_via_eula.yml](rules/windows/registry/registry_add/registry_add_pua_sysinternals_execution_via_eula.yml)
- [rules/windows/registry/registry_add/registry_add_pua_sysinternals_renamed_execution_via_eula.yml](rules/windows/registry/registry_add/registry_add_pua_sysinternals_renamed_execution_via_eula.yml)
- [rules/windows/registry/registry_add/registry_add_pua_sysinternals_susp_execution_via_eula.yml](rules/windows/registry/registry_add/registry_add_pua_sysinternals_susp_execution_via_eula.yml)
- [rules/windows/registry/registry_delete/registry_delete_exploit_guard_protected_folders.yml](rules/windows/registry/registry_delete/registry_delete_exploit_guard_protected_folders.yml)
- [rules/windows/registry/registry_delete/registry_delete_mstsc_history_cleared.yml](rules/windows/registry/registry_delete/registry_delete_mstsc_history_cleared.yml)
- [rules/windows/registry/registry_delete/registry_delete_removal_amsi_registry_key.yml](rules/windows/registry/registry_delete/registry_delete_removal_amsi_registry_key.yml)
- [rules/windows/registry/registry_delete/registry_delete_removal_com_hijacking_registry_key.yml](rules/windows/registry/registry_delete/registry_delete_removal_com_hijacking_registry_key.yml)
- [rules/windows/registry/registry_delete/registry_delete_schtasks_hide_task_via_index_value_removal.yml](rules/windows/registry/registry_delete/registry_delete_schtasks_hide_task_via_index_value_removal.yml)
- [rules/windows/registry/registry_delete/registry_delete_schtasks_hide_task_via_sd_value_removal.yml](rules/windows/registry/registry_delete/registry_delete_schtasks_hide_task_via_sd_value_removal.yml)
- [rules/windows/registry/registry_event/registry_event_susp_atbroker_change.yml](rules/windows/registry/registry_event/registry_event_susp_atbroker_change.yml)
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_currentversion.yml](rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_currentversion.yml)
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_wow6432node.yml](rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_wow6432node.yml)
- [rules/windows/registry/registry_set/registry_set_exploit_guard_susp_allowed_apps.yml](rules/windows/registry/registry_set/registry_set_exploit_guard_susp_allowed_apps.yml)

</details>



This page documents cross-platform techniques used in Sigma rules to detect various attack patterns, tools, and tactics across different systems. It outlines the methodologies used to create effective detection rules and how they align with attacker techniques. For information about specific Windows detection rules, see [Windows Detection Rules](#3).

## Overview of Attack Detection in Sigma

Sigma provides a framework for writing detection rules that identify malicious or suspicious behavior across various systems. These detection techniques are aligned with the MITRE ATT&CK framework and focus on detecting activities at different stages of the attack lifecycle.

```mermaid
flowchart TD
    A["Attack Detection Techniques"] --> B["Indicator-Based Detection"]
    A --> C["Behavioral Detection"]
    A --> D["Contextual Detection"]
    
    B --> B1["Binary/Tool Detection"]
    B --> B2["Command Line Patterns"]
    B --> B3["Registry Modifications"]
    
    C --> C1["Process Chain Analysis"]
    C --> C2["Parent-Child Relationships"]
    C --> C3["Execution Flow Analysis"]
    
    D --> D1["Environmental Context"]
    D --> D2["User Activity Context"]
    D --> D3["System State Analysis"]
    
    B1 --> B1a["Known Malware Signatures"]
    B1 --> B1b["PUA/Tool Detection"]
    
    B2 --> B2a["Suspicious Parameter Usage"]
    B2 --> B2b["Obfuscation Techniques"]
    
    B3 --> B3a["Persistence Mechanisms"]
    B3 --> B3b["Defense Evasion Techniques"]
```

Sources:
- [rules/windows/builtin/win_alert_mimikatz_keywords.yml:1-52]()
- [rules/windows/process_creation/proc_creation_win_hktl_mimikatz_command_line.yml:1-55]()
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_currentversion.yml:1-146]()

## Detection by Attack Phase

Sigma rules are often organized according to the MITRE ATT&CK framework, which maps adversary tactics and techniques. The detection techniques target specific phases of an attack:

```mermaid
graph LR
    A["Attack Phases"] --> B["Initial Access"]
    A --> C["Execution"]
    A --> D["Persistence"]
    A --> E["Privilege Escalation"]
    A --> F["Defense Evasion"]
    A --> G["Credential Access"]
    A --> H["Lateral Movement"]
    
    subgraph "Detection Methods"
        B --> B1["Web Shell Detection<br>Phishing Document Detection"]
        
        C --> C1["Command Line Pattern Analysis<br>Script Execution Detection"]
        
        D --> D2["Registry Autorun Keys Monitoring<br>Scheduled Task Creation<br>Logon Script Detection"]
        
        E --> E1["UAC Bypass Detection<br>Service Installation Monitoring"]
        
        F --> F1["AMSI Bypass Detection<br>Event Log Clearing<br>Security Tool Disabling"]
        
        G --> G1["Mimikatz Detection<br>LSASS Access Monitoring<br>Credential Dumping"]
        
        H --> H1["PsExec Usage<br>Remote PowerShell<br>RDP Connection Analysis"]
    end
```

Sources:
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_currentversion.yml:16-18]()
- [rules/windows/builtin/win_alert_mimikatz_keywords.yml:10-18]()
- [rules/windows/registry/registry_add/registry_add_persistence_logon_scripts_userinitmprlogonscript.yml:10-13]()
- [rules/windows/registry/registry_delete/registry_delete_removal_amsi_registry_key.yml:12-13]()

## Common Detection Techniques

### Tool-Based Detection

Sigma rules frequently target specific tools used by attackers. For example, Mimikatz is a widely-used credential dumping tool that leaves specific artifacts:

```
# Example from Mimikatz detection rule
detection:
    keywords:
        - 'dpapi::masterkey'
        - 'kerberos::golden'
        - 'lsadump::'
        - 'sekurlsa::'
        - 'privilege::debug'
```

Similarly, detection rules for SysInternals tools abuse focus on registry artifacts created upon execution:

```
# Detection for SysInternals tools execution
detection:
    selection:
        EventType: CreateKey
        TargetObject|contains:
            - '\Active Directory Explorer'
            - '\Handle'
            - '\ProcDump'
            - '\PsExec'
        TargetObject|endswith: '\EulaAccepted'
```

Sources:
- [rules/windows/builtin/win_alert_mimikatz_keywords.yml:22-46]()
- [rules/windows/process_creation/proc_creation_win_hktl_mimikatz_command_line.yml:22-51]()
- [rules/windows/registry/registry_add/registry_add_pua_sysinternals_susp_execution_via_eula.yml:22-36]()

### Registry Modification Detection

Registry modifications are a common technique used for persistence, defense evasion, and other malicious activities:

#### Persistence via Registry Autorun Keys

```
# Detection for autorun keys modification
detection:
    current_version_keys:
        TargetObject|contains:
            - '\Run\'
            - '\RunOnce\'
            - '\RunOnceEx\'
            - '\RunServices\'
```

#### Defense Evasion via AMSI Disabling

```
# Detection for AMSI provider removal
detection:
    selection:
        EventType: DeleteKey
        TargetObject|endswith:
            - '{2781761E-28E0-4109-99FE-B9D127C57AFE}' # IOfficeAntiVirus
            - '{A7C452EF-8E9F-42EB-9F2B-245613CA0DC9}' # ProtectionManagement.dll
```

Sources:
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_currentversion.yml:25-47]()
- [rules/windows/registry/registry_delete/registry_delete_removal_amsi_registry_key.yml:17-23]()
- [rules/windows/registry/registry_add/registry_add_persistence_logon_scripts_userinitmprlogonscript.yml:17-20]()
- [rules/windows/registry/registry_set/registry_set_exploit_guard_susp_allowed_apps.yml:17-27]()

### Suspicious Process Creation Patterns

Process creation monitoring detects the execution of suspicious commands, tools, or patterns:

```
# Detection for suspicious MSHTA execution
detection:
    selection_img:
        - Image|endswith: '\mshta.exe'
        - OriginalFileName: 'MSHTA.EXE'
    selection_susp:
        ParentImage|endswith:
            - '\cmd.exe'
            - '\powershell.exe'
            - '\wscript.exe'
        CommandLine|contains:
            - '\AppData\Local\'
            - 'C:\ProgramData\'
            - 'C:\Users\Public\'
```

Sources:
- [rules/windows/process_creation/proc_creation_win_mshta_susp_pattern.yml:19-50]()
- [rules/windows/process_creation/proc_creation_win_registry_logon_script.yml:16-21]()

## Platform-Specific Detection Approaches

### Windows Detection Techniques

Windows detection techniques leverage various data sources:

| Data Source | Detection Focus | Example Technique |
|-------------|-----------------|-------------------|
| Registry Events | Persistence, Defense Evasion | Monitoring registry modifications in autorun locations |
| Process Creation | Execution, Defense Evasion | Analysis of command line arguments and parent-child process relationships |
| File System Events | Persistence, Defense Evasion | Monitoring critical system directories for unexpected file creation |
| Windows Logs | Authentication, Lateral Movement | Analysis of authentication events and remote access patterns |

Sources:
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_currentversion.yml:19-21]()
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_wow6432node.yml:19-21]()
- [rules/windows/process_creation/proc_creation_win_hktl_mimikatz_command_line.yml:18-20]()

### COM Object Hijacking Detection

COM object hijacking is a persistence technique detected through registry monitoring:

```
# Detection for COM object hijacking
detection:
    selection:
        EventType: 'CreateKey'
        TargetObject|contains|all:
            - 'HKU\'
            - 'Classes\CLSID\'
            - '\TreatAs'
```

Sources:
- [rules/windows/registry/registry_add/registry_add_persistence_com_key_linking.yml:16-22]()
- [rules/windows/registry/registry_delete/registry_delete_removal_com_hijacking_registry_key.yml:22-25]()

## Advanced Detection Implementation Patterns

The implementation of detection logic in Sigma rules follows several patterns that balance detection effectiveness with false positive reduction:

```mermaid
graph TD
    A["Detection Logic Patterns"] --> B["Selection-Based Detection"]
    A --> C["Selection-Filter Pattern"]
    A --> D["Multi-Condition Detection"]
    
    B --> B1["Selection Only<br>- Simple indicators<br>- Very specific patterns"]
    
    C --> C1["Selection With Filters<br>- Common technique with specific exclusions<br>- Reduces false positives"]
    
    D --> D1["Multiple Selection Conditions<br>- Complex detection scenarios<br>- Behavioral patterns"]
    
    subgraph "Example: Registry Modification Detection"
        E["registry_set rule"] --> F["Selection: Registry Path"]
        E --> G["Selection: Registry Keys"]
        E --> H["Filters: Legitimate Software"]
        
        F --> I["registry_set_asep_reg_keys_modification_currentversion.yml"]
        
        G --> I
        
        H --> I
    end
```

Sources:
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_currentversion.yml:23-141]()
- [rules/windows/registry/registry_delete/registry_delete_removal_amsi_registry_key.yml:17-23]()
- [rules/windows/registry/registry_add/registry_add_persistence_logon_scripts_userinitmprlogonscript.yml:17-21]()

### Selection-Filter Pattern

The most common pattern in Sigma rules is the selection-filter pattern, which defines:

1. **Selection criteria** - The suspicious activity to detect
2. **Filter criteria** - Known legitimate activities that match the selection but are benign
3. **Condition** - Logical expression (typically `selection and not filter`)

Example from ASEP registry keys modification:

```yaml
detection:
    current_version_base:
        TargetObject|contains: '\SOFTWARE\Microsoft\Windows\CurrentVersion'
    current_version_keys:
        TargetObject|contains:
            - '\Run\'
            - '\RunOnce\'
            # ...more keys...
    filter_all:
        - Details: '(Empty)'
        - Image|endswith:
            - '\OneDriveSetup.exe'
            # ...more legitimate programs...
    condition: all of current_version_* and not 1 of filter_*
```

Sources:
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_currentversion.yml:23-141]()
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_wow6432node.yml:22-94]()

### False Positive Management

False positive management is critical for effective detection. Common techniques include:

1. **Specific exclusions** - Excluding known legitimate tools and behaviors
2. **Multi-condition matching** - Requiring multiple suspicious indicators
3. **Environmental context** - Adapting detection to specific environments

Example from Mimikatz detection:

```yaml
falsepositives:
    - Naughty administrators
    - AV Signature updates
    - Files with Mimikatz in their filename
level: high
```

Sources:
- [rules/windows/builtin/win_alert_mimikatz_keywords.yml:47-50]()
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_currentversion.yml:142-144]()
- [rules/windows/process_creation/proc_creation_win_hktl_mimikatz_command_line.yml:52-53]()

## Targeted Malware Families

Some detection rules target specific malware families based on their known behaviors:

```yaml
# NetWire RAT detection
detection:
    selection:
        EventType: CreateKey
        TargetObject|contains: '\software\NetWire'
```

Sources:
- [rules/windows/registry/registry_add/registry_add_malware_netwire.yml:17-24]()

## Conclusion

Attack detection techniques in Sigma rules leverage a combination of indicator-based, behavioral, and contextual detection approaches. By focusing on common attack patterns and techniques across different phases of the attack lifecycle, Sigma provides comprehensive coverage for detecting malicious activities.

The use of a structured detection logic pattern (selection-filter) with careful false positive management enables effective detection while minimizing alert fatigue.