from app.database.neo4j_client import neo4j_db
import logging

logger = logging.getLogger(__name__)

class KnowledgeGraphService:
    def __init__(self):
        self.db = neo4j_db
    
    async def initialize_schema(self):
        """Initialize the knowledge graph schema with constraints and indexes"""
        queries = [
            # Create constraints
            "CREATE CONSTRAINT person_name IF NOT EXISTS FOR (p:Person) REQUIRE p.name IS UNIQUE",
            "CREATE CONSTRAINT entity_id IF NOT EXISTS FOR (e:Entity) REQUIRE e.id IS UNIQUE",
            "CREATE CONSTRAINT memory_id IF NOT EXISTS FOR (m:Memory) REQUIRE m.id IS UNIQUE",
            
            # Create indexes
            "CREATE INDEX person_email IF NOT EXISTS FOR (p:Person) ON (p.email)",
            "CREATE INDEX entity_type IF NOT EXISTS FOR (e:Entity) ON (e.type)",
            "CREATE INDEX memory_timestamp IF NOT EXISTS FOR (m:Memory) ON (m.timestamp)",
        ]
        
        for query in queries:
            try:
                self.db.execute_write_query(query)
                logger.info(f"Executed schema query: {query}")
            except Exception as e:
                logger.warning(f"Schema query might already exist: {e}")
    
    async def add_person_info(self, name: str, properties: dict):
        """Add or update person information"""
        query = """
        MERGE (p:Person {name: $name})
        SET p += $properties
        SET p.updated_at = datetime()
        RETURN p
        """
        return self.db.execute_write_query(query, {"name": name, "properties": properties})
    
    async def add_relationship(self, person_name: str, entity_name: str, 
                             relationship_type: str, properties: dict = None):
        """Create a relationship between a person and an entity"""
        query = """
        MERGE (p:Person {name: $person_name})
        MERGE (e:Entity {name: $entity_name})
        CREATE (p)-[r:RELATES_TO {type: $relationship_type}]->(e)
        SET r += $properties
        SET r.created_at = datetime()
        RETURN p, r, e
        """
        return self.db.execute_write_query(query, {
            "person_name": person_name,
            "entity_name": entity_name,
            "relationship_type": relationship_type,
            "properties": properties or {}
        })
    
    async def add_memory(self, memory_id: str, content: str, entities: list, 
                        timestamp: str = None):
        """Store a conversation memory with extracted entities"""
        query = """
        CREATE (m:Memory {
            id: $memory_id,
            content: $content,
            timestamp: CASE WHEN $timestamp IS NULL 
                           THEN datetime() 
                           ELSE datetime($timestamp) END
        })
        WITH m
        UNWIND $entities as entity
        MERGE (e:Entity {name: entity.name, type: entity.type})
        CREATE (m)-[:MENTIONS]->(e)
        RETURN m
        """
        return self.db.execute_write_query(query, {
            "memory_id": memory_id,
            "content": content,
            "entities": entities,
            "timestamp": timestamp
        })
    
    async def get_context_for_query(self, query: str, limit: int = 10):
        """Retrieve relevant context from the knowledge graph"""
        # Simple keyword-based search for now
        # In production, you'd use embeddings or more sophisticated matching
        cypher_query = """
        MATCH (p:Person)-[r]->(e:Entity)
        WHERE toLower(p.name) CONTAINS toLower($query) 
           OR toLower(e.name) CONTAINS toLower($query)
           OR any(prop IN keys(p) WHERE toLower(toString(p[prop])) CONTAINS toLower($query))
           OR any(prop IN keys(e) WHERE toLower(toString(e[prop])) CONTAINS toLower($query))
        RETURN p as node1, r as relationship, e as node2, 'person_entity' as type
        LIMIT $limit
        
        UNION ALL
        
        MATCH (m:Memory)-[:MENTIONS]->(e:Entity)
        WHERE toLower(m.content) CONTAINS toLower($query)
           OR toLower(e.name) CONTAINS toLower($query)
        RETURN m as node1, null as relationship, e as node2, 'memory_entity' as type
        LIMIT $limit
        """
        return self.db.execute_query(cypher_query, {"query": query, "limit": limit})
    
    async def get_all_entities(self):
        """Get all entities in the knowledge graph"""
        query = """
        MATCH (n)
        RETURN labels(n) as labels, properties(n) as properties
        LIMIT 100
        """
        return self.db.execute_query(query)

# Global service instance
kg_service = KnowledgeGraphService()