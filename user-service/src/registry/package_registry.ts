import dotenv from "dotenv";
import {
    AuthMiddleware,
    CookieManager,
    MongoConfig,
    TokenManager,
} from "@flexmantra/auth";
import { UserModel } from "../models/user_model.js";

dotenv.config();

const accessSecret = process.env.JWT_ACCESS_SECRET || "";
const refreshSecret = process.env.JWT_REFRESH_SECRET || "";

const mongoUri = process.env.MONGO_URI || "";
export const mongoConfig = mongoUri ? new MongoConfig(mongoUri) : null;

export const tokenManager = new TokenManager({
    accessSecret,
    refreshSecret,
});

export const cookieManager = new CookieManager({
    httpOnly: true,
    sameSite: "lax",
});

export const authMiddleware = new AuthMiddleware(
    tokenManager,
    cookieManager,
    async (userId: string) => {
        const user = await UserModel.findOne({ user_id: userId }).lean();
        if (!user) return null;
        return {
            id: user.user_id,
            ...(user.email ? { email: user.email } : {}),
            ...(user.name ? { name: user.name } : {}),
            premium: user.isPremium ?? false,
            isActive: true,
        };
    },
);
