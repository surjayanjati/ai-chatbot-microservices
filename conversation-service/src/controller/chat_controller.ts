import type { Request, Response } from "express";
import type { IChatService } from "../services/chat_service.js";

export interface IChatController {}

export class ChatController implements IChatController {
    constructor(private chatService: IChatService) {}
}
