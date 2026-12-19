import startServer, { app } from "./server.js";
import { mongodb_config } from "./src/registry/common_registy.js";

async function onStartup() {
    console.log("before starting: initializing resources...");
    await mongodb_config?.connectMongoose();
    void app;
}

async function onShutdown() {
    console.log("after server done: closing resources...");
    await mongodb_config?.disconnectMongoose();
}

startServer(onStartup, onShutdown);
