---
name: generate-workout-plan
description: Gather user physical details, workout goals, and preferences to generate a 7-day weekly workout plan.
---

# Weekly Workout Plan Generation Workflow

Use this skill whenever the user asks to generate a weekly workout plan or training routine.

## Steps
1. Check the user prompt for any specific preferences, injuries, equipment, or schedule constraints.
2. Call `get_workout_context` with `user_id` to fetch physical details (`age`, `sex`, `height`, `weight`) and workout goals (`goal`, `targetWeight`, `activityLevel`, `gymAccess`). If any optional fields are `null`/missing, ignore them and still generate the plan.
3. Call `search_documents` with `user_id` and a simple query about workout preferences, injuries, or equipment to check stored notes.
4. Once checks are complete, generate a **7-day weekly workout plan** inside the `data` field (as a valid JSON string) following this exact structure:

```json
{
  "workoutPlanName": "4-Day Upper/Lower + Cardio Plan",
  "days": {
    "1": [
      {
        "exerciseName": "Barbell Bench Press",
        "sets": 4,
        "reps": "8-10",
        "restSeconds": 90,
        "cardio": null,
        "notes": "Focus on controlled eccentric."
      },
      {
        "exerciseName": "Incline Treadmill Walk",
        "sets": 1,
        "reps": "1",
        "restSeconds": 0,
        "cardio": {
          "type": "Treadmill",
          "durationMinutes": 20
        },
        "notes": "Moderate pace post-lifting."
      }
    ],
    "2": [
      {
        "exerciseName": "Barbell Back Squat",
        "sets": 4,
        "reps": "8-10",
        "restSeconds": 120,
        "cardio": null,
        "notes": "Keep core braced."
      }
    ]
    // Continue with full exercise arrays for "3", "4", "5", "6", and "7" (include active recovery/rest day exercises or cardio where appropriate, never leave any day empty)
  }
}
```

## Rules
- Put the complete 7-day workout plan JSON inside the `data` field of your response.
- Include all 7 days (`"1"` through `"7"`).
- Every exercise must include `exerciseName`, `sets`, `reps`, `restSeconds`, `cardio` (object or `null`), and `notes`.
- NEVER use `"..."`, placeholders, or empty arrays `[]`—every day `"1"` through `"7"` must contain full exercise objects.
