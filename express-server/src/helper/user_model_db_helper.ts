import type { Model, UpdateQuery } from "mongoose";
import type { IDbHelper } from "./db_helper.js";
import type { IUser } from "../models/user_model.js";

export interface IUserModelDbHelper {
    createUser(data: Partial<IUser>): Promise<IUser>;
    findByUserId(userId: string): Promise<IUser | null>;
    findByEmail(email: string): Promise<IUser | null>;
    updateUserById(userId: string, update: UpdateQuery<IUser>): Promise<IUser | null>;
    deleteUserById(userId: string): Promise<boolean>;
}

export class UserModelDbHelper implements IUserModelDbHelper {
    constructor(
        private model: Model<IUser>,
        private dbHelper: IDbHelper,
    ) {}

    async createUser(data: Partial<IUser>): Promise<IUser> {
        return await this.dbHelper.create(this.model, data);
    }

    async findByUserId(userId: string): Promise<IUser | null> {
        return await this.dbHelper.findOne(this.model, { user_id: userId });
    }

    async findByEmail(email: string): Promise<IUser | null> {
        return await this.dbHelper.findOne(this.model, { email: email.toLowerCase() });
    }

    async updateUserById(
        userId: string,
        update: UpdateQuery<IUser>,
    ): Promise<IUser | null> {
        return await this.dbHelper.updateOne(this.model, { user_id: userId }, update);
    }

    async deleteUserById(userId: string): Promise<boolean> {
        return await this.dbHelper.deleteOne(this.model, { user_id: userId });
    }
}
