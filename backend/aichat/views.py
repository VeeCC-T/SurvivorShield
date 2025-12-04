"""
Views for AI Chat endpoints.
"""
import logging
from datetime import datetime
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter

from .models import ChatSession
from .serializers import ChatMessageSerializer, ChatResponseSerializer
from .services import AIService
from .throttling import AIChatRateThrottle

logger = logging.getLogger(__name__)


@extend_schema(
    request=ChatMessageSerializer,
    responses={
        200: ChatResponseSerializer,
        400: {"description": "Invalid request"},
        429: {"description": "Rate limit exceeded"}
    },
    description="Send a message to the AI assistant and receive a trauma-informed response. "
                "Supports both anonymous and authenticated users. "
                "Rate limited to 10 requests per minute per user.",
    tags=["AI Chat"]
)
@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([AIChatRateThrottle])
def chat(request):
    """
    Handle AI chat requests.
    
    Accepts a message and optional session_id.
    Creates or updates ChatSession and returns AI response.
    """
    # Validate request data
    serializer = ChatMessageSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(
            {"error": serializer.errors},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    message = serializer.validated_data['message']
    session_id = serializer.validated_data.get('session_id')
    
    try:
        # Get or create chat session
        if session_id:
            try:
                chat_session = ChatSession.objects.get(id=session_id)
                # Verify ownership if user is authenticated
                if request.user.is_authenticated and chat_session.user != request.user:
                    return Response(
                        {"error": "You don't have permission to access this chat session"},
                        status=status.HTTP_403_FORBIDDEN
                    )
            except ChatSession.DoesNotExist:
                return Response(
                    {"error": "Chat session not found"},
                    status=status.HTTP_404_NOT_FOUND
                )
        else:
            # Create new session
            chat_session = ChatSession.objects.create(
                user=request.user if request.user.is_authenticated else None
            )
        
        # Get conversation history for context
        conversation_history = []
        for msg in chat_session.messages:
            if 'role' in msg and 'content' in msg:
                conversation_history.append({
                    'role': msg['role'],
                    'content': msg['content']
                })
        
        # Get AI response
        ai_service = AIService()
        try:
            ai_response = ai_service.get_response(message, conversation_history)
        except Exception as e:
            logger.error(f"Error getting AI response: {str(e)}")
            return Response(
                {"error": "Failed to get AI response. Please try again."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        
        # Store messages in session
        timestamp = datetime.now().isoformat()
        chat_session.messages.append({
            'role': 'user',
            'content': message,
            'timestamp': timestamp
        })
        chat_session.messages.append({
            'role': 'assistant',
            'content': ai_response,
            'timestamp': timestamp
        })
        chat_session.save()
        
        # Return response
        response_data = {
            'session_id': chat_session.id,
            'message': message,
            'response': ai_response,
            'timestamp': timestamp
        }
        
        return Response(response_data, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Unexpected error in chat endpoint: {str(e)}")
        return Response(
            {"error": "An unexpected error occurred"},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )
