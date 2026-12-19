const PORT = process.env.PORT || 7001;

export const swaggerSpec = {
    openapi: "3.0.0",
    info: {
        title: "Meal Service API",
        version: "1.0.0",
        description: "Meal, ingredient macro tracking, and meal image upload service",
    },
    servers: [{ url: `http://127.0.0.1:${PORT}`, description: "Local server" }],
    security: [{ cookieAuth: [] }, { bearerAuth: [] }],
    components: {
        securitySchemes: {
            cookieAuth: { type: "apiKey", in: "cookie", name: "access_token" },
            bearerAuth: { type: "http", scheme: "bearer", bearerFormat: "JWT" },
        },
    },
    paths: {
        "/health": {
            get: { summary: "Health check", responses: { 200: { description: "OK" } } },
        },
        "/api/v1/meal/upload": {
            post: { summary: "Upload a meal image", responses: { 200: { description: "Uploaded" } } },
        },
        "/api/v1/meal": {
            get: { summary: "Get meals for authenticated user", responses: { 200: { description: "Meals list" } } },
            post: { summary: "Create meal and sum ingredient macros", responses: { 201: { description: "Created" } } },
        },
        "/api/v1/meal/ingredients": {
            get: { summary: "List ingredients", responses: { 200: { description: "Ingredients list" } } },
            post: { summary: "Create ingredient", responses: { 201: { description: "Created" } } },
        },
    },
};
