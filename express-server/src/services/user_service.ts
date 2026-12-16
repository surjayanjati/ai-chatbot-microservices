import type { IUserModelDbHelper } from "../helper/user_model_db_helper.js";
import type { IUser } from "../models/user_model.js";

export interface IUserService {
    createUser(userId: string, data: Partial<IUser>): Promise<IUser>;
    getUser(userId: string): Promise<IUser>;
    updateUser(userId: string, data: Partial<IUser>): Promise<IUser>;
    deleteUser(userId: string): Promise<void>;
}

export class UserService implements IUserService {
    constructor(private userModelDbHelper: IUserModelDbHelper) {}

    async createUser(userId: string, data: Partial<IUser>): Promise<IUser> {
        const existing = await this.userModelDbHelper.findByUserId(userId);
        if (existing) {
            throw new Error(`User with user_id '${userId}' already exists`);
        }
        return await this.userModelDbHelper.createUser({ user_id: userId, ...data });
    }

    async getUser(userId: string): Promise<IUser> {
        const user = await this.userModelDbHelper.findByUserId(userId);
        if (!user) {
            throw new Error(`User with user_id '${userId}' not found`);
        }
        return user;
    }

    async updateUser(userId: string, data: Partial<IUser>): Promise<IUser> {
        const updated = await this.userModelDbHelper.updateUserById(userId, { $set: data });
        if (!updated) {
            throw new Error(`User with user_id '${userId}' not found`);
        }
        return updated;
    }

    async deleteUser(userId: string): Promise<void> {
        const deleted = await this.userModelDbHelper.deleteUserById(userId);
        if (!deleted) {
            throw new Error(`User with user_id '${userId}' not found`);
        }
    }
}
