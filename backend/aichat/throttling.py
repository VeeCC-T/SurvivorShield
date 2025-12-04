"""
Rate limiting for AI chat endpoints.

Implements a simple rate limiter using Django's cache framework.
"""
import time
from django.core.cache import cache
from rest_framework.throttling import BaseThrottle


class AIChatRateThrottle(BaseThrottle):
    """
    Rate limiter for AI chat endpoints.
    
    Limits users to 10 requests per minute.
    """
    
    rate = 10  # requests per minute
    duration = 60  # seconds
    
    def allow_request(self, request, view):
        """
        Check if the request should be allowed.
        
        Returns:
            True if request is allowed, False if rate limit exceeded
        """
        # Get user identifier
        if request.user and request.user.is_authenticated:
            ident = str(request.user.id)
        else:
            # For anonymous users, use IP address
            ident = self.get_ident(request)
        
        # Create cache key
        cache_key = f'aichat_throttle_{ident}'
        
        # Get current request count and timestamp
        data = cache.get(cache_key, {'count': 0, 'start_time': time.time()})
        
        current_time = time.time()
        elapsed = current_time - data['start_time']
        
        # Reset if duration has passed
        if elapsed > self.duration:
            data = {'count': 1, 'start_time': current_time}
            cache.set(cache_key, data, self.duration)
            return True
        
        # Check if under rate limit
        if data['count'] < self.rate:
            data['count'] += 1
            cache.set(cache_key, data, self.duration)
            return True
        
        # Rate limit exceeded
        return False
    
    def wait(self):
        """
        Return the time remaining until the rate limit resets.
        
        Returns:
            Seconds until rate limit resets
        """
        return self.duration
