import mongoose, { Document, Schema, Types } from "mongoose";

export enum ConversationType {
    DIRECT = "direct",
    GROUP = "group",
    AI = "ai",
}

export interface IConversation extends Document {
    threadId?: string;
    title: string;
    type: ConversationType;
    createdBy: string;
    recipients: Types.ObjectId[];
    lastMessageAt?: Date;
    createdAt: Date;
    updatedAt: Date;
}

const conversationSchema = new Schema<IConversation>(
    {
        threadId: { type: String, unique: true, sparse: true, index: true },
        title: { type: String, required: true, trim: true, default: "New Chat" },
        type: {
            type: String,
            enum: Object.values(ConversationType),
            default: ConversationType.AI,
            required: true,
        },
        createdBy: { type: String, required: true, index: true },
        recipients: {
            type: [{ type: Schema.Types.ObjectId, ref: "recipients" }],
            default: [],
        },
        lastMessageAt: { type: Date },
    },
    { timestamps: true },
);

export const ConversationModel = mongoose.model<IConversation>(
    "conversations",
    conversationSchema,
);
