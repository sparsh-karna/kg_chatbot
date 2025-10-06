from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
from app.core.config import settings
from app.services.knowledge_graph import kg_service
from typing import List, Dict, Any
import logging
import uuid
import json

logger = logging.getLogger(__name__)

class LLMService:
    def __init__(self):
        self.llm = None
        self.initialize_llm()
    
    def initialize_llm(self):
        """Initialize the Google Gemini LLM"""
        try:
            if not settings.GOOGLE_API_KEY:
                raise ValueError("GOOGLE_API_KEY is required for Gemini integration")
            
            self.llm = ChatGoogleGenerativeAI(
                model=settings.GEMINI_MODEL,
                google_api_key=settings.GOOGLE_API_KEY,
                temperature=0.7
            )
            logger.info(f"Initialized Gemini with model: {settings.GEMINI_MODEL}")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini: {e}")
            # Fallback to a mock LLM for testing
            self.llm = None
    
    async def extract_entities_from_text(self, text: str) -> List[Dict[str, str]]:
        """Extract entities from text using the LLM"""
        if not self.llm:
            return []
        
        prompt_text = f"""Extract entities from the following text. Return ONLY a valid JSON array with 'name' and 'type' fields.
Entity types can be: PERSON, PLACE, ORGANIZATION, EVENT, PREFERENCE, SKILL, INTEREST, etc.

Text: {text}

Return only valid JSON like this example:
[{{"name": "John", "type": "PERSON"}}, {{"name": "Google", "type": "ORGANIZATION"}}]

JSON:"""
        
        try:
            messages = [HumanMessage(content=prompt_text)]
            response = await self.llm.ainvoke(messages)
            
            # Clean the response to extract just the JSON
            content = response.content.strip()
            
            # Try to find JSON array in the response
            start_idx = content.find('[')
            end_idx = content.rfind(']') + 1
            
            if start_idx != -1 and end_idx != 0:
                json_str = content[start_idx:end_idx]
                entities = json.loads(json_str)
                return entities if isinstance(entities, list) else []
            else:
                logger.warning(f"No JSON array found in response: {content}")
                return []
                
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON from entity extraction: {e}")
            logger.error(f"Raw response: {response.content if 'response' in locals() else 'No response'}")
            return []
        except Exception as e:
            logger.error(f"Failed to extract entities: {e}")
            return []
    
    async def generate_response(self, user_message: str, context: List[Dict] = None) -> str:
        """Generate a response using context from the knowledge graph"""
        if not self.llm:
            return "I'm sorry, but the AI service is currently unavailable."
        
        # Format context for the prompt
        context_str = ""
        if context:
            context_items = []
            for item in context:
                if item.get('type') == 'person_entity':
                    node1 = item.get('node1', {})
                    node2 = item.get('node2', {})
                    rel = item.get('relationship', {})
                    rel_type = rel.get('type', 'related to') if rel else 'related to'
                    context_items.append(f"- {node1.get('name', 'User')} is {rel_type} {node2.get('name', 'unknown')}")
                elif item.get('type') == 'memory_entity':
                    memory = item.get('node1', {})
                    entity = item.get('node2', {})
                    context_items.append(f"- Memory: {memory.get('content', '')} (mentions {entity.get('name', '')})")
            
            if context_items:
                context_str = f"\nRelevant context about the user:\n" + "\n".join(context_items)
        
        prompt = ChatPromptTemplate.from_template("""
        You are a helpful personal assistant with access to a knowledge graph about the user.
        Use the provided context to give personalized and relevant responses.
        
        {context}
        
        User: {user_message}
        
        Assistant: """)
        
        try:
            messages = [
                SystemMessage(content="You are a helpful personal assistant with access to a knowledge graph about the user. Use the provided context to give personalized and relevant responses."),
                HumanMessage(content=f"{context_str}\n\nUser: {user_message}")
            ]
            response = await self.llm.ainvoke(messages)
            return response.content.strip()
        except Exception as e:
            logger.error(f"Failed to generate response: {e}")
            return "I apologize, but I'm having trouble processing your request right now."

# Global service instance
llm_service = LLMService()