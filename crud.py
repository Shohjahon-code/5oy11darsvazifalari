from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import HTTPException, UploadFile
from pathlib import Path
import shutil
from models import Company, Building
from schemas import CompanyCreate, CompanyResponse, BuildingCreate, BuildingResponse
from database import MEDIA_DIR



async def create_company(com: CompanyCreate, db: AsyncSession) -> CompanyResponse:
    db_company = Company(**com.model_dump())
    db.add(db_company)
    await db.commit()
    await db.refresh(db_company)
    return CompanyResponse.model_validate(db_company)



async def read_company_all(db: AsyncSession) -> list[CompanyResponse]:
    result = await db.execute(select(Company))
    return [CompanyResponse.model_validate(c) for c in result.scalars().all()]



async def read_company_one(company_id: int, db: AsyncSession) -> CompanyResponse:
    db_company = await db.get(Company, company_id)
    if not db_company:
        raise HTTPException(status_code=404, detail="Company not found")
    return CompanyResponse.model_validate(db_company)



async def update_company(company_id: int, com: CompanyCreate, db: AsyncSession) -> CompanyResponse:
    db_company = await db.get(Company, company_id)
    if not db_company:
        raise HTTPException(status_code=404, detail="Company not found")
    for k, v in com.model_dump().items():
        setattr(db_company, k, v)
    await db.commit()
    await db.refresh(db_company)
    return CompanyResponse.model_validate(db_company)



async def delete_company(company_id: int, db: AsyncSession) -> dict:
    db_company = await db.get(Company, company_id)
    if not db_company:
        raise HTTPException(status_code=404, detail="Company not found")
    await db.delete(db_company)
    await db.commit()
    return {"message": "Delete Successful"}

















async def create_building(buil: BuildingCreate, db: AsyncSession, image: UploadFile = None, sertificate: UploadFile = None) -> BuildingResponse:
    if not buil.company_id:
        raise HTTPException(status_code=400, detail="company_id shart")
    if image:
        ext = image.filename.lower().split(".")[-1]
        if ext not in ["jpg", "jpeg", "png"]:
            raise HTTPException(status_code=400, detail="faqat jpg, jpeg, png qabul qiladi")
    if sertificate:
        ext_cert = sertificate.filename.lower().split(".")[-1]
        if ext_cert != "pdf":
            raise HTTPException(status_code=400, detail="faqat pdf qabul qiladi")
    db_building = Building(**buil.model_dump())
    db.add(db_building)
    await db.commit()
    await db.refresh(db_building)
    Path(MEDIA_DIR).mkdir(parents=True, exist_ok=True)
    if image:
        image_path = Path(MEDIA_DIR) / f"building_{db_building.id}_image.{ext}"
        with image_path.open("wb") as f:
            shutil.copyfileobj(image.file, f)
        db_building.image = str(image_path)
    if sertificate:
        cert_path = Path(MEDIA_DIR) / f"building_{db_building.id}_sertificate.{ext_cert}"
        with cert_path.open("wb") as f:
            shutil.copyfileobj(sertificate.file, f)
        db_building.sertificate = str(cert_path)
    await db.commit()
    await db.refresh(db_building)
    return BuildingResponse.model_validate(db_building)



async def read_building(building_id: int, db: AsyncSession) -> BuildingResponse:
    db_building = await db.get(Building, building_id)
    if not db_building:
        raise HTTPException(status_code=404, detail="Building not found")
    return BuildingResponse.model_validate(db_building)



async def read_building_all(db: AsyncSession) -> list[BuildingResponse]:
    result = await db.execute(select(Building))
    return [BuildingResponse.model_validate(b) for b in result.scalars().all()]


async def update_building(building_id: int, buil: BuildingCreate, db: AsyncSession) -> BuildingResponse:
    db_building = await db.get(Building, building_id)
    if not db_building:
        raise HTTPException(status_code=404, detail="Building not found")
    for k, v in buil.model_dump().items():
        setattr(db_building, k, v)
    await db.commit()
    await db.refresh(db_building)
    return BuildingResponse.model_validate(db_building)


async def delete_building(building_id: int, db: AsyncSession) -> dict:
    db_building = await db.get(Building, building_id)
    if not db_building:
        raise HTTPException(status_code=404, detail="Building not found")
    await db.delete(db_building)
    await db.commit()
    return {"message": "Delete Successful"}
