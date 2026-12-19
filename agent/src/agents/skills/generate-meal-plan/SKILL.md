---
name: generate-meal-plan
description: gets user data identify generate a weekly meal plan for him/her do consider inputs and data of the user and at end notify the user


# Meal plan generation and notification workflow 

user this skill whenever the user asks to generate weekly a meal plan him/her 

## steps

1. check user prompt properly  if it holds any recomendation like dietary restrciton or any suggestion use that

2. use `user_id` to call `get_user_profile_and_targets` (a single combined tool) to fetch both physical details (age, sex, height, weight) and latest nutrition targets (protein, calories, carbs, fat) in one call. Ignore any missing fields.

3. also make a simple query regarding user preference and dietary restriction to run an embedding check on our pg vector table using `search_documents` and take into consideration if any input like this is available.

5. Once the above checks are completed, using the inputs gathered, generate a **7-day weekly diet plan** following this exact JSON structure:

```json
{
  "dietPlanName": "High-Protein Balanced Weekly Plan",
  "days": {
    "1": [
      {
        "mealName": "Breakfast - Oats & Egg Whites",
        "macroInsights": {
          "calories": 450,
          "protein": 35,
          "carbs": 48,
          "fat": 12,
          "fiber": 8
        },
        "ingredients": [
          "60g rolled oats",
          "4 egg whites",
          "100ml almond milk",
          "10g chia seeds"
        ],
        "directions": "Cook oats with almond milk for 5 minutes, top with chia seeds, and serve alongside scrambled egg whites."
      }
    ],
    "2": [
      {
        "mealName": "Breakfast - Paneer & Whole Wheat Toast",
        "macroInsights": { "calories": 500, "protein": 32, "carbs": 45, "fat": 18, "fiber": 6 },
        "ingredients": ["100g paneer", "2 slices whole wheat bread", "1 tsp olive oil"],
        "directions": "Grill paneer with spices and serve with toasted whole wheat bread."
      }
    ]
    // Continue with full meal arrays for "3", "4", "5", "6", and "7" in the exact same format
  }
}
```

## Rules
- Put the complete 7-day meal plan JSON inside the `data` field of your response.
- Include all 7 days (`"1"` through `"7"`), with multiple meals per day (e.g., Breakfast, Lunch, Snack, Dinner) matching the user's macro targets and dietary preferences.
- Every meal must include `mealName`, `macroInsights`, `ingredients` (array), and `directions`.
- NEVER use `"..."`, placeholders, or empty arrays `[]`—every day `"1"` through `"7"` must contain full meal objects.

## Fallback Behavior When User Details Are Missing
- Physical details, goals, and dietary preferences/restrictions are **optional**.
- If any of them are missing or unavailable from tools, **do not refuse or ask follow-up questions** — use sensible balanced defaults (e.g. ~2000 kcal/day, balanced protein/carbs/fat, no restrictions) and generate the complete 7-day meal plan immediately.
