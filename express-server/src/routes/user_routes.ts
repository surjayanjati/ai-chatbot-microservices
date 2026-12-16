import { Router } from "express";
import { user_controller } from "../registry/user_registry.js";



const userRouter = Router();


userRouter.get('/', user_controller.getUser);
userRouter.get('/:user_id', user_controller.getUser);
userRouter.post('/', user_controller.create_user);
userRouter.put('/:user_id', user_controller.update_user);
userRouter.delete('/:user_id', user_controller.delete_user);

export default userRouter;