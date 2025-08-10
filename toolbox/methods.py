from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient
import os
from dotenv import load_dotenv
import hashlib
import sqlite3
import traceback
from debug2 import debug2 as dbg
from datetime import datetime
from cryptography.fernet import Fernet
import yaml

load_dotenv()
script_name = os.path.basename(__file__)
execution_id = datetime.now().strftime('%Y%m%d%H%M%S')

def get_vault_secret_object():
    """Connects to the Azure Key Vault.
    
    Returns:
        SecretClient (object): object of the secret client connection.
    """
    try:
        creds = DefaultAzureCredential()
        secret_client = SecretClient(vault_url=os.environ.get("VAULT_URL"), credential=creds)

        return secret_client
    except Exception as e:
        tb_str = traceback.format_exc()
        dbg.dprint2(script_name,execution_id, f"Error connecting to Azure Key Vault: {str(tb_str)}", "log")
        return None

def get_crypto_object():
    sc = get_vault_secret_object()
    key = sc.get_secret('ENCRYPTION-KEY').value
    return Fernet(key)

def encrypt_input(message:str)->str:
    fernet = get_crypto_object()
    encMessage = fernet.encrypt(message.encode())
    return encMessage

def decrypt_input(message:str)->str:
    fernet = get_crypto_object()
    decMessage = fernet.decrypt(message).decode()
    return decMessage

def load_config_yaml(yaml_path): #this function reads and parses the content into a python dictionary
    with open(yaml_path, "r") as f:
        return yaml.safe_load(f)


def apply_env_variables(config): #this function :  #and applied to env variables, internally config naming dictioinary is present after loading, now env_config naming dictionary is created where all the key value pairs are traversed using a loop ,created with key value pairs of contents in yaml file
    env_config = config.get("env", {})
    for key, value in env_config.items():
        os.environ[key] = str(value)