import { SubscriptionDbHelper } from "../helper/subscription_db_helper.js";
import { SubscriptionService } from "../services/subscription_service.js";
import { SubscriptionController } from "../controller/subscription_controller.js";

const subscriptionDbHelper = new SubscriptionDbHelper();
const subscriptionService = new SubscriptionService(subscriptionDbHelper);
export const subscriptionController = new SubscriptionController(
    subscriptionService,
);
