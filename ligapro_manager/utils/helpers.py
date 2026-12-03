from models import League, Team, Match
import unicodedata

def normalize_name(name):
    """Normalize name by removing accents and converting to lowercase."""
    if not name:
        return ""
    return ''.join(c for c in unicodedata.normalize('NFD', name)
                  if unicodedata.category(c) != 'Mn').lower().strip()

def calculate_standings(league_id, include_playoffs=False):
    """Calculate standings for a league"""
    league = League.query.get_or_404(league_id)
    # Only show active teams in standings
    # Only show active (visible) teams in standings
    teams = Team.query.filter_by(league_id=league_id, is_deleted=False, is_hidden=False).all()
    
    # Get completed matches (only regular season by default, never practice matches)
    if include_playoffs:
        matches_query = Match.query.filter(
            Match.league_id == league_id,
            Match.is_completed == True,
            Match.is_practice == False
        )
    else:
        matches_query = Match.query.filter(
            Match.league_id == league_id,
            Match.is_completed == True,
            Match.is_practice == False,
            Match.stage.in_(['regular', None, ''])
        )
    
    all_matches = matches_query.all()
    
    # If not premium, only count the first match between any pair (Round 1)
    if not league.owner.is_active_premium:
        filtered_matches = []
        pairs_seen = set()
        # Sort matches by date to ensure we pick the first one chronologically
        sorted_matches = sorted(all_matches, key=lambda x: x.match_date)
        for m in sorted_matches:
            pair = tuple(sorted([m.home_team_id, m.away_team_id]))
            if pair not in pairs_seen:
                filtered_matches.append(m)
                pairs_seen.add(pair)
        matches = filtered_matches
    else:
        matches = all_matches
    
    standings = []
    
    # Points configuration (Enforce defaults for non-premium)
    is_premium = league.owner.is_active_premium
    win_points = league.win_points if is_premium else 3
    draw_points = league.draw_points if is_premium else 1
    for team in teams:
        stats = {
            'team': team,
            'played': 0,
            'won': 0,
            'drawn': 0,
            'lost': 0,
            'goals_for': 0,
            'goals_against': 0,
            'goal_difference': 0,
            'points': (team.manual_points_modifier or 0)
        }
        
        for match in matches:
            if match.home_team_id == team.id:
                stats['played'] += 1
                stats['goals_for'] += match.home_score or 0
                stats['goals_against'] += match.away_score or 0
                
                if match.home_score > match.away_score:
                    stats['won'] += 1
                    stats['points'] += win_points
                elif match.home_score == match.away_score:
                    stats['drawn'] += 1
                    if league.enable_shutdown_tiebreaker and getattr(match, 'shutdown_winner_id', None):
                        if match.shutdown_winner_id == team.id:
                            stats['points'] += 2
                        else:
                            stats['points'] += 1
                    else:
                        stats['points'] += draw_points
                else:
                    stats['lost'] += 1
                    
            elif match.away_team_id == team.id:
                stats['played'] += 1
                stats['goals_for'] += match.away_score or 0
                stats['goals_against'] += match.home_score or 0
                
                if match.away_score > match.home_score:
                    stats['won'] += 1
                    stats['points'] += win_points
                elif match.away_score == match.home_score:
                    stats['drawn'] += 1
                    if league.enable_shutdown_tiebreaker and getattr(match, 'shutdown_winner_id', None):
                        if match.shutdown_winner_id == team.id:
                            stats['points'] += 2
                        else:
                            stats['points'] += 1
                    else:
                        stats['points'] += draw_points
                else:
                    stats['lost'] += 1
        
        stats['goal_difference'] = stats['goals_for'] - stats['goals_against']
        standings.append(stats)
    
    # Sort by points, goal difference, goals for
    standings.sort(key=lambda x: (x['points'], x['goal_difference'], x['goals_for']), reverse=True)
    return standings

def is_league_accessible(user_id, league_id):
    """
    Check if a user can access a specific league based on their plan limits.
    Free plan: Max 3 leagues (oldest 3).
    Premium: Unlimited.
    """
    from models import User
    
    user = User.query.get(user_id)
    if not user:
        return False
        
    if user.is_active_premium:
        return True
        
    # Get all leagues for user sorted by creation date
    leagues = League.query.filter_by(user_id=user_id).order_by(League.created_at.asc()).all()
    
    if len(leagues) <= 3:
        return True
        
    # Get IDs of the first 3 leagues
    allowed_ids = [l.id for l in leagues[:3]]
    
    return league_id in allowed_ids

def archive_league_finances(league):
    """
    Archives the financial data for a league before it gets deleted or reset.
    Groups by Match Date and Court, then inserts into ArchivedFinance.
    Saves match-level breakdown in details_json only if the owner is Ultra.
    """
    from extensions import db
    from models import ArchivedFinance
    import json
    
    matches = Match.query.filter_by(league_id=league.id).all()
    if not matches:
        return
        
    def parse_cost(val):
        if not val: return 0
        if isinstance(val, str) and not val.isdigit(): return 0 
        try: return int(val)
        except: return 0
        
    def is_waived(val):
        if isinstance(val, str) and val.upper() in ['NSP', 'GIFT']: 
            return True
        return False
        
    archives = {}
    is_ultra = getattr(league.owner, 'is_ultra', False)
    
    for match in matches:
        # Respect Charge Start Date
        if not league.charge_from_start and league.charge_start_date:
            if match.match_date.date() < league.charge_start_date:
                continue
                
        date_key = match.match_date.date()
        court_name = match.court.name if match.court else "Sin Cancha"
        key = (date_key, court_name)
        
        if key not in archives:
            archives[key] = {'income': 0, 'expense': 0, 'matches': []}
            
        income_home = parse_cost(match.referee_cost_home) if not is_waived(match.referee_cost_home) else 0
        income_away = parse_cost(match.referee_cost_away) if not is_waived(match.referee_cost_away) else 0
        expense_ref = parse_cost(match.referee_cost) if not is_waived(match.referee_cost) else 0
            
        archives[key]['income'] += (income_home + income_away)
        archives[key]['expense'] += expense_ref
        
        if is_ultra:
            archives[key]['matches'].append({
                'home': match.home_team.name if match.home_team else 'Local',
                'away': match.away_team.name if match.away_team else 'Visita',
                'home_paid': income_home,
                'away_paid': income_away,
                'ref_paid': expense_ref,
                'time': match.match_date.strftime('%H:%M') if match.match_date else '',
                'home_score': match.home_score,
                'away_score': match.away_score,
                'is_practice': getattr(match, 'is_practice', False),
                'expected_price': match.league.price_per_match or 0,
                'match_date_raw': match.match_date.strftime('%Y-%m-%d %H:%M:%S') if match.match_date else '',
                'referee_cost_home_raw': match.referee_cost_home,
                'referee_cost_away_raw': match.referee_cost_away,
                'referee_cost_raw': match.referee_cost
            })
        
    for (date_key, court_name), totals in archives.items():
        if totals['income'] == 0 and totals['expense'] == 0:
            continue
            
        details_val = json.dumps(totals['matches']) if is_ultra and totals['matches'] else None
            
        archive = ArchivedFinance(
            user_id=league.user_id,
            league_name=league.name,
            court_name=court_name,
            date=date_key,
            income=totals['income'],
            expense=totals['expense'],
            profit=totals['income'] - totals['expense'],
            details_json=details_val
        )
        db.session.add(archive)


def calculate_team_rests(league_id):
    """
    Calculates the number of rests (descansos) each team has had in the regular stage of the league.
    Returns:
        dict: {
            team_id: {
                'count': int,
                'dates': [str, ...],
            }
        }
    """
    from models import Team, Match
    from sqlalchemy import or_

    all_teams = Team.query.filter_by(league_id=league_id).all()
    scheduling_teams = [t for t in all_teams if not t.is_deleted and not t.is_hidden]

    team_rests = {t.id: {'count': 0, 'dates': []} for t in all_teams}

    matches = Match.query.filter(
        Match.league_id == league_id,
        or_(Match.stage == 'regular', Match.stage == None, Match.stage == ''),
        Match.match_date != None
    ).order_by(Match.match_date.asc()).all()

    if not matches:
        return team_rests

    matches_by_date = {}
    for m in matches:
        d = m.match_date.date()
        if d not in matches_by_date:
            matches_by_date[d] = []
        matches_by_date[d].append(m)

    for d, day_matches in sorted(matches_by_date.items()):
        played_ids = {m.home_team_id for m in day_matches} | {m.away_team_id for m in day_matches}
        date_str = d.strftime('%d/%m/%Y')
        for t in scheduling_teams:
            if t.id not in played_ids:
                team_rests[t.id]['count'] += 1
                team_rests[t.id]['dates'].append(date_str)

    return team_rests


def calculate_team_last_courts(league_id, exclude_match_id=None):
    """
    Returns the last court and date each team played on in completed matches of the league.
    Returns:
        dict: {
            team_id: {
                'court_name': str,
                'court_color': str | None,
                'date_text': str | None,
                'date_short': str | None,
                'time_text': str | None,
            }
        }
    """
    from datetime import datetime
    from sqlalchemy.orm import joinedload
    from models import Team, Match

    months_full = [
        'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio',
        'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre'
    ]
    months_short = ['ene', 'feb', 'mar', 'abr', 'may', 'jun', 'jul', 'ago', 'sep', 'oct', 'nov', 'dic']

    team_ids = {t.id for t in Team.query.filter_by(league_id=league_id).all()}
    last_courts = {}

    query = Match.query.options(joinedload(Match.court)).filter(
        Match.league_id == league_id,
        Match.is_completed == True
    )
    if exclude_match_id:
        query = query.filter(Match.id != exclude_match_id)

    completed_matches = query.order_by(Match.match_date.asc(), Match.created_at.asc()).all()
    current_year = datetime.now().year

    for m in completed_matches:
        court_name = m.court.name if m.court else 'Sin cancha'
        court_color = m.court.color if m.court else None
        if m.match_date:
            month_idx = m.match_date.month - 1
            if m.match_date.year != current_year:
                date_text = f"{m.match_date.day} de {months_full[month_idx]} de {m.match_date.year}"
                date_short = f"{m.match_date.day} {months_short[month_idx]} {m.match_date.year}"
            else:
                date_text = f"{m.match_date.day} de {months_full[month_idx]}"
                date_short = f"{m.match_date.day} {months_short[month_idx]}"
            time_text = m.match_date.strftime('%I:%M %p')
        else:
            date_text = None
            date_short = None
            time_text = None

        info = {
            'court_name': court_name,
            'court_color': court_color,
            'date_text': date_text,
            'date_short': date_short,
            'time_text': time_text,
        }

        if m.home_team_id in team_ids:
            last_courts[m.home_team_id] = info
        if m.away_team_id in team_ids:
            last_courts[m.away_team_id] = info

    return last_courts
