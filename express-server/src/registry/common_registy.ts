import { MongodbConfig } from "../config/mongo_config.js";
import { DbHelper } from "../helper/db_helper.js";

//// Mongodb config class ----------------------------/
const mongodb_config = new MongodbConfig();

//// Base DB helper ----------------------------------/
const db_helper = new DbHelper();

export { mongodb_config, db_helper };