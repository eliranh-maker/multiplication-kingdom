"""
Tax Reports System - FastAPI Backend
Main server that integrates OCR, Classification, Extraction, and Validation
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Optional, Dict
import os
import shutil
from pathlib import Path
import json
from datetime import datetime

# Import our services
from ocr_service import OCRService
from document_classifier import DocumentClassifier
from data_extractor import DataExtractor
from validator_service import ReportValidator

# Configuration
UPLOAD_FOLDER = Path("./uploads")
PROCESSED_FOLDER = Path("./processed")
REPORTS_FOLDER = Path("./reports")

STATIC_FOLDER = Path("./static")

# Create folders if they don't exist
for folder in [UPLOAD_FOLDER, PROCESSED_FOLDER, REPORTS_FOLDER, STATIC_FOLDER]:
    folder.mkdir(exist_ok=True)

# Initialize FastAPI app
app = FastAPI(
    title="Tax Reports API",
    description="Backend for automated tax report generation",
    version="1.0.0"
)

# Add CORS middleware (allow Excel to call API)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify Excel's origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
ocr_service = OCRService(use_azure=False)  # Change to True for Azure
classifier = DocumentClassifier()
extractor = DataExtractor()

# Try to load trained model
try:
    classifier.load_model('models/doc_classifier_model.pkl')
except (FileNotFoundError, Exception):
    print("No trained model found. Using rule-based classification.")


# Pydantic models for API
class DocumentResponse(BaseModel):
    document_id: str
    filename: str
    ocr_status: str
    ocr_text: Optional[str] = None
    confidence: Optional[float] = None
    document_type: Optional[str] = None
    extracted_data: Optional[Dict] = None


class ReportCreateRequest(BaseModel):
    client_name: str
    client_id_number: str
    tax_year: int


class ReportValidateRequest(BaseModel):
    report_data: Dict
    previous_year_data: Optional[Dict] = None


# API Endpoints

@app.get("/")
async def root():
    """Redirect to Web UI"""
    return RedirectResponse(url="/static/index.html")


@app.get("/api/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Tax Reports API",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }


@app.post("/api/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    Upload a document (PDF or image)
    
    Returns:
        document_id, filename, upload_status
    """
    try:
        # Generate unique ID
        doc_id = f"doc_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}"
        
        # Save file
        file_path = UPLOAD_FOLDER / doc_id
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        return {
            "success": True,
            "document_id": doc_id,
            "filename": file.filename,
            "path": str(file_path),
            "size_bytes": os.path.getsize(file_path),
            "upload_time": datetime.now().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/ocr/process/{document_id}")
async def process_ocr(document_id: str, background_tasks: BackgroundTasks):
    """
    Process OCR on uploaded document
    
    Args:
        document_id: Document ID from upload
        
    Returns:
        OCR results
    """
    try:
        # Find document
        file_path = UPLOAD_FOLDER / document_id
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="Document not found")
        
        # Determine file type
        file_ext = file_path.suffix.lower()
        
        # Run OCR
        if file_ext == '.pdf':
            ocr_result = ocr_service.process_pdf(str(file_path))
        elif file_ext in ['.jpg', '.jpeg', '.png']:
            ocr_result = ocr_service.process_image(str(file_path))
        else:
            raise HTTPException(status_code=400, detail="Unsupported file type")
        
        if not ocr_result['success']:
            raise HTTPException(status_code=500, detail=ocr_result.get('error', 'OCR failed'))
        
        # Classify document
        classification = classifier.classify(ocr_result['text'])
        
        # Extract data based on type
        doc_type = classification['type']
        extracted_data = None
        
        if doc_type == 'שוק הון':
            extracted_data = extractor.extract_capital_market(ocr_result['text'])
        elif doc_type == 'שכר דירה':
            extracted_data = extractor.extract_rent(ocr_result['text'])
        elif doc_type == 'טופס 106':
            extracted_data = extractor.extract_form_106(ocr_result['text'])
        elif doc_type == 'הכנסות מחו"ל':
            extracted_data = extractor.extract_foreign_income(ocr_result['text'])
        elif doc_type == 'רווח והפסד עסקי':
            extracted_data = extractor.extract_business_pl(ocr_result['text'])
        
        # Save processed results
        result_file = PROCESSED_FOLDER / f"{document_id}.json"
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump({
                'document_id': document_id,
                'ocr_result': ocr_result,
                'classification': classification,
                'extracted_data': extracted_data,
                'processed_at': datetime.now().isoformat()
            }, f, ensure_ascii=False, indent=2)
        
        return {
            "success": True,
            "document_id": document_id,
            "ocr_confidence": ocr_result['confidence'],
            "ocr_text": ocr_result['text'][:500] + "..." if len(ocr_result['text']) > 500 else ocr_result['text'],
            "document_type": doc_type,
            "classification_confidence": classification['confidence'],
            "extracted_data": extracted_data,
            "processed_at": datetime.now().isoformat()
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/ocr/batch")
async def process_batch_ocr(document_ids: List[str]):
    """
    Process OCR on multiple documents
    
    Args:
        document_ids: List of document IDs
        
    Returns:
        Results for each document
    """
    results = []
    
    for doc_id in document_ids:
        try:
            result = await process_ocr(doc_id, BackgroundTasks())
            results.append(result)
        except Exception as e:
            results.append({
                "success": False,
                "document_id": doc_id,
                "error": str(e)
            })
    
    return {
        "total": len(document_ids),
        "successful": sum(1 for r in results if r.get('success', False)),
        "failed": sum(1 for r in results if not r.get('success', False)),
        "results": results
    }


@app.get("/api/documents/{document_id}")
async def get_document(document_id: str):
    """Get processed document data"""
    result_file = PROCESSED_FOLDER / f"{document_id}.json"
    
    if not result_file.exists():
        raise HTTPException(status_code=404, detail="Processed document not found")
    
    with open(result_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    return data


@app.post("/api/validate")
async def validate_report(request: ReportValidateRequest):
    """
    Validate a report and return alerts
    
    Args:
        report_data: Current year report
        previous_year_data: Previous year report (optional)
        
    Returns:
        Validation results and alerts
    """
    try:
        validator = ReportValidator(
            current_report=request.report_data,
            previous_report=request.previous_year_data
        )
        
        alerts = validator.run_all_checks()
        summary = validator.get_summary()
        
        return {
            "success": True,
            "summary": summary,
            "alerts": alerts,
            "validated_at": datetime.now().isoformat()
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/export/1301")
async def export_form_1301(report_data: Dict):
    """
    Generate filled Form 1301 PDF
    
    Args:
        report_data: Complete report data
        
    Returns:
        PDF file
    """
    try:
        # TODO: Implement PDF generation using ReportLab
        # This would fill in the Form 1301 template with the report data
        
        # For now, return placeholder
        return {
            "success": True,
            "message": "PDF generation not yet implemented",
            "report_data": report_data
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stats")
async def get_statistics():
    """Get system statistics"""
    uploads_count = len(list(UPLOAD_FOLDER.glob("*")))
    processed_count = len(list(PROCESSED_FOLDER.glob("*.json")))
    
    return {
        "uploads": uploads_count,
        "processed": processed_count,
        "success_rate": processed_count / uploads_count if uploads_count > 0 else 0,
        "storage": {
            "uploads_mb": sum(f.stat().st_size for f in UPLOAD_FOLDER.glob("*")) / 1024 / 1024,
            "processed_mb": sum(f.stat().st_size for f in PROCESSED_FOLDER.glob("*")) / 1024 / 1024
        }
    }


# Reclassify endpoint (manual type override)

@app.post("/api/reclassify/{document_id}")
async def reclassify_document(document_id: str, new_type: str = Query(...)):
    """
    Re-extract data from already-OCR'd document with manual type override.
    Used when automatic classification fails or has low confidence.
    """
    try:
        result_file = PROCESSED_FOLDER / f"{document_id}.json"
        if not result_file.exists():
            raise HTTPException(status_code=404, detail="Processed document not found")

        with open(result_file, 'r', encoding='utf-8') as f:
            saved = json.load(f)

        ocr_text = saved.get('ocr_result', {}).get('text', '')
        if not ocr_text:
            raise HTTPException(status_code=400, detail="No OCR text available for reclassification")

        # Re-extract with the new type
        extracted_data = None
        if new_type == 'שוק הון':
            extracted_data = extractor.extract_capital_market(ocr_text)
        elif new_type == 'שכר דירה':
            extracted_data = extractor.extract_rent(ocr_text)
        elif new_type == 'טופס 106':
            extracted_data = extractor.extract_form_106(ocr_text)
        elif new_type == 'הכנסות מחו"ל':
            extracted_data = extractor.extract_foreign_income(ocr_text)
        elif new_type == 'רווח והפסד עסקי':
            extracted_data = extractor.extract_business_pl(ocr_text)
        else:
            raise HTTPException(status_code=400, detail=f"Unknown document type: {new_type}")

        # Update saved results
        saved['classification'] = {'type': new_type, 'confidence': 1.0, 'manual': True}
        saved['extracted_data'] = extracted_data
        saved['reclassified_at'] = datetime.now().isoformat()

        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(saved, f, ensure_ascii=False, indent=2)

        return {
            "success": True,
            "document_id": document_id,
            "document_type": new_type,
            "classification_confidence": 1.0,
            "extracted_data": extracted_data,
            "manual_override": True
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Training endpoints (for ML model)

@app.post("/api/train/classifier")
async def train_classifier(training_data: List[Dict]):
    """
    Train document classifier
    
    Args:
        training_data: List of {text: str, label: str}
    """
    try:
        texts = [item['text'] for item in training_data]
        labels = [item['label'] for item in training_data]
        
        classifier.train(texts, labels)
        
        # Save model
        os.makedirs('models', exist_ok=True)
        classifier.save_model('models/doc_classifier_model.pkl')
        
        return {
            "success": True,
            "samples": len(texts),
            "message": "Classifier trained successfully"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================
# Folder Browser API
# ============================================================

@app.get("/api/browse-folders")
async def browse_folders(path: str = Query("", description="Directory path to list")):
    """
    List subdirectories and files in a given path.
    Used by the folder browser UI to navigate the file system.
    """
    # Default: show drive roots on Windows, or home on Linux
    if not path or path == "":
        # Windows: list available drives
        if os.name == 'nt':
            import string
            drives = []
            for letter in string.ascii_uppercase:
                drive_path = f"{letter}:\\"
                if os.path.exists(drive_path):
                    drives.append({
                        "name": f"{letter}:",
                        "path": drive_path,
                        "type": "drive"
                    })
            return {"current": "", "parent": "", "items": drives}
        else:
            path = os.path.expanduser("~")

    # Normalize the path
    target = os.path.normpath(path)

    if not os.path.exists(target):
        raise HTTPException(status_code=404, detail=f"Path not found: {target}")

    if not os.path.isdir(target):
        raise HTTPException(status_code=400, detail=f"Not a directory: {target}")

    # Get parent directory
    parent = os.path.dirname(target)
    if parent == target:
        parent = ""  # Root of drive

    items = []
    try:
        for entry in sorted(os.scandir(target), key=lambda e: (not e.is_dir(), e.name.lower())):
            try:
                if entry.name.startswith('.') or entry.name.startswith('$'):
                    continue  # Skip hidden/system
                if entry.is_dir(follow_symlinks=False):
                    # Count items inside
                    try:
                        sub_count = sum(1 for _ in os.scandir(entry.path))
                    except (PermissionError, OSError):
                        sub_count = 0
                    items.append({
                        "name": entry.name,
                        "path": entry.path,
                        "type": "folder",
                        "items_count": sub_count
                    })
                else:
                    # Files - only show count, not each file
                    pass
            except (PermissionError, OSError):
                continue
    except PermissionError:
        raise HTTPException(status_code=403, detail=f"Access denied: {target}")

    # Count files in current directory
    try:
        file_count = sum(1 for e in os.scandir(target) if e.is_file())
        pdf_count = sum(1 for e in os.scandir(target) if e.is_file() and e.name.lower().endswith('.pdf'))
        img_count = sum(1 for e in os.scandir(target) if e.is_file() and e.name.lower().endswith(('.jpg', '.jpeg', '.png', '.tiff', '.bmp')))
    except (PermissionError, OSError):
        file_count = pdf_count = img_count = 0

    return {
        "current": target,
        "parent": parent,
        "items": items,
        "file_count": file_count,
        "pdf_count": pdf_count,
        "img_count": img_count
    }


@app.get("/api/scan-folder")
async def scan_folder(path: str = Query(..., description="Directory path to scan recursively")):
    """
    Recursively scan a folder and all subfolders for PDF and image files.
    Returns file counts and a list of found files with basic info.
    """
    target = os.path.normpath(path)

    if not os.path.exists(target):
        raise HTTPException(status_code=404, detail=f"Path not found: {target}")

    if not os.path.isdir(target):
        raise HTTPException(status_code=400, detail=f"Not a directory: {target}")

    pdf_exts = {'.pdf'}
    img_exts = {'.jpg', '.jpeg', '.png', '.tiff', '.tif', '.bmp', '.gif'}
    all_exts = pdf_exts | img_exts

    files_found = []
    pdf_count = 0
    img_count = 0
    folders_scanned = 0
    errors = []

    try:
        for root, dirs, files in os.walk(target):
            # Skip hidden/system directories
            dirs[:] = [d for d in dirs if not d.startswith('.') and not d.startswith('$')]
            folders_scanned += 1

            for fname in files:
                ext = os.path.splitext(fname)[1].lower()
                if ext in all_exts:
                    fpath = os.path.join(root, fname)
                    rel_path = os.path.relpath(fpath, target)
                    try:
                        fsize = os.path.getsize(fpath)
                    except OSError:
                        fsize = 0

                    file_type = 'pdf' if ext in pdf_exts else 'image'
                    if file_type == 'pdf':
                        pdf_count += 1
                    else:
                        img_count += 1

                    files_found.append({
                        "name": fname,
                        "path": fpath,
                        "rel_path": rel_path,
                        "type": file_type,
                        "ext": ext,
                        "size": fsize,
                        "subfolder": os.path.relpath(root, target) if root != target else ""
                    })

    except PermissionError as e:
        errors.append(f"Access denied: {str(e)}")
    except OSError as e:
        errors.append(f"Error: {str(e)}")

    total_count = pdf_count + img_count

    return {
        "path": target,
        "total_files": total_count,
        "pdf_count": pdf_count,
        "img_count": img_count,
        "folders_scanned": folders_scanned,
        "files": files_found,
        "errors": errors
    }


# Mount static files (must be AFTER all API routes)
app.mount("/static", StaticFiles(directory="static"), name="static")


if __name__ == "__main__":
    import uvicorn
    
    print("""
    ===========================================================
              Tax Reports System - Backend Server
    ===========================================================
      Web UI:   http://localhost:8000
      API docs: http://localhost:8000/docs
      Health:   http://localhost:8000/api/health
    ===========================================================
    """)
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info"
    )
