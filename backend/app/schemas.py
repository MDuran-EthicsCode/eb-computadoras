from decimal import Decimal as DecimalType

from pydantic import BaseModel, ConfigDict, Field, StrictBool

INT32_MIN = -2147483648
INT32_MAX = 2147483647


class RecordBase(BaseModel):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True)

    product_name: str = Field(min_length=1, max_length=255)
    price: DecimalType = Field(max_digits=18, decimal_places=4)
    stock: int = Field(ge=INT32_MIN, le=INT32_MAX)
    active: StrictBool


class RecordCreate(RecordBase):
    pass


class RecordUpdate(RecordBase):
    pass


class RecordRead(RecordBase):
    model_config = ConfigDict(extra='forbid', str_strip_whitespace=True, from_attributes=True)

    id: int
