import startServer, { app } from "./server.js";
import { mongodb_config } from "./src/registry/common_registy.js";

async function onStartup() {
    console.log("before starting: initializing resources...");
    await mongodb_config.init()
    void app;
}

async function onShutdown() {
    console.log("after server done: closing resources...");
    await mongodb_config.close()
}

startServer(onStartup, onShutdown);
