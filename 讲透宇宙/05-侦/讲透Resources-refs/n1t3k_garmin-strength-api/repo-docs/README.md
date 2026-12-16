# Garmin Strength Workout API

> **Unofficial documentation for creating strength/resistance training workouts programmatically via the Garmin Connect API**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## ⚠️ Disclaimer

- **Unofficial & Reverse-Engineered** — This documentation was created through reverse engineering of the Garmin Connect API
- **Made with AI Assistance** — Documentation compiled and structured with the help of AI
- **Use at Your Own Risk** — No warranty provided; API may change without notice
- **Not Affiliated with Garmin** — This project is not endorsed by or affiliated with Garmin Ltd. or its subsidiaries

---

## Overview

This repository documents the undocumented Garmin Connect API for creating strength training workouts. While Garmin provides apps for manual workout creation, there's no official API documentation for programmatic access. This fills that gap.

**What you can do:**
- Create custom strength workouts with exercises, sets, reps, and weights
- Specify rest times between sets
- Use 1000+ official Garmin exercises from the FIT SDK
- Schedule workouts to your Garmin calendar

## Quick Start

### Minimal Working Example

A workout with 3×10 Goblet Squats at 6kg with 60s rest between sets:

```json
{
  "sportType": {
    "sportTypeId": 5,
    "sportTypeKey": "strength_training"
  },
  "workoutName": "My First Workout",
  "workoutSegments": [{
    "segmentOrder": 1,
    "sportType": {
      "sportTypeId": 5,
      "sportTypeKey": "strength_training"
    },
    "workoutSteps": [{
      "type": "RepeatGroupDTO",
      "stepOrder": 1,
      "stepType": {
        "stepTypeId": 6,
        "stepTypeKey": "repeat"
      },
      "numberOfIterations": 3,
      "endCondition": {
        "conditionTypeId": 7,
        "conditionTypeKey": "iterations"
      },
      "endConditionValue": 3.0,
      "skipLastRestStep": true,
      "workoutSteps": [
        {
          "type": "ExecutableStepDTO",
          "stepOrder": 2,
          "stepType": {
            "stepTypeId": 3,
            "stepTypeKey": "interval"
          },
          "endCondition": {
            "conditionTypeId": 10,
            "conditionTypeKey": "reps"
          },
          "endConditionValue": 10.0,
          "category": "SQUAT",
          "exerciseName": "GOBLET_SQUAT",
          "weightValue": 6.0,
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
            "stepTypeKey": "rest"
          },
          "endCondition": {
            "conditionTypeId": 2,
            "conditionTypeKey": "time"
          },
          "endConditionValue": 60.0
        }
      ]
    }]
  }]
}
```

### Key Concepts

| Concept | Implementation |
|---------|----------------|
| **Sets** | `RepeatGroupDTO` with `numberOfIterations` |
| **Reps** | `conditionTypeId: 10`, `conditionTypeKey: "reps"` |
| **Rest** | `stepTypeId: 5`, `stepTypeKey: "rest"` |
| **Time** | `conditionTypeId: 2`, `conditionTypeKey: "time"` |
| **Weight** | `weightValue` + `weightUnit` object |
| **Exercise** | `category` + `exerciseName` fields |

## Documentation

- **[API Reference](docs/api-reference.md)** — Complete field reference, step types, condition types
- **[Exercise Catalog](docs/exercise-catalog.md)** — 1000+ exercises across 33 categories

## Examples

- [`simple-workout.json`](examples/simple-workout.json) — Single exercise, 3 sets
- [`home-bands-kettlebell.json`](examples/home-bands-kettlebell.json) — Home workout with resistance bands and kettlebell
- [`gym-full-body.json`](examples/gym-full-body.json) — Full gym workout with multiple exercises

## API Endpoint

```
POST https://connect.garmin.com/workout-service/workout
Content-Type: application/json
Authorization: Bearer <your_token>
```

**Note:** Authentication requires OAuth tokens from Garmin Connect. See projects like [garminconnect](https://github.com/cyberjunky/python-garminconnect) for authentication handling.

## Common Mistakes

❌ **Wrong exercise format:**
```json
"exerciseCategoryDTO": {"exerciseCategoryKey": "SQUAT"}
```

✅ **Correct:**
```json
"category": "SQUAT",
"exerciseName": "GOBLET_SQUAT"
```

❌ **Wrong reps condition:**
```json
"conditionTypeId": 7  // This is for iterations, not reps!
```

✅ **Correct:**
```json
"conditionTypeId": 10,
"conditionTypeKey": "reps"
```

❌ **Wrong rest step type:**
```json
"stepTypeId": 4,
"stepTypeKey": "recovery"  // Shows "--" in app
```

✅ **Correct:**
```json
"stepTypeId": 5,
"stepTypeKey": "rest"
```

## Tools

### Workout Builder CLI

Generate workout JSON from simple command-line arguments:

```bash
python tools/workout_builder.py \
  --name "Home Workout" \
  --exercise "PUSH_UP:3x15" \
  --exercise "GOBLET_SQUAT:4x10:6kg" \
  --exercise "PLANK:3x45s" \
  --rest 60
```

**Exercise format:** `EXERCISE_NAME:SETSxREPS[:WEIGHTkg]`
- `PUSH_UP:3x15` — 3 sets of 15 reps
- `PLANK:3x60s` — 3 sets of 60 seconds (time-based)
- `GOBLET_SQUAT:4x10:8kg` — 4 sets of 10 reps at 8kg

**Options:**
- `--name, -n` — Workout name (required)
- `--exercise, -e` — Exercise spec (can be repeated)
- `--rest, -r` — Rest between sets in seconds (default: 60)
- `--output, -o` — Output file (default: stdout)
- `--compact` — Compact JSON output

### Validator

- [`tools/validate.py`](tools/validate.py) — Basic JSON structure validator

## Contributing

Found an issue or want to add more documentation? PRs welcome!

## License

MIT License — see [LICENSE](LICENSE)

---

*Last updated: February 2026*
