from pydantic import BaseModel, field_validator
from typing import Optional
import re

class Urls(BaseModel):
    url:str
    status:str

class Books(BaseModel):
    page_no: str
    name: str
    prod_url:str
    imageUrl:str
    price:str
    availability:str
    #
    # @field_validator("url","prod_url","imageUrl")
    # @classmethod
    # def url_check(cls, v):
    #     if v.startswith("http"):
    #         return v
    #     raise ValueError(f"Invalid URL: {v}")
