import chromadb
import os
from langchain_openai import AzureOpenAIEmbeddings
from toolbox import methods
from dotenv import load_dotenv
import json
from proj_scripts import prerequisites
from debug2 import debug2 as dbg
import traceback


sc = methods.get_vault_secret_object()


class agent_hanlder:
    def __init__(self,execution_id,user_id,session_id, biz_name, dbg_fl_nm='log'):
        self.script_name = os.path.basename(__file__)
        self.dbg_fl_nm = dbg_fl_nm
        self.execution_id = execution_id
        self.user_id = user_id
        self.session_id = session_id


        self.embeddings = AzureOpenAIEmbeddings(
            azure_endpoint=sc.get_secret("AZURE-OPENAI-ENDPOINT").value,
            api_key=sc.get_secret("AZURE-OPENAI-API-KEY").value,
            azure_deployment=sc.get_secret("AZURE-OPENAI-EMBEDDING-DEPLOYMENT-NAME").value,
            openai_api_version=sc.get_secret("AZURE-OPENAI-API-VERSION").value,
            )
        try:
            # DB initialization
            vdb_path = os.environ.get("VDB_PATH")
            print(f"VDB_PATH: {vdb_path}")
            vdb_dist_algo = os.environ.get("VDB_DIST_ALGO")
            # vdb_path = '../mounted_data/vec_db'
            self.client = chromadb.PersistentClient(path=vdb_path)
            self.collection = self.client.get_or_create_collection(name =biz_name ,metadata={"hnsw:space":vdb_dist_algo })
            
            dbg.dprint2(self.script_name, self.execution_id, f"initializing ChromaDB for {biz_name},{vdb_path}", self.dbg_fl_nm)

        except Exception as e:
            tb_str = traceback.format_exc()
            dbg.dprint2(self.script_name, self.execution_id, f"Error initializing ChromaDB: {str(tb_str)}", self.dbg_fl_nm)


        collection_data = self.collection.get()
        self.max_chunk = len(collection_data.get('ids', []))
        dbg.dprint2(self.script_name, execution_id, f"Total chunks in collection: {self.max_chunk}", self.dbg_fl_nm)

        self.threshold = float(os.environ.get("CHUNK_THRESHOLD"))

    
    def get_chat_response(self, query):
        
        file_list = methods.get_file_list(self.user_id,self.session_id,self.dbg_fl_nm)
        dbg.dprint2(self.script_name, self.execution_id, "File list retrieved",f"File list: {file_list}", self.dbg_fl_nm)

        if not file_list:
            dbg.dprint2(self.script_name, self.execution_id, "No files found for : ",f"user_id : {self.user_id}", self.dbg_fl_nm)
            return []
        
        doc_ids = methods.get_doc_id(file_list,self.dbg_fl_nm)

        if not doc_ids:
            dbg.dprint2(self.script_name, self.execution_id, "No document IDs found for:", f"user_id:{self.user_id} session_id: {self.session_id}" , self.dbg_fl_nm)
            return {}

        query_vector = self.embeddings.embed_query(query)
        chunk = self.collection.query(
            query_embeddings=query_vector,
            n_results=self.max_chunk
            )

        dbg.dprint2(self.script_name, self.execution_id, f"Number of chunks received: {len(chunk.get('ids', [[]])[0])} for sessionId {self.session_id}", "", self.dbg_fl_nm)

        filtered_chunks = methods.filter_doc_id(chunk, doc_ids,self.dbg_fl_nm)

        if not filtered_chunks:
            dbg.dprint2(self.script_name, self.execution_id, "No filtered chunks found", f"user_id: {self.user_id} and {self.session_id}", self.dbg_fl_nm)
            return []

        #fetch distance list from the chunk result
        dist_list = [dist['distance'] for dist in filtered_chunks]

        #recalculate distance from first element (n-1)
        first_element = dist_list[0]
        recalculated_dist = [x - first_element for x in dist_list]

        for dist, recalc in zip(filtered_chunks, recalculated_dist):
            dist['recalculated_dist'] = recalc
        
        # outputfile = './data/upload/output.json'
        # with open(outputfile,'w') as file:
        #     json.dump(filtered_chunks,file,indent=2)
        
  
        context = [
                chunk for chunk in filtered_chunks
                if chunk['recalculated_dist'] <= self.threshold
            ]


        # relevant_chunk_file = './data/upload/output_relevant.json'
        # with open(relevant_chunk_file,'w') as file:
        #     json.dump(context,file,indent=2)
        
        return context


if __name__ == '__main__':

    dbg_fl_nm = "./data/log/p2m-log"
    execution_id = 'xyz'
    target_string = 'test01'
    biz_name = 'test'

    o = agent_hanlder(execution_id, biz_name, dbg_fl_nm)
    query = 'Who is the Chief Advisor ?'
    
    print(o.get_chat_response(query)['ids'])
