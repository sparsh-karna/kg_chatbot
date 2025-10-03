from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.knowledge_graph import kg_service
from typing import List, Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

class PersonInfo(BaseModel):
    name: str
    properties: Dict[str, Any]

class Relationship(BaseModel):
    person_name: str
    entity_name: str
    relationship_type: str
    properties: Optional[Dict[str, Any]] = None

class EntityResponse(BaseModel):
    labels: List[str]
    properties: Dict[str, Any]

@router.post("/knowledge/person")
async def add_person_info(person: PersonInfo):
    """Add or update person information"""
    try:
        result = await kg_service.add_person_info(person.name, person.properties)
        return {"success": True, "result": result}
    except Exception as e:
        logger.error(f"Failed to add person info: {e}")
        raise HTTPException(status_code=500, detail="Failed to add person information")

@router.post("/knowledge/relationship")
async def add_relationship(relationship: Relationship):
    """Add a relationship between person and entity"""
    try:
        result = await kg_service.add_relationship(
            relationship.person_name,
            relationship.entity_name,
            relationship.relationship_type,
            relationship.properties
        )
        return {"success": True, "result": result}
    except Exception as e:
        logger.error(f"Failed to add relationship: {e}")
        raise HTTPException(status_code=500, detail="Failed to add relationship")

@router.get("/knowledge/entities", response_model=List[EntityResponse])
async def get_all_entities():
    """Get all entities in the knowledge graph"""
    try:
        result = await kg_service.get_all_entities()
        entities = []
        for record in result:
            entities.append(EntityResponse(
                labels=record.get("labels", []),
                properties=record.get("properties", {})
            ))
        return entities
    except Exception as e:
        logger.error(f"Failed to get entities: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve entities")

@router.get("/knowledge/search")
async def search_knowledge(query: str, limit: int = 10):
    """Search the knowledge graph"""
    try:
        result = await kg_service.get_context_for_query(query, limit)
        return {"results": result}
    except Exception as e:
        logger.error(f"Failed to search knowledge: {e}")
        raise HTTPException(status_code=500, detail="Failed to search knowledge graph")

@router.post("/knowledge/initialize")
async def initialize_knowledge_graph():
    """Initialize the knowledge graph schema"""
    try:
        await kg_service.initialize_schema()
        return {"success": True, "message": "Knowledge graph schema initialized"}
    except Exception as e:
        logger.error(f"Failed to initialize schema: {e}")
        raise HTTPException(status_code=500, detail="Failed to initialize knowledge graph")