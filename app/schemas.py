from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from app.utils import is_valid_breed


class CatCreate(BaseModel):
    name: str
    experience: int = Field(ge=0, description="Years of experience (must be non-negative)")
    breed: str
    salary: int = Field(ge=0, description="Salary (must be non-negative)")

    @field_validator('breed')
    @classmethod
    def validate_breed(cls, v: str) -> str:
        if not is_valid_breed(v):
            raise ValueError(f"Invalid breed: {v}. Breed must be a valid cat breed from TheCatAPI.")
        return v


class CatUpdate(BaseModel):
    salary: int = Field(ge=0, description="Salary (must be non-negative)")


class CatResponse(BaseModel):
    id: int
    name: str
    experience: int
    breed: str
    salary: int

    class Config:
        from_attributes = True


class TargetCreate(BaseModel):
    name: str
    country: str
    notes: Optional[str] = None
    completed: bool = False


class TargetUpdate(BaseModel):
    notes: Optional[str] = None
    completed: Optional[bool] = None


class TargetResponse(BaseModel):
    id: int
    mission_id: int
    name: str
    country: str
    notes: Optional[str] = None
    completed: bool

    class Config:
        from_attributes = True


class MissionCreate(BaseModel):
    title: str
    description: Optional[str] = None
    assigned_cat_id: Optional[int] = None
    completed: bool = False
    targets: List[TargetCreate] = Field(..., min_length=1, max_length=3, description="List of targets for this mission (minimum: 1, maximum: 3)")


class MissionAssign(BaseModel):
    assigned_cat_id: int


class MissionResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    assigned_cat_id: Optional[int] = None
    completed: bool
    targets: List[TargetResponse] = Field(default_factory=list)

    class Config:
        from_attributes = True
