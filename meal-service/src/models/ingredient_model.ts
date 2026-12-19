import mongoose, { Schema, Document } from "mongoose";

export interface IIngredient extends Document {
    name: string;
    calories: number;
    protein: number;
    carbs: number;
    fat: number;
    fiber?: number;
    servingSize: number;
    servingUnit: string;
    createdAt: Date;
    updatedAt: Date;
}

const ingredientSchema = new Schema<IIngredient>(
    {
        name: { type: String, required: true, trim: true, index: true },
        calories: { type: Number, required: true, default: 0 },
        protein: { type: Number, required: true, default: 0 },
        carbs: { type: Number, required: true, default: 0 },
        fat: { type: Number, required: true, default: 0 },
        fiber: { type: Number, default: 0 },
        servingSize: { type: Number, required: true, default: 100 },
        servingUnit: { type: String, required: true, default: "g", trim: true },
    },
    { timestamps: true },
);

export const IngredientModel = mongoose.model<IIngredient>(
    "ingredients",
    ingredientSchema,
);
