import dotenv from "dotenv";
import {
    AuthMiddleware,
    CookieManager,
    MongoUserLookup,
    QueueMap,
    RabbitMQConfig,
    StorageConfig,
    StoragePathMapper,
    TokenManager,
} from "@flexmantra/auth";

dotenv.config();

const mongoUri = process.env.MONGO_URI || "";
const accessSecret = process.env.JWT_ACCESS_SECRET || "";
const refreshSecret = process.env.JWT_REFRESH_SECRET || "";
const awsRegion = process.env.AWS_REGION || "ap-southeast-2";
const s3Bucket = process.env.S3_BUCKET_NAME || "";
const awsAccessKeyId = process.env.AWS_ACCESS_KEY_ID;
const awsSecretAccessKey = process.env.AWS_SECRET_ACCESS_KEY;

const rabbitmqUrl = process.env.RABBITMQ_URL || "";

export const rabbitmqConfig = rabbitmqUrl ? new RabbitMQConfig(rabbitmqUrl) : null;
export const queueMap = new QueueMap();
export const storageConfig = s3Bucket
    ? new StorageConfig(s3Bucket, awsRegion, awsAccessKeyId, awsSecretAccessKey)
    : null;
export const storagePathMapper = new StoragePathMapper();
export const tokenManager = new TokenManager({ accessSecret, refreshSecret });
export const cookieManager = new CookieManager({
    httpOnly: true,
    sameSite: "lax",
});
export const authMiddleware = new AuthMiddleware(
    tokenManager,
    cookieManager,
    mongoUri ? new MongoUserLookup(mongoUri).lookup : undefined,
);
