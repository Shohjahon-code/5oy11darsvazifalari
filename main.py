from fastapi import FastAPI, Depends, Form, UploadFile, File
from fastapi.staticfiles import StaticFiles
from sqlalchemy.ext.asyncio import AsyncSession
import uvicorn
from database import engine, Base, get_db, MEDIA_DIR
from schemas import CompanyCreate, CompanyResponse, BuildingCreate, BuildingResponse
import crud

app = FastAPI()
app.mount(f"/{MEDIA_DIR}", StaticFiles(directory=MEDIA_DIR), name="media")

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)



@app.get("/company/", response_model=list[CompanyResponse])
async def get_companies(db: AsyncSession = Depends(get_db)):
    return await crud.read_company_all(db)

@app.get("/company/{id}", response_model=CompanyResponse)
async def get_company(id: int, db: AsyncSession = Depends(get_db)):
    return await crud.read_company_one(id, db)

@app.post("/company/", response_model=CompanyResponse)
async def create_company_endpoint(company: CompanyCreate, db: AsyncSession = Depends(get_db)):
    return await crud.create_company(company, db)

@app.put("/company/{id}", response_model=CompanyResponse)
async def update_company_endpoint(id: int, company: CompanyCreate, db: AsyncSession = Depends(get_db)):
    return await crud.update_company(id, company, db)

@app.delete("/company/{id}")
async def delete_company_endpoint(id: int, db: AsyncSession = Depends(get_db)):
    return await crud.delete_company(id, db)






@app.get("/building/", response_model=list[BuildingResponse])
async def get_buildings(db: AsyncSession = Depends(get_db)):
    return await crud.read_building_all(db)

@app.get("/building/{id}", response_model=BuildingResponse)
async def get_building(id: int, db: AsyncSession = Depends(get_db)):
    return await crud.read_building(id, db)

@app.post("/building/", response_model=BuildingResponse)
async def create_building_endpoint(
    name: str = Form(...),
    address: str = Form(...),
    company_id: int = Form(...),
    image: UploadFile = File(None),
    sertificate: UploadFile = File(None),
    db: AsyncSession = Depends(get_db)
):
    buil = BuildingCreate(name=name, address=address, company_id=company_id)
    return await crud.create_building(buil, db, image, sertificate)

@app.put("/building/{id}", response_model=BuildingResponse)
async def update_building_endpoint(
    id: int,
    name: str = Form(...),
    address: str = Form(...),
    company_id: int = Form(...),
    db: AsyncSession = Depends(get_db)
):
    buil = BuildingCreate(name=name, address=address, company_id=company_id)
    return await crud.update_building(id, buil, db)

@app.delete("/building/{id}")
async def delete_building_endpoint(id: int, db: AsyncSession = Depends(get_db)):
    return await crud.delete_building(id, db)

if __name__ == "__main__":
    uvicorn.run(app)
