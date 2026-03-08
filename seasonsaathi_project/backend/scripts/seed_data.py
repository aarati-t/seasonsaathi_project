import boto3
import sys
import os
import json
from decimal import Decimal

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

from config import settings
from db import FALLBACK_RULES, FARM_SEED_DATA, WEATHER_SEED_DATA


def float_to_decimal(obj):
    """Recursively convert all floats to Decimal in a dict/list."""
    return json.loads(json.dumps(obj), parse_float=Decimal)


def main():
    ddb = boto3.resource('dynamodb', region_name=settings.aws_region)
    farm_table    = ddb.Table(settings.farm_table)
    weather_table = ddb.Table(settings.weather_table)
    fallback_table = ddb.Table(settings.fallback_table)

    with farm_table.batch_writer() as batch:
        for row in FARM_SEED_DATA:
            batch.put_item(Item=float_to_decimal(row))
            print(f"  ✅ Farm: {row.get('farm_id', '?')}")

    with weather_table.batch_writer() as batch:
        for row in WEATHER_SEED_DATA:
            batch.put_item(Item=float_to_decimal(row))
            print(f"  ✅ Weather: {row.get('village', '?')}")

    with fallback_table.batch_writer() as batch:
        for row in FALLBACK_RULES:
            batch.put_item(Item=float_to_decimal(row))
            print(f"  ✅ Fallback: {row.get('rule_id', '?')}")

    print('\n✅ Seed data inserted.')


if __name__ == '__main__':
    main()