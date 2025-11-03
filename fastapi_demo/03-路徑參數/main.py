from enum import Enum
from fastapi import FastAPI

app = FastAPI()

@app.get("/users/{user_id}")
async def read_user(user_id: int):
    return {"user_id": user_id}


# int：整數
# float：浮點數
# str：字串（默認）
# bool：布林值
# uuid.UUID：UUID 字串
# datetime.datetime：ISO 格式日期時間
# datetime.date：ISO 格式日期
# datetime.time：ISO 格式時間
# Enum：枚舉類型


class ModelName(str, Enum):
    alexnet = "alexnet"
    resnet = "resnet"
    lenet = "lenet"


@app.get("/models/{model_name}")
async def get_model(model_name: ModelName):
    if model_name is ModelName.alexnet:
        return {"model_name": model_name, "message": "Deep Learning FTW!"}
    
    if model_name.value == "lenet":
        return {"model_name": model_name, "message": "LeCNN all the images"}
        
    return {"model_name": model_name, "message": "Have some residuals"}