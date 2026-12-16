import mongoose from "mongoose";
import dotenv from "dotenv";

dotenv.config();

export class MongoConfig {
    async init(): Promise<void> {
        const uri = process.env.MONGO_URI;
        if (!uri) {
            throw new Error("MONGO_URI is not defined in environment variables");
        }
        await mongoose.connect(uri);
        console.log("MongoDB connected successfully");
    }

    async close(): Promise<void> {
        await mongoose.disconnect();
        console.log("MongoDB disconnected");
    }
}

export const mongo_config = new MongoConfig();
