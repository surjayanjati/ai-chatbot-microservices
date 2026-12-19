import { Router } from "express";
import { user_controller } from "../registry/user_registry.js";
import { authMiddleware } from "../registry/package_registry.js";



const userRouter = Router();


userRouter.post('/token/:userId', user_controller.generateUserTokens);
userRouter.get('/', authMiddleware.isUser, user_controller.getUser);
userRouter.post('/', user_controller.create_user);
userRouter.put('/', authMiddleware.isUser, user_controller.update_user);
userRouter.delete('/', authMiddleware.isUser, user_controller.delete_user);

export default userRouter;