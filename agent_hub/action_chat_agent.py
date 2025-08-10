import os
import random
from proj_scripts import chat_history_manager, agent_core,prerequisites
import datetime
from toolbox import methods
from tinydb import TinyDB, Query
from debug2 import debug2 as dbg
import traceback

class chat_agent:
    def __init__(self, execution_id, session_id, target_string, agent_name, dbg_fl_nm='log'):
        self.dbg_fl_nm = dbg_fl_nm
        self.prompt_file = os.environ.get('PROMPT_FILE')
        self.prompt_file_path = os.environ.get('PROMPT_FILE_PATH')
        # self.prompt_file_path = '../mounted_data/prompt/'
        self.execution_id = execution_id
        self.target_string = target_string
        self.session_id = session_id
        self.script_name = os.path.basename(__file__)
        self.seed = random.randint(10000, 99999)

        # Use chat_handler for chat history management
        self.history_handler = chat_history_manager.chat_handler(self.execution_id, self.session_id, dbg_fl_nm=self.dbg_fl_nm)
        self.history_limit = int(os.environ.get('CHAT_HISTORY_LIMIT'))
        
        prompt_path = f'{self.prompt_file_path}{self.prompt_file}'
       
        if not os.path.exists(prompt_path):
            raise FileNotFoundError(f"Prompt file '{self.prompt_file}' not found in ./data/prompt/")
        self.db = TinyDB(prompt_path)
        self.data = Query()

        prompt = self.db.search((self.data.agent_name == 'chat_agent') &
                                (self.data.function_name == 'chat_agent') &
                                (self.data.purpose == 'chat') &
                                (self.data.type_name == "system"))
        
        # self.system = prompt[0]['prompt'] if prompt else ""
        if prompt and isinstance(prompt, list) and len(prompt) > 0:
            self.system = methods.decrypt_input(prompt[0]['prompt'].encode('utf-16'))
            # print("###########self.system############",self.system)
        else:
            raise ValueError(f"Error: 'prompt' is empty or improperly structured:{prompt}, {agent_name}")
        return    
    
       
        

    def agent(self, query, chunks, session_id, user_id):
        try:
            chat_history_status,chat_history = self.history_handler.get_chat_history(session_id, user_id)
       
            dbg.dprint2(self.script_name, self.execution_id, "Chat history retrieved", {'session_id': session_id, 'user_id': user_id}, self.dbg_fl_nm)

            if chat_history_status:
                effective_limit = min(len(chat_history), self.history_limit)
                
                formatted_history = "\n".join(
                    [f"Timestamp: {entry['TIMESTAMP']}\n:User {entry['QUERY']}\nAI: {entry['RESPONSE']}" for entry in chat_history[- effective_limit:]]
                )
                print("#############formatted_history##########",formatted_history)
                question_with_history = f"""
                    ### Chat History:
                    {formatted_history}

                    ### User Query:
                    {query}

                    ### Context Chunks:
                    {chunks}
                     """
                print("@@@@@@@@@@@If block question_with_history@@@@@@@@@@@@",question_with_history)
            else:
                question_with_history = f"""
                ### User Query:
                {query}

                ### Context Chunks:
                {chunks}
                """
                # print("@@@@@@@@else block question_with_history@@@@@@@@@@@",question_with_history)
            temperature = 0.0
            top_p = 0.7
            llm_response = agent_core.LLM_cot_agent(
                self.execution_id, self.system, question_with_history,
                self.seed, temperature, top_p, self.dbg_fl_nm
            )

            # Save chat history 
            self.history_handler.save_chat_history(session_id,user_id,query,llm_response)
            print("$$$$$$$$$$$$$$$$$llm_response$$$$$$$$$$$$$$$$",llm_response)
            return llm_response
        
        except Exception as e:
            tb_str = traceback.format_exc()
            dbg.dprint2(self.script_name, self.execution_id, "Exception in agent method", str(tb_str), self.dbg_fl_nm)
            return "Sorry, there was an error processing your request. Please try again later."
