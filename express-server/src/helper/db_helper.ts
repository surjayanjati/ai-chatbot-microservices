import type { Model, UpdateQuery } from "mongoose";

export interface IDbHelper {
    findOne<T>(model: Model<T>, query: Record<string, any>): Promise<T | null>;
    findMany<T>(
        model: Model<T>,
        query?: Record<string, any>,
        sort?: Record<string, 1 | -1>,
    ): Promise<T[]>;
    create<T>(model: Model<T>, data: Partial<T>): Promise<T>;
    insertMany<T>(model: Model<T>, docs: Partial<T>[]): Promise<T[]>;
    updateOne<T>(
        model: Model<T>,
        query: Record<string, any>,
        update: UpdateQuery<T>,
    ): Promise<T | null>;
    pushToArray<T>(
        model: Model<T>,
        query: Record<string, any>,
        arrayField: string,
        item: unknown,
    ): Promise<T | null>;
    deleteOne<T>(model: Model<T>, query: Record<string, any>): Promise<boolean>;
}

export class DbHelper implements IDbHelper {
    async findOne<T>(model: Model<T>, query: Record<string, any>): Promise<T | null> {
        return await model.findOne(query).exec();
    }

    async findMany<T>(
        model: Model<T>,
        query: Record<string, any> = {},
        sort?: Record<string, 1 | -1>,
    ): Promise<T[]> {
        const q = model.find(query);
        if (sort) {
            q.sort(sort);
        }
        return await q.exec();
    }

    async create<T>(model: Model<T>, data: Partial<T>): Promise<T> {
        const doc = new model(data);
        return (await doc.save()) as unknown as T;
    }

    async insertMany<T>(model: Model<T>, docs: Partial<T>[]): Promise<T[]> {
        return (await model.insertMany(docs)) as unknown as T[];
    }

    async updateOne<T>(
        model: Model<T>,
        query: Record<string, any>,
        update: UpdateQuery<T>,
    ): Promise<T | null> {
        return await model.findOneAndUpdate(query, update, { new: true }).exec();
    }

    async pushToArray<T>(
        model: Model<T>,
        query: Record<string, any>,
        arrayField: string,
        item: unknown,
    ): Promise<T | null> {
        return await model
            .findOneAndUpdate(
                query,
                { $push: { [arrayField]: item } } as UpdateQuery<T>,
                { new: true },
            )
            .exec();
    }

    async deleteOne<T>(model: Model<T>, query: Record<string, any>): Promise<boolean> {
        const res = await model.deleteOne(query).exec();
        return res.deletedCount > 0;
    }
}
