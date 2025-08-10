from dotenv import load_dotenv
from fastapi import FastAPI
import uvicorn
from routers import chat_agent
from fastapi.middleware.cors import CORSMiddleware
from proj_scripts import prerequisites
from toolbox import methods

# load_dotenv('.env')

sc = methods.get_vault_secret_object()
# Load the .yaml config file & initialize the environment variables.
conn_str = sc.get_secret('AZURE-STORAGE-CONNECTION-STRING').value
config_cntr = sc.get_secret('AZURE-CONFIG-CONTAINER-NAME').value
yaml_file_name = "general_chat_agent_config.yaml"
yaml_config_path = sc.get_secret("CONFIG-FILE-PATH").value
# yaml_config_path = "./data/config/"
prerequisites.download_blob( #downloads yaml file(configuration) from the Azure blob storage(which stores blobs in containers)
    "Azure", 
    conn_str, 
    yaml_file_name, 
    config_cntr, 
    yaml_config_path, 
    read_yaml=True)
    
config = methods.load_config_yaml(yaml_path=f"{yaml_config_path}{yaml_file_name}") #configurations are loaded
methods.apply_env_variables(config)#configurations are appiled as env variables


app = FastAPI(
    title="OmniCore_General_Chat_Agent",
    description="GenAI agent hub platform.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_agent.router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8111)
