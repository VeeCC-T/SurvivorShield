from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiExample

from .models import SOSLog
from .serializers import SOSSerializer
from .services import SOSService


@extend_schema(
    request=SOSSerializer,
    responses={
        201: {
            'type': 'object',
            'properties': {
                'status': {'type': 'string'},
                'message': {'type': 'string'},
                'alert_id': {'type': 'string'},
                'actions_taken': {
                    'type': 'array',
                    'items': {'type': 'string'}
                }
            }
        }
    },
    examples=[
        OpenApiExample(
            'SOS Alert Request',
            value={
                'contact_preferences': {
                    'call_emergency': True,
                    'notify_contacts': ['contact_id_1', 'contact_id_2'],
                    'share_location': True
                },
                'location': {
                    'lat': 37.7749,
                    'lng': -122.4194
                }
            },
            request_only=True
        ),
        OpenApiExample(
            'SOS Alert Response',
            value={
                'status': 'success',
                'message': 'SOS alert processed (simulation mode)',
                'alert_id': '123e4567-e89b-12d3-a456-426614174000',
                'actions_taken': [
                    'Emergency services would be contacted',
                    'Would notify 2 emergency contact(s)',
                    'Location would be shared'
                ]
            },
            response_only=True
        )
    ],
    description='Trigger an SOS alert. Accepts contact preferences and location data. '
                'In development mode, alerts are simulated and logged without '
                'contacting actual emergency services.'
)
@api_view(['POST'])
@permission_classes([AllowAny])
def sos_alert(request):
    """
    Handle SOS alert requests.
    
    Accepts contact preferences and location data, creates an SOSLog entry,
    and processes the alert through SOSService.
    
    This endpoint is accessible to both authenticated and anonymous users
    for emergency situations.
    """
    serializer = SOSSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Create SOSLog entry
    sos_log = serializer.save(
        user=request.user if request.user.is_authenticated else None
    )
    
    # Process the alert through SOSService
    response_data = SOSService.handle_alert(sos_log)
    
    return Response(response_data, status=status.HTTP_201_CREATED)
