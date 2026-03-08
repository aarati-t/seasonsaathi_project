import hashlib
import json
import time
from typing import Any, Dict, List

import boto3

from config import settings


FARM_SEED_DATA: List[Dict[str, Any]] = [
    {
        'farm_id': 'farm-001', 'village': 'Dahanu Cluster', 'crop': 'soybean', 'irrigation': 'rain-fed',
        'machinery': 'manual-cultivator', 'farm_size_acres': 2.0, 'soil_acidity': 1, 'drainage': 0,
        'rain_reliability': 1, 'lime_action': 'wait_for_rain', 'lime_outcome': 'good', 'machine_risk': 'low'
    },
    {
        'farm_id': 'farm-002', 'village': 'Dahanu Cluster', 'crop': 'soybean', 'irrigation': 'rain-fed',
        'machinery': 'rotavator', 'farm_size_acres': 2.5, 'soil_acidity': 1, 'drainage': 0,
        'rain_reliability': 0, 'lime_action': 'apply_immediately', 'lime_outcome': 'bad', 'machine_risk': 'high'
    },
    {
        'farm_id': 'farm-003', 'village': 'Dahanu Cluster', 'crop': 'soybean', 'irrigation': 'borewell',
        'machinery': 'tractor', 'farm_size_acres': 3.0, 'soil_acidity': 1, 'drainage': 1,
        'rain_reliability': 1, 'lime_action': 'apply_with_moisture', 'lime_outcome': 'good', 'machine_risk': 'medium'
    },
    {
        'farm_id': 'farm-004', 'village': 'Nashik West', 'crop': 'cotton', 'irrigation': 'drip',
        'machinery': 'tractor', 'farm_size_acres': 4.0, 'soil_acidity': 0, 'drainage': 1,
        'rain_reliability': 1, 'lime_action': 'not_needed', 'lime_outcome': 'neutral', 'machine_risk': 'low'
    }
]

WEATHER_SEED_DATA = [
    {'village': 'Dahanu Cluster', 'week_key': 'current', 'forecast_rain_mm': 14, 'rain_reliability': 0.42, 'advisory': 'Delayed monsoon; light rainfall expected'},
    {'village': 'Nashik West', 'week_key': 'current', 'forecast_rain_mm': 38, 'rain_reliability': 0.73, 'advisory': 'Moderate and stable rainfall expected'}
]

FALLBACK_RULES = [
    {'rule_id': 'lime-low-rain', 'question_keyword': 'lime', 'rain_reliability_threshold': 0.5, 'response_key': 'wait_for_rain'},
    {'rule_id': 'rotavator-clay', 'question_keyword': 'rotavator', 'rain_reliability_threshold': 1.0, 'response_key': 'avoid_rotavator_if_wet'}
]


class DataStore:
    def __init__(self):
        self._ddb = boto3.resource('dynamodb', region_name=settings.aws_region)
        self._client = boto3.client('dynamodb', region_name=settings.aws_region)

    def get_weather(self, village: str | None) -> Dict[str, Any]:
        village = village or 'Dahanu Cluster'
        if not settings.use_dynamodb:
            return next((x for x in WEATHER_SEED_DATA if x['village'] == village), WEATHER_SEED_DATA[0])
        table = self._ddb.Table(settings.weather_table)
        item = table.get_item(Key={'village': village, 'week_key': 'current'}).get('Item')
        return item or WEATHER_SEED_DATA[0]

    def list_farms(self, village: str | None) -> List[Dict[str, Any]]:
        village = village or 'Dahanu Cluster'
        if not settings.use_dynamodb:
            return [x for x in FARM_SEED_DATA if x['village'] == village] or FARM_SEED_DATA
        table = self._ddb.Table(settings.farm_table)
        response = table.scan(FilterExpression='village = :v', ExpressionAttributeValues={':v': village})
        items = response.get('Items', [])
        return items or FARM_SEED_DATA

    def fallback_rules(self) -> List[Dict[str, Any]]:
        if not settings.use_dynamodb:
            return FALLBACK_RULES
        table = self._ddb.Table(settings.fallback_table)
        return table.scan().get('Items', [])

    def check_and_record_request(self, request_payload: Dict[str, Any]) -> tuple[str, bool]:
        request_hash = hashlib.sha256(json.dumps(request_payload, sort_keys=True).encode('utf-8')).hexdigest()[:32]
        ttl = int(time.time()) + 3600
        if not settings.use_dynamodb:
            return request_hash, False
        table = self._ddb.Table(settings.request_table)
        try:
            table.put_item(
                Item={'request_id': request_hash, 'ttl': ttl, 'created_at': int(time.time())},
                ConditionExpression='attribute_not_exists(request_id)'
            )
            return request_hash, False
        except self._client.exceptions.ConditionalCheckFailedException:
            return request_hash, True
        except Exception:
            return request_hash, False

    def get_farmer_history(self, farmer_id):
        if not settings.use_dynamodb or not farmer_id:
            return None
        try:
            table = self._ddb.Table(settings.farmer_history_table)
            response = table.get_item(Key={"farmer_id": farmer_id})
            return response.get("Item")
        except Exception:
            return None      


datastore = DataStore()
