#!/usr/bin/env bash
set -euo pipefail
REGION=${AWS_REGION:-ap-south-1}
LAMBDA_NAME=${LAMBDA_NAME:-SeasonSaathiApi}

aws cloudwatch put-metric-alarm \
  --region "$REGION" \
  --alarm-name "SeasonSaathi-5xx-Errors" \
  --metric-name Errors \
  --namespace AWS/Lambda \
  --statistic Sum \
  --period 60 \
  --threshold 5 \
  --comparison-operator GreaterThanOrEqualToThreshold \
  --evaluation-periods 1 \
  --dimensions Name=FunctionName,Value="$LAMBDA_NAME"

aws cloudwatch put-metric-alarm \
  --region "$REGION" \
  --alarm-name "SeasonSaathi-Bedrock-Fallback-Spike" \
  --metric-name BedrockFallbackUsed \
  --namespace SeasonSaathi \
  --statistic Sum \
  --period 60 \
  --threshold 3 \
  --comparison-operator GreaterThanOrEqualToThreshold \
  --evaluation-periods 1
