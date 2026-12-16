import UserController from "../controller/user_controller.js";
import { UserModelDbHelper } from "../helper/user_model_db_helper.js";
import { UserModel } from "../models/user_model.js";
import { UserService } from "../services/user_service.js";
import { UserValidationUtils } from "../utils/user_validation_utils.js";
import { db_helper } from "./common_registy.js";

const user_model_db_helper = new UserModelDbHelper(UserModel, db_helper);
const user_validation_utils = new UserValidationUtils();
const user_service = new UserService(user_model_db_helper);
const user_controller = new UserController(user_service, user_validation_utils);

export { user_controller, user_model_db_helper, user_service, user_validation_utils };