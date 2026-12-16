import startServer from "./server.js";
import { mongo_config } from "./src/config/mongo_config.js";

startServer(
    async () => {
        await mongo_config.init();
    },
    async () => {
        await mongo_config.close();
    },
);
