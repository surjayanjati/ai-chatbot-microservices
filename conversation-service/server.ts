import Express from "express";
import dotenv from "dotenv";
import chatRouter from "./src/routes/chat_routes.js";
import uploadRouter from "./src/routes/upload_routes.js";

dotenv.config();

const PORT = process.env.PORT || 3001;
const app = Express();
app.use(Express.json());
app.get("/health", (_req, res) => {
    res.status(200).json({ status: "ok" });
});
app.use("/api/v1/chat", chatRouter);
app.use("/api/v1/chat", uploadRouter);

export { app };

async function startServer(
    onStartup?: () => Promise<void>,
    onShutdown?: () => Promise<void>,
) {
    try {
        if (onStartup) {
            await onStartup();
        }

        const server = app.listen(PORT, () => {
            console.log(`Conversation service running on port ${PORT}`);
        });

        const shutdown = (signal: string) => {
            console.log(`\n${signal} received. Closing server...`);
            server.close(async () => {
                try {
                    if (onShutdown) {
                        await onShutdown();
                    }
                } finally {
                    process.exit(0);
                }
            });
        };

        process.on("SIGINT", () => shutdown("SIGINT"));
        process.on("SIGTERM", () => shutdown("SIGTERM"));
    } catch (error) {
        console.error("Startup failed:", error);
        process.exit(1);
    }
}

export default startServer;
