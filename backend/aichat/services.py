"""
AI Chat Service for SurvivorShield.

Provides both mock and live AI chat modes with trauma-informed responses.
"""
import logging
from typing import Dict, List
from django.conf import settings

logger = logging.getLogger(__name__)


class AIService:
    """
    Service for handling AI chat interactions.
    
    Supports two modes:
    - mock: Returns predefined trauma-informed responses without external API calls
    - live: Integrates with OpenAI API for dynamic responses
    """
    
    TRAUMA_INFORMED_PROMPT = """You are a supportive AI assistant for survivors of trauma. Your responses should be:
- Empathetic and non-judgmental
- Focused on safety and empowerment
- Respectful of the user's autonomy
- Informative about available resources
- Never providing medical or legal advice
- Encouraging professional help when appropriate

Remember to validate the user's feelings and prioritize their safety and well-being."""

    MOCK_RESPONSES = {
        'help': """I'm here to support you. Here are some resources that might help:

• National Domestic Violence Hotline: 1-800-799-7233
• Crisis Text Line: Text HOME to 741741
• RAINN National Sexual Assault Hotline: 1-800-656-4673

You can also explore the Resources section of this app to find local support services. What specific kind of help are you looking for?""",
        
        'emergency': """If you're in immediate danger, please call 911 or your local emergency services right away.

For crisis support:
• National Suicide Prevention Lifeline: 988
• Crisis Text Line: Text HOME to 741741
• National Domestic Violence Hotline: 1-800-799-7233

Your safety is the top priority. Is there anything else I can help you with right now?""",
        
        'safe': """Creating a safety plan is an important step. A good safety plan includes:

1. Emergency contacts you can trust
2. Safe places you can go if needed
3. Important documents and items to have ready
4. Warning signs to watch for
5. Coping strategies that work for you

Would you like to use the Safety Plan feature to create or update your personalized plan?""",
        
        'default': """Thank you for sharing that with me. I want you to know that your feelings are valid, and you deserve support.

I'm here to listen and provide information about resources that might help. Remember:
• You are not alone
• What happened is not your fault
• Healing is possible, and it's okay to take it one step at a time

Is there something specific I can help you with today? I can provide information about resources, safety planning, or just be here to listen."""
    }

    def __init__(self, mode: str = None):
        """
        Initialize the AI service.
        
        Args:
            mode: 'mock' or 'live'. If None, uses settings.AI_MODE
        """
        self.mode = mode or settings.AI_MODE
        self.api_key = settings.OPENAI_API_KEY
        
        if self.mode == 'live' and not self.api_key:
            logger.warning("AI_MODE is 'live' but OPENAI_API_KEY is not set. Falling back to mock mode.")
            self.mode = 'mock'

    def get_response(self, message: str, conversation_history: List[Dict] = None) -> str:
        """
        Get AI response for a user message.
        
        Args:
            message: User's message
            conversation_history: Previous messages in format [{"role": "user/assistant", "content": "..."}]
        
        Returns:
            AI response string
        """
        if self.mode == 'mock':
            return self._get_mock_response(message)
        else:
            return self._get_live_response(message, conversation_history or [])

    def _get_mock_response(self, message: str) -> str:
        """
        Get predefined trauma-informed response based on message content.
        
        Args:
            message: User's message
        
        Returns:
            Mock response string
        """
        message_lower = message.lower()
        
        # Check for keywords and return appropriate response
        if 'help' in message_lower:
            return self.MOCK_RESPONSES['help']
        elif 'emergency' in message_lower or 'danger' in message_lower or 'crisis' in message_lower:
            return self.MOCK_RESPONSES['emergency']
        elif 'safe' in message_lower or 'safety' in message_lower or 'plan' in message_lower:
            return self.MOCK_RESPONSES['safe']
        else:
            return self.MOCK_RESPONSES['default']

    def _get_live_response(self, message: str, conversation_history: List[Dict]) -> str:
        """
        Get response from OpenAI API.
        
        Args:
            message: User's message
            conversation_history: Previous messages
        
        Returns:
            AI response string
        
        Raises:
            Exception: If API call fails or times out
        """
        try:
            import openai
            from openai import OpenAI
            
            client = OpenAI(
                api_key=self.api_key,
                timeout=10.0  # 10-second timeout as per requirements
            )
            
            # Build messages array with system prompt
            messages = [
                {"role": "system", "content": self.TRAUMA_INFORMED_PROMPT}
            ]
            
            # Add conversation history
            messages.extend(conversation_history)
            
            # Add current message
            messages.append({"role": "user", "content": message})
            
            # Call OpenAI API
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except ImportError:
            logger.error("OpenAI library not installed. Install with: pip install openai")
            raise Exception("OpenAI integration not available")
        except Exception as e:
            logger.error(f"Error calling OpenAI API: {str(e)}")
            raise Exception(f"Failed to get AI response: {str(e)}")
