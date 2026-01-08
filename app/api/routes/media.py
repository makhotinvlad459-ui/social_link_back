from fastapi import APIRouter, UploadFile, File, status
from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.errors import error_response
from app.models import User

from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.servises.media_service import MediaService

router = APIRouter(prefix="/media", tags=["media"])


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    responses={
        201: {
            "description": "Медиа успешно загружено",
            "content": {
                "application/json": {
                    "example": {'result': True, 'media_id': 1}
                }
            }
        },
        400: {
            "description": "Ошибка загрузки файла",
        }
    }
)
async def upload_media(
        file: UploadFile = File(...,description="Изображение для загрузки"),
        current_user: User = Depends(get_current_user),
        db: AsyncSession = Depends(get_db)
        ):
    """Загрузить медиа-файл"""

    try:
        media = await MediaService.upload_media(
            db=db,
            upload_file=file,
            user_id=current_user.id
        )
        return {
            "result": True,
            "media_id": media.id
        }
    except Exception as e:
        if hasattr(e,'status_code'):
            return error_response(
                error_type=e.__class__.__name__,
                error_message=str(e.detail)
            )

        return error_response(
            error_type="InternalError",
            error_message=str(e)
        )

__all__ = ["router"]