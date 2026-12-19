import { CreateMealInput, MealDbHelper } from "../helper/meal_db_helper.js";
import { IIngredient } from "../models/ingredient_model.js";
import { IMeal } from "../models/meal_model.js";

export class MealService {
    constructor(private readonly mealDbHelper: MealDbHelper) {}

    async createIngredient(data: Partial<IIngredient>): Promise<IIngredient> {
        return this.mealDbHelper.createIngredient(data);
    }

    async listIngredients(): Promise<IIngredient[]> {
        return this.mealDbHelper.listIngredients();
    }

    async createMeal(input: CreateMealInput): Promise<IMeal> {
        return this.mealDbHelper.createMeal(input);
    }

    async getMealsByUser(user_id: string): Promise<IMeal[]> {
        return this.mealDbHelper.getMealsByUser(user_id);
    }
}
