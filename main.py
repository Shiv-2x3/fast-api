from fastapi import FastAPI ,Path , HTTPException , Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel , Field , computed_field
from typing import Annotated , Literal
import json





app = FastAPI() #app --> Fast api object


class Paitent(BaseModel):
    id : Annotated[str , Field(..., description="Id of the paitent" , examples=["P001"])]
    name: Annotated[str , Field(... , description="name of the paitent" , examples=["Ram"])]
    city: Annotated[str , Field(... , description = "City of the paitents")]
    age : Annotated[int , Field(... ,gt=0 , lt=120 , description="age of the paitent")]
    gender : Annotated[Literal["male" , "female" , "others"] , Field(...,description="Gender of the paitent")]

    height : Annotated[float ,Field(... , gt = 0 , lt=100 , description="Height of the user" )]
    weight : Annotated[float ,Field(... , gt = 0 , lt=100 , description="weight of the user" )]

    @computed_field
    @property
    def BMI(self) -> float:
        bmi = self.weight/(self.height ** 2)
        return round(bmi , 2)

    @computed_field
    @property
    def verdict(self) -> str:
        if self.BMI < 18.5:
            return "Underweight"
        elif self.BMI < 25:
            return "Normal"
        elif self.BMI < 30:
            return "Normal"
        else:
            return "Obeese"
        

        
def Load_data():
    with open('paitents.json' , 'r') as file:
        data = json.load(file)
    return data

def save_data(data):
    with open('paitents.json' , 'w') as file:
        json.dump(data, file)

@app.get('/')
def home():
    return {'message' : 'Paitent managment system API'}

@app.get('/about')
def about():
    return {'description' : 'A working API for sysem management'}

@app.get("/view")
def view():
    collection = Load_data()
    return collection

@app.get('/paitent/{id}')
def view_paitent(id : str = Path(... , description="Paitent ID in Database" , examples="P001")):
    #loads all the data
    data = Load_data()
    if id in data:
        return data[id]
    raise HTTPException(status_code=404 , detail="User not found")


@app.get('/sort')
def sort_paitents(sort_by :str = Query(... , description="Sort on the basis of height , weight , BMI" ), order : str = Query('asc' , description="sort in asecending or desending order")):
    valid_feils = ['height' , 'weight' , 'bmi']

    if sort_by not in valid_feils:
        raise HTTPException(status_code=400 , detail=f"invalid feild , select from {valid_feils}")
    if order not in ['asc' , 'dsc']:
        raise HTTPException(status_code=400 ,detail="invalid order select between asc or desc")
    
    data = Load_data()

    sort_order = True if order == 'desc' else  False

    sorted_data = sorted(data.values() , key = lambda x: x.get('height' , 0) , reverse = sort_order)


    return sorted_data


@app.post("/create/")
def create_paitent(paitent: Paitent):
    #Loads Existing data
    #Existing pationt --> error
    # new paitent --> Added to data base
    data = Load_data()
    if paitent.id in data:
        raise HTTPException(status_code=400 , detail="User already exist")
    data[paitent.id] = paitent.model_dump(exclude=['id'])
    save_data(data)

    return JSONResponse(status_code=201 , content={"message" :"Paitent created succesfully"})