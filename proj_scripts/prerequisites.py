import os
from azure.storage.blob import BlobServiceClient
import os
from debug2 import debug2 as dbg
from toolbox import methods
import yaml
from io import BytesIO
import traceback
import requests
import json

script_name = os.path.basename(__file__)
sc = methods.get_vault_secret_object()


def download_blob(io_point,conn_str,blob_name,container_name,yaml_config_path,read_yaml=False):
    
    if io_point == "Azure":
        # Create the BlobServiceClient object
        blob_service_client = BlobServiceClient.from_connection_string(conn_str)

        # Create a blob client using the local file name as the name for the blob
        blob_client = blob_service_client.get_blob_client(container=container_name,blob=blob_name)

        if read_yaml:
            # Download YAML file into config path
            yaml_stream = blob_client.download_blob().readall()
            with open(file=f"{yaml_config_path}{blob_name}", mode="wb") as yamlfile:
                yamlfile.write(yaml_stream)
            return
        else:
            pass
    
    elif io_point == "AWS":
        pass

    
def chat_prerequisite_manager(execution_id,store_point, dbg_fl_nm='log'):
    try:
        dwn_url = os.environ.get("FILE_DOWNLOAD_URL")
        prompt_payload = {
            "AgentName": "",
            "UserId": "",
            "FileNames": [],
            "FileType": "prompt",
            "InputPoint": store_point,
            "IsConversion": False,
            "IsKb": {"flag": False, "integration_point": ""},
            "Flag": "download",
            "Source": ""
        }
        prompt_response = requests.get(url=dwn_url, json=prompt_payload)
        p_result = json.loads(prompt_response.text)
        print(p_result)

        return "completed"
    except Exception as e:
            tb_str = traceback.format_exc()
            dbg.dprint2(script_name, execution_id, f"Error in chat_prerequisite_manager", str(tb_str), "log")
            return None



if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv('.env')
    execution_id = '2023-10-30-13-44-35'
    chat_prerequisite_manager(execution_id)