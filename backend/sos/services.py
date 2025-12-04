import logging

logger = logging.getLogger(__name__)


class SOSService:
    """
    Service class for handling SOS alert actions.
    
    In development/simulation mode, this logs the alert without
    actually contacting emergency services or external systems.
    """
    
    @staticmethod
    def handle_alert(sos_log):
        """
        Handle an SOS alert request.
        
        In simulation mode (development), this logs the alert details
        without making external calls.
        
        Args:
            sos_log: SOSLog instance containing alert details
            
        Returns:
            dict: Response indicating success and any relevant information
        """
        # Log the SOS request
        user_info = f"User: {sos_log.user.email}" if sos_log.user else "Anonymous user"
        logger.warning(
            f"SOS ALERT TRIGGERED - {user_info} - "
            f"Location: {sos_log.location} - "
            f"Contact Preferences: {sos_log.contact_preferences} - "
            f"Timestamp: {sos_log.timestamp}"
        )
        
        # In simulation mode, we just log and return success
        # In production, this would:
        # - Call emergency services if call_emergency is True
        # - Notify emergency contacts from notify_contacts list
        # - Share location if share_location is True
        
        response = {
            'status': 'success',
            'message': 'SOS alert processed (simulation mode)',
            'alert_id': str(sos_log.id),
            'actions_taken': []
        }
        
        # Simulate what actions would be taken
        if sos_log.contact_preferences.get('call_emergency'):
            response['actions_taken'].append('Emergency services would be contacted')
            logger.info(f"SOS Alert {sos_log.id}: Would call emergency services")
        
        if sos_log.contact_preferences.get('notify_contacts'):
            contacts = sos_log.contact_preferences.get('notify_contacts', [])
            if contacts:
                response['actions_taken'].append(
                    f'Would notify {len(contacts)} emergency contact(s)'
                )
                logger.info(
                    f"SOS Alert {sos_log.id}: Would notify {len(contacts)} contacts"
                )
        
        if sos_log.contact_preferences.get('share_location'):
            response['actions_taken'].append('Location would be shared')
            logger.info(
                f"SOS Alert {sos_log.id}: Would share location "
                f"{sos_log.location}"
            )
        
        return response
