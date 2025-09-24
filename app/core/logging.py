from loguru import logger
import sys
logger.remove()
logger.add(sys.stderr, level='INFO', backtrace=True, diagnose=True,
           format='<green>{time}</green> <level>{level: <8}</level> <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>')
