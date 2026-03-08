import logging
import time
from contextlib import contextmanager
from typing import Dict

import boto3

from config import settings

logger = logging.getLogger('seasonsaathi')
logging.basicConfig(level=logging.INFO)


class Metrics:
    def __init__(self):
        self._cw = boto3.client('cloudwatch', region_name=settings.aws_region)

    def put_metric(self, name: str, value: float, unit: str = 'Count', dimensions: Dict[str, str] | None = None):
        if not settings.use_dynamodb and not settings.use_bedrock:
            return
        metric_data = {
            'MetricName': name,
            'Value': value,
            'Unit': unit,
            'Dimensions': [{'Name': k, 'Value': v} for k, v in (dimensions or {}).items()],
        }
        try:
            self._cw.put_metric_data(Namespace=settings.cloudwatch_namespace, MetricData=[metric_data])
        except Exception as exc:
            logger.warning('cloudwatch metric failed: %s', exc)


metrics = Metrics()


@contextmanager
def track_timing(metric_name: str, dimensions: Dict[str, str] | None = None):
    start = time.perf_counter()
    try:
        yield
    finally:
        elapsed_ms = (time.perf_counter() - start) * 1000
        metrics.put_metric(metric_name, elapsed_ms, unit='Milliseconds', dimensions=dimensions or {})
