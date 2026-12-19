import type { Response } from "express";
import type { AuthenticatedRequest } from "@flexmantra/auth";
import { mongoConfig } from "../registry/package_registry.js";

export class ConfigController {
    getConfig = async (req: AuthenticatedRequest, res: Response): Promise<void> => {
        try {
            const key = String(req.query.key || "general-settings");
            if (!mongoConfig) {
                res.status(500).json({ success: false, message: "MongoConfig not initialized" });
                return;
            }
            const col = await mongoConfig.getCollection("app_configs");
            const doc = await col.findOne({ key });
            res.json({ success: true, data: doc?.value ?? {} });
        } catch (error: any) {
            res.status(500).json({ success: false, message: error.message });
        }
    };

    upsertConfig = async (req: AuthenticatedRequest, res: Response): Promise<void> => {
        try {
            const { key = "general-settings", value } = req.body;
            if (!mongoConfig) {
                res.status(500).json({ success: false, message: "MongoConfig not initialized" });
                return;
            }
            const col = await mongoConfig.getCollection("app_configs");
            await col.updateOne(
                { key },
                { $set: { key, value, updatedAt: new Date() } },
                { upsert: true },
            );
            res.json({ success: true, message: "Config updated", data: { key, value } });
        } catch (error: any) {
            res.status(500).json({ success: false, message: error.message });
        }
    };

    addAgentRoute = async (req: AuthenticatedRequest, res: Response): Promise<void> => {
        try {
            const { keyword, agent_name } = req.body;
            if (!keyword || !agent_name) {
                res.status(400).json({ success: false, message: "keyword and agent_name are required" });
                return;
            }
            if (!mongoConfig) {
                res.status(500).json({ success: false, message: "MongoConfig not initialized" });
                return;
            }
            const col = await mongoConfig.getCollection("agent_routes");
            await col.insertOne({ keyword, agent_name, createdAt: new Date() });
            res.status(201).json({ success: true, message: "Agent route added", data: { keyword, agent_name } });
        } catch (error: any) {
            res.status(500).json({ success: false, message: error.message });
        }
    };
}
