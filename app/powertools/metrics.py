"""
AWS Lambda Powertools Metrics wrapper for CloudWatch EMF metrics.
"""
from aws_lambda_powertools import Metrics as PowertoolsMetrics
from aws_lambda_powertools.metrics import MetricUnit

# Initialize metrics
metrics = PowertoolsMetrics(
    namespace="SegurosAPI",
    service="seguros-api"
)
