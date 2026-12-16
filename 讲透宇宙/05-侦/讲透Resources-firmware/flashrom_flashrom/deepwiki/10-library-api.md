<!-- source: DeepWiki mcp.deepwiki.com · repo flashrom/flashrom · page 10 Library API · fetched 2026-11-16 -->

# Library API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libflashrom.h](include/libflashrom.h)
- [libflashrom.c](libflashrom.c)
- [libflashrom.map](libflashrom.map)
- [tests/libflashrom.c](tests/libflashrom.c)
- [writeprotect.c](writeprotect.c)

</details>



## Introduction

The libflashrom API provides programmatic access to the flashrom functionality, allowing developers to integrate flash ROM operations into their own applications. This page documents the libflashrom interface, its main components, and usage patterns.

The API is organized into logical functional groups that handle different aspects of flash operations, from programmer setup to chip operations and write protection.

Sources: [include/libflashrom.h:19-655](), [libflashrom.c:1-666]()

## API Overview

```mermaid
classDiagram
    class "libflashrom API" {
        +Initialization
        +Logging
        +Querying
        +Programmer Management
        +Flash Operations
        +Layout Management
        +Write Protection
    }
    
    class "Initialization" {
        +flashrom_init()
        +flashrom_shutdown()
    }
    
    class "Logging" {
        +flashrom_set_log_level()
        +flashrom_set_log_callback()
        +flashrom_set_log_callback_v2()
    }
    
    class "Querying" {
        +flashrom_version_info()
        +flashrom_supported_programmers()
        +flashrom_supported_flash_chips()
        +flashrom_supported_boards()
        +flashrom_supported_chipsets()
    }
    
    class "Programmer Management" {
        +flashrom_programmer_init()
        +flashrom_programmer_shutdown()
    }
    
    class "Flash Operations" {
        +flashrom_flash_probe()
        +flashrom_flash_getsize()
        +flashrom_flash_erase()
        +flashrom_flash_release()
        +flashrom_flag_set()
        +flashrom_flag_get()
        +flashrom_image_read()
        +flashrom_image_write()
        +flashrom_image_verify()
    }
    
    class "Layout Management" {
        +flashrom_layout_new()
        +flashrom_layout_read_from_ifd()
        +flashrom_layout_read_fmap_from_rom()
        +flashrom_layout_read_fmap_from_buffer()
        +flashrom_layout_add_region()
        +flashrom_layout_include_region()
        +flashrom_layout_exclude_region()
        +flashrom_layout_get_region_range()
        +flashrom_layout_release()
        +flashrom_layout_set()
    }
    
    class "Write Protection" {
        +flashrom_wp_cfg_new()
        +flashrom_wp_cfg_release()
        +flashrom_wp_set_mode()
        +flashrom_wp_get_mode()
        +flashrom_wp_set_range()
        +flashrom_wp_get_range()
        +flashrom_wp_read_cfg()
        +flashrom_wp_write_cfg()
        +flashrom_wp_get_available_ranges()
        +flashrom_wp_ranges_get_count()
        +flashrom_wp_ranges_get_range()
        +flashrom_wp_ranges_release()
    }
    
    "libflashrom API" --> "Initialization"
    "libflashrom API" --> "Logging"
    "libflashrom API" --> "Querying"
    "libflashrom API" --> "Programmer Management"
    "libflashrom API" --> "Flash Operations"
    "libflashrom API" --> "Layout Management"
    "libflashrom API" --> "Write Protection"
```

Sources: [include/libflashrom.h:38-653](), [libflashrom.map:1-50]()

## Library Workflow

The typical workflow when using the libflashrom API:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Lib as "libflashrom"
    participant Prog as "Programmer Hardware"
    participant Chip as "Flash Chip"
    
    App->>Lib: flashrom_init()
    App->>Lib: flashrom_set_log_callback()
    
    App->>Lib: flashrom_programmer_init()
    Lib->>Prog: Initialize hardware
    
    App->>Lib: flashrom_flash_probe()
    Lib->>Prog: Command operations
    Prog->>Chip: Probe signals
    Chip-->>Prog: Identification data
    Prog-->>Lib: Results
    Lib-->>App: flashctx
    
    Note over App,Lib: Optional Layout Setup
    App->>Lib: flashrom_layout_new()
    App->>Lib: flashrom_layout_add_region()
    App->>Lib: flashrom_layout_set()
    
    Note over App,Lib: Flash Operations
    App->>Lib: flashrom_image_read()/write()/verify()
    Lib->>Prog: Command operations
    Prog->>Chip: Read/Write/Verify
    Chip-->>Prog: Data/Status
    Prog-->>Lib: Results
    Lib-->>App: Operation results
    
    App->>Lib: flashrom_flash_release()
    App->>Lib: flashrom_programmer_shutdown()
    App->>Lib: flashrom_shutdown()
```

Sources: [libflashrom.c:39-666]()

## Initialization and Shutdown

Initialize and clean up the libflashrom library:

```c
/* Initialize the library */
int flashrom_init(int perform_selfcheck);

/* Shutdown the library */
int flashrom_shutdown(void);
```

- The `perform_selfcheck` parameter enables internal self-tests if non-zero
- Both functions return 0 on success

Sources: [libflashrom.c:39-49]()

## Logging System

The library provides a flexible logging system with callback support:

```c
/* Set log level */
void flashrom_set_log_level(enum flashrom_log_level level);

/* Set log callback (original version) */
void flashrom_set_log_callback(flashrom_log_callback *log_callback);

/* Set log callback (enhanced version with user data) */
void flashrom_set_log_callback_v2(flashrom_log_callback_v2 *log_callback, void* user_data);
```

Log levels from lowest to highest verbosity:
- `FLASHROM_MSG_ERROR` - Error messages
- `FLASHROM_MSG_WARN` - Warning messages
- `FLASHROM_MSG_INFO` - Informational messages (default)
- `FLASHROM_MSG_DEBUG` - Debug messages
- `FLASHROM_MSG_DEBUG2` - Verbose debug messages
- `FLASHROM_MSG_SPEW` - Extremely verbose debug messages

Sources: [libflashrom.c:51-115](), [include/libflashrom.h:51-102]()

## Progress Reporting

Functions for setting up progress reporting callbacks:

```c
/* Set progress callback (deprecated version) */
void flashrom_set_progress_callback(
    struct flashrom_flashctx *flashctx,
    flashrom_progress_callback *progress_callback,
    struct flashrom_progress *progress_state);

/* Set progress callback (enhanced version) */
void flashrom_set_progress_callback_v2(
    struct flashrom_flashctx *flashctx,
    flashrom_progress_callback_v2 *progress_callback,
    void *user_data);
```

The progress reporting system provides updates during long-running operations with the following stages:
- `FLASHROM_PROGRESS_READ` - Reading from flash
- `FLASHROM_PROGRESS_WRITE` - Writing to flash
- `FLASHROM_PROGRESS_ERASE` - Erasing flash

Sources: [libflashrom.c:117-190](), [include/libflashrom.h:104-147]()

## Querying Functions

Functions to retrieve information about supported components:

```c
/* Get flashrom version */
const char *flashrom_version_info(void);

/* Get list of supported programmers */
const char **flashrom_supported_programmers(void);

/* Get list of supported flash chips */
struct flashrom_flashchip_info *flashrom_supported_flash_chips(void);

/* Get list of supported mainboards */
struct flashrom_board_info *flashrom_supported_boards(void);

/* Get list of supported chipsets */
struct flashrom_chipset_info *flashrom_supported_chipsets(void);

/* Free memory allocated by libflashrom functions */
int flashrom_data_free(void *const p);
```

These functions return allocated memory that must be freed using `flashrom_data_free()` when no longer needed.

Sources: [libflashrom.c:192-307](), [include/libflashrom.h:154-224]()

## Programmer Management

Functions to initialize and shut down programmer hardware:

```c
/* Initialize a programmer */
int flashrom_programmer_init(
    struct flashrom_programmer **flashprog, 
    const char *prog_name, 
    const char *prog_params);

/* Shutdown a programmer */
int flashrom_programmer_shutdown(struct flashrom_programmer *flashprog);
```

The `prog_name` parameter specifies which programmer to use (e.g., "internal", "serprog", "ft2232_spi", etc.), and `prog_params` provides configuration parameters specific to that programmer.

Sources: [libflashrom.c:310-330](), [include/libflashrom.h:232-254]()

## Flash Chip Operations

```mermaid
flowchart TD
    subgraph "Flash Chip API Flow"
        Init["flashrom_programmer_init()"]
        Probe["flashrom_flash_probe()"]
        
        subgraph "Optional Layout Management"
            Layout["flashrom_layout_new()"]
            AddRegion["flashrom_layout_add_region()"]
            SetLayout["flashrom_layout_set()"]
        end
        
        subgraph "Operations"
            Read["flashrom_image_read()"]
            Write["flashrom_image_write()"]
            Verify["flashrom_image_verify()"]
            Erase["flashrom_flash_erase()"]
        end
        
        Release["flashrom_flash_release()"]
        Shutdown["flashrom_programmer_shutdown()"]
        
        Init --> Probe
        Probe --> Layout
        Layout --> AddRegion
        AddRegion --> SetLayout
        SetLayout --> Operations
        Probe --> Operations
        Operations --> Release
        Release --> Shutdown
    end
```

Core functions for working with flash chips:

```c
/* Probe for a flash chip */
int flashrom_flash_probe(
    struct flashrom_flashctx **flashctx, 
    const struct flashrom_programmer *flashprog, 
    const char *chip_name);

/* Get size of the flash chip in bytes */
size_t flashrom_flash_getsize(const struct flashrom_flashctx *flashctx);

/* Erase the flash chip */
int flashrom_flash_erase(struct flashrom_flashctx *flashctx);

/* Free flash context */
void flashrom_flash_release(struct flashrom_flashctx *flashctx);
```

Additional functions for operations on flash chips:

```c
/* Set flash operation flag */
void flashrom_flag_set(
    struct flashrom_flashctx *flashctx, 
    enum flashrom_flag flag, 
    bool value);

/* Get flash operation flag */
bool flashrom_flag_get(
    const struct flashrom_flashctx *flashctx, 
    enum flashrom_flag flag);

/* Read image from flash */
int flashrom_image_read(
    struct flashrom_flashctx *flashctx, 
    void *buffer, 
    size_t buffer_len);

/* Write image to flash */
int flashrom_image_write(
    struct flashrom_flashctx *flashctx, 
    void *buffer, 
    size_t buffer_len, 
    const void *refbuffer);

/* Verify image against flash */
int flashrom_image_verify(
    struct flashrom_flashctx *flashctx, 
    const void *buffer, 
    size_t buffer_len);
```

Available flags that can be set with `flashrom_flag_set()`:
- `FLASHROM_FLAG_FORCE` - Force operations that might be dangerous
- `FLASHROM_FLAG_FORCE_BOARDMISMATCH` - Force operations despite board mismatch
- `FLASHROM_FLAG_VERIFY_AFTER_WRITE` - Verify content after writing
- `FLASHROM_FLAG_VERIFY_WHOLE_CHIP` - Verify entire chip, not just written parts
- `FLASHROM_FLAG_SKIP_UNREADABLE_REGIONS` - Skip regions that can't be read
- `FLASHROM_FLAG_SKIP_UNWRITABLE_REGIONS` - Skip regions that can't be written

Sources: [libflashrom.c:332-405](), [include/libflashrom.h:262-385]()

## Layout Management

Functions for creating and managing flash layouts:

```c
/* Create a new layout */
int flashrom_layout_new(struct flashrom_layout **layout);

/* Read layout from Intel flash descriptor */
int flashrom_layout_read_from_ifd(
    struct flashrom_layout **layout, 
    struct flashrom_flashctx *flashctx, 
    const void *dump, 
    size_t len);

/* Read layout from fmap in ROM */
int flashrom_layout_read_fmap_from_rom(
    struct flashrom_layout **layout,
    struct flashrom_flashctx *flashctx, 
    size_t offset, 
    size_t length);

/* Read layout from fmap in buffer */
int flashrom_layout_read_fmap_from_buffer(
    struct flashrom_layout **layout,
    struct flashrom_flashctx *flashctx, 
    const uint8_t *buffer, 
    size_t len);

/* Add a region to a layout */
int flashrom_layout_add_region(
    struct flashrom_layout *layout, 
    size_t start, 
    size_t end, 
    const char *name);

/* Include a named region */
int flashrom_layout_include_region(
    struct flashrom_layout *layout, 
    const char *name);

/* Exclude a named region */
int flashrom_layout_exclude_region(
    struct flashrom_layout *layout,

    const char *name);

/* Get a region's range */
int flashrom_layout_get_region_range(
    struct flashrom_layout *layout, 
    const char *name,
    unsigned int *start, 
    unsigned int *len);

/* Free a layout */
void flashrom_layout_release(struct flashrom_layout *layout);

/* Set layout for a flash context */
void flashrom_layout_set(
    struct flashrom_flashctx *flashctx, 
    const struct flashrom_layout *layout);
```

Layouts define regions within a flash chip that can be operated on independently.

Sources: [libflashrom.c:407-574](), [include/libflashrom.h:392-518]()

## Write Protection

```mermaid
classDiagram
    class "Write Protection API" {
        +Configuration
        +Range Management
        +Chip Operations
    }
    
    class "Configuration" {
        +flashrom_wp_cfg_new()
        +flashrom_wp_cfg_release()
        +flashrom_wp_set_mode()
        +flashrom_wp_get_mode()
        +flashrom_wp_set_range()
        +flashrom_wp_get_range()
    }
    
    class "Range Management" {
        +flashrom_wp_get_available_ranges()
        +flashrom_wp_ranges_get_count()
        +flashrom_wp_ranges_get_range()
        +flashrom_wp_ranges_release()
    }
    
    class "Chip Operations" {
        +flashrom_wp_read_cfg()
        +flashrom_wp_write_cfg()
    }
    
    class "flashrom_wp_cfg" {
        -Range range
        -Mode mode
    }
    
    class "flashrom_wp_ranges" {
        -Count count
        -Ranges[] ranges
    }
    
    "Write Protection API" --> "Configuration"
    "Write Protection API" --> "Range Management"
    "Write Protection API" --> "Chip Operations"
    "Configuration" --> "flashrom_wp_cfg"
    "Range Management" --> "flashrom_wp_ranges"
```

The write protection API provides methods to configure and manage write protection features of flash chips:

```c
/* Create a new WP configuration */
enum flashrom_wp_result flashrom_wp_cfg_new(struct flashrom_wp_cfg **cfg);

/* Free a WP configuration */
void flashrom_wp_cfg_release(struct flashrom_wp_cfg *cfg);

/* Set protection mode */
void flashrom_wp_set_mode(struct flashrom_wp_cfg *cfg, enum flashrom_wp_mode mode);

/* Get protection mode */
enum flashrom_wp_mode flashrom_wp_get_mode(const struct flashrom_wp_cfg *cfg);

/* Set protection range */
void flashrom_wp_set_range(struct flashrom_wp_cfg *cfg, size_t start, size_t len);

/* Get protection range */
void flashrom_wp_get_range(size_t *start, size_t *len, const struct flashrom_wp_cfg *cfg);

/* Read WP configuration from chip */
enum flashrom_wp_result flashrom_wp_read_cfg(struct flashrom_wp_cfg *cfg, struct flashrom_flashctx *flash);

/* Write WP configuration to chip */
enum flashrom_wp_result flashrom_wp_write_cfg(struct flashrom_flashctx *flash, const struct flashrom_wp_cfg *cfg);

/* Get available WP ranges */
enum flashrom_wp_result flashrom_wp_get_available_ranges(struct flashrom_wp_ranges **ranges, struct flashrom_flashctx *flash);

/* Get number of available ranges */
size_t flashrom_wp_ranges_get_count(const struct flashrom_wp_ranges *ranges);

/* Get a specific range from range list */
enum flashrom_wp_result flashrom_wp_ranges_get_range(size_t *start, size_t *len, const struct flashrom_wp_ranges *ranges, unsigned int index);

/* Free range list */
void flashrom_wp_ranges_release(struct flashrom_wp_ranges *ranges);
```

Available write protection modes:
- `FLASHROM_WP_MODE_DISABLED` - Write protection disabled
- `FLASHROM_WP_MODE_HARDWARE` - Hardware write protection (via /WP pin)
- `FLASHROM_WP_MODE_POWER_CYCLE` - Protection until power cycle
- `FLASHROM_WP_MODE_PERMANENT` - Permanent write protection

Write protection result codes:
- `FLASHROM_WP_OK` - Operation successful
- `FLASHROM_WP_ERR_CHIP_UNSUPPORTED` - Chip doesn't support write protection
- `FLASHROM_WP_ERR_READ_FAILED` - Failed to read from chip
- `FLASHROM_WP_ERR_WRITE_FAILED` - Failed to write to chip
- `FLASHROM_WP_ERR_VERIFY_FAILED` - Failed to verify changes
- `FLASHROM_WP_ERR_RANGE_UNSUPPORTED` - Requested range not supported
- `FLASHROM_WP_ERR_MODE_UNSUPPORTED` - Requested mode not supported
- `FLASHROM_WP_ERR_RANGE_LIST_UNAVAILABLE` - Can't get available ranges
- `FLASHROM_WP_ERR_UNSUPPORTED_STATE` - Chip in unsupported state
- `FLASHROM_WP_ERR_OTHER` - Unspecified error

Sources: [libflashrom.c:576-665](), [writeprotect.c:1-626](), [include/libflashrom.h:527-651]()

## Example Usage

Here's a simplified example demonstrating basic usage of the libflashrom API:

```c
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "libflashrom.h"

/* Example log callback */
static int my_log_callback(enum flashrom_log_level level, const char *format, va_list args) {
    vfprintf(stderr, format, args);
    return 0;
}

int main(void) {
    struct flashrom_programmer *prog = NULL;
    struct flashrom_flashctx *flash = NULL;
    int ret = 0;
    
    /* Initialize library */
    if ((ret = flashrom_init(1))) {
        fprintf(stderr, "flashrom_init failed\n");
        return ret;
    }
    
    /* Set up logging */
    flashrom_set_log_callback(my_log_callback);
    flashrom_set_log_level(FLASHROM_MSG_INFO);
    
    /* Initialize programmer */
    if ((ret = flashrom_programmer_init(&prog, "internal", NULL))) {
        fprintf(stderr, "Failed to initialize programmer\n");
        goto cleanup_init;
    }
    
    /* Probe for flash chip (autodetect) */
    if ((ret = flashrom_flash_probe(&flash, prog, NULL))) {
        fprintf(stderr, "Failed to probe flash\n");
        goto cleanup_prog;
    }
    
    /* Enable verification */
    flashrom_flag_set(flash, FLASHROM_FLAG_VERIFY_AFTER_WRITE, true);
    
    /* Get flash size and allocate buffer */
    size_t flash_size = flashrom_flash_getsize(flash);
    void *buffer = malloc(flash_size);
    if (!buffer) {
        fprintf(stderr, "Failed to allocate memory\n");
        ret = 1;
        goto cleanup_flash;
    }
    
    /* Read flash to buffer */
    if ((ret = flashrom_image_read(flash, buffer, flash_size))) {
        fprintf(stderr, "Failed to read flash\n");
        goto cleanup_buffer;
    }
    
    printf("Successfully read %zu bytes from flash\n", flash_size);
    
    /* Cleanup */
cleanup_buffer:
    free(buffer);
cleanup_flash:
    flashrom_flash_release(flash);
cleanup_prog:
    flashrom_programmer_shutdown(prog);
cleanup_init:
    flashrom_shutdown();
    
    return ret;
}
```

This example demonstrates initializing the library, setting up logging, initializing a programmer, probing for a flash chip, reading its contents, and proper cleanup.

Sources: [tests/libflashrom.c:1-99]()

---

