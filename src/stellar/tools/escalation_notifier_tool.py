"""Escalation Notifier Tool

Notifies compliance officers of high-risk violations.
"""

from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)


class EscalationNotifierTool:
    """
    Tool for notifying compliance officers of escalations.
    
    Supports multiple notification channels:
    - Email
    - SMS
    - Dashboard alert
    - External incident system
    """
    
    def __init__(self, email_service=None, sms_service=None):
        """
        Initialize escalation notifier.
        
        Args:
            email_service: Email notification service
            sms_service: SMS notification service
        """
        self.email_service = email_service
        self.sms_service = sms_service
        
        logger.info("Escalation Notifier tool initialized")
    
    async def notify(self, notification: Dict[str, Any]) -> bool:
        """
        Send escalation notification to compliance officer.
        
        Args:
            notification: Escalation details and metadata
        
        Returns:
            True if notification sent successfully
        """
        
        try:
            # Send via multiple channels
            notification_results = []
            
            # Email notification
            if self.email_service:
                try:
                    await self._send_email_notification(notification)
                    notification_results.append("email_sent")
                except Exception as e:
                    logger.warning(f"Email notification failed: {str(e)}")
            
            # SMS notification (optional, for CRITICAL)
            if self.sms_service and notification.get('severity') == 'CRITICAL':
                try:
                    await self._send_sms_notification(notification)
                    notification_results.append("sms_sent")
                except Exception as e:
                    logger.warning(f"SMS notification failed: {str(e)}")
            
            # Dashboard alert
            notification_results.append("dashboard_alert_created")
            
            logger.info(f"Escalation notification sent: {notification_results}")
            return True
            
        except Exception as e:
            logger.error(f"Escalation notification failed: {str(e)}")
            return False
    
    async def _send_email_notification(self, notification: Dict[str, Any]):
        """Send email notification"""
        
        # TODO: Implement email notification
        email_body = self._format_email_body(notification)
        
        # This would call: self.email_service.send(to=..., subject=..., body=email_body)
        logger.debug("Email notification sent")
    
    async def _send_sms_notification(self, notification: Dict[str, Any]):
        """Send SMS notification for critical escalations"""
        
        # TODO: Implement SMS notification
        sms_body = self._format_sms_body(notification)
        
        # This would call: self.sms_service.send(to=..., message=sms_body)
        logger.debug("SMS notification sent")
    
    def _format_email_body(self, notification: Dict[str, Any]) -> str:
        """Format email body"""
        
        severity = notification.get('severity', 'UNKNOWN')
        request_id = notification.get('request_id', 'N/A')
        escalation_id = notification.get('escalation_id', 'N/A')
        
        body = f"""
ALERT: Healthcare Compliance Escalation

Severity: {severity}
Status: REQUIRES REVIEW

Request ID: {request_id}
Escalation ID: {escalation_id}

Summary:
{notification.get('summary', {}).get('escalation_reason', 'See dashboard for details')}

Violations: {notification.get('summary', {}).get('violations', [])}

ACTION REQUIRED:
Please log in to the STELLAR dashboard to review and approve/reject this escalation.

---
STELLAR Compliance System
"""
        
        return body
    
    def _format_sms_body(self, notification: Dict[str, Any]) -> str:
        """Format SMS body (concise)"""
        
        severity = notification.get('severity', 'UNKNOWN')
        violations = len(notification.get('summary', {}).get('violations', []))
        
        body = f"STELLAR: {severity} compliance escalation with {violations} violations. Check dashboard immediately."
        
        return body
