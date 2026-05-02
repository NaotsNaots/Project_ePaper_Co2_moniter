#!/usr/bin/env python3
"""
ePaper CO2 Monitor - Main Entry Point
Real-time environmental monitoring system
"""

import sys
from src.environment_monitor import EnvironmentMonitor
from src.logger import Logger

logger = Logger(__name__)

def main():
    """Start the CO2 Monitor application."""
    logger.info('=' * 50)
    logger.info('ePaper CO2 Monitor Application Starting')
    logger.info('=' * 50)

    try:
        monitor = EnvironmentMonitor()
        monitor.run()
    except Exception as e:
        logger.error(f'Fatal error: {e}', exc_info=True)
        sys.exit(1)

if __name__ == '__main__':
    main()
