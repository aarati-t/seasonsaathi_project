#!/usr/bin/env bash
set -euo pipefail
REGION=${AWS_REGION:-eu-north-1}

aws dynamodb create-table \
  --region "$REGION" \
  --table-name SeasonSaathiFarmProfiles \
  --attribute-definitions \
      AttributeName=farm_id,AttributeType=S \
      AttributeName=village,AttributeType=S \
  --key-schema AttributeName=farm_id,KeyType=HASH \
  --global-secondary-indexes '[{"IndexName":"village-index","KeySchema":[{"AttributeName":"village","KeyType":"HASH"}],"Projection":{"ProjectionType":"ALL"}}]' \
  --billing-mode PAY_PER_REQUEST

aws dynamodb create-table \
  --region "$REGION" \
  --table-name SeasonSaathiWeatherMock \
  --attribute-definitions AttributeName=village,AttributeType=S AttributeName=week_key,AttributeType=S \
  --key-schema AttributeName=village,KeyType=HASH AttributeName=week_key,KeyType=RANGE \
  --billing-mode PAY_PER_REQUEST

aws dynamodb create-table \
  --region "$REGION" \
  --table-name SeasonSaathiFallbackRules \
  --attribute-definitions AttributeName=rule_id,AttributeType=S \
  --key-schema AttributeName=rule_id,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST

aws dynamodb create-table \
  --region "$REGION" \
  --table-name SeasonSaathiRequestTracker \
  --attribute-definitions AttributeName=request_id,AttributeType=S \
  --key-schema AttributeName=request_id,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST

aws dynamodb update-time-to-live \
  --region "$REGION" \
  --table-name SeasonSaathiRequestTracker \
  --time-to-live-specification "Enabled=true, AttributeName=ttl"

aws dynamodb create-table \
  --region "$REGION" \
  --table-name farmer_history \
  --attribute-definitions AttributeName=farmer_id,AttributeType=S \
  --key-schema AttributeName=farmer_id,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \

