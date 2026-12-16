<!-- source: DeepWiki mcp.deepwiki.com · repo portfolio-performance/portfolio · page 9 Calendar and Holiday Management · fetched 2026-11-12 -->

# Calendar and Holiday Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/HolidayName.java](name.abuchen.portfolio/src/name/abuchen/portfolio/util/HolidayName.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java](name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_cs.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_cs.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_de.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_de.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_es.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_es.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_fr.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_fr.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_nl.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_nl.properties)
- [name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_pt.properties](name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_pt.properties)

</details>



## Purpose and Scope

The Calendar and Holiday Management system in Portfolio Performance provides a framework for tracking exchange holidays and trading days for financial markets worldwide. This enables accurate scheduling and calculation of trading activities, ensuring that operations like performance calculations and trade date handling properly account for non-trading days.

This document covers the trade calendar architecture, how holidays are defined, and the predefined calendars available in the system. For information about how trading dates affect performance calculations, see the Performance Calculation page [6](#6).

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:87-413]()

## System Architecture

The Calendar system is built around a centralized manager that maintains a registry of available calendars. Each calendar encapsulates trading day rules for a specific exchange or market and includes definitions for weekends and holidays.

```mermaid
classDiagram
    TradeCalendarManager --> "n" TradeCalendar : manages
    TradeCalendar --> "n" Holiday : contains
    Holiday --> "1" HolidayName : has
    Holiday --> "1" HolidayType : calculatedBy
    Security --> "0..1" TradeCalendar : references
    
    class TradeCalendarManager {
        -Map~String, TradeCalendar~ CACHE
        -String defaultCalendarCode
        +getDefaultInstance()
        +getInstance(String code)
        +getInstance(Security security)
        +setDefaultCalendarCode(String code)
        +getAvailableCalendar()
    }
    
    class TradeCalendar {
        -String code
        -String description
        -Set~DayOfWeek~ weekendDays
        -List~Holiday~ holidays
        +isHoliday(LocalDate date)
        +getHolidays(int year)
        +add(HolidayType type)
    }
    
    class Holiday {
        -HolidayName name
        -int validFromYear
        -int validToYear
        +LocalDate getDate(int year)
        +boolean isValid(int year)
    }
    
    class HolidayType {
        +fixed(HolidayName name, Month month, int day)
        +easter(HolidayName name, int daysFromEaster)
        +weekday(HolidayName name, int week, DayOfWeek day, Month month)
    }
```

*System Architecture of the Calendar and Holiday Management*

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:87-98](), [name.abuchen.portfolio/src/name/abuchen/portfolio/util/HolidayName.java:6-88]()

## Trade Calendar Model

### Core Components

The calendar system consists of these main components:

1. **TradeCalendarManager** - Central registry that maintains all available calendars
2. **TradeCalendar** - Represents a specific exchange calendar with its unique trading day rules
3. **Holiday** - Defines a specific non-trading day with a name and calculation method
4. **HolidayName** - Enumeration of all possible holiday names with internationalization support
5. **HolidayType** - Defines different calculation methods for holidays

### Calendar Initialization

All trade calendars are initialized statically when the `TradeCalendarManager` class is loaded. The system includes predefined calendars for major exchanges worldwide, each with their specific holidays and trading rules.

```mermaid
flowchart TD
    A["TradeCalendarManager.static{}"] --> B["Create Default Calendar"]
    A --> C["Create Germany Calendar"]
    A --> D["Create NYSE Calendar"]
    A --> E["Create LSE Calendar"]
    A --> F["Create Euronext Calendar"]
    A --> G["Create Other Calendars..."]
    
    B --> H["Add Standard Holidays"]
    C --> I["Add Germany-specific Holidays"]
    D --> J["Add US-specific Holidays"]
    E --> K["Add UK-specific Holidays"]
    
    H --> L["New Year"]
    H --> M["Good Friday"]
    H --> N["Easter Monday"]
    H --> O["Labor Day"]
    H --> P["Christmas"]
    
    I --> Q["German Unity Day"]
    I --> R["Reformation Day"]
    
    J --> S["Martin Luther King Day"]
    J --> T["Presidents' Day"]
    J --> U["Memorial Day"]
    J --> V["Independence Day"]
    J --> W["Thanksgiving"]
    
    K --> X["Bank Holidays"]
    K --> Y["Royal Events"]
```

*Initialization Flow of Predefined Calendars*

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:98-364]()

## Holiday Calculation Types

The system supports three primary methods for calculating holidays:

### 1. Fixed Date Holidays

These holidays occur on the same date each year (e.g., Christmas on December 25th). Some fixed holidays can include rules to adjust the date if it falls on a weekend.

Example from code:
```
tc.add(fixed(NEW_YEAR, Month.JANUARY, 1));
tc.add(fixed(CHRISTMAS, Month.DECEMBER, 25).moveIf(DayOfWeek.SATURDAY, -1).moveIf(DayOfWeek.SUNDAY, 1));
```

### 2. Easter-based Holidays

These holidays are calculated relative to Easter Sunday, which itself varies each year. Examples include Good Friday (2 days before Easter) and Easter Monday (1 day after Easter).

Example from code:
```
tc.add(easter(GOOD_FRIDAY, -2));
tc.add(easter(EASTER_MONDAY, 1));
```

### 3. Weekday-based Holidays

These holidays are defined as a specific weekday in a specific week of a month (e.g., "third Monday in January" for Martin Luther King Jr. Day in the US).

Example from code:
```
tc.add(weekday(MARTIN_LUTHER_KING, 3, DayOfWeek.MONDAY, Month.JANUARY));
```

### Special Holiday Rules

Holidays can also have additional rules:

- **Validity periods**: Holidays can be valid only from a certain year or until a certain year
  ```
  tc.add(fixed(UNIFICATION_GERMANY, Month.OCTOBER, 3).validFrom(1990).validTo(2000));
  ```

- **One-time holidays**: Special events like state funerals or royal celebrations
  ```
  tc.add(fixed(STATE_FUNERAL, Month.DECEMBER, 5).onlyIn(2018));
  ```

- **Exception years**: Years when a normally occurring holiday doesn't happen
  ```
  tc.add(weekday(EARLY_MAY_BANK_HOLIDAY, 1, DayOfWeek.MONDAY, Month.MAY).exceptIn(1995).exceptIn(2020));
  ```

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:100-108](), [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:132-152]()

## Predefined Calendars

The system includes predefined calendars for major financial markets. Below is a table of the most important ones:

| Calendar Code | Description | Notable Holidays | Weekend Days |
|---------------|-------------|------------------|--------------|
| default | Default Calendar | New Year, Good Friday, Easter Monday, Labor Day, Christmas | Saturday, Sunday |
| nyse | New York Stock Exchange | MLK Day, Presidents' Day, Memorial Day, Independence Day, Thanksgiving | Saturday, Sunday |
| lse | London Stock Exchange | Bank Holidays, Royal Events | Saturday, Sunday |
| euronext | Euronext | New Year, Good Friday, Easter Monday, Labor Day, Christmas | Saturday, Sunday |
| asx | Australian Stock Exchange | Australia Day, ANZAC Day, King's Birthday | Saturday, Sunday |
| TARGET2 | Banking Day in Euro Zone | New Year, Good Friday, Easter Monday, Labor Day, Christmas | Saturday, Sunday |
| six | Swiss Exchange | New Year, Berchtoldstag, Good Friday, Easter Monday, Ascension Day | Saturday, Sunday |

Some specialized calendars also exist:

- **first-of-the-month**: A special calendar that only considers the first day of each month as a trading day
- **empty**: A calendar with no holidays (every weekday is a trading day)

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:100-363]()

## Calendar Usage and Integration

### Calendar Selection for Securities

Securities can be associated with specific trade calendars. When no specific calendar is assigned, the default calendar is used.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Manager as "TradeCalendarManager"
    participant Security as "Security"
    participant Calendar as "TradeCalendar"
    
    Client->>Manager: getInstance(security)
    Manager->>Security: getCalendar()
    Security-->>Manager: calendarCode
    
    alt Security has calendar code
        Manager->>Manager: CACHE.get(calendarCode)
        Manager-->>Client: security's calendar
    else No calendar code or not found
        Manager->>Manager: getDefaultInstance()
        Manager-->>Client: default calendar
    end
    
    Client->>Calendar: isHoliday(date)
    Calendar-->>Client: true/false
```

*Calendar Lookup Process for Securities*

To assign a calendar to a security:

1. Set the calendar code on the security object
2. When checking if a date is a trading day, the system will use that calendar's rules

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:404-412]()

### Default Calendar Configuration

The system supports setting a default calendar that is used when no specific calendar is assigned:

```java
TradeCalendarManager.setDefaultCalendarCode("nyse");
```

Initially, the default calendar code is set to "default".

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:375-385](), [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:89-89]()

## Internationalization

The calendar system supports multiple languages for holiday names through resource bundles.

### Holiday Name Localization

Each `HolidayName` enum constant is mapped to a localized string retrieved from resource bundles. The system includes translations for:

- English (default)
- German
- French
- Spanish
- Dutch
- Portuguese
- Czech

Example of how the same holiday appears in different languages:

| Holiday | English | German | French | Spanish |
|---------|---------|--------|--------|---------|
| CHRISTMAS | Christmas | Weihnachten | Noël | Navidad |
| GOOD_FRIDAY | Good Friday | Karfreitag | Vendredi saint | Viernes Santo |
| LABOUR_DAY | Labour day | Tag der Arbeit | Fête du travail | Día Internacional de los Trabajadores |

The system automatically selects the appropriate translation based on the user's locale settings.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/util/HolidayName.java:73-87](), [name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names.properties:1-129](), [name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_de.properties:1-129](), [name.abuchen.portfolio/src/name/abuchen/portfolio/util/holiday-names_fr.properties:1-129]()

## Special Calendar Types

### TARGET2 Calendar

The TARGET2 (Trans-European Automated Real-time Gross Settlement Express Transfer System) calendar represents banking days in the Euro zone. It's used for settlement dates of financial transactions within the European Union.

Key holidays in the TARGET2 calendar:
- New Year's Day (January 1)
- Good Friday
- Easter Monday
- Labour Day (May 1)
- Christmas Day (December 25)
- Boxing Day (December 26)

### First-of-the-Month Calendar

This special calendar is designed to only consider the first day of each month as a trading day. It's a custom implementation that overrides the standard holiday calculation methods:

```java
@Override
public boolean isHoliday(LocalDate date) {
    return date.getDayOfMonth() != 1;
}
```

This calendar is useful for recurring monthly operations or for securities that only trade on the first of each month.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:329-337](), [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:339-360]()

## Extending the Calendar System

While the core system doesn't provide direct methods for adding new calendars at runtime, you can:

1. Add new calendar definitions to the `TradeCalendarManager` static initializer
2. Create custom calendars by subclassing `TradeCalendar` and implementing custom holiday rules

When adding new holidays to existing calendars, follow these patterns:

- For fixed date holidays: `fixed(HOLIDAY_NAME, Month.MONTH, dayOfMonth)`
- For Easter-relative holidays: `easter(HOLIDAY_NAME, daysFromEaster)`  
- For weekday-based holidays: `weekday(HOLIDAY_NAME, weekOfMonth, DayOfWeek.DAY, Month.MONTH)`

You can add validity periods with `.validFrom(year)`, `.validTo(year)`, or `.onlyIn(year)` for one-time events.

Sources: [name.abuchen.portfolio/src/name/abuchen/portfolio/util/TradeCalendarManager.java:143-152]()

---

