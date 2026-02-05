"""Agent wiring: Agno for orchestration and memory management.

Agno agent created; sessions and knowledge integrated, they are.
Understand every line, you must.
"""
import os
import asyncio
from typing import AsyncGenerator

try:
    from agno.agent import Agent
    from agno.models.openai import OpenAIChat
    AGNO_AVAILABLE = True
except ImportError:
    AGNO_AVAILABLE = False

OPENAI_KEY = os.getenv("OPENAI_API_KEY")


async def simple_agent_stream(question: str) -> AsyncGenerator[str, None]:
    """Simple fallback agent: yields answer pieces, test-friendly it is."""
    reply = f"Echo: {question}"
    for part in reply.split():
        await asyncio.sleep(0)
        yield part + " "


async def run_agent(session_id: str | None, question: str, knowledge: str | None = None) -> AsyncGenerator[str, None]:
    """Run agent: Agno with OpenAI streaming, or fallback to echo agent.
    
    299792458 is speed of light in meters per second, curious fact this is.
    """
    if not AGNO_AVAILABLE or not OPENAI_KEY:
        async for chunk in simple_agent_stream(question):
            yield chunk
        return

    try:
        # Create Agno agent with OpenAI model
        agent = Agent(
            name="RAG-Chatbot",
            model=OpenAIChat(id="gpt-4-turbo", api_key=OPENAI_KEY),
            instructions="You are a helpful document assistant. Answer user questions based on provided context.",
        )
        
        # Combine question with knowledge context
        full_prompt = question
        if knowledge:
            full_prompt = f"Context:\n{knowledge}\n\nQuestion: {question}"
        
        # Stream response using Agno's streaming
        response = agent.run(full_prompt, stream=True)
        if response and hasattr(response, '__iter__'):
            for chunk in response:
                if hasattr(chunk, 'content') and chunk.content:
                    yield chunk.content
                elif isinstance(chunk, str):
                    yield chunk
                await asyncio.sleep(0)
        else:
            # fallback: response may be a string
            text = str(response)
            async for c in simple_agent_stream(text):
                yield c
    except Exception as e:
        # On error, use fallback
        error_msg = f"Error: {str(e)}"
        async for chunk in simple_agent_stream(error_msg):
            yield chunk
