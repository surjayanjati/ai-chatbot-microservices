import {
    ConversationModel,
    ConversationType,
    type IConversation,
} from "../models/conversation_model.js";
import { mongo_db_helper, type IMongoDbHelper } from "./mongo_db_helper.js";

export interface IConversationDbHelper {
    findOrCreateByThreadId(
        threadId: string,
        title: string,
        createdBy: string,
        lastMessageAt?: Date,
    ): Promise<IConversation>;
}

export class ConversationDbHelper implements IConversationDbHelper {
    constructor(private dbHelper: IMongoDbHelper = mongo_db_helper) {}

    async findOrCreateByThreadId(
        threadId: string,
        title: string,
        createdBy: string,
        lastMessageAt: Date = new Date(),
    ): Promise<IConversation> {
        const doc = await this.dbHelper.findOneAndUpdate(
            ConversationModel,
            { threadId },
            {
                $setOnInsert: {
                    threadId,
                    title: title || "New Chat",
                    type: ConversationType.AI,
                    createdBy,
                },
                $set: { lastMessageAt },
            },
            { upsert: true, new: true },
        );
        if (!doc) {
            throw new Error(`Failed to find or create conversation for ${threadId}`);
        }
        return doc;
    }
}

export const conversation_db_helper = new ConversationDbHelper();
