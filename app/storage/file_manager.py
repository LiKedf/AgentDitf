from __future__ import annotations

import hashlib
import os
import re
import uuid
import zipfile
from dataclasses import dataclass
from pathlib import Path

from fastapi import UploadFile

from app.parser.document_parser import TEXT_EXTENSIONS


class FileUploadError(ValueError):
    """Raised when an uploaded file is invalid."""


@dataclass(frozen=True, slots=True)
class SavedFile:
    original_name: str
    stored_name: str
    path: Path
    size: int
    sha256: str
    content_type: str | None


class FileManager:
    SUPPORTED_EXTENSIONS = {".pdf", ".docx", *TEXT_EXTENSIONS}
    DEFAULT_MAX_SIZE = 20 * 1024 * 1024
    CHUNK_SIZE = 1024 * 1024

    def __init__(self, upload_dir: str | Path, max_size: int = DEFAULT_MAX_SIZE):
        self.upload_dir = Path(upload_dir).resolve()
        self.max_size = max_size
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    async def save_upload(self, upload: UploadFile) -> SavedFile:
        original_name = self._safe_filename(upload.filename)
        extension = Path(original_name).suffix.lower()
        if extension not in self.SUPPORTED_EXTENSIONS:
            raise FileUploadError(
                "Unsupported file type; upload documents, source code, or text files"
            )

        stored_name = f"{Path(original_name).stem}_{uuid.uuid4().hex}{extension}"
        destination = (self.upload_dir / stored_name).resolve()
        if destination.parent != self.upload_dir:
            raise FileUploadError("Invalid upload filename")

        temporary = destination.with_suffix(destination.suffix + ".part")
        digest = hashlib.sha256()
        size = 0
        try:
            with temporary.open("wb") as target:
                while chunk := await upload.read(self.CHUNK_SIZE):
                    size += len(chunk)
                    if size > self.max_size:
                        raise FileUploadError(
                            f"File cannot exceed {self.max_size // (1024 * 1024)} MB"
                        )
                    digest.update(chunk)
                    target.write(chunk)
            if size == 0:
                raise FileUploadError("Empty files are not allowed")
            self._validate_signature(temporary, extension)
            os.replace(temporary, destination)
        except Exception:
            temporary.unlink(missing_ok=True)
            destination.unlink(missing_ok=True)
            raise
        finally:
            await upload.close()

        return SavedFile(
            original_name=original_name,
            stored_name=stored_name,
            path=destination,
            size=size,
            sha256=digest.hexdigest(),
            content_type=upload.content_type,
        )

    @staticmethod
    def _safe_filename(filename: str | None) -> str:
        if not filename:
            raise FileUploadError("Missing filename")
        name = Path(filename.replace("\\", "/")).name.strip()
        name = re.sub(r"[\x00-\x1f<>:\"/\\|?*]", "_", name)
        if not name or name in {".", ".."}:
            raise FileUploadError("Invalid upload filename")
        return name

    @staticmethod
    def _validate_signature(path: Path, extension: str) -> None:
        if extension == ".pdf":
            with path.open("rb") as source:
                if source.read(5) != b"%PDF-":
                    raise FileUploadError("The file is not a valid PDF")
            return
        if extension != ".docx":
            return
        try:
            with zipfile.ZipFile(path) as archive:
                names = set(archive.namelist())
                if "[Content_Types].xml" not in names or "word/document.xml" not in names:
                    raise FileUploadError("The file is not a valid DOCX")
        except zipfile.BadZipFile as exc:
            raise FileUploadError("The file is not a valid DOCX") from exc
