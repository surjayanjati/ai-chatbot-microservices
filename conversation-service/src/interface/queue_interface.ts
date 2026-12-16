import type { SenderType } from "../models/message_model.js";

export interface IQueueMessagePayload {
    conversationId: string;
    senderId: string;
    senderType: SenderType;
    content: string;
    attachments?: string[];
    data?: Record<string, unknown> | null;
    conversationName?: string;
    metadata?: Record<string, unknown>;
    timestamp?: string;
}
