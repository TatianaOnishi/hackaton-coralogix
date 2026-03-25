provider "coralogix" {
  api_key = "cxtp_" 
}

resource "coralogix_ingestion_token" "my_token" {
  name        = "docker-app-token"
  daily_quota = 1000000
}

resource "coralogix_alert" "error_alert" {
  name     = "Error Logs Alert"
  severity = "HIGH"
  
  filter {
    query = "severity:ERROR"
  }

  notifications {
    type        = "email"
    destination = "tatiana.matumoto@"
  }
}

resource "coralogix_parser_rule" "json_parser" {
  name        = "json_parser"
  description = "Parser para logs JSON"
  enabled     = true

  rule {
    type   = "json"
    field  = "message"
    target = "parsed_message"
  }
}
