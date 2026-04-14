from pydantic import BaseModel


class CostTrendItem(BaseModel):
    period: str  # "2024-03" or "2024"
    total_cost: float
    count: int


class TypeDistributionItem(BaseModel):
    maintenance_type: str
    count: int
    total_cost: float


class MileageTrendItem(BaseModel):
    date: str
    mileage: int
    car_brand: str | None
    car_model: str | None


class StatsSummary(BaseModel):
    total_cost: float
    total_records: int
    average_cost: float
    total_cars: int


class CostTrendResponse(BaseModel):
    items: list[CostTrendItem]


class TypeDistributionResponse(BaseModel):
    items: list[TypeDistributionItem]


class MileageTrendResponse(BaseModel):
    items: list[MileageTrendItem]