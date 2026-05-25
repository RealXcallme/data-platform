"""统一日志工具"""
import logging


def get_logger(name='api'):
    return logging.getLogger(name)


api_logger = get_logger('api')
