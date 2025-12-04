"""
Utility functions for resource management.
"""
import math
from typing import Optional, List
from decimal import Decimal


def haversine_distance(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """
    Calculate the great circle distance between two points on Earth.
    
    Uses the Haversine formula to calculate the distance between two
    geographic coordinates in kilometers.
    
    Args:
        lat1: Latitude of first point in degrees
        lng1: Longitude of first point in degrees
        lat2: Latitude of second point in degrees
        lng2: Longitude of second point in degrees
    
    Returns:
        Distance in kilometers
    
    Formula:
        a = sin²(Δφ/2) + cos φ1 ⋅ cos φ2 ⋅ sin²(Δλ/2)
        c = 2 ⋅ atan2(√a, √(1−a))
        d = R ⋅ c
        
        where φ is latitude, λ is longitude, R is earth's radius (6371 km)
    """
    # Earth's radius in kilometers
    R = 6371.0
    
    # Convert decimal degrees to radians
    lat1_rad = math.radians(float(lat1))
    lng1_rad = math.radians(float(lng1))
    lat2_rad = math.radians(float(lat2))
    lng2_rad = math.radians(float(lng2))
    
    # Differences
    dlat = lat2_rad - lat1_rad
    dlng = lng2_rad - lng1_rad
    
    # Haversine formula
    a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlng / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    # Distance in kilometers
    distance = R * c
    
    return distance


def annotate_resources_with_distance(resources, user_lat: float, user_lng: float):
    """
    Annotate a list of resources with their distance from a given location.
    
    Args:
        resources: QuerySet or list of Resource objects
        user_lat: User's latitude
        user_lng: User's longitude
    
    Returns:
        List of resources with distance attribute added
    """
    annotated_resources = []
    
    for resource in resources:
        # Skip resources without coordinates
        if resource.lat is None or resource.lng is None:
            continue
        
        # Calculate distance
        distance = haversine_distance(user_lat, user_lng, resource.lat, resource.lng)
        
        # Add distance as an attribute
        resource.distance = distance
        annotated_resources.append(resource)
    
    return annotated_resources


def filter_resources_by_distance(resources, user_lat: float, user_lng: float, radius_km: float = 50.0):
    """
    Filter resources within a given radius and sort by distance.
    
    Args:
        resources: QuerySet or list of Resource objects
        user_lat: User's latitude
        user_lng: User's longitude
        radius_km: Maximum distance in kilometers (default: 50)
    
    Returns:
        List of resources within radius, sorted by distance (nearest first)
    """
    # Annotate with distance
    annotated = annotate_resources_with_distance(resources, user_lat, user_lng)
    
    # Filter by radius
    filtered = [r for r in annotated if r.distance <= radius_km]
    
    # Sort by distance (nearest first)
    filtered.sort(key=lambda r: r.distance)
    
    return filtered
