from langchain_openai import AzureChatOpenAI
from langchain_core.prompts.chat import ChatPromptTemplate
import os
from debug2 import debug2 as dbg
from toolbox import methods
import traceback


script_name = os.path.basename(__file__)
sc = methods.get_vault_secret_object()


def LLM_cot_agent(execution_id,system,question,seed,temparature=0.00,top_p=0.1,dbg_fl_nm='log'):
    try:
        response = {}
        if seed == 0:
            model = AzureChatOpenAI(
                # openai_api_version=os.environ["AZURE_OPENAI_API_VERSION"],
                # azure_deployment=os.environ["AZURE_OPENAI_CHAT_DEPLOYMENT_NAME"],
                azure_endpoint = sc.get_secret("AZURE-OPENAI-ENDPOINT").value,
                openai_api_version=sc.get_secret("AZURE-OPENAI-API-VERSION").value,
                azure_deployment=sc.get_secret("AZURE-OPENAI-CHAT-DEPLOYMENT-NAME").value,
                api_key = sc.get_secret("AZURE-OPENAI-API-KEY").value,
                temperature=temparature,
                top_p= top_p,
                verbose = True,
            )   
        else:
            model = AzureChatOpenAI(
                # openai_api_version=os.environ["AZURE_OPENAI_API_VERSION"],
                # azure_deployment=os.environ["AZURE_OPENAI_CHAT_DEPLOYMENT_NAME"],
                azure_endpoint = sc.get_secret("AZURE-OPENAI-ENDPOINT").value,
                openai_api_version=sc.get_secret("AZURE-OPENAI-API-VERSION").value,
                azure_deployment=sc.get_secret("AZURE-OPENAI-CHAT-DEPLOYMENT-NAME").value,
                api_key = sc.get_secret("AZURE-OPENAI-API-KEY").value,
                temperature=temparature,
                seed=seed,
                top_p= top_p,
                verbose = True,
            )


        chat_template = ChatPromptTemplate.from_messages(
            [
                ("system", "{system}"),
                ("human", "{question}"),
            ]
        )
        messages = chat_template.format_messages(
            system=system,
            question = question
        )
        ai_message = model.invoke(messages,)
        # response['content']= ai_message.content
        response['completion_tokens'] = ai_message.response_metadata['token_usage']['completion_tokens']
        response['prompt_tokens'] = ai_message.response_metadata['token_usage']['prompt_tokens']
        response['total_tokens'] = ai_message.response_metadata['token_usage']['total_tokens']
        print(ai_message)
        dbg.dprint2(script_name,execution_id,"LLM-response",response,dbg_fl_nm)
        return ai_message.content
    
    except Exception as e:
       
        tb_str = traceback.format_exc()
        dbg.dprint2(script_name, execution_id, "Exception in LLM_cot_agent", str(tb_str), dbg_fl_nm)
        # Return a user-friendly error message for API consuming this function
        return "Sorry, the AI assistant is currently unavailable. Please try again later."
    
if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv('.env')
    system = "You are an AI assistant."
    question = "how to make estimation of a data warehouse build in Azure?"
    temparature = 0.00
    response= LLM_cot_agent(1,system,question,0,temparature)
    print(response)