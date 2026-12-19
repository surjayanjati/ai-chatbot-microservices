import { Router } from "express";
import { authMiddleware } from "../registry/package_registry.js";
import { ConfigController } from "../controller/config_controller.js";

const configController = new ConfigController();
const configRouter = Router();

configRouter.get("/", authMiddleware.isAdmin, configController.getConfig);
configRouter.post("/", authMiddleware.isAdmin, configController.upsertConfig);
configRouter.post("/router", authMiddleware.isAdmin, configController.addAgentRoute);

export default configRouter;
