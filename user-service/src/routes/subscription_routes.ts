import { Router } from "express";
import { subscriptionController } from "../registry/subscription_registry.js";
import { authMiddleware } from "../registry/package_registry.js";

const subscriptionRouter = Router();

subscriptionRouter.post("/", authMiddleware.isUser, subscriptionController.createSubscription);
subscriptionRouter.get(
    "/latest",
    authMiddleware.isUser,
    subscriptionController.getLatestSubscription,
);
subscriptionRouter.get("/", authMiddleware.isUser, subscriptionController.getAllSubscriptions);

export default subscriptionRouter;
