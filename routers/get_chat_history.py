from fastapi import APIRouter
from pydantic import BaseModel
from datetime import datetime
from proj_scripts import chat_history_manager
import debug2 as dbg
import os

class Item(BaseModel):
    sessionId: str
    userId: str
    Query: str = None  
    # response: str = None  

router = APIRouter()

@router.post("/get_first_chat_history")
async def get_first_chat_history(p_body: Item):
    """Retrieve the first chat history entry or a welcome message."""
    execution_id = datetime.now().strftime('%Y%m%d%H%M%S')
    script_name = os.path.basename(__file__)
    dbg_fl_nm = f"{os.environ.get('LOG_FILE_PATH')}chat_agent-log"
    # dbg_fl_nm = '../mounted_data/log/chat_agent-log'

    try:
        handler = chat_history_manager.chat_handler(execution_id, p_body.sessionId,dbg_fl_nm=dbg_fl_nm)
        history_status,history = handler.get_chat_history(p_body.sessionId, p_body.userId)
        
        if not history_status:
            return {"message": "Hello, I am OmniCore, your chat agent for the day. How do you want to start today?"}
        
        # Return the first entry if it exists
        first_entry = history[0]

        dbg.dprint2(script_name, execution_id, "First chat history entry retrieved", {'session_id': p_body.sessionId, 'user_id': p_body.userId}, dbg_fl_nm)

        return {
            "Id": first_entry['ID'],
            "session_id": first_entry['SESSIONID'],  
            "user_id": first_entry['USERID'],      
            "query": first_entry['QUERY'],        
            "response": first_entry['RESPONSE'],
            "date": first_entry['TIMESTAMP']     
        }
         
    except Exception as e:
        return {"message": f"Failed to retrieve chat history: {str(e)}"}
    

@router.post("/get_full_chat_history")
async def get_full_chat_history(p_body: Item):
    """Retrieve the entire chat history for a given user and session."""
    execution_id = datetime.now().strftime('%Y%m%d%H%M%S')
    script_name = os.path.basename(__file__)
    dbg_fl_nm = f"{os.environ.get('LOG_FILE_PATH')}chat_agent-log"
    # dbg_fl_nm = '../mounted_data/log/chat_agent-log'

    try:
        handler = chat_history_manager.chat_handler(execution_id, p_body.sessionId, dbg_fl_nm=dbg_fl_nm)
        history_status,history = handler.get_chat_history(p_body.sessionId, p_body.userId)
        
        if not history_status:
            return {f"message: No chat history found for this session:{p_body.sessionId}"}
        
        # Format the full history for response
        full_history = [
            {   "Id": entry['ID'],
                "user_id": entry['USERID'],
                "session_id": entry['SESSIONID'],
                "query": entry['QUERY'],
                "response": entry['RESPONSE'],
                "date": entry['TIMESTAMP'] 
            }
            for entry in history
        ]

        dbg.dprint2(script_name, execution_id, "Full chat history retrieved", {'session_id': p_body.sessionId, 'user_id': p_body.userId}, dbg_fl_nm)
        return {"chat_history": full_history}
    except Exception as e:
        return {"message": f"Failed to retrieve chat history: {str(e)}"}
