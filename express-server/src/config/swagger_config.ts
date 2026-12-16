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
    ],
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
        "/api/v1/user": {
            get: {
                tags: ["Users"],
                summary: "Get user by query user_id",
                parameters: [
                    {
                        name: "user_id",
                        in: "query",
                        required: true,
                        schema: { type: "string" },
                        example: "1",
                    },
                ],
                responses: {
                    200: { description: "User fetched" },
                    400: { description: "user_id is required" },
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
        },
        "/api/v1/user/{user_id}": {
            get: {
                tags: ["Users"],
                summary: "Get user by path user_id",
                parameters: [
                    {
                        name: "user_id",
                        in: "path",
                        required: true,
                        schema: { type: "string" },
                        example: "1",
                    },
                ],
                responses: {
                    200: { description: "User fetched" },
                    400: { description: "user_id is required" },
                    404: { description: "User not found" },
                },
            },
            put: {
                tags: ["Users"],
                summary: "Update user by path user_id",
                parameters: [
                    {
                        name: "user_id",
                        in: "path",
                        required: true,
                        schema: { type: "string" },
                        example: "1",
                    },
                ],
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
                    404: { description: "User not found" },
                },
            },
            delete: {
                tags: ["Users"],
                summary: "Delete user by path user_id",
                parameters: [
                    {
                        name: "user_id",
                        in: "path",
                        required: true,
                        schema: { type: "string" },
                        example: "1",
                    },
                ],
                responses: {
                    200: { description: "User deleted" },
                    400: { description: "user_id is required" },
                    404: { description: "User not found" },
                },
            },
        },
    },
    components: {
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
