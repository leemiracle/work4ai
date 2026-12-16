<!-- source: DeepWiki mcp.deepwiki.com · repo opencart/opencart · page 11 Admin Tools · fetched 2026-11-17 -->

# Admin Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [upload/admin/controller/common/filemanager.php](upload/admin/controller/common/filemanager.php)
- [upload/admin/controller/tool/backup.php](upload/admin/controller/tool/backup.php)
- [upload/admin/controller/tool/menu.php](upload/admin/controller/tool/menu.php)
- [upload/admin/controller/tool/upgrade.php](upload/admin/controller/tool/upgrade.php)
- [upload/admin/language/en-gb/tool/backup.php](upload/admin/language/en-gb/tool/backup.php)
- [upload/admin/language/en-gb/tool/menu.php](upload/admin/language/en-gb/tool/menu.php)
- [upload/admin/language/en-gb/tool/upgrade.php](upload/admin/language/en-gb/tool/upgrade.php)
- [upload/admin/model/tool/menu.php](upload/admin/model/tool/menu.php)
- [upload/admin/view/template/common/filemanager.twig](upload/admin/view/template/common/filemanager.twig)
- [upload/admin/view/template/common/filemanager_list.twig](upload/admin/view/template/common/filemanager_list.twig)
- [upload/admin/view/template/tool/backup.twig](upload/admin/view/template/tool/backup.twig)
- [upload/admin/view/template/tool/backup_history.twig](upload/admin/view/template/tool/backup_history.twig)
- [upload/admin/view/template/tool/menu.twig](upload/admin/view/template/tool/menu.twig)
- [upload/admin/view/template/tool/menu_form.twig](upload/admin/view/template/tool/menu_form.twig)
- [upload/admin/view/template/tool/menu_list.twig](upload/admin/view/template/tool/menu_list.twig)
- [upload/admin/view/template/tool/upgrade.twig](upload/admin/view/template/tool/upgrade.twig)

</details>



## Purpose and Scope

This document provides a high-level overview of the administrative tools in OpenCart used for system maintenance, file management, and security configuration. These tools enable store administrators to perform critical backend operations—such as database backups, core upgrades, and asset management—through the web interface.

For specific details about backup and upgrade processes, see [Backup and Upgrade](#11.1). For in-depth documentation on managing images and assets, see [File Management](#11.2).

## Overview of Admin Tools

OpenCart’s administrative suite is divided into functional modules handled by specific controllers in the `admin` application. These tools bridge the gap between the web interface and the underlying server file system and database.

### System Maintenance and File Operations
The following diagram maps the primary administrative controllers to their respective functional domains within the codebase:

```mermaid
graph TD
    subgraph "Admin Tool Controllers"
        FILE["Common\FileManager"]
        BACKUP["Tool\Backup"]
        UPGRADE["Tool\Upgrade"]
        SECURITY["Common\Security"]
    end

    subgraph "Code Entities & Routes"
        FILE_C["admin/controller/common/filemanager.php"]
        BACKUP_C["admin/controller/tool/backup.php"]
        UPGRADE_C["admin/controller/tool/upgrade.php"]
        SECURITY_C["admin/controller/common/security.php"]
    end

    subgraph "Filesystem & Data"
        IMG_DIR["DIR_IMAGE . 'catalog/'"]
        BK_DIR["DIR_STORAGE . 'backup/'"]
        INST_DIR["DIR_OPENCART . 'install/'"]
        DB["Database Tables"]
    end

    FILE -- "manages" --> FILE_C
    FILE_C -- "reads" --> IMG_DIR
    
    BACKUP -- "manages" --> BACKUP_C
    BACKUP_C -- "exports" --> DB
    BACKUP_C -- "saves to" --> BK_DIR

    UPGRADE -- "manages" --> UPGRADE_C
    UPGRADE_C -- "replaces" --> INST_DIR

    SECURITY -- "manages" --> SECURITY_C
    SECURITY_C -- "deletes" --> INST_DIR
```
Sources:
- [upload/admin/controller/common/filemanager.php:10-10]()
- [upload/admin/controller/tool/backup.php:8-8]()
- [upload/admin/controller/tool/upgrade.php:19-19]()
- [upload/admin/controller/common/security.php:10-10]()

## System Maintenance Tools

### Backup and Restore
The backup system allows administrators to export specific database tables into `.sql` files. It utilizes a task-based approach for execution to handle potentially large datasets without timing out the web request. The `Backup` controller [upload/admin/controller/tool/backup.php:8-8]() handles the UI and initiates the backup/restore tasks.

*   **Export:** Users select tables (excluding sensitive user/session tables by default) [upload/admin/controller/tool/backup.php:38-45](). The `getTables()` method in `model_tool_backup` retrieves available tables [upload/admin/controller/tool/backup.php:51-51]().
*   **Tasks:** Operations are offloaded to the task system using `task/system/backup` and `task/system/restore` actions [upload/admin/controller/tool/backup.php:173-180](), [upload/admin/controller/tool/backup.php:220-223]().
*   **Storage:** Backups are stored in `DIR_STORAGE . 'backup/'` [upload/admin/controller/tool/backup.php:91-91]().
*   **Upload:** SQL backup files can also be uploaded via the `upload()` method [upload/admin/controller/tool/backup.php:242-276]().

For details, see [Backup and Upgrade](#11.1).

### Upgrade System
The upgrade tool facilitates moving to newer versions of OpenCart by communicating with the official OpenCart server. The `Upgrade` controller [upload/admin/controller/tool/upgrade.php:19-19]() manages the upgrade process.

*   **Version Check:** Compares the current `VERSION` constant against the API response from `OPENCART_SERVER` [upload/admin/controller/tool/upgrade.php:42-45]().
*   **Download:** The `download()` method fetches the latest `.zip` archive from GitHub [upload/admin/controller/tool/upgrade.php:93-147]().
*   **Install:** The `install()` method extracts the `upload/install/` directory from the downloaded zip and copies files to the appropriate locations, then redirects to the web-based upgrade wizard [upload/admin/controller/tool/upgrade.php:156-240]().

For details, see [Backup and Upgrade](#11.1).

## File Management Tools

### File Manager
The File Manager is a specialized controller (`Common\FileManager`) [upload/admin/controller/common/filemanager.php:10-10]() used for browsing and uploading images to the `image/catalog/` directory [upload/admin/controller/common/filemanager.php:67-67]().

*   **Interface:** Provides a modal-based UI for selecting product and category images [upload/admin/view/template/common/filemanager.twig:1-12](). The `index()` method renders the main file manager view [upload/admin/controller/common/filemanager.php:16-48](), while `list()` and `getList()` handle directory and file listings [upload/admin/controller/common/filemanager.php:55-60](), [upload/admin/controller/common/filemanager.php:66-252]().
*   **Validation:** Restricts uploads based on `config_file_max_size` and allowed extensions like `jpg`, `png`, and `webp` [upload/admin/controller/common/filemanager.php:19-21](), [upload/admin/controller/common/filemanager.php:102-110]().
*   **Image Resizing:** Utilizes `model_tool_image->resize()` to generate thumbnails for display [upload/admin/controller/common/filemanager.php:157-162]().

For details, see [File Management](#11.2).

## Security Tools

### Security Notifications
The `Common\Security` controller performs environment checks to ensure the installation is hardened. It alerts the administrator if the `install/` directory still exists or if the `storage/` directory is within the public web root [upload/admin/controller/common/security.php:44-55]().

```mermaid
sequenceDiagram
    participant U as Admin User
    participant S as Common\Security::getList
    participant F as Filesystem
    
    U->>S: Access Dashboard
    S->>F: is_dir(DIR_OPENCART . 'install/')
    F-->>S: exists
    S->>F: DIR_STORAGE == DIR_SYSTEM . 'storage/'
    F-->>S: is_public
    S-->>U: Show "Important Security Notification!" Modal
```
Sources:
- [upload/admin/controller/common/security.php:42-111]()
- [upload/admin/view/template/common/security_list.twig:1-5]()

### Security Hardening Actions
The security tool provides automated actions to resolve common vulnerabilities:
*   **Delete Install:** Calls `oc_directory_delete` on the installation folder [upload/admin/controller/common/security.php:137-137]().
*   **Move Storage:** Moves the `storage/` directory to a non-public path and updates `config.php` and `admin/config.php` [upload/admin/controller/common/security.php:180-252]().

Sources:
- [upload/admin/controller/common/security.php:118-144]()
- [upload/admin/controller/common/security.php:151-260]()

---

