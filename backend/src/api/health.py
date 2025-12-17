from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
import logging

from services.gemini_service import GeminiService
from services.qdrant_service import QdrantService
from services.neon_service import NeonService

router = APIRouter()
logger = logging.getLogger(__name__)

class HealthStatus(BaseModel):
    status: str
    version: str = "1.0.0"
    details: Optional[dict] = None

@router.get("/", response_model=HealthStatus)
async def health_check():
    """Comprehensive health check endpoint"""
    try:
        # Test basic connectivity to services
        details = {
            "gemini": "pending",
            "qdrant": "pending",
            "neon": "pending"
        }

        # Test Gemini service
        try:
            gemini_service = GeminiService()
            # Just test if we can instantiate the service (API key validation)
            details["gemini"] = "healthy"
        except Exception as e:
            logger.error(f"Gemini service health check failed: {str(e)}")
            details["gemini"] = f"unhealthy: {str(e)}"

        # Test Qdrant service
        try:
            qdrant_service = QdrantService()
            # Test basic connection by trying to list collections
            collections = qdrant_service.client.get_collections()
            details["qdrant"] = "healthy"
        except Exception as e:
            logger.error(f"Qdrant service health check failed: {str(e)}")
            details["qdrant"] = f"unhealthy: {str(e)}"

        # Test Neon service
        try:
            neon_service = NeonService()
            # Test basic connection by trying to ping
            await neon_service.test_connection()
            details["neon"] = "healthy"
        except Exception as e:
            logger.error(f"Neon service health check failed: {str(e)}")
            details["neon"] = f"unhealthy: {str(e)}"

        # Overall status based on individual services
        overall_status = "healthy"
        for service, status in details.items():
            if "unhealthy" in status:
                overall_status = "unhealthy"
                break

        return HealthStatus(
            status=overall_status,
            version="1.0.0",
            details=details
        )

    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return HealthStatus(
            status="unhealthy",
            details={"error": str(e)}
        )