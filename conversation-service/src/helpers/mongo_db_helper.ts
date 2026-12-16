import type { Model, QueryOptions, UpdateQuery } from "mongoose";

export interface IMongoDbHelper {
    create<T>(model: Model<T>, data: Partial<T>): Promise<T>;
    findOne<T>(model: Model<T>, filter: Record<string, any>): Promise<T | null>;
    findOneAndUpdate<T>(
        model: Model<T>,
        filter: Record<string, any>,
        update: UpdateQuery<T>,
        options?: QueryOptions,
    ): Promise<T | null>;
}

export class MongoDbHelper implements IMongoDbHelper {
    async create<T>(model: Model<T>, data: Partial<T>): Promise<T> {
        return await model.create(data);
    }

    async findOne<T>(model: Model<T>, filter: Record<string, any>): Promise<T | null> {
        return await model.findOne(filter);
    }

    async findOneAndUpdate<T>(
        model: Model<T>,
        filter: Record<string, any>,
        update: UpdateQuery<T>,
        options: QueryOptions = { new: true },
    ): Promise<T | null> {
        return await model.findOneAndUpdate(filter, update, options);
    }
}

export const mongo_db_helper = new MongoDbHelper();
