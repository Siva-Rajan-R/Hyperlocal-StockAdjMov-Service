from pydantic import BaseModel
from typing import Optional,List
from datetime import date,datetime
from core.data_formats.enums.stock_mov_adj_enums import StockMovAdjItemTypeEnums,StockMovAdjTypeEnums
from .custom_types import StockMovAdjSerialnoInfosType,StockMovAdjStocksInfosType




# StockMovAdj ITMES
class CreateStockMovAdjItemsSchema(BaseModel):
    product_id:str
    variant_id:Optional[str]=None
    batch_id:Optional[str]=None
    serialno_infos:Optional[List[StockMovAdjSerialnoInfosType]]=None
    type:StockMovAdjItemTypeEnums
    stock_infos:StockMovAdjStocksInfosType



# StockMovAdj
class CreateStockMovAdjSchema(BaseModel):
    shop_id:str
    type:StockMovAdjTypeEnums
    description:Optional[str]=None
    session_id:str
    date:date
    added_by: Optional[str] = None
    accepted_by: Optional[str] = None
    executed_by: Optional[str] = None
    user_id: Optional[str] = None
    user_name: Optional[str] = None
    user_email: Optional[str] = None
    user_role: Optional[str] = None
    user_info: Optional[dict] = None
    user_infos: Optional[dict] = None




class DeleteStockMovAdjSchema(BaseModel):
    id:str
    shop_id:str


class BulkDeleteStockMovAdjSchema(BaseModel):
    ids: List[str]
    shop_id: Optional[str] = None



class GetAllStockMovAdjSchemas(BaseModel):
    limit:int=10
    offset:int=1
    q:Optional[str]=None

class GetStockMovAdjByShopIdSchema(BaseModel):
    limit:int=10
    offset:int=1
    q:Optional[str]=None
    query:Optional[str]=None
    type:Optional[str]=None
    from_date:Optional[str]=None
    to_date:Optional[str]=None
    include_meta:Optional[bool]=False
    shop_id:str


class GetStockMovAdjByIdSchema(BaseModel):
    id:str
    shop_id:str

class GetStockAdjByInventoryIdSchema(BaseModel):
    shop_id: str
    inventory_id: str

class GetStockMovAdjByProductIdSchema(BaseModel):
    limit:int=10
    offset:int=1
    shop_id:str
    product_id:str

from datetime import datetime

class EventCreateStockMovAdjItemSchema(BaseModel):
    product_id: str
    name: str
    ui_id: str
    category_id: Optional[str] = None
    category_name: Optional[str] = None
    unit_id: Optional[str] = None
    unit_name: Optional[str] = None
    variant_id: Optional[str] = None
    variant_name: Optional[str] = None
    batch_id: Optional[str] = None
    batch_name: Optional[str] = None
    mfg_date: Optional[datetime] = None
    exp_date: Optional[datetime] = None
    serial_numbers: Optional[List[str]] = None
    type: StockMovAdjItemTypeEnums
    entity_name: Optional[str] = None
    entity_id: Optional[str] = None
    order_ui_id: Optional[str] = None
    sale_ui_id: Optional[str] = None
    description: Optional[str] = None
    accepted_by: Optional[str] = None
    executed_by: Optional[str] = None
    stocks_before: float
    stocks: float
    stocks_after: float

class EventCreateStockMovAdjSchema(BaseModel):
    shop_id: str
    type: StockMovAdjTypeEnums
    date: Optional[datetime] = None
    description: Optional[str] = None
    entity_id: Optional[str] = None
    order_ui_id: Optional[str] = None
    sale_ui_id: Optional[str] = None
    entity_name: Optional[str] = None
    items: List[EventCreateStockMovAdjItemSchema]
    added_by: Optional[str] = None
    accepted_by: Optional[str] = None
    executed_by: Optional[str] = None
    user_id: Optional[str] = None
    user_name: Optional[str] = None
    user_email: Optional[str] = None
    user_role: Optional[str] = None
    user_info: Optional[dict] = None
    user_infos: Optional[dict] = None