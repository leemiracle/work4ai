<!-- source: DeepWiki mcp.deepwiki.com · repo Volmarg/personal-management-system · page 8 Data Integration · fetched 2026-11-12 -->

# Data Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [composer.json](composer.json)
- [composer.lock](composer.lock)
- [config/bundles.php](config/bundles.php)
- [config/packages/doctrine_migrations.yaml](config/packages/doctrine_migrations.yaml)
- [src/Command/Crons/CronTransferDataToPmsIoCommand.php](src/Command/Crons/CronTransferDataToPmsIoCommand.php)
- [src/Services/External/PmsIoService.php](src/Services/External/PmsIoService.php)
- [symfony.lock](symfony.lock)

</details>



## Purpose and Overview

The Data Integration system in the Personal Management System (PMS) enables synchronization of user data with an external service called PMS-IO. This system allows for secure transfer of sensitive information such as notes and passwords to create backups or enable access from multiple locations. The integration is primarily designed to work autonomously through scheduled tasks that periodically synchronize data.

Sources: [src/Services/External/PmsIoService.php](), [src/Command/Crons/CronTransferDataToPmsIoCommand.php](), [composer.json:65-66]()

## Architecture Overview

The Data Integration system comprises several components that work together to securely transfer data from the PMS to the external PMS-IO service.

### Data Integration System Architecture

```mermaid
flowchart TB
    subgraph "PMS"
        A["CronTransferDataToPmsIoCommand"]
        B["PmsIoService"]
        C["PmsIoBridge"]
        E["EncryptorInterface"]
        F["Entity Controllers"]
    end

    subgraph "External System"
        D["PMS-IO Service"]
    end

    F -->|"Provides data"| A
    A -->|"Orchestrates transfer"| B
    B -->|"Uses"| E
    B -->|"Makes API calls via"| C
    C -->|"HTTP/HTTPS requests"| D
```

Sources: [src/Command/Crons/CronTransferDataToPmsIoCommand.php](), [src/Services/External/PmsIoService.php]()

### Key Components

1. **CronTransferDataToPmsIoCommand**: A Symfony command that orchestrates the entire data transfer process.
2. **PmsIoService**: The service responsible for formatting and encrypting data before sending it to PMS-IO.
3. **PmsIoBridge**: Handles the actual communication with the external PMS-IO service.
4. **Entity Controllers**: Provide access to the data that needs to be transferred.
5. **EncryptorInterface**: Encrypts sensitive data before it's sent over the network.

Sources: [src/Command/Crons/CronTransferDataToPmsIoCommand.php:34-40](), [src/Services/External/PmsIoService.php:60-65]()

## Data Flow Process

The data integration system follows a specific process to securely transfer data to the PMS-IO service.

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant Command as "CronTransferDataToPmsIoCommand"
    participant EntityControllers as "Entity Controllers"
    participant Service as "PmsIoService"
    participant Encryptor as "EncryptorInterface"
    participant Bridge as "PmsIoBridge"
    participant External as "PMS-IO Service"

    Command->>Service: isAllowedToInsert()
    Service->>Bridge: isAllowedToInsert()
    Bridge->>External: HTTP Request
    External-->>Bridge: Response
    Bridge-->>Service: IsAllowedToInsertResponse
    Service-->>Command: IsAllowedToInsertResponse
    
    alt Data insertion allowed
        Command->>EntityControllers: Get notes categories data
        EntityControllers-->>Command: Notes categories entities
        Command->>Service: insertNotesCategories(categories)
        Service->>Encryptor: encrypt(sensitive data)
        Encryptor-->>Service: Encrypted data
        Service->>Bridge: insertNotesCategories(request)
        Bridge->>External: HTTP Request
        External-->>Bridge: Response
        Bridge-->>Service: InsertNotesCategoriesResponse
        Service-->>Command: InsertNotesCategoriesResponse
        
        Command->>EntityControllers: Get notes data
        EntityControllers-->>Command: Notes entities
        Command->>Service: insertNotes(notes)
        Service->>Encryptor: encrypt(sensitive data)
        Encryptor-->>Service: Encrypted data
        Service->>Bridge: insertNotes(request)
        Bridge->>External: HTTP Request
        External-->>Bridge: Response
        Bridge-->>Service: InsertNotesResponse
        Service-->>Command: InsertNotesResponse
        
        Command->>EntityControllers: Get password groups data
        EntityControllers-->>Command: Password groups entities
        Command->>Service: insertPasswordsGroups(groups)
        Service->>Encryptor: encrypt(sensitive data)
        Encryptor-->>Service: Encrypted data
        Service->>Bridge: insertPasswordsGroups(request)
        Bridge->>External: HTTP Request
        External-->>Bridge: Response
        Bridge-->>Service: InsertPasswordsGroupsResponse
        Service-->>Command: InsertPasswordsGroupsResponse
        
        Command->>EntityControllers: Get passwords data
        EntityControllers-->>Command: Passwords entities
        Command->>Service: insertPasswords(passwords)
        Service->>Encryptor: encrypt(sensitive data)
        Encryptor-->>Service: Encrypted data
        Service->>Bridge: insertPasswords(request)
        Bridge->>External: HTTP Request
        External-->>Bridge: Response
        Bridge-->>Service: InsertPasswordsResponse
        Service-->>Command: InsertPasswordsResponse
        
        Command->>Service: setTransferDoneState()
        Service->>Bridge: setTransferDoneState()
        Bridge->>External: HTTP Request
        External-->>Bridge: Response
        Bridge-->>Service: SetTransferDoneStateResponse
        Service-->>Command: SetTransferDoneStateResponse
    end
```

Sources: [src/Command/Crons/CronTransferDataToPmsIoCommand.php:56-78](), [src/Services/External/PmsIoService.php:77-255]()

## Transferred Data Types

The PMS currently transfers two main types of data to the PMS-IO service:

### Data Types Overview

```mermaid
classDiagram
    class NoteCategoryDTO {
        +id: int
        +name: string (encrypted)
        +parentId: string
        +color: string
        +icon: string
    }
    
    class NoteDTO {
        +id: int
        +categoryId: int
        +title: string (encrypted)
        +body: string (encrypted)
    }
    
    class PasswordGroupDTO {
        +id: int
        +name: string (encrypted)
    }
    
    class PasswordDTO {
        +id: int
        +groupId: int
        +login: string (encrypted)
        +password: string (encrypted)
        +url: string (encrypted)
        +description: string (encrypted)
    }
    
    NoteCategoryDTO "1" -- "many" NoteDTO: contains
    PasswordGroupDTO "1" -- "many" PasswordDTO: contains
```

Sources: [src/Services/External/PmsIoService.php:77-215]()

### Notes Data

Notes data consists of note categories and the notes themselves:

1. **Note Categories**: Organizational structures for notes, with attributes like:
   - ID, name, parent category ID, color, and icon
   - The name field is encrypted before transfer

2. **Notes**: The actual note content, with attributes like:
   - ID, category ID, title, and body
   - Both title and body are encrypted before transfer

Sources: [src/Services/External/PmsIoService.php:152-215]()

### Passwords Data

Passwords data consists of password groups and the passwords themselves:

1. **Password Groups**: Organizational structures for passwords, with attributes like:
   - ID and name
   - The name field is encrypted before transfer

2. **Passwords**: The actual password entries, with attributes like:
   - ID, group ID, login, password, URL, and description
   - All sensitive fields (login, password, URL, description) are encrypted before transfer

Sources: [src/Services/External/PmsIoService.php:77-141]()

## Security Measures

The data integration system implements several security measures to protect sensitive data:

1. **Field-Level Encryption**: Individual fields containing sensitive information are encrypted before being sent to the PMS-IO service.
2. **Transfer Validation**: Before initiating data transfer, the system checks if it's allowed to insert data.
3. **Secure Communication**: The communication between PMS and PMS-IO occurs via HTTPS.
4. **Error Handling**: All operations are wrapped in try-catch blocks to handle exceptions gracefully.

Sources: [src/Services/External/PmsIoService.php:82-87](), [src/Services/External/PmsIoService.php:124-125](), [src/Services/External/PmsIoService.php:158-159](), [src/Services/External/PmsIoService.php:195-196]()

## Integration Process

### Command Execution Flow

```mermaid
flowchart TD
    A["Start Command"] --> B["Check if allowed to insert"]
    B --> C{"Allowed?"}
    C -->|"Yes"| D["Insert Notes Data"]
    C -->|"No"| I["Exit"]
    D --> E["Insert Passwords Data"]
    E --> F["Set Transfer Done State"]
    F --> G["Log completion"]
    G --> I["Exit"]
```

Sources: [src/Command/Crons/CronTransferDataToPmsIoCommand.php:56-78]()

### Integration Process Details

1. **Initiation**: The process starts with the execution of the `CronTransferDataToPmsIoCommand`.
2. **Validation**: The command checks if it's allowed to insert data into PMS-IO using `isAllowedToInsert()`.
3. **Data Transfer**:
   - If allowed, the command transfers notes categories and notes data
   - Then it transfers password groups and passwords data
4. **Completion**: After successful transfer, the command sets the transfer state to "done" in PMS-IO.
5. **Logging**: All steps are logged for monitoring and troubleshooting.

Sources: [src/Command/Crons/CronTransferDataToPmsIoCommand.php:56-78](), [src/Command/Crons/CronTransferDataToPmsIoCommand.php:87-143]()

## Data Transfer Sequence

The order of data transfer is important to maintain data integrity:

1. First, the system transfers **note categories** before transferring notes because notes need to be associated with existing categories.
2. Then, it transfers the actual **notes**, which reference the previously transferred categories.
3. Similarly, it transfers **password groups** before transferring passwords.
4. Finally, it transfers the actual **passwords**, which reference the previously transferred groups.

This sequence ensures that all relationships between entities are maintained during the transfer process.

Sources: [src/Command/Crons/CronTransferDataToPmsIoCommand.php:118-143]()

## Configuration

The PMS-IO integration is configured through dependencies specified in the `composer.json` file. The system requires the `volmarg/personal-management-system-io-bridge` package, which facilitates communication with the PMS-IO service.

### Dependencies

| Package | Purpose |
|---------|---------|
| volmarg/personal-management-system-io-bridge | Provides the bridge to communicate with the PMS-IO service |
| volmarg/notifier-proxy-logger-bridge | Handles logging and notifications for the data transfer process |
| specshaper/encrypt-bundle | Handles encryption of sensitive data |

Sources: [composer.json:65-66](), [composer.json:142-147]()

## Technical Implementation

The data integration system leverages several Symfony components:

1. **Command Pattern**: The integration is implemented as a Symfony command that can be executed via the console.
2. **Service Pattern**: The functionality is encapsulated in services that handle specific aspects of the integration.
3. **DTO Pattern**: Data Transfer Objects are used to structure the data being sent to the PMS-IO service.
4. **Repository Pattern**: Entity repositories are used to retrieve the data to be transferred.

Sources: [src/Command/Crons/CronTransferDataToPmsIoCommand.php](), [src/Services/External/PmsIoService.php]()

## Conclusion

The Data Integration system provides a secure and automated way to transfer sensitive data from the Personal Management System to the external PMS-IO service. By leveraging encryption and following a structured process, the system ensures data integrity and security throughout the transfer process.

---

