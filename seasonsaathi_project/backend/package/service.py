import time
from decimal import Decimal

from typing import Dict
import boto3
from db import datastore
from fallback import fallback_explanation
from llm import generate_explanation
from logic import machine_advisor, score_decision
from observability import metrics, track_timing
from retry import retry_with_backoff
from risk_engine import confidence_from_neighbors, dataset
from ocr import extract_soil_data

class CircuitBreaker:
    def __init__(self, threshold: int = 5):
        self.threshold = threshold
        self.failures = 0
        self.open = False

    def record_success(self):
        self.failures = 0
        self.open = False

    def record_failure(self):
        self.failures += 1
        if self.failures >= self.threshold:
            self.open = True


circuit_breaker = CircuitBreaker()

# ── NEW: Decision Logger ─────────────────────────────────────────────────────

def log_decision(payload: Dict, result: Dict) -> None:
    """
    Logs every decision to SeasonSaathiDecisionLog DynamoDB table.

    Purpose:
      - ESG audit trail: every ACT/WAIT/AVOID logged with timestamp
      - Carbon credit pipeline: WAIT on chemical = avoided emission
      - Confidence trend: bedrock vs rule_fallback ratio over time
      - Future ML training data: village+crop+signal+outcome dataset

    Non-blocking: any failure is swallowed — never affects API response.
    Async-safe: called at end of analyze_request before return.
    """
    try:
        ddb = boto3.resource("dynamodb", region_name="eu-north-1")
        table = ddb.Table("SeasonSaathiDecisionLog")
        table.put_item(Item={
            "village_crop":       f"{payload.get('village', 'unknown')}#{payload.get('crop', 'unknown')}",
            "timestamp":          str(time.time()),
            "farmer_id":          payload.get("farmer_id", "anonymous"),
            "signal":             result["signal"],
            "risk_score":         Decimal(str(result["risk_score"])),
            "confidence":         result["confidence"],
            "explanation_source": result["explanation_source"],
            "soil_source":        result.get("soil_source", "unknown"),
            "question":           payload.get("question", ""),
            "irrigation":         payload.get("irrigation", "unknown"),
            "machinery":          payload.get("machinery", "unknown"),
        })
        print(f"✅ DecisionLog saved: {payload.get('village')} → {result['signal']} ({result['confidence']})")
    except Exception as e:
        # Never let logging break the main response
        print(f"⚠️ DecisionLog skipped (non-blocking): {str(e)}")


def analyze_request(payload: Dict) -> Dict:
    metrics.put_metric('TotalRequests', 1)
    request_id, duplicate = datastore.check_and_record_request(payload)
    risk_score, confidence, signal, reason, cause_chain, peers, peer_insight, options, plain_hi = score_decision(payload)
    machine_note = machine_advisor(payload, datastore.get_weather(payload.get('village')))

    soil = None
    soil_source = "unknown"
    # 1️⃣ Try OCR soil report
    if payload.get("soil_report_path"):
        try:
            print("OCR path:", payload["soil_report_path"])
            soil_result = extract_soil_data(payload["soil_report_path"])
            print("OCR result:", soil_result)
            soil = soil_result["soil_data"]["soil_type"]
            soil_source = "ocr"
            if soil_result["soil_data"].get("ph"):
                payload["soil_ph"] = soil_result["soil_data"]["ph"]
                payload["soil_nitrogen"] = soil_result["soil_data"].get("nitrogen")
                print(f"OCR enriched payload: ph={payload['soil_ph']}, N={payload['soil_nitrogen']}")
        except Exception as e:
            print("OCR skipped:", e)
            soil = None
            
    
    # 2️⃣ Try payload value
    if not soil:
        soil = payload.get("soil")
        soil_source = "payload"

    # 3️⃣ Try farmer history from DynamoDB
    if not soil and payload.get("farmer_id"):
        history = datastore.get_farmer_history(payload["farmer_id"])
        if history:
            soil = history.get("soil")
            soil_source = "history"

    # 4️⃣ Default fallback
    if not soil:
        soil = "unknown"


    input_farm = {
    "soil": soil,
    "crop": payload.get("crop"),
    "irrigation": payload.get("irrigation")
    }
    


    confidence = confidence_from_neighbors(input_farm,dataset)

    base = {
        'risk_score': risk_score,
        'confidence': confidence,
        'signal': signal,
        'cause_chain': cause_chain,
        'peers': peers,
        'peer_insight': peer_insight,
        'safe_options': options,
    }

    explanation_source = 'rule_fallback'
    plain_reason = reason
    plain_reason_hi = plain_hi

    if not circuit_breaker.open:
        try:
            with track_timing('BedrockLatencyMs', {'feature': 'soil_confidence_engine'}):
                llm_response = retry_with_backoff(lambda: generate_explanation(payload, {**base, 'risk_score': risk_score, 'confidence': confidence, 'signal': signal, 'peer_insight': peer_insight, 'cause_chain': cause_chain}))
            plain_reason = llm_response['plain_reason']
            plain_reason_hi = llm_response['plain_reason_hi']
            explanation_source = 'bedrock'
            circuit_breaker.record_success()
            metrics.put_metric('BedrockSuccess', 1)
            print("✅ BEDROCK SUCCESS:", plain_reason[:60])
        except Exception as e:
            print("❌ BEDROCK FAILED:", str(e))
            circuit_breaker.record_failure()
            metrics.put_metric('BedrockFallbackUsed', 1)

    if explanation_source == 'rule_fallback':
        response = fallback_explanation(payload, risk_score, confidence, signal, cause_chain, peers, peer_insight, options, plain_hi)
        plain_reason = response['plain_reason']
        plain_reason_hi = response['plain_reason_hi']
        explanation_source = response['explanation_source']

    result = {
        'request_id': request_id,
        'duplicate_request': duplicate,
        'confidence': confidence,
        'signal': signal,
        'risk_score': risk_score,
        'plain_reason': plain_reason,
        'plain_reason_hi': plain_reason_hi,
        'cause_chain': cause_chain,
        'peers': peers,
        'peer_insight': peer_insight,
        'safe_options': options,
        'explanation_source': explanation_source,
        'machine_advice': machine_note,
        'soil_source': soil_source,
        'resolved_soil': soil,
    }

    log_decision(payload, result)                                # ← NEW: last line before return

    return result
    
