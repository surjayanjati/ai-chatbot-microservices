import type { Response } from "express";
import type { AuthenticatedRequest } from "@flexmantra/auth";
import { storageConfig, storagePathMapper } from "../registry/package_registry.js";
import { EmbeddingGrpcClient } from "../utils/embedding_grpc_client.js";

export class UploadController {
    constructor(private readonly embeddingClient: EmbeddingGrpcClient) {}

    uploadFile = async (req: AuthenticatedRequest, res: Response): Promise<void> => {
        try {
            const userId = String(req.user?.id || "");
            const file = req.file;
            if (!file) {
                res.status(400).json({ success: false, message: "No file uploaded" });
                return;
            }

            let fileUrl: string | undefined;
            if (storageConfig) {
                const key = storagePathMapper.getPath("documents", userId, file.originalname);
                fileUrl = await storageConfig.upload(file.buffer, key, file.mimetype);
            }

            const ingestResult = await this.embeddingClient.ingestDocument({
                file_bytes: file.buffer,
                filename: file.originalname,
                user_id: userId,
                content_type: file.mimetype,
            });

            res.status(200).json({
                success: true,
                data: {
                    fileUrl,
                    filename: file.originalname,
                    ...ingestResult,
                },
            });
        } catch (error: any) {
            res.status(500).json({ success: false, message: error.message });
        }
    };
}
