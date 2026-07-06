"""
INGRES Chatbot - Query Processing Engine
Architecture: Gemini (intent/entity only) → Pandas data retrieval → Insight engine → Response
All numbers and insights are derived strictly from the CSV dataset. Zero hallucination.
"""
import pandas as pd
import re
import os
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

# ─── Data Service (abstraction layer, ready for DB swap) ──────────────────────
class DataService:
    """Abstraction layer over CSV. Replace get_df() to plug in PostgreSQL/API."""
    _df = None

    @classmethod
    def get_df(cls):
        if cls._df is None:
            csv_path = os.path.join(os.path.dirname(__file__), 'groundwater_data.csv')
            cls._df = pd.read_csv(csv_path)
            logger.info(f"Dataset loaded: {len(cls._df)} records")
        return cls._df

    @classmethod
    def get_districts(cls):
        return cls.get_df()['district'].str.upper().unique().tolist()

    @classmethod
    def get_taluks(cls):
        return cls.get_df()['taluk'].str.upper().unique().tolist()

ds = DataService()

# ─── NLP: Rule-based fallback ─────────────────────────────────────────────────
def _rule_based_parse(query):
    """Fallback rule-based NLP when Gemini is unavailable."""
    q = query.lower()
    intent = 'status'
    if any(w in q for w in ['compare', 'vs', 'versus', 'difference']):
        intent = 'compare'
    elif any(w in q for w in ['trend', 'change', 'over time', 'years', 'history']):
        intent = 'trend'
    elif any(w in q for w in ['list', 'show all', 'which', 'find', 'districts']):
        intent = 'list'

    category = None
    if intent == 'list':
        if 'over' in q or 'exploited' in q: category = 'over_exploited'
        elif 'semi' in q: category = 'semi_critical'
        elif 'critical' in q: category = 'critical'
        elif 'safe' in q: category = 'safe'
        elif 'salinity' in q or 'salt' in q: category = 'salinity'

    return {'success': True, 'intent': intent, 'district': None, 'taluk': None,
            'year': None, 'category': category, 'districts': None, 'source': 'rule-based'}


def extract_location_from_query(query):
    q = query.upper()
    for d in ds.get_districts():
        if d in q:
            return {'type': 'district', 'name': d}
    for t in ds.get_taluks():
        if t in q:
            return {'type': 'taluk', 'name': t}
    return None


def fuzzy_suggest(name, top_n=3):
    """
    Find closest district matches only (not taluks) using prefix + substring scoring.
    Districts are simpler names and more relevant for suggestions.
    """
    name = name.upper().strip()
    districts = ds.get_districts()
    scores = []
    for d in districts:
        score = 0
        # Strong bonus: name starts with same letters
        min_len = min(len(name), len(d))
        prefix_match = sum(1 for i in range(min_len) if name[i] == d[i])
        score += prefix_match * 3
        # Bonus: candidate contains the typed name or vice versa
        if name in d or d in name:
            score += 5
        # Bonus: common letters (order-independent)
        common_letters = set(name) & set(d)
        score += len(common_letters)
        # Penalty: big length difference
        score -= abs(len(name) - len(d)) * 0.3
        scores.append((d, score))
    scores.sort(key=lambda x: x[1], reverse=True)
    return [s[0].title() for s in scores[:top_n] if s[1] > 2]


def extract_unknown_location(query):
    """Extract what the user typed as a location name by removing common stop words."""
    q = query.upper()
    stop_words = {
        'TELL', 'ME', 'THE', 'STATUS', 'OF', 'GROUNDWATER', 'IN', 'ABOUT',
        'WHAT', 'IS', 'HOW', 'SHOW', 'TREND', 'FOR', 'DISTRICT', 'TALUK',
        'CONDITION', 'WATER', 'LEVEL', 'PLEASE', 'GIVE', 'INFORMATION',
        'AND', 'ARE', 'SAFE', 'LIST', 'WHICH', 'COMPARE', 'VS'
    }
    words = [w for w in re.findall(r'[A-Z]+', q) if w not in stop_words and len(w) > 2]
    return ' '.join(words) if words else None


def extract_multiple_locations(query):
    q = query.upper()
    found = []
    for d in ds.get_districts():
        if d in q:
            found.append({'type': 'district', 'name': d})
    if not found:
        for t in ds.get_taluks():
            if t in q:
                found.append({'type': 'taluk', 'name': t})
    return found[:2]


def normalize_year(year_str):
    if not year_str:
        return None
    match = re.search(r'20\d{2}(?:-\d{2,4})?', str(year_str))
    if match:
        y = match.group()
        if len(y) == 4:
            return f"{y}-{int(y)+1}"
        elif '-' in y and len(y.split('-')[1]) == 2:
            return f"{y.split('-')[0]}-20{y.split('-')[1]}"
        return y
    return None


# ─── Data Retrieval ───────────────────────────────────────────────────────────
def get_status(location, year=None):
    df = ds.get_df()
    loc_type, loc_name = location['type'], location['name']

    data = df[df['district'].str.upper() == loc_name] if loc_type == 'district' \
        else df[df['taluk'].str.upper() == loc_name]

    if year:
        data = data[data['year'] == year]
    else:
        data = data[data['year'] == data['year'].max()]

    if data.empty:
        return None

    if loc_type == 'district':
        recharge = data['total_recharge'].sum()
        draft = data['total_draft'].sum()
        availability = data['total_availability'].sum()
        year_val = data['year'].iloc[0]
        usage_pct = (draft / recharge * 100) if recharge > 0 else 0
        if usage_pct > 100: category = 'over_exploited'
        elif usage_pct > 90: category = 'critical'
        elif usage_pct > 70: category = 'semi_critical'
        else: category = 'safe'
        return {
            'location': loc_name, 'year': year_val,
            'recharge': round(recharge, 2), 'availability': round(availability, 2),
            'draft': round(draft, 2), 'stage_category': category,
            'stage_pct': round(usage_pct, 1),
            'calculation': f"Usage% = Extraction({round(draft,1)} MCM) / Recharge({round(recharge,1)} MCM) × 100 = {round(usage_pct,1)}%"
        }
    else:
        r = data.iloc[0]
        usage_pct = round((r['total_draft'] / r['total_recharge'] * 100), 1) if r['total_recharge'] > 0 else 0
        return {
            'location': loc_name, 'year': r['year'],
            'recharge': round(r['total_recharge'], 2), 'availability': round(r['total_availability'], 2),
            'draft': round(r['total_draft'], 2), 'stage_category': r['stage_category'],
            'stage_pct': usage_pct,
            'calculation': f"Usage% = {round(r['total_draft'],1)} / {round(r['total_recharge'],1)} × 100 = {usage_pct}%"
        }


def get_trend(location):
    df = ds.get_df()
    loc_type, loc_name = location['type'], location['name']
    data = df[df['district'].str.upper() == loc_name] if loc_type == 'district' \
        else df[df['taluk'].str.upper() == loc_name]
    if data.empty:
        return None
    trend = data.groupby('year').agg({
        'total_recharge': 'sum' if loc_type == 'district' else 'mean',
        'total_availability': 'sum' if loc_type == 'district' else 'mean',
        'total_draft': 'sum' if loc_type == 'district' else 'mean',
        'stage_category': 'first'
    }).reset_index().sort_values('year')
    return [{'year': row['year'], 'recharge': round(row['total_recharge'], 2),
             'availability': round(row['total_availability'], 2),
             'draft': round(row['total_draft'], 2), 'category': row['stage_category']}
            for _, row in trend.iterrows()]


def get_taluks_for_district(district_name):
    df = ds.get_df()
    data = df[df['district'].str.upper() == district_name.upper()]
    if data.empty:
        return None
    taluks_by_year = {}
    for yr in data['year'].unique():
        year_data = data[data['year'] == yr]
        taluks = []
        for _, row in year_data.iterrows():
            usage = round((row['total_draft'] / row['total_recharge'] * 100), 1) if row['total_recharge'] > 0 else 0
            taluks.append({'taluk': row['taluk'].title(), 'recharge': round(row['total_recharge']),
                           'extraction': round(row['total_draft']), 'usage': usage, 'status': row['stage_category']})
        taluks.sort(key=lambda x: x['usage'], reverse=True)
        stressed = sum(1 for t in taluks if t['status'] != 'safe')
        insight = (f"All {len(taluks)} taluks are within safe limits." if stressed == 0
                   else f"{stressed} out of {len(taluks)} taluks show groundwater stress.")
        taluks_by_year[yr] = {'taluks': taluks, 'total_count': len(taluks), 'insight': insight}
    return taluks_by_year


def list_by_category(category):
    df = ds.get_df()
    filtered = df[df['stage_category'].str.lower() == category.lower()]
    latest_year = filtered['year'].max()
    filtered = filtered[filtered['year'] == latest_year]
    districts = filtered.groupby('district').size().reset_index(name='count').sort_values('count', ascending=False)
    return {'category': category, 'total_taluks': len(filtered), 'districts': districts.to_dict('records')}


# ─── Insight Engine ───────────────────────────────────────────────────────────
def generate_friendly_explanation(status):
    cat = status['stage_category']
    loc = status['location'].title()
    recharge, draft = int(status['recharge']), int(status['draft'])
    msgs = {
        'safe': (f"Good news! Groundwater in {loc} is currently safe.",
                 f"People are using {draft} MCM, which is less than the {recharge} MCM nature refills through rain.",
                 "Wells and borewells are unlikely to face shortages in the near future."),
        'semi_critical': (f"Caution: Groundwater in {loc} is approaching the safe limit.",
                          f"People are using {draft} MCM, close to the {recharge} MCM nature can refill.",
                          "If usage continues to increase, wells may start facing problems."),
        'critical': (f"Warning: Groundwater in {loc} is in critical condition.",
                     f"People are using {draft} MCM, nearly equal to the {recharge} MCM nature can refill.",
                     "Wells may start drying up if immediate action is not taken."),
        'over_exploited': (f"Alert: Groundwater in {loc} is being over-used.",
                           f"People are pumping {draft} MCM, which is MORE than the {recharge} MCM nature refills.",
                           "Groundwater levels are dropping. Wells and borewells are at high risk of drying up."),
        'salinity': (f"Groundwater in {loc} has high salt content.",
                     "The water contains too much salt, making it unsafe for drinking and farming.",
                     "Water quality should be tested before use.")
    }
    s, m, i = msgs.get(cat, msgs['safe'])
    return f"{s}\n\n{m}\n\n{i}"


def get_predictive_insight(trend_data):
    """Rule-based prediction from trend data — no ML, no hallucination."""
    if not trend_data or len(trend_data) < 3:
        return None
    drafts = [t['draft'] for t in trend_data]
    recharges = [t['recharge'] for t in trend_data]
    recent_drafts = drafts[-3:]
    recent_recharges = recharges[-3:]

    # Check if extraction is consistently increasing
    extraction_rising = all(recent_drafts[i] < recent_drafts[i+1] for i in range(len(recent_drafts)-1))
    extraction_falling = all(recent_drafts[i] > recent_drafts[i+1] for i in range(len(recent_drafts)-1))
    recharge_improving = recent_recharges[-1] > recent_recharges[0] * 1.05
    over_exploited_streak = sum(1 for t in trend_data[-3:] if t['draft'] > t['recharge'])

    if over_exploited_streak == 3 and extraction_rising:
        return {
            'label': 'High Risk',
            'color': '#ef4444',
            'message': 'Groundwater stress is likely to worsen in coming years if current extraction trend continues.',
            'basis': f"Extraction has increased for 3 consecutive years (latest: {int(drafts[-1])} MCM)"
        }
    elif over_exploited_streak == 3 and not extraction_rising:
        return {
            'label': 'Persistent Stress',
            'color': '#f97316',
            'message': 'Area has been over-exploited for 3+ years. Immediate conservation action is needed.',
            'basis': f"Extraction exceeded recharge in last 3 years"
        }
    elif extraction_falling and recharge_improving:
        return {
            'label': 'Improving',
            'color': '#10b981',
            'message': 'Groundwater condition may improve if current conservation trend continues.',
            'basis': f"Extraction declining, recharge improving in recent years"
        }
    elif extraction_rising:
        return {
            'label': 'Watch',
            'color': '#f59e0b',
            'message': 'Groundwater extraction is increasing. Monitor closely to prevent stress.',
            'basis': f"Extraction trend: {int(drafts[-3])} → {int(drafts[-2])} → {int(drafts[-1])} MCM"
        }
    return None


def get_trend_summary(trend_data, location):
    if not trend_data or len(trend_data) < 2:
        return "Not enough historical data available."
    insights = []
    over_years = sum(1 for t in trend_data if t['draft'] > t['recharge'])
    if over_years >= 3:
        insights.append(f"Extraction exceeded recharge in {over_years} out of {len(trend_data)} years.")
    peak_year, peak_val = max(((t['year'], t['draft']) for t in trend_data), key=lambda x: x[1])
    insights.append(f"Peak extraction was in {peak_year} at {int(peak_val)} MCM.")
    if len(trend_data) >= 3:
        recent = sum(t['draft'] for t in trend_data[-2:]) / 2
        older = sum(t['draft'] for t in trend_data[:2]) / 2
        if recent < older * 0.95:
            insights.append("Extraction has slightly decreased in recent years.")
        elif recent > older * 1.05:
            insights.append("Extraction has increased over time.")
    return " ".join(insights)


def get_simple_recommendations(status):
    cat = status['stage_category']
    recs = {
        'safe': ['Continue rainwater harvesting from rooftops', 'Promote water-efficient irrigation',
                 'Monitor groundwater levels regularly', 'Maintain existing recharge structures'],
        'semi_critical': ['Increase rainwater harvesting systems', 'Reduce extraction by 20%',
                          'Avoid drilling new borewells', 'Promote drip irrigation in agriculture'],
        'critical': ['Restrict new borewell construction', 'Reduce agricultural use by 30%',
                     'Implement mandatory rainwater harvesting', 'Enforce water conservation regulations'],
        'over_exploited': ['Prohibit new borewell drilling', 'Reduce extraction by 40%',
                           'Develop emergency rainwater harvesting', 'Create artificial recharge structures',
                           'Implement strict water usage penalties']
    }
    return {'title': 'Possible Conservation Measures', 'actions': recs.get(cat, recs['safe'])}


def format_trend_response(location, trend, status):
    oe = sum(1 for t in trend if t['category'] == 'over_exploited')
    cr = sum(1 for t in trend if t['category'] == 'critical')
    if oe >= len(trend) * 0.6: overall = "Mostly Over-Exploited"
    elif (oe + cr) >= len(trend) * 0.5: overall = "Critical Stress"
    elif oe > 0: overall = "Mixed Status"
    else: overall = "Generally Safe"
    return {
        'title': f"{location['name'].title()} Groundwater Trend",
        'status': overall,
        'insight': get_trend_summary(trend, location['name']),
        'trend_data': trend
    }


def format_district_list(category, result):
    cat_name = category.replace('_', '-').title()
    explanations = {
        'over-exploited': "These districts extract more groundwater than rain and natural processes can recharge.",
        'critical': "These districts are approaching the safe limit of groundwater extraction.",
        'semi-critical': "These districts need to monitor groundwater usage carefully.",
        'safe': "These districts have sustainable groundwater usage.",
        'salinity': "These districts have high salt content in groundwater affecting water quality."
    }
    explanation = explanations.get(category.replace('_', '-'), "These districts fall in this groundwater category.")
    all_districts = result['districts']
    top = all_districts[:2]
    if category == 'over_exploited' and len(top) >= 2:
        insight = f"{top[0]['district'].title()} and {top[1]['district'].title()} have the highest number of over-exploited taluks."
    elif category == 'critical':
        insight = "These districts need immediate water conservation measures."
    elif category == 'semi_critical':
        insight = "These districts are approaching critical levels and need proactive conservation."
    else:
        insight = f"These districts maintain {category.replace('_', '-')} groundwater levels."
    return {
        'title': f"{cat_name} Districts in Tamil Nadu",
        'explanation': explanation,
        'ranked_districts': all_districts,
        'total_districts': len(all_districts),
        'total_taluks': result['total_taluks'],
        'insight': insight
    }


def format_comparison(locations, statuses):
    if len(locations) != 2 or len(statuses) != 2:
        return None
    loc1, loc2 = locations
    s1, s2 = statuses
    u1 = round((s1['draft'] / s1['recharge']) * 100) if s1['recharge'] > 0 else 0
    u2 = round((s2['draft'] / s2['recharge']) * 100) if s2['recharge'] > 0 else 0
    icons = {'safe': 'Safe', 'semi_critical': 'Semi-Critical', 'critical': 'Critical', 'over_exploited': 'Over-Exploited'}
    comparison_data = [
        {'district': loc1['name'].title(), 'recharge': round(s1['recharge']),
         'extraction': round(s1['draft']), 'usage': f"{u1}%", 'status': icons.get(s1['stage_category'], s1['stage_category'])},
        {'district': loc2['name'].title(), 'recharge': round(s2['recharge']),
         'extraction': round(s2['draft']), 'usage': f"{u2}%", 'status': icons.get(s2['stage_category'], s2['stage_category'])}
    ]
    diff = abs(s1['draft'] - s2['draft'])
    if diff > 300:
        higher = loc1['name'].title() if s1['draft'] > s2['draft'] else loc2['name'].title()
        insight = f"{higher} extracts significantly more groundwater, making it one of the most stressed districts."
    elif u1 > u2 + 10:
        insight = f"{loc1['name'].title()} shows higher groundwater stress than {loc2['name'].title()}."
    elif u2 > u1 + 10:
        insight = f"{loc2['name'].title()} shows higher groundwater stress than {loc1['name'].title()}."
    else:
        insight = "Both districts have similar groundwater usage patterns."
    return {
        'title': f"Groundwater Comparison: {loc1['name'].title()} vs {loc2['name'].title()}",
        'comparison_data': comparison_data,
        'insight': insight,
        'calculation': f"{loc1['name'].title()}: {round(s1['draft'],1)}/{round(s1['recharge'],1)} MCM = {u1}% | {loc2['name'].title()}: {round(s2['draft'],1)}/{round(s2['recharge'],1)} MCM = {u2}%"
    }


# ─── Main Query Processor ─────────────────────────────────────────────────────
def process_query(query):
    """
    Pipeline: Gemini (intent/entity) → Data retrieval → Insight engine → Response
    Gemini never generates factual data — only parses user intent.
    """
    logger.info(f"Query: {query}")

    # Step 1: Try OpenRouter NLP, fallback to rule-based
    parsed = {'success': False}
    try:
        from nlp_handler import parse_query_with_gemini
        parsed = parse_query_with_gemini(
            query,
            valid_districts=ds.get_districts(),
            valid_taluks=ds.get_taluks()
        )
    except Exception as e:
        logger.warning(f"NLP handler error: {e}")

    if not parsed.get('success'):
        parsed = _rule_based_parse(query)

    nlp_source = parsed.get('source', 'rule-based')
    intent = parsed.get('intent', 'status')
    logger.info(f"Intent: {intent} | Source: {nlp_source}")

    # Step 2: Resolve location from Gemini result or raw query
    def resolve_location():
        if parsed.get('district'):
            name = parsed['district'].upper()
            if name in ds.get_districts():
                return {'type': 'district', 'name': name}
        if parsed.get('taluk'):
            name = parsed['taluk'].upper()
            if name in ds.get_taluks():
                return {'type': 'taluk', 'name': name}
        return extract_location_from_query(query)

    year = normalize_year(parsed.get('year')) or _extract_year_from_query(query)

    # ── STATUS ────────────────────────────────────────────────────────────────
    if intent == 'status':
        location = resolve_location()
        if not location:
            # Try to figure out what the user typed and suggest closest matches
            typed = extract_unknown_location(query)
            suggestions = fuzzy_suggest(typed) if typed else []
            if suggestions:
                suggestion_text = ', '.join(suggestions)
                return {
                    'answer': f"I couldn't find \"{typed.title()}\" in our dataset. Did you mean: {suggestion_text}?",
                    'suggestions_list': suggestions,
                    'type': 'error',
                    'debug': {'intent': intent, 'nlp_source': nlp_source}
                }
            return {
                'answer': "I couldn't find that location. Please check the spelling and try again.\n\nExample: 'Status of Salem' or 'Status of Coimbatore'",
                'type': 'error',
                'debug': {'intent': intent, 'nlp_source': nlp_source}
            }

        status = get_status(location, year)
        if not status:
            return {'answer': f"No data found for {location['name'].title()}. Please check the spelling.",
                    'type': 'error'}

        taluk_data = get_taluks_for_district(location['name']) if location['type'] == 'district' else None

        if not year:
            trend = get_trend(location)
            prediction = get_predictive_insight(trend) if trend else None
            return {
                'answer': generate_friendly_explanation(status),
                'trend_summary': get_trend_summary(trend, status['location']) if trend else "",
                'recommendations': get_simple_recommendations(status),
                'prediction': prediction,
                'type': 'status',
                'data': status,
                'trend': trend or [],
                'taluk_data': taluk_data,
                'debug': {'intent': intent, 'nlp_source': nlp_source,
                          'calculation': status.get('calculation', '')}
            }
        else:
            return {
                'answer': generate_friendly_explanation(status),
                'type': 'status',
                'data': status,
                'taluk_data': taluk_data,
                'debug': {'intent': intent, 'nlp_source': nlp_source,
                          'calculation': status.get('calculation', '')}
            }

    # ── TREND ─────────────────────────────────────────────────────────────────
    elif intent == 'trend':
        location = resolve_location()
        if not location:
            typed = extract_unknown_location(query)
            suggestions = fuzzy_suggest(typed) if typed else []
            if suggestions:
                return {
                    'answer': f"I couldn't find \"{typed.title()}\" in our dataset. Did you mean: {', '.join(suggestions)}?",
                    'suggestions_list': suggestions,
                    'type': 'error'
                }
            return {'answer': "Please specify a valid district or taluk name to see trends.", 'type': 'error'}

        trend = get_trend(location)
        if not trend:
            return {'answer': f"No trend data found for {location['name'].title()}.", 'type': 'error'}

        status = get_status(location) or {
            'location': location['name'], 'year': trend[-1]['year'],
            'recharge': trend[-1]['recharge'], 'availability': trend[-1]['availability'],
            'draft': trend[-1]['draft'], 'stage_category': trend[-1]['category']
        }
        formatted = format_trend_response(location, trend, status)
        prediction = get_predictive_insight(trend)

        return {
            'answer': '',
            'trend_summary': formatted['insight'],
            'prediction': prediction,
            'type': 'trend',
            'data': status,
            'trend': trend,
            'formatted': formatted,
            'debug': {'intent': intent, 'nlp_source': nlp_source}
        }

    # ── LIST ──────────────────────────────────────────────────────────────────
    elif intent == 'list':
        category = parsed.get('category')
        if not category:
            q = query.lower()
            if 'over' in q or 'exploited' in q: category = 'over_exploited'
            elif 'semi' in q: category = 'semi_critical'
            elif 'critical' in q: category = 'critical'
            elif 'safe' in q: category = 'safe'
            elif 'salinity' in q or 'salt' in q: category = 'salinity'
            else:
                return {'answer': "Please specify: safe, semi-critical, critical, over-exploited, or salinity.",
                        'type': 'error'}

        result = list_by_category(category)
        if not result or not result.get('districts'):
            return {'answer': f"No districts found in {category.replace('_', '-')} category.", 'type': 'error'}

        formatted = format_district_list(category, result)
        return {
            'answer': formatted['title'],
            'type': 'list',
            'data': result,
            'formatted': formatted,
            'debug': {'intent': intent, 'nlp_source': nlp_source, 'category': category}
        }

    # ── COMPARE ───────────────────────────────────────────────────────────────
    elif intent == 'compare':
        locations = []
        if parsed.get('districts') and len(parsed['districts']) == 2:
            for d in parsed['districts']:
                name = d.upper()
                if name in ds.get_districts():
                    locations.append({'type': 'district', 'name': name})
        if len(locations) < 2:
            locations = extract_multiple_locations(query)
        if len(locations) < 2:
            return {'answer': "Please specify two districts to compare (e.g., 'Compare Salem and Coimbatore').",
                    'type': 'error'}

        statuses = []
        for loc in locations:
            s = get_status(loc)
            if not s:
                return {'answer': f"No data found for {loc['name'].title()}.", 'type': 'error'}
            statuses.append(s)

        formatted = format_comparison(locations, statuses)
        return {
            'answer': formatted['title'],
            'type': 'compare',
            'formatted': formatted,
            'debug': {'intent': intent, 'nlp_source': nlp_source,
                      'calculation': formatted.get('calculation', '')}
        }

    return {
        'answer': "I can help you with:\n- Groundwater status of a location\n- Trends over years\n- List districts by category\n- Compare two districts\n\nTry: 'Status of Salem' or 'List over-exploited districts'",
        'type': 'help'
    }


def _extract_year_from_query(query):
    match = re.search(r'20\d{2}(?:-\d{2,4})?', query)
    if match:
        y = match.group()
        if len(y) == 4: return f"{y}-{int(y)+1}"
        elif '-' in y and len(y.split('-')[1]) == 2: return f"{y.split('-')[0]}-20{y.split('-')[1]}"
        return y
    return None
