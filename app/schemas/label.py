from typing import Optional
from pydantic import BaseModel, Field, validator


class LabelBase(BaseModel):
    """Base schema for label data."""
    name: str = Field(..., min_length=1, max_length=50)
    color: str = Field("#808080", max_length=7)  # Default gray color
    project_id: int

    @validator('color')
    def validate_color_format(cls, v):
        if not v.startswith('#'):
            v = '#' + v
        if len(v) not in (4, 7):  # #RGB or #RRGGBB
            raise ValueError('Color must be in #RGB or #RRGGBB format')
        return v


class LabelCreate(LabelBase):
    """Schema for creating a new label."""
    pass


class LabelUpdate(BaseModel):
    """Schema for updating a label."""
    name: Optional[str] = Field(None, min_length=1, max_length=50)
    color: Optional[str] = Field(None, max_length=7)

    @validator('color')
    def validate_color_format(cls, v):
        if v and not v.startswith('#'):
            v = '#' + v
        if v and len(v) not in (4, 7):  # #RGB or #RRGGBB
            raise ValueError('Color must be in #RGB or #RRGGBB format')
        return v


class LabelInDBBase(LabelBase):
    """Base schema for label data stored in DB."""
    id: int

    class Config:
        orm_mode = True


class Label(LabelInDBBase):
    """Schema for label response."""
    pass


class LabelInResponse(Label):
    """Extended label schema with related data."""
    task_count: int = 0
