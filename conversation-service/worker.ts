import dotenv from "dotenv";
import { QueuePayloadUtils } from "@flexmantra/auth";
import { mongo_config } from "./src/config/mongo_config.js";
import { queueMap, rabbitmqConfig } from "./src/registry/package_registry.js";
import { conversation_service } from "./src/services/conversation_service.js";

dotenv.config();

const shutdown = async (signal: string) => {
    console.log(`\n${signal} received. Stopping worker...`);
    await rabbitmqConfig?.close();
    await mongo_config.close();
    process.exit(0);
};

async function startWorker() {
    try {
        await mongo_config.init();
        if (!rabbitmqConfig) {
            throw new Error("RABBITMQ_URL is not configured");
        }
        const chatCfg = queueMap.getConfig("chat");
        await rabbitmqConfig.setupExchangeAndQueue(
            chatCfg.exchange,
            chatCfg.queueName,
            chatCfg.bindingKey,
            chatCfg.exchangeType,
        );
        console.log(
            `Conversation worker started. Listening to RabbitMQ (${chatCfg.queueName} <- ${chatCfg.bindingKey})...`,
        );
        process.on("SIGINT", () => void shutdown("SIGINT"));
        process.on("SIGTERM", () => void shutdown("SIGTERM"));

        await rabbitmqConfig.consume(chatCfg.queueName, async (rawPayload) => {
            const envelope = QueuePayloadUtils.extract(rawPayload);
            await conversation_service.handleQueueMessage(
                JSON.stringify(envelope.data),
            );
        });
    } catch (error: any) {
        console.error(`Worker startup error: ${error.message}`);
        await mongo_config.close();
        process.exit(1);
    }
}

startWorker();
