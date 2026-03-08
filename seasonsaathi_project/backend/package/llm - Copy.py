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
 "explanation": "short explanation",
 "reason_chain": ["cause1","cause2"]
}}


FARM CONTEXT:
soil: {payload.get("soil")}
crop: {payload.get("crop")}
irrigation: {payload.get("irrigation")}

AI ANALYSIS:
risk_score: {analysis["risk_score"]}
confidence: {analysis["confidence"]}
peer_insight: {analysis["peer_insight"]}

Explain why this farm shows this risk level.
"""

def generate_explanation(payload, analysis):

    print("in generate_explanation:")
    prompt = build_prompt(payload, analysis)
    print("Calling Bedrock with prompt:", prompt)
    body = json.dumps({
        "messages":[
            {
                "role":"user",
                "content":[{"text":prompt}]
            }
        ],
        "inferenceConfig":{
            "maxTokens":300,
            "temperature":0.3,
            "topP":0.9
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
        print("Bedrock raw response:", response_body)
        message = response_body["output"]["message"]
        text = message["content"][0]["text"]
        text = text.replace("```json", "").replace("```", "").strip()

        try:
            data = json.loads(text)
            print("Bedrock data:", data)
        except:
            data = {
                "confidence": analysis["confidence"],
                "explanation": text,
                "reason_chain": []
            }

        return data

    except ClientError as e:

        logger.error("Bedrock error: %s", e)

        raise Exception("Bedrock invocation failed")