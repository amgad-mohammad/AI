from pydantic import BaseModel, Field

class Greeting(BaseModel):
    name: str = Field(min_length=1,max_length=10)
    shout: bool= Field(default=False)
