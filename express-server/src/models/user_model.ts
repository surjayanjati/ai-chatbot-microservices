import mongoose, { Schema, Document } from "mongoose";



export interface IUser extends Document {
    user_id: string;
    name?: string;
    email?: string;
    userDescription?: string;
    createdAt: Date;
    updatedAt: Date;
}

const userSchema = new Schema<IUser>(
    {
        user_id: { type: String, required: true, unique: true, index: true },
        name: { type: String, required: true, trim: true },
        email: { type: String, unique: true, sparse: true, trim: true, lowercase: true },
        userDescription: { type: String, default: "" },
    },
    { timestamps: true },
);

export const UserModel = mongoose.model<IUser>("users", userSchema);