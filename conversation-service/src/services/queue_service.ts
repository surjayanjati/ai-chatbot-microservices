import dotenv from "dotenv";
import {
    SQSClient,
    ReceiveMessageCommand,
    DeleteMessageCommand,
} from "@aws-sdk/client-sqs";

dotenv.config();

export interface IQueueService {
    receiveAndProcess(handler: (body: string) => Promise<void>): Promise<void>;
}

export class QueueService implements IQueueService {
    private sqs: SQSClient;
    private queueUrl: string;

    constructor() {
        this.queueUrl = process.env.SQS_QUEUE_URL || "";
        this.sqs = new SQSClient({
            region: process.env.AWS_REGION || "ap-southeast-2",
        });
    }

    async receiveAndProcess(handler: (body: string) => Promise<void>): Promise<void> {
        if (!this.queueUrl) {
            throw new Error("SQS_QUEUE_URL is not defined");
        }

        const res = await this.sqs.send(
            new ReceiveMessageCommand({
                QueueUrl: this.queueUrl,
                WaitTimeSeconds: 20,
                VisibilityTimeout: 300,
                MaxNumberOfMessages: 1,
            }),
        );

        if (res.Messages?.length) {
            for (const msg of res.Messages) {
                if (msg.Body) {
                    console.log("Message received");
                    await handler(msg.Body);
                }
                if (msg.ReceiptHandle) {
                    await this.sqs.send(
                        new DeleteMessageCommand({
                            QueueUrl: this.queueUrl,
                            ReceiptHandle: msg.ReceiptHandle,
                        }),
                    );
                }
            }
        }
    }
}

export const queue_service = new QueueService();
