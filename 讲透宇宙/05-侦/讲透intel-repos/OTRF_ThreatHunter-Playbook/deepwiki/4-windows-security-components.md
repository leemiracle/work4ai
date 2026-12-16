<!-- source: DeepWiki mcp.deepwiki.com · repo OTRF/ThreatHunter-Playbook · page 4 Windows Security Components · fetched 2026-11-19 -->

# Windows Security Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/library/azure/intro.md](docs/library/azure/intro.md)
- [docs/library/linux/intro.md](docs/library/linux/intro.md)
- [docs/library/macOS/intro.md](docs/library/macOS/intro.md)
- [docs/library/task_scheduler_service.md](docs/library/task_scheduler_service.md)
- [docs/library/windows/active_directory_replication.md](docs/library/windows/active_directory_replication.md)
- [docs/library/windows/adfs_dkm_keys.md](docs/library/windows/adfs_dkm_keys.md)
- [docs/library/windows/data_protection_api.md](docs/library/windows/data_protection_api.md)
- [docs/library/windows/intro.md](docs/library/windows/intro.md)
- [docs/library/windows/logon_session.md](docs/library/windows/logon_session.md)
- [docs/library/windows/lsa_policy_objects.md](docs/library/windows/lsa_policy_objects.md)
- [docs/library/windows/task_scheduler_service.md](docs/library/windows/task_scheduler_service.md)

</details>



This document provides a comprehensive overview of critical Windows security components relevant for threat hunting. Understanding these security mechanisms is essential as they can be leveraged by threat actors during various stages of an attack, from initial access to persistence and lateral movement.

The focus of this document is on Windows-specific security components including Task Scheduler, Active Directory Federation Services, Local Security Authority, and the Data Protection API. For information about Active Directory replication specifically, see [Active Directory Replication](#4.2).

## Overview of Windows Security Components

Windows implements multiple security components that interact with each other to provide system security. These components often serve as both security mechanisms and potential attack vectors when abused.

```mermaid
graph TD
    subgraph "Windows Security Components"
        TS["Task Scheduler Service"]
        ADFS["Active Directory Federation Services"]
        DKM["Distributed Key Manager"]
        LSA["Local Security Authority"]
        PO["Policy Objects"]
        DPAPI["Data Protection API"]
    end
    
    TS --> |"Used for"| PERSIST["Persistence<br>Privilege Escalation<br>Execution"]
    ADFS --> |"Contains"| DKM
    DKM --> |"Manages"| KEYS["Encryption Keys<br>Certificate Protection"]
    LSA --> |"Contains"| PO
    LSA --> |"Manages"| LOGON["Logon Sessions<br>Authentication"]
    DPAPI --> |"Protects"| SECRETS["Credentials<br>Certificates<br>Keys"]
    
    ADFS --> |"Enables"| IDENTITY["Identity Federation<br>Single Sign-On"]
    LSA --> |"Enforces"| POLICY["Security Policies"]
```

Sources: [docs/library/windows/lsa_policy_objects.md](), [docs/library/windows/adfs_dkm_keys.md](), [docs/library/windows/task_scheduler_service.md](), [docs/library/windows/data_protection_api.md]()

## Task Scheduler Service

The Task Scheduler service enables automated task execution on Windows systems. It can be scheduled to run at specific times or in response to specific events, making it a common persistence mechanism for attackers.

### Task Scheduler Architecture

```mermaid
graph TD
    TS["Task Scheduler Service<br>schedsvc.dll"]
    
    subgraph "RPC Interfaces"
        ITS["ITaskSchedulerService<br>UUID: 86d35949-83c9-4044-b424-db363231fd0c"]
        ATS["ATSvc<br>UUID: 1ff70682-0a51-30e8-076d-740be8cee98b"]
    end
    
    subgraph "RPC Clients"
        RC1["taskcomp.dll<br>taskschd.dll<br>wmicmiplugin.dll"]
        RC2["mstask.dll<br>schedcli.dll"]
    end
    
    subgraph "Methods"
        M1["SchRpcRegisterTask<br>SchRpcRetrieveTask<br>SchRpcRun"]
        M2["NetrJobAdd<br>NetrJobDel<br>NetrJobEnum"]
    end
    
    subgraph "Task Components"
        TA["Task Actions"]
        TT["Task Triggers"]
    end
    
    TS --> ITS
    TS --> ATS
    ITS --> RC1
    ATS --> RC2
    ITS --> M1
    ATS --> M2
    TS --> TA
    TS --> TT
    
    TA --> A1["ComHandler Action"]
    TA --> A2["Exec Action"]
    TA --> A3["E-mail Action"]
    TA --> A4["Show Message Action"]
    
    TT --> T1["Event Trigger (0)"]
    TT --> T2["Time Trigger (1)"]
    TT --> T3["Boot Trigger (8)"]
    TT --> T4["Logon Trigger (9)"]
```

Sources: [docs/library/task_scheduler_service.md:5-104]()

### Task Scheduler RPC Interfaces

The Task Scheduler service implements two main RPC interfaces:

1. **ITaskSchedulerService RPC Server**
   - UUID: `86d35949-83c9-4044-b424-db363231fd0c`
   - FilePath: `C:\Windows\System32\schedsvc.dll`
   - Protocol: Uses `ncacn_ip_tcp` RPC protocol with dynamic endpoints
   - Key Methods:
     - `SchRpcRegisterTask` - Registers a task with the server
     - `SchRpcRetrieveTask` - Returns a task definition
     - `SchRpcRun` - Runs a task specified by a path

2. **ATSvc RPC Server**
   - UUID: `1ff70682-0a51-30e8-076d-740be8cee98b`
   - FilePath: `C:\Windows\System32\taskcomp.dll`
   - Protocol: Uses `ncacn_np` with well-known endpoint `\PIPE\atsvc`
   - Key Methods:
     - `NetrJobAdd` - Adds a single AT task to the server's task store
     - `NetrJobDel` - Deletes tasks from the task store
     - `NetrJobEnum` - Returns an enumeration of all AT tasks

Sources: [docs/library/task_scheduler_service.md:7-84]()

### Task Actions and Triggers

Tasks consist of actions (what to do) and triggers (when to do it):

| Task Actions | Description |
|--------------|-------------|
| ComHandler Action | Fires a COM handler |
| Exec Action | Executes a command-line operation |
| E-mail Action | Sends an email when triggered |
| Show Message Action | Shows a message box |

| Task Triggers | Value | Description |
|---------------|-------|-------------|
| TASK_TRIGGER_EVENT | 0 | Starts when a specific event occurs |
| TASK_TRIGGER_TIME | 1 | Starts at a specific time |
| TASK_TRIGGER_DAILY | 2 | Starts daily |
| TASK_TRIGGER_BOOT | 8 | Starts when the computer boots |
| TASK_TRIGGER_LOGON | 9 | Starts when a specific user logs on |

Sources: [docs/library/task_scheduler_service.md:86-103]()

### Remote Interaction and Forensic Evidence

Task Scheduler can be manipulated remotely using PowerShell's `Schedule.Service` COM object:

```powershell
# Connect to remote system
$service = New-Object -ComObject Schedule.Service
$service.Connect("WORKSTATION6")

# Get tasks
$folder = $service.GetFolder('\')
$alltasks = $folder.GetTasks(0)

# Modify task
$taskdefinition = $ward0gtask.Definition
$taskdefinition.Actions | ForEach-Object {$_.Path = "powershell"}

# Execute task
$NewTask = $folder.GetTask("Ward0g")
$NewTask.run.Invoke(@(''))
```

Task Scheduler activities generate several important event logs:

| Log Source | Event ID | Description |
|------------|----------|-------------|
| Security | 4702 | A Scheduled Task was updated |
| TaskScheduler/Operational | 140 | Task registration updated |
| TaskScheduler/Operational | 100 | Task started |
| TaskScheduler/Operational | 201 | Task completed |
| Sysmon | 1 | Process creation |

Sources: [docs/library/task_scheduler_service.md:105-285]()

## Active Directory Federation Services (ADFS) and DKM Keys

Active Directory Federation Service (ADFS) enables federated identity management by securely sharing digital identity across security boundaries. It extends single sign-on functionality to Internet-facing applications.

### ADFS and DKM Architecture

```mermaid
graph TD
    ADFS["ADFS Service"]
    WID["Windows Internal Database"]
    DKM["Distributed Key Manager"]
    CERT["ADFS Certificates"]
    AD["Active Directory"]
    MK["DKM Master Key"]
    CONT["AD Contact Object"]
    
    ADFS --> |"1. Starts"| WID
    WID --> |"2. Reads settings"| ADFS
    ADFS --> |"3. Loads certificates"| CERT
    DKM --> |"4. Derives key"| DER["Derived Key"]
    DER --> |"5. Decrypts"| CERT
    
    DKM --> MK
    MK --> |"Stored in"| AD
    AD --> |"Contains"| CONT
    CONT --> |"thumbnailPhoto attribute"| MK
```

Sources: [docs/library/windows/adfs_dkm_keys.md:1-34]()

### Distributed Key Manager (DKM)

The Distributed Key Manager is a client-side functionality that uses secret keys to encrypt and decrypt information. Only members of specific security groups in Active Directory can access these keys for decryption.

### ADFS DKM Master Key

The ADFS DKM master key is stored in Active Directory:

- Located in an AD container such as: `CN=ADFS,CN=Microsoft,CN=Program Data,DC=domain,DC=local`
- Stored in the `thumbnailPhoto` attribute of an AD contact object
- Can be extracted using PowerShell:

```powershell
$key=(Get-ADObject -filter 'ObjectClass -eq "Contact" -and name -ne "CryptoPolicy"' -SearchBase "CN=ADFS,CN=Microsoft,CN=Program Data,DC=domain,DC=local" -Properties thumbnailPhoto).thumbnailPhoto
[System.BitConverter]::ToString($key)
```

If an attacker obtains this key, they can decrypt the ADFS token signing certificate and potentially forge SAML tokens to impersonate users in a federated environment.

### Auditing DKM Key Access

Security monitoring should be implemented to detect unauthorized access to the DKM master key:

```powershell
Set-AuditRule -AdObjectPath 'AD:\CN=ADFS,CN=Microsoft,CN=Program Data,DC=domain,DC=local' -WellKnownSidType WorldSid -Rights GenericRead -InheritanceFlags None -AuditFlags Success
```

This will generate Event ID 4662 in the security log when the `thumbnailPhoto` attribute (GUID: `8d3bca50-1d7e-11d0-a081-00aa006c33ed`) is accessed.

Sources: [docs/library/windows/adfs_dkm_keys.md:36-96]()

## Local Security Authority (LSA)

The Local Security Authority is a protected subsystem that authenticates and logs users onto the local system. It also maintains information about all aspects of local security on a system.

### LSA Policy Objects

```mermaid
graph TD
    LSA["Local Security Authority"]
    PO["Policy Objects"]
    
    LSA --> PO
    
    PO --> P1["Policy Object<br>(System-wide settings)"]
    PO --> P2["TrustedDomain Object<br>(Domain trust relationships)"]
    PO --> P3["Account Object<br>(User privileges)"]
    PO --> P4["Private Data Object<br>(Protected information)"]
    
    P4 --> PD1["Local Private Data (L$)<br>Local access only"]
    P4 --> PD2["Global Private Data (G$)<br>Replicated across DCs"]
    P4 --> PD3["Machine Private Data (M$)<br>OS access only"]
    
    PD2 --> G1["G$BCKUPKEY_PREFERRED"]
    PD2 --> G2["G$BCKUPKEY_P"]
```

Sources: [docs/library/windows/lsa_policy_objects.md:1-47]()

LSA stores local security policy information in four main object types:

1. **Policy Object**
   - Contains global policy information
   - One per system, created at startup
   - Applications cannot create or destroy it

2. **TrustedDomain Object**
   - Stores information about trust relationships with domains
   - Created on the trusting system

3. **Account Object**
   - Assigns privileges, system access, and quotas to users or groups

4. **Private Data Object**
   - Stores protected, encrypted information
   - Often used for server account passwords
   - Three specialized types:

| Private Data Type | Prefix | Description | Example |
|-------------------|--------|-------------|---------|
| Local | L$ | Can only be read locally | $machine.acc, SAC |
| Global | G$ | Replicated across domain controllers | G$BCKUPKEY_PREFERRED |
| Machine | M$ | OS-only access | - |

Sources: [docs/library/windows/lsa_policy_objects.md:1-47]()

## Logon Sessions

A logon session begins when user authentication succeeds and ends when the user logs off. When a user is authenticated:

1. The authentication package creates a logon session
2. Returns information to the LSA to create a user token
3. The token includes a locally unique identifier (LUID) for the logon session (logon ID)

From a security event perspective, the logon ID first appears in successful authentication events (Event ID 4624) and can be tracked throughout the session to correlate user activities.

Sources: [docs/library/windows/logon_session.md:1-13]()

## Data Protection API (DPAPI)

The Data Protection API provides operating system-level data protection services through two main function calls: `CryptProtectData` and `CryptUnprotectData`.

### DPAPI Architecture

```mermaid
graph TD
    APP["Application"]
    DPAPI["Data Protection API"]
    LSA["Local Security Authority"]
    CRYPTAPI["CryptoAPI (Crypt32.dll)"]
    MK["Master Key"]
    SK["Session Key"]
    DATA["Protected Data BLOB"]
    
    APP --> |"1. CryptProtectData()"| DPAPI
    DPAPI --> |"2. Local RPC call"| LSA
    LSA --> |"3. Private functions"| DPAPI
    DPAPI --> |"4. Encryption/Decryption"| CRYPTAPI
    
    DPAPI --> |"Generates"| MK
    MK --> |"Derives"| SK
    SK --> |"Encrypts"| DATA
    
    MK --> |"Protected by"| PWD["User Password"]
    MK --> |"Backed up with"| DCK["Domain Controller Key"]
    
    MK --> EXP["Expires after 3 months"]
```

Sources: [docs/library/windows/data_protection_api.md:1-25]()

### Master Keys and Password Protection

DPAPI is a password-based data protection service:

1. It generates a 512-bit MasterKey
2. Uses Password-Based Key Derivation (PBKDF2) with the user's password
3. The derived key encrypts the MasterKey using Triple-DES
4. The encrypted MasterKey is stored in the user's profile
5. A symmetric session key is generated from the MasterKey, random data, and optional entropy
6. Data is encrypted with the session key, which is never stored

Security features include:
- MasterKeys expire after three months
- Expired MasterKeys are kept for backward compatibility
- When a user changes their password, all MasterKeys are re-encrypted
- A "Credential History" file tracks old passwords to handle password changes

Sources: [docs/library/windows/data_protection_api.md:26-58]()

### Domain Environment Backup

In a domain environment, DPAPI creates two copies of each master key:

1. One protected by the user's password
2. Another encrypted with a public key from domain controllers

If local decryption fails:
1. DPAPI sends the backup MasterKey to a Domain Controller
2. The DC decrypts it with its private key
3. Returns it via protected RPC
4. This allows data recovery even after password resets

Sources: [docs/library/windows/data_protection_api.md:59-68]()

### DPAPI-Protected Secrets

DPAPI protects various sensitive data:

| User Secrets | System Secrets |
|--------------|----------------|
| Windows Credentials (saved RDP) | Scheduled tasks |
| Windows Vaults | Azure sync accounts |
| IE/Chrome logins & cookies | WiFi passwords |
| Remote Desktop Connection Manager files | |
| Dropbox syncs | |

Sources: [docs/library/windows/data_protection_api.md:69-90]()

## Security Implications for Threat Hunting

Understanding these Windows security components is essential for effective threat hunting:

1. **Task Scheduler Service**
   - Monitor for unusual scheduled tasks (Event IDs 4702, 140)
   - Watch for tasks with encoded PowerShell commands
   - Check for remote task creation using COM objects

2. **ADFS and DKM Keys**
   - Monitor access to the ADFS DKM container (Event ID 4662)
   - Watch for extraction of the DKM key from the `thumbnailPhoto` attribute
   - Check for unauthorized certificate exports from ADFS

3. **LSA and Policy Objects**
   - Monitor for access to LSA private data objects
   - Watch for extraction of LSA secrets using tools like Mimikatz
   - Look for unusual logon sessions and credential access

4. **DPAPI**
   - Monitor for access to DPAPI-protected secrets
   - Watch for master key extraction attempts
   - Check for unauthorized backup key requests to domain controllers

Sources: [docs/library/windows/task_scheduler_service.md](), [docs/library/windows/adfs_dkm_keys.md](), [docs/library/windows/lsa_policy_objects.md](), [docs/library/windows/data_protection_api.md]()

## References

- [Task Scheduler Service Documentation](https://docs.microsoft.com/en-us/openspecs/windows_protocols/ms-tsch/eb12c947-7e20-4a30-a528-85bc433cec44)
- [ADFS Overview](https://docs.microsoft.com/en-us/windows-server/identity/ad-fs/ad-fs-overview)
- [DPAPI Documentation](https://docs.microsoft.com/en-us/previous-versions/ms995355(v=msdn.10))
- [LSA Policy Objects Documentation](https://docs.microsoft.com/en-us/windows/win32/secauthn/lsa-policy-objects)

---

