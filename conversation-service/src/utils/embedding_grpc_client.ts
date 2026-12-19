import path from "path";
import * as grpc from "@grpc/grpc-js";
import * as protoLoader from "@grpc/proto-loader";

const PROTO_PATH = path.resolve(process.cwd(), "proto/embedding.proto");

const packageDefinition = protoLoader.loadSync(PROTO_PATH, {
    keepCase: true,
    longs: String,
    enums: String,
    defaults: true,
    oneofs: true,
});

const protoDescriptor = grpc.loadPackageDefinition(packageDefinition) as any;
const EmbeddingServiceClient = protoDescriptor.embedding.EmbeddingService;

export class EmbeddingGrpcClient {
    private client: any;

    constructor(
        grpcUrl: string = process.env.EMBEDDING_GRPC_URL ||
            ((process.env.ENVIRONMENT || "local") === "local"
                ? "127.0.0.1:50051"
                : "embedding-service:50051"),
    ) {
        this.client = new EmbeddingServiceClient(
            grpcUrl,
            grpc.credentials.createInsecure(),
        );
    }

    ingestDocument(payload: {
        file_bytes: Buffer;
        filename: string;
        user_id: string;
        content_type: string;
    }): Promise<{ success: boolean; chunks_stored: number; message: string }> {
        return new Promise((resolve, reject) => {
            this.client.ingestDocument(payload, (err: any, response: any) => {
                if (err) return reject(err);
                resolve(response);
            });
        });
    }
}
