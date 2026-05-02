import logging
import os
from config.settings import LOG_LEVEL, LOG_FILE

class Logger:
    """Centralized logging module for the CO2 Monitor application."""
    
    def __init__(self, name=__name__):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, LOG_LEVEL))
        
        # Create logs directory if it doesn't exist
        log_dir = os.path.dirname(LOG_FILE)
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # File handler
        fh = logging.FileHandler(LOG_FILE)
        fh.setLevel(getattr(logging, LOG_LEVEL))
        
        # Console handler
        ch = logging.StreamHandler()
        ch.setLevel(getattr(logging, LOG_LEVEL))
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        fh.setFormatter(formatter)
        ch.setFormatter(formatter)
        
        # Add handlers
        if not self.logger.handlers:
            self.logger.addHandler(fh)
            self.logger.addHandler(ch)
    
    def debug(self, msg):
        self.logger.debug(msg)
    
    def info(self, msg):
        self.logger.info(msg)
    
    def warning(self, msg):
        self.logger.warning(msg)
    
    def error(self, msg):
        self.logger.error(msg)
    
    def log(self, level, msg):
        getattr(self.logger, level.lower())(msg)
