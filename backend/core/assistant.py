"""
Core Jarvis Assistant with Groq AI integration
"""
from typing import Dict, Any, Optional
from groq import Groq
from backend.config.settings import settings
from backend.core.intent_router import IntentRouter, IntentType
from backend.utils.logger import log


class JarvisAssistant:
    """Main assistant coordinating all services and AI interactions"""

    def __init__(self):
        """Initialize the assistant with Groq client and intent router"""
        self.groq_client = Groq(api_key=settings.groq_api_key)
        self.intent_router = IntentRouter()
        self.services = {}
        self.conversation_history = []

        log.info("Jarvis Assistant initialized")

    def register_service(self, service_type: IntentType, service):
        """
        Register a service handler

        Args:
            service_type: Type of intent this service handles
            service: Service instance
        """
        self.services[service_type] = service
        log.info(f"Registered service: {service_type.value}")

    async def process_query(
        self,
        query: str,
        user_id: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Process user query and generate response

        Args:
            query: User's natural language query
            user_id: Optional user identifier
            context: Optional additional context

        Returns:
            Response dictionary with result and metadata
        """
        try:
            log.info(f"Processing query: {query[:100]}...")

            # Classify intent
            intent = self.intent_router.classify_intent(query)

            # Extract parameters
            parameters = self.intent_router.extract_parameters(intent, query)

            # Route to appropriate service
            if intent.intent_type in self.services and intent.intent_type != IntentType.GENERAL:
                service = self.services[intent.intent_type]
                result = await service.execute(intent.action, parameters)

                # Generate natural language response using Groq
                response_text = await self._generate_response(query, intent, result)

                return {
                    "success": True,
                    "response": response_text,
                    "intent": intent.intent_type.value,
                    "action": intent.action,
                    "data": result,
                    "user_id": user_id
                }
            else:
                # Handle general conversation with Groq
                response_text = await self._chat_with_groq(query, user_id)

                return {
                    "success": True,
                    "response": response_text,
                    "intent": "general",
                    "action": "chat",
                    "data": None,
                    "user_id": user_id
                }

        except Exception as e:
            log.error(f"Error processing query: {str(e)}")
            return {
                "success": False,
                "response": f"I encountered an error: {str(e)}",
                "intent": "error",
                "action": "error",
                "data": {"error": str(e)},
                "user_id": user_id
            }

    async def _generate_response(
        self,
        query: str,
        intent,
        result: Dict[str, Any]
    ) -> str:
        """
        Generate natural language response using Groq

        Args:
            query: Original user query
            intent: Classified intent
            result: Result from service execution

        Returns:
            Natural language response
        """
        # Create context for Groq
        system_prompt = f"""You are Jarvis, a helpful personal assistant.
The user asked: "{query}"
You performed the action: {intent.action}
The result was: {result}

Generate a natural, conversational response that confirms the action and provides relevant information.
Be concise and friendly."""

        try:
            completion = self.groq_client.chat.completions.create(
                model=settings.groq_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": query}
                ],
                temperature=settings.groq_temperature,
                max_tokens=settings.groq_max_tokens
            )

            response = completion.choices[0].message.content
            log.debug(f"Generated response: {response}")
            return response

        except Exception as e:
            log.error(f"Error generating response with Groq: {str(e)}")
            # Fallback to simple response
            return self._generate_fallback_response(intent, result)

    async def _chat_with_groq(self, query: str, user_id: Optional[str] = None) -> str:
        """
        Handle general conversation using Groq

        Args:
            query: User's message
            user_id: Optional user identifier

        Returns:
            AI-generated response
        """
        # Build conversation history
        messages = [
            {
                "role": "system",
                "content": """You are Jarvis, a helpful and friendly personal AI assistant.
You help users with their computer tasks, answer questions, and have natural conversations.
Be concise, friendly, and helpful. If asked about capabilities, mention you can help with:
- Opening websites and searching the web
- Managing calendar and tasks
- Opening VS Code and projects
- Checking and sending emails
- Finding files
- System information (time, battery, etc.)"""
            }
        ]

        # Add conversation history (last 5 messages)
        if user_id:
            user_history = [msg for msg in self.conversation_history if msg.get('user_id') == user_id][-5:]
            messages.extend(user_history)

        # Add current query
        messages.append({"role": "user", "content": query})

        try:
            completion = self.groq_client.chat.completions.create(
                model=settings.groq_model,
                messages=messages,
                temperature=settings.groq_temperature,
                max_tokens=settings.groq_max_tokens
            )

            response = completion.choices[0].message.content

            # Store in conversation history
            if user_id:
                self.conversation_history.append({"role": "user", "content": query, "user_id": user_id})
                self.conversation_history.append({"role": "assistant", "content": response, "user_id": user_id})

                # Keep history manageable (last 50 messages)
                if len(self.conversation_history) > 50:
                    self.conversation_history = self.conversation_history[-50:]

            log.debug(f"Chat response: {response}")
            return response

        except Exception as e:
            log.error(f"Error in Groq chat: {str(e)}")
            return "I'm having trouble connecting to my AI brain right now. Please try again."

    def _generate_fallback_response(self, intent, result: Dict[str, Any]) -> str:
        """
        Generate a simple fallback response without Groq

        Args:
            intent: Classified intent
            result: Result from service

        Returns:
            Simple confirmation message
        """
        if result.get('success'):
            return f"Done! I've completed the {intent.action.replace('_', ' ')} action."
        else:
            return f"I tried to {intent.action.replace('_', ' ')}, but encountered an issue: {result.get('message', 'Unknown error')}"

    def clear_history(self, user_id: Optional[str] = None):
        """
        Clear conversation history

        Args:
            user_id: If provided, only clear history for this user
        """
        if user_id:
            self.conversation_history = [
                msg for msg in self.conversation_history
                if msg.get('user_id') != user_id
            ]
        else:
            self.conversation_history = []

        log.info(f"Cleared conversation history{' for user ' + user_id if user_id else ''}")
