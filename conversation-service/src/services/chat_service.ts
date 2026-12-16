import type { IChatUtils } from "../utils/chat_utils.js";

export interface IChatService {}

export class ChatService implements IChatService {
    constructor(private chatUtils: IChatUtils) {}
}
