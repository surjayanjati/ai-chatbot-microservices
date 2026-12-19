import { IngredientModel, IIngredient } from "../models/ingredient_model.js";
import { IMeal, IMealIngredient, MealModel } from "../models/meal_model.js";

export interface CreateMealInput {
    user_id: string;
    mealName: string;
    mealType?: "breakfast" | "lunch" | "dinner" | "snack";
    status?: "processing" | "succeeded" | "failed";
    imageUrl?: string;
    ingredients: IMealIngredient[];
}

export class MealDbHelper {
    async createIngredient(data: Partial<IIngredient>): Promise<IIngredient> {
        return IngredientModel.create(data);
    }

    async listIngredients(): Promise<IIngredient[]> {
        return IngredientModel.find().sort({ name: 1 }).lean<IIngredient[]>();
    }

    async createMeal(input: CreateMealInput): Promise<IMeal> {
        const totals = input.ingredients.reduce(
            (acc, item) => ({
                totalCalories: acc.totalCalories + (item.calories || 0) * (item.quantity || 1),
                totalProtein: acc.totalProtein + (item.protein || 0) * (item.quantity || 1),
                totalCarbs: acc.totalCarbs + (item.carbs || 0) * (item.quantity || 1),
                totalFat: acc.totalFat + (item.fat || 0) * (item.quantity || 1),
            }),
            { totalCalories: 0, totalProtein: 0, totalCarbs: 0, totalFat: 0 },
        );

        return MealModel.create({
            ...input,
            ...totals,
        });
    }

    async getMealsByUser(user_id: string): Promise<IMeal[]> {
        return MealModel.find({ user_id })
            .sort({ loggedAt: -1 })
            .lean<IMeal[]>();
    }
}
