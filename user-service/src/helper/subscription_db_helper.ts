import {
    ISubscription,
    SubscriptionModel,
} from "../models/subscription_model.js";
import { UserModel } from "../models/user_model.js";

export interface CreateSubscriptionInput {
    user_id: string;
    planName: string;
    status?: "active" | "expired" | "cancelled";
    startDate: Date;
    endDate: Date;
    amount: number;
    currency?: string;
    paymentProvider?: string;
    transactionId?: string;
}

export class SubscriptionDbHelper {
    async createSubscription(
        input: CreateSubscriptionInput,
    ): Promise<ISubscription> {
        const subscription = await SubscriptionModel.create(input);
        const isActive = (input.status ?? "active") === "active";
        await UserModel.updateOne(
            { user_id: input.user_id },
            { $set: { isPremium: isActive } },
        );
        return subscription;
    }

    async getAllSubscriptionsByUserId(
        user_id: string,
    ): Promise<ISubscription[]> {
        return SubscriptionModel.find({ user_id })
            .sort({ createdAt: -1 })
            .lean<ISubscription[]>();
    }

    async getLatestSubscriptionByUserId(
        user_id: string,
    ): Promise<ISubscription | null> {
        return SubscriptionModel.findOne({ user_id })
            .sort({ createdAt: -1 })
            .lean<ISubscription | null>();
    }
}
