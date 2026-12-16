import type { IQueueMessagePayload } from "../interface/queue_interface.js";
import { SenderType } from "../models/message_model.js";

export interface IChatUtils {
    parseAndValidateQueueMessage(rawBody: string): IQueueMessagePayload;
}

export class ChatUtils implements IChatUtils {
    parseAndValidateQueueMessage(rawBody: string): IQueueMessagePayload {
        const parsed = JSON.parse(rawBody);

        if (!parsed || typeof parsed !== "object") {
            throw new Error("Queue message must be a JSON object");
        }
        if (!parsed.conversationId || typeof parsed.conversationId !== "string") {
            throw new Error("conversationId is required");
        }
        if (!parsed.senderId || typeof parsed.senderId !== "string") {
            throw new Error("senderId is required");
        }
        if (!Object.values(SenderType).includes(parsed.senderType)) {
            throw new Error(`Invalid senderType: ${parsed.senderType}`);
        }
        if (typeof parsed.content !== "string") {
            throw new Error("content must be a string");
        }

        return parsed as IQueueMessagePayload;
    }
}

export const chat_utils = new ChatUtils();
