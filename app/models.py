from pydantic import BaseModel
from typing import List, Optional

class StockMetadata(BaseModel):
    symbol: str
    name: str
    sector: Optional[str]

class DailyStockData(BaseModel):
    symbol: str
    date: str
    price: float
    market_cap: float

class IndexComposition(BaseModel):
    date: str
    stocks: List[str]
    weights: List[float]

class IndexPerformance(BaseModel):
    date: str
    daily_return: float
    cumulative_return: float
