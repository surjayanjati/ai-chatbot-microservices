import { Router } from "express";
import multer from "multer";
import { authMiddleware } from "../registry/package_registry.js";
import { uploadController } from "../registry/upload_registry.js";

const upload = multer({ storage: multer.memoryStorage() });
const uploadRouter = Router();

uploadRouter.post(
    "/upload",
    authMiddleware.isUser,
    upload.single("file"),
    uploadController.uploadFile,
);

export default uploadRouter;
