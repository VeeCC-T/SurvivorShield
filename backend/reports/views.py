"""
Views for Report endpoints.
"""
from rest_framework import viewsets, status
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes
from .models import Report
from .serializers import ReportSerializer
from .permissions import IsAdminOrCreateOnly


class ReportViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Report model.
    
    Endpoints:
    - POST /api/reports/ - Create a report (anonymous or authenticated)
    - GET /api/reports/ - List all reports (admin only)
    - GET /api/reports/{id}/ - Retrieve a specific report (admin only)
    
    Anonymous users can submit reports, but only admins can view them.
    """
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [IsAdminOrCreateOnly]
    
    def get_permissions(self):
        """
        Override to allow anonymous POST requests.
        """
        return [IsAdminOrCreateOnly()]
    
    @extend_schema(
        summary="Create a new report",
        description="Submit a new incident report. Can be submitted anonymously or by authenticated users.",
        request=ReportSerializer,
        responses={201: ReportSerializer},
    )
    def create(self, request, *args, **kwargs):
        """
        Create a new report.
        
        Accepts both anonymous and authenticated submissions.
        """
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)
    
    @extend_schema(
        summary="List all reports",
        description="Retrieve a list of all reports. Admin only.",
        responses={200: ReportSerializer(many=True)},
    )
    def list(self, request, *args, **kwargs):
        """
        List all reports.
        
        Admin only endpoint.
        """
        return super().list(request, *args, **kwargs)
    
    @extend_schema(
        summary="Retrieve a specific report",
        description="Get details of a specific report by ID. Admin only.",
        responses={200: ReportSerializer},
    )
    def retrieve(self, request, *args, **kwargs):
        """
        Retrieve a specific report.
        
        Admin only endpoint.
        """
        return super().retrieve(request, *args, **kwargs)
    
    # Disable update and delete methods
    def update(self, request, *args, **kwargs):
        """Update is not allowed for reports."""
        return Response(
            {"error": "Update operation is not allowed for reports."},
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )
    
    def partial_update(self, request, *args, **kwargs):
        """Partial update is not allowed for reports."""
        return Response(
            {"error": "Update operation is not allowed for reports."},
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )
    
    def destroy(self, request, *args, **kwargs):
        """Delete is not allowed for reports."""
        return Response(
            {"error": "Delete operation is not allowed for reports."},
            status=status.HTTP_405_METHOD_NOT_ALLOWED
        )
