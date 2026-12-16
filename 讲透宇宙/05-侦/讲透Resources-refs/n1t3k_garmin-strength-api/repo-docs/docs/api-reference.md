# Garmin Strength Workout API Reference

Complete reference for the Garmin Connect workout creation API.

## Table of Contents

- [Workout Structure](#workout-structure)
- [Sport Types](#sport-types)
- [Step Types](#step-types)
- [Condition Types](#condition-types)
- [Exercise Format](#exercise-format)
- [Weight Format](#weight-format)
- [Time-Based Exercises](#time-based-exercises)
- [Multi-Exercise Workouts](#multi-exercise-workouts)

---

## Workout Structure

### Top-Level Object

```json
{
  "sportType": { ... },
  "workoutName": "string",
  "description": "string (optional)",
  "workoutSegments": [ ... ]
}
```

### Workout Segment

```json
{
  "segmentOrder": 1,
  "sportType": { ... },
  "workoutSteps": [ ... ]
}
```

### Step Types

There are two main step types:

1. **RepeatGroupDTO** — Groups exercise + rest steps into sets
2. **ExecutableStepDTO** — Individual exercise or rest step

---

## Sport Types

| ID | Key | Description |
|----|-----|-------------|
| 1 | `running` | Running workouts |
| 2 | `cycling` | Cycling workouts |
| 5 | `strength_training` | Strength/resistance training |

```json
"sportType": {
  "sportTypeId": 5,
  "sportTypeKey": "strength_training",
  "displayOrder": 5
}
```

---

## Step Types

| ID | Key | Use For |
|----|-----|---------|
| 3 | `interval` | Exercise execution step |
| 5 | `rest` | Rest between sets |
| 6 | `repeat` | RepeatGroupDTO wrapper |

### RepeatGroupDTO (Sets)

Wraps exercise and rest steps to create sets:

```json
{
  "type": "RepeatGroupDTO",
  "stepOrder": 1,
  "stepType": {
    "stepTypeId": 6,
    "stepTypeKey": "repeat",
    "displayOrder": 6
  },
  "numberOfIterations": 3,
  "endCondition": {
    "conditionTypeId": 7,
    "conditionTypeKey": "iterations",
    "displayOrder": 7,
    "displayable": false
  },
  "endConditionValue": 3.0,
  "skipLastRestStep": true,
  "smartRepeat": false,
  "workoutSteps": [ ... ]
}
```

**Important:** `skipLastRestStep: true` prevents an extra rest after the final set.

### ExecutableStepDTO (Exercise)

```json
{
  "type": "ExecutableStepDTO",
  "stepOrder": 2,
  "stepType": {
    "stepTypeId": 3,
    "stepTypeKey": "interval",
    "displayOrder": 3
  },
  "endCondition": {
    "conditionTypeId": 10,
    "conditionTypeKey": "reps",
    "displayOrder": 10,
    "displayable": true
  },
  "endConditionValue": 10.0,
  "targetType": {
    "workoutTargetTypeId": 1,
    "workoutTargetTypeKey": "no.target",
    "displayOrder": 1
  },
  "category": "SQUAT",
  "exerciseName": "GOBLET_SQUAT",
  "description": "Optional notes",
  "weightValue": 6.0,
  "weightUnit": { ... }
}
```

### ExecutableStepDTO (Rest)

```json
{
  "type": "ExecutableStepDTO",
  "stepOrder": 3,
  "stepType": {
    "stepTypeId": 5,
    "stepTypeKey": "rest",
    "displayOrder": 5
  },
  "endCondition": {
    "conditionTypeId": 2,
    "conditionTypeKey": "time",
    "displayOrder": 2,
    "displayable": true
  },
  "endConditionValue": 60.0,
  "targetType": {
    "workoutTargetTypeId": 1,
    "workoutTargetTypeKey": "no.target",
    "displayOrder": 1
  }
}
```

---

## Condition Types

| ID | Key | Use For | Display Example |
|----|-----|---------|-----------------|
| 1 | `lap.button` | Manual advance | "Lap Button Press" |
| 2 | `time` | Duration (seconds) | "60s" |
| 7 | `iterations` | RepeatGroup sets | Hidden |
| 10 | `reps` | Exercise repetitions | "10 reps" |

**Critical:** Use `conditionTypeId: 10` for reps, NOT `7`. ID 7 is for iterations/sets only.

---

## Exercise Format

Exercises are specified with two fields at the step level:

```json
{
  "category": "SQUAT",
  "exerciseName": "GOBLET_SQUAT"
}
```

### ❌ Wrong Formats (Don't Use)

```json
// These do NOT work:
"exerciseCategoryDTO": {"exerciseCategoryKey": "SQUAT"}
"exerciseNameDTO": {"exerciseNameKey": "GOBLET_SQUAT"}
"exerciseType": {"category": "SQUAT"}
```

### ✅ Correct Format

```json
"category": "SQUAT",
"exerciseName": "GOBLET_SQUAT"
```

See [Exercise Catalog](exercise-catalog.md) for all available exercises.

---

## Weight Format

```json
"weightValue": 6.0,
"weightUnit": {
  "unitId": 8,
  "unitKey": "kilogram",
  "factor": 1000.0
}
```

- `weightValue` — Weight in kilograms (decimal)
- `factor: 1000.0` — Converts to grams internally
- Displays as "6 kg" in the Garmin app

---

## Time-Based Exercises

For exercises measured in time (planks, holds, etc.), use `conditionTypeId: 2`:

```json
{
  "type": "ExecutableStepDTO",
  "stepOrder": 2,
  "stepType": {
    "stepTypeId": 3,
    "stepTypeKey": "interval"
  },
  "endCondition": {
    "conditionTypeId": 2,
    "conditionTypeKey": "time",
    "displayOrder": 2,
    "displayable": true
  },
  "endConditionValue": 60.0,
  "category": "PLANK",
  "exerciseName": "SIDE_PLANK"
}
```

This displays as "60s" in the app.

---

## Multi-Exercise Workouts

For workouts with multiple exercises, increment `stepOrder` continuously across all steps:

```
RepeatGroupDTO (stepOrder: 1)
  └─ ExecutableStepDTO exercise (stepOrder: 2)
  └─ ExecutableStepDTO rest (stepOrder: 3)
RepeatGroupDTO (stepOrder: 4)
  └─ ExecutableStepDTO exercise (stepOrder: 5)
  └─ ExecutableStepDTO rest (stepOrder: 6)
RepeatGroupDTO (stepOrder: 7)
  └─ ExecutableStepDTO exercise (stepOrder: 8)
  └─ ExecutableStepDTO rest (stepOrder: 9)
```

---

## Target Type

Most strength exercises use "no target":

```json
"targetType": {
  "workoutTargetTypeId": 1,
  "workoutTargetTypeKey": "no.target",
  "displayOrder": 1
}
```

This field is optional for basic workouts.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/workout-service/workout` | Create new workout |
| GET | `/workout-service/workouts` | List all workouts |
| GET | `/workout-service/workout/{id}` | Get workout by ID |
| PUT | `/workout-service/workout/{id}` | Update workout |
| DELETE | `/workout-service/workout/{id}` | Delete workout |
| POST | `/workout-service/schedule/{id}` | Schedule workout |

Base URL: `https://connect.garmin.com`

---

## Complete Example

3×10 Barbell Bench Press @ 60kg with 90s rest:

```json
{
  "sportType": {
    "sportTypeId": 5,
    "sportTypeKey": "strength_training",
    "displayOrder": 5
  },
  "workoutName": "Bench Press Day",
  "description": "Focus on controlled movement",
  "workoutSegments": [{
    "segmentOrder": 1,
    "sportType": {
      "sportTypeId": 5,
      "sportTypeKey": "strength_training",
      "displayOrder": 5
    },
    "workoutSteps": [{
      "type": "RepeatGroupDTO",
      "stepOrder": 1,
      "stepType": {
        "stepTypeId": 6,
        "stepTypeKey": "repeat",
        "displayOrder": 6
      },
      "numberOfIterations": 3,
      "endCondition": {
        "conditionTypeId": 7,
        "conditionTypeKey": "iterations",
        "displayOrder": 7,
        "displayable": false
      },
      "endConditionValue": 3.0,
      "skipLastRestStep": true,
      "smartRepeat": false,
      "workoutSteps": [
        {
          "type": "ExecutableStepDTO",
          "stepOrder": 2,
          "stepType": {
            "stepTypeId": 3,
            "stepTypeKey": "interval",
            "displayOrder": 3
          },
          "endCondition": {
            "conditionTypeId": 10,
            "conditionTypeKey": "reps",
            "displayOrder": 10,
            "displayable": true
          },
          "endConditionValue": 10.0,
          "targetType": {
            "workoutTargetTypeId": 1,
            "workoutTargetTypeKey": "no.target",
            "displayOrder": 1
          },
          "category": "BENCH_PRESS",
          "exerciseName": "BARBELL_BENCH_PRESS",
          "weightValue": 60.0,
          "weightUnit": {
            "unitId": 8,
            "unitKey": "kilogram",
            "factor": 1000.0
          }
        },
        {
          "type": "ExecutableStepDTO",
          "stepOrder": 3,
          "stepType": {
            "stepTypeId": 5,
            "stepTypeKey": "rest",
            "displayOrder": 5
          },
          "endCondition": {
            "conditionTypeId": 2,
            "conditionTypeKey": "time",
            "displayOrder": 2,
            "displayable": true
          },
          "endConditionValue": 90.0,
          "targetType": {
            "workoutTargetTypeId": 1,
            "workoutTargetTypeKey": "no.target",
            "displayOrder": 1
          }
        }
      ]
    }]
  }]
}
```
