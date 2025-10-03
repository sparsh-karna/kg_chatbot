from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from typing import Annotated, TypedDict, List
from app.services.llm_service import llm_service
from app.services.knowledge_graph import kg_service
import logging
import uuid

logger = logging.getLogger(__name__)

class ConversationState(TypedDict):
    messages: Annotated[List, add_messages]
    user_query: str
    context: List
    entities: List
    response: str
    memory_id: str

class ConversationAgent:
    def __init__(self):
        self.graph = self._create_graph()
    
    def _create_graph(self) -> StateGraph:
        """Create the conversation flow graph"""
        workflow = StateGraph(ConversationState)
        
        # Add nodes
        workflow.add_node("extract_context", self._extract_context)
        workflow.add_node("extract_entities", self._extract_entities)
        workflow.add_node("generate_response", self._generate_response)
        workflow.add_node("store_memory", self._store_memory)
        
        # Add edges
        workflow.set_entry_point("extract_context")
        workflow.add_edge("extract_context", "extract_entities")
        workflow.add_edge("extract_entities", "generate_response")
        workflow.add_edge("generate_response", "store_memory")
        workflow.add_edge("store_memory", END)
        
        return workflow.compile()
    
    async def _extract_context(self, state: ConversationState) -> ConversationState:
        """Extract relevant context from the knowledge graph"""
        try:
            context = await kg_service.get_context_for_query(state["user_query"])
            state["context"] = context
            logger.info(f"Extracted {len(context)} context items")
        except Exception as e:
            logger.error(f"Failed to extract context: {e}")
            state["context"] = []
        
        return state
    
    async def _extract_entities(self, state: ConversationState) -> ConversationState:
        """Extract entities from the user query"""
        try:
            entities = await llm_service.extract_entities_from_text(state["user_query"])
            state["entities"] = entities
            logger.info(f"Extracted {len(entities)} entities")
        except Exception as e:
            logger.error(f"Failed to extract entities: {e}")
            state["entities"] = []
        
        return state
    
    async def _generate_response(self, state: ConversationState) -> ConversationState:
        """Generate response using LLM with context"""
        try:
            response = await llm_service.generate_response(
                state["user_query"], 
                state["context"]
            )
            state["response"] = response
            logger.info("Generated response")
        except Exception as e:
            logger.error(f"Failed to generate response: {e}")
            state["response"] = "I apologize, but I'm having trouble processing your request."
        
        return state
    
    async def _store_memory(self, state: ConversationState) -> ConversationState:
        """Store the conversation in the knowledge graph"""
        try:
            memory_id = str(uuid.uuid4())
            state["memory_id"] = memory_id
            
            # Store the conversation memory
            await kg_service.add_memory(
                memory_id=memory_id,
                content=f"User: {state['user_query']}\nAssistant: {state['response']}",
                entities=state["entities"]
            )
            
            logger.info(f"Stored memory with ID: {memory_id}")
        except Exception as e:
            logger.error(f"Failed to store memory: {e}")
        
        return state
    
    async def process_message(self, user_message: str) -> dict:
        """Process a user message through the conversation flow"""
        initial_state = ConversationState(
            messages=[],
            user_query=user_message,
            context=[],
            entities=[],
            response="",
            memory_id=""
        )
        
        try:
            final_state = await self.graph.ainvoke(initial_state)
            return {
                "response": final_state["response"],
                "context": final_state["context"],
                "entities": final_state["entities"],
                "memory_id": final_state["memory_id"]
            }
        except Exception as e:
            logger.error(f"Failed to process message: {e}")
            return {
                "response": "I apologize, but I encountered an error processing your message.",
                "context": [],
                "entities": [],
                "memory_id": ""
            }

# Global agent instance
conversation_agent = ConversationAgent()