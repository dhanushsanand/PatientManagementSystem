from fastapi import FastAPI, Path, Query, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, computed_field, model_validator, field_validator
from typing import List, Dict, Literal, Annotated
import json

app = FastAPI()

class Patient(BaseModel):
    id:Annotated[str, Field(..., description='ID of the patient')]
    name:Annotated[str, Field(..., description='Name of the patient')]
    age:Annotated[str, Field(..., description='Age of the patient', gt=0, lt=120)]
    city:Annotated[str, Field(..., description='City of patient')]
    gender:Annotated[Literal['male','female'], Field(..., description='Gender of the patient')]
    height:Annotated[float, Field(..., description='Height of the patient')]
    weight:Annotated[float, Field(..., description='Weight of the patient')]
    
    
    @computed_field
    @property
    def bmi(self)->float:
        return round(self.weight/(self.height**2), 2)
    
    @computed_field
    @property
    def verdict(self)->str:
        if self.bmi < 18.5:
            return 'UnderWeight'
        elif  18.5 < self.bmi <=25:
            return 'Normal'
        elif  25<self.bmi<=28:
            return 'Overweight'
        else:
            return 'Obese'
    
    
def save_data(data):
    with open('patients.json','w') as file:
        json.dump(data,file)

def load_patients():
    with open('patients.json','r') as file:
        return json.load(file)

@app.get('/')
def homepage():
    return {'message':'Welcome to Patient Management System'}

@app.get('/view')
def view_patients():
    return load_patients()

@app.get('/patient/{patient_id}')
def get_patient_details(patient_id:str=Path(description='Enter Patient Id to retrieve details',example=['P001'])):
    data = load_patients()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail='Patient not found')
    return data[patient_id]

@app.get('/sort')
def sort_patients(sort_by:str = Query(..., description='Enter a field to sort according to it', example=['height']), order:str = Query('asc', description='Enter if u want result in asc or desc order')):
    if sort_by not in ['height','weight', 'bmi']:
        raise HTTPException(status_code=400, detail=f'Invalid value entered select from {'height','weight','bmi'}')
    if order not in ['asc','desc']:
        raise HTTPException(status_code=400, detail='Select asc or desc')
    
    data = load_patients()
    
    sorted_data = sorted(data.values(), key= lambda x : x.get(sort_by,0), reverse= True if order=='desc' else False)
    
    return sorted_data

@app.post('/create')
def insert_patient(patient:Patient):
    data = load_patients()
    if patient.id in data:
        raise HTTPException(status_code=404, detail='Patient already exists')
    
    data[patient.id] = patient.model_dump(exclude={'id'})
    
    save_data(data)
    
    return JSONResponse(status_code=200, content={'message':'Patient created successfully'})
    


    

