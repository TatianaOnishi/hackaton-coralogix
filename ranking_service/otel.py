import os
import logging
from flask import request, g
from utils import generate_fake_ip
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
from opentelemetry.sdk.trace.export import BatchSpanProcessor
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

otel_exporter_endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")
if not otel_exporter_endpoint:
    logger.error("OTEL_EXPORTER_OTLP_ENDPOINT environment variable not set.")
else:
    logger.info(f"OTEL Exporter Endpoint: {otel_exporter_endpoint}")

tracer_provider = TracerProvider(
    resource=Resource.create({
        SERVICE_NAME: service_name
    }),
)

otlp_trace_exporter = OTLPSpanExporter(endpoint=otel_exporter_endpoint)
tracer_provider.add_span_processor(BatchSpanProcessor(otlp_trace_exporter))
trace.set_tracer_provider(tracer_provider)

otlp_metric_exporter = OTLPMetricExporter(endpoint=otel_exporter_endpoint)
metric_reader = PeriodicExportingMetricReader(
    otlp_metric_exporter,
    export_interval_millis=5000
)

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

ranking_points_counter = meter.create_counter(
    "ranking_points_total",
    description="Total points accumulated in ranking"
)

failed_requests_counter = meter.create_counter(
    "failed_requests_total",
    description="Total failed requests"
)

external_calls_counter = meter.create_counter(
    "external_calls_total",
    description="Total external service calls"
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
    try:
        app.extensions['meter_provider'] = meter_provider
        app.extensions['tracer_provider'] = tracer_provider
        app.extensions['logger_provider'] = logger_provider

        FlaskInstrumentor().instrument_app(app)
        RequestsInstrumentor().instrument()
        
        @app.before_request
        def before_request():
            try:
                request_counter.add(1)
                fake_ip = generate_fake_ip()
                g.fake_ip = fake_ip

                span = trace.get_current_span()
                if span.is_recording():
                    span.set_attribute("http.client_ip", fake_ip)
                
                logger.info("Requisição recebida",
                            extra={
                                "http.method": request.method,
                                "http.route": request.path,
                                "http.host": request.host,
                                "ip": fake_ip
                            })
            except Exception as e:
                logger.error("Erro no before_request",
                            extra={"error": str(e)})
        
        @app.after_request
        def after_request(response):
            try:
                logger.info("Resposta enviada",
                          extra={
                              "http.status_code": response.status_code,
                              "http.method": request.method,
                              "http.route": request.path,
                              "ip": getattr(g, 'fake_ip', 'unknown')
                          })
                
                if response.status_code >= 400:
                    failed_requests_counter.add(1)
                    
            except Exception as e:
                logger.error("Error in after_request",
                           extra={"error": str(e)})
            return response
        
        logger.info("OpenTelemetry successfully configured for %s", service_name)
        return app
        
    except Exception as e:
        logger.error("Failed to configure OpenTelemetry: %s", str(e))
        raise