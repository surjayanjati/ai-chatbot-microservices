import mongoose, { Document, Schema, Types } from "mongoose";

export enum RecipientRole {
    ADMIN = "admin",
    MEMBER = "member",
}

export interface IRecipient extends Document {
    conversationId: Types.ObjectId;
    userId: string;
    role: RecipientRole;
    lastReadAt?: Date;
    createdAt: Date;
    updatedAt: Date;
}

const recipientSchema = new Schema<IRecipient>(
    {
        conversationId: {
            type: Schema.Types.ObjectId,
            ref: "conversations",
            required: true,
            index: true,
        },
        userId: { type: String, required: true, index: true },
        role: {
            type: String,
            enum: Object.values(RecipientRole),
            default: RecipientRole.MEMBER,
            required: true,
        },
        lastReadAt: { type: Date },
    },
    { timestamps: true },
);

recipientSchema.index({ conversationId: 1, userId: 1 }, { unique: true });

export const RecipientModel = mongoose.model<IRecipient>(
    "recipients",
    recipientSchema,
);
