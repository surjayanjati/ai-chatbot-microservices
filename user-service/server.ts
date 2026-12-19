import express from "express";
import dotenv from "dotenv";
import swaggerUi from "swagger-ui-express";
import userRouter from "./src/routes/user_routes.js";
import subscriptionRouter from "./src/routes/subscription_routes.js";
import configRouter from "./src/routes/config_routes.js";
import { swaggerSpec } from "./src/config/swagger_config.js";
dotenv.config();

const PORT = process.env.PORT || 3000;
const app = express();

app.use(express.json());
app.use("/docs", swaggerUi.serve, swaggerUi.setup(swaggerSpec));

app.get("/health", (_req, res) => {
    res.json({ success: true, message: "Express server is running" });
});
app.use('/api/v1/user', userRouter)
app.use('/api/v1/subscription', subscriptionRouter)
app.use('/api/v1/config', configRouter)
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
            console.log(`Express server running on http://127.0.0.1:${PORT}`);
            console.log(`Swagger Docs available at http://127.0.0.1:${PORT}/docs`);
        });

        const shutdown = (signal: string) => {
            console.log(`\n${signal} received. Shutting down gracefully...`);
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
        console.error("Server startup failed:", error);
        process.exit(1);
    }
}

export default startServer;