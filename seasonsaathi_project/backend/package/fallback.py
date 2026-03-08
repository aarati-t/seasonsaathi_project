from typing import Any, Dict, List

from db import datastore


def fallback_explanation(payload: Dict[str, Any], risk_score: int, confidence: str, signal: str, cause_chain: List[Dict[str, str]], peers: List[Dict[str, str]], peer_insight: str, options: List[str], plain_hi: str) -> Dict[str, Any]:
    question = payload['question'].lower()
    rules = datastore.fallback_rules()
    default_reason = 'System used rule-based fallback because the LLM path was slow or unavailable. Advice remains conservative and explainable.'

    matched = next((rule for rule in rules if rule['question_keyword'] in question), None)
    if matched and matched['response_key'] == 'wait_for_rain':
        reason = 'Apply lime only after one confirmed rain or moisture event. Without that, lime spread may be uneven and confidence stays limited.'
        safe_options = [
            'Wait 5–7 days for rain confirmation before applying lime.',
            'Test on one small patch first.',
            'Carry forward soil testing next cycle for higher confidence.'
        ]
    elif matched and matched['response_key'] == 'avoid_rotavator_if_wet':
        reason = 'Avoid rotavator use in wet or uncertain moisture conditions because compaction risk can rise quickly.'
        safe_options = [
            'Use lighter tillage or manual option.',
            'Wait for soil to dry slightly.',
            'Avoid repeated passes on the same field.'
        ]
    else:
        reason = default_reason
        safe_options = options

    return {
        'confidence': confidence,
        'signal': signal,
        'risk_score': risk_score,
        'plain_reason': reason,
        'plain_reason_hi': plain_hi,
        'cause_chain': cause_chain,
        'peers': peers,
        'peer_insight': peer_insight,
        'safe_options': safe_options,
        'explanation_source': 'rule_fallback',
    }
