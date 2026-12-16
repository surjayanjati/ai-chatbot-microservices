import {
    conversation_db_helper,
    type IConversationDbHelper,
} from "../helpers/conversation_db_helper.js";
import {
    message_db_helper,
    type IMessageDbHelper,
} from "../helpers/message_db_helper.js";
import { chat_utils, type IChatUtils } from "../utils/chat_utils.js";

export interface IConversationService {
    handleQueueMessage(rawBody: string): Promise<void>;
}

export class ConversationService implements IConversationService {
    constructor(
        private chatUtils: IChatUtils = chat_utils,
        private conversationDbHelper: IConversationDbHelper = conversation_db_helper,
        private messageDbHelper: IMessageDbHelper = message_db_helper,
    ) {}

    async handleQueueMessage(rawBody: string): Promise<void> {
        const payload = this.chatUtils.parseAndValidateQueueMessage(rawBody);
        const msgTime = payload.timestamp ? new Date(payload.timestamp) : new Date();

        const conversation = await this.conversationDbHelper.findOrCreateByThreadId(
            payload.conversationId,
            payload.conversationName || "New Chat",
            payload.senderId,
            msgTime,
        );

        await this.messageDbHelper.createMessage({
            conversationId: conversation._id,
            senderId: payload.senderId,
            senderType: payload.senderType,
            content: payload.content,
            attachments: payload.attachments || [],
            data: payload.data ?? null,
            metadata: {
                ...(payload.metadata || {}),
                timestamp: msgTime.toISOString(),
            },
        });

        console.log(
            `Saved ${payload.senderType} message for conversation ${payload.conversationId}`,
        );
    }
}

export const conversation_service = new ConversationService();
