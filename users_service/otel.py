# users_service
import os
import logging
from flask import request
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry._logs import set_logger_provider
from opentelemetry.sdk._logs import LoggerProvider, LoggingHandler
from opentelemetry.sdk._logs.export import BatchLogRecordProcessor
from opentelemetry.exporter.otlp.proto.grpc._log_exporter import OTLPLogExporter
from opentelemetry.instrumentation.flask import FlaskInstrumentor
from opentelemetry.instrumentation.requests import RequestsInstrumentor
from opentelemetry.sdk.resources import Resource, SERVICE_NAME
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry import trace, metrics
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

if not os.path.exists('.env'):
    logger.error(".env file not found. Please ensure it's present and configured correctly.")

service_name = os.getenv("SERVICE_NAME")
if not service_name:
    logger.error("SERVICE_NAME environment variable not set.")
else:
    logger.info(f"Service name: {service_name}")

otel_exporter_endpoint = os.getenv("OTEL_EXPORTER_ENDPOINT")
if not otel_exporter_endpoint:
    logger.error("OTEL_EXPORTER_ENDPOINT environment variable not set.")
else:
    logger.info(f"OTEL Exporter Endpoint: {otel_exporter_endpoint}")

# Configuração do Tracer
tracer_provider = TracerProvider(
    resource=Resource.create({
        SERVICE_NAME: service_name
    }),
)

otlp_exporter = OTLPSpanExporter(endpoint=otel_exporter_endpoint)
span_processor = SimpleSpanProcessor(otlp_exporter)
tracer_provider.add_span_processor(span_processor)
trace.set_tracer_provider(tracer_provider)

otlp_metric_exporter = OTLPMetricExporter(endpoint=otel_exporter_endpoint)
metric_reader = PeriodicExportingMetricReader(otlp_metric_exporter)

meter_provider = MeterProvider(
    metric_readers=[metric_reader],
    resource=Resource.create({
        SERVICE_NAME: service_name
    }),
)

metrics.set_meter_provider(meter_provider)

meter = meter_provider.get_meter(__name__)
request_counter = meter.create_counter(
    "flask_requests_total",
    description="Total number of requests handled by the Flask application",
)

logger_provider = LoggerProvider(
    resource=Resource.create({
        SERVICE_NAME: service_name
    }),
)

otlp_log_exporter = OTLPLogExporter(endpoint=otel_exporter_endpoint)
logger_provider.add_log_record_processor(
    BatchLogRecordProcessor(otlp_log_exporter)
)
set_logger_provider(logger_provider)

handler = LoggingHandler(logger_provider=logger_provider)
logging.getLogger().addHandler(handler)

def configure_otel(app):
    FlaskInstrumentor().instrument_app(app)
    RequestsInstrumentor().instrument()

    @app.before_request
    def before_request():
        try:
            request_counter.add(1)
            logger.info("Incoming request: %s %s", request.method, request.path)
        except Exception as e:
            logger.error("Error in before_request: %s", str(e))
    
    @app.after_request
    def after_request(response):
        try:
            logger.info("Response: %s %s - Status: %s", 
                      request.method, 
                      request.path, 
                      response.status_code)
        except Exception as e:
            logger.error("Error in after_request: %s", str(e))
        return response
    
    logger.info("OpenTelemetry configured successfully.")
    return app