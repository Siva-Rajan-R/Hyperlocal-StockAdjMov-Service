from ..main import STOCK_MOVEMENT_COLLECTION
from ..models.stock_movement_model import StockMovementReadModel
from icecream import ic
from schemas.v1.stock_mov_adj_schemas.request_schema import GetAllStockMovAdjSchemas,GetStockAdjByInventoryIdSchema,GetStockMovAdjByIdSchema,GetStockMovAdjByShopIdSchema,GetStockMovAdjByProductIdSchema
from typing import List,Optional,Dict
import re

class StockMovementReadDbRepo:

    @staticmethod
    async def create_stock_movement(data: StockMovementReadModel):
        try:
            document = data.model_dump(mode="json")
            result = await STOCK_MOVEMENT_COLLECTION.insert_one(document)
            ic(result.inserted_id)
            return True
        except Exception as e:
            ic(f"Error saving to Read DB: {e}")
            return False

    @staticmethod
    async def add_updatereaddb(data: StockMovementReadModel):
        try:
            document = data.model_dump(mode="json")
            result = await STOCK_MOVEMENT_COLLECTION.update_one(
                {"stock_movement_id": data.stock_movement_id, "shop_id": data.shop_id},
                {"$set": document},
                upsert=True
            )
            ic(result.upserted_id or result.modified_count)
            return True
        except Exception as e:
            ic(f"Error saving to Read DB: {e}")
            return False
        
    
    @staticmethod
    async def get_all(
        data:GetAllStockMovAdjSchemas
    ) -> List[dict]:
        try:
            from datetime import datetime
            query = {}

            if getattr(data, 'query', None):
                query["$or"] = [
                    {"ui_id": {"$regex": data.query, "$options": "i"}},
                    {"stock_movement_id": {"$regex": data.query, "$options": "i"}},
                    {"movement_type": {"$regex": data.query, "$options": "i"}},
                    {"description": {"$regex": data.query, "$options": "i"}}
                ]
            if getattr(data, 'from_date', None):
                try:
                    from_dt = datetime.strptime(data.from_date, "%Y-%m-%d")
                    if "created_at" not in query: query["created_at"] = {}
                    query["created_at"]["$gte"] = from_dt
                except Exception:
                    pass
            if getattr(data, 'to_date', None):
                try:
                    to_date_str = data.to_date
                    if len(to_date_str) <= 10: to_date_str += ' 23:59:59'
                    to_dt = datetime.strptime(to_date_str, "%Y-%m-%d %H:%M:%S")
                    if "created_at" not in query: query["created_at"] = {}
                    query["created_at"]["$lte"] = to_dt
                except Exception:
                    pass

            limit = getattr(data, 'limit', 10) or 10
            offset = getattr(data, 'offset', 1) or 1
            skip = max(0, (offset - 1) * limit)

            cursor = STOCK_MOVEMENT_COLLECTION.find(
                query,
                {"_id": 0}
            ).sort([("created_at", -1), ("adjusted_date", -1), ("_id", -1)]).skip(skip).limit(limit)

            return await cursor.to_list(length=limit)

        except Exception as e:
            ic(f"Error in get_all: {e}")
            return []

    @staticmethod
    async def get_by_shop_id(
        data:GetStockMovAdjByShopIdSchema
    ):
        try:
            from datetime import datetime
            query = {
                "shop_id": data.shop_id
            }

            q_val = getattr(data, 'q', None) or getattr(data, 'query', None)
            if q_val and str(q_val).strip():
                q_str = str(q_val).strip()
                query["$or"] = [
                    {"ui_id": {"$regex": q_str, "$options": "i"}},
                    {"stock_movement_id": {"$regex": q_str, "$options": "i"}},
                    {"movement_type": {"$regex": q_str, "$options": "i"}},
                    {"description": {"$regex": q_str, "$options": "i"}}
                ]
            type_val = getattr(data, 'type', None)
            if type_val and str(type_val).strip() and str(type_val).strip().upper() != "ALL":
                type_key = str(type_val).strip().upper()
                exchange_pattern = (
                    "OFFLINE_SALES_EXCHANGE|ONLINE_SALES_EXCHANGE|"
                    "OFFLINE_EXCHANGE|ONLINE_EXCHANGE|"
                    "OFFLINE_EXCHANGE_RETURN|ONLINE_EXCHANGE_RETURN|"
                    "SALES_EXCHANGE|EXCHANGE"
                )
                broad_type_patterns = {
                    "SALES_EXCHANGE": exchange_pattern,
                    "EXCHANGE": exchange_pattern,
                    "SALES_RETURN": "SALES_RETURN|OFFLINE_SALES_RETURN|ONLINE_SALES_RETURN",
                }
                pattern = broad_type_patterns.get(type_key, re.escape(type_key))
                query["movement_type"] = {"$regex": f"^({pattern})$", "$options": "i"}
            if getattr(data, 'from_date', None):
                try:
                    from_dt = datetime.strptime(data.from_date, "%Y-%m-%d")
                    if "created_at" not in query: query["created_at"] = {}
                    query["created_at"]["$gte"] = from_dt
                except Exception:
                    pass
            if getattr(data, 'to_date', None):
                try:
                    to_date_str = data.to_date
                    if len(to_date_str) <= 10: to_date_str += ' 23:59:59'
                    to_dt = datetime.strptime(to_date_str, "%Y-%m-%d %H:%M:%S")
                    if "created_at" not in query: query["created_at"] = {}
                    query["created_at"]["$lte"] = to_dt
                except Exception:
                    pass

            limit = getattr(data, 'limit', 10) or 10
            offset = getattr(data, 'offset', 1) or 1
            if offset < 1:
                offset = 1
            skip = max(0, (offset - 1) * limit)
            include_meta = bool(getattr(data, "include_meta", False))

            cursor = STOCK_MOVEMENT_COLLECTION.find(
                query,
                {"_id": 0}
            ).sort([("created_at", -1), ("adjusted_date", -1), ("_id", -1)]).skip(skip).limit(limit)

            items = await cursor.to_list(length=limit)
            if include_meta:
                total_count = int(await STOCK_MOVEMENT_COLLECTION.count_documents(query))
                return {"movements": items, "total_count": total_count}
            return items

        except Exception as e:
            ic(f"Error in get_by_shop_id: {e}")
            return {"movements": [], "total_count": 0} if getattr(data, "include_meta", False) else []

    @staticmethod
    async def get_by_id(
        data:GetStockMovAdjByIdSchema
    ) -> Optional[dict]:
        try:
            query = {
                "shop_id": data.shop_id,
                "stock_movement_id": data.id,
            }

            return await STOCK_MOVEMENT_COLLECTION.find_one(
                query,
                {"_id": 0}
            )

        except Exception as e:
            ic(f"Error in get_by_id: {e}")
            return None

    @staticmethod
    async def get_by_product_id(
        data: GetStockMovAdjByProductIdSchema
    ) -> List[dict]:
        try:
            query = {
                "shop_id": data.shop_id,
                "products.product_id": data.product_id
            }
            cursor = STOCK_MOVEMENT_COLLECTION.find(
                query,
                {"_id": 0}
            ).sort([("created_at", -1), ("adjusted_date", -1), ("_id", -1)]).skip((data.offset - 1) * data.limit).limit(data.limit)
            return await cursor.to_list(length=None)
        except Exception as e:
            ic(f"Error in get_by_product_id: {e}")
            return []

    @staticmethod
    async def delete_stock_movement(stock_movement_ids: List[str], shop_id: str) -> bool:
        """Delete matching stock movement documents from Mongo Read DB scoped to shop_id."""
        try:
            candidates = list({str(mid).strip() for mid in (stock_movement_ids or []) if mid and str(mid).strip()})
            if not candidates:
                return False
            result = await STOCK_MOVEMENT_COLLECTION.delete_many({
                "shop_id": shop_id,
                "$or": [
                    {"stock_movement_id": {"$in": candidates}},
                    {"ui_id": {"$in": candidates}},
                    {"id": {"$in": candidates}},
                ],
            })
            return result.deleted_count > 0
        except Exception as e:
            ic(f"Error deleting stock movement from Read DB: {e}")
            return False
