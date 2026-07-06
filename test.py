from fastapi import FastAPI, Request,status, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime

flights_db = [
    {"id": 1, "flight_number": "VN-213", "destination": "Da Nang", "available_seats": 45, "status": "scheduled", "created_at": "2026-07-01T06:00:00Z"},
    {"id": 2, "flight_number": "VJ-122", "destination": "Phu Quoc", "available_seats": 12, "status": "scheduled", "created_at": "2026-07-01T07:30:00Z"}
]

app = FastAPI()

class BaseRepose(BaseModel):
    status_code: int
    message: str
    data: Optional[Any]
    error: Optional[str]
    timestamp: str
    path: str
class CreateFlight(BaseModel):
    id : int
    flight_number : str
    destination : str
    available_seats : int
    status : str

def create_reponse(
        request: Request, status_code: int, message: str, data = None, error = None
):
    return BaseRepose(
        status_code=status_code,
        message=message,
        data=data,
        error=error,
        timestamp=datetime.now().isoformat(),
        path= request.url.path
    )

@app.get("/flights")
def get_flights(request : Request):
    return create_reponse(request, status.HTTP_200_OK, "Success", flights_db)

@app.post("/flights", status_code=status.HTTP_201_CREATED)
def create_flights(request : Request, new:CreateFlight):
    new = {
        "id" : new.id,
        "flight_number": new.flight_number,
        "destination": new.destination,
        "available_seats": new.available_seats,
        "status": new.status,
        "created_at": datetime.now().isoformat()
    }
    flights_db.append(new)
    return create_reponse(request,status.HTTP_201_CREATED,"Thêm mới thành công", new)

@app.delete("/flights/{id}")
def delete_flights_by_id(request: Request, id: int):
    for f in flights_db:
        if f['id'] == id:
            flights_db.remove(f)
            return create_reponse(request, status.HTTP_200_OK, "Huy chuyen bay thành công")
        raise HTTPException(status.HTTP_404_NOT_FOUND,detail="Không tồn tại")

@app.exception_handler(HTTPException)
def global_exception_handle(
    request: Request,
    exc: HTTPException
):
    response = create_reponse(request, exc.status_code,"Failed!",error = exc.detail)
    return JSONResponse(
        content= response.model_dump(),
        status_code= response.status_code
    )

@app.exception_handler(RequestValidationError)
def global_exception_handle(
    request: Request,
    exc: RequestValidationError
):
    response = create_reponse(request, status.HTTP_422_UNPROCESSABLE_CONTENT,"Failed!",error = exc.errors())
    return JSONResponse(
        content= response.model_dump(),
        status_code= response.status_code
    )

@app.exception_handler(Exception)
def global_exception_handle(
    request: Request,
    exc: Exception
):
    response = create_reponse(request, status.HTTP_500_INTERNAL_SERVER_ERROR ,"Failed!",error = str(exc))
    return JSONResponse(
        content= response.model_dump(),
        status_code= response.status_code
    )