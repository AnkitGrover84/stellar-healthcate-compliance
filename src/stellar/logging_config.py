"""Logging configuration for STELLAR compliance system"""

import logging
import json
from pythonjsonlogger import jsonlogger
from stellar.config import settings


def configure_logging():
    """Configure JSON-based structured logging with PII redaction support"""
    
    # Root logger
    logger = logging.getLogger()
    logger.setLevel(settings.log_level)
    
    # JSON formatter for structured logs
    json_formatter = jsonlogger.JsonFormatter(
        fmt='%(timestamp)s %(level)s %(name)s %(message)s',
        timestamp=True
    )
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(json_formatter)
    logger.addHandler(console_handler)
    
    # File handler (for audit logs)
    file_handler = logging.FileHandler('logs/stellar.log')
    file_handler.setFormatter(json_formatter)
    logger.addHandler(file_handler)
    
    return logger


def redact_pii(text: str) -> str:
    """
    Redact personally identifiable information from log messages.
    
    Patterns to redact:
    - Email addresses
    - Phone numbers
    - Patient IDs
    - Social security numbers
    """
    if not settings.pii_redaction_enabled:
        return text
    
    import re
    
    # Email
    text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '***EMAIL***', text)
    
    # Phone (US format)
    text = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '***PHONE***', text)
    
    # SSN
    text = re.sub(r'\b\d{3}-\d{2}-\d{4}\b', '***SSN***', text)
    
    # Patient IDs
    text = re.sub(r'patient_id["\']:\s*["\'][^"\']*["\']', 'patient_id: "***REDACTED***"', text)
    
    return text


class AuditLogger:
    """Special logger for immutable audit trail events"""
    
    def __init__(self):
        self.logger = logging.getLogger('stellar.audit')
    
    def log_event(self, event: dict):
        """Log compliance event with redaction and tamper detection"""
        
        # Redact PII if enabled
        if settings.pii_redaction_enabled:
            event_str = json.dumps(event)
            event_str = redact_pii(event_str)
            event = json.loads(event_str)
        
        # Add hash for tamper detection
        import hashlib
        event_hash = hashlib.sha256(json.dumps(event, sort_keys=True).encode()).hexdigest()
        event['data_hash'] = event_hash
        
        self.logger.info('Audit Event', extra={'event': event})
