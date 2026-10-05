from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from fastapi.responses import JSONResponse
import os
import uuid
from app.routers.auth import verify_token
from app.config import settings

router = APIRouter()

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

def allowed_file(filename: str) -> bool:
    """Check if file extension is allowed"""
    return any(filename.lower().endswith(ext) for ext in ALLOWED_EXTENSIONS)

def _configure_cloudinary():
    """Configure Cloudinary SDK with credentials from settings"""
    import cloudinary
    cloudinary.config(
        cloud_name=settings.cloudinary_cloud_name,
        api_key=settings.cloudinary_api_key,
        api_secret=settings.cloudinary_api_secret,
        secure=True
    )

@router.post("/image")
async def upload_image(
    file: UploadFile = File(...),
    current_user_id: str = Depends(verify_token)
):
    """Upload a product image to Cloudinary (or local filesystem as fallback)"""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")

    if not allowed_file(file.filename):
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    file_content = await file.read()
    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {MAX_FILE_SIZE // (1024 * 1024)}MB"
        )

    cloudinary_configured = (
        settings.cloudinary_cloud_name
        and settings.cloudinary_api_key
        and settings.cloudinary_api_secret
    )

    if cloudinary_configured:
        try:
            _configure_cloudinary()
            import cloudinary.uploader

            public_id = f"ecommerce/products/{uuid.uuid4().hex}"

            result = cloudinary.uploader.upload(
                file_content,
                public_id=public_id,
                resource_type="image",
                overwrite=True
            )

            file_url = result["secure_url"]
            print(f"[OK] Image uploaded to Cloudinary: {file_url}", flush=True)

            return JSONResponse(content={
                "message": "Image uploaded successfully",
                "file_url": file_url,
                "public_id": result["public_id"],
                "filename": file.filename,
                "size": len(file_content),
                "storage": "cloudinary"
            })
        except Exception as e:
            print(f"[ERROR] Cloudinary upload failed: {e}", flush=True)
            import traceback
            traceback.print_exc()
            raise HTTPException(status_code=500, detail=f"Cloudinary upload failed: {str(e)}")
    else:
        # Local filesystem fallback (development without Cloudinary)
        print("[WARN] Cloudinary not configured — using local storage fallback", flush=True)
        upload_dir = "uploads"
        os.makedirs(upload_dir, exist_ok=True)

        file_extension = os.path.splitext(file.filename)[1].lower()
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(upload_dir, unique_filename)

        with open(file_path, "wb") as buffer:
            buffer.write(file_content)

        file_url = f"/uploads/{unique_filename}"

        return JSONResponse(content={
            "message": "Image uploaded to local storage (Cloudinary not configured)",
            "file_url": file_url,
            "filename": unique_filename,
            "original_filename": file.filename,
            "size": len(file_content),
            "storage": "local"
        })

@router.get("/image/{filename}")
async def get_image(filename: str):
    """Serve locally stored images (Cloudinary images are served directly via URL)"""
    file_path = os.path.join("uploads", filename)

    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Image not found")

    from fastapi.responses import FileResponse
    return FileResponse(file_path)
