import boto3
import base64
import json

def extract_soil_data(image_path: str) -> dict:
    with open(image_path, "rb") as f:
        image_bytes = base64.b64encode(f.read()).decode("utf-8")

    bedrock = boto3.client("bedrock-runtime", region_name="eu-north-1")

    body = json.dumps({
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "image": {
                            "format": "png",
                            "source": {
                                "bytes": image_bytes
                            }
                        }
                    },
                    {
                        "text": """Extract soil data from this soil report image.
Return ONLY valid JSON, no markdown:
{
  "soil_type": "clay | loamy | sandy | unknown",
  "ph": 6.2,
  "nitrogen": "Low | Medium | High",
  "phosphorus": "Low | Medium | High",
  "potassium": "Low | Medium | High"
}"""
                    }
                ]
            }
        ],
        "inferenceConfig": {"maxTokens": 200, "temperature": 0.1}
    })

    response = bedrock.invoke_model(
        modelId="eu.amazon.nova-lite-v1:0",
        body=body,
        accept="application/json",
        contentType="application/json"
    )

    text = json.loads(response["body"].read())["output"]["message"]["content"][0]["text"]
    text = text.replace("```json", "").replace("```", "").strip()
    data = json.loads(text)

    return {"soil_data": data}