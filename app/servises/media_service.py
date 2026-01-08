import os
import uuid
from pathlib import Path
from app.core.config import settings
from fastapi import UploadFile, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import Media


class MediaService:
    ALLOWED_EXTENSIONS = set(settings.ALLOWED_EXTENSIONS)
    MAX_SIZE = settings.MAX_UPLOAD_SIZE

    @staticmethod
    def _get_file_extension(filename: str):
        return Path(filename).suffix.lower()

    @staticmethod
    def _is_allowed_file(filename: str):
        ext = MediaService._get_file_extension(filename)
        return ext in MediaService.ALLOWED_EXTENSIONS

    @staticmethod
    def _generate_unique_filename(filename):
        ext = MediaService._get_file_extension(filename)
        unique_id = uuid.uuid4().hex
        return f"{unique_id}{ext}"

    @staticmethod
    async def save_upload_file(
            upload_file: UploadFile,
            user_id: int,

    ):
        if upload_file.size > MediaService.MAX_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f'Размер файлы превышает допустимый максимум -{MediaService.MAX_SIZE} bytes '
            )

        if not MediaService._is_allowed_file(upload_file.filename):
            raise HTTPException(
                status_code=400,
                detail=f"Тип файла не поддерживается. Разрешено {', '.join(MediaService.ALLOWED_EXTENSIONS)}"
            )
        original_filename = upload_file.filename
        unique_filename = MediaService._generate_unique_filename(original_filename)
        from datetime import datetime
        now =datetime.now()
        user_dir = Path(settings.UPLOAD_DIR) / str(user_id)
        year_dir = user_dir / str(now.year)
        month_dir = year_dir / f'{now.month:02d}'

        month_dir.mkdir(parents=True, exist_ok=True)

        filepath = month_dir / unique_filename

        with open(filepath, "wb") as f:
            while chunk := await upload_file.read(1024 * 1024):
                f.write(chunk)
        relative_path = str(filepath.relative_to(settings.upload_dir))
        return str(relative_path), unique_filename

    @staticmethod
    async def create_media_record(
            db: AsyncSession,
            *,
            filepath: str,
            filename: str,
            mime_type: str,
            size: int
    ) -> Media:
        """Создать запись о медиа в базе данных"""
        media = Media(
            filename=filename,
            filepath=filepath,
            mime_type=mime_type,
            size=size
        )

        db.add(media)
        await db.commit()
        await db.refresh(media)

        return media

    @staticmethod
    async def upload_media(
            db: AsyncSession,
            *,
            upload_file: UploadFile,
            user_id: int
    ):
        """Полный процесс загрузки медиа"""

        filepath, filename = await MediaService.save_upload_file(upload_file, user_id)


        media = await MediaService.create_media_record(
            db,
            filepath=filepath,
            filename=filename,
            mime_type=upload_file.content_type or "application/octet-stream",
            size=upload_file.size
        )

        return media

    @staticmethod
    def get_media_path(media) -> str:

        return str(Path(settings.upload_dir) / media.filepath)

    @staticmethod
    def get_media_url(media) -> str:
        return f"/media/{media.id}"
