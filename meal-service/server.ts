import express from "express";
import dotenv from "dotenv";
import swaggerUi from "swagger-ui-express";
import mealRouter from "./src/routes/meal_routes.js";
import { swaggerSpec } from "./src/config/swagger_config.js";

dotenv.config();

const PORT = process.env.PORT || 7001;
const app = express();

app.use(express.json());
app.use("/docs", swaggerUi.serve, swaggerUi.setup(swaggerSpec));

app.get("/health", (_req, res) => {
    res.json({ success: true, message: "Meal service is running" });
});

app.use("/api/v1/meal", mealRouter);

export { app };

export default async function startServer(
    onStartup?: () => Promise<void>,
    onShutdown?: () => Promise<void>,
) {
    if (onStartup) await onStartup();
    const server = app.listen(PORT, () => {
        console.log(`Meal service running on http://127.0.0.1:${PORT}`);
        console.log(`Swagger Docs available at http://127.0.0.1:${PORT}/docs`);
    });
    const shutdown = (signal: string) => {
        console.log(`\n${signal} received. Shutting down gracefully...`);
        server.close(async () => {
            try {
                if (onShutdown) await onShutdown();
            } finally {
                process.exit(0);
            }
        });
    };
    process.on("SIGINT", () => shutdown("SIGINT"));
    process.on("SIGTERM", () => shutdown("SIGTERM"));
}
