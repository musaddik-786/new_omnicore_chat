import sqlite3
import os
from debug2 import debug2 as dbg
import traceback

class chat_handler:
    def __init__(self, execution_id, session_id, target_string='Query', dbg_fl_nm='log'):
        self.dbg_fl_nm = dbg_fl_nm
        self.execution_id = execution_id
        self.session_id = session_id
        self.target_string = target_string
        self.db_path = os.environ.get('CHAT_HISTORY_DB_PATH')
        # self.db_path = '../mounted_data/app_db/chat_history.db'
        self.script_name = os.path.basename(__file__)
    

    def get_chat_history(self, session_id, user_id):
        """Retrieve chat history from SQLite."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                SELECT * FROM chat_history
                WHERE SESSIONID = ? AND USERID = ?
                ORDER BY ID ASC
                ''', (session_id, user_id))
                rows = cursor.fetchall()

                if not rows:
                    message = f"No chat history found for session/user {session_id} and {user_id}"
                    dbg.dprint2(self.script_name, self.execution_id, message, self.dbg_fl_nm)
                    return (False, message)  
                
                column_names = [description[0] for description in cursor.description]

                # Convert rows to a list of dictionaries
                chat_history = [dict(zip(column_names, row)) for row in rows]
                # print("***************chat_history***********",chat_history)
                
                return (True, chat_history)
            
        except Exception as e:
            tb_str = traceback.format_exc()
            dbg.dprint2(self.script_name, self.execution_id, f"Error occurred while retrieving chat history", str(tb_str), self.dbg_fl_nm)
            return []


    def save_chat_history(self,session_id, user_id, query, response):

            try:
                with sqlite3.connect(self.db_path) as conn:
                    # Insert new chat entry
                    cursor = conn.execute('''
                    INSERT INTO chat_history (SESSIONID, USERID, QUERY, RESPONSE)
                    VALUES (?, ?, ?, ?)
                    ''', (session_id, user_id, query, response))
                    conn.commit()
                    dbg.dprint2(self.script_name, self.execution_id, "Chat history saved", {'session_id': session_id, 'user_id': user_id}, self.dbg_fl_nm)
            except Exception as e:
                tb_str = traceback.format_exc()
                dbg.dprint2(self.script_name,self.execution_id, f"Error saving chat history to SQLite: {str(tb_str)}", self.dbg_fl_nm)