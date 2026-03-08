from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Tuple

from db import datastore


@dataclass
class SimilarFarm:
    farm_id: str
    score: float
    data: Dict[str, Any]


def _soil_acidity_from_params(params: list[dict]) -> int:
    joined = ' '.join(p.get('label', '').lower() for p in params)
    return 1 if ('acid' in joined or 'ph 6.' in joined or 'ph 5.' in joined) else 0


def _cosine_like_similarity(target: Dict[str, Any], row: Dict[str, Any]) -> float:
    score = 0.0
    score += 0.35 if target['crop'] == row['crop'] else 0.0
    score += 0.25 if target['irrigation'] == row['irrigation'] else 0.0
    score += 0.15 if target['machinery'] == row['machinery'] else 0.0
    score += 0.15 * max(0, 1 - abs(target['farm_size_acres'] - float(row.get('farm_size_acres', 2.0))) / 5)
    score += 0.10 if target['soil_acidity'] == int(row.get('soil_acidity', 0)) else 0.0
    return round(score, 3)


def find_similar_farms(payload: Dict[str, Any]) -> List[SimilarFarm]:
    farms = datastore.list_farms(payload.get('village'))
    target = {
        'crop': payload['crop'],
        'irrigation': payload['irrigation'],
        'machinery': payload.get("machinery", "unknown"),
        'farm_size_acres': payload.get('farm_size_acres') or 2.0,
        'soil_acidity': _soil_acidity_from_params(payload.get('extracted_params', [])),
    }
    ranked = [SimilarFarm(farm_id=row['farm_id'], score=_cosine_like_similarity(target, row), data=row) for row in farms]
    return sorted(ranked, key=lambda x: x.score, reverse=True)[:3]


def machine_advisor(payload: Dict[str, Any], weather: Dict[str, Any]) -> str:
    machinery = payload.get("machinery", "unknown")
    crop = payload['crop']
    wet = weather.get('rain_reliability', 0) < 0.5
    if machinery == 'rotavator' and wet:
        return 'Avoid rotavator on wet soil; risk of compaction and long-term soil damage.'
    if crop == 'rice' and machinery == 'none':
        return 'High physical load likely for rice operations; shared machine or labor pooling is safer.'
    if machinery in ('tractor', 'manual-cultivator'):
        return 'Current machinery choice is acceptable if soil is not too wet.'
    return 'Use the lightest practical machine and avoid repeated tillage.'


def score_decision(payload: Dict[str, Any]) -> Tuple[int, str, str, str, List[Dict[str, str]], List[Dict[str, str]], str, List[str], str]:
    weather = datastore.get_weather(payload.get('village'))
    peers = find_similar_farms(payload)
    question = payload['question'].lower()

    good = sum(1 for p in peers if p.data.get('lime_outcome') == 'good')
    bad = sum(1 for p in peers if p.data.get('lime_outcome') == 'bad')
    avg_similarity = sum(p.score for p in peers) / max(len(peers), 1)
    risk = 50

    if 'lime' in question:
        risk -= int(avg_similarity * 20)
        risk += 12 if weather['rain_reliability'] < 0.5 else -8
        risk += 10 if not payload.get('soil_report_uploaded') else -6
        risk += 12 if bad > good else -8
    elif 'rotavator' in question:
        risk += 20 if payload['machinery'] == 'rotavator' and weather['rain_reliability'] < 0.5 else -5
    else:
        risk += 8 if weather['rain_reliability'] < 0.5 else -4

    risk = max(10, min(90, risk))

    if risk <= 35:
        confidence, signal = 'HIGH', 'ACT'
    elif risk <= 60:
        confidence, signal = 'MEDIUM', 'WAIT'
    else:
        confidence, signal = 'LOW', 'AVOID'

    cause_chain = [
        {'factor': f"Rain reliability {round(weather['rain_reliability'] * 100)}%", 'effect': 'Rain uncertainty affects timing and input efficiency.'},
        {'factor': f'{good} good vs {bad} poor peer outcomes', 'effect': 'Peer farms indicate whether similar action worked nearby.'},
        {'factor': payload.get("machinery", "unknown"), 'effect': machine_advisor(payload, weather)},
    ]
    if not payload.get('soil_report_uploaded'):
        cause_chain.append({'factor': 'No soil report uploaded', 'effect': 'System keeps confidence conservative and avoids overclaiming.'})

    peer_cards = []
    for idx, p in enumerate(peers, start=1):
        outcome_type = 'good' if p.data.get('lime_outcome') == 'good' else 'bad' if p.data.get('lime_outcome') == 'bad' else 'neutral'
        peer_cards.append({
            'name': f'Peer Farm {idx}',
            'action': p.data.get('lime_action', 'context matched'),
            'outcome': p.data.get('lime_outcome', 'neutral'),
            'type': outcome_type,
        })

    peer_insight = f"Top 3 similar farms matched on crop, irrigation, machinery, farm size, and soil signal. Weather note: {weather['advisory']}."
    options = [
        'Try on a small patch first before full-field application.',
        'Wait for one confirmed rain event before lime incorporation.' if 'lime' in question else 'Avoid heavy tillage immediately after weak rainfall.',
        'Use local extension / lab report next time to raise confidence level.'
    ]

    if payload.get('language') == 'hi':
        plain_hi = 'यह निर्णय पूरी तरह सुरक्षित नहीं है। समान खेतों, वर्षा की स्थिति और मशीन उपयोग को देखकर यह जोखिम स्तर निकाला गया है।'
    else:
        plain_hi = 'यह निर्णय पूरी तरह सुरक्षित नहीं है। समान खेतों, वर्षा की स्थिति और मशीन उपयोग को देखकर यह जोखिम स्तर निकाला गया है।'

    reason = (
        f"For your {payload['crop']} farm in {payload.get('village', 'the village cluster')}, the safest signal is {signal}. "
        f"Similar farms show {good} strong outcomes and {bad} weak outcomes for this type of action. "
        f"Current rain reliability is {round(weather['rain_reliability'] * 100)}%, so timing matters more than the input itself."
    )

    return risk, confidence, signal, reason, cause_chain, peer_cards, peer_insight, options, plain_hi
