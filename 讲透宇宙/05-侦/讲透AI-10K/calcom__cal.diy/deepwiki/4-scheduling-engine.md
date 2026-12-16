<!-- source: DeepWiki mcp.deepwiki.com · repo calcom/cal.diy · page 4 Scheduling Engine · fetched 2026-11-19 -->

# Scheduling Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/test/lib/getSchedule.test.ts](apps/web/test/lib/getSchedule.test.ts)
- [apps/web/test/lib/getSchedule/calendarEvents.test.ts](apps/web/test/lib/getSchedule/calendarEvents.test.ts)
- [apps/web/test/lib/getSchedule/delegation-credential.test.ts](apps/web/test/lib/getSchedule/delegation-credential.test.ts)
- [apps/web/test/lib/getSchedule/futureLimit.timezone.test.ts](apps/web/test/lib/getSchedule/futureLimit.timezone.test.ts)
- [apps/web/test/lib/getSchedule/restrictionSchedule.test.ts](apps/web/test/lib/getSchedule/restrictionSchedule.test.ts)
- [apps/web/test/lib/getSchedule/selectedSlots.test.ts](apps/web/test/lib/getSchedule/selectedSlots.test.ts)
- [packages/features/bookings/lib/client/booking-event-form/booking-to-mutation-input-mapper.tsx](packages/features/bookings/lib/client/booking-event-form/booking-to-mutation-input-mapper.tsx)
- [packages/features/bookings/types.ts](packages/features/bookings/types.ts)
- [packages/features/eventtypes/lib/getPublicEvent.ts](packages/features/eventtypes/lib/getPublicEvent.ts)
- [packages/features/eventtypes/lib/types.ts](packages/features/eventtypes/lib/types.ts)
- [packages/lib/server/eventTypeSelect.ts](packages/lib/server/eventTypeSelect.ts)
- [packages/lib/test/builder.ts](packages/lib/test/builder.ts)
- [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts](packages/platform/atoms/event-types/hooks/useEventTypeForm.ts)
- [packages/platform/atoms/hooks/useAvailableSlots.ts](packages/platform/atoms/hooks/useAvailableSlots.ts)
- [packages/platform/types/embed.ts](packages/platform/types/embed.ts)
- [packages/prisma/schema.prisma](packages/prisma/schema.prisma)
- [packages/prisma/zod-utils.ts](packages/prisma/zod-utils.ts)
- [packages/trpc/server/routers/viewer/eventTypes/types.ts](packages/trpc/server/routers/viewer/eventTypes/types.ts)
- [packages/trpc/server/routers/viewer/slots/getSchedule.handler.ts](packages/trpc/server/routers/viewer/slots/getSchedule.handler.ts)
- [packages/trpc/server/routers/viewer/slots/reserveSlot.handler.test.ts](packages/trpc/server/routers/viewer/slots/reserveSlot.handler.test.ts)
- [packages/trpc/server/routers/viewer/slots/reserveSlot.handler.ts](packages/trpc/server/routers/viewer/slots/reserveSlot.handler.ts)
- [packages/trpc/server/routers/viewer/slots/types.ts](packages/trpc/server/routers/viewer/slots/types.ts)
- [packages/trpc/server/routers/viewer/slots/util.ts](packages/trpc/server/routers/viewer/slots/util.ts)

</details>



The Scheduling Engine is the core of Cal.com, responsible for defining event types, calculating available time slots, and managing the booking lifecycle. It orchestrates interactions between user configurations, calendar integrations, and various business rules to present bookable times and process appointments.

This page provides a high-level overview of the scheduling engine's major components. For detailed information on each subsystem, please refer to the linked child pages.

## Event Types

Event Types (`EventType` model in [packages/prisma/schema.prisma:156-201]()) are the blueprints for all bookable events in Cal.com. They define crucial aspects of a meeting, such as its duration (`length`), scheduling type (`schedulingType`), buffer times (`beforeEventBuffer`, `afterEventBuffer`), and various booking limits (`bookingLimits`, `durationLimits`). Event types can be configured with custom booking fields (`bookingFields`) to gather specific information from attendees.

The system supports different scheduling types, including `ROUND_ROBIN`, `COLLECTIVE`, and `MANAGED` [packages/prisma/schema.prisma:43-46](), which dictate how hosts are assigned and how availability is aggregated for team events. Event types also manage future booking limits through `periodType` (e.g., `UNLIMITED`, `ROLLING`, `RANGE`) [packages/prisma/schema.prisma:48-52](), allowing administrators to control how far in advance events can be booked.

The `getPublicEvent` resolver [packages/features/eventtypes/lib/getPublicEvent.ts:189-229]() is responsible for fetching and preparing event type data for public display on booking pages, including filtering sensitive information and processing metadata. Users interact with event type configurations through forms managed by `useEventTypeForm` [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts:22-34](), which handles validation and submission of changes via tRPC.

For details on event type configuration, booking fields, and the update pipeline, see [Event Types](#4.1).

Sources:
- [packages/prisma/schema.prisma:43-46]()
- [packages/prisma/schema.prisma:48-52]()
- [packages/prisma/schema.prisma:156-201]()
- [packages/features/eventtypes/lib/getPublicEvent.ts:189-229]()
- [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts:22-34]()

## Slot Availability Calculation

The calculation of available time slots is a complex process handled primarily by the `AvailableSlotsService` [packages/trpc/server/routers/viewer/slots/util.ts:143-144]() and the `getSchedule` handler [packages/trpc/server/routers/viewer/slots/getSchedule.handler.ts](). This subsystem aggregates availability from multiple sources and applies various constraints to determine when an event can be booked.

The process involves:
1.  **Host Qualification**: Identifying eligible hosts based on the event type's configuration and any specified `teamMemberEmail` for CRM lead skipping [apps/web/test/lib/getSchedule.test.ts:40-172]().
2.  **Busy Time Aggregation**: Collecting busy times from connected calendars, existing bookings, and "Out of Office" (OOO) entries for all qualified hosts.
3.  **Booking and Duration Limits**: Applying limits defined on the event type, such as maximum bookings per day (`bookingLimits`) or total duration of meetings (`durationLimits`) [packages/prisma/zod-utils.ts:67-78]().
4.  **Future Limits**: Enforcing `ROLLING` or `RANGE` period types to restrict how far into the future bookings can be made [apps/web/test/lib/getSchedule/futureLimit.timezone.test.ts:75-223]().
5.  **Selected Slot Reservations**: Managing temporary reservations of slots to prevent double-booking during the booking process [packages/trpc/server/routers/viewer/slots/util.ts:146-155]().
6.  **Timezone Handling**: Correctly converting and displaying slots based on the booker's and host's timezones.
7.  **Caching**: Utilizing Redis to cache availability results for performance optimization [packages/trpc/server/routers/viewer/slots/util.ts:104-140]().

The `AvailableSlotsService` relies on several repositories and services, including `PrismaOOORepository`, `ScheduleRepository`, `ISelectedSlotRepository`, `UserRepository`, `BookingRepository`, `EventTypeRepository`, `CheckBookingLimitsService`, `UserAvailabilityService`, `BusyTimesService`, and `IRedisService` [packages/trpc/server/routers/viewer/slots/util.ts:90-101]().

For a deep dive into how slots are calculated, see [Slot Availability Calculation](#4.2).

Sources:
- [packages/prisma/zod-utils.ts:67-78]()
- [packages/trpc/server/routers/viewer/slots/util.ts:90-101]()
- [packages/trpc/server/routers/viewer/slots/util.ts:104-140]()
- [packages/trpc/server/routers/viewer/slots/util.ts:143-144]()
- [packages/trpc/server/routers/viewer/slots/util.ts:146-155]()
- [packages/trpc/server/routers/viewer/slots/getSchedule.handler.ts]()
- [apps/web/test/lib/getSchedule.test.ts:40-172]()
- [apps/web/test/lib/getSchedule/futureLimit.timezone.test.ts:75-223]()

### Scheduling Engine: Slot Availability Calculation Flow

```mermaid
graph TD
    A["Booker Requests Slots"] --> B["getSchedule.handler.ts"]
    B --> C["AvailableSlotsService.getAvailableSlots"]
    C --> C1{"withSlotsCache (Redis)"}
    C1 -- "Cache Hit" --> C2["Return IGetAvailableSlots"]
    C1 -- "Cache Miss" --> D["QualifiedHostsService.findQualifiedHosts"]
    D --> E["getBusyTimesService"]
    E -- "Calendars, Bookings, OOO" --> F["CheckBookingLimitsService"]
    F --> G["isTimeViolatingFutureLimit (ROLLING/RANGE)"]
    G --> H["getSlots (lib/slots.ts)"]
    H --> I["filterBlockedHosts"]
    I --> J["_getReservedSlotsAndCleanupExpired"]
    J --> K["Format & Return Slots"]
    K --> C3["redisClient.set (Cache Miss Update)"]
    C3 --> B
```
Sources:
- [packages/trpc/server/routers/viewer/slots/util.ts:104-140]()
- [packages/trpc/server/routers/viewer/slots/util.ts:143-144]()
- [packages/trpc/server/routers/viewer/slots/util.ts:146-155]()
- [packages/trpc/server/routers/viewer/slots/getSchedule.handler.ts]()

## Booking Creation & Lifecycle

The booking creation and lifecycle management encompass the entire process from an attendee selecting a slot to the event being confirmed, rescheduled, or cancelled. The `RegularBookingService` is central to this process.

Key stages and functionalities include:
-   **Booking Initiation**: When an attendee selects a slot, the `RegularBookingService` handles the initial creation request.
-   **Seated Event Logic**: For event types with `seatsPerTimeSlot` enabled, the system manages seat availability and ensures capacity limits are respected.
-   **Calendar Event Creation**: The `CalendarEventBuilder` constructs the event details and interacts with calendar integrations to create the actual calendar event for both host and attendee.
-   **Payment Integration**: If the event type has a price, the `handlePayment` logic integrates with payment providers (e.g., Stripe, PayPal) to process transactions.
-   **Confirmation Flow**: After successful creation and payment (if applicable), confirmation emails and notifications are sent to all participants.
-   **Cancellation**: The `handleCancelBooking` function manages the cancellation process, updating booking statuses, notifying participants, and potentially processing refunds.
-   **Reschedule Requests**: The system supports rescheduling, which involves cancelling the original booking and creating a new one, often with specific rules like `rescheduleWithSameRoundRobinHost`.

The `Booking` model [packages/lib/test/builder.ts:34-81]() in the database tracks the state and details of each appointment.

For a comprehensive explanation of the booking lifecycle, see [Booking Creation & Lifecycle](#4.3).

Sources:
- [packages/lib/test/builder.ts:34-81]()

## Booking Management UI

The Booking Management UI provides users with an interface to view, manage, and interact with their scheduled appointments. This includes both upcoming and past bookings.

Key UI components and functionalities:
-   **Bookings List View**: Displays a list of all bookings, often with filtering and sorting options.
-   **`BookingListItem` Component**: Renders individual booking details in the list, providing quick access to essential information.
-   **Booking Detail Sheet**: A detailed view of a specific booking, showing all relevant information, attendees, and actions.
-   **Action Dialogs**: Modals and dialogs for performing actions such as cancelling a booking, rescheduling, adding guests, marking wrong assignments, or noting no-shows.
-   **tRPC Bookings Router**: The backend API for fetching and modifying booking data, exposed via tRPC procedures.
-   **Kysely-based Union Query**: A sophisticated database query using Kysely to efficiently fetch bookings, often joining data from multiple tables to present a unified view.

This UI layer leverages the core scheduling engine's capabilities to provide a rich and interactive experience for managing appointments.

For more information on the booking management interface, see [Booking Management UI](#4.4).

Sources:
- [packages/features/bookings/types.ts:12-72]()

### Scheduling Engine: Core Components and Interactions

```mermaid
graph TD
    subgraph "User Interface (UI)"
        UI["BookerPlatformWrapper / Shell"]
    end

    subgraph "Backend Services"
        direction LR
        A["EventTypeRepository / useEventTypeForm"] --> B["AvailableSlotsService"]
        B --> C["RegularBookingService"]
        C --> D["BookingRepository / Kysely Queries"]
    end

    subgraph "Data Layer"
        DB[("PostgreSQL (Prisma)")]
        Redis[("Redis (IRedisService)")]
    end

    UI -- "Configure EventType" --> A
    UI -- "Request Slots (getSchedule)" --> B
    UI -- "Create Booking" --> C
    UI -- "Manage Bookings" --> D

    A -- "Fetch/Update" --> DB
    B -- "BusyTimes / Limits" --> DB
    B -- "withSlotsCache" --> Redis
    C -- "handleNewBooking / handlePayment" --> DB
    C -- "CalendarEventBuilder" --> Integrations["Calendar/Video Apps"]
    D -- "Union Query" --> DB

```
Sources:
- [packages/prisma/schema.prisma]()
- [packages/trpc/server/routers/viewer/slots/util.ts]()
- [packages/features/eventtypes/lib/getPublicEvent.ts]()
- [packages/platform/atoms/event-types/hooks/useEventTypeForm.ts]()
- [packages/lib/test/builder.ts]()

---

