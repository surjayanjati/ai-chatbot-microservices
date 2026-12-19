import startServer, { app } from "./server.js";
import { mongoConfig } from "./src/registry/package_registry.js";

async function onStartup() {
    console.log("before starting: initializing resources...");
    await mongoConfig?.connectMongoose();
    void app;
}

async function onShutdown() {
    console.log("after server done: closing resources...");
    await mongoConfig?.disconnectMongoose();
}

startServer(onStartup, onShutdown);
