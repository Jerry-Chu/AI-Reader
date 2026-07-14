"""设置管理 API 路由"""
from fastapi import APIRouter
from app.config import load_settings, save_settings
from app.models import SettingsUpdate

router = APIRouter(prefix="/api/settings", tags=["设置"])


@router.get("")
async def get_settings():
    """获取所有设置"""
    return load_settings()


@router.post("")
async def update_settings(data: SettingsUpdate):
    """更新设置"""
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}
    result = save_settings(update_data)
    return result
