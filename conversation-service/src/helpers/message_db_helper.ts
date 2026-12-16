import type { Types } from "mongoose";
import { MessageModel, SenderType, type IMessage } from "../models/message_model.js";
import { mongo_db_helper, type IMongoDbHelper } from "./mongo_db_helper.js";

export interface CreateMessageInput {
    conversationId: Types.ObjectId;
    senderId: string;
    senderType: SenderType;
    content: string;
    attachments?: string[];
    data?: Record<string, unknown> | null;
    metadata?: Record<string, unknown>;
}

export interface IMessageDbHelper {
    createMessage(data: CreateMessageInput): Promise<IMessage>;
}

export class MessageDbHelper implements IMessageDbHelper {
    constructor(private dbHelper: IMongoDbHelper = mongo_db_helper) {}

    async createMessage(data: CreateMessageInput): Promise<IMessage> {
        return await this.dbHelper.create(MessageModel, data);
    }
}

export const message_db_helper = new MessageDbHelper();
