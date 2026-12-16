import dotenv from "dotenv";
import mongoose, { Mongoose } from "mongoose";
dotenv.config();

interface IMongodbConfig {
    clinet: Mongoose | null;
    connectionVefiy: () => Promise<void>;
    init: () => Promise<Mongoose | undefined>;
    close: () => Promise<void>;
}

export class MongodbConfig implements IMongodbConfig {
    static instance: MongodbConfig | null = null;
    private mongodb_url: string | null = null;
    public clinet: Mongoose | null = null;

    constructor() {
        if (MongodbConfig.instance) {
            return MongodbConfig.instance;
        }
        this.mongodb_url = process.env.MONGO_URI || "mongodb://127.0.0.1:27017/flex-mantra";
        MongodbConfig.instance = this;
    }
    connectionVefiy = async () => {
        try {
            if (!this.clinet) {
                throw new Error('client is not define')
            };
            await this.clinet.connection.db?.admin().ping();
            console.log('Mongodb connection successfull')
        } catch (error: any) {
            throw new Error(`some error has happened while connecting ${error.message}`)
        }
    }
    init = async () => {
        try {
            if (!this.mongodb_url) {
                throw new Error('credentials not defined');
            };
            this.clinet = await mongoose.connect(this.mongodb_url);
            await this.connectionVefiy();
            return this.clinet;
        } catch (error: any) {
            console.log(`some error has happened while connecting to mongodb${error.message}`)
        };

    }

    close = async () => {
        try {
            if (this.clinet) {
                await this.clinet.disconnect()
            }
        } catch (error) {
            console.log('error has happened while closing mongodb connection')
        }
    }
}   
