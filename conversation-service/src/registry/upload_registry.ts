import { UploadController } from "../controller/upload_controller.js";
import { EmbeddingGrpcClient } from "../utils/embedding_grpc_client.js";

const embeddingClient = new EmbeddingGrpcClient();
export const uploadController = new UploadController(embeddingClient);
