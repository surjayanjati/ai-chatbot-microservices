const PORT = process.env.PORT || 3000;

export const swaggerSpec = {
    openapi: "3.0.0",
    info: {
        title: "Express Server API",
        version: "1.0.0",
        description: "API documentation for the Express TypeScript server",
    },
    servers: [
        {
            url: `http://127.0.0.1:${PORT}`,
            description: "Local server",
        },
    ],
    tags: [
        { name: "Health", description: "Server health check" },
        { name: "Users", description: "User management endpoints" },
        { name: "Subscriptions", description: "User subscription endpoints" },
    ],
    security: [{ cookieAuth: [] }, { bearerAuth: [] }],
    paths: {
        "/health": {
            get: {
                tags: ["Health"],
                summary: "Health check",
                responses: {
                    200: { description: "Server is running" },
                },
            },
        },
        "/api/v1/subscription": {
            get: {
                tags: ["Subscriptions"],
                summary: "Get all subscriptions for the authenticated user",
                responses: { 200: { description: "List of subscriptions" } },
            },
            post: {
                tags: ["Subscriptions"],
                summary: "Create a new subscription for the authenticated user",
                requestBody: {
                    required: true,
                    content: {
                        "application/json": {
                            schema: {
                                type: "object",
                                required: ["planName", "startDate", "endDate", "amount"],
                                properties: {
                                    planName: { type: "string", example: "pro-monthly" },
                                    status: { type: "string", enum: ["active", "expired", "cancelled"], example: "active" },
                                    startDate: { type: "string", format: "date-time" },
                                    endDate: { type: "string", format: "date-time" },
                                    amount: { type: "number", example: 19.99 },
                                    currency: { type: "string", example: "USD" },
                                    paymentProvider: { type: "string", example: "stripe" },
                                    transactionId: { type: "string", example: "txn_123456" },
                                },
                            },
                        },
                    },
                },
                responses: { 201: { description: "Subscription created" } },
            },
        },
        "/api/v1/subscription/latest": {
            get: {
                tags: ["Subscriptions"],
                summary: "Get the latest subscription for the authenticated user",
                responses: { 200: { description: "Latest subscription" } },
            },
        },
        "/api/v1/user/token/{userId}": {
            post: {
                tags: ["Users"],
                summary: "Generate accessToken and refreshToken for a user (open)",
                security: [],
                parameters: [
                    { name: "userId", in: "path", required: true, schema: { type: "string" }, example: "1" },
                ],
                responses: {
                    200: { description: "Tokens generated and cookies set" },
                    404: { description: "User not found" },
                },
            },
        },
        "/api/v1/user": {
            get: {
                tags: ["Users"],
                summary: "Get authenticated user",
                responses: {
                    200: { description: "User fetched" },
                    401: { description: "Unauthorized" },
                    404: { description: "User not found" },
                },
            },
            post: {
                tags: ["Users"],
                summary: "Create a new user",
                requestBody: {
                    required: true,
                    content: {
                        "application/json": {
                            schema: {
                                $ref: "#/components/schemas/CreateUserRequest",
                            },
                        },
                    },
                },
                responses: {
                    201: { description: "User created" },
                    400: { description: "Validation or duplicate error" },
                },
            },
            put: {
                tags: ["Users"],
                summary: "Update authenticated user",
                requestBody: {
                    required: true,
                    content: {
                        "application/json": {
                            schema: {
                                $ref: "#/components/schemas/UpdateUserRequest",
                            },
                        },
                    },
                },
                responses: {
                    200: { description: "User updated" },
                    400: { description: "Validation error" },
                    401: { description: "Unauthorized" },
                    404: { description: "User not found" },
                },
            },
            delete: {
                tags: ["Users"],
                summary: "Delete authenticated user",
                responses: {
                    200: { description: "User deleted" },
                    401: { description: "Unauthorized" },
                    404: { description: "User not found" },
                },
            },
        },
    },
    components: {
        securitySchemes: {
            cookieAuth: {
                type: "apiKey",
                in: "cookie",
                name: "access_token",
            },
            bearerAuth: {
                type: "http",
                scheme: "bearer",
                bearerFormat: "JWT",
            },
        },
        schemas: {
            CreateUserRequest: {
                type: "object",
                required: ["user_id", "name"],
                properties: {
                    user_id: { type: "string", example: "1" },
                    name: { type: "string", example: "Surjayan" },
                    email: { type: "string", example: "surjayan@example.com" },
                    userDescription: {
                        type: "string",
                        example: "Software engineer interested in AI agents",
                    },
                },
            },
            UpdateUserRequest: {
                type: "object",
                properties: {
                    name: { type: "string", example: "Surjayan" },
                    email: { type: "string", example: "surjayan@example.com" },
                    userDescription: {
                        type: "string",
                        example: "Updated bio or description",
                    },
                },
            },
        },
    },
};
