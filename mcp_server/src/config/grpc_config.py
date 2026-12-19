import os
import grpc
import embedding_pb2
import embedding_pb2_grpc



class EmbeddingGrpcClient:

    channel=None;
    stub=None;
    __instance=None;
    grpc_url=None
    def __new__(cls):
        if cls.__instance is None:
            cls.__instance=super().__new__(cls);
            cls.__instance.grpc_url=os.getenv('EMBEDDING_GRPC_UR',"127.0.0.1:50051");
        return cls.__instance;

    async def init(self):
        try:
            if self.grpc_url is not None:
             self.channel=grpc.aio.insecure_channel(self.grpc_url);
             self.stub=embedding_pb2_grpc.EmbeddingServiceStub(self.channel);
             print('Grpc connection establish')
            else:
              raise Exception('grpc connection string not defined')
        except  Exception as e:
            print(f'Unable to conect to the grpc client ${str(e)}')
    
    async def generate_hybrid_embedding(self,texts:list[str])->list[dict]:
        try:
           response=await self.stub.generateEmbedding(embedding_pb2.EmbeddingRequest(texts=texts));
           if response:
               return [
                   {
                   "sparse": {"indices": list(s.indices), "values": list(s.values)},
                    "dense": list(d.values),
                   } for s,d in zip(response.sparseVector,response.denseVector)
               ]
           else:
                raise Exception(f'error has happened while generating response')
        except Exception as e:
            raise Exception(f'error has happened ')

    async def close(self):
        if self.channel:
            await self.channel.close()