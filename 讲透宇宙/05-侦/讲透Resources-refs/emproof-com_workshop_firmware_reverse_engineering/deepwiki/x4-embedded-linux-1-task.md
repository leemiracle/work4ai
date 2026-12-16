<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/workshop_firmware_reverse_engineering · extra page Embedded Linux 1 Task · fetched 2026-11-16 -->

# Embedded Linux 1 Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tasks/embedded_linux_1/samples/Firm-1.bin](tasks/embedded_linux_1/samples/Firm-1.bin)

</details>



## Purpose and Scope

This page documents the Embedded Linux 1 task, which introduces firmware unpacking, filesystem exploration, and credential extraction techniques for embedded Linux systems. Students learn to extract firmware images, navigate embedded Linux filesystem structures, and recover authentication credentials from standard Linux configuration files.

This task focuses specifically on **embedded Linux firmware images** containing complete filesystems. For analysis of hidden binaries within firmware, see [Embedded Linux 2 Task](#4.5.2). For bare-metal firmware without operating systems, see [Bare-Metal Firmware Analysis Task](#4.5.3).

**Sources:** [README.md:73]()

---

## Task Overview

The Embedded Linux 1 task provides students with a firmware image from an embedded Linux device. The objective is to unpack the firmware, explore the extracted filesystem, and recover login credentials using standard Linux security analysis techniques.

### Learning Objectives

| Objective | Skill Area | Tools Used |
|-----------|------------|------------|
| Extract firmware filesystem | Firmware unpacking | `binwalk`, `dd`, `unsquashfs` |
| Navigate embedded Linux structure | Filesystem analysis | `tree`, `find`, `grep` |
| Locate credential storage | Security configuration | `/etc/passwd`, `/etc/shadow` |
| Crack password hashes | Password recovery | `john`, wordlists |
| Understand embedded Linux security | System hardening | Manual analysis |

### Task Location

All task materials are located in `tasks/embedded_linux_1/`:
- `samples/` — firmware image file(s)
- `task.md` — detailed assignment instructions

**Note:** This task contains third-party firmware samples excluded from GPL-2.0 licensing. The samples are provided for educational analysis only and may not be redistributed.

**Sources:** [README.md:52-56](), [README.md:73](), [README.md:92-96]()

---

## Prerequisites and Environment

### Required Tools

The Docker container provides the necessary extraction and analysis tools:

```
binwalk              - Firmware analysis and extraction framework
build-essential      - Compilation tools (if needed)
john                 - John the Ripper password cracker
wordlists            - Common password dictionaries
file                 - File type identification
strings              - Extract printable strings
hexdump/xxd          - Binary inspection
```

All tools are pre-installed in the Kali Linux ARM64 container accessible via `docker_run.sh`.

### Recommended Workflow Environment

```bash
# Start container
./docker_run.sh

# Navigate to task
cd /work/tasks/embedded_linux_1/samples/

# Work directory is mounted from host
# Analysis can be done in container or on host filesystem
```

**Sources:** [README.md:27-38](), [Dockerfile]()

---

## Firmware Structure and Formats

### Typical Embedded Linux Firmware Layout

```mermaid
graph TD
    FW["Firmware Image File<br/>(e.g., firmware.bin)"]
    
    FW --> HEADER["Header Section<br/>Magic bytes, version info"]
    FW --> KERNEL["Linux Kernel<br/>Compressed image"]
    FW --> FS["Root Filesystem<br/>(SquashFS, JFFS2, etc.)"]
    FW --> OTHER["Other Partitions<br/>U-Boot, config, etc."]
    
    FS --> SQFS["SquashFS Archive<br/>Read-only compressed FS"]
    FS --> JFFS["JFFS2 Image<br/>Flash filesystem"]
    FS --> CPIO["CPIO Archive<br/>initramfs"]
    
    SQFS --> EXTRACT1["unsquashfs extraction"]
    JFFS --> EXTRACT2["jefferson/binwalk extraction"]
    CPIO --> EXTRACT3["cpio extraction"]
    
    EXTRACT1 --> ROOTFS["Root Filesystem Tree"]
    EXTRACT2 --> ROOTFS
    EXTRACT3 --> ROOTFS
    
    ROOTFS --> BIN["/bin - Binaries"]
    ROOTFS --> ETC["/etc - Configuration"]
    ROOTFS --> LIB["/lib - Libraries"]
    ROOTFS --> SBIN["/sbin - System binaries"]
    ROOTFS --> USR["/usr - User programs"]
    ROOTFS --> VAR["/var - Variable data"]
    
    ETC --> PASSWD["/etc/passwd<br/>User accounts"]
    ETC --> SHADOW["/etc/shadow<br/>Password hashes"]
    ETC --> INITTAB["/etc/inittab<br/>Init configuration"]
    ETC --> RCFILES["/etc/rc.d/*<br/>Startup scripts"]
```

**Sources:** [README.md:73]()

---

## Analysis Workflow

### Firmware Extraction Process

```mermaid
flowchart TD
    START["Firmware Image<br/>(firmware.bin)"]
    
    START --> IDENT["Identify File Type<br/>file firmware.bin"]
    IDENT --> BINWALK["Scan for Embedded Data<br/>binwalk firmware.bin"]
    
    BINWALK --> ANALYSIS["Analyze Output<br/>Look for filesystem signatures"]
    
    ANALYSIS --> MANUAL{"Manual Extraction<br/>Needed?"}
    
    MANUAL -->|"Yes - Known offset"| DD["Extract with dd<br/>dd if=firmware.bin of=fs.squashfs<br/>skip=OFFSET bs=1"]
    MANUAL -->|"No - Auto detect"| AUTO["Automatic Extraction<br/>binwalk -e firmware.bin"]
    
    DD --> UNSQUASH["Extract Filesystem<br/>unsquashfs fs.squashfs"]
    AUTO --> EXTRACT_DIR["Check _firmware.bin.extracted/"]
    
    EXTRACT_DIR --> UNSQUASH
    
    UNSQUASH --> FS_ROOT["Root Filesystem<br/>squashfs-root/"]
    
    FS_ROOT --> EXPLORE["Explore Directory Structure<br/>tree -L 2 squashfs-root/<br/>ls -la squashfs-root/etc/"]
    
    EXPLORE --> FIND_CREDS["Locate Credential Files<br/>cat squashfs-root/etc/passwd<br/>cat squashfs-root/etc/shadow"]
    
    FIND_CREDS --> HASH_CHECK{"Shadow File<br/>Exists?"}
    
    HASH_CHECK -->|"Yes"| EXTRACT_HASH["Extract Password Hash<br/>Identify hash format"]
    HASH_CHECK -->|"No"| PASSWD_ONLY["Check passwd file<br/>for embedded passwords"]
    
    EXTRACT_HASH --> CRACK["Crack Hash<br/>john shadow_file<br/>john --wordlist=rockyou.txt shadow_file"]
    
    CRACK --> RECOVERED["Recovered Credentials<br/>username:password"]
    PASSWD_ONLY --> RECOVERED
    
    RECOVERED --> VERIFY["Verify Success<br/>Document findings"]
```

**Sources:** [README.md:73]()

---

## Detailed Extraction Techniques

### Using Binwalk for Firmware Analysis

Binwalk is the primary tool for identifying and extracting embedded filesystems from firmware images. It scans for file signatures and can automatically extract known formats.

#### Basic Binwalk Usage

```bash
# Scan firmware for embedded files and filesystems
binwalk firmware.bin

# Example output shows offsets and detected types:
# DECIMAL       HEXADECIMAL     DESCRIPTION
# --------------------------------------------------------------------------------
# 0             0x0             uImage header
# 64            0x40            Linux kernel version 4.9.118
# 131072        0x20000         Squashfs filesystem, little endian

# Automatic extraction
binwalk -e firmware.bin

# Manual extraction if needed
dd if=firmware.bin of=filesystem.squashfs bs=1 skip=131072
```

#### Filesystem Extraction Commands

| Filesystem Type | Extraction Command | Tool |
|----------------|-------------------|------|
| SquashFS | `unsquashfs filesystem.squashfs` | `unsquashfs` |
| JFFS2 | `jefferson filesystem.jffs2` | `jefferson` |
| CPIO | `cpio -idv < filesystem.cpio` | `cpio` |
| cramfs | `cramfsck -x /output/dir filesystem.cramfs` | `cramfsck` |

**Sources:** [README.md:27](), [Dockerfile]()

---

## Filesystem Exploration

### Linux Filesystem Structure in Embedded Devices

Once extracted, the firmware reveals a standard Linux directory hierarchy, though embedded systems often have minimal configurations.

#### Key Directories for Security Analysis

```mermaid
graph TD
    ROOT["Root Filesystem<br/>squashfs-root/"]
    
    ROOT --> ETC["/etc<br/>Configuration files"]
    ROOT --> BIN["/bin<br/>Essential binaries"]
    ROOT --> SBIN["/sbin<br/>System administration"]
    ROOT --> LIB["/lib<br/>Shared libraries"]
    ROOT --> USR["/usr<br/>User applications"]
    ROOT --> VAR["/var<br/>Variable data"]
    ROOT --> HOME["/home<br/>User directories"]
    
    ETC --> PASSWD["/etc/passwd<br/>User account database"]
    ETC --> SHADOW["/etc/shadow<br/>Encrypted passwords"]
    ETC --> GROUP["/etc/group<br/>Group definitions"]
    ETC --> INITTAB["/etc/inittab<br/>Init process config"]
    ETC --> NETWORK["/etc/network/<br/>Network configuration"]
    ETC --> INIT["/etc/init.d/<br/>Service scripts"]
    
    PASSWD --> CRED_ANALYSIS["Credential Analysis<br/>Target"]
    SHADOW --> CRED_ANALYSIS
    
    BIN --> CUSTOM_BIN["Custom Binaries<br/>Device-specific tools"]
    SBIN --> DAEMONS["System Daemons<br/>Background services"]
    
    INIT --> STARTUP["Startup Scripts<br/>Auto-run services"]
    
    style PASSWD fill:#ffe4b5
    style SHADOW fill:#ffe4b5
    style CRED_ANALYSIS fill:#ffb6c1
```

#### Exploration Commands

```bash
# Overview of filesystem structure
tree -L 2 squashfs-root/

# List configuration files
ls -la squashfs-root/etc/

# Find setuid binaries (potential privilege escalation)
find squashfs-root/ -perm -4000 -type f -ls

# Search for interesting strings
grep -r "password" squashfs-root/etc/

# Identify custom binaries
file squashfs-root/bin/*
file squashfs-root/sbin/*
```

**Sources:** [README.md:73]()

---

## Credential Extraction and Recovery

### Linux Password Storage Mechanisms

#### /etc/passwd Structure

The `/etc/passwd` file contains user account information in the following format:

```
username:password_field:UID:GID:comment:home_directory:shell
```

In modern systems, the `password_field` is typically `x`, indicating the actual hash is stored in `/etc/shadow`.

**Example:**
```
root:x:0:0:root:/root:/bin/sh
admin:x:1000:1000:Administrator:/home/admin:/bin/bash
nobody:x:65534:65534:nobody:/nonexistent:/bin/false
```

#### /etc/shadow Structure

The `/etc/shadow` file contains encrypted password hashes:

```
username:hash:lastchange:minimum:maximum:warn:inactive:expire:reserved
```

**Hash Format Examples:**

| Prefix | Hash Type | Example |
|--------|-----------|---------|
| `$1$` | MD5 | `$1$salt$hash` |
| `$5$` | SHA-256 | `$5$salt$hash` |
| `$6$` | SHA-512 | `$6$salt$hash` |
| `$y$` | yescrypt | `$y$salt$hash` |

**Example shadow entry:**
```
root:$6$salt$hashvalue:18000:0:99999:7:::
admin:$1$Ab3dE$xYzHash123:18000:0:99999:7:::
```

### Password Cracking Workflow

```mermaid
flowchart LR
    SHADOW["Extract /etc/shadow<br/>from filesystem"]
    
    SHADOW --> FORMAT["Identify Hash Format<br/>Check $ prefix"]
    
    FORMAT --> MD5["MD5 Hash<br/>$1$"]
    FORMAT --> SHA256["SHA-256 Hash<br/>$5$"]
    FORMAT --> SHA512["SHA-512 Hash<br/>$6$"]
    
    MD5 --> JOHN["John the Ripper"]
    SHA256 --> JOHN
    SHA512 --> JOHN
    
    JOHN --> DICT["Dictionary Attack<br/>john --wordlist=rockyou.txt shadow"]
    JOHN --> INCREMENTAL["Incremental Mode<br/>john --incremental shadow"]
    
    DICT --> SHOW["Show Results<br/>john --show shadow"]
    INCREMENTAL --> SHOW
    
    SHOW --> CREDS["Recovered Credentials<br/>username:password"]
```

#### John the Ripper Usage

```bash
# Basic dictionary attack
john squashfs-root/etc/shadow

# With specific wordlist
john --wordlist=/usr/share/wordlists/rockyou.txt squashfs-root/etc/shadow

# Show cracked passwords
john --show squashfs-root/etc/shadow

# Format-specific attack (if needed)
john --format=md5crypt squashfs-root/etc/shadow
```

**Sources:** [README.md:27](), [Dockerfile]()

---

## Common Embedded Linux Security Weaknesses

### Typical Findings in Embedded Devices

| Weakness | Description | Impact |
|----------|-------------|--------|
| Default credentials | Factory passwords not changed | Immediate access |
| Weak password hashes | MD5 instead of SHA-512 | Fast cracking |
| Hardcoded passwords | Passwords in plaintext in configs | Direct recovery |
| No password complexity | Simple passwords (admin, 1234) | Trivial dictionary attack |
| Shared credentials | Same password across multiple accounts | Lateral movement |
| Debug accounts | Development accounts left enabled | Backdoor access |

### Investigation Strategy

```mermaid
graph TD
    START["Begin Analysis"]
    
    START --> CHECK1["Check /etc/passwd<br/>for password field"]
    
    CHECK1 --> LEGACY{"Password in<br/>passwd file?"}
    
    LEGACY -->|"Yes (legacy)"| PLAIN["Extract plaintext<br/>or DES hash"]
    LEGACY -->|"No (modern)"| SHADOW_CHECK["Check /etc/shadow<br/>exists"]
    
    SHADOW_CHECK --> HASHES["Extract hash entries"]
    
    PLAIN --> EASY["Direct access<br/>or weak DES crack"]
    HASHES --> ANALYZE["Analyze hash strength<br/>$1$ MD5 vs $6$ SHA-512"]
    
    ANALYZE --> WEAK{"Weak hash<br/>algorithm?"}
    
    WEAK -->|"Yes"| QUICK["Quick dictionary attack<br/>Common passwords"]
    WEAK -->|"No"| THOROUGH["Thorough attack<br/>Extended wordlist"]
    
    QUICK --> SUCCESS["Credentials recovered"]
    THOROUGH --> SUCCESS
    EASY --> SUCCESS
    
    SUCCESS --> VERIFY["Verify against<br/>task requirements"]
```

**Sources:** [README.md:73]()

---

## Task Deliverables

Students should document the following for task completion:

### Required Outputs

1. **Firmware Extraction Evidence**
   - Binwalk scan output showing detected filesystems
   - Successfully extracted root filesystem directory structure

2. **Filesystem Analysis**
   - Tree view or listing of key directories (`/etc`, `/bin`, `/sbin`)
   - Identification of interesting binaries or configurations

3. **Credential Recovery**
   - Contents of `/etc/passwd` showing user accounts
   - Contents of `/etc/shadow` showing password hashes
   - Hash format identification
   - Cracked passwords with recovery method documented

4. **Technical Summary**
   - Firmware format and extraction method used
   - Filesystem type (SquashFS, JFFS2, etc.)
   - Security weaknesses identified
   - Lessons learned about embedded Linux security

### Example Documentation Format

```
Task: Embedded Linux 1 - Firmware Analysis
Date: [DATE]

1. Firmware Identification
   - File: firmware.bin
   - Size: [SIZE]
   - Type: [DETECTED TYPE]

2. Extraction Process
   - Tool: binwalk -e firmware.bin
   - Filesystem offset: 0x20000
   - Filesystem type: SquashFS 4.0

3. Filesystem Structure
   - Root: squashfs-root/
   - Key directories: /etc, /bin, /sbin, /lib
   - Custom binaries: /bin/custom_daemon

4. Credential Analysis
   - User accounts found: root, admin, user
   - Password storage: /etc/shadow (SHA-512)
   - Hash cracking: John the Ripper with rockyou.txt
   - Recovered: admin:password123

5. Security Assessment
   - Weak passwords used
   - Default credentials present
   - Recommendations: [...]
```

**Sources:** [README.md:73]()

---

## Integration with Workshop Progression

This task represents the entry point into firmware analysis within the workshop curriculum. It builds upon skills from earlier tasks while introducing new firmware-specific techniques.

### Prerequisite Skills (from earlier tasks)

- File format identification ([Hello World Task](#4.1.1))
- String extraction and analysis ([String Encryption Task](#4.3.3))
- Understanding of Linux system structure
- Basic command-line proficiency

### Skills Developed

- Firmware unpacking and extraction
- Filesystem navigation in embedded contexts
- Password hash identification and cracking
- CTF-style security challenges

### Progression to Advanced Firmware Tasks

- **Next:** [Embedded Linux 2 Task](#4.5.2) — Finding hidden binaries in firmware
- **Advanced:** [Bare-Metal Firmware Analysis Task](#4.5.3) — Analysis without operating system

**Sources:** [README.md:50-86]()

---

## Troubleshooting Common Issues

### Extraction Problems

| Issue | Cause | Solution |
|-------|-------|----------|
| Binwalk finds no filesystems | Encrypted or compressed firmware | Check for encryption headers, try manual offset analysis |
| `unsquashfs` fails | Wrong filesystem type or corrupted | Verify with `file` command, try alternative tools |
| Incomplete extraction | Truncated image | Verify firmware file integrity, check file size |
| Permission errors | Container user permissions | Use `sudo` if needed, check volume mount permissions |

### Password Cracking Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| John shows no progress | Hash format not recognized | Specify format with `--format=` |
| Dictionary attack finds nothing | Password not in wordlist | Try incremental mode or larger wordlists |
| Shadow file unreadable | File permissions or format | Copy to container, verify file format |

**Sources:** [README.md:27-38]()

---

## Legal and Ethical Considerations

**Important:** This task uses third-party firmware samples excluded from the repository's GPL-2.0 license. These materials are provided solely for educational analysis within this workshop context.

### Usage Restrictions

- ✓ Analyze within workshop environment
- ✓ Use for learning firmware analysis techniques
- ✓ Practice credential recovery in safe environment
- ✗ Redistribute firmware samples
- ✗ Apply techniques to unauthorized targets
- ✗ Extract for use outside educational context

**Note:** Always ensure you have authorization before analyzing any firmware or attempting credential recovery on real systems.

**Sources:** [README.md:88-98]()

---

