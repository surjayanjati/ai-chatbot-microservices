import dotenv from "dotenv";
import { mongo_config } from "./src/config/mongo_config.js";
import { conversation_service } from "./src/services/conversation_service.js";
import { queue_service } from "./src/services/queue_service.js";

dotenv.config();

let isRunning = true;

async function handleQueueMessage(body: string): Promise<void> {
    await conversation_service.handleQueueMessage(body);
}

async function listenToQueue() {
    while (isRunning) {
        try {
            await queue_service.receiveAndProcess(handleQueueMessage);
        } catch (error: any) {
            console.error("SQS worker error:", error.message);
            await new Promise((r) => setTimeout(r, 3000));
        }
    }
}

const shutdown = (signal: string) => {
    console.log(`\n${signal} received. Stopping worker...`);
    isRunning = false;
};

async function startWorker() {
    try {
        await mongo_config.init();
        console.log("Conversation worker started. Listening to SQS...");
        process.on("SIGINT", () => shutdown("SIGINT"));
        process.on("SIGTERM", () => shutdown("SIGTERM"));
        await listenToQueue();
    } catch (error: any) {
        console.error(`Worker startup error: ${error.message}`);
    } finally {
        await mongo_config.close();
        console.log("Conversation worker stopped completely.");
        process.exit(0);
    }
}

startWorker();
