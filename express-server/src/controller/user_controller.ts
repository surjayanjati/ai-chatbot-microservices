import { Request, Response } from "express";
import type { IUserService } from "../services/user_service.js";
import type { IUserValidationUtils } from "../utils/user_validation_utils.js";

interface IUserController {
    getUser(req: Request, res: Response): Promise<void>;
    create_user(req: Request, res: Response): Promise<void>;
    update_user(req: Request, res: Response): Promise<void>;
    delete_user(req: Request, res: Response): Promise<void>;
}

class UserController implements IUserController {
    constructor(
        private userService: IUserService,
        private userValidationUtils: IUserValidationUtils,
    ) {}

    getUser = async (req: Request, res: Response): Promise<void> => {
        try {
            const userId = this.userValidationUtils.validateUserId(
                req.params.user_id ?? req.query.user_id,
            );
            const user = await this.userService.getUser(userId);
            res.status(200).json({ success: true, message: "User fetched", data: user });
        } catch (error: any) {
            const status = error.message?.includes("not found") ? 404 : 400;
            res.status(status).json({ success: false, message: error.message });
        }
    };

    create_user = async (req: Request, res: Response): Promise<void> => {
        try {
            const { user_id, rest } = this.userValidationUtils.validateUserBody(req.body);
            const user = await this.userService.createUser(user_id, rest);
            res.status(201).json({ success: true, message: "User created", data: user });
        } catch (error: any) {
            res.status(400).json({ success: false, message: error.message });
        }
    };

    update_user = async (req: Request, res: Response): Promise<void> => {
        try {
            const userId = this.userValidationUtils.validateUserId(req.params.user_id);
            const updateData = this.userValidationUtils.validateUpdateBody(req.body);
            const updated = await this.userService.updateUser(userId, updateData);
            res.status(200).json({ success: true, message: "User updated", data: updated });
        } catch (error: any) {
            const status = error.message?.includes("not found") ? 404 : 400;
            res.status(status).json({ success: false, message: error.message });
        }
    };

    delete_user = async (req: Request, res: Response): Promise<void> => {
        try {
            const userId = this.userValidationUtils.validateUserId(req.params.user_id);
            await this.userService.deleteUser(userId);
            res.status(200).json({ success: true, message: "User deleted" });
        } catch (error: any) {
            const status = error.message?.includes("not found") ? 404 : 400;
            res.status(status).json({ success: false, message: error.message });
        }
    };
}

export default UserController;