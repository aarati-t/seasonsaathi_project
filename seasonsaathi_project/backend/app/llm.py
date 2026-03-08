import boto3
import json
import logging
from botocore.exceptions import ClientError

AWS_REGION = "eu-north-1"
MODEL_ID = "eu.amazon.nova-lite-v1:0"

logger = logging.getLogger(__name__)

bedrock = boto3.client(
    service_name="bedrock-runtime",
    region_name=AWS_REGION
)

def build_prompt(payload, analysis):
    return f"""
SYSTEM RULES:
- NEVER prescribe farming actions. ONLY interpret risk.
- ALWAYS return valid JSON matching the schema below.
- Farmer keeps full decision power.
- Use cause → effect explanations farmers can verify.
- Return ONLY JSON. Do not use markdown or code fences.

OUTPUT JSON SCHEMA:
{{
 "confidence": "High | Medium | Low",
 "explanation": "short plain English explanation for farmer",
 "explanation_hi": "same explanation in Hindi",
 "reason_chain": ["cause1", "cause2"]
}}

FARM CONTEXT:
soil: {payload.get("soil", "unknown")}
crop: {payload.get("crop")}
irrigation: {payload.get("irrigation")}
village: {payload.get("village")}
question: {payload.get("question")}

AI ANALYSIS:
risk_score: {analysis["risk_score"]}
confidence: {analysis["confidence"]}
signal: {analysis["signal"]}
peer_insight: {analysis["peer_insight"]}
cause_chain: {analysis["cause_chain"]}

Explain why this farm shows this risk level. Be specific to the crop and season.
"""

def generate_explanation(payload, analysis):
    print("🔄 Calling Bedrock...")
    prompt = build_prompt(payload, analysis)

    body = json.dumps({
        "messages": [
            {
                "role": "user",
                "content": [{"text": prompt}]
            }
        ],
        "inferenceConfig": {
            "maxTokens": 400,
            "temperature": 0.3,
            "topP": 0.9
        }
    })

    try:
        response = bedrock.invoke_model(
            modelId=MODEL_ID,
            body=body,
            accept="application/json",
            contentType="application/json"
        )

        response_body = json.loads(response["body"].read())
        text = response_body["output"]["message"]["content"][0]["text"]
        text = text.replace("```json", "").replace("```", "").strip()

        try:
            data = json.loads(text)
            print("✅ Bedrock parsed:", data.get("explanation", "")[:60])
        except Exception:
            print("⚠️ Bedrock JSON parse failed, using raw text")
            data = {
                "explanation": text[:200],
                "explanation_hi": "",
                "confidence": analysis["confidence"],
                "reason_chain": []
            }

        # ✅ Map to keys service.py expects
        return {
            "plain_reason": data.get("explanation", "Risk assessed based on local farm context."),
            "plain_reason_hi": data.get("explanation_hi", "यह जोखिम स्तर खेत की स्थिति के आधार पर निकाला गया है।"),
            "confidence": data.get("confidence", analysis["confidence"]),
            "reason_chain": data.get("reason_chain", [])
        }

    except ClientError as e:
        logger.error("Bedrock ClientError: %s", e)
        raise Exception(f"Bedrock invocation failed: {str(e)}")