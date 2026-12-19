import { mongoConfig as mongodb_config } from "./package_registry.js";
import { DbHelper } from "../helper/db_helper.js";

//// Base DB helper ----------------------------------/
const db_helper = new DbHelper();

export { mongodb_config, db_helper };