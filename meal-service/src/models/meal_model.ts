import mongoose, { Schema, Document, Types } from "mongoose";

export interface IMealIngredient {
    ingredientId?: Types.ObjectId | string;
    name: string;
    quantity: number;
    calories: number;
    protein: number;
    carbs: number;
    fat: number;
}

export interface IMeal extends Document {
    user_id: string;
    mealName: string;
    mealType: "breakfast" | "lunch" | "dinner" | "snack";
    status: "processing" | "succeeded" | "failed";
    imageUrl?: string;
    ingredients: IMealIngredient[];
    totalCalories: number;
    totalProtein: number;
    totalCarbs: number;
    totalFat: number;
    loggedAt: Date;
    createdAt: Date;
    updatedAt: Date;
}

const mealIngredientSchema = new Schema<IMealIngredient>(
    {
        ingredientId: { type: Schema.Types.ObjectId, ref: "ingredients" },
        name: { type: String, required: true, trim: true },
        quantity: { type: Number, required: true, default: 1 },
        calories: { type: Number, required: true, default: 0 },
        protein: { type: Number, required: true, default: 0 },
        carbs: { type: Number, required: true, default: 0 },
        fat: { type: Number, required: true, default: 0 },
    },
    { _id: false },
);

const mealSchema = new Schema<IMeal>(
    {
        user_id: { type: String, required: true, index: true },
        mealName: { type: String, required: true, trim: true },
        mealType: {
            type: String,
            enum: ["breakfast", "lunch", "dinner", "snack"],
            default: "lunch",
        },
        status: {
            type: String,
            enum: ["processing", "succeeded", "failed"],
            default: "processing",
        },
        imageUrl: { type: String, trim: true },
        ingredients: { type: [mealIngredientSchema], default: [] },
        totalCalories: { type: Number, required: true, default: 0 },
        totalProtein: { type: Number, required: true, default: 0 },
        totalCarbs: { type: Number, required: true, default: 0 },
        totalFat: { type: Number, required: true, default: 0 },
        loggedAt: { type: Date, default: Date.now },
    },
    { timestamps: true },
);

export const MealModel = mongoose.model<IMeal>("meals", mealSchema);
