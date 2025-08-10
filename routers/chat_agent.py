from fastapi import APIRouter
from pydantic import BaseModel
from debug2 import debug2 as dbg
import os
import traceback
from datetime import datetime
from proj_scripts import prerequisites,chat_agent_manager
from agent_hub import action_chat_agent



class Item(BaseModel):
    BizName: str
    Query: str   
    userId: str
    sessionId:str
    AgentName : str
    StorePoint: str

router = APIRouter()

@router.post("/get_chat_response")
async def get_chat_response(p_body: Item):
    script_name = os.path.basename(__file__)
    execution_id = datetime.now().strftime('%Y%m%d%H%M%S')
    print(execution_id)
    dbg_fl_nm = f"{os.environ.get('LOG_FILE_PATH')}chat_agent-log"
    # dbg_fl_nm = '../mounted_data/log/chat_agent-log'
    # agent_name = 'chat_agent'

    try:
        # Initialize the vector database retriever
        dbg.dprint2(script_name, execution_id, "Chat agent initialized", {'user_id': p_body.userId, 'session_id': p_body.sessionId}, dbg_fl_nm)

        #chat_agent: Initializes the action-based chat agent.
        o = chat_agent_manager.agent_hanlder(execution_id, p_body.userId,p_body.sessionId, p_body.BizName, dbg_fl_nm)
        #agent: Generates the final response using the query, response chunks, session ID, and user ID.
        response_chunks = o.get_chat_response(p_body.Query)

        if not response_chunks:
            dbg.dprint2(script_name, execution_id, "No response chunks found", dbg_fl_nm)
            # return {"message": "No relevant information found for your query."}

        prerequisites.chat_prerequisite_manager(execution_id,p_body.StorePoint, dbg_fl_nm)       
        o_chat = action_chat_agent.chat_agent(execution_id, p_body.sessionId,"Query", p_body.AgentName, dbg_fl_nm)
        # Get the response from the chat agent
        response = o_chat.agent(p_body.Query, response_chunks, p_body.sessionId, p_body.userId)
        dbg.dprint2(script_name, execution_id, "completed", response, dbg_fl_nm)
        
        return {"response":response}


    except Exception as e:
        tb_str = traceback.format_exc()
        dbg.dprint2(script_name, execution_id, "exception", str(tb_str), dbg_fl_nm)
        return {"message": "The process is not completed successfully. Please check the log."}
