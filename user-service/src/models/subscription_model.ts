import mongoose, { Schema, Document } from "mongoose";

export interface ISubscription extends Document {
    user_id: string;
    planName: string;
    status: "active" | "expired" | "cancelled";
    startDate: Date;
    endDate: Date;
    amount: number;
    currency: string;
    paymentProvider?: string;
    transactionId?: string;
    createdAt: Date;
    updatedAt: Date;
}

const subscriptionSchema = new Schema<ISubscription>(
    {
        user_id: { type: String, required: true, index: true },
        planName: { type: String, required: true, trim: true },
        status: {
            type: String,
            enum: ["active", "expired", "cancelled"],
            required: true,
            default: "active",
        },
        startDate: { type: Date, required: true },
        endDate: { type: Date, required: true },
        amount: { type: Number, required: true },
        currency: { type: String, required: true, default: "USD", trim: true },
        paymentProvider: { type: String, trim: true },
        transactionId: { type: String, trim: true },
    },
    { timestamps: true },
);

export const SubscriptionModel = mongoose.model<ISubscription>(
    "subscriptions",
    subscriptionSchema,
);
