<!-- source: DeepWiki mcp.deepwiki.com · repo pr0v3rbs/FirmAE · page 8 Advanced Usage · fetched 2026-11-16 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [firmae.config](firmae.config)
- [run.sh](run.sh)

</details>



This page documents advanced usage patterns for FirmAE beyond the basic emulation workflow. It covers configuration options, specialized run modes, Docker integration for parallel analysis, debugging techniques, and customization options. For basic usage instructions, see [FirmAE Overview](#1) and [Installation and Setup](#2).

## Configuration Options and Arbitration Techniques

FirmAE uses several "arbitration techniques" to increase emulation success rates. These can be individually enabled or disabled in the `firmae.config` file. The configuration file also contains other important settings that affect emulation behavior.

```mermaid
flowchart TD
    subgraph "Arbitration Techniques"
        boot["FIRMAE_BOOT
        Modify bootloader parameters"]
        net["FIRMAE_NET
        Modify network settings"]
        nvram["FIRMAE_NVRAM
        Intercept NVRAM operations"]
        kernel["FIRMAE_KERNEL
        Use different kernel versions"]
        etc["FIRMAE_ETC
        Fix filesystem issues"]
    end
    
    config["/firmae.config File"] --> boot
    config --> net
    config --> nvram
    config --> kernel
    config --> etc
    
    boot --> emulation["Firmware Emulation"]
    net --> emulation
    nvram --> emulation
    kernel --> emulation
    etc --> emulation
    
    subgraph "Other Settings"
        timeout["TIMEOUT
        Time for initial log collection"]
        check_timeout["CHECK_TIMEOUT
        Time for connectivity checks"]
    end
    
    config --> timeout
    config --> check_timeout
    timeout --> emulation
    check_timeout --> emulation
```

Sources: [firmae.config:1-15](), [README.md:73-86]()

To enable or disable any arbitration technique, edit the `firmae.config` file and set the corresponding variable to `true` or `false`:

```
FIRMAE_BOOT=true   # Bootloader parameter modification
FIRMAE_NET=true    # Network settings modification
FIRMAE_NVRAM=true  # NVRAM operation interception
FIRMAE_KERNEL=true # Kernel version selection
FIRMAE_ETC=true    # Filesystem fixes
```

The timeout settings are automatically adjusted based on whether the `FIRMAE_ETC` option is enabled:
- With `FIRMAE_ETC=true`: `TIMEOUT=240` and `CHECK_TIMEOUT=360` seconds
- With `FIRMAE_ETC=false`: `TIMEOUT=60` and `CHECK_TIMEOUT=60` seconds

These timeout values control how long FirmAE waits during different phases of the emulation process.

## Advanced Run Modes

FirmAE provides several specialized run modes beyond the basic check mode described in the basic usage guide. These modes provide different levels of interaction and analysis capabilities.

```mermaid
flowchart TD
    firmware["Firmware Image"] --> |"run.sh"| modes
    
    subgraph "modes"
        check["Check Mode (-c, --check)
        Check connectivity and quit"]
        run["Run Mode (-r, --run)
        Run emulation (no quit)"]
        analyze["Analyze Mode (-a, --analyze)
        Check vulnerabilities"]
        debug["Debug Mode (-d, --debug)
        Interactive debugging"]
        boot["Boot Debug Mode (-b, --boot)
        Kernel boot debugging"]
    end
    
    check --> |"Success"| result["Emulation Result
    (web/network access)"]
    run --> |"Manual testing"| custom["Custom Testing/Analysis"]
    analyze --> |"analyses_all.sh"| vulns["Vulnerability Reports"]
    debug --> |"debug.py"| debugtools["Debug Console & Tools"]
    boot --> |"GDB"| kernel_debug["Kernel-level Debugging"]
```

Sources: [run.sh:1-13](), [README.md:27-69]()

### Run Mode (-r, --run)

Run mode starts the emulation and keeps it running for manual testing or custom analysis:

```
$ sudo ./run.sh -r <brand> <firmware>
```

This mode is useful when you need to:
- Manually test the emulated firmware's web interface
- Perform custom analysis not included in the standard analysis scripts
- Test modifications to the emulation environment

### Analyze Mode (-a, --analyze)

Analyze mode starts the emulation, checks for web access, and then runs vulnerability analysis scripts:

```
$ sudo ./run.sh -a <brand> <firmware>
```

This mode:
1. Extracts and emulates the firmware
2. Checks if web services are accessible
3. Runs `analyses_all.sh` to check for vulnerabilities
4. Automatically terminates the emulation when complete

Sources: [run.sh:239-263]()

### Debug Mode (-d, --debug)

Debug mode provides user-level debugging capabilities:

```
$ sudo ./run.sh -d <brand> <firmware>
```

This mode:
1. Starts the emulation and checks network connectivity
2. Launches the debug.py script for interactive debugging
3. Keeps the emulation running until manually terminated

Sources: [run.sh:265-283](), [README.md:55-63]()

### Boot Debug Mode (-b, --boot)

Boot debug mode enables kernel-level debugging during the boot process:

```
$ sudo ./run.sh -b <brand> <firmware>
```

This mode:
1. Starts QEMU with GDB server enabled
2. Allows you to connect with GDB for kernel debugging: `gdb-multiarch -q <kernel_path> -ex='target remote:1234'`
3. Is useful for troubleshooting kernel-related boot issues

Sources: [run.sh:290-298](), [README.md:65-69]()

## Docker Integration for Parallel Analysis

FirmAE provides Docker integration for isolated and parallel firmware analysis, which is particularly useful for analyzing multiple firmware images simultaneously.

```mermaid
flowchart TD
    subgraph "Host System"
        dockerhelper["docker-helper.py"] --> dockercmd["Docker Commands"]
        dockercmd --> containers
    end
    
    subgraph "containers"
        container1["Container 1
        (Firmware 1)"]
        container2["Container 2
        (Firmware 2)"]
        container3["Container 3
        (Firmware 3)"]
    end
    
    container1 --> |"Port mapping"| postgresql["PostgreSQL Database
    (172.17.0.1)"]
    container2 --> |"Port mapping"| postgresql
    container3 --> |"Port mapping"| postgresql
    
    subgraph "Volume Mounts"
        firmae["/work/FirmAE"]
        firmware["/work/firmwares"]
    end
    
    firmware --> container1
    firmware --> container2
    firmware --> container3
    firmae --> container1
    firmae --> container2
    firmae --> container3
```

Sources: [README.md:88-108](), [firmae.config:17-23]()

### Setting Up Docker Environment

Before using Docker with FirmAE, you need to prepare the Docker image:

```
$ ./docker-init.sh
```

This creates a Docker image with all necessary dependencies for FirmAE.

### Docker Parallel Mode

The docker-helper.py script provides options for running emulation and analysis in Docker containers:

```
$ ./docker-helper.py -ec <brand> <firmware>  # Check emulation only
$ ./docker-helper.py -ea <brand> <firmware>  # Emulate and analyze
```

This allows you to:
- Run multiple firmware analyses in parallel
- Isolate each analysis in its own container
- Share results through the host's PostgreSQL database

Sources: [README.md:97-101]()

### Docker Debug Mode

After successful emulation, you can debug a firmware in a Docker container:

```
$ ./docker-helper.py -ed <firmware>
```

This launches a container with the debug environment for the specified firmware.

Sources: [README.md:105-108]()

## Customizing FirmAE for Specific Architectures

FirmAE supports multiple CPU architectures with architecture-specific settings and kernels. You can customize these settings for specific firmware types.

```mermaid
flowchart LR
    subgraph "Architecture Detection"
        extractor["extractor.py"] --> getArch["getArch.py"]
        getArch --> |"Determines"| arch["Architecture Type"]
    end
    
    arch --> |"armel"| arm["ARM Emulation
    (run.armel.sh)"]
    arch --> |"mipseb"| mipsbe["MIPS Big-Endian Emulation
    (run.mipseb.sh)"]
    arch --> |"mipsel"| mipsle["MIPS Little-Endian Emulation
    (run.mipsel.sh)"]
    
    subgraph "Architecture-Specific Settings"
        kernel["Kernel Selection"] 
        machine["QEMU Machine Type"]
        disk["Disk Device Path"]
    end
    
    arm --> kernel
    arm --> machine
    arm --> disk
    mipsbe --> kernel
    mipsbe --> machine
    mipsbe --> disk
    mipsle --> kernel
    mipsle --> machine
    mipsle --> disk
```

Sources: [firmae.config:96-223]()

### Kernel Selection Options

FirmAE provides different kernel options for different architectures, controlled by the `FIRMAE_KERNEL` setting:

| Architecture | When `FIRMAE_KERNEL=true` | When `FIRMAE_KERNEL=false` |
|--------------|--------------------------|---------------------------|
| armel        | zImage.armel             | zImage.armel              |
| mipseb       | vmlinux.mipseb.4         | vmlinux.mipseb.2          |
| mipsel       | vmlinux.mipsel.4         | vmlinux.mipsel.2          |

Using different kernels can help when the default kernel is incompatible with certain firmware images.

Sources: [firmae.config:96-118](), [firmae.config:120-148]()

### QEMU Machine Types

FirmAE uses different QEMU machine types for different architectures:

| Architecture | QEMU Machine Type |
|--------------|------------------|
| armel        | virt             |
| mipseb       | malta            |
| mipsel       | malta            |

Sources: [firmae.config:203-223]()

## Advanced Debugging Techniques

FirmAE provides several advanced debugging techniques beyond the basic debug mode.

```mermaid
flowchart TD
    subgraph "Debugging Entry Points"
        rundebug["run.sh -d
        User-level debugging"]
        runboot["run.sh -b
        Kernel-level debugging"]
    end
    
    rundebug --> debugpy["debug.py"]
    runboot --> gdb["GDB Connection
    (port 1234)"]
    
    debugpy --> |"Provides"| utils["Debugging Utilities"]
    gdb --> |"Provides"| kerneldebug["Kernel Debugging Tools"]
    
    subgraph "utils"
        console["Interactive Console"]
        network["Network Tools"]
        filesystem["Filesystem Access"]
    end
    
    subgraph "kerneldebug"
        breakpoints["Breakpoints"]
        stacktrace["Stack Traces"]
        memoryview["Memory Inspection"]
    end
```

Sources: [run.sh:265-298](), [README.md:55-69]()

### Kernel Boot Debugging

For low-level kernel debugging:

1. Start FirmAE in boot debug mode:
   ```
   $ sudo ./run.sh -b <brand> <firmware>
   ```

2. In another terminal, connect with GDB:
   ```
   $ gdb-multiarch -q <kernel_path> -ex='target remote:1234'
   ```

3. Use GDB commands to set breakpoints, examine memory, etc.

This approach is particularly useful for:
- Debugging kernel panics or boot failures
- Understanding firmware-specific kernel modifications
- Investigating hardware initialization issues

### Custom Analysis Integration

FirmAE's run mode allows integration with custom analysis tools:

1. Start FirmAE in run mode:
   ```
   $ sudo ./run.sh -r <brand> <firmware>
   ```

2. Note the IP address assigned to the emulated firmware

3. Run your custom analysis scripts against that IP address

This approach allows you to:
- Integrate FirmAE with other security tools
- Perform specialized analyses not included in the standard toolkit
- Develop new vulnerability detection methods

## Working with Multiple Firmware Images

FirmAE can process multiple firmware images in batch mode, either directly or through Docker.

```mermaid
flowchart TD
    firmware_dir["Firmware Directory"] --> run["run.sh"]
    run --> |"Processes each file"| emulation["Sequential Emulation"]
    
    firmware_dir --> dockerhelper["docker-helper.py"]
    dockerhelper --> |"Spawns containers"| parallel["Parallel Emulation"]
    
    emulation --> results["Results Directory"]
    parallel --> results
    
    subgraph "Processing Options"
        check["Check Mode Only"]
        analyze["Full Analysis"]
    end
    
    check --> emulation
    analyze --> emulation
    check --> parallel
    analyze --> parallel
```

Sources: [run.sh:305-322]()

### Batch Processing with run.sh

To process multiple firmware images sequentially:

```
$ sudo ./run.sh -c <brand> <firmware_directory>
$ sudo ./run.sh -a <brand> <firmware_directory>
```

This will:
1. Find all files in the specified directory
2. Process each file as a separate firmware image
3. Create separate scratch directories for each image

Note: Debug mode (-d) does not support directory input and requires a specific firmware file.

Sources: [run.sh:305-322]()

### Parallel Processing with Docker

For parallel processing:

```
$ ./docker-helper.py -ec <brand> <firmware_directory>
$ ./docker-helper.py -ea <brand> <firmware_directory>
```

This will:
1. Launch multiple Docker containers in parallel
2. Process firmware images simultaneously
3. Significantly reduce total processing time for large firmware sets

## Performance Tuning and Resource Management

When working with multiple firmware images or resource-intensive analyses, consider these performance optimizations:

1. **Adjust timeouts** in firmae.config:
   - Lower timeouts for faster processing when emulation is known to succeed quickly
   - Increase timeouts for complex firmware that needs more boot time

2. **Selective arbitration**:
   - Disable unnecessary arbitration techniques for faster processing
   - For example, if NVRAM issues are not expected: `FIRMAE_NVRAM=false`

3. **Docker resource limits**:
   - When running multiple containers, set appropriate CPU and memory limits
   - Example: `docker run --cpus=2 --memory=4g ...`

4. **Filesystem options**:
   - Use SSD storage for the scratch directory to improve I/O performance
   - Consider using a RAM disk for temporary files if sufficient memory is available

These adjustments can significantly improve throughput when analyzing large firmware collections.

Sources: [firmae.config:1-15]()

---

