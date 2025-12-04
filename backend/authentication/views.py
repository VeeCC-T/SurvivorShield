"""
Authentication views for signup, login, and token management.
"""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema, OpenApiResponse

from .serializers import SignupSerializer, LoginSerializer


def get_tokens_for_user(user):
    """
    Generate JWT access and refresh tokens for a user.
    
    Args:
        user: User instance
        
    Returns:
        dict: Dictionary containing 'access' and 'refresh' tokens
    """
    refresh = RefreshToken.for_user(user)
    return {
        'access': str(refresh.access_token),
        'refresh': str(refresh),
    }


@extend_schema(
    request=SignupSerializer,
    responses={
        201: OpenApiResponse(
            description="User created successfully with JWT tokens",
            response={
                'type': 'object',
                'properties': {
                    'id': {'type': 'string', 'format': 'uuid'},
                    'email': {'type': 'string', 'format': 'email'},
                    'access': {'type': 'string', 'description': 'JWT access token'},
                    'refresh': {'type': 'string', 'description': 'JWT refresh token'},
                }
            }
        ),
        400: OpenApiResponse(description="Validation errors")
    },
    tags=['Authentication'],
    summary="User signup",
    description="Register a new user account with email and password. Returns JWT tokens on success."
)
@api_view(['POST'])
@permission_classes([AllowAny])
def signup(request):
    """
    Register a new user.
    
    Validates email and password, creates user with hashed password,
    and returns JWT access and refresh tokens.
    
    Requirements: 2.1, 2.2, 2.3, 2.4
    """
    serializer = SignupSerializer(data=request.data)
    
    if serializer.is_valid():
        user = serializer.save()
        tokens = get_tokens_for_user(user)
        
        return Response({
            'id': str(user.id),
            'email': user.email,
            'access': tokens['access'],
            'refresh': tokens['refresh']
        }, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@extend_schema(
    request=LoginSerializer,
    responses={
        200: OpenApiResponse(
            description="Login successful with JWT tokens",
            response={
                'type': 'object',
                'properties': {
                    'id': {'type': 'string', 'format': 'uuid'},
                    'email': {'type': 'string', 'format': 'email'},
                    'access': {'type': 'string', 'description': 'JWT access token'},
                    'refresh': {'type': 'string', 'description': 'JWT refresh token'},
                }
            }
        ),
        400: OpenApiResponse(description="Invalid credentials")
    },
    tags=['Authentication'],
    summary="User login",
    description="Authenticate with email and password. Returns JWT tokens on success."
)
@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """
    Authenticate user and return JWT tokens.
    
    Validates credentials and returns access and refresh tokens if valid.
    
    Requirements: 2.5
    """
    serializer = LoginSerializer(data=request.data, context={'request': request})
    
    if serializer.is_valid():
        user = serializer.validated_data['user']
        tokens = get_tokens_for_user(user)
        
        return Response({
            'id': str(user.id),
            'email': user.email,
            'access': tokens['access'],
            'refresh': tokens['refresh']
        }, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
