import mongoose, { Document, Schema, Types } from "mongoose";

export enum SenderType {
    USER = "user",
    AI = "ai",
}

export interface IMessage extends Document {
    conversationId: Types.ObjectId;
    senderId: string;
    senderType: SenderType;
    content: string;
    attachments: string[];
    data?: Record<string, unknown> | null;
    metadata?: Record<string, unknown>;
    createdAt: Date;
    updatedAt: Date;
}

const messageSchema = new Schema<IMessage>(
    {
        conversationId: {
            type: Schema.Types.ObjectId,
            ref: "conversations",
            required: true,
            index: true,
        },
        senderId: { type: String, required: true, index: true },
        senderType: {
            type: String,
            enum: Object.values(SenderType),
            required: true,
        },
        content: { type: String, required: true },
        attachments: { type: [String], default: [] },
        data: { type: Schema.Types.Mixed, default: null },
        metadata: { type: Schema.Types.Mixed, default: {} },
    },
    { timestamps: true },
);

export const MessageModel = mongoose.model<IMessage>("messages", messageSchema);
