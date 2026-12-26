import uuid
from pathlib import Path
from typing import Optional

from fastapi import UploadFile, HTTPException


# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Upload directory
UPLOAD_DIR = BASE_DIR / "uploads"

# Maximum file size: 10 MB
MAX_FILE_SIZE = 10 * 1024 * 1024

# Allowed file extensions
ALLOWED_EXTENSIONS = {".pdf"}


class FileHandler:

    def __init__(self):
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    # Validate uploaded file
    async def validate_file(self, file: UploadFile) -> None:

        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="Filename is required."
            )

        extension = Path(file.filename).suffix.lower()

        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are allowed."
            )

        if file.content_type != "application/pdf":
            raise HTTPException(
                status_code=400,
                detail="Invalid file content type."
            )

    # Generate unique filename
    def generate_filename(self, original_filename: str) -> str:

        extension = Path(original_filename).suffix.lower()

        unique_name = f"{uuid.uuid4().hex}{extension}"

        return unique_name

    # Save uploaded file
    async def save_file(self, file: UploadFile) -> dict:

        await self.validate_file(file)

        # Pylance ke liye: confirm karo ki filename None nahi hai
        original_filename = file.filename

        if not original_filename:
            raise HTTPException(
                status_code=400,
                detail="Filename is required."
            )

        filename = self.generate_filename(original_filename)

        file_path = UPLOAD_DIR / filename

        total_size = 0
        file_header = b""

        try:
            with file_path.open("xb") as destination:

                while True:
                    chunk = await file.read(1024 * 1024)

                    if not chunk:
                        break

                    if not file_header:
                        file_header = chunk[:5]

                    total_size += len(chunk)

                    if total_size > MAX_FILE_SIZE:
                        raise HTTPException(
                            status_code=413,
                            detail="File size exceeds 10 MB limit."
                        )

                    destination.write(chunk)

            # Check PDF signature
            if file_header != b"%PDF-":
                raise HTTPException(
                    status_code=400,
                    detail="Uploaded file is not a valid PDF."
                )

            return {
                "success": True,
                "filename": filename,
                "original_filename": original_filename,
                "file_path": str(file_path),
                "file_size": total_size,
                "message": "File uploaded successfully."
            }

        except Exception:
            if file_path.exists():
                file_path.unlink()
            raise

        finally:
            await file.close()

    # Delete uploaded file
    def delete_file(self, filename: str) -> bool:

        if not filename or Path(filename).name != filename:
            return False

        file_path = UPLOAD_DIR / filename

        if not file_path.exists() or not file_path.is_file():
            return False

        if file_path.suffix.lower() not in ALLOWED_EXTENSIONS:
            return False

        file_path.unlink()

        return True

    # Get file information
    def get_file_info(self, filename: str) -> Optional[dict]:

        if not filename or Path(filename).name != filename:
            return None

        file_path = UPLOAD_DIR / filename

        if not file_path.exists() or not file_path.is_file():
            return None

        return {
            "filename": filename,
            "file_size": file_path.stat().st_size,
            "extension": file_path.suffix.lower(),
            "file_path": str(file_path)
        }


# Create FileHandler object
file_handler = FileHandler()