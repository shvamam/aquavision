from pydantic import BaseModel

class Result(BaseModel):
    id: str
    created_at: str
    filename: str
    environment: str
    method: str
    color_space: str | None
    waste_pixels: int
    total_pixels: int
    waste_percentage: float
    region_count: int  # wilayah terhubung, BUKAN jumlah objek (instance)
    processing_time_ms: float
    status: str
    images: dict[str, str]

class Statistics(BaseModel):
    total_images: int
    total_regions: int
    average_waste_percentage: float
    river_count: int
    marine_count: int
    daily_activity: dict[str, int]
