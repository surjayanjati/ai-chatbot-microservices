import { Router } from "express";
import multer from "multer";
import { MealDbHelper } from "../helper/meal_db_helper.js";
import { MealService } from "../services/meal_service.js";
import { MealController } from "../controller/meal_controller.js";
import { authMiddleware, storageConfig } from "../registry/package_registry.js";
import { MealUtils } from "../utils/meal_utils.js";

const upload = multer({ storage: multer.memoryStorage() });
const mealController = new MealController(
    new MealService(new MealDbHelper()),
    new MealUtils(),
    storageConfig,
);

const mealRouter = Router();

mealRouter.post("/upload", authMiddleware.isUser, upload.single("file"), mealController.uploadMealFile);
mealRouter.post("/", authMiddleware.isUser, upload.single("file"), mealController.createMeal);
mealRouter.get("/", authMiddleware.isUser, mealController.getMeals);
mealRouter.post("/ingredients", authMiddleware.isUser, mealController.createIngredient);
mealRouter.get("/ingredients", authMiddleware.isUser, mealController.listIngredients);

export default mealRouter;
