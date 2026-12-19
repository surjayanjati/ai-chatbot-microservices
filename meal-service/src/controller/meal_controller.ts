import { Response } from "express";
import type { AuthenticatedRequest, StorageConfig } from "@flexmantra/auth";
import { MealService } from "../services/meal_service.js";
import { MealUtils } from "../utils/meal_utils.js";

export class MealController {
    constructor(
        private readonly mealService: MealService,
        private readonly mealUtils: MealUtils,
        private readonly storageConfig: StorageConfig | null,
    ) {}

    uploadMealFile = async (req: AuthenticatedRequest, res: Response): Promise<void> => {
        try {
            const file = req.file;
            if (!file) {
                res.status(400).json({ success: false, message: "No file uploaded" });
                return;
            }
            res.status(200).json({
                success: true,
                message: "Meal image received",
                data: {
                    user_id: req.user?.id,
                    originalName: file.originalname,
                    mimeType: file.mimetype,
                    size: file.size,
                },
            });
        } catch (error: any) {
            res.status(500).json({ success: false, message: error.message });
        }
    };

    createMeal = async (req: AuthenticatedRequest, res: Response): Promise<void> => {
        try {
            const { user_id, file, mealName } = this.mealUtils.validateCreateMealInput(req);

            let imageUrl: string | undefined;
            if (file && this.storageConfig) {
                const key = this.mealUtils.buildImageKey(user_id, file);
                imageUrl = await this.storageConfig.upload(file.buffer, key, file.mimetype);
            }

            const meal = await this.mealService.createMeal({
                user_id,
                mealName,
                status: "processing",
                imageUrl,
                ingredients: [],
            });
            res.status(201).json({
                success: true,
                data: {
                    id: meal._id,
                    status: meal.status,
                },
            });
        } catch (error: any) {
            res.status(400).json({ success: false, message: error.message });
        }
    };

    getMeals = async (req: AuthenticatedRequest, res: Response): Promise<void> => {
        try {
            const user_id = String(req.user?.id || "");
            const meals = await this.mealService.getMealsByUser(user_id);
            res.json({ success: true, data: meals });
        } catch (error: any) {
            res.status(500).json({ success: false, message: error.message });
        }
    };

    createIngredient = async (req: AuthenticatedRequest, res: Response): Promise<void> => {
        try {
            const ingredient = await this.mealService.createIngredient(req.body);
            res.status(201).json({ success: true, data: ingredient });
        } catch (error: any) {
            res.status(500).json({ success: false, message: error.message });
        }
    };

    listIngredients = async (_req: AuthenticatedRequest, res: Response): Promise<void> => {
        try {
            const ingredients = await this.mealService.listIngredients();
            res.json({ success: true, data: ingredients });
        } catch (error: any) {
            res.status(500).json({ success: false, message: error.message });
        }
    };
}
