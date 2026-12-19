import type { AuthenticatedRequest } from "@flexmantra/auth";
import { storagePathMapper } from "../registry/package_registry.js";
import { IMealIngredient } from "../models/meal_model.js";

export class MealUtils {
    validateCreateMealInput(req: AuthenticatedRequest) {
        const user_id = String(req.user?.id || "");
        const file = req.file;
        const mealName = typeof req.body?.mealName === "string" ? req.body.mealName.trim() : undefined;

        if (!user_id) {
            throw new Error("Authenticated user_id is required");
        }
        if (!file && !mealName) {
            throw new Error("Either an image file or mealName is required");
        }

        return {
            user_id,
            ...(file ? { file } : {}),
            mealName: mealName || (file ? file.originalname : "New Meal"),
        };
    }

    buildImageKey(userId: string, file: Express.Multer.File): string {
        return storagePathMapper.getPath("meals", userId, file.originalname);
    }

    sumMacros(ingredients: IMealIngredient[]) {
        return ingredients.reduce(
            (acc, item) => ({
                totalCalories: acc.totalCalories + (item.calories || 0) * (item.quantity || 1),
                totalProtein: acc.totalProtein + (item.protein || 0) * (item.quantity || 1),
                totalCarbs: acc.totalCarbs + (item.carbs || 0) * (item.quantity || 1),
                totalFat: acc.totalFat + (item.fat || 0) * (item.quantity || 1),
            }),
            { totalCalories: 0, totalProtein: 0, totalCarbs: 0, totalFat: 0 },
        );
    }
}
