<!-- source: DeepWiki mcp.deepwiki.com · repo osquery/osquery · page 7 Filesystem and OS Integration · fetched 2026-11-19 -->

# Filesystem and OS Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [osquery/filesystem/fileops.h](osquery/filesystem/fileops.h)
- [osquery/filesystem/filesystem.cpp](osquery/filesystem/filesystem.cpp)
- [osquery/filesystem/posix/fileops.cpp](osquery/filesystem/posix/fileops.cpp)
- [osquery/filesystem/windows/fileops.cpp](osquery/filesystem/windows/fileops.cpp)
- [osquery/tables/networking/curl.cpp](osquery/tables/networking/curl.cpp)
- [osquery/tables/system/darwin/processes.cpp](osquery/tables/system/darwin/processes.cpp)
- [osquery/tables/system/linux/processes.cpp](osquery/tables/system/linux/processes.cpp)
- [osquery/tables/system/linux/processes.h](osquery/tables/system/linux/processes.h)
- [osquery/tables/system/tests/linux/processes_tests.cpp](osquery/tables/system/tests/linux/processes_tests.cpp)
- [osquery/tables/system/tests/system_tables_tests.cpp](osquery/tables/system/tests/system_tables_tests.cpp)
- [osquery/tables/utility/file.cpp](osquery/tables/utility/file.cpp)
- [specs/curl.table](specs/curl.table)
- [specs/process_memory_map.table](specs/process_memory_map.table)
- [specs/processes.table](specs/processes.table)
- [specs/utility/file.table](specs/utility/file.table)
- [tests/integration/tables/file.cpp](tests/integration/tables/file.cpp)
- [tests/integration/tables/processes.cpp](tests/integration/tables/processes.cpp)

</details>



This document describes how osquery interacts with the underlying operating system to access filesystems and retrieve OS-specific information. It covers osquery's cross-platform filesystem API, process information retrieval mechanisms, and how these components integrate with osquery's SQL interface.

## Filesystem API Overview

The Filesystem API in osquery provides a cross-platform abstraction layer that allows consistent access to files and directories regardless of the underlying operating system. This abstraction enables osquery tables to interact with files on Windows, macOS, and Linux using a uniform interface.

### Filesystem API Architecture

```mermaid
graph TD
    subgraph "Filesystem API"
        filesystem["filesystem.cpp"]
        fileops["fileops.h"]
        platform_file["PlatformFile"]
    end

    subgraph "Platform Implementations"
        win_impl["windows/fileops.cpp"]
        posix_impl["posix/fileops.cpp"]
    end

    filesystem ---> fileops
    fileops ---> platform_file
    platform_file -.-> win_impl
    platform_file -.-> posix_impl

    subgraph "Key Functions"
        read_file["readFile()"]
        write_file["writeTextFile()"]
        path_exists["pathExists()"]
        is_dir["isDirectory()"]
        list_dirs["listDirectoriesInDirectory()"]
        list_files["listFilesInDirectory()"]
    end

    filesystem --> read_file
    filesystem --> write_file
    filesystem --> path_exists
    filesystem --> is_dir
    filesystem --> list_dirs
    filesystem --> list_files
```

Sources: [osquery/filesystem/filesystem.cpp](), [osquery/filesystem/fileops.h](), [osquery/filesystem/windows/fileops.cpp](), [osquery/filesystem/posix/fileops.cpp]()

### Core Filesystem API Components

The filesystem API consists of several key components:

1. **PlatformFile Class**: A platform-agnostic file object that provides file I/O operations.
   - Handles file access across different operating systems
   - Provides methods for reading, writing, and seeking within files
   - Exposes file property queries (size, attributes, permissions)

2. **Core Filesystem Functions**: High-level utility functions for common file operations.

| Function | Purpose |
|----------|---------|
| `readFile()` | Reads file contents into a string or via a callback |
| `writeTextFile()` | Writes string content to a file with specified permissions |
| `pathExists()` | Checks if a file or directory exists at the specified path |
| `isDirectory()` | Determines if a path points to a directory |
| `isReadable()` | Checks if a file can be read by the current user |
| `isWritable()` | Checks if a file can be written to by the current user |
| `resolveFilePattern()` | Resolves glob patterns to matching file paths |
| `listFilesInDirectory()` | Lists files in a directory (optionally recursive) |
| `listDirectoriesInDirectory()` | Lists directories in a directory (optionally recursive) |

Sources: [osquery/filesystem/filesystem.cpp:110-240](), [osquery/filesystem/filesystem.cpp:448-516]()

### Platform-Specific Implementations

The Filesystem API is implemented differently on Windows and POSIX systems:

- **POSIX Implementation**: Uses standard POSIX APIs like `open()`, `read()`, `write()`, and `stat()`
- **Windows Implementation**: Uses Windows-specific APIs like `CreateFile()`, `ReadFile()`, and `GetFileAttributes()`

Both implementations are wrapped by the common `PlatformFile` class, which provides a consistent interface regardless of the underlying platform.

Sources: [osquery/filesystem/posix/fileops.cpp:31-247](), [osquery/filesystem/windows/fileops.cpp:706-776]()

## File Information Access

Osquery exposes file information through the `file` table, which allows querying file metadata such as permissions, size, timestamps, and more. This is implemented using the Filesystem API.

### File Information Flow

```mermaid
graph TD
    subgraph "OS File APIs"
        os_apis["Native File APIs"]
        posix_apis["POSIX: stat/lstat/access"]
        win_apis["Windows: GetFileAttributes/GetNamedSecurityInfo"]
    end

    os_apis --> posix_apis
    os_apis --> win_apis

    subgraph "osquery Filesystem API"
        fs_api["Cross-Platform API"]
        read_file["readFile()"]
        path_exists["pathExists()"]
        is_readable["isReadable()"]
        is_writable["isWritable()"]
    end

    posix_apis --> fs_api
    win_apis --> fs_api
    fs_api --> read_file
    fs_api --> path_exists
    fs_api --> is_readable
    fs_api --> is_writable

    subgraph "File Table Implementation"
        file_impl["file.cpp"]
        gen_file_posix["genFilePosix()"]
        gen_file_windows["genFileWindows()"]
    end

    fs_api --> file_impl
    file_impl --> gen_file_posix
    file_impl --> gen_file_windows

    subgraph "SQL Interface"
        file_table["file Table"]
        file_queries["SELECT * FROM file WHERE..."]
    end

    gen_file_posix --> file_table
    gen_file_windows --> file_table
    file_table --> file_queries
```

Sources: [osquery/tables/utility/file.cpp:260-474](), [osquery/filesystem/filesystem.cpp:274-285](), [osquery/filesystem/filesystem.cpp:242-272]()

### File Table Schema

The `file` table in osquery provides a rich set of information about files on the filesystem:

| Column | Description |
|--------|-------------|
| path   | Absolute file path |
| directory | Directory containing the file |
| filename | Name portion of the file path |
| size | Size of file in bytes |
| mode | Permission bits |
| mtime | Last modification time |
| atime | Last access time |
| ctime | Last status change time |
| uid | Owning user ID |
| gid | Owning group ID |
| type | File type (regular, directory, symlink, etc.) |

Additional platform-specific columns are available on Windows (file attributes, version information) and macOS (BSD flags).

Sources: [specs/utility/file.table:1-50]()

## Process Information Integration

Osquery accesses OS-specific process information through a platform-specific implementation that maps to a common SQL table structure. This integration varies significantly between operating systems.

### Process Information Flow

```mermaid
graph TD
    subgraph "OS Process Information"
        os_proc["OS Process Sources"]
        proc_fs["/proc Filesystem (Linux)"]
        darwin_api["proc_* APIs (Darwin)"]
        win_api["Process APIs (Windows)"]
    end

    os_proc --> proc_fs
    os_proc --> darwin_api
    os_proc --> win_api

    subgraph "Process Table Implementation"
        linux_impl["linux/processes.cpp"]
        darwin_impl["darwin/processes.cpp"]
        windows_impl["windows/processes.cpp"]
        
        get_procs["getProcList()"]
        gen_proc["genProcess()"]
        gen_mem["genProcessMemoryMap()"]
        gen_env["genProcessEnvs()"]
    end

    proc_fs --> linux_impl
    darwin_api --> darwin_impl
    win_api --> windows_impl
    
    linux_impl --> get_procs
    linux_impl --> gen_proc
    linux_impl --> gen_mem
    linux_impl --> gen_env
    
    darwin_impl --> get_procs
    darwin_impl --> gen_proc
    darwin_impl --> gen_mem
    darwin_impl --> gen_env

    subgraph "SQL Tables"
        proc_table["processes"]
        mem_table["process_memory_map"]
        env_table["process_envs"]
    end

    get_procs --> proc_table
    gen_proc --> proc_table
    gen_mem --> mem_table
    gen_env --> env_table
```

Sources: [osquery/tables/system/linux/processes.cpp](), [osquery/tables/system/darwin/processes.cpp](), [specs/processes.table](), [specs/process_memory_map.table]()

### Process Information Retrieval by Platform

#### Linux Process Information

On Linux, osquery primarily uses the `/proc` filesystem to gather process information:

1. **Process Listing**: Reads directory entries from `/proc` to enumerate processes
2. **Process Details**: Reads various files in each process directory:
   - `/proc/<pid>/stat` for basic process stats
   - `/proc/<pid>/status` for detailed status information
   - `/proc/<pid>/cmdline` for command-line arguments
   - `/proc/<pid>/exe` for the executable path
   - `/proc/<pid>/maps` for memory mapping information
   - `/proc/<pid>/environ` for environment variables
   - `/proc/<pid>/cgroup` for cgroup information

The Linux implementation uses the filesystem API extensively to read these files and parse their contents.

Sources: [osquery/tables/system/linux/processes.cpp:41-123](), [osquery/tables/system/linux/processes.cpp:159-172](), [osquery/tables/system/linux/processes.cpp:195-236]()

#### macOS Process Information

On macOS, osquery uses system API calls to gather process information:

1. **Process Listing**: Uses `proc_listpids()` to enumerate processes
2. **Process Details**: Uses various APIs:
   - `proc_pidinfo()` with `PROC_PIDTBSDINFO` for process stats
   - `proc_name()` for process name
   - `proc_pidpath()` for executable path
   - `proc_pid_rusage()` for resource usage stats
   - `task_for_pid()` and VM functions for memory maps
   - `sysctl()` with `KERN_PROCARGS2` for arguments and environment

The macOS implementation relies on system APIs rather than filesystem access for most process information.

Sources: [osquery/tables/system/darwin/processes.cpp:60-97](), [osquery/tables/system/darwin/processes.cpp:110-168](), [osquery/tables/system/darwin/processes.cpp:296-392]()

### Process Table Schema

The processes table offers a wealth of information about running processes:

| Column | Description |
|--------|-------------|
| pid | Process ID |
| name | Process name |
| path | Path to executed binary |
| cmdline | Complete command line |
| state | Process state (running, sleeping, etc.) |
| cwd | Current working directory |
| root | Process virtual root directory |
| uid/gid | User and group IDs |
| resident_size | Memory used by process (bytes) |
| total_size | Total virtual memory size |
| user_time | CPU time in user space (ms) |
| system_time | CPU time in kernel space (ms) |
| start_time | Process start time |
| parent | Parent process ID |
| on_disk | Whether the executable exists on disk |

Additional platform-specific columns are available on each operating system.

Sources: [specs/processes.table:1-51]()

## Integration with SQL Interface

The filesystem and process information APIs power multiple SQL tables in osquery. This allows users to query operating system information using SQL syntax.

### Example SQL Queries

```sql
-- List all files in a directory
SELECT * FROM file WHERE directory = '/etc';

-- Find files with specific permissions
SELECT path, mode FROM file WHERE path LIKE '/usr/bin/%' AND mode LIKE '%7%';

-- Get information about a specific process
SELECT * FROM processes WHERE name = 'osqueryd';

-- List process command lines containing a specific string
SELECT pid, name, cmdline FROM processes WHERE cmdline LIKE '%config%';

-- View process memory maps
SELECT * FROM process_memory_map WHERE pid = 1;

-- Find environment variables for a process
SELECT * FROM process_envs WHERE pid = 1 AND key = 'PATH';
```

The integration between OS-specific APIs and SQL tables allows for powerful querying capabilities, making complex system information easily accessible through SQL.

Sources: [specs/utility/file.table:46-50](), [specs/processes.table:53-55](), [specs/process_memory_map.table:15-17]()

## Common Use Cases

### Filesystem Integration Use Cases

1. **Security Monitoring**: Checking file permissions, ownership, and attributes for security compliance
2. **File Integrity Monitoring**: Tracking changes to critical system files
3. **Software Inventory**: Identifying installed software by scanning common installation directories
4. **Configuration Analysis**: Examining configuration files across the system

### Process Integration Use Cases

1. **Process Auditing**: Monitoring running processes for unusual activities
2. **Resource Usage Tracking**: Monitoring system resource usage by processes
3. **Malware Detection**: Identifying suspicious processes or memory patterns
4. **Application Monitoring**: Tracking application behavior and status

These integration points enable osquery to provide a comprehensive view of the system state for monitoring, security, and operational purposes.

Sources: [osquery/tables/system/tests/system_tables_tests.cpp:76-182](), [tests/integration/tables/file.cpp:137-225](), [tests/integration/tables/processes.cpp:29-114]()

---

