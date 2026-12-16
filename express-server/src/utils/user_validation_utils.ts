import type { IUser } from "../models/user_model.js";

export interface ValidatedUserBody {
    user_id: string;
    rest: Partial<IUser>;
}

export interface IUserValidationUtils {
    validateUserId(rawId: unknown): string;
    validateUserBody(body: Record<string, unknown>): ValidatedUserBody;
    validateUpdateBody(body: Record<string, unknown>): Partial<IUser>;
}

export class UserValidationUtils implements IUserValidationUtils {
    private readonly allowedKeys: (keyof Pick<IUser, "name" | "email" | "userDescription">)[] = [
        "name",
        "email",
        "userDescription",
    ];

    validateUserId(rawId: unknown): string {
        if (typeof rawId !== "string" || rawId.trim().length === 0) {
            throw new Error("user_id is required");
        }
        return rawId.trim();
    }

    private extractAllowedFields(body: Record<string, unknown>): Partial<IUser> {
        if (!body || typeof body !== "object") {
            throw new Error("Request body is required");
        }
        const rest: Partial<IUser> = {};
        for (const key of this.allowedKeys) {
            const val = body[key];
            if (val !== undefined && val !== null && val !== "") {
                rest[key] = typeof val === "string" ? val.trim() : (val as never);
            }
        }
        return rest;
    }

    validateUserBody(body: Record<string, unknown>): ValidatedUserBody {
        if (!body || typeof body !== "object") {
            throw new Error("Request body is required");
        }
        const user_id = this.validateUserId(body.user_id);
        const rest = this.extractAllowedFields(body);
        return { user_id, rest };
    }

    validateUpdateBody(body: Record<string, unknown>): Partial<IUser> {
        const rest = this.extractAllowedFields(body);
        if (Object.keys(rest).length === 0) {
            throw new Error("At least one field to update is required");
        }
        return rest;
    }
}
