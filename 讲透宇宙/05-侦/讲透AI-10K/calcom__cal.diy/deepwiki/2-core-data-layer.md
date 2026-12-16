<!-- source: DeepWiki mcp.deepwiki.com · repo calcom/cal.diy · page 2 Core Data Layer · fetched 2026-11-19 -->

# Core Data Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cron-monthlyDigestEmail.yml](.github/workflows/cron-monthlyDigestEmail.yml)
- [apps/api/v2/src/instrument.ts](apps/api/v2/src/instrument.ts)
- [apps/web/.gitignore](apps/web/.gitignore)
- [apps/web/app/error.tsx](apps/web/app/error.tsx)
- [apps/web/app/global-error.tsx](apps/web/app/global-error.tsx)
- [apps/web/app/not-found.tsx](apps/web/app/not-found.tsx)
- [apps/web/app/notFoundClient.tsx](apps/web/app/notFoundClient.tsx)
- [apps/web/components/error/error-page.tsx](apps/web/components/error/error-page.tsx)
- [apps/web/modules/auth/setup-view.tsx](apps/web/modules/auth/setup-view.tsx)
- [apps/web/next.config.ts](apps/web/next.config.ts)
- [apps/web/pages/_error.tsx](apps/web/pages/_error.tsx)
- [apps/web/playwright/app-list-card.e2e.ts](apps/web/playwright/app-list-card.e2e.ts)
- [apps/web/playwright/app-router-not-found.e2e.ts](apps/web/playwright/app-router-not-found.e2e.ts)
- [packages/emails/src/templates/MonthlyDigestEmail.tsx](packages/emails/src/templates/MonthlyDigestEmail.tsx)
- [packages/emails/templates/monthly-digest-email.ts](packages/emails/templates/monthly-digest-email.ts)
- [packages/features/bookings/types.ts](packages/features/bookings/types.ts)
- [packages/features/eventtypes/lib/getPublicEvent.ts](packages/features/eventtypes/lib/getPublicEvent.ts)
- [packages/features/eventtypes/lib/types.ts](packages/features/eventtypes/lib/types.ts)
- [packages/lib/redactError.ts](packages/lib/redactError.ts)
- [packages/lib/server/eventTypeSelect.ts](packages/lib/server/eventTypeSelect.ts)
- [packages/lib/test/builder.ts](packages/lib/test/builder.ts)
- [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts](packages/platform/atoms/event-types/hooks/useEventTypeForm.ts)
- [packages/prisma/migrations/20230828175052_/migration.sql](packages/prisma/migrations/20230828175052_/migration.sql)
- [packages/prisma/package.json](packages/prisma/package.json)
- [packages/prisma/run-enum-generator.js](packages/prisma/run-enum-generator.js)
- [packages/prisma/schema.prisma](packages/prisma/schema.prisma)
- [packages/prisma/zod-utils.ts](packages/prisma/zod-utils.ts)
- [packages/trpc/server/routers/viewer/eventTypes/types.ts](packages/trpc/server/routers/viewer/eventTypes/types.ts)

</details>



The Core Data Layer of Cal.com is responsible for defining the application's data structures, managing interactions with the database, and providing a consistent interface for data access throughout the codebase. It primarily leverages Prisma as its Object-Relational Mapper (ORM) and employs a Repository pattern to abstract data access logic. This page provides a high-level overview of these components, with detailed explanations available in dedicated child pages.

## Database Schema and Data Models

The foundation of the data layer is the database schema, defined using Prisma Schema Language in `packages/prisma/schema.prisma` [packages/prisma/schema.prisma:1-85](). This schema outlines all the entities (models), their fields, and the relationships between them. Key entities include `User`, `EventType`, `Booking`, `Team`, and `Profile`, which represent the core business objects of the application. The schema also incorporates advanced features like JSON fields for flexible metadata storage and custom Zod validations for data integrity.

For a comprehensive understanding of the database schema, including detailed model definitions, relationships, and the use of JSON metadata fields, refer to [Prisma Schema & Data Models](#2.1).

### Core Entities

The application's data revolves around several core entities defined in the schema:

-   **User**: Represents an individual user of the platform, storing personal information, authentication details, and preferences [packages/prisma/schema.prisma:62-63]().
-   **EventType**: Defines the types of meetings or events that users can create and offer for booking. This includes details like duration, location, and scheduling rules [packages/prisma/schema.prisma:156-220]().
-   **Booking**: Records individual scheduled appointments, linking users, event types, and specific time slots [packages/prisma/schema.prisma:183-183]().
-   **Host**: Manages the relationship between users and event types, particularly for team or round-robin scheduling [packages/prisma/schema.prisma:61-85]().
-   **Team**: Facilitates collaboration among multiple users, allowing them to manage event types and bookings collectively [packages/prisma/schema.prisma:180-181]().

Sources:
- [packages/prisma/schema.prisma:61-220]()

### Schema Generation and Validation

The Prisma schema is used for database migrations, generating client code, and validation utilities. The `generator client` [packages/prisma/schema.prisma:10-17]() generates the Prisma Client. Additionally, `generator zod` [packages/prisma/schema.prisma:19-30]() is used to generate Zod schemas directly from the Prisma models. These Zod schemas are further extended with custom validation logic defined in `packages/prisma/zod-utils.ts` [packages/prisma/zod-utils.ts:1-212]().

Title: Prisma Schema Generation Flow
```mermaid
graph TD
    A["packages/prisma/schema.prisma"] --> B["generator client"]
    A --> C["generator zod"]
    A --> D["generator kysely"]
    A --> E["generator enums"]
    B --> F["Prisma Client (ORM)"]
    C --> G["Zod Schemas (Data Validation)"]
    D --> H["Kysely Types (Type-safe Query Builder)"]
    E --> I["Prisma Enums"]
    G --> J["packages/prisma/zod-utils.ts (Custom Validations)"]
```

Sources:
- [packages/prisma/schema.prisma:10-40]()
- [packages/prisma/zod-utils.ts:1-212]()

## Repository Pattern and Data Access

To maintain a clean separation of concerns and facilitate testability, the codebase employs a Repository pattern for data access. This pattern abstracts the underlying data storage mechanism (Prisma) from the business logic.

For a detailed explanation of the Repository pattern, including naming conventions, dependency injection, and examples of key repositories, refer to [Repository Pattern & Data Access](#2.2).

### Repository Structure

Repositories are typically named `Prisma<Entity>Repository`. They encapsulate all the logic required to retrieve, create, update, and delete specific entities. For example, `UserRepository` is imported and used in services to fetch host details [packages/features/eventtypes/lib/getPublicEvent.ts:9-9](). This approach ensures that business logic does not directly interact with the Prisma Client, making the application more modular.

Title: Data Access Flow with Repository Pattern
```mermaid
graph TD
    A["Service Layer (e.g. getPublicEvent.ts)"] --> B["UserRepository"]
    B --> C["Prisma Client"]
    C --> D["PostgreSQL Database"]
```

Sources:
- [packages/features/eventtypes/lib/getPublicEvent.ts:9-14]()
- [packages/prisma/package.json:28-32]()

## Key Data Models

While the [Prisma Schema & Data Models](#2.1) page provides a deep dive, critical data models and their associated validation schemas are highlighted here.

### EventType

The `EventType` model [packages/prisma/schema.prisma:156-220]() is central to the scheduling functionality. It defines the characteristics of a bookable event. Its schema includes fields like `title`, `slug`, `description`, `length`, and `schedulingType`. Importantly, it uses JSON fields for `locations` [packages/prisma/schema.prisma:166-166]() and `bookingFields` [packages/prisma/schema.prisma:194-194](), allowing for flexible configuration.

The `EventTypeMetaDataSchema` [packages/prisma/zod-utils.ts:195-195]() and `eventTypeMetaDataSchemaWithUntypedApps` [packages/prisma/zod-utils.ts:189-193]() are Zod schemas used to validate the `metadata` JSON field.

Title: EventType Data Model Relationships
```mermaid
classDiagram
    class "EventType" {
        +Int id
        +String title
        +String slug
        +Json locations
        +Json bookingFields
        +Json metadata
    }

    class "Host" {
        +Int userId
        +Int eventTypeId
        +Int priority
        +Int weight
    }

    class "User" {
        +Int id
        +String email
        +String username
    }

    "EventType" "1" -- "*" "Host" : "has"
    "Host" "*" -- "1" "User" : "assigned to"
    "EventType" "0..1" -- "0..1" "User" : "owned by"
    "EventType" --> "EventTypeMetaDataSchema" : "validated by"
```

Sources:
- [packages/prisma/schema.prisma:156-220]()
- [packages/prisma/zod-utils.ts:147-197]()
- [packages/features/eventtypes/lib/types.ts:49-57]()

### Zod Utilities

The `packages/prisma/zod-utils.ts` [packages/prisma/zod-utils.ts:1-212]() file provides a collection of Zod schemas and utility functions for validating various data structures:

-   **Email Validation**: `emailRegexSchema` [packages/prisma/zod-utils.ts:29-32]() for robust email format checking.
-   **Interval Limits**: `intervalLimitsType` [packages/prisma/zod-utils.ts:71-78]() for defining booking and duration limits.
-   **Booker Layouts**: `bookerLayouts` [packages/prisma/zod-utils.ts:109-114]() for configuring the display of booking pages.
-   **Booking Responses**: `bookingResponses` [packages/prisma/zod-utils.ts:203-212]() for validating data submitted during the booking process.

Sources:
- [packages/prisma/zod-utils.ts:1-212]()
- [packages/trpc/server/routers/viewer/eventTypes/types.ts:11-21]()

---

