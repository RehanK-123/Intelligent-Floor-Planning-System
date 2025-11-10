# monitoring/metrics.py
from prometheus_client import Counter, start_http_server

REQUEST_COUNT = Counter('ifpms_request_count', 'Total HTTP requests handled (demo)')
ERROR_COUNT = Counter('ifpms_error_count', 'Total errors (demo)')

def start_metrics_server(port: int = 8000):
    start_http_server(port)
