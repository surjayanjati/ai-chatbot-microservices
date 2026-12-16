import { ChatController } from "../controller/chat_controller.js";
import { ChatService } from "../services/chat_service.js";
import { ChatUtils } from "../utils/chat_utils.js";

const chat_utils = new ChatUtils();
const chat_service = new ChatService(chat_utils);
const chat_controller = new ChatController(chat_service);

export { chat_utils, chat_service, chat_controller };
