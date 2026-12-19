import {
    CreateSubscriptionInput,
    SubscriptionDbHelper,
} from "../helper/subscription_db_helper.js";
import { ISubscription } from "../models/subscription_model.js";

export class SubscriptionService {
    constructor(private readonly subscriptionDbHelper: SubscriptionDbHelper) {}

    async createSubscription(
        input: CreateSubscriptionInput,
    ): Promise<ISubscription> {
        return this.subscriptionDbHelper.createSubscription(input);
    }

    async getAllSubscriptions(user_id: string): Promise<ISubscription[]> {
        return this.subscriptionDbHelper.getAllSubscriptionsByUserId(user_id);
    }

    async getLatestSubscription(
        user_id: string,
    ): Promise<ISubscription | null> {
        return this.subscriptionDbHelper.getLatestSubscriptionByUserId(user_id);
    }
}
