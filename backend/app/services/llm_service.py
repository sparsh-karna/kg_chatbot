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
        
        prompt = ChatPromptTemplate.from_template("""
        Extract entities from the following text. Return them as a JSON list with 'name' and 'type' fields.
        Entity types can be: PERSON, PLACE, ORGANIZATION, EVENT, PREFERENCE, SKILL, INTEREST, etc.
        
        Text: {text}
        
        Format your response as valid JSON only:
        [{"name": "entity_name", "type": "ENTITY_TYPE"}]
        """)
        
        try:
            messages = [HumanMessage(content=prompt.format_prompt(text=text).to_string())]
            response = await self.llm.ainvoke(messages)
            entities = json.loads(response.content.strip())
            return entities if isinstance(entities, list) else []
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
                if 'p' in item and 'e' in item:  # Person-Entity relationship
                    person = item['p']
                    entity = item['e']
                    rel = item.get('r', {})
                    context_items.append(f"- {person.get('name', 'User')} is related to {entity.get('name', 'unknown')} ({rel.get('type', 'general')})")
                elif 'm' in item:  # Memory
                    memory = item['m']
                    context_items.append(f"- Memory: {memory.get('content', '')}")
            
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