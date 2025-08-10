from fastapi import  APIRouter
from pydantic import BaseModel
from debug2 import debug2 as dbg
import os
import traceback 
from datetime import datetime
import requests
import json

class Item(BaseModel):
    """
    Represents an item with a name, description, price, and tax.
    """
    BlobFolder: str
    UserId: str
    BizName: str = 'DEFAULT'
    SessionId: str

router = APIRouter()

@router.post("/upload_files")
async def root(p_body:Item):
    url = 'http://localhost:8066/add_2_KB'
    payload = {"BlobFolder":p_body.BlobFolder, "UserId":p_body.UserId, "BizName":p_body.BizName,"SessionId":p_body.SessionId}
    response = requests.post(url = url,json=payload)

    return response.json()
