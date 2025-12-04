"""
Views for Resource endpoints.
"""
from rest_framework import viewsets, status
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes
from .models import Resource
from .serializers import ResourceSerializer
from .permissions import IsAdminOrReadOnly
from .utils import filter_resources_by_distance, annotate_resources_with_distance


class ResourceViewSet(viewsets.ModelViewSet):
    """
    ViewSet for Resource model.
    
    Endpoints:
    - GET /api/resources/ - List resources with optional geo-filtering (public)
    - GET /api/resources/{id}/ - Retrieve a specific resource (public)
    - POST /api/resources/ - Create a resource (admin only)
    - PUT/PATCH /api/resources/{id}/ - Update a resource (admin only)
    - DELETE /api/resources/{id}/ - Delete a resource (admin only)
    
    Query Parameters:
    - lat: Latitude for geo-filtering
    - lng: Longitude for geo-filtering
    - radius: Radius in kilometers (default: 50)
    - category: Filter by category
    """
    queryset = Resource.objects.all()
    serializer_class = ResourceSerializer
    permission_classes = [IsAdminOrReadOnly]
    
    def get_permissions(self):
        """
        Override to allow public GET requests.
        """
        return [IsAdminOrReadOnly()]
    
    @extend_schema(
        summary="List resources",
        description="Retrieve a list of resources with optional geo-filtering and category filtering.",
        parameters=[
            OpenApiParameter(
                name='lat',
                type=OpenApiTypes.FLOAT,
                location=OpenApiParameter.QUERY,
                description='Latitude for geo-filtering',
                required=False,
            ),
            OpenApiParameter(
                name='lng',
                type=OpenApiTypes.FLOAT,
                location=OpenApiParameter.QUERY,
                description='Longitude for geo-filtering',
                required=False,
            ),
            OpenApiParameter(
                name='radius',
                type=OpenApiTypes.FLOAT,
                location=OpenApiParameter.QUERY,
                description='Radius in kilometers (default: 50)',
                required=False,
            ),
            OpenApiParameter(
                name='category',
                type=OpenApiTypes.STR,
                location=OpenApiParameter.QUERY,
                description='Filter by category',
                required=False,
            ),
        ],
        responses={200: ResourceSerializer(many=True)},
    )
    def list(self, request, *args, **kwargs):
        """
        List resources with optional filtering.
        
        Supports:
        - Geo-filtering by lat/lng with optional radius
        - Category filtering
        - Distance ordering when geo-filtering is applied
        """
        queryset = self.get_queryset()
        
        # Apply category filter if provided
        category = request.query_params.get('category')
        if category:
            queryset = queryset.filter(category=category)
        
        # Apply geo-filtering if lat and lng are provided
        lat = request.query_params.get('lat')
        lng = request.query_params.get('lng')
        
        if lat and lng:
            try:
                lat = float(lat)
                lng = float(lng)
                radius = float(request.query_params.get('radius', 50.0))
                
                # Validate lat/lng ranges
                if lat < -90 or lat > 90:
                    return Response(
                        {"error": "Latitude must be between -90 and 90 degrees."},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                if lng < -180 or lng > 180:
                    return Response(
                        {"error": "Longitude must be between -180 and 180 degrees."},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                if radius <= 0:
                    return Response(
                        {"error": "Radius must be greater than 0."},
                        status=status.HTTP_400_BAD_REQUEST
                    )
                
                # Filter by distance and sort
                resources = filter_resources_by_distance(queryset, lat, lng, radius)
                
                # Serialize and return
                serializer = self.get_serializer(resources, many=True)
                return Response(serializer.data)
                
            except ValueError:
                return Response(
                    {"error": "Invalid lat, lng, or radius value. Must be numeric."},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        # No geo-filtering, return all resources (with category filter if applied)
        # Apply pagination
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    @extend_schema(
        summary="Retrieve a specific resource",
        description="Get details of a specific resource by ID.",
        responses={200: ResourceSerializer},
    )
    def retrieve(self, request, *args, **kwargs):
        """
        Retrieve a specific resource.
        
        Public endpoint.
        """
        return super().retrieve(request, *args, **kwargs)
    
    @extend_schema(
        summary="Create a new resource",
        description="Create a new resource. Admin only.",
        request=ResourceSerializer,
        responses={201: ResourceSerializer},
    )
    def create(self, request, *args, **kwargs):
        """
        Create a new resource.
        
        Admin only endpoint.
        """
        return super().create(request, *args, **kwargs)
    
    @extend_schema(
        summary="Update a resource",
        description="Update a resource. Admin only.",
        request=ResourceSerializer,
        responses={200: ResourceSerializer},
    )
    def update(self, request, *args, **kwargs):
        """
        Update a resource.
        
        Admin only endpoint.
        """
        return super().update(request, *args, **kwargs)
    
    @extend_schema(
        summary="Partially update a resource",
        description="Partially update a resource. Admin only.",
        request=ResourceSerializer,
        responses={200: ResourceSerializer},
    )
    def partial_update(self, request, *args, **kwargs):
        """
        Partially update a resource.
        
        Admin only endpoint.
        """
        return super().partial_update(request, *args, **kwargs)
    
    @extend_schema(
        summary="Delete a resource",
        description="Delete a resource. Admin only.",
        responses={204: None},
    )
    def destroy(self, request, *args, **kwargs):
        """
        Delete a resource.
        
        Admin only endpoint.
        """
        return super().destroy(request, *args, **kwargs)
