<!-- source: DeepWiki mcp.deepwiki.com · repo coopcycle/coopcycle-web · page 3 Core Features · fetched 2026-11-17 -->

# Core Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/DoctrineMigrations/Version20210723161106.php](app/DoctrineMigrations/Version20210723161106.php)
- [behat.yml](behat.yml)
- [features/carts.feature](features/carts.feature)
- [features/deliveries.feature](features/deliveries.feature)
- [features/deliveries_multi.feature](features/deliveries_multi.feature)
- [features/dispatch.feature](features/dispatch.feature)
- [features/fixtures/ORM/dispatch.yml](features/fixtures/ORM/dispatch.yml)
- [features/fixtures/ORM/hubs.yml](features/fixtures/ORM/hubs.yml)
- [features/fixtures/ORM/restaurants.yml](features/fixtures/ORM/restaurants.yml)
- [features/fixtures/ORM/shops.yml](features/fixtures/ORM/shops.yml)
- [features/fixtures/ORM/users.yml](features/fixtures/ORM/users.yml)
- [features/foodtech.feature](features/foodtech.feature)
- [features/orders.feature](features/orders.feature)
- [features/orders_adhoc.feature](features/orders_adhoc.feature)
- [features/restaurants.feature](features/restaurants.feature)
- [features/shops.feature](features/shops.feature)
- [features/stores.feature](features/stores.feature)
- [features/tasks.feature](features/tasks.feature)
- [features/urbantz.feature](features/urbantz.feature)
- [src/Entity/Delivery.php](src/Entity/Delivery.php)
- [src/Entity/Task.php](src/Entity/Task.php)
- [src/Entity/TaskCollection.php](src/Entity/TaskCollection.php)
- [src/Resources/config/doctrine/Task.orm.xml](src/Resources/config/doctrine/Task.orm.xml)
- [src/Serializer/DeliveryNormalizer.php](src/Serializer/DeliveryNormalizer.php)
- [src/Serializer/TaskNormalizer.php](src/Serializer/TaskNormalizer.php)

</details>



This page documents the core functional components of the CoopCycle platform. It provides an overview of the main features and how they interact with each other to enable the cooperative food delivery service.

For information about the overall system architecture, see [System Architecture](#2).

## Overview of Core Features

The CoopCycle platform consists of several interconnected functional components that form the backbone of the delivery service.

```mermaid
flowchart TD
    subgraph "Core Features"
        orderMgmt["Order Management System"]
        taskMgmt["Task & Delivery System"]
        restaurantMgmt["Restaurant Management"]
        storeMgmt["Store Management"]
        dispatchMgmt["Dispatch System"]
    end
    
    customer["Customer"]-->orderMgmt
    restaurant["Restaurant Owner"]-->restaurantMgmt
    restaurantMgmt-->orderMgmt
    orderMgmt-->taskMgmt
    storeMgmt-->taskMgmt
    dispatcher["Dispatcher"]-->dispatchMgmt
    dispatchMgmt-->taskMgmt
    courier["Courier"]-->taskMgmt
```

Sources: 
- [features/orders.feature:1-50](features/orders.feature:1-50)
- [features/restaurants.feature:1-40](features/restaurants.feature:1-40)
- [features/deliveries.feature:1-50](features/deliveries.feature:1-50)
- [features/tasks.feature:1-50](features/tasks.feature:1-50)
- [features/dispatch.feature:1-40](features/dispatch.feature:1-40)

## Task & Delivery System

The Task & Delivery system is the core of CoopCycle's logistics operations, enabling the platform to manage the movement of goods from restaurants to customers or between different locations.

### Task Entity Model

Tasks represent individual operations that need to be performed, typically as part of a delivery. Each task has a specific type and progresses through various statuses as it's completed.

```mermaid
classDiagram
    class Task {
        +id: integer
        +type: string [PICKUP, DROPOFF]
        +status: string [TODO, DOING, DONE, FAILED, CANCELLED]
        +address: Address
        +doneAfter: DateTime
        +doneBefore: DateTime
        +comments: string
        +assignedTo: User
        +previous: Task
        +next: Task
        +weight: integer
        +packages: Collection<TaskPackage>
        +isDone(): boolean
        +isFailed(): boolean
        +isCompleted(): boolean
    }
    
    class Address {
        +streetAddress: string
        +geo: GeoCoordinates
        +contactName: string
    }
    
    class TaskPackage {
        +package: Package
        +quantity: integer
    }
    
    class Package {
        +name: string
        +volumeUnits: integer
    }
    
    Task "1" -- "1" Address
    Task "1" -- "0..1" Task: previous
    Task "1" -- "0..1" Task: next
    Task "1" -- "*" TaskPackage
    TaskPackage "*" -- "1" Package
```

Sources:
- [src/Entity/Task.php:344-410](src/Entity/Task.php:344-410)
- [src/Resources/config/doctrine/Task.orm.xml:1-67](src/Resources/config/doctrine/Task.orm.xml:1-67)

Tasks can be of two types:
- **PICKUP**: Represents collecting items from a location
- **DROPOFF**: Represents delivering items to a destination

Task status follows this progression:
1. **TODO**: Assigned but not started
2. **DOING**: In progress
3. **DONE**: Successfully completed
4. **FAILED**: Could not be completed
5. **CANCELLED**: Deliberately cancelled

Sources:
- [src/Entity/Task.php:345-352](src/Entity/Task.php:345-352)

### Delivery Model

Deliveries connect multiple tasks (typically a pickup and a dropoff) to represent the movement of goods from one location to another.

```mermaid
classDiagram
    class Delivery {
        +id: integer
        +tasks: Collection<Task>
        +store: Store
        +weight: integer
        +getPickup(): Task
        +getDropoff(): Task
    }
    
    class TaskCollection {
        +addTask(Task, position): TaskCollection
        +getTasks(): Collection<Task>
    }
    
    class Task {
        +type: string [PICKUP, DROPOFF]
        +status: string [TODO, DOING, DONE, FAILED, CANCELLED]
    }
    
    TaskCollection <|-- Delivery
    Delivery "1" o-- "*" Task
```

Sources:
- [src/Entity/Delivery.php:184-235](src/Entity/Delivery.php:184-235)
- [src/Entity/TaskCollection.php:19-41](src/Entity/TaskCollection.php:19-41)

A delivery consists of at least two tasks:
- A pickup task representing the collection of goods
- A dropoff task representing the delivery of goods

Both stores and restaurants can create deliveries, but with different workflows:
- Stores typically create standalone deliveries
- Restaurant deliveries are usually generated automatically from orders

Sources:
- [src/Entity/Delivery.php:292-322](src/Entity/Delivery.php:292-322)
- [features/deliveries.feature:76-175](features/deliveries.feature:76-175)

### Task Operations Workflow

Tasks move through a defined workflow from creation to completion:

```mermaid
stateDiagram-v2
    [*] --> TODO: Created
    TODO --> DOING: start
    DOING --> DONE: done
    DOING --> FAILED: failed
    TODO --> CANCELLED: cancel
    DONE --> [*]
    FAILED --> [*]
    CANCELLED --> [*]
```

Sources:
- [features/tasks.feature:362-730](features/tasks.feature:362-730)
- [src/Entity/Task.php:540-560](src/Entity/Task.php:540-560)

The API provides endpoints for each transition:
- Start task: `PUT /api/tasks/{id}/start`
- Mark as done: `PUT /api/tasks/{id}/done`
- Mark as failed: `PUT /api/tasks/{id}/failed`
- Cancel task: `PUT /api/tasks/{id}/cancel`

Additional operations include:
- Assigning tasks to couriers: `PUT /api/tasks/{id}/assign`
- Unassigning tasks: `PUT /api/tasks/{id}/unassign`
- Rescheduling tasks: `PUT /api/tasks/{id}/reschedule`
- Reporting incidents: `POST /api/incidents`

Sources:
- [src/Entity/Task.php:68-230](src/Entity/Task.php:68-230)
- [features/tasks.feature:537-823](features/tasks.feature:537-823)

## Order Management

The Order Management system handles customer orders from creation through payment and fulfillment.

### Order Creation Flow

```mermaid
sequenceDiagram
    participant Customer
    participant Cart
    participant Order
    participant Restaurant
    participant Delivery
    
    Customer->>Cart: Create cart
    Customer->>Cart: Add items
    Customer->>Cart: Set address
    Customer->>Cart: Set delivery time
    Cart->>Order: Checkout
    Order->>Restaurant: New order notification
    Restaurant->>Order: Accept order
    Order->>Delivery: Create delivery tasks
```

Sources:
- [features/carts.feature:40-120](features/carts.feature:40-120)
- [features/orders.feature:69-243](features/orders.feature:69-243)

### Order Entity

Orders represent a customer's purchase from a restaurant, including items, pricing, and delivery details.

```mermaid
classDiagram
    class Order {
        +id: integer
        +customer: Customer
        +restaurant: Restaurant
        +items: Collection<OrderItem>
        +state: string
        +shippingAddress: Address
        +shippedAt: DateTime
        +total: integer
        +itemsTotal: integer
        +adjustments: array
    }
    
    class OrderItem {
        +product: Product
        +quantity: integer
        +unitPrice: integer
        +total: integer
        +adjustments: array
    }
    
    Order "1" o-- "*" OrderItem
    Order "1" -- "1" Customer
    Order "1" -- "1" Restaurant
```

Sources:
- [features/orders.feature:116-243](features/orders.feature:116-243)

Orders progress through several states:
- **cart**: Initial state when items are being added
- **new**: After checkout, waiting for restaurant acceptance
- **accepted**: Restaurant has accepted the order
- **ready**: Order is ready for pickup
- **delivered**: Order has been delivered to customer

The order creation process involves these main steps:
1. Creating a cart at a restaurant
2. Adding items to the cart
3. Setting a delivery address
4. Setting a delivery time slot
5. Processing checkout

Sources:
- [features/carts.feature:40-120](features/carts.feature:40-120)
- [features/carts.feature:260-388](features/carts.feature:260-388)
- [features/orders.feature:69-243](features/orders.feature:69-243)

## Restaurant Management

The Restaurant Management system enables restaurant owners to manage their online presence, menus, and orders.

### Restaurant Entity

```mermaid
classDiagram
    class Restaurant {
        +id: integer
        +name: string
        +description: string
        +address: Address
        +enabled: boolean
        +openingHours: array
        +menu: Menu
        +products: Collection<Product>
        +fulfillmentMethods: array
        +minimumCartAmount: integer
    }
    
    class Menu {
        +name: string
        +sections: Collection<MenuSection>
    }
    
    class MenuSection {
        +name: string
        +items: Collection<MenuItem>
    }
    
    class MenuItem {
        +name: string
        +description: string
        +price: integer
        +enabled: boolean
    }
    
    Restaurant "1" -- "1" Menu
    Menu "1" o-- "*" MenuSection
    MenuSection "1" o-- "*" MenuItem
```

Sources:
- [features/restaurants.feature:121-201](features/restaurants.feature:121-201)
- [features/restaurants.feature:389-484](features/restaurants.feature:389-484)
- [features/fixtures/ORM/restaurants.yml:64-105](features/fixtures/ORM/restaurants.yml:64-105)

Restaurants have these key attributes:
- Opening hours and availability
- Address and delivery zones
- Menu with sections and items
- Fulfillment methods (delivery and/or collection)

Restaurant owners can:
- Update restaurant information
- Manage menus and products
- View and manage incoming orders
- Set delivery zones

Sources:
- [features/restaurants.feature:532-603](features/restaurants.feature:532-603)
- [features/restaurants.feature:389-484](features/restaurants.feature:389-484)
- [features/foodtech.feature:18-103](features/foodtech.feature:18-103)

## Store Management

Similar to restaurants, stores can use the platform to manage deliveries, but typically for non-food items.

### Store Entity

```mermaid
classDiagram
    class Store {
        +id: integer
        +name: string
        +address: Address
        +enabled: boolean
        +timeSlot: TimeSlot
        +prefillPickupAddress: boolean
        +weightRequired: boolean
        +packagesRequired: boolean
        +multiDropEnabled: boolean
    }
    
    class TimeSlot {
        +name: string
        +choices: array
    }
    
    Store "1" -- "1" TimeSlot
```

Sources:
- [features/stores.feature:51-89](features/stores.feature:51-89)
- [features/stores.feature:146-174](features/stores.feature:146-174)
- [features/deliveries.feature:76-175](features/deliveries.feature:76-175)

Stores have these key features:
- Create deliveries with pickup and dropoff tasks
- Manage delivery time slots
- Track delivery status
- Manage package types and weights

Sources:
- [features/deliveries.feature:76-295](features/deliveries.feature:76-295)
- [features/deliveries_multi.feature:1-66](features/deliveries_multi.feature:1-66)
- [features/stores.feature:146-174](features/stores.feature:146-174)

## Dispatch System

The Dispatch system manages the assignment of tasks to couriers and provides tools for optimizing delivery routes.

### Task Dispatching

```mermaid
flowchart TD
    dispatcher["Dispatcher"]-->|Creates/Assigns| taskList["Task Lists"]
    taskList-->|Contains| tasks["Tasks"]
    courier["Courier"]-->|Completes| tasks
    tasks-->|Generate| events["Task Events"]
    
    subgraph "Task Assignment Methods"
        manualAssign["Manual Assignment"]
        selfAssign["Self-Assignment"]
        bulkAssign["Bulk Assignment"]
    end
    
    dispatcher-->manualAssign
    manualAssign-->tasks
    courier-->selfAssign
    selfAssign-->tasks
    dispatcher-->bulkAssign
    bulkAssign-->tasks
```

Sources:
- [features/dispatch.feature:1-166](features/dispatch.feature:1-166)
- [features/dispatch.feature:202-256](features/dispatch.feature:202-256)
- [src/Entity/Task.php:715-761](src/Entity/Task.php:715-761)

The dispatch system allows:
- Creating task lists for couriers
- Assigning tasks to couriers
- Optimizing delivery routes
- Tracking task completion status

Task lists organize tasks assigned to a specific courier on a particular date:
- Each task list has a date and assigned courier
- Tasks can be added to or removed from task lists
- Task lists provide route optimization through polylines

Sources:
- [features/dispatch.feature:27-90](features/dispatch.feature:27-90)
- [features/dispatch.feature:168-201](features/dispatch.feature:168-201)
- [features/tasks.feature:1-60](features/tasks.feature:1-60)

## Integration Points

CoopCycle integrates with various external systems to provide a comprehensive delivery platform.

### API Endpoints and Webhooks

The platform provides a comprehensive API for integration with external systems:

| Category | Key Endpoints | Purpose |
|----------|--------------|---------|
| Orders | `/api/orders` | Create and manage orders |
| Tasks | `/api/tasks` | Create and manage tasks |
| Deliveries | `/api/deliveries` | Create and manage deliveries |
| Restaurants | `/api/restaurants` | Access restaurant information |
| Stores | `/api/stores` | Access store information |

Webhook integrations include:
- Urbantz integration for third-party delivery services
- Tracking webhooks for real-time delivery updates

Sources:
- [features/urbantz.feature:1-40](features/urbantz.feature:1-40)
- [src/Entity/Task.php:68-250](src/Entity/Task.php:68-250)
- [src/Entity/Delivery.php:40-169](src/Entity/Delivery.php:40-169)

### Payment and Fulfillment

The platform integrates with various payment gateways:
- Card payments
- Potential support for specific payment methods (mentioned as "Edenred")

Fulfillment methods supported:
- Delivery: Delivering orders to customer addresses
- Collection/Takeaway: Customers picking up orders from restaurants

Sources:
- [features/restaurants.feature:95-119](features/restaurants.feature:95-119)
- [features/orders.feature:236-418](features/orders.feature:236-418)

## Data Model Relationships

The following diagram illustrates the relationships between the core entities in the system:

```mermaid
classDiagram
    class User {
        +username: string
        +email: string
        +roles: array
    }
    
    class Customer {
        +user: User
        +addresses: Collection<Address>
    }
    
    class Restaurant {
        +name: string
        +address: Address
        +openingHours: array
        +menus: Collection<Menu>
    }
    
    class Store {
        +name: string
        +address: Address
        +timeSlot: TimeSlot
    }
    
    class Order {
        +customer: Customer
        +restaurant: Restaurant
        +items: Collection<OrderItem>
        +state: string
        +shippingAddress: Address
    }
    
    class Delivery {
        +tasks: Collection<Task>
        +order: Order
        +store: Store
    }
    
    class Task {
        +type: string
        +status: string
        +address: Address
        +assignedTo: User
    }
    
    class TaskList {
        +date: string
        +courier: User
        +tasks: Collection<Task>
    }
    
    User <|-- Customer
    Customer "1" -- "*" Order
    Restaurant "1" -- "*" Order
    Order "1" -- "0..1" Delivery
    Store "1" -- "*" Delivery
    Delivery "1" o-- "*" Task
    Task "*" -- "0..1" User: assignedTo
    TaskList "1" -- "1" User: courier
    TaskList "1" o-- "*" Task
```

Sources:
- [src/Entity/Task.php:330-410](src/Entity/Task.php:330-410)
- [src/Entity/Delivery.php:184-235](src/Entity/Delivery.php:184-235)
- [features/orders.feature:116-243](features/orders.feature:116-243)
- [features/restaurants.feature:121-201](features/restaurants.feature:121-201)
- [features/dispatch.feature:92-146](features/dispatch.feature:92-146)

## Task State Transitions

Tasks in the system follow a defined lifecycle with specific state transitions:

| Current State | Action | Next State | Description |
|---------------|---------|-----------|-------------|
| TODO | start | DOING | Courier starts the task |
| DOING | done | DONE | Task is completed successfully |
| DOING | failed | FAILED | Task could not be completed |
| TODO | cancel | CANCELLED | Task is cancelled before starting |

For a task to be marked as done or failed, any previous tasks in the chain must be completed first.

Sources:
- [features/tasks.feature:362-560](features/tasks.feature:362-560)
- [src/Entity/Task.php:540-560](src/Entity/Task.php:540-560)
- [features/tasks.feature:976-1002](features/tasks.feature:976-1002)

## Incident Reporting

The system includes functionality to report and track incidents during deliveries:

```mermaid
flowchart TD
    task["Task"]-->|Issue occurs| incident["Report Incident"]
    incident-->|Creates| incidentRecord["Incident Record"]
    incidentRecord-->taskUpdate["Update Task Status"]
    incidentRecord-->|May lead to| failedTask["Failed Task"]
```

When a task encounters problems, couriers can:
- Report incidents with descriptions
- Add failure reason codes
- Upload images as evidence
- Track incident status

Sources:
- [features/tasks.feature:825-918](features/tasks.feature:825-918)
- [src/Entity/Task.php:447-449](src/Entity/Task.php:447-449)

## Order and Delivery Timing

The system handles timing calculations for orders and deliveries:

| Timing Component | Description |
|------------------|-------------|
| Preparation time | Time needed for restaurant to prepare the order |
| Shipping time | Estimated time for delivery |
| Time windows | Range when pickup/dropoff should occur |
| ASAP time | Earliest possible delivery time |

Time windows are crucial for task scheduling:
- Each task has a `doneAfter` and `doneBefore` defining when it should be completed
- These windows affect route optimization and courier assignments

Sources:
- [features/orders.feature:421-480](features/orders.feature:421-480)
- [features/tasks.feature:1-60](features/tasks.feature:1-60)

---

