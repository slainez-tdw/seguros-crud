"""
AWS Lambda Powertools Tracer wrapper for X-Ray tracing.
"""
from aws_lambda_powertools import Tracer as PowertoolsTracer

# Initialize tracer
tracer = PowertoolsTracer(
    service="seguros-api"
)
