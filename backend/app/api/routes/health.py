from fastapi import APIRouter
from app.database.neo4j_client import neo4j_db
from app.core.config import settings
import httpx

router = APIRouter()

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    health_status = {
        "status": "healthy",
        "services": {}
    }
    
    # Check Neo4j connection
    try:
        neo4j_db.execute_query("RETURN 1")
        health_status["services"]["neo4j"] = "healthy"
    except Exception as e:
        health_status["services"]["neo4j"] = f"unhealthy: {str(e)}"
        health_status["status"] = "degraded"
    
    # Check Ollama connection
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{settings.OLLAMA_BASE_URL}/api/tags")
            if response.status_code == 200:
                health_status["services"]["ollama"] = "healthy"
            else:
                health_status["services"]["ollama"] = f"unhealthy: HTTP {response.status_code}"
                health_status["status"] = "degraded"
    except Exception as e:
        health_status["services"]["ollama"] = f"unhealthy: {str(e)}"
        health_status["status"] = "degraded"
    
    return health_status