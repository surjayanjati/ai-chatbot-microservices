import { Response } from "express";
import type { AuthenticatedRequest } from "@flexmantra/auth";
import { SubscriptionService } from "../services/subscription_service.js";

export class SubscriptionController {
    constructor(private readonly subscriptionService: SubscriptionService) {}

    createSubscription = async (req: AuthenticatedRequest, res: Response): Promise<void> => {
        try {
            const user_id = String(req.user?.id || "");
            const {
                planName,
                status,
                startDate,
                endDate,
                amount,
                currency,
                paymentProvider,
                transactionId,
            } = req.body;

            if (
                !user_id ||
                !planName ||
                !startDate ||
                !endDate ||
                amount === undefined
            ) {
                res.status(400).json({
                    success: false,
                    message:
                        "user_id, planName, startDate, endDate, and amount are required",
                });
                return;
            }

            const subscription =
                await this.subscriptionService.createSubscription({
                    user_id,
                    planName,
                    status,
                    startDate: new Date(startDate),
                    endDate: new Date(endDate),
                    amount: Number(amount),
                    currency,
                    paymentProvider,
                    transactionId,
                });

            res.status(201).json({
                success: true,
                data: subscription,
            });
        } catch (error) {
            console.error("createSubscription error:", error);
            res.status(500).json({
                success: false,
                message: "Failed to create subscription",
            });
        }
    };

    getAllSubscriptions = async (
        req: AuthenticatedRequest,
        res: Response,
    ): Promise<void> => {
        try {
            const user_id = String(req.user?.id || "");
            if (!user_id) {
                res.status(400).json({
                    success: false,
                    message: "user_id is required",
                });
                return;
            }

            const subscriptions =
                await this.subscriptionService.getAllSubscriptions(user_id);
            res.json({
                success: true,
                data: subscriptions,
            });
        } catch (error) {
            console.error("getAllSubscriptions error:", error);
            res.status(500).json({
                success: false,
                message: "Failed to fetch subscriptions",
            });
        }
    };

    getLatestSubscription = async (
        req: AuthenticatedRequest,
        res: Response,
    ): Promise<void> => {
        try {
            const user_id = String(req.user?.id || "");
            if (!user_id) {
                res.status(400).json({
                    success: false,
                    message: "user_id is required",
                });
                return;
            }

            const subscription =
                await this.subscriptionService.getLatestSubscription(user_id);
            if (!subscription) {
                res.status(404).json({
                    success: false,
                    message: "No subscription found for this user",
                });
                return;
            }

            res.json({
                success: true,
                data: subscription,
            });
        } catch (error) {
            console.error("getLatestSubscription error:", error);
            res.status(500).json({
                success: false,
                message: "Failed to fetch latest subscription",
            });
        }
    };
}
